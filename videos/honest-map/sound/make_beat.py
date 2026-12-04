r"""Beat stem for honest-map (sound round 5, see sound_bible.md).

    .\.venv\Scripts\python.exe videos\honest-map\sound\make_beat.py [profile] [--poc]

Sequences sampled one-shots on a 117 BPM grid that RE-ANCHORS on every reveal word (each stop is a
fermata: the beat holds its breath, then the downbeat lands on the word). Renders one stereo WAV the
length of the video, circularly (anything that rings past the last frame wraps onto frame 0), so the
loop seam is sample-exact. Filter moves, stops, tape-stops and the count-in are rendered here; the
mixer only levels and ducks it (a [[seg]] in music_automation.toml).

--poc: build the kit from files already on disk (no snare or taiko on disk: wood knock + crash
burst stands in for the snare, a trimmed drum impact for the taiko). Without --poc it expects the
phase-2 downloads in assets/sfx/beat/ (see sound_bible.md, download request).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from kit import mix  # noqa: E402

R = mix.RATE
VD = ROOT / "videos" / "honest-map"
CIN = VD / "assets" / "sfx" / "cinematic"
BPM = 117.0
B = 60.0 / BPM          # beat 0.5128 s
S16 = B / 4             # 16th 0.1282 s
BAR = 4 * B             # 2.051 s: the time from frame 0 to "164"


# -- samples ------------------------------------------------------------------------------------------
def load(name, a=0.0, d=None, fade=0.02, rate=1.0, rev=False, lp=None, hp=None):
    x = mix.decode_stereo(CIN / name)
    if rate != 1.0:
        i = np.arange(0, len(x) - 1, rate)
        x = np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in range(2)], 1).astype(np.float32)
    if rev:
        x = x[::-1].copy()
    x = x[int(a * R): int((a + d) * R) if d else None].copy()
    if lp or hp:
        from scipy.signal import butter, sosfiltfilt
        if lp:
            x = sosfiltfilt(butter(4, lp, "low", fs=R, output="sos"), x, axis=0).astype(np.float32)
        if hp:
            x = sosfiltfilt(butter(4, hp, "high", fs=R, output="sos"), x, axis=0).astype(np.float32)
    f = int(fade * R)
    if f and len(x) > f:
        x[-f:] *= np.linspace(1, 0, f)[:, None]
    return x / (np.abs(x).max() + 1e-9)   # peak-normalised; kit gains below are relative


def one_tick():
    """The signature TICK: one tick from 'Tick tock clock close up' (Mixkit 1059)."""
    x = mix.decode_stereo(CIN / "clock_tick_close.mp3")
    e = np.abs(x).max(1)
    pk = int(np.argmax(e[: int(1.0 * R)]))
    y = x[max(pk - int(0.004 * R), 0): pk + int(0.09 * R)].copy()
    y[-int(0.02 * R):] *= np.linspace(1, 0, int(0.02 * R))[:, None]
    return y / (np.abs(y).max() + 1e-9)


def rev_swell(x, d):
    """last `d` s of a reversed cymbal: fades in, ends on its loudest point (the drop)."""
    y = x[-int(d * R):].copy()
    y *= np.linspace(0, 1, len(y))[:, None] ** 1.5
    return y / (np.abs(y).max() + 1e-9)


def kit_poc():
    K = load("heart_deep_impact.mp3", 0, 0.42, 0.18) + 0.5 * load("sub_drum_bass_hit.mp3", 0, 0.42, 0.18)
    S = 0.8 * load("gavel_sub_wood_hit.mp3", 0, 0.3, 0.1) + 0.0
    crash = load("cymbal_crash_pd.ogg", 0, 0.22, 0.12, hp=1800)
    S[: len(crash)] += 0.45 * crash[: len(S)]
    knocks = mix.decode_stereo(CIN / "sub_knocking.mp3")
    e = np.abs(knocks).max(1)
    pk = int(np.argmax(e))
    sub = knocks[pk - int(0.01 * R): pk + int(0.3 * R)].copy()
    sub[-int(0.08 * R):] *= np.linspace(1, 0, int(0.08 * R))[:, None]
    return {
        "K": K / np.abs(K).max(),
        "S": S / np.abs(S).max(),
        "T": one_tick(),
        "TK": load("impact_drum_deep.mp3", 0, 0.65, 0.25, rate=1.12),   # taiko stand-in
        "SUB": sub / np.abs(sub).max(),
        "RISER": load("riser_trailer.mp3", lp=1400),
        "REV": rev_swell(load("cymbal_crash_pd.ogg", rev=True, lp=6000, fade=0.0), 1.0),  # reverse cymbal, 1 s
        "KNOCKS": load("sub_knocking.mp3", lp=400),                     # accelerating sub knocks, 3 s
        "DRONE": load("sub_rumble_hum.mp3", 0.8, 5.2, 0.0),
    }


BEAT = VD / "assets" / "sfx" / "beat"
AK = BEAT / "acoustic_kit"   # Renoise "Acoustic Kit Two Handed" (CC0), the samples used, extracted


def loadp(path, a=0.0, d=None, fade=0.02, lp=None, hp=None, fade_in=0.0):
    x = mix.decode_stereo(path)
    x = x[int(a * R): int((a + d) * R) if d else None].copy()
    if lp or hp:
        from scipy.signal import butter, sosfiltfilt
        if lp:
            x = sosfiltfilt(butter(4, lp, "low", fs=R, output="sos"), x, axis=0).astype(np.float32)
        if hp:
            x = sosfiltfilt(butter(4, hp, "high", fs=R, output="sos"), x, axis=0).astype(np.float32)
    if fade_in:
        k = int(fade_in * R)
        x[:k] *= (np.linspace(0, 1, k) ** 2)[:, None]
    f = int(fade * R)
    if f and len(x) > f:
        x[-f:] *= np.linspace(1, 0, f)[:, None]
    return x / (np.abs(x).max() + 1e-9)


def kit_final():
    """The real kit (sound_bible.md s3). Lists are round-robin (L/R hands, velocities): no machine-gun."""
    sub = load("sub_drum_bass_hit.mp3", 0, 0.35, 0.15)
    kicks = []
    for nm in ("kick_stop_5", "kick_reso_5", "kick_stop_4", "kick_reso_6"):
        k = loadp(AK / f"{nm}.flac", 0, 0.45, 0.2)
        k[: len(sub)] += 0.35 * sub[: len(k)]      # sub weight under the acoustic body (80-250 Hz)
        kicks.append(k / np.abs(k).max())
    roll = mix.decode_stereo(BEAT / "roll_tension.mp3")
    e = np.convolve(np.abs(roll).max(1), np.ones(480) / 480, "same")
    pk = int(np.argmax(e[: int(8 * R)]))              # the crescendo's peak (~5.3 s): the roll ends there
    roll = roll[pk - int(2.6 * R): pk].copy()
    roll *= (np.linspace(0, 1, len(roll)) ** 1.5)[:, None]
    from scipy.signal import butter, sosfiltfilt
    roll = sosfiltfilt(butter(4, 1800, "low", fs=R, output="sos"), roll, axis=0).astype(np.float32)
    poc = kit_poc()
    return {
        "K": kicks,
        "S": [loadp(AK / f"snare_center_{h}_{v}.flac", 0, 0.5, 0.25) for v in (3, 4) for h in "lr"],
        "SE": [loadp(AK / f"snare_edge_{h}_{v}.flac", 0, 0.45, 0.2) for v in (2, 3) for h in "lr"],
        "RIM": [loadp(AK / "snare_rim_l_2.flac", 0, 0.4, 0.2), loadp(AK / "snare_rim_r_4.flac", 0, 0.4, 0.2)],
        "T": poc["T"],
        "TK": [loadp(BEAT / "taiko_dry.mp3", 0, 0.5, 0.2), loadp(BEAT / "taiko_hand.mp3", 0, 0.6, 0.3)],
        "ROLL": roll / (np.abs(roll).max() + 1e-9),
        "RISER": poc["RISER"], "REV": poc["REV"], "KNOCKS": poc["KNOCKS"], "DRONE": poc["DRONE"],
    }


GAIN = {"K": 0.0, "S": -4.0, "SE": -8.0, "RIM": -9.0, "T": -5.0, "Ta": -2.0, "TK": -5.0, "SUB": -9.0,
        "RISER": -12.0, "REV": -13.0, "KNOCKS": -10.0, "DRONE": -19.0, "ROLL": -11.0}

# -- patterns: 16 steps per bar -----------------------------------------------------------------------
#  K kick, S snare/backbeat, T tick (8ths; quarters accented), Tq tick on quarters only, TK taiko
P = {
    "intro": {"K": [0, 2], "T": range(0, 16, 2), "TK": [8, 12, 14]},          # heartbeat + pickup into 164
    "heart": {"K": [0, 2], "Tq": range(0, 16, 4)},                             # lub-dub + quarter ticks
    "heart8": {"K": [0, 2, 8, 10], "T": range(0, 16, 2)},
    "half": {"K": [0, 7, 10], "S": [8], "T": range(0, 16, 2)},                 # half-time: backbeat on 3
    "full": {"K": [0, 6, 10], "S": [4, 12], "T": range(0, 16, 2)},             # double-time feel: 2 and 4
    "light": {"K": [0, 6, 10], "RIM": [12], "T": range(0, 16, 2)},             # S03 sailing, lighter
    "ticks": {"Tq": range(0, 16, 4)},                                          # the clock alone
    "tk4": {"TK": range(0, 16, 4)},                                            # build layer 1: taiko quarters
    "tk8": {"TK": range(0, 16, 2)},                                            # build layer 2: taiko 8ths
    "sn8": {"SE": range(8, 16, 2)},                                            # build layer 3: snare 8ths, last half bar
}


class Beat:
    def __init__(self, n, kit):
        self.n, self.kit = n, kit
        self.out = np.zeros((n, 2), np.float32)
        self.mutes = []      # (t0, t1, voices)
        self.rr = {}         # round-robin counters

    def hit(self, t, v, db=0.0, align_end=False):
        x = self.kit["T" if v in ("Ta", "Tq") else v]
        if isinstance(x, list):
            i = self.rr.get(v, 0)
            self.rr[v] = i + 1
            x = x[i % len(x)]
        g = 10 ** ((GAIN.get(v, GAIN.get("T")) + db) / 20)
        if v == "Tq":
            g *= 10 ** (2.5 / 20)
        i0 = int(round(t * R)) - (len(x) if align_end else 0)
        idx = (np.arange(len(x)) + i0) % self.n          # circular: tails wrap onto frame 0
        np.add.at(self.out, idx, x * g)

    def block(self, at, end, bars, b=B, start=None):
        """bars: list of pattern-name lists, one per bar from `at`; the last one repeats."""
        bar = 4 * b
        k = 0
        while at + k * bar < end - 1e-6:
            names = bars[min(k, len(bars) - 1)]
            for name in names:
                for v, steps in P[name].items():
                    for s in steps:
                        t = at + k * bar + s * b / 4
                        if t >= end - 0.01 or (start is not None and t < start - 1e-6):
                            continue
                        if any(t0 <= t < t1 and v[0] in vs for t0, t1, vs in self.mutes):
                            continue
                        acc = 3.5 if (v == "T" and s % 4 == 0) else 0.0
                        if v == "SE":
                            acc = (s - 14) * 1.2          # the 8th roll crescendos into the stop
                        self.hit(t, v, acc)
            k += 1


def W(beats, beat, pat, nth=0, edge="start"):
    b = next(x for x in beats if x["beat"] == beat)
    hits = [w for w in b["words"] if re.search(pat, mix._norm(w[0]))]
    w = hits[nth]
    return w[2] if edge == "end" else w[1]


def keys_curve(n, keys, default):
    """keys: [(t, value)], linear between; constant outside."""
    if not keys:
        return np.full(n, default, np.float32)
    t = np.arange(n) / R
    ks = sorted(keys)
    return np.interp(t, [k[0] for k in ks], [k[1] for k in ks]).astype(np.float32)


def tape_stop(x, t0, dur):
    """Varispeed the stem to a halt over [t0, t0+dur] (rate 1 -> 0, quadratic), silence after."""
    a, m = int(t0 * R), int(dur * R)
    rate = (1 - np.linspace(0, 1, m)) ** 1.6
    pos = a + np.cumsum(rate)
    seg = np.stack([np.interp(pos, np.arange(len(x)), x[:, c]) for c in range(2)], 1)
    seg *= np.linspace(1, 0.2, m)[:, None]
    seg[-int(0.03 * R):] *= np.linspace(1, 0, int(0.03 * R))[:, None]
    x[a: a + m] = seg
    return x


def video_length(profile):
    """The loop length = the stitched VIDEO stream's length (the audio stream runs ~0.2 s longer and
    the scene-clip sum is ~0.03 s shorter; mixed.mp4 is cut to the video with -shortest)."""
    import subprocess
    from kit import ffmpeg
    err = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(VD / "build" / profile / "stitched.mp4"), "-map", "0:v",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    h, m_, s = re.findall(r"time=(\d+):(\d+):([\d.]+)", err)[-1]
    return int(h) * 3600 + int(m_) * 60 + float(s)


def build(profile="draft", poc=True):
    beats, _ = mix.timeline(VD, profile)
    total = video_length(profile)
    n = int(round(total * R))
    kit = kit_poc() if poc else kit_final()
    bt = Beat(n, kit)
    post = Beat(n, kit)   # swells into drops: not gated by the stops
    w = lambda *a, **k: W(beats, *a, **k)  # noqa: E731

    # anchors (all from word timings)
    t164, t14, tthis = w("B01.1", "^164$"), w("B01.2", "^fourteen$"), w("B01.3", "^this$")
    t_is, t_what = w("B02.2", "^is$"), w("B02.2", "^what$")
    t1569, tprice, tfour = w("B03.1", "^in$"), w("B03.2", "^price$"), w("B03.2", "^four$")
    tso, thon = w("B03.4", "^so$", edge="end"), w("B03.4", "^honest$")
    tand, tunroll, thuge = w("B04.1", "^and$", nth=-1), w("B04.1", "^unroll$"), w("B04.2", "^huge$")
    tbut, tlying = w("B04.2", "^but$"), w("B04.2", "^lying$", edge="end")
    tfollow, tbigger = w("B05.1", "^follow$"), w("B05.2", "^bigger$", edge="end")
    tland = w("B05.2", "^side$", edge="end") + 0.02          # camera lands side-on
    tflat_end, tsame = w("B05.5", "^flatter$", edge="end"), w("B05.5", "^same$")
    tevery = w("B05.5", "^and$")
    tprice2, tsq = w("B06.1", "^price$"), w("B06.1", "^squashed$")
    tshapes = w("B06.2", "^shapes$", edge="end")
    t1772, tequal = w("B07.1", "^1772$", edge="end"), w("B07.2", "^equal$")
    tlie_end, tUN = w("B07.3", "^lie$", edge="end"), w("B07.3", "^the$")
    tthats, thon2 = w("B07.3", "^that's$"), w("B07.3", "^honest$")
    tmap14 = w("B01.3", "^map$", edge="end")
    tafr_end = w("B01.2", "^africa$", edge="end")
    tsmall = w("B01.1", "^small$")

    lp = [(0, 20000)]
    blocks = []

    def blk(at, end, bars, b=B, name="", start=None):
        """start: the grid stays anchored at `at` (no re-anchor), events begin at `start`."""
        blocks.append((name, start if start is not None else at, end, b, bars))
        bt.block(at, end, bars, b, start)

    # S01: intro bar -> 164 drop (half-time) -> stop -> fourteen drop (full) -> breath -> this
    blk(0.0, t164, [["intro"]], name="intro")
    bt.mutes.append((tsmall - 0.1, tsmall + 0.55, "KS"))          # 'small': kick+snare out, ticks only
    blk(t164, tafr_end + 0.05, [["half"], ["half"], ["half"], ["half", "tk4"]], name="164")
    blk(t14, tmap14, [["full"], ["full", "tk8"]], name="fourteen")
    post.hit(tthis, "REV", align_end=True, db=-2)                      # suck into 'this'
    # S02: gear down, heartbeat, filtered; build from 'stretches' to the stop on 'is:'
    blk(tthis, t_is, [["full"], ["heart"], ["heart"], ["heart8"], ["heart8", "tk8"]], name="this wrong / S02")
    bt.hit(w("B02.1", "^tears$"), "TK", db=2)
    lp += [(tthis + 0.6, 20000), (tthis + 1.0, 1600), (w("B02.2", "^stretches$"), 1600), (t_is, 20000)]
    bt.hit(t_is, "KNOCKS", align_end=True)
    bt.hit(t_what, "K", db=2); bt.hit(t_what, "TK", db=2)
    # S03: sailing groove (light) -> 'The price:' filter-down -> underwater build -> breath -> FOUR
    blk(t1569, tprice, [["light"]], name="1569")
    g = t1569 + BAR * np.floor((tprice - t1569) / BAR)               # the 1569 grid continues (no stop here)
    blk(g, tfour - 0.2, [["heart"], ["heart", "tk4"], ["heart8", "tk8"]], name="price (filtered)", start=tprice)
    lp += [(tprice - 0.05, 20000), (tprice + 0.35, 320), (tfour - 1.2, 1100), (tfour - 0.01, 1100), (tfour, 20000)]
    bt.hit(tfour - 0.2, "RISER", align_end=True)
    blk(tfour, w("B03.3", "^doesn't$"), [["full"], ["full"], ["half"]], name="four")
    # the long question: everything stops on 'So,' ; the clock counts in four quarters to 'honest'
    count = int(min(4, max(1, (thon - tso) // B)))   # as many quarters as fit after 'So,'
    for k in range(1, count + 1):
        bt.hit(thon - k * B, "Tq", db=-1.5 + 1.0 * (4 - k) / 3)
    # S04: honest -> machine build -> breath -> unroll (full) -> huge -> 'But' closes -> tape-stop
    blk(thon, tand, [["heart"], ["half"], ["half", "tk4"], ["half", "tk8"]], name="honest / S04")
    lp += [(thon + 6.0, 20000)]
    bt.hit(tand, "RISER", align_end=True); post.hit(tunroll, "REV", align_end=True, db=-2)
    blk(tunroll, tlying, [["full"], ["full"], ["half"]], name="unroll")
    bt.hit(thuge, "TK", db=2); bt.hit(thuge, "K", db=1)
    lp += [(tbut - 0.05, 20000), (tbut + 0.4, 900), (tlying, 900), (tlying + 0.05, 20000)]
    # S05: restart sparse -> tape-stop on 'bigger.' -> landing -> progressive build -> stop -> same
    blk(tfollow, tbigger, [["heart"], ["heart8"], ["half"], ["half", "tk4"]], name="follow")
    blk(tland, tflat_end, [["heart"], ["heart8"], ["half"], ["half", "tk4"], ["half", "tk8"], ["full", "tk8"]],
        name="side-on proof build")
    bt.hit(tflat_end, "RISER", align_end=True)
    lp += [(tland + 8.2, 20000)]
    blk(tsame, tsame + 2 * BAR + 0.0, [["full"], ["full", "tk8"]], name="same area -> match")
    bt.hit(w("B05.5", "^match$"), "RISER", align_end=True, db=-2)            # into 'match'
    # S06: same grid, calmer; 'price?' filter-down; the law stripped to the clock
    g6 = tsame + 2 * BAR
    blk(g6, tprice2, [["half"], ["heart"]], name="S06 true size")
    blk(g6, w("B06.2", "^no$"), [["half"], ["heart"]], name="price? (filtered)", start=tprice2)
    bt.hit(tsq, "TK", db=0)
    lp += [(tprice2 - 0.05, 20000), (tprice2 + 0.3, 320), (tsq + 0.9, 320), (tsq + 1.4, 20000)]
    blk(g6, tshapes, [["ticks"]], name="no flat map", start=w("B06.2", "^no$"))
    # S07: one 5-bar layered build anchored BACKWARDS from 'Equal' -> stop -> Equal (full)
    a7 = tequal - 5 * BAR
    blk(a7, t1772 + 0.03, [["heart"], ["heart8"], ["half"], ["half", "tk4"], ["half", "tk8", "sn8"]], name="S07 build")
    lp += [(a7 + 3 * BAR, 20000), (a7 + 3 * BAR + 0.1, 700), (t1772, 20000)]
    bt.hit(t1772 + 0.03, "RISER", align_end=True); post.hit(tequal, "REV", align_end=True, db=-3)
    blk(tequal, tlie_end, [["full"], ["full"], ["half"], ["ticks"]], name="Equal Earth")
    # the news returns: build to 'that's' -> stop -> 'honest' full for 3 beats -> frame 0
    blk(tUN, tthats, [["heart", "tk8"]], name="The UN")
    bt.hit(tthats, "KNOCKS", align_end=True)
    b_last = (total - thon2) / 3                                        # stretch the last 3 beats onto the seam
    blk(thon2, total, [["full"]], b=b_last, name="honest about size -> seam")
    post.hit(total, "REV", align_end=True, db=+1)                        # swell into frame 0 (wraps nothing)
    if not poc:
        # crescendo rolls into the two biggest drops (end on the stop)
        post.hit(t1772 + 0.03, "ROLL", align_end=True)
        bt.hit(tthats, "ROLL", align_end=True, db=-2)
        # drop downbeats: extra kick body + taiko so every reveal has 80-250 Hz weight on a phone
        for t in (t164, t14, tthis, tfour, thon, tunroll, tland, tsame, tequal, thon2):
            bt.hit(t, "K", db=2.0)
            bt.hit(t, "TK", db=0.0)
    drops = dict(t164=t164, t14=t14, tthis=tthis, t_what=t_what, tfour=tfour, thon=thon, tunroll=tunroll,
                 tsame=tsame, tmatch=w("B05.5", "^match$"), tequal=tequal, thon2=thon2)

    x = bt.out
    # drone under everything except stops
    d = kit["DRONE"]
    reps = int(np.ceil(n / len(d))) + 1
    dr = np.concatenate([d] * reps)[:n] * 10 ** (GAIN["DRONE"] / 20)
    x += dr
    # stops: cut (dead silence) and tape-stops
    x = tape_stop(x, tlying - 0.42, 0.42)
    x = tape_stop(x, tbigger - 0.40, 0.40)
    cuts = [(tafr_end + 0.05, t14 - 0.005), (tmap14, tthis - 0.005), (t_is, t_what - 0.005),
            (t_what + 0.75, t1569 - 0.005), (tfour - 0.2, tfour - 0.005), (tso, thon - 4 * B - 0.01),
            (tand, tunroll - 0.005), (tlying, tfollow - 0.005), (tbigger, tland - 0.005),
            (tflat_end, tsame - 0.005), (t1772 + 0.03, tequal - 0.005), (tlie_end + 0.03, tUN - 0.005),
            (tthats, thon2 - 0.005)]
    keep = np.ones(n, np.float32)
    for a, e in cuts:
        i, j = int(a * R), int(e * R)
        keep[i:j] = 0
        f = int(0.015 * R)
        keep[max(i - f, 0):i] = np.minimum(keep[max(i - f, 0):i], np.linspace(1, 0, i - max(i - f, 0)))
    # stops gate the beat; the pre-drop swells live on `post`, which rides through the stops
    x *= keep[:, None]
    x += post.out
    # filter automation (whole stem; kick/sub barely affected above 320 Hz)
    hz = keys_curve(n, lp, 20000)
    x = mix._lowpass(x, hz)
    # presence carve: -4 dB, 1.5-4.5 kHz, so the beat leaves the voice's intelligibility band alone
    from scipy.signal import butter, sosfiltfilt
    pad = int(1.0 * R)   # circular padding: the zero-phase filter sees the loop, not an edge
    xp = np.concatenate([x[-pad:], x, x[:pad]])
    band = sosfiltfilt(butter(2, [1500, 4500], "band", fs=R, output="sos"), xp, axis=0)[pad:-pad]
    x = (x - (1 - 10 ** (-4 / 20)) * band).astype(np.float32)
    if not poc:
        # phone translation: phones can't play < ~100 Hz, so the sub must not be the beat. Take the
        # sub shelf down ~6 dB below 70 Hz and lift the kick/taiko body (90-220 Hz) ~+3 dB.
        xp = np.concatenate([x[-pad:], x, x[:pad]])
        low = sosfiltfilt(butter(2, 70, "low", fs=R, output="sos"), xp, axis=0)[pad:-pad]
        body = sosfiltfilt(butter(2, [90, 220], "band", fs=R, output="sos"), xp, axis=0)[pad:-pad]
        x = (x - 0.5 * low + (10 ** (3 / 20) - 1) * body).astype(np.float32)
    x /= np.abs(x).max() + 1e-9
    x *= 10 ** (-3 / 20)
    # level rides for the long builds (written as [[auto]] keys: the stem itself stays unity)
    drops["ramps"] = [(thon + BAR, tand, -1.5, 2.0), (tland, tflat_end, -2.5, 2.5), (a7, t1772 + 0.03, -3.0, 3.0),
                      (tUN, tthats, -1.0, 2.0)]
    return x, blocks, total, drops


def auto_keys(ramps):
    """[[auto]] gain keys: 0 dB, then each build rises db0 -> db1 and snaps back to 0 at its drop."""
    txt, keys = "", [(0.0, 0.0, "hold")]
    for t0, t1, d0, d1 in ramps:
        keys += [(t0 - 0.01, 0.0, "hold"), (t0, d0, "hold"), (t1, d1, "linear"), (t1 + 0.01, 0.0, "hold")]
    for t, db, c in keys:
        txt += f"\n[[auto]]\nt = {t:.3f}\ndb = {db:.1f}\ncurve = \"{c}\"\n"
    return txt


if __name__ == "__main__":
    import soundfile as sf

    prof = next((a for a in sys.argv[1:] if not a.startswith("--")), "draft")
    poc = "--poc" in sys.argv
    x, blocks, total, drops = build(prof, poc=poc)
    out = VD / "build" / "beat"
    out.mkdir(parents=True, exist_ok=True)
    tag = "poc" if poc else f"stem_{prof}"
    sf.write(out / f"beat_{tag}.wav", x, R, subtype="FLOAT")
    # excerpts for cards: S01, S05, and the loop seam (last 4 s + first 4 s, as the viewer hears it)
    sf.write(out / f"{tag}_S01_0-16s.wav", x[: int(16 * R)], R, subtype="FLOAT")
    sf.write(out / f"{tag}_S05_70-88s.wav", x[int(70 * R): int(88 * R)], R, subtype="FLOAT")
    sf.write(out / f"{tag}_seam_-4s+4s.wav", np.concatenate([x[-int(4 * R):], x[: int(4 * R)]]), R, subtype="FLOAT")
    if not poc:
        snd = VD / "sound"
        # the beat stem IS the music: one segment, no fades (it is circular), no gates/filters (rendered in)
        (snd / "music_automation_beat.toml").write_text(
            "# GENERATED by sound/make_beat.py: edit the script, not this file.\n"
            "# The beat stem renders its own stops, filters, tape-stops and count-in (sound_bible.md).\n\n"
            "[[seg]]\nat = 0.0\n"
            f'src = "../build/beat/beat_stem_{prof}.wav"\n'
            "from = 0.0\nfade_in = 0.0\nfade_out = 0.0\ngain = 0.0\n" + auto_keys(drops["ramps"]), encoding="utf-8")
        # the BOOM: signature reveal hit, peak-aligned on the drop words (one file, consistent gain)
        booms = [("B01.1", "^164$", -6), ("B01.2", "^fourteen$", -6), ("B01.3", "^this$", -8),
                 ("B02.2", "^what$", -6), ("B03.2", "^four$", -6), ("B03.4", "^honest$", -6),
                 ("B05.5", "^match$", -6), ("B07.2", "^equal$", -6), ("B07.3", "^honest$", -4)]
        txt = "# GENERATED by sound/make_beat.py: the BOOM only (signature 2). sfx_sig.toml = round 4.\n"
        for beat, word, g in booms:
            txt += (f'\n[[cue]]\nbeat = "{beat}"\nword = "{word}"\nfile = "cinematic/impact_whoosh_deep.mp3"\n'
                    f'align = "peak"\ngain = {g:.1f}\n')
        (snd / "sfx_boom.toml").write_text(txt, encoding="utf-8")
    print(f"total {total:.3f} s, BPM {BPM}, beat {B:.4f} s, bar {BAR:.3f} s")
    for name, at, end, b, bars in blocks:
        print(f"{name:28s} {at:7.2f} -> {end:7.2f}  ({(end - at) / (4 * b):4.1f} bars)  " +
              " | ".join("+".join(x) for x in bars))
