"""Motion test of the opening (silent): python board/motion.py [t ...] → board/motion_hook.mp4.

With times given, writes a filmstrip of those moments instead (board/motion_strip.png).
Every element gets its own wobble seed, so lines hold still while things move.
"""

from __future__ import annotations

import subprocess
import sys
from functools import lru_cache
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import explain as E  # noqa: E402
from explain import C0, ORBIT, EARTH_AT, SUN_R, RED, ORANGE, FAINT, BLUE, polar  # noqa: E402
from ink import HT, INK, NOTO, PAPER, WD, Canvas, P, ell, smooth  # noqa: E402

FPS, LENGTH, OUT_SIZE = 30, 8.8, (720, 1280)

# timing (s), paced like the Puck read; the real voice sets the final cut
COLLAPSE = (1.15, 1.95)
MERCURY_IN, VENUS_IN = (3.35, 4.0), (3.95, 4.65)
EARTH_IN = (4.7, 5.95)
ASK = 5.7
NOPE = 7.0
BACK = (7.3, 7.75)
TRAIL_OUT = (8.0, 8.5)
X_OUT = (8.15, 8.6)

CAPTIONS = ((0.0, 2.35, "Say the Sun turns into a black hole.", ()),
            (2.4, 3.33, "So it sucks everything in.", ("sucks",)),
            (3.35, 4.65, "Mercury, Venus...", ()),
            (4.7, NOPE, "and then us, right?", ()),
            (NOPE, LENGTH, "Nope.", ("nope",)))

INNER = (  # orbit radius, size, colour, degrees at t=0, degrees per second, swallowed, name
    (212.0, 19.0, (160, 152, 160), 150.0, 38.0, MERCURY_IN, "Mercury"),
    (302.0, 26.0, (226, 166, 80), 262.0, 22.0, VENUS_IN, "Venus"),
)
EARTH_SPEED = 12.0


def ramp(t, a, b):
    return float(np.clip((t - a) / (b - a), 0, 1))


def ease(u):
    return u * u * (3 - 2 * u)


def back_out(u, k=1.9):
    u -= 1
    return 1 + u * u * ((k + 1) * u + k)


def seed(c, k):
    c.n = k * 1000


def orbit_clock(t):
    """Orbital time: eases to a stop as the Sun squeezes (nothing may answer the guess early)."""
    c0, c1 = COLLAPSE
    if t < c0:
        return t
    u = ramp(t, c0, c1)
    return c0 + (c1 - c0) * (u - u * u / 2)


def spiral(start_r, start_deg, u, turns, end_r=34.0):
    """The guessed fall: round and inward."""
    return polar(start_r * (1 - u) ** 0.85 + end_r * u, start_deg - turns * u)


def trail(c, start_r, start_deg, u, turns, w, alpha, color=RED):
    if u <= 0.02 or alpha <= 0.02:
        return
    s = np.linspace(0, 1, 221)
    path = np.array([spiral(start_r, start_deg, v, turns) for v in s])
    n = int(u * 220)
    for i in range(6, n - 3, 5):
        c.line(path[i:i + 4], w, color, alpha=alpha * 0.9, jitter=0.3, passes=1, taper=False)


def planet(c, at, r, color):
    c.shape(ell(*at, r), color, 0.92, 4.5, jitter=0.35)
    c.dot(at[0] - r * 0.3, at[1] + r * 0.15, r * 0.18, (110, 96, 100), 0.5)


def sun_and_hole(c, t):
    u = ramp(t, *COLLAPSE)
    r = SUN_R * (1 - ease(u)) + 27 * ease(u)
    if u < 1:
        seed(c, 10)
        breathe = 1 + 0.015 * np.sin(t * 5.2) * (1 - u)
        c.glow(*C0, r * 1.35 * breathe, (255, 196, 70), 0.4 * (1 - u))
        c.shape(ell(*C0, r * breathe), ORANGE, 0.9, 6, jitter=0.5)
        c.glow(C0[0] - r * 0.27, C0[1] - r * 0.32, r * 0.38, (255, 230, 140), 0.7 * (1 - u))
        if u > 0:
            c.flat(ell(*C0, r), (16, 10, 28), ease(ramp(u, 0.35, 1.0)))
        if u < 0.35:
            c.text("Sun", C0[0], C0[1], int(62 * (r / SUN_R)), alpha=1 - u / 0.35)
        if u > 0.02:  # squeezing in
            seed(c, 20)
            reach = r + 14
            a = min(u * 5, 1) * (1 - ramp(u, 0.82, 1.0))
            if a > 0.5:
                for k in range(10):
                    E.arrow(c, polar(reach + 62 * a, 36 * k + 10), polar(reach, 36 * k + 10), INK, 7)
    ghost = min(u * 3, 1) * (1 - ramp(t, COLLAPSE[1] + 0.15, COLLAPSE[1] + 0.75))
    if ghost > 0.03:
        seed(c, 30)
        E.dashed(c, ell(*C0, SUN_R, n=110), 4, (206, 132, 30), alpha=0.9 * ghost)
    if u >= 1:
        pop = back_out(ramp(t, COLLAPSE[1], COLLAPSE[1] + 0.35), 3.0)
        gulp = 0.0
        for _, end in (MERCURY_IN, VENUS_IN):
            gulp += 0.35 * np.exp(-((t - end) / 0.09) ** 2)
        c.glow(*C0, 74 * (0.6 + 0.4 * pop + gulp), (110, 70, 170), 0.65)
        c.dot(*C0, 27 * (1 + 0.45 * (1 - pop) + gulp), (16, 10, 28))


