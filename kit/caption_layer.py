"""Captions as a separate final layer ("glass pop"), opt-in per video in project.toml:

    [captions]
    style = "glass"
    keywords = ["moon", "sixty", "3,600"]    # drawn in gold

Scenes then render without captions, and this draws them over build/<profile>/mixed.mp4
-> captioned.mp4 (`vid captions <slug> [profile]`; `vid deliver` does it itself). A caption
change needs no scene re-render. Videos without [captions] keep burned-in captions."""

from __future__ import annotations

import re
import subprocess
import tomllib
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace

from PIL import Image, ImageDraw, ImageFont

from kit import ROOT, ffmpeg, layout

W, H = 1080, 1920
SIZE, PAD_X, PAD_TOP, PAD_BOTTOM, RADIUS = 54, 30, 23, 17, 20
BOX_ALPHA = 128
GOLD, WHITE = (255, 194, 77), (255, 255, 255)
POP_FROM, POP_TIME, OVERSHOOT, HOLD = 0.72, 0.24, 2.2, 0.6


def settings(vdir: Path) -> dict | None:
    """The [captions] table if this video uses the caption layer, else None."""
    c = tomllib.loads((vdir / "project.toml").read_text(encoding="utf-8-sig")).get("captions", {})
    return c if c.get("style") == "glass" else None


def _norm(word: str) -> str:
    return re.sub(r"[^\w',]", "", word.lower()).strip(",")


def _painter(keywords):
    import manimgx_fonts

    font = ImageFont.truetype(str(Path(manimgx_fonts.__file__).parent / "NotoSans[wght].ttf"), SIZE)
    font.set_variation_by_axes([600])
    keys = {_norm(k) for k in keywords}
    asc = -font.getbbox("Hbdhl", anchor="ls")[1]
    desc = font.getbbox("gpqy", anchor="ls")[3]

    @lru_cache(maxsize=None)
    def box(text: str) -> Image.Image:
        w, h = round(font.getlength(text)) + 2 * PAD_X, PAD_TOP + asc + desc + PAD_BOTTOM
        im = Image.new("RGBA", (w * 3, h * 3))  # supersampled corners
        ImageDraw.Draw(im).rounded_rectangle([0, 0, w * 3 - 1, h * 3 - 1], RADIUS * 3, fill=(0, 0, 0, BOX_ALPHA))
        im = im.resize((w, h), Image.LANCZOS)
        d, before = ImageDraw.Draw(im), ""
        for word in text.split():
            d.text((PAD_X + font.getlength(before), PAD_TOP + asc), word, font=font, anchor="ls",
                   fill=GOLD if _norm(word) in keys else WHITE)
            before += word + " "
        return im

    return box


def overlay(src: Path, dst: Path, beats: list[dict], look, keywords, fps: int) -> Path:
    """src video + the beats' word timings (global seconds) -> dst at 1080×1920 with captions."""
    from kit.captions import chunks

    lines = []  # (start, last word end, text)
    for b in beats:
        ws = [SimpleNamespace(text=w[0], start=w[1], end=w[2]) for w in b["words"]]
        lines += [(c[0].start, c[-1].end, " ".join(w.text for w in c)) for c in chunks(ws, look.captions)]
    lines.sort()
    box = _painter(keywords)
    area = layout.CAPTION
    cx, cy, maxw = (area.l + area.r) / 2, (area.t + area.b) / 2, area.r - area.l

    raw = ["-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}"]
    dec = subprocess.Popen([ffmpeg(), "-v", "error", "-i", str(src), "-vf", f"fps={fps},scale={W}:{H}:flags=lanczos",
                            *raw, "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen([ffmpeg(), "-v", "error", "-y", *raw, "-r", str(fps), "-i", "-", "-i", str(src),
                            "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "medium", "-crf", "12",
                            "-pix_fmt", "yuv420p", "-c:a", "copy", str(dst)], stdin=subprocess.PIPE)
    n = i = 0
    while len(buf := dec.stdout.read(W * H * 4)) == W * H * 4:
        t = n / fps
        while i + 1 < len(lines) and lines[i + 1][0] <= t:
            i += 1
        if lines and lines[i][0] <= t < lines[i][1] + HOLD:
            frame = Image.frombytes("RGBA", (W, H), buf)
            im = box(lines[i][2])
            x = min(max((t - lines[i][0]) / POP_TIME, 0), 1) - 1
            z = POP_FROM + (1 - POP_FROM) * (1 + (OVERSHOOT + 1) * x**3 + OVERSHOOT * x**2)
            z *= min(1, maxw / im.width)
            if abs(z - 1) > 1e-3:
                im = im.resize((round(im.width * z), round(im.height * z)), Image.BICUBIC)
            else:
                im = im.copy()
            fade = min(1, (t - lines[i][0]) / 0.08)
            if fade < 1:
                im.putalpha(im.getchannel("A").point(lambda a: int(a * fade)))
            frame.alpha_composite(im, (round(cx - im.width / 2), round(cy - im.height / 2)))
            buf = frame.tobytes()
        enc.stdin.write(buf)
        n += 1
    enc.stdin.close()
    if enc.wait() or dec.wait():
        raise RuntimeError(f"caption layer failed on {src}")
    return dst


def apply(slug: str, profile: str = "final") -> Path:
    """The captioned video for a profile; the mix itself when the video has no [captions]."""
    from kit import mix

    vdir = ROOT / "videos" / slug
    src = vdir / "build" / profile / "mixed.mp4"
    cfg = settings(vdir)
    if cfg is None:
        return src
    import importlib.util

    spec = importlib.util.spec_from_file_location("look", vdir / "look.py")
    look = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(look)
    project = tomllib.loads((vdir / "project.toml").read_text(encoding="utf-8-sig"))
    fps = int(project.get("profiles", {}).get(profile, {}).get("fps", 30))
    beats, _ = mix.timeline(vdir, profile)
    return overlay(src, src.with_name("captioned.mp4"), beats, look.LOOK, cfg.get("keywords", []), fps)
