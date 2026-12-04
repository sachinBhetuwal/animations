"""The soundtrack (sound_bible.md): the "tu tu TUU tu" opening, the fast low pulse the user
picked (B2) for the rest, and two effects.

    PYTHONPATH=<animations> ~/.local/share/uv/tools/manimgx/bin/python videos/braess-paradox/sound/make_beat.py [A1|A2|A3]
    ./vid mix braess-paradox final

Writes build/beat/stem.wav, slam.wav, total.wav, sound/music_automation.toml, sound/sfx_hits.toml
and prints the [mix] bed_db that puts the pulse at its planned level. Stops are rendered here.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sketches as S  # noqa: E402
from sketches import (A_BAR, A_BEAT, B_BEAT, BS, HAT, KICK, N, R, RIM, VD, W, add, bass, db,  # noqa: E402
                      edge, filt, mix, room)

OUT = VD / "build" / "beat"
OPENING = sys.argv[1] if len(sys.argv) > 1 else "A1"
INST, BASE, PULSE = {"A1": (S.pluck, 62, db(-7)), "A2": (S.mallet, 62, db(-8)),
                     "A3": (S.strings, 50, db(-5))}[OPENING]
TOTAL = N / R
time = np.arange(N) / R

# ── the story's moments ─────────────────────────────────────────────────────────────────
D65, D80, D85, BACK = W("B02.4", "65"), W("B04.4", "80"), W("B04.6", "85"), W("B05.1", "65")
SLAM1, SLAM2 = W("B01.1", "closed"), W("B05.1", "close")  # the barriers land
LAND = W("B03.1", "shortcut") + 0.45  # the new road hits the ground (town_world.LAND)
BUILD, TRAP = W("B03.4", "and"), BS("B04.1")
SPLIT, TWENTY = W("B05.1", "split"), W("B05.1", "20")
A_RETURN = TOTAL - 3 * A_BAR  # three bars, from the last line, ending on the seam
B_END = A_RETURN - 0.2

# a gap between two blocks is a stop; the 16th grid restarts on each block's downbeat
BLOCKS = [(BS("B02.1"), W("B02.4", "your")),
          (D65, LAND - 0.77),
          (LAND, W("B04.4", "65", ) + 1.02),  # "That 65 minute trip" ... silence
          (D80, W("B04.6", "that's") - 0.31),
          (D85, W("B04.6", "them") + 0.35),
          (SLAM2, W("B05.1", "back") ),
          (BACK, B_END)]


def part(t):
    """What plays at time t: (bass root, hats, kick steps, rim)."""
    if t < D65:
        return 38, "8", (0,), False                # the town: D, as in the sketch
    if t < BS("B03.1"):
        return 41, "8", (0,), True                 # 65: lifts to F
    if t < LAND:
        return 38, None, (), False                 # "the city builds": bass alone
    if t < BUILD:
        return 41, "8", (0,), True                 # the shortcut
    if t < TRAP:
        return 41, "16" if t > TRAP - 1.25 else "8", (0, 8), True   # everyone follows
    if t < D80:
        return 36, "8", (0, 8, 10), True           # the jam: lower and harder, same pace
    if t < D85:
        return 36, None, (0, 8), False             # after 80: bass and kick
    if t < SLAM2:
        return 36, None, (0,), False
    if t < BACK:                                   # one road less: it fills up again
        return 38, "8", (0,) if t >= SPLIT else (), t >= TWENTY
    return 41, "8", (0, 8), True                   # back to 65: the fullest and warmest


def pulse():
    bus = np.zeros((N, 2), np.float32)
    n_hat = 0
    for t0, t1 in BLOCKS:
        k = 0
        while (t := t0 + k * B_BEAT / 4) < t1 - 0.05:
            s = k % 16
            root, hats, kicks, rim = part(t + 0.01)
            if s % 2 == 0:
                note = root + (12 if s in (6, 14) else 0)
                v = 1.0 if s % 4 == 0 else 0.6
                add(bus, t, bass(note, B_BEAT * 0.42, v), db(-8))
                add(bus, t, bass(note + 24, B_BEAT * 0.3, v), db(-9))
            if hats and (s % 2 == 0 or hats == "16"):
                add(bus, t, HAT[n_hat % 4], db(-8 if s % 4 == 2 else -15 if s % 2 == 0 else -19))
                n_hat += 1
            if s in kicks:
                add(bus, t, KICK[0], db(-5 if s == 0 else -8))
            if rim and s in (4, 12):
                add(bus, t, RIM[s // 12], db(-11))
            k += 1
    wet = room(bus, 0.7, 0.1)
    on = np.zeros(N, np.float32)  # truly dead outside the blocks; no clicks at the edges
    for t0, t1 in BLOCKS:
        a, b = int(t0 * R), int(t1 * R)
        on[a:b] = 1
        f = int(0.025 * R)
        on[b - f:b] = np.linspace(1, 0, f)
    return wet * on[:, None]


def opening_return():
    """Cue A again for the last line: three bars whose end is frame 0, tails wrapped round."""
    spare = int(2.5 * R)
    bus = np.zeros((N + spare, 2), np.float32)
    for bar, up in enumerate((1, 3, 7)):
        t0 = A_RETURN + bar * A_BAR
        for at, ln, semi, vel in ((0.0, 0.42, 0, 0.8), (0.5, 0.42, 0, 0.68), (1.0, 1.35, up, 1.0), (2.5, 0.42, 0, 0.72)):
            add(bus, t0 + at * A_BEAT, INST(BASE + semi, ln * A_BEAT, vel))
        for i, at in enumerate((0.0, 2.0)):
            add(bus, t0 + at * A_BEAT, KICK[i % 2], PULSE)
    wet = room(bus)
    out = wet[:N].copy()
    out[:spare] += wet[N:]
    return out


def under_speech(x, a, b):
    """Loudness of x while the voice speaks, between a and b."""
    sel = (S.mask > 0.5) & (time >= a) & (time < b) & (np.abs(x).max(1) > 1e-5)
    return mix.lufs(x[sel])


def hit(name, d, fade, lp=None, hp=None, onset=0.1):
    """A sample from its onset: the first 10 ms that reach `onset` of its loudest."""
    x = mix.decode_stereo(VD / "assets" / "sfx" / "hits" / name)
    w = int(0.01 * R)
    e = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(w) / w, "same"))
    i = max(int(np.argmax(e > onset * e.max())) - int(0.004 * R), 0)
    x = x[i: i + int(d * R)].copy()
    if lp:
        x = filt(x, "lowpass", lp)
    if hp:
        x = filt(x, "highpass", hp)
    x = edge(x, 0.002, min(fade, len(x) / R - 0.01))
    return x / (np.abs(x).max() + 1e-9)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    a = S.cue_a(INST, BASE, PULSE) + opening_return()
    b = pulse()
    # the opening sits 3.5 dB above the pulse (about 12 and 15.5 dB under the voice)
    a *= db(under_speech(b, BS("B02.1"), B_END) + 3.5 - under_speech(a, 0, S.A_END))
    stem = a + b
    stem *= 0.5 / np.abs(stem).max()
    sf.write(OUT / "stem.wav", stem, R, subtype="FLOAT")

    slam = hit("slam_metal.mp3", 1.3, 0.8, lp=6000, hp=60, onset=0.55)  # the clang, on the landing
    low, knock = hit("sub_short_bass_hit.mp3", 0.9, 0.4), hit("gavel_sub_wood_hit.mp3", 0.4, 0.2, lp=3000)
    total = 0.2 * np.pad(low, ((0, max(len(knock) - len(low), 0)), (0, 0)))
    total[: len(knock)] += knock
    sf.write(OUT / "slam.wav", slam, R, subtype="FLOAT")
    sf.write(OUT / "total.wav", total / np.abs(total).max(), R, subtype="FLOAT")

    head = "# GENERATED by sound/make_beat.py: edit the script, not this file.\n"
    (VD / "sound" / "music_automation.toml").write_text(
        head + '# The stem renders both cues and their stops (sound_bible.md).\n\n[[seg]]\nat = 0.0\n'
        'src = "../build/beat/stem.wav"\nfade_in = 0.0\nfade_out = 0.0\ngain = 0.0\n')
    cues = [("B01.1", "^closed$", "slam", -5.0), ("B05.1", "^close$", "slam", -5.0),
            ("B02.4", "^65$", "total", -2.0), ("B04.4", "^80$", "total", -2.0),
            ("B04.6", "^85$", "total", -2.0), ("B05.1", "^65$", "total", -2.0)]
    (VD / "sound" / "sfx_hits.toml").write_text(head + "".join(
        f'\n[[cue]]\nbeat = "{beat}"\nword = "{word}"\nfile = "../../build/beat/{n}.wav"\ngain = {g}\n'
        for beat, word, n, g in cues))

    whole = mix.lufs(stem[np.abs(stem).max(1) > 1e-4])  # how kit.mix measures the stem
    town = mix.lufs(stem[(time >= BS("B02.1")) & (time < B_END) & (np.abs(stem).max(1) > 1e-4)])
    print(f"opening {OPENING}; set [mix] bed_db = {12.5 + town - whole:.1f}")
    for name, t in (("slam", SLAM1), ("65", D65), ("road lands", LAND), ("80", D80), ("85", D85),
                    ("slam", SLAM2), ("65", BACK), ("opening returns", A_RETURN)):
        print(f"  {t:7.2f}  {name}")
    print("  stops:", ", ".join(f"{t1:.2f}-{t2:.2f}" for (_, t1), (t2, _) in zip(BLOCKS, BLOCKS[1:])))
