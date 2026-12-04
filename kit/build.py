"""Render a video's scenes for a profile, cache by content hash, and stitch (G3).

    vid render <slug> [draft|final] [--only s03[,s05]] [--force] [--background]

Scenes render in file order (sNN_*.py), one Scene class per file, sequentially: each scene
starts from the previous one's saved end state (build/state), so order matters.

A scene is re-rendered when its hash changes. The hash covers what that scene really uses:
the scene file and every video or kit module it imports (followed through their imports),
source files beside imported sub-packages (sky/clouds.c), look.py, script.md, lexicon.yaml,
the voice cache, assets/, the render settings in project.toml and the previous scene's state.
A file a scene only opens by path, outside assets/, is not seen: use --force after editing one.

A video's scenes/post.py, if present, is run on each rendered clip: post.py <clip.mp4> <beats.json>.

--only        render just these scenes (no stitch); earlier scenes must have been rendered once.
--background  detach, run at low priority after other renders; log in build/<profile>/.
Memory        each scene runs under a cap (systemd-run, Linux): VID_MEM=9G by default, "off" to
              disable; VID_SWAP=4G.
One render    a workspace-wide lock: a second `vid render` waits for the first.
"""

from __future__ import annotations

import argparse
import ast
import contextlib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import tomllib
from functools import lru_cache
from pathlib import Path

from kit import ROOT, ffmpeg

LOCK = ROOT / "library" / ".render.lock"
# Kit modules that work on finished clips. A kit module importing one does not make scenes
# depend on it; a scene or video module importing one directly still does.
POST = {"build", "qa", "deliver", "mix", "audiogram", "seams", "stills", "caption_layer"}
NOT_CODE_DIRS = {"build", "deliver", "qa", "assets", "research", "__pycache__", "voice", "preview"}
SIBLING_SOURCES = {".c", ".h", ".cpp", ".glsl", ".wgsl", ".json", ".yaml", ".toml"}
AUDIO = {".wav", ".mp3", ".flac", ".ogg", ".m4a", ".aif", ".aiff"}


# ── what a scene depends on ──────────────────────────────────────────────────────────
def _search_dirs(vdir: Path) -> list[Path]:
    """Folders a video's modules are imported from (scenes set sys.path to some of these)."""
    dirs = [vdir / "scenes", vdir, vdir / "board"]
    for d in sorted(vdir.rglob("*")):
        if d.is_dir() and d not in dirs and not NOT_CODE_DIRS & set(d.relative_to(vdir).parts):
            dirs.append(d)
    return dirs


@lru_cache(maxsize=None)
def _imports(path: Path, stamp: int) -> tuple[str, ...]:
    """Every module name the file may import, at top level or inside functions."""
    names = []
    for node in ast.walk(ast.parse(path.read_bytes(), str(path))):
        if isinstance(node, ast.Import):
            names += [a.name for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level:  # relative: "." + module
                base = "." * node.level + (node.module or "")
                sep = "" if base.endswith(".") else "."
            else:
                base, sep = node.module or "", "."
            names.append(base)
            names += [f"{base}{sep}{a.name}" for a in node.names if a.name != "*"]
        elif (isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant)
              and isinstance(node.args[0].value, str)
              and getattr(node.func, "attr", getattr(node.func, "id", "")) in ("import_module", "__import__")):
            names.append(node.args[0].value)
    return tuple(names)


def _resolve(name: str, importer: Path, dirs: list[Path]) -> list[Path]:
    """The local files an import name stands for (packages' __init__.py included)."""
    if name.startswith("."):
        level = len(name) - len(name.lstrip("."))
        roots, name = [importer.parents[level - 1]], name.lstrip(".")
    else:
        roots = [ROOT] if name == "kit" or name.startswith("kit.") else dirs
    parts = [p for p in name.split(".") if p]
    found = []
    for root in roots:
        p = root
        for i, part in enumerate(parts):
            p = p / part
            if p.with_suffix(".py").is_file() and i == len(parts) - 1:
                found.append(p.with_suffix(".py"))
            elif p.is_dir():
                if (p / "__init__.py").is_file():
                    found.append(p / "__init__.py")
            else:
                break
    return found


