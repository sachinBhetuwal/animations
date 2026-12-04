"""The whole video, timed to board/timings.json: python board/film.py [t ...]

No arguments → board/film_draft.mp4 with sound/draft.wav. Times → board/film_strip.png.
"""

from __future__ import annotations

import json
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))

import motion as M  # noqa: E402
import notecaps  # noqa: E402
import explain as E  # noqa: E402
from explain import C0, ORBIT, EARTH_AT, SUN_R, RED, ORANGE, FAINT, BLUE, polar  # noqa: E402
from motion import FPS, OUT_SIZE, back_out, ease, planet, ramp, seed, trail  # noqa: E402
from ink import INK, NOTO, WD, Canvas, P, T, ell, smooth  # noqa: E402
import cast as C  # noqa: E402
import props as R  # noqa: E402

TM = json.loads((HERE / "timings.json").read_text())
B = TM["beats"]
END = TM["length"]


def w(beat, i):
    """Start of word i in a beat."""
    return B[beat]["words"][i][1]


def we(beat, i):
    return B[beat]["words"][i][2]


# ---- the opening, retimed to the voice
M.COLLAPSE = (w("B01.1", 3), w("B01.1", 6) + 0.25)
M.MERCURY_IN = (w("B01.2", 5) - 0.12, w("B01.2", 5) + 0.55)
M.VENUS_IN = (w("B01.2", 6) - 0.08, w("B01.2", 6) + 0.6)
M.EARTH_IN = (w("B01.2", 7), w("B01.2", 10) + 0.3)
M.ASK = w("B01.2", 10)
M.NOPE = w("B02.1", 0)
M.BACK = (M.NOPE + 0.3, M.NOPE + 0.75)
M.X_OUT = (B["B02.2"]["start"] - 0.3, B["B02.2"]["start"] + 0.1)
M.TRAIL_OUT = (M.NOPE + 0.55, M.NOPE + 0.95)
M.INNER = tuple(row[:5] + (span,) + row[6:] for row, span in zip(M.INNER, (M.MERCURY_IN, M.VENUS_IN)))

NEWTON = (w("B02.2", 10) - 0.12, B["B03.1"]["start"])
HIT = w("B02.2", 12) + 0.05
ICE = (B["B04.1"]["start"], B["B04.2"]["start"])
DARK = w("B04.1", 8)
FREEZE = w("B04.1", 11)
NAH = w("B04.2", 3)
WIPE = (END - 0.6, END - 0.04)  # a fresh page slides over: back to frame 0

# captions: (beat, first word, last word, gold words)
CAPS = (("B01.1", 0, 7, ()), ("B01.2", 0, 4, ("sucks",)), ("B01.2", 5, 6, ()), ("B01.2", 7, 10, ()), ("B02.1", 0, 0, ("nope",)),
        ("B02.2", 0, 3, ("suck",)), ("B02.2", 4, 8, ("pull",)), ("B02.2", 9, 12, ("gravity",)),
        ("B03.1", 0, 4, ("pull",)), ("B03.1", 5, 8, ()), ("B03.1", 9, 14, ()),
        ("B03.2", 0, 3, ()), ("B03.2", 4, 8, ("tiny",)), ("B03.3", 0, 4, ()), ("B03.3", 5, 7, ()),
        ("B04.1", 0, 3, ()), ("B04.1", 4, 5, ()), ("B04.1", 6, 11, ("freeze",)),
        ("B04.2", 0, 2, ()), ("B04.2", 3, 3, ("nah",)))


def captions():
    """(start, stop, [(word, spoken at, highlighted)]) for the notebook captions."""
    out = []
    for i, (bid, a, b, keys) in enumerate(CAPS):
        words = [(x[0], x[1], x[0].strip(".,?!").lower() in keys) for x in B[bid]["words"][a:b + 1]]
        start = 0.0 if i == 0 else w(bid, a) - 0.04
        stop = w(CAPS[i + 1][0], CAPS[i + 1][1]) - 0.04 if i + 1 < len(CAPS) else WIPE[0] + 0.1
        if i == 0:  # frame 0 already shows the first word
            words[0] = (words[0][0], -1.0, words[0][2])
        out.append((start, stop, words))
    return out


CAPTIONS = captions()


def pop(t, at, d=0.3, k=2.4):
    return max(back_out(ramp(t, at, at + d), k), 0.0) if t >= at else 0.0


