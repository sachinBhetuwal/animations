"""Optimized high-retention mixed-media cut for beaker-scale:
- New Gemini Puck voice take (Puck_optimized/take.wav) with empty-plastic-bottle analogy
- 150 BPM event-timed soundtrack (sound/soundtrack_optimized.py)
- 5 distinct visual media: lit 3D, 12 fps paper cut-out, live-drawn marker notebook,
  dark-slate architectural blueprint, split-screen bridge, and editorial comparison card
- Hard cuts (no crossfade ghosting) and tight loop ending right after "floats free?"

Non-destructive: writes only *_optimized.* files and leaves all original sources/outputs untouched.
"""
from __future__ import annotations

import re
import subprocess
import sys
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace as N

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
V = HERE.parent
ROOT = V.parents[1]
sys.path[:0] = [str(HERE), str(V), str(V / "sound"), str(ROOT)]

from kit import ffmpeg, layout  # noqa: E402
from kit.captions import chunks  # noqa: E402
from look import LOOK  # noqa: E402
import media_optimized as MO  # noqa: E402
import sketch as SK  # noqa: E402
import soundtrack_optimized as SO  # noqa: E402

W, H, FPS = 1080, 1920, 30
B, C, CO = V / "build", V / "build" / "clips", V / "build" / "clips_optimized"

_last_word = [w for w in SO.BEATS[-1]["words"] if w[2] is not None][-1][2]
_take_info = sf.info(V / "sound" / "audition" / "Puck_optimized" / "take.wav")
DUR = round(min(_take_info.duration + 0.3, _last_word + 0.25) * FPS) / FPS

KEYWORDS = [
    "finger", "scale", "bottle", "push", "lift", "lifting", "gravity", "weight",
    "steel", "wire", "system", "shoelaces", "cancels", "heavier", "floats",
]


def _tint_array() -> np.ndarray:
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot((x - W * 0.32) / W, (y - H * 0.3) / H)
    k = np.clip(1.13 - 0.62 * r ** 1.4, 0.55, 1.13)
    return np.stack([k * 1.02, k * 0.99, k * 0.93], -1)


TINT = _tint_array()


