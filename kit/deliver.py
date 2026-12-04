"""Delivery package.

    vid deliver <slug>

From build/final/mixed.mp4 (vid render <slug> final; vid mix <slug> final) writes deliver/:
youtube.mp4 (final-profile fps, CFR), instagram.mp4 (30 fps CFR), cover.png, captions.srt,
metadata.md; then runs QA (qa/report_youtube.md). At 30 fps both uploads are the same encode:
it is made once, copied and checked once. A video that renders final at another fps gets two
encodes and a second report (qa/report_instagram.md).
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from kit import ROOT, ffmpeg, layout
from kit import mix as MX

ENC = ["-c:v", "libx264", "-profile:v", "high", "-preset", "slow", "-crf", "16", "-pix_fmt", "yuv420p",
       "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
       "-movflags", "+faststart", "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2"]


def encode(src: Path, dst: Path, fps: int) -> None:
    # fps filter -> constant frame rate (ManimGX writes held frames once: VFR)
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(src), "-vf",
                    # setparams: ManimGX tags its stream sRGB transfer, which the -color_* flags
                    # alone don't override; platforms expect bt709 throughout
                    # always 1080×1920 (a 720p final render is upscaled: platforms give 1080p uploads more bitrate)
                    f"fps={fps},scale=1080:1920:flags=lanczos:in_range=tv:out_range=tv:out_color_matrix=bt709,"
                    "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv", *ENC, str(dst)], check=True)


def srt(beats, look, path: Path) -> None:
    from kit.captions import chunks

    def ts(t):
        h, r = divmod(t, 3600)
        mi, s = divmod(r, 60)
        return f"{int(h):02}:{int(mi):02}:{int(s):02},{int(round((s % 1) * 1000)):03}"

    lines, k = [], 1
    for b in beats:
        ws = [type("W", (), {"text": w[0], "start": w[1], "end": w[2]}) for w in b["words"]]
        for c in chunks(ws, look.captions):
            lines += [str(k), f"{ts(c[0].start)} --> {ts(c[-1].end)}", " ".join(w.text for w in c), ""]
            k += 1
    path.write_text("\n".join(lines), encoding="utf-8")


def font(size: int, weight: int = 900):
    import manimgx_fonts

    f = ImageFont.truetype(str(Path(manimgx_fonts.__file__).parent / "NotoSans[wght].ttf"), size)
    try:
        f.set_variation_by_axes([weight])
    except Exception:
        pass
    return f


def cover(vdir: Path, look, scene_file: str, scene: str, t: float, title: str, sub: str, dst: Path) -> None:
    """A clean still (no captions) at 1080×1920 with the title inside the centre 3:4 area
    (y 240–1680), which the Instagram grid shows."""
    env = dict(os.environ, VID_PROFILE="final", VID_NOCAPTIONS="1", PYTHONPATH=str(ROOT))
    png = vdir / "build" / "cover_plate.png"
    subprocess.run([sys.executable, "-m", "kit.stills", str(vdir / "scenes" / scene_file),
                    scene, str(t), str(png)], env=env, cwd=ROOT, check=True)
    im = Image.open(png).convert("RGB")
    if im.size != (1080, 1920):  # a 720p final profile: the cover is still 1080×1920
        im = im.resize((1080, 1920), Image.LANCZOS)
    d =ImageDraw.Draw(im)
    y = 1300  # under the can, inside the 3:4 crop and the strict safe zone's top tier
    for text, size, color, w in ((title, 132, look.primary, 900), (sub, 52, look.text, 700)):
        f = font(size, w)
        bb = d.textbbox((0, 0), text, font=f, stroke_width=8)
        while bb[2] - bb[0] > layout.W - 2 * layout.MARGIN - 80 and size > 24:  # fit inside the side margins
            size -= 4
            f = font(size, w)
            bb = d.textbbox((0, 0), text, font=f, stroke_width=8)
        x = (layout.W - (bb[2] - bb[0])) / 2 - 40  # the stage is a little left of centre
        d.text((x, y), text, font=f, fill=color, stroke_width=8, stroke_fill="#000000")
        y += bb[3] - bb[1] + 24
    im.save(dst)


def poster(src: Path, dst: Path) -> None:
    """The approved poster cover, checked and copied as it is."""
    if not src.exists():
        raise SystemExit(f'deliver: no poster at {src} (short-deliver, "Poster cover")')
    with Image.open(src) as im:
        if im.size != (1080, 1920):
            raise SystemExit(f"deliver: the poster must be 1080x1920, got {im.size[0]}x{im.size[1]}")
    shutil.copy(src, dst)


def metadata(vdir: Path, cfg: dict, dst: Path) -> None:
    import yaml

    facts = yaml.safe_load((vdir / "research" / "facts.yaml").read_text(encoding="utf-8"))
    src = (vdir / "research" / "sources.md").read_text(encoding="utf-8")
    lic = (vdir / "assets" / "LICENSES.md").read_text(encoding="utf-8")
    m = cfg.get("metadata", {})
    credit = m.get("music_credit", "")
    urls = [l.split("|")[2].strip() for l in src.splitlines() if l.startswith("| ") and "http" in l]
    out = [f"# Upload package: {cfg['video']['title']}", "",
           "## Titles (≤ 60 characters, pick one)", *[f"- {t}  ({len(t)})" for t in m.get("titles", [])], "",
           "## YouTube description", "", m.get("description", ""), "", "Sources:", *[f"- {u}" for u in urls], "",
           "Music:", credit, "", " ".join(m.get("hashtags", [])), "",
           "## Instagram caption", "", m.get("instagram", ""), "", f"Music: {credit}", "", " ".join(m.get("hashtags", [])), "",
           "## Checklist before posting",
           "- [ ] YouTube: use cover.png as the thumbnail where upload allows it",
           "- [ ] Website: upload cover.png",
           "- [ ] Instagram: upload cover.png as the Reel cover; check the 3:4 grid crop",
           "- [ ] Music credit present in both descriptions (CC BY 4.0 requires it)",
           "- [ ] Voice: edge-tts has no commercial licence (see LICENSES.md) before monetising"
           if cfg.get("voice", {}).get("backend") != "gemini" else
           "- [ ] Voice: Gemini TTS; check Google's Gemini API terms before monetising"]
    dst.write_text("\n".join(out) + "\n", encoding="utf-8")


def run(slug: str) -> None:
    from kit import qa
    from look import LOOK

    vdir = ROOT / "videos" / slug
    cfg = tomllib.loads((vdir / "project.toml").read_text(encoding="utf-8"))
    d = vdir / "deliver"
    d.mkdir(exist_ok=True)
    c = cfg.get("cover", {})
    if "scene_file" not in c and not (vdir / c.get("poster", "board/poster.png")).exists():
        raise SystemExit('deliver: make the poster cover first (short-deliver, "Poster cover")')
    from kit import caption_layer

    src = caption_layer.apply(slug, "final")  # the mix, with the caption layer if the video uses it
    # YouTube at the final profile's fps (30; older videos pin 60); Instagram always at 30
    fps = int(cfg.get("profiles", {}).get("final", {}).get("fps", 30))
    encode(src, d / "youtube.mp4", fps)
    if fps == 30:
        shutil.copy(d / "youtube.mp4", d / "instagram.mp4")
    else:
        encode(src, d / "instagram.mp4", 30)
    beats, _ = MX.timeline(vdir, "final")
    srt(beats, LOOK, d / "captions.srt")
    c = cfg.get("cover", {})
    if "poster" in c:  # the standard: a poster rendered just for the cover (short-deliver)
        poster(vdir / c["poster"], d / "cover.png")
    elif "scene_file" in c:  # videos delivered before 2026-11-27: a video frame with a title
        cover(vdir, LOOK, c["scene_file"], c["scene"], c["t"], c["title"], c["subtitle"], d / "cover.png")
    else:
        raise SystemExit('deliver: set [cover] poster = "board/poster.png" in project.toml (short-deliver, "Poster cover")')
    metadata(vdir, cfg, d / "metadata.md")
    for old in (vdir / "qa").glob("report_instagram.*"):  # never leave a stale report behind
        old.unlink()
    for name in ("youtube",) if fps == 30 else ("youtube", "instagram"):
        rep = qa.run(slug, name, str(d / f"{name}.mp4"))
        shutil.copy(vdir / "qa" / "report.md", vdir / "qa" / f"report_{name}.md")
        shutil.copy(vdir / "qa" / "report.json", vdir / "qa" / f"report_{name}.json")
        print(name, "blockers:", rep["blockers"] or "none")
    print(json.dumps({p.name: p.stat().st_size for p in d.iterdir()}, indent=1))