def inner_planets(c, t):
    for i, (r, size, color, a0, speed, (t0, t1), name) in enumerate(INNER):
        back = ramp(t, BACK[0] + 0.08 * i, BACK[0] + 0.08 * i + 0.35)
        orbit_a = 0.55 if t < t0 else 0.55 * (1 - ramp(t, t0, t0 + 0.25))
        orbit_a = max(orbit_a, 0.55 * back)
        if orbit_a > 0.03:
            seed(c, 40 + i)
            E.dashed(c, ell(*C0, r, n=200), 3, alpha=orbit_a)
        gone = ramp(t, t1, t1 + 0.4)
        if t0 <= t < NOPE + 0.6:
            seed(c, 50 + i)
            fade = 1.0 if t < NOPE else 0.35 * (1 - ramp(t, NOPE, NOPE + 0.6))
            trail(c, r, a0 - speed * orbit_clock(t0), ease(ramp(t, t0, t1)) if t < t1 else 1.0, 430, 5, fade * (1 - gone))
        if t < t1:
            u = ramp(t, t0, t1) ** 1.5
            at = spiral(r, a0 - speed * orbit_clock(min(t, t0)), u, 430)
            k = 1 - 0.65 * u
        elif back > 0:
            at = polar(r, a0 - speed * t)
            k = max(back_out(back, 2.6), 0.0)
        else:
            continue
        seed(c, 60 + i)
        if size * k > 3:
            planet(c, at, size * k, color)
        label = ramp(t, t0 - 0.05, t0 + 0.12) * (1 - ramp(t, t1 - 0.2, t1))
        if label > 0.02:
            seed(c, 70 + i)
            c.text(name, at[0] + (-8 if i == 0 else 0), at[1] - size - 30, 40, alpha=label)


def earth_state(t):
    """Where Earth is, how big, and its spiral progress."""
    t0, t1 = EARTH_IN
    if t < t0:
        return polar(ORBIT, EARTH_AT + EARTH_SPEED * (orbit_clock(t0) - orbit_clock(t))), 34.0, 0.0
    top = 0.86
    if t < BACK[0]:
        v = ramp(t, t0, t1)
        u = top * ease(v) ** 1.15
        at = spiral(ORBIT, EARTH_AT, u, 560)
        if t > t1:  # teetering on the edge while the viewer guesses
            at = at + np.array((np.sin(t * 38), np.cos(t * 31))) * 3.2 * (1 - ramp(t, NOPE, NOPE + 0.2))
        return at, 34 - 9 * u, u
    home = polar(ORBIT, EARTH_AT)
    if t < BACK[1]:
        v = back_out(ramp(t, *BACK), 1.5)
        tip = spiral(ORBIT, EARTH_AT, top, 560)
        return tip + (home - tip) * v, 26 + 8 * min(v, 1), top
    return polar(ORBIT, EARTH_AT - EARTH_SPEED * (t - BACK[1])), 34.0, top


def draw(t):
    c = Canvas(dy=0)
    if NOPE <= t < NOPE + 0.5:
        k = np.exp(-(t - NOPE) / 0.12) * 20
        c.o = np.array((np.sin(t * 90) * k, np.cos(t * 71) * k * 0.7))
    # Earth's orbit: dashed, hidden away by the guess, then solid after "Nope"
    a = 0.9 * (1 - 0.85 * ramp(t, EARTH_IN[0], EARTH_IN[0] + 0.5))
    seed(c, 1)
    solid = ease(ramp(t, BACK[0], BACK[0] + 0.55))
    if solid < 1:
        E.dashed(c, ell(*C0, ORBIT, n=240), 4.5, alpha=a)
    if solid > 0.01:
        seed(c, 2)
        c.line(ell(*C0, ORBIT, a0=EARTH_AT, a1=EARTH_AT - 360 * solid, n=240), 6, INK, jitter=0.5, passes=1, taper=False)
    at, size, u = earth_state(t)
    seed(c, 3)
    if t >= EARTH_IN[0]:
        trail(c, ORBIT, EARTH_AT, u, 560, 7, 1.0 if t < NOPE + 0.25 else (1 - 0.7 * ramp(t, NOPE + 0.25, NOPE + 0.8)) * (1 - ramp(t, *TRAIL_OUT)))
    sun_and_hole(c, t)
    inner_planets(c, t)
    if t < EARTH_IN[0]:  # where Earth has just been
        seed(c, 4)
        moving = 1 - ramp(t, *COLLAPSE)
        here = EARTH_AT + EARTH_SPEED * (orbit_clock(EARTH_IN[0]) - orbit_clock(t))
        for k, back in enumerate((22, 14, 7)):
            if moving > 0.03:
                c.flat(ell(*polar(ORBIT, here + back), 22 + 4 * k), BLUE, (0.16 + 0.1 * k) * moving)
    if ASK <= t < NOPE + 0.35:
        seed(c, 5)
        pop = back_out(ramp(t, ASK, ASK + 0.3), 2.8)
        wob = -12 + 5 * np.sin((t - ASK) * 7)
        c.text("?", 190, 330, max(int(190 * pop), 10), RED, wob, alpha=1 - ramp(t, NOPE, NOPE + 0.35))
    if t >= NOPE:
        for i, (p0, p1) in enumerate((((250, 480), (800, 980)), ((820, 500), (270, 975)))):
            v = ease(ramp(t, NOPE + 0.15 * i, NOPE + 0.13 + 0.15 * i))
            if v > 0.03:
                seed(c, 80 + i)
                a_, b_ = np.array(p0, float), np.array(p1, float)
                path = smooth(P(a_, (a_ + b_) / 2 + (14, -10), b_), n=40)
                fade = 1 - ramp(t, *X_OUT)
                if fade > 0.02:
                    c.line(path[:max(int(v * len(path)), 2)], 34, RED, alpha=0.94 * fade, jitter=2.2, passes=2)
    seed(c, 6)
    E.earth(c, at, size)
    seed(c, 7)
    c.text("Earth", min(at[0], 975), at[1] - size - 34, 42)
    return c