# ---------------------------------------------------------------- shared diagram parts

def field(c, t, start):
    """The pull at each distance (same shapes as the stills), growing in ring by ring."""
    n = 0
    for ring, (r, turn) in enumerate(((230.0, 7.0), (326.0, 29.5))):
        for k in range(8):
            deg = turn + 45 * k
            if abs((deg - EARTH_AT + 180) % 360 - 180) < 16 and r > 300:
                continue
            g = ease(ramp(t, start + ring * 0.25 + k * 0.025, start + ring * 0.25 + k * 0.025 + 0.3))
            if g > 0.12:
                half = E.pull(r) / 2
                seed(c, 100 + n)
                E.arrow(c, polar(r + half, deg), polar(r + half - 2 * half * g, deg), E.CYAN, 9 if r < 300 else 7)
            n += 1


def earth_on_orbit(c, deg, arrow=1.0, label=True, ghosts=True, color=INK):
    if ghosts:
        seed(c, 4)
        for k, back in enumerate((22, 14, 7)):
            c.flat(ell(*polar(ORBIT, deg + back), 22 + 4 * k), BLUE, 0.16 + 0.1 * k)
    at = polar(ORBIT, deg)
    if arrow > 0.12:
        seed(c, 8)
        E.arrow(c, polar(ORBIT - 38, deg), polar(ORBIT - 38 - E.pull(ORBIT) * arrow, deg), RED, 11)
    seed(c, 6)
    E.earth(c, at)
    if label is True:
        label = 1.0
    if label > 0.03:
        seed(c, 7)
        c.text("Earth", min(at[0], 975), at[1] - 68, 42, color, alpha=label)
    return at


def row(c, y, name, value, a, tick=0.0, slide=0.0):
    if a <= 0.02:
        return
    seed(c, 200 + int(y))
    c.text(name, 290 - slide, y, 44, FAINT, alpha=a)
    c.text(value, 620 + slide, y, 48, alpha=a)
    c.line(P((170, y + 36), (910, y + 36)), 2.5, FAINT, alpha=0.55 * a, jitter=0.5, passes=1)
    if tick > 0.05:
        t = T(900, y - 4, tick)
        c.line(t(P((-18, 0), (-5, 15), (24, -20))), 8, (50, 140, 70), jitter=0.4, passes=1)


def orbit(c, color=FAINT):
    seed(c, 1)
    E.dashed(c, ell(*C0, ORBIT, n=240), 4.5, color)


# ---------------------------------------------------------------- scenes

def s_pull(t):
    """Black holes don't suck. They just pull."""
    c = Canvas(dy=0)
    seed(c, 2)
    morph = ramp(t, B["B02.2"]["start"], B["B02.2"]["start"] + 0.5)
    c.line(ell(*C0, ORBIT, a0=EARTH_AT, a1=EARTH_AT - 360, n=240), 6, INK, alpha=0.94 * (1 - morph * 0.65), jitter=0.5, passes=1, taper=False)
    M.sun_and_hole(c, t)
    for i, (r, size, color, a0, speed, *_rest) in enumerate(M.INNER):
        a = 1 - ramp(t, B["B02.2"]["start"], B["B02.2"]["start"] + 0.5)
        if a > 0.05:
            seed(c, 40 + i)
            E.dashed(c, ell(*C0, r, n=200), 3, alpha=0.55 * a)
            if size * a > 8:
                seed(c, 60 + i)
                planet(c, polar(r, a0 - speed * t), size * a, color)
    # "suck": streaks like a vacuum, which get struck out and vanish
    on = ramp(t, w("B02.2", 0), w("B02.2", 0) + 0.25) * (1 - ramp(t, we("B02.2", 3) + 0.05, we("B02.2", 3) + 0.3))
    if on > 0.03:
        for k in range(12):
            u = (t * 1.7 + k * 0.083) % 1.0
            deg = 30 * k + 12
            r = 235 - 160 * u
            seed(c, 300 + k)
            c.line(np.array([polar(r + 55 * s, deg - 26 * s * (1 - u)) for s in np.linspace(0, 1, 8)]), 6, (110, 70, 170),
                   alpha=on * np.sin(np.pi * u), jitter=0.4, passes=1)
        strike = ease(ramp(t, w("B02.2", 3), w("B02.2", 3) + 0.18))
        if strike > 0.05:
            seed(c, 320)
            a_, b_ = C0 + (-190, 165), C0 + (190, -165)
            c.line(P(a_, a_ + (b_ - a_) * strike), 22, RED, alpha=on, jitter=1.6, passes=2)
    deg = EARTH_AT - M.EARTH_SPEED * (t - M.BACK[1])
    grow = pop(t, w("B02.2", 8) - 0.05, 0.35, 2.0)
    at = polar(ORBIT, deg)
    earth_on_orbit(c, deg, arrow=0.0)
    if grow > 0.05:
        seed(c, 9)
        tail, head = polar(ORBIT - 44, deg), polar(ORBIT - 44 - (ORBIT - 194) * min(grow, 1.12), deg)
        E.arrow(c, tail, head, RED, 20)
        seed(c, 10)
        beside = np.array((np.sin(np.radians(deg)), -np.cos(np.radians(deg)))) * 96  # clear of the arrow
        c.text("pull", *(polar(268, deg) + beside), max(int(70 * min(grow, 1.1)), 8), RED, -20)
    return c