def dependencies(scene: Path, vdir: Path) -> list[Path]:
    """The scene file, look.py and every local source file reachable through their imports."""
    dirs = _search_dirs(vdir)
    kit_dir = ROOT / "kit"
    todo = [scene, vdir / "look.py", kit_dir / "__init__.py", kit_dir / "short.py"]
    seen: set[Path] = set()
    while todo:
        f = todo.pop()
        if f in seen or not f.is_file():
            continue
        seen.add(f)
        for name in _imports(f, f.stat().st_mtime_ns):
            for hit in _resolve(name, f, dirs):
                if f.parent == kit_dir and hit.parent == kit_dir and hit.stem in POST:
                    continue
                todo.append(hit)
    # compiled or data sources that live beside an imported module in a video sub-folder
    roots = {vdir, vdir / "scenes", vdir / "board"}
    for folder in {f.parent for f in seen if f.is_relative_to(vdir)} - roots:
        seen.update(s for s in folder.iterdir() if s.is_file() and s.suffix in SIBLING_SOURCES)
    return sorted(seen)


def assets(vdir: Path, code: list[Path]) -> list[Path]:
    """Files under assets/ a scene may load: all but audio, plus audio its code names."""
    files = [f for f in sorted((vdir / "assets").rglob("*")) if f.is_file() and f.suffix.lower() != ".md"]
    text = b"".join(f.read_bytes() for f in code)
    return [f for f in files if f.suffix.lower() not in AUDIO or f.name.encode() in text]


def _hash(paths: list[Path], extra: str = "") -> str:
    h = hashlib.sha256(extra.encode())
    for p in paths:
        if p.is_file():
            h.update(str(p.relative_to(ROOT) if p.is_relative_to(ROOT) else p).encode())
            h.update(p.read_bytes())
    return h.hexdigest()[:16]


def scene_files(vdir: Path) -> list[Path]:
    return sorted((vdir / "scenes").glob("s[0-9][0-9]_*.py"))


def scene_class(path: Path) -> str:
    m = re.search(r"^class (\w+)\(ks\.Short", path.read_text(encoding="utf-8"), re.M)
    if not m:
        raise ValueError(f"no Short scene class in {path}")
    return m.group(1)


# ── one render at a time, with a memory cap ──────────────────────────────────────────
@contextlib.contextmanager
def render_lock(label: str, polite: bool = False):
    """Hold the workspace's render lock. `polite` (background) waiters poll, so a foreground
    render that is waiting gets the lock first."""
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    f = open(LOCK, "a+")
    try:
        if os.name == "nt":
            import msvcrt

            def grab(block: bool) -> bool:
                f.seek(1 << 20)  # lock a byte past the text, so others can still read it
                try:
                    msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
                    return True
                except OSError:
                    return False
        else:
            import fcntl

            def grab(block: bool) -> bool:
                try:
                    fcntl.flock(f, fcntl.LOCK_EX | (0 if block else fcntl.LOCK_NB))
                    return True
                except BlockingIOError:
                    return False

        if not grab(False):
            f.seek(0)
            print(f"waiting for another render to finish ({f.read().strip() or 'unknown'})", flush=True)
            if polite or os.name == "nt":
                while not grab(False):
                    time.sleep(5 if polite else 1)
            else:
                grab(True)
        f.seek(0)
        f.truncate()
        f.write(f"{label}, pid {os.getpid()}, since {time.strftime('%H:%M:%S')}")
        f.flush()
        yield
    finally:
        f.close()  # releases the lock


@lru_cache(maxsize=1)
def memory_cap() -> tuple[str, ...]:
    """The systemd-run prefix that caps a scene's memory, or () where it is not available."""
    mem, swap = os.environ.get("VID_MEM", "9G"), os.environ.get("VID_SWAP", "4G")
    if mem.lower() == "off":
        return ()
    prefix = ("systemd-run", "--user", "--scope", "-q", "-p", f"MemoryMax={mem}", "-p", f"MemorySwapMax={swap}", "--")
    if shutil.which("systemd-run") and subprocess.run([*prefix, "true"], capture_output=True).returncode == 0:
        return prefix
    print("warning: no memory cap on this machine (systemd-run unavailable)", flush=True)
    return ()