@lru_cache(None)
def lamp():
    y, x = np.mgrid[0:HT, 0:WD].astype(np.float32)
    r = np.hypot((x - WD * 0.34) / WD, (y - HT * 0.3) / HT)
    k = np.clip(1.11 - 0.52 * r ** 1.4, 0.6, 1.11)
    return np.stack([k * 1.02, k * 0.99, k * 0.93], -1).astype(np.float32)


@lru_cache(None)
def caption_art(text, keys):
    """The glass-pop caption on its own layer, cropped."""
    f = ImageFont.truetype(NOTO, 54)
    f.set_variation_by_axes([600])
    lines, cur = [], ""
    for word in text.split():
        if cur and f.getlength(cur + " " + word) > 760:
            lines.append(cur)
            cur = word
        else:
            cur = (cur + " " + word).strip()
    lines.append(cur)
    over = Image.new("RGBA", (900, 96 * len(lines) + 12), (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    for i, ln in enumerate(lines):
        w = f.getlength(ln)
        x, y = (900 - w) / 2, 14 + i * 96
        d.rounded_rectangle([x - 28, y - 14, x + w + 28, y + 78], 22, fill=(0, 0, 0, 150))
        for word in ln.split():
            gold = word.strip(".,?!").lower() in keys
            d.text((x, y), word, font=f, fill=(255, 204, 51) if gold else (255, 255, 255))
            x += f.getlength(word + " ")
    return over


def frame(t):
    c = draw(t)
    im = Image.fromarray(np.clip(c.a * lamp(), 0, 255).astype(np.uint8)).convert("RGBA")
    for a, b, text, keys in CAPTIONS:
        if a <= t < b:
            art = caption_art(text, keys)
            k = 0.82 + 0.18 * back_out(ramp(t, a, a + 0.18), 2.4) if a > 0 else 1.0
            art2 = art.resize((int(art.width * k), int(art.height * k)), Image.BICUBIC)
            cy = 1348 + art.height / 2
            im.alpha_composite(art2, (int((WD - art2.width) / 2), int(cy - art2.height / 2)))
    return im.convert("RGB").resize(OUT_SIZE, Image.LANCZOS)


def raw(i):
    return frame(i / FPS).tobytes()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        times = [float(v) for v in sys.argv[1:]]
        cols, w, h = 6, 360, 640
        rows = (len(times) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * (w + 12) + 12, rows * (h + 44) + 12), (40, 36, 44))
        d = ImageDraw.Draw(sheet)
        font = ImageFont.truetype(NOTO, 26)
        with Pool(4) as pool:
            for i, im in enumerate(pool.map(frame, times)):
                x, y = 12 + (i % cols) * (w + 12), 12 + (i // cols) * (h + 44)
                sheet.paste(im.resize((w, h), Image.LANCZOS), (x, y))
                d.text((x + 4, y + h + 4), f"{times[i]:.2f} s", font=font, fill=(240, 236, 228))
        sheet.save(HERE / "motion_strip.png")
    else:
        import imageio_ffmpeg

        out = HERE / "motion_hook.mp4"
        cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % OUT_SIZE,
               "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
               "-movflags", "+faststart", str(out)]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        total = int(round(LENGTH * FPS))
        with Pool(4) as pool:
            for i, data in enumerate(pool.imap(raw, range(total), chunksize=2)):
                proc.stdin.write(data)
                if i % 60 == 0:
                    print(f"{i}/{total}", flush=True)
        proc.stdin.close()
        proc.wait()
        print(out, proc.returncode)