def s_newton(t):
    """Gag one: plain OLD gravity."""
    c = Canvas(dy=0)
    seed(c, 1)
    c.line(smooth(P((-30, 1262), (300, 1240), (620, 1258), (1110, 1236))), 6)
    hit = t >= HIT
    since = max(t - HIT, 0.0)
    rock = 4.5 * np.sin((t - NEWTON[0]) * 5.2) if not hit else 7.5 * np.exp(-since * 1.6) * np.cos(since * 9) - 1.5
    s = 1.2
    base = np.array((530.0, 600.0 + 540 * s))
    a = np.radians(rock)
    o = base - np.array((-np.sin(a) * 540 * s, np.cos(a) * 540 * s))
    tf = T(o[0] + rock * 5, o[1], s, rock)
    seed(c, 11)
    R.rocking_chair(c, tf)
    seed(c, 12)
    C.newton_leg(c, tf, (-46, 306), (-92, 392), (-96, 500), -1)
    C.newton_leg(c, tf, (52, 306), (112, 384), (96, 496))
    seed(c, 13)
    C.newton_coat(c, tf)
    C.sleeve(c, tf, ((-80, 140), (-150, 214), (-96, 262)))
    seed(c, 14)
    shock = hit and since < 0.42
    squash = 14 * np.exp(-since / 0.09) if hit else 0.0
    head = T(*tf((0, squash)), s, rock)
    face = "shock" if shock else "smug"
    look = (0.8, -0.3) if hit and not shock else ((0.0, 0.0) if shock else (0.0, 0.35))
    C.newton_head(c, head, wigged=not hit or since < 0.07, face=face, look=look)
    seed(c, 15)
    lift = ease(ramp(t, HIT + 0.42, HIT + 0.68))
    rest = np.array(((82.0, 142), (150, 214), (96, 262)))
    point = np.array(((82.0, 142), (178, 150), (210, 70)))
    arm = rest + (point - rest) * lift
    C.sleeve(c, tf, [tuple(v) for v in arm], point=(262, -18) if lift > 0.9 else None)
    seed(c, 16)
    R.rocking_chair(c, tf, front=True)
    if hit and since >= 0.07:  # the wig takes off
        u = ramp(since, 0.07, 0.5)
        top = np.array((55.0, -215.0))  # pops clear of the face first
        pos = top + (np.array((285.0, -190.0)) - top) * ease(u) + np.array((0.0, -90.0)) * np.sin(np.pi * u)
        seed(c, 17)
        fall = max(since - 0.5, 0) * 55
        C.wig(c, T(*(tf(tuple(pos)) + (0, fall)), s * (0.8 - 0.25 * ease(u)), 38 * ease(u) + 25 * np.sin(since * 9) * u))
        if since < 0.55:
            seed(c, 18)
            R.star(c, *tf((10, -124)), 66 * min(pop(t, HIT, 0.14, 3.0), 1.2) * (1 - ramp(since, 0.35, 0.55)) + 1, rot=12 + since * 160)
    # the apple: falls, bonks, bounces up and left, then hangs
    start, strike, rest_ = tf((-8, -640)), tf((-6, -172)), tf((-150, -250))
    if not hit:
        u = ramp(t, HIT - 0.55, HIT) ** 2
        at = start + (strike - start) * u
        spin = -10
    else:
        u = ease(ramp(since, 0, 0.38))
        at = strike + (rest_ - strike) * u + np.array((0.0, -70.0)) * np.sin(np.pi * u) + (0, max(since - 0.6, 0) * 40)
        spin = -10 - 18 * u
    if t >= HIT - 0.55:
        seed(c, 19)
        R.apple(c, *at, 70, spin)
        pull = pop(t, HIT + 0.35, 0.3, 2.0)
        if pull > 0.1:
            seed(c, 20)
            E.arrow(c, at + (-6, 84), at + (-6, 84 + 132 * min(pull, 1.1)), RED, 14)
    return c