# ── render ───────────────────────────────────────────────────────────────────────────
def stitch(clips: list[Path], dst: Path, fps: int) -> None:
    """Join the scene clips by decoding them. A stream-copy concat of ManimGX's clips (variable
    frame rate, long B-frame delay) moved whole scenes up to 0.8 s early, and kept every AAC
    clip's priming samples in the audio."""
    inputs = [a for c in clips for a in ("-i", str(c))]
    graph = "".join(f"[{i}:v][{i}:a]" for i in range(len(clips)))
    graph += f"concat=n={len(clips)}:v=1:a=1[cv][a];[cv]fps={fps}[v]"
    subprocess.run([ffmpeg(), "-v", "error", "-y", *inputs, "-filter_complex", graph, "-map", "[v]", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "448k", str(dst)], check=True)


def _select(files: list[Path], only: list[str] | None) -> set[Path]:
    if not only:
        return set(files)
    chosen = set()
    for want in only:
        hits = [f for f in files if f.stem.lower() == want.lower() or f.stem.lower().startswith(want.lower() + "_")]
        if not hits:
            raise SystemExit(f"no scene '{want}'; scenes: {', '.join(f.stem for f in files)}")
        chosen.update(hits)
    return chosen


def render(slug: str, profile: str = "draft", force: bool = False, only: list[str] | None = None,
           polite: bool = False) -> list[Path]:
    """Render what changed (all scenes, or `only` those named) and stitch a whole render.
    Returns the clips it was asked for."""
    if profile not in ("draft", "final"):
        raise SystemExit(f"unknown profile '{profile}': draft or final")
    vdir = ROOT / "videos" / slug
    if not scene_files(vdir):
        raise SystemExit(f"no scenes in {vdir / 'scenes'}")
    _select(scene_files(vdir), only)  # fail on a wrong name before waiting
    with render_lock(f"{slug} {profile} {','.join(only or ['all'])}", polite):
        return _render(vdir, profile, force, only)


def _render(vdir: Path, profile: str, force: bool, only: list[str] | None) -> list[Path]:
    out = vdir / "build" / profile
    out.mkdir(parents=True, exist_ok=True)
    manifest_p = out / "manifest.json"
    manifest = json.loads(manifest_p.read_text()) if manifest_p.exists() else {}
    manifest["_pins"] = {"manimgx": "0.1.1"}
    files = scene_files(vdir)
    chosen = _select(files, only)
    last = max(files.index(f) for f in chosen)
    env = dict(os.environ, VID_PROFILE=profile, PYTHONPATH=str(ROOT))
    import manimgx

    from kit.caption_layer import settings

    version = getattr(manimgx, "__version__", "0.1.1")
    project = tomllib.loads((vdir / "project.toml").read_text(encoding="utf-8-sig"))
    render_settings = json.dumps({"profile": project.get("profiles", {}).get(profile, {}),
                                  "voice": project.get("voice", {}),
                                  "sfx": project.get("mix", {}).get("procedural_sfx", True),
                                  "layered": bool(settings(vdir))}, sort_keys=True)  # caption layer on/off
    clips, stale, prev_state = [], [], ""
    for i, f in enumerate(files[: last + 1]):
        cls = scene_class(f)
        code = dependencies(f, vdir)
        texts = [vdir / "script" / "script.md", vdir / "script" / "lexicon.yaml"]
        voices = sorted((vdir / "scenes" / "voice").glob("*.json"))
        post = vdir / "scenes" / "post.py"  # optional: works on each finished clip (a whip pan)
        sources = [*code, *texts, *assets(vdir, code), *([post] if post.is_file() else [])]
        extra = f"{profile}|{version}|{render_settings}|{prev_state}"
        key = _hash([*sources, *voices], extra)
        source_key = _hash(sources)
        mp4 = out / f"{f.stem}.mp4"
        state = vdir / "build" / "state" / f"{cls}.json"
        fresh = manifest.get(f.stem, {}).get("hash") == key and mp4.exists() and state.exists()
        if f not in chosen:
            if not state.exists():
                raise SystemExit(f"{f.stem} has never been rendered: the later scene needs its end state. "
                                 f"Render it first (--only {f.stem.split('_')[0]}).")
            if not fresh:
                stale.append(f.stem)
        elif fresh and not force:
            print(f"cached  {f.stem}", flush=True)
            clips.append(mp4)
        else:
            preset, crf = {"draft": ("ultrafast", 28), "final": ("slow", 16)}[profile]
            if manifest.pop(f.stem, None):  # a failed or interrupted render is never "cached"
                manifest_p.write_text(json.dumps(manifest, indent=1))
            t = time.time()
            cap = memory_cap()
            r = subprocess.run([*cap, sys.executable, "-m", "manimgx", "render", str(f), cls, "-o", str(mp4),
                                "--preset", preset, "--crf", str(crf)], env=env, cwd=ROOT, capture_output=True, text=True)
            if r.returncode:
                print(r.stdout[-3000:], r.stderr[-3000:])
                if cap and r.returncode in (-9, 137):
                    raise SystemExit(f"render killed: {f.name}, most likely at the memory cap "
                                     f"(VID_MEM={os.environ.get('VID_MEM', '9G')})")
                raise SystemExit(f"render failed: {f.name} (exit {r.returncode})")
            if post.is_file():  # scenes/post.py <clip.mp4> <beat log>: rewrites the clip in place
                subprocess.run([sys.executable, str(post), str(mp4), str(vdir / "build" / "beats" / f"{cls}.json")],
                               env=env, cwd=ROOT, check=True)
            seconds = round(time.time() - t, 1)
            changed = _hash([*dependencies(f, vdir), *texts, *assets(vdir, code),
                             *([post] if post.is_file() else [])]) != source_key
            manifest[f.stem] = {"hash": "" if changed else key, "class": cls, "seconds": seconds}
            manifest_p.write_text(json.dumps(manifest, indent=1))
            print(f"render  {f.stem}  {seconds} s" + ("  (sources changed meanwhile: not cached)" if changed else ""),
                  flush=True)
            clips.append(mp4)
        prev_state = state.read_text() if state.exists() else ""
    manifest_p.write_text(json.dumps(manifest, indent=1))
    if only:
        if stale:
            print(f"warning: earlier scenes are out of date for {profile}: {', '.join(stale)} "
                  "(their old end states were used)")
        for c in clips:
            print(c)
        return clips
    stitched = out / "stitched.mp4"
    stitch(clips, stitched, int(project.get("profiles", {}).get(profile, {}).get("fps", 30)))
    print(stitched)
    return clips


