"""Automated QA -> qa/report.json + qa/report.md + qa/frames/*.png

    vid qa <slug> <profile> [video.mp4]

Each check: {"name", "status": pass|warn|fail, "detail"}.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

from kit import ROOT, ffmpeg, layout
from kit import mix as MX
from kit import script as S


def probe(mp4: Path) -> dict:
    err = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(mp4)], capture_output=True, text=True).stderr
    v = re.search(r"Video: (\w+).*?, (\w+)\(?([^,)]*)\)?.*?, (\d+)x(\d+).*?, ([\d.]+) fps", err)
    tbr = re.search(r"([\d.]+) tbr", err)
    col = re.search(r"Video: .*?yuv\w*\(([^)]*)\)", err)  # the nominal rate (ManimGX writes holds as long frames: VFR)
    a = re.search(r"Audio: (\w+).*?, (\d+) Hz, (\w+)", err)
    return {"vcodec": v.group(1), "pix_fmt": v.group(2), "color": col.group(1) if col else "", "w": int(v.group(4)), "h": int(v.group(5)),
            "fps": float(v.group(6)), "tbr": float(tbr.group(1)) if tbr else None, "acodec": a.group(1) if a else None, "arate": int(a.group(2)) if a else None,
            "channels": a.group(3) if a else None, "duration": MX.duration(mp4), "raw": err}


def frames_at(mp4: Path, times: list[float], w: int = 540) -> list[Image.Image]:
    import tempfile

    out = []
    with tempfile.TemporaryDirectory() as td:
        for k, t in enumerate(times):
            p = Path(td) / f"{k}.png"
            subprocess.run([ffmpeg(), "-v", "error", "-ss", f"{max(t, 0):.3f}", "-i", str(mp4), "-frames:v", "1",
                            "-vf", f"scale={w}:-2", "-y", str(p)], check=True)
            out.append(Image.open(p).convert("RGB"))
    return out


def overlay(img: Image.Image) -> Image.Image:
    """Draw hard (red) and strict (orange) platform zones on a frame (any size)."""
    s = img.width / layout.W
    im = img.copy()
    d = ImageDraw.Draw(im, "RGBA")
    for z in layout.STRICT_UI:
        d.rectangle([z.l * s, z.t * s, z.r * s, z.b * s], outline=(255, 159, 28, 200), width=2)
    for z in layout.UI["shorts"] + layout.UI["reels"]:
        d.rectangle([z.l * s, z.t * s, z.r * s, z.b * s], fill=(255, 59, 59, 40), outline=(255, 59, 59, 220), width=2)
    return im


def sheet(images: list[Image.Image], labels: list[str], cols: int = 7) -> Image.Image:
    w, h = images[0].size
    rows = (len(images) + cols - 1) // cols
    out = Image.new("RGB", (cols * w, rows * (h + 28)), (30, 30, 30))
    d = ImageDraw.Draw(out)
    for k, (im, lab) in enumerate(zip(images, labels)):
        x, y = (k % cols) * w, (k // cols) * (h + 28)
        out.paste(im, (x, y + 28))
        d.text((x + 6, y + 6), lab, fill=(230, 230, 230))
    return out


def run(slug: str, profile: str, video: str | None = None) -> dict:
    vdir = ROOT / "videos" / slug
    mp4 = (Path(video) if video else vdir / "build" / profile / "mixed.mp4").resolve()
    qa = vdir / "qa"
    (qa / "frames").mkdir(parents=True, exist_ok=True)
    checks = []

    def add(name, ok, detail, warn=False):
        checks.append({"name": name, "status": "pass" if ok else ("warn" if warn else "fail"), "detail": detail})

    beats, total = MX.timeline(vdir, "final" if profile in ("youtube", "instagram") else profile)
    p = probe(mp4)
    want_fps = {"draft": 30, "final": 30, "youtube": 30, "instagram": 30}[profile]
    if profile in ("final", "youtube"):  # a video may render final at 30: follow its [profiles.final] fps
        import tomllib
        _pc = tomllib.loads((vdir / "project.toml").read_text(encoding="utf-8-sig")).get("profiles", {})
        want_fps = int(_pc.get("final", {}).get("fps", want_fps))
    want_size = {"draft": (540, 960), "final": (720, 1280)}.get(profile, (1080, 1920))
    if profile == "final":  # the render may be smaller (e.g. 720p, upscaled on delivery): follow [profiles.final] size
        import tomllib
        _pc = tomllib.loads((vdir / "project.toml").read_text(encoding="utf-8-sig")).get("profiles", {})
        want_size = tuple(_pc.get("final", {}).get("size", want_size))
    add("video: size", (p["w"], p["h"]) == want_size, f"{p['w']}x{p['h']}")
    add("video: nominal fps", abs((p["tbr"] or 0) - want_fps) < 0.01, f"{p['tbr']} tbr")
    cfr = abs(p["fps"] - want_fps) < 0.01
    add("video: constant frame rate", cfr, f"average {p['fps']} fps", warn=profile not in ("youtube", "instagram"))
    add("video: duration < 3:00", p["duration"] < 180, f"{p['duration']:.2f} s")
    add("video: h264 yuv420p", p["vcodec"] == "h264" and p["pix_fmt"] == "yuv420p", f"{p['vcodec']} {p['pix_fmt']}")
    parts = [x.strip() for x in p["color"].split(",")]
    # ffmpeg prints "bt709" once when matrix, primaries and transfer all are bt709
    add("video: bt709 tagged (matrix/primaries/transfer)", len(parts) > 1 and parts[1] in ("bt709", "bt709/bt709/bt709"),
        p["color"] or "untagged", warn=profile not in ("youtube", "instagram"))
    add("audio: AAC 48 kHz stereo", p["acodec"] == "aac" and p["arate"] == 48000 and p["channels"] == "stereo",
        f"{p['acodec']} {p['arate']} {p['channels']}")

    i, tp = MX.true_peak(mp4)
    add("audio: -14 LUFS ±0.5", abs(i + 14) <= 0.5, f"{i:.1f} LUFS integrated")
    add("audio: true peak ≤ -1 dBTP", tp <= -1.0 + 0.05, f"{tp:.1f} dBTP")
    mixrep = vdir / "build" / "mix" / f"report_{profile}.json"
    if mixrep.exists():
        mr = json.loads(mixrep.read_text())
        u = mr.get("music_under_speech_db")
        add("audio: music 18–24 dB under speech", u is not None and -26 <= u <= -16, f"{u} dB", warn=True)

    # hook
    first_word = min(w[1] for b in beats for w in b["words"])
    add("hook: first word by 0.5 s", first_word <= 0.5, f"{first_word:.2f} s")
    f0, f3 = frames_at(mp4, [0.0, 0.3])
    motion = float(np.abs(np.asarray(f0, float) - np.asarray(f3, float)).mean())
    add("hook: motion by 0.3 s", motion > 0.5, f"mean |Δ| {motion:.2f} between 0 and 0.3 s")

    # beats: coverage, once each
    script = S.parse(vdir / "script" / "script.md")
    used = [b["beat"] for b in beats]
    missing = [b for b in script.beats if b not in used]
    dup = sorted({b for b in used if used.count(b) > 1})
    add("beats: every beat used once", not missing and not dup, f"missing {missing}, duplicated {dup}")

    # captions: every spoken word captioned (one Word per written token) and ≤ max words a chunk
    from kit.captions import chunks
    from look import LOOK  # noqa  (configure put the video on sys.path)

    bad_words = [b["beat"] for b in beats if len(b["words"]) != len(script.beats[b["beat"]].text.split())]
    add("captions: every word captioned", not bad_words, f"word-count mismatch in {bad_words}" if bad_words else "all words")
    longest = max(len(c) for b in beats for c in chunks([type("W", (), {"text": w[0]}) for w in b["words"]], LOOK.captions))
    add(f"captions: ≤ {LOOK.captions.max_words} words a chunk", longest <= LOOK.captions.max_words, f"longest chunk {longest}")
    cap_box = layout.CAPTION
    add("captions: band inside the hard safe zone", not layout.violations(cap_box, "hard"), str(cap_box))

    # pacing: wpm per beat and idle gaps (no speech) > 1.5 s
    from kit.narrate import load_lexicon, respell

    lex = load_lexicon(vdir / "script" / "lexicon.yaml")
    rows = []
    for b in beats:
        sp = len(" ".join(respell(w[0], lex) for w in b["words"]).split())
        dur = b["words"][-1][2] - b["words"][0][1]
        rows.append((b["beat"], round(sp / dur * 60)))
    fast = [r for r in rows if r[1] > 200]
    add("pacing: ≤ 200 spoken wpm per beat", not fast, f"above 200: {fast}; all: {rows}", warn=True)
    spans = sorted((w[1], w[2]) for b in beats for w in b["words"])
    gaps = [(round(a[1], 2), round(b[0] - a[1], 2)) for a, b in zip(spans, spans[1:]) if b[0] - a[1] > 1.5]
    add("pacing: no silence > 1.5 s", not gaps, f"{gaps}", warn=True)

    # video health: black frames, freezes (planned holds are short)
    err = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(mp4), "-vf", "blackdetect=d=0.3:pic_th=0.98,freezedetect=n=0.001:d=2.5",
                          "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    blacks = re.findall(r"black_start:([\d.]+)", err)
    freezes = re.findall(r"freeze_start: ([\d.]+)", err)
    add("video: no black frames", not blacks, f"{blacks}")
    add("video: no freezes > 2.5 s", not freezes, f"{freezes}", warn=True)

    # loop: last frame vs first
    from kit.seams import frame

    last, first = frame(mp4, "last"), frame(mp4, "first")
    ld = float(np.abs(np.asarray(last, float) - np.asarray(first, float)).mean())
    add("loop: last frame ≈ first frame", ld < 6, f"mean |Δ| {ld:.2f}")

    # math
    r = subprocess.run([sys.executable, str(vdir / "research" / "checks.py")], capture_output=True, text=True)
    add("math: checks.py", r.returncode == 0, " / ".join(l for l in r.stdout.splitlines()))

    # frames: beat-end contact sheet with UI overlays (for the safe-zone + board-match review)
    times = [min(b["end"] - 0.05, total - 0.05) for b in beats]
    imgs = [overlay(im) for im in frames_at(mp4, times, 360)]
    sheet(imgs, [b["beat"] for b in beats]).save(qa / "frames" / f"safe_{profile}.png")

    rep = {"video": str(mp4), "profile": profile, "checks": checks,
           "blockers": [c["name"] for c in checks if c["status"] == "fail"]}
    (qa / "report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    md = [f"# QA report: {slug} ({profile})", "", f"Video: `{mp4.relative_to(ROOT)}`", "",
          "| check | status | detail |", "|---|---|---|"]
    md += [f"| {c['name']} | {c['status'].upper()} | {c['detail']} |" for c in checks]
    md += ["", f"Blockers: {', '.join(rep['blockers']) or 'none'}", "",
           f"Contact sheet with platform UI zones: `qa/frames/safe_{profile}.png`"]
    (qa / "report.md").write_text("\n".join(md), encoding="utf-8")
    return rep


if __name__ == "__main__":
    import kit.short as ks

    a = sys.argv[1:]
    ks.configure(ROOT / "videos" / a[0] / "look.py")
    rep = run(*a)
    for c in rep["checks"]:
        print(f"{c['status'].upper():7} {c['name']}: {c['detail'][:140]}")
    print("blockers:", rep["blockers"] or "none")