def s_sun(t):
    """The Sun's pull, then the collapse with every outside arrow standing still, then one lap."""
    c = Canvas(dy=0)
    b1, b2, b3 = "B03.1", "B03.2", "B03.3"
    t0 = B[b1]["start"]
    shrink = (w(b2, 4), w(b2, 8) + 0.2)
    u = ease(ramp(t, *shrink))
    r = SUN_R * (1 - u) + 12 * u
    appear = pop(t, t0, 0.45, 1.6)
    field(c, t, t0 + 0.2)
    ghost = ramp(t, shrink[0] + 0.15, shrink[0] + 0.45) * (1 - ramp(t, w(b3, 0), w(b3, 0) + 0.4))
    if ghost > 0.03:
        seed(c, 30)
        E.dashed(c, ell(*C0, SUN_R, n=110), 4, (206, 132, 30), alpha=0.9 * ghost)
        seed(c, 31)
        named = ghost * ramp(u, 0.8, 0.97)
        if named > 0.03:
            c.text("old Sun's", C0[0], C0[1] - 94, 32, (170, 104, 20), alpha=named)
            c.text("edge", C0[0], C0[1] - 56, 32, (170, 104, 20), alpha=named)
    if u < 1:
        rr = r * min(appear, 1.15)
        if rr > 4:
            seed(c, 10)
            c.glow(*C0, rr * 1.35, (255, 196, 70), 0.4 * (1 - u))
            c.shape(ell(*C0, rr), ORANGE, 0.9, 6, jitter=0.5)
            c.glow(C0[0] - rr * 0.27, C0[1] - rr * 0.32, rr * 0.38, (255, 230, 140), 0.7 * (1 - u))
            if u > 0:
                c.flat(ell(*C0, rr), (16, 10, 28), ease(ramp(u, 0.35, 1.0)))
            if u < 0.3:
                c.text("Sun", C0[0], C0[1], max(int(62 * rr / SUN_R), 8), alpha=1 - u / 0.3)
    if u > 0.97:
        k = pop(t, shrink[1] - 0.05, 0.35, 3.0)
        seed(c, 32)
        c.glow(*C0, 44 * max(k, 0.3), (110, 70, 170), 0.75)
        c.dot(*C0, 12 * (1 + 0.8 * max(1 - k, 0)), (16, 10, 28))
        lab = ramp(t, shrink[1], shrink[1] + 0.25) * (1 - ramp(t, w(b3, 0), w(b3, 0) + 0.4))
        if lab > 0.03:
            c.line(P(C0 + (0, 26), C0 + (0, 52)), 3.5, passes=1, jitter=0.3, alpha=lab)
            c.text("black hole", C0[0], C0[1] + 78, 34, alpha=lab)
    orbit(c)
    lap = ramp(t, w(b3, 0), B[b3]["end"] - 0.15)
    if t < w(b3, 0):
        deg = EARTH_AT + 4 * (w(b3, 0) - t)
    else:
        deg = EARTH_AT - 360 * (0.5 * lap + 0.5 * ease(lap))
    if lap > 0.01:  # the lap so far, inked
        seed(c, 33)
        c.line(ell(*C0, ORBIT, a0=EARTH_AT, a1=deg, n=240), 6, INK, jitter=0.5, passes=1, taper=False)
    # a thin ruler from the middle to Earth while "how far away" is said
    ruler = ramp(t, w(b1, 10), w(b1, 12)) * (1 - ramp(t, B[b1]["end"] - 0.2, B[b1]["end"] + 0.2))
    if ruler > 0.05:
        seed(c, 34)
        end = polar(ORBIT - 36, EARTH_AT + 4 * (w(b3, 0) - t))
        side = np.array((0.62, 0.79)) * 66
        a_, b_ = C0 + side, C0 + side + (end - C0) * ruler
        c.line(P(a_, b_), 4, INK, passes=1, jitter=0.3)
        for q in (a_, b_):
            c.line(P(q - side * 0.5, q + side * 0.5), 4, INK, passes=1, jitter=0.3)
    for i, (rr, size, color, a0, speed, *_rest) in enumerate(M.INNER):
        back = pop(t, w(b3, 0) + 0.12 * i, 0.35, 2.6)
        if back > 0.1:
            seed(c, 40 + i)
            E.dashed(c, ell(*C0, rr, n=200), 3, alpha=0.55 * min(back, 1))
            seed(c, 60 + i)
            planet(c, polar(rr, a0 - speed * 3.2 * (t - w(b3, 0))), size * back, color)
    throb = 1 + 0.45 * np.exp(-((t - w(b1, 2) - 0.1) / 0.16) ** 2)
    away = abs((deg - EARTH_AT + 180) % 360 - 180)  # the name steps aside during the lap
    earth_on_orbit(c, deg, arrow=ease(ramp(t, t0 + 0.2, t0 + 0.55)) * throb, label=float(np.clip(1 - (away - 15) / 20, 0, 1)))
    # the two facts, written when named, ticked once the Sun is small
    out = ramp(t, w(b3, 0), w(b3, 0) + 0.35)
    nod = lambda at: 14 * np.exp(-((t - at) / 0.14) ** 2)
    row(c, 1190, "mass", "1 Sun", ramp(t, w(b1, 6) - 0.05, w(b1, 6) + 0.2) * (1 - out),
        pop(t, shrink[1] + 0.15, 0.3, 3.0), nod(w(b2, 1) + 0.1))
    row(c, 1262, "distance", "93 million miles", ramp(t, w(b1, 11) - 0.05, w(b1, 11) + 0.2) * (1 - out),
        pop(t, shrink[1] + 0.35, 0.3, 3.0), nod(w(b2, 3) + 0.1))
    row(c, 1226, "one lap", "365 days", ramp(t, w(b3, 2), w(b3, 2) + 0.3), pop(t, w(b3, 7), 0.3, 3.0))
    return c