def background(argv: list[str], slug: str, profile: str) -> Path:
    """Start the same render detached and at low priority; return its log."""
    log = ROOT / "videos" / slug / "build" / profile / "background.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-u", "-m", "kit.build", *[a for a in argv if a != "--background"], "--polite"]
    if os.name != "nt" and shutil.which("nice"):
        cmd = ["nice", "-n", "10", *cmd]
    kwargs = {"creationflags": 0x00000008 | 0x00000200} if os.name == "nt" else {"start_new_session": True}
    with open(log, "a", encoding="utf-8") as f:
        f.write(f"--- {time.strftime('%Y-%m-%d %H:%M:%S')} vid render {' '.join(argv)}\n")
        f.flush()
        p = subprocess.Popen(cmd, cwd=ROOT, env=dict(os.environ, PYTHONPATH=str(ROOT)), stdin=subprocess.DEVNULL,
                             stdout=f, stderr=subprocess.STDOUT, **kwargs)
    print(f"background render started (pid {p.pid}); log: {log}")
    return log


def main(argv: list[str]) -> None:
    ap = argparse.ArgumentParser(prog="vid render")
    ap.add_argument("slug")
    ap.add_argument("profile", nargs="?", default="draft", choices=["draft", "final"])
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", action="append", help="scene(s) to render, e.g. s03 or s03,s05")
    ap.add_argument("--background", action="store_true")
    ap.add_argument("--polite", action="store_true", help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    only = [s.strip() for v in a.only or [] for s in v.split(",") if s.strip()] or None
    if a.background:
        vdir = ROOT / "videos" / a.slug
        if not scene_files(vdir):
            raise SystemExit(f"no scenes in {vdir / 'scenes'}")
        _select(scene_files(vdir), only)
        background(argv, a.slug, a.profile)
        return
    start = time.strftime("%H:%M:%S")
    try:
        render(a.slug, a.profile, a.force, only, a.polite)
    except SystemExit as e:
        if a.polite:
            print(f"FAILED (started {start}): {e}", flush=True)
        raise
    if a.polite:
        print(f"done (started {start})", flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