def _apply_light_rgba(im: Image.Image) -> Image.Image:
    arr = np.asarray(im.convert("RGBA"), np.float32)
    rgb = np.clip(arr[..., :3] * TINT, 0, 255)
    out = np.dstack([rgb, arr[..., 3]]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def _build_cancel_layers() -> dict[str, Image.Image]:
    """Pre-render lit RGBA layers for B05.2 system boundary & cancel-out notebook pages."""
    t_ang = np.linspace(0, 2 * np.pi, 70)
    c_im = SK._paper().copy()
    SK._glass(c_im)
    c, r = np.array([SK.CX, 790.0]), 140.0
    ball = np.stack([c[0] + r * np.cos(t_ang), c[1] + r * np.sin(t_ang)], 1)
    SK.wash(c_im, ball, (252, 250, 244), 240, seed=15)
    SK.stroke(c_im, ball, SK.INK, 8, seed=16)
    SK.stroke(c_im, np.stack([c[0] + 96 * np.cos(t_ang[40:52]), c[1] + 96 * np.sin(t_ang[40:52])], 1),
              (150, 150, 165), 7, seed=17, passes=1)
    top, bot = c[1] + r, SK.GB - 46
    SK.stroke(c_im, [(SK.CX, top), (SK.CX, bot)], SK.RED, 10, seed=18, jitter=1.0)
    for y_k in (top + 6, bot - 4):
        SK.stroke(c_im, np.stack([SK.CX + 17 * np.cos(t_ang), y_k + 10 * np.sin(t_ang)], 1),
                  SK.RED, 9, seed=19, passes=1)
    sys_base_lit = Image.fromarray(SK._light(c_im), "RGBA")

    loop_im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    loop = np.stack([SK.CX + 420 * np.cos(t_ang * 1.06 + 0.4), 885 + 425 * np.sin(t_ang * 1.06 + 0.4)], 1)
    SK.stroke(loop_im, loop, (120, 108, 150), 6, seed=60, passes=1, alpha=190, jitter=3.0)
    loop_lit = _apply_light_rgba(loop_im)

    cancel_base_lit = Image.alpha_composite(sys_base_lit, loop_lit)

    cancel_arrows = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    spots = ((-150, top + 12, top + 206), (150, bot - 6, bot - 200))
    x_layers = []
    for i, (dx, y0, y1) in enumerate(spots):
        SK.arrow(cancel_arrows, (SK.CX + dx, y0), (SK.CX + dx, y1), SK.RED, 30, seed=21 + i)
        x_im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        y_m = (y0 + y1) / 2
        for sgn in (1, -1):
            SK.stroke(x_im, [(SK.CX + dx - 80, y_m - 74 * sgn), (SK.CX + dx + 80, y_m + 74 * sgn)],
                      SK.INK, 13, seed=500 + sgn + 10 * i)
        x_layers.append(_apply_light_rgba(x_im))

    return {
        "sys_base": sys_base_lit,
        "sys_loop": loop_lit,
        "cancel_base": cancel_base_lit,
        "cancel_arrows": _apply_light_rgba(cancel_arrows),
        "x_left": x_layers[0],
        "x_right": x_layers[1],
    }


LAYERS = _build_cancel_layers()


def _fade_rgba(layer: Image.Image, p: float) -> Image.Image:
    if p <= 0:
        return Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if p >= 1:
        return layer
    arr = np.array(layer).copy()
    arr[..., 3] = (arr[..., 3].astype(np.float32) * p).astype(np.uint8)
    return Image.fromarray(arr, "RGBA")


def _zoom_pan(im: Image.Image, k: float, z0: float, z1: float, px0: float = 0.5, px1: float = 0.5, py: float = 0.45) -> Image.Image:
    z = z0 + (z1 - z0) * k
    px = px0 + (px1 - px0) * k
    w, h = W / z, H / z
    x, y = (W - w) * px, (H - h) * py
    return im.convert("RGB").resize((W, H), Image.BILINEAR, box=(x, y, x + w, y + h))


class Source:
    def __init__(self, src, arg):
        if isinstance(src, str) and src.startswith("media:"):
            self.kind = "media"
            self.media_name = src.split(":", 1)[1]
        elif isinstance(src, str) and src.startswith("anim:"):
            self.kind = "anim"
        elif isinstance(src, Path) and src.suffix == ".mp4":
            self.kind = "video"
        else:
            self.kind = "still"
        self.src = src
        self.arg = arg
        self.proc = None
        self.n = -1
        self.last = None
        if self.kind == "video":
            self.speed = float(arg) if isinstance(arg, (int, float)) and arg > 0 else 1.0
            self.proc = subprocess.Popen(
                [ffmpeg(), "-v", "error", "-i", str(src), "-vf", f"fps={FPS},scale={W}:{H}:flags=bicubic",
                 "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                stdout=subprocess.PIPE,
            )
        elif self.kind == "still":
            self.im = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)

    def frame(self, t_local: float, length: float, t_global: float) -> Image.Image:
        k = min(max(t_local / max(length, 1e-6), 0.0), 1.0)
        if self.kind == "media":
            return MO.render_media(self.media_name, t_local, length, t_global, SO.W)

        if self.kind == "still":
            z0, z1 = self.arg[:2]
            px0, px1 = self.arg[2:4] if len(self.arg) >= 4 else (0.5, 0.5)
            py = self.arg[4] if len(self.arg) >= 5 else 0.45
            return _zoom_pan(self.im, k, z0, z1, px0, px1, py)

        if self.kind == "anim":
            if self.src == "anim:B05_2_sys":
                im = LAYERS["sys_base"].copy()
                p_loop = np.clip((t_global - SO.W("B05.2", "inside")) / 0.55, 0.0, 1.0)
                if p_loop > 0:
                    im = Image.alpha_composite(im, _fade_rgba(LAYERS["sys_loop"], float(p_loop)))
                return _zoom_pan(im, k, 1.0, 1.05, 0.5, 0.5)

            if self.src == "anim:B05_2_cancel":
                im = LAYERS["cancel_base"].copy()
                t_can = SO.W("B05.2", "cancels")
                p_arr = np.clip((t_local) / 0.25, 0.0, 1.0)
                p_x1 = np.clip((t_global - t_can) / 0.22, 0.0, 1.0)
                p_x2 = np.clip((t_global - (t_can + 0.18)) / 0.22, 0.0, 1.0)
                if p_arr > 0:
                    im = Image.alpha_composite(im, _fade_rgba(LAYERS["cancel_arrows"], float(p_arr)))
                if p_x1 > 0:
                    im = Image.alpha_composite(im, _fade_rgba(LAYERS["x_left"], float(p_x1)))
                if p_x2 > 0:
                    im = Image.alpha_composite(im, _fade_rgba(LAYERS["x_right"], float(p_x2)))
                return _zoom_pan(im, k, 1.0, 1.06, 0.5, 0.48)

        want = int(t_local * self.speed * FPS + 1e-6)
        while self.n < want:
            buf = self.proc.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                break
            self.last = Image.frombytes("RGB", (W, H), buf)
            self.n += 1
        return self.last


def still(name: str, z=(1.0, 1.07)):
    return (HERE / f"{name}.png", z)


def opt_still(name: str, z=(1.0, 1.07)):
    return (CO / f"{name}.png", z)


def clip(path: Path, fallback: str, speed: float = 1.0, z=(1.0, 1.07)):
    return (path, speed) if path.exists() else still(fallback, z)


T_B021 = round(max(SO.W("B01.2", "change", end=True) + 0.90, SO.W("B02.1", "your") - 0.65), 2)
T_B021_CUT = SO.W("B02.1", "never") - 0.05
T_B031 = SO.W("B03.1")
T_B032 = SO.W("B03.2")
T_B033 = SO.W("B03.3")
T_B034 = SO.W("B03.4")
T_B034B = SO.W("B03.4", "pushes") - 0.10
T_B041 = SO.W("B04.1")
T_B042 = SO.W("B04.2")
T_B051 = SO.W("B05.1")
T_B051_BP = T_B051 + 3.00
T_B051_HERO = SO.W("B05.1", "outside") - 0.15
T_B052 = SO.W("B05.2")
T_B052_SHOE = SO.W("B05.2", "standing") - 0.15
T_B052_CAN = SO.W("B05.2", "cancels") - 0.45
T_B052_COMP = SO.W("B05.2", "only") - 0.10
T_B061 = SO.W("B06.1")
T_B061_BAL = SO.W("B06.1", "tell") - 0.10

PLAN = [
    (0.00, clip(CO / "B011_opt.mp4", "hero_s01", speed=1.0)),
    (T_B021, clip(CO / "B021_opt.mp4", "key_B02_1_a", speed=1.0)),
    (T_B021_CUT, ("media:sketch_hover_B021", None)),
    (T_B031, clip(CO / "B031_opt.mp4", "key_B03_1_b", speed=1.0)),
    (T_B032, ("media:notebook_bottle_B032", None)),
    (T_B033, ("media:notebook_lift_B033", None)),
    (T_B034, ("media:split_bridge_B034", None)),
    (T_B034B, clip(CO / "B034b_opt.mp4", "key_B03_4_b", speed=1.0)),
    (T_B041, clip(CO / "B041_opt.mp4", "hero_s04", speed=1.0)),
    (T_B042, clip(CO / "B042_opt.mp4", "key_B04_2_b", speed=1.0)),
    (T_B051, clip(CO / "B051_opt.mp4", "key_B05_1_b", speed=1.0)),
    (T_B051_BP, ("media:notebook_steel_B051", None)),
    (T_B051_HERO, clip(CO / "B051c_opt.mp4", "key_B05_1_b", speed=1.0)),
    (T_B052, ("anim:B05_2_sys", None)),
    (T_B052_SHOE, clip(CO / "B052b_opt.mp4", "key_B05_2_b", speed=1.0)),
    (T_B052_CAN, ("anim:B05_2_cancel", None)),
    (T_B052_COMP, clip(CO / "B052c_opt.mp4", "key_B05_2_c", speed=1.0)),
    (T_B061, clip(CO / "B061_opt.mp4", "key_B06_1_a", speed=1.0)),
    (T_B061_BAL, clip(CO / "B062_opt.mp4", "hero_s04", speed=1.0)),
]


def _norm_cap(word: str) -> str:
    return re.sub(r"[^\w',]", "", word.lower()).strip(",")


def _no_glass_painter(keywords: list[str]):
    import manimgx_fonts

    sz, pad_x, pad_top, pad_bot = 54, 24, 18, 18
    font = ImageFont.truetype(str(Path(manimgx_fonts.__file__).parent / "NotoSans[wght].ttf"), sz)
    font.set_variation_by_axes([600])
    keys = {_norm_cap(k) for k in keywords}
    asc = -font.getbbox("Hbdhl", anchor="ls")[1]
    desc = font.getbbox("gpqy", anchor="ls")[3]
    gold, white = (255, 194, 77), (255, 255, 255)
    outline_col = (18, 15, 12, 242)

    @lru_cache(maxsize=None)
    def render_line(text: str) -> Image.Image:
        w = round(font.getlength(text)) + 2 * pad_x
        h = pad_top + asc + desc + pad_bot
        shadow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ds = ImageDraw.Draw(shadow)
        before = ""
        for word in text.split():
            x0 = pad_x + font.getlength(before)
            ds.text((x0 + 2, pad_top + asc + 4), word, font=font, anchor="ls",
                    fill=(0, 0, 0, 175), stroke_width=6, stroke_fill=(0, 0, 0, 175))
            before += word + " "
        shadow = shadow.filter(ImageFilter.GaussianBlur(5))

        fg = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        df = ImageDraw.Draw(fg)
        before = ""
        for word in text.split():
            x0 = pad_x + font.getlength(before)
            df.text((x0, pad_top + asc), word, font=font, anchor="ls",
                    fill=gold if _norm_cap(word) in keys else white,
                    stroke_width=5, stroke_fill=outline_col)
            before += word + " "
        return Image.alpha_composite(shadow, fg)

    return render_line


def _clean_cap_word(w: str) -> str:
    w = w.replace("—", ",").replace("–", ",").replace("--", ",")
    return re.sub(r",+", ",", w).strip()


def _overlay_no_glass(src: Path, dst: Path, beats: list[dict], look, keywords: list[str], fps: int) -> Path:
    """Burn clean outlined+shadowed pop captions with ZERO frosted glass box and ZERO em-dashes."""
    pop_from, pop_time, overshoot, hold = 0.72, 0.24, 2.2, 0.6
    lines = []
    for b in beats:
        ws = [N(text=_clean_cap_word(w[0]), start=w[1], end=w[2]) for w in b["words"] if _clean_cap_word(w[0]) not in ("", ",")]
        lines += [(c[0].start, c[-1].end, " ".join(w.text for w in c)) for c in chunks(ws, look.captions)]
    lines.sort()
    painter = _no_glass_painter(keywords)
    area = layout.CAPTION
    cx, cy, maxw = (area.l + area.r) / 2, 1460, area.r - area.l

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
        if lines and lines[i][0] <= t < lines[i][1] + hold:
            frame = Image.frombytes("RGBA", (W, H), buf)
            im = painter(lines[i][2])
            x = min(max((t - lines[i][0]) / pop_time, 0), 1) - 1
            z = pop_from + (1 - pop_from) * (1 + (overshoot + 1) * x ** 3 + overshoot * x ** 2)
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


def main() -> None:
    master_wav = B / "master_optimized.wav"
    if not master_wav.exists() or abs(sf.info(master_wav).duration - DUR) > 0.1:
        SO.build_master(DUR, master_wav)

    base = B / "full_base_optimized.mp4"
    final = B / "beaker-scale_full_optimized.mp4"
    enc = subprocess.Popen(
        [ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-i", str(master_wav), "-map", "0:v", "-map", "1:a",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", str(DUR), str(base)],
        stdin=subprocess.PIPE,
    )

    i = 0
    cur = Source(*PLAN[0][1])
    for f in range(int(round(DUR * FPS))):
        t = f / FPS
        while i + 1 < len(PLAN) and t >= PLAN[i + 1][0] - 1e-6:
            i += 1
            cur = Source(*PLAN[i][1])
        end = PLAN[i + 1][0] if i + 1 < len(PLAN) else DUR
        img = cur.frame(t - PLAN[i][0], end - PLAN[i][0], t)
        enc.stdin.write(img.tobytes())
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("encode failed")

    beats = [{"beat": b["beat"], "words": b["words"]} for b in SO.BEATS]
    _overlay_no_glass(base, final, beats, LOOK, KEYWORDS, FPS)

    lines = []
    for b in beats:
        ws = [N(text=_clean_cap_word(w), start=a, end=e) for w, a, e in b["words"] if _clean_cap_word(w) not in ("", ",")]
        lines += [
            (c[0].start, c[-1].end, " ".join(w.text for w in c))
            for c in chunks(ws, LOOK.captions)
        ]
    fmt = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t * 1000) % 1000)
    srt_text = "".join(f"{k}\n{fmt(a)} --> {fmt(e)}\n{s}\n\n" for k, (a, e, s) in enumerate(lines, 1))
    assert "—" not in srt_text and "–" not in srt_text and "--" not in srt_text.replace("-->", ""), "Em-dashes found in SRT!"
    D = V / "deliver"
    (D / "captions_optimized.srt").write_text(srt_text)

    subprocess.run(
        [ffmpeg(), "-v", "error", "-y", "-i", str(final),
         "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
         "-c:a", "copy", "-movflags", "+faststart", str(D / "youtube_optimized.mp4")],
        check=True,
    )
    (D / "instagram_optimized.mp4").write_bytes((D / "youtube_optimized.mp4").read_bytes())
    print("done", D / "youtube_optimized.mp4", f"DUR={DUR:.2f}s")


if __name__ == "__main__":
    main()