def s_ice(t):
    """Gag two: lights out, and the two of us freeze."""
    c = Canvas(dy=-84)
    dark = ease(ramp(t, DARK - 0.05, DARK + 0.35))
    iced = t >= FREEZE
    since = max(t - FREEZE, 0.0)
    c.tone((30, 44, 104), 0.9 * dark)
    if dark > 0.05:
        c.glow(540, 850, 560, (60, 110, 190), 0.4 * dark, 620)
    sunny = 1 - ramp(t, DARK - 0.25, DARK + 0.05)
    if sunny > 0.05:  # a small Sun that goes out
        seed(c, 40)
        c.glow(540, 330, 120 * sunny, (255, 196, 70), 0.5 * sunny)
        c.shape(ell(540, 330, 66 * (0.3 + 0.7 * sunny)), ORANGE, 0.9, 6, jitter=0.4)
    seed(c, 41)
    ground = smooth(P((-30, 1250), (300, 1226), (620, 1244), (1110, 1220)))
    c.wash(np.vstack([ground, (1110, 2000), (-30, 2000)]), tuple(np.array((222, 196, 150)) * (1 - dark) + np.array((150, 190, 240)) * dark), 0.5, edge=0.4)
    c.line(ground, 7)
    worry = t >= w("B04.1", 3)
    bob = 0 if iced else 5 * np.sin(t * 7)
    for i, (x, y, k, hair, shirt) in enumerate(((300, 900, 1.4, "tuft", (222, 66, 52)), (792, 945, 1.22, "cap", (238, 160, 20)))):
        seed(c, 50 + i)
        yy = y - 100 + (bob if i == 0 else -bob)
        me = ramp(t, w("B04.1", 4) - 0.08, w("B04.1", 4) + 0.15)
        if hair == "tuft":
            wave = ramp(t, w("B04.1", 1) - 0.1, w("B04.1", 1) + 0.1) * (1 - ramp(t, w("B04.1", 3), w("B04.1", 3) + 0.2))
            left = np.array(((-62.0, 40), (-78, 96))) * (1 - wave) + np.array(((-76.0, -6), (-104, -62 + 10 * np.sin(t * 18)))) * wave
            C.person(c, T(x, yy, k), arms=([tuple(v) for v in left], ((78, 40), (60, -6))),
                     face="scared" if worry else "smile", hair=hair, shirt=shirt, look=(np.sin(t * 5) * 0.8, 0) if iced else (0.5, 0))
            C.coffee_mug(c, x + 130, yy - 8, 1.1, -28 * ramp(t, DARK, FREEZE), steam=not iced)
            if t > DARK + 0.2:
                g = ramp(t, DARK + 0.2, FREEZE)
                p = smooth(P((x + 114, yy - 48), (x + 74, yy - 104), (x + 46, yy - 80), (x + 62, yy - 56), (x + 86, yy - 56), (x + 106, yy - 24)), True)
                c.shape((p - (x + 108, yy - 38)) * g + (x + 108, yy - 38), (150, 90, 50), 0.9, 4)
        else:
            right = np.array(((66.0, 40), (80, 96)))
            right = right * (1 - me) + np.array(((70.0, 56), (8, 36))) * me
            up = ramp(t, w("B04.1", 10) - 0.05, FREEZE)
            right = right * (1 - up) + np.array(((66.0, -4), (104, -66))) * up
            leftm = np.array(((-66.0, 40), (-80, 96))) * (1 - up) + np.array(((-66.0, -4), (-104, -66))) * up
            C.person(c, T(x, yy, k), arms=([tuple(v) for v in leftm], [tuple(v) for v in right]),
                     face="o" if worry else "smile", hair=hair, shirt=shirt, look=(-np.sin(t * 5) * 0.8, 0) if iced else (-0.5, 0))
    c.tone((160, 196, 255), 0.35 * dark)
    for i, (x, y, k, rw, rh, sd) in enumerate(((300, 905, 1.4, 245, 345, 2), (792, 950, 1.22, 220, 300, 6))):
        at = FREEZE + 0.07 * i
        s = pop(t, at, 0.22, 2.2)
        if s > 0.1:
            seed(c, 60 + i)
            R.ice(c, x, y, rw * min(s, 1.08), rh * min(s, 1.08), sd)
            for d in (-1, 1):
                look = (np.sin(t * 5) * 0.8 * (1 if i == 0 else -1), 0.0)
                C.eye(c, x + d * 19.5 * k, y - 100 * 1 - 53 * k + (0 if i == 0 else 0), 14 * k, look=look, pupil=0.34, w=4)
    if dark > 0.5:
        g = np.random.default_rng(6)
        for n, (x, y) in enumerate(((110, 300), (300, 220), (455, 420), (610, 300), (900, 250), (990, 520), (760, 480), (90, 480), (545, 640), (570, 1140), (200, 400), (860, 400))):
            size = g.uniform(13, 26)
            seed(c, 400 + n)
            yy = y + ((t - DARK) * (28 + n * 3)) % 90
            R.flake(c, x + 8 * np.sin(t * 2 + n), yy, size * ramp(t, DARK + n * 0.05, DARK + 0.4 + n * 0.05) + 0.5)
    return c


def s_nah(t):
    """Still going around in the dark."""
    c = Canvas(dy=0)
    c.tone((30, 44, 104), 0.9)
    c.glow(*C0, 480, (60, 90, 180), 0.35)
    g = np.random.default_rng(3)
    for _ in range(34):
        c.dot(g.uniform(50, 1030), g.uniform(150, 1290), g.uniform(2.0, 5.5), (240, 244, 255), g.uniform(0.5, 1.0))
    pale, rose = (196, 212, 244), (255, 120, 100)
    orbit(c, pale)
    deg = EARTH_AT - 15 * (t - ICE[1] - 1.2)
    # the guess comes back as a ghost, and is waved off
    g = ramp(t, w("B04.2", 1) - 0.05, w("B04.2", 2) + 0.25)
    gone = ramp(t, NAH, NAH + 0.35)
    if g > 0.03 and gone < 1:
        seed(c, 3)
        trail(c, ORBIT, deg, 0.62 * ease(g), 480, 7, 1 - gone, rose)
        seed(c, 5)
        c.text("?", 190, 330, max(int(170 * pop(t, w("B04.2", 2), 0.25, 2.8)), 8), rose, -10, alpha=1 - gone)
        strike = ease(ramp(t, NAH, NAH + 0.14))
        if strike > 0.05:
            seed(c, 9)
            a_, b_ = np.array((150.0, 420.0)), np.array((255.0, 245.0))
            c.line(P(a_, a_ + (b_ - a_) * strike), 18, rose, alpha=1 - ramp(t, NAH + 0.4, NAH + 0.7), jitter=1.4)
    seed(c, 12)
    c.glow(*C0, 96, (170, 120, 240), 0.8)
    c.dot(*C0, 12, (6, 2, 14))
    c.line(ell(*C0, 15), 3, (210, 180, 255), jitter=0.2, passes=1)
    seed(c, 4)
    for k, back in enumerate((22, 14, 7)):
        c.flat(ell(*polar(ORBIT, deg + back), 22 + 4 * k), pale, 0.16 + 0.1 * k)
    at, size = polar(ORBIT, deg), 40.0
    seed(c, 6)
    E.earth(c, at, size)
    seed(c, 7)  # frost
    c.flat(ell(*at, size), (214, 236, 255), 0.55)
    c.line(ell(*at, size + 2), 5, (236, 248, 255), jitter=0.4, passes=1)
    for dx, ln in ((-24, 26), (0, 40), (22, 22)):
        c.shape(P(at + (dx - 9, size - 8), at + (dx, size - 4 + ln), at + (dx + 9, size - 8)), (214, 240, 255), 0.95, 3, (236, 248, 255), solid=False)
    seed(c, 8)
    c.text("Earth", min(at[0], 975), at[1] - size - 34, 42, (236, 244, 255))
    return c


SCENES = ((0.0, M.draw), (B["B02.2"]["start"], s_pull), (NEWTON[0], s_newton), (B["B03.1"]["start"], s_sun),
          (ICE[0], s_ice), (ICE[1], s_nah))
FADE = 0.2


def page(fn, t):
    return np.clip(fn(t).a * M.lamp(), 0, 255).astype(np.uint8)


def frame(t):
    i = max(k for k, (start, _) in enumerate(SCENES) if t >= start)
    im = Image.fromarray(page(SCENES[i][1], t))
    since = t - SCENES[i][0]
    if i and since < FADE and SCENES[i][1] is not s_pull:  # short dissolve into the next picture
        prev = Image.fromarray(page(SCENES[i - 1][1], t))
        im = Image.blend(prev, im, ease(since / FADE))
    if t > WIPE[0]:
        u = ease(ramp(t, *WIPE))
        x = int(round(WD * (1 - u)))
        under = np.asarray(im, np.float32)
        under[:, max(x - 60, 0):x] *= np.linspace(1.0, 0.55, x - max(x - 60, 0))[None, :, None]
        if x < WD:
            under[:, x:] = page(M.draw, t - END)[:, :WD - x]
        im = Image.fromarray(under.astype(np.uint8))
    im = im.convert("RGBA")
    notecaps.draw(im, t, CAPTIONS)
    return im.convert("RGB").resize(OUT_SIZE, Image.LANCZOS)


def raw(i):
    return frame(i / FPS).tobytes()


if __name__ == "__main__":
    if len(sys.argv) > 1:
        times = [float(v) for v in sys.argv[1:]]
        cols, wd, h = 8, 270, 480
        rows = (len(times) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * (wd + 10) + 10, rows * (h + 38) + 10), (40, 36, 44))
        d = ImageDraw.Draw(sheet)
        font = ImageFont.truetype(NOTO, 22)
        with Pool(4) as pool:
            for i, im in enumerate(pool.map(frame, times)):
                x, y = 10 + (i % cols) * (wd + 10), 10 + (i // cols) * (h + 38)
                sheet.paste(im.resize((wd, h), Image.LANCZOS), (x, y))
                d.text((x + 4, y + h + 2), f"{times[i]:.2f} s", font=font, fill=(240, 236, 228))
        sheet.save(HERE / "film_strip.png")
    else:
        import imageio_ffmpeg

        out = HERE / "film_draft.mp4"
        audio = ["-i", str(HERE.parent / "sound" / TM.get("audio", "draft.wav"))] if TM.get("voiced") else []
        cmd = [imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % OUT_SIZE,
               "-r", str(FPS), "-i", "-", *audio, "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p",
               *(["-c:a", "aac", "-b:a", "192k", "-shortest"] if audio else []), "-movflags", "+faststart", str(out)]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        total = int(END * FPS)
        with Pool(4) as pool:
            for i, data in enumerate(pool.imap(raw, range(total), chunksize=2)):
                proc.stdin.write(data)
                if i % 150 == 0:
                    print(f"{i}/{total}", flush=True)
        proc.stdin.close()
        proc.wait()
        print(out, proc.returncode, f"{END:.2f} s")
