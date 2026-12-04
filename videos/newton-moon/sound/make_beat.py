r"""Beat stem for newton-moon ("The clock and the fall", see sound_bible.md).

    .\.venv\Scripts\python.exe videos\newton-moon\sound\make_beat.py [profile] [--poc]

Adapted from videos\honest-map\sound\make_beat.py (circular loop) and videos\ocean-waves\sound\make_beat.py.
One grid, 92 BPM, played in a 184-BPM double-time feel since rev 2 (lighter kick on every 92-quarter,
hand drum / rim backbeat on the 8ths, the TICK on every 16th, accented). The grid RE-ANCHORS on every reveal word after a dead stop; inside a section it runs
on. Renders one stereo WAV the length of the VIDEO stream, circularly (tails past the last frame wrap
onto frame 0), so the loop seam is sample-exact. The last bar is anchored BACKWARDS from the seam.

Signatures: the TICK (one real clock: tick/tock from Mixkit 1059, high-passed) and the BOOM (a short
falling swell into a deep thud, pre-mixed once from Mixkit 788 + 498: `boom_fall.wav`). The cannon,
the crash and every landing are the KIT (kick + taiko + sub), never the BOOM.

--poc : phase 1. Reads every sample in place from the other videos' assets (nothing copied), writes
        only build/beat/poc_*.wav. Phase 2 (no flag): samples copied into this video's assets/sfx/,
        writes build/beat/beat_stem_<profile>.wav, assets/sfx/cinematic/boom_fall.wav,
        sound/music_automation_beat.toml and sound/sfx_boom.toml.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfiltfilt

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from kit import mix  # noqa: E402

R = mix.RATE
VD = ROOT / "videos" / "newton-moon"
POC = "--poc" in sys.argv
# sample roots, first hit wins: this video's copies (phase 2), then the licensed originals (phase 1)
ROOTS = [VD / "assets" / "sfx"] if not POC else []
ROOTS += [ROOT / "videos" / "ocean-waves" / "assets" / "sfx", ROOT / "videos" / "honest-map" / "assets" / "sfx"]
BPM = 92.0
B = 60.0 / BPM          # beat 0.6522 s
BAR = 4 * B             # 2.609 s ("Moon" 3.25 -> "About" 5.87 is one bar)


def F(rel):
    for r in ROOTS:
        if (r / rel).exists():
            return r / rel
    raise FileNotFoundError(rel)


# -- samples ------------------------------------------------------------------------------------------
def filt(x, lp=None, hp=None, order=4):
    if lp:
        x = sosfiltfilt(butter(order, lp, "low", fs=R, output="sos"), x, axis=0)
    if hp:
        x = sosfiltfilt(butter(order, hp, "high", fs=R, output="sos"), x, axis=0)
    return x.astype(np.float32)


def loadp(rel, a=0.0, d=None, fade=0.02, lp=None, hp=None, rev=False, order=4, rate=1.0):
    x = mix.decode_stereo(F(rel))
    if rate != 1.0:   # varispeed: >1 = a smaller, higher drum
        i = np.arange(0, len(x) - 1, rate)
        x = np.stack([np.interp(i, np.arange(len(x)), x[:, c]) for c in range(2)], 1).astype(np.float32)
    if rev:
        x = x[::-1].copy()
    x = x[int(a * R): int((a + d) * R) if d else None].copy()
    if lp or hp:
        x = filt(x, lp, hp, order)
    f = int(fade * R)
    if f and len(x) > f:
        x[-f:] *= np.linspace(1, 0, f)[:, None]
    return x / (np.abs(x).max() + 1e-9)


def env(x, ms=10):
    w = int(ms / 1000 * R)
    return np.convolve(np.abs(x).max(1), np.ones(w) / w, "same")


def ticks():
    """The TICK: two consecutive beats of one real clock (tick, tock), HP 3.5 kHz, 90 ms each."""
    x = mix.decode_stereo(F("cinematic/clock_tick_close.mp3"))
    e = env(x, 2)
    from scipy.signal import find_peaks
    pk, _ = find_peaks(e[: int(4 * R)], distance=int(0.3 * R), height=0.3 * e[: int(4 * R)].max())
    out = []
    for p in pk[1:3]:
        y = x[p - int(0.004 * R): p + int(0.09 * R)].copy()
        y = filt(y, hp=3500, order=2)
        y[-int(0.02 * R):] *= np.linspace(1, 0, int(0.02 * R))[:, None]
        out.append(y / (np.abs(y).max() + 1e-9))
    out[1] *= 10 ** (-1.5 / 20)            # the tock is the softer hand
    return out


def rev_swell(x, d):
    y = x[-int(d * R):].copy()
    y *= np.linspace(0, 1, len(y))[:, None] ** 1.5
    return y / (np.abs(y).max() + 1e-9)


def make_boom():
    """The BOOM, pre-mixed ONCE: the last 0.5 s of a cinematic swell (the fall, LP 1.2 kHz) landing on a
    deep heartbeat-thud (the landing). Peak at 0.50 s; ~3.5 s with its tail."""
    bc = mix.decode_stereo(F("cinematic/impact_big_cine.mp3"))
    pk = int(np.argmax(env(bc)))
    sw = filt(bc[pk - int(0.5 * R): pk].copy(), lp=1200)
    sw *= (np.linspace(0, 1, len(sw)) ** 2)[:, None]
    tail = filt(bc[pk: pk + int(3.0 * R)].copy(), lp=2500)
    tail *= np.linspace(1, 0, len(tail))[:, None] ** 1.5
    hd = mix.decode_stereo(F("cinematic/heart_deep_impact.mp3"))
    ph = int(np.argmax(env(hd)))
    body = hd[max(ph - int(0.01 * R), 0): ph + int(2.6 * R)].copy()
    body[-int(1.2 * R):] *= np.linspace(1, 0, int(1.2 * R))[:, None]
    out = np.zeros((int(3.6 * R), 2), np.float32)
    out[: len(sw)] += 0.55 * sw / (np.abs(sw).max() + 1e-9)
    j = int(0.5 * R)
    out[j: j + len(tail)] += 0.45 * tail[: len(out) - j] / (np.abs(tail).max() + 1e-9)
    i = j - int(0.01 * R)
    out[i: i + len(body)] += body[: len(out) - i] / (np.abs(body).max() + 1e-9)
    out[-int(0.05 * R):] *= np.linspace(1, 0, int(0.05 * R))[:, None]
    return out / (np.abs(out).max() + 1e-9) * 10 ** (-1 / 20)


def kit():
    """Lists are round-robin (L/R hands, velocities, tick/tock): never the same sample twice in a row."""
    # rev 2: a lighter, shorter kick (0.22 s, mostly stop-kicks, a thin sub layer): punch, not boom
    sub = loadp("cinematic/sub_drum_bass_hit.mp3", 0, 0.18, 0.1)
    kicks = []
    for nm in ("kick_stop_5", "kick_stop_4", "kick_reso_5", "kick_stop_5"):
        k = loadp(f"beat/acoustic_kit/{nm}.flac", 0, 0.22, 0.12, hp=45)
        k[: len(sub)] += 0.15 * sub[: len(k)]
        kicks.append(k / np.abs(k).max())
    kicks[3] = kicks[3] * 10 ** (-2 / 20)              # a softer hand of the same kick
    roll = mix.decode_stereo(F("beat/roll_tension.mp3"))
    pk = int(np.argmax(env(roll)[: int(8 * R)]))
    roll = roll[pk - int(2.6 * R): pk].copy()
    roll *= (np.linspace(0, 1, len(roll)) ** 1.5)[:, None]
    roll = filt(roll, lp=1800)
    crash_rev = loadp("cinematic/cymbal_crash_pd.ogg", rev=True, lp=6000, fade=0.0)
    return {
        "K": kicks,
        "S": [loadp(f"beat/acoustic_kit/snare_center_{h}_{v}.flac", 0, 0.5, 0.25) for v in (3, 4) for h in "lr"],
        "SE": [loadp(f"beat/acoustic_kit/snare_edge_{h}_{v}.flac", 0, 0.45, 0.2) for v in (2, 3) for h in "lr"],
        "T": ticks(),
        # rev 2 light percussion: small hand drums (the taikos varispeeded up, short), rim, a soft shaker
        "HD": [loadp("beat/taiko_dry.mp3", 0, 0.18, 0.1, lp=2200, rate=1.45),
               loadp("beat/taiko_hand.mp3", 0, 0.2, 0.12, lp=2200, rate=1.6)],
        "RIM": [loadp("beat/acoustic_kit/snare_rim_l_2.flac", 0, 0.25, 0.15),
                loadp("beat/acoustic_kit/snare_rim_r_4.flac", 0, 0.25, 0.15)],
        "SH": [loadp(f"beat/acoustic_kit/hat_closed_{h}_{v}.flac", 0, 0.06, 0.04, hp=6500, order=2)
               for v in (3, 2) for h in "lr"],
        "OH": [loadp(f"beat/acoustic_kit/hat_open_{h}_2.flac", 0, 0.9, 0.5, hp=3800, order=2) for h in "lr"],
        "TK": [loadp("beat/taiko_dry.mp3", 0, 0.35, 0.15, lp=2000), loadp("beat/taiko_hand.mp3", 0, 0.4, 0.2, lp=2000)],
        "SUB": loadp("cinematic/sub_drum_bass_hit.mp3", 0, 0.5, 0.25),
        "ROLL": roll / (np.abs(roll).max() + 1e-9),
        "RISER": loadp("cinematic/riser_trailer.mp3", lp=1400),
        "REW": rev_swell(crash_rev, 0.45),     # the REWIND: one reversed cymbal, two lengths
        "REWL": rev_swell(crash_rev, 0.9),
        "CRASH": loadp("cinematic/cymbal_crash_pd.ogg", lp=7000, fade=0.0),
        "DRONE": loadp("cinematic/sub_rumble_hum.mp3", 0.8, 5.2, 0.0),
    }


GAIN = {"K": -2.0, "S": -6.0, "SE": -9.0, "T": -7.0, "Tq": -3.5, "Ta": -2.0, "OH": -16.0, "TK": -7.0,
        "HD": -8.0, "RIM": -14.0, "SH": -17.0,
        "SUB": -9.0, "RISER": -12.0, "REW": -12.0, "REWL": -12.0, "DRONE": -27.0, "ROLL": -11.0, "CRASH": -14.0}

# -- patterns (rev 2): 16 steps per 92-BPM bar = one 184-BPM feel bar of 8ths x 2 ----------------------
# step = 0.163 s. 184-feel beats 1,2,3,4 = steps 0,2,4,6 (+8). So "kick on 1 and 3" = steps 0,4,8,12,
# "backbeat on 2 and 4" = steps 2,6,10,14. TICK on every step (184-feel 8ths): quarters strong, 8ths
# medium, the in-between steps ghosted, tick/tock alternating, so it runs but never machine-guns.
#  K kick, S snare, T tick (every step, accented), Tq tick on 92-quarters only, HD small hand drum,
#  RIM rim, SH shaker (closed hat, HP 6.5 kHz), TK taiko (builds), OH wash
P = {
    "intro": {"K": [0, 4, 8, 12], "HD": [6, 14], "T": range(16), "TK": [4]},   # frame 0: "this?" step 4, "falls" step 12
    "pulse": {"K": [0, 8], "T": range(0, 16, 2), "SH": range(1, 16, 2)},       # calm but moving (restarts, shot 2)
    "drive": {"K": [0, 4, 8, 12], "HD": [6, 14], "RIM": [2, 10], "T": range(16)},   # the explaining groove
    "drive2": {"K": [0, 4, 8, 11, 12], "HD": [3, 6, 14, 15], "RIM": [2, 10], "T": range(16),
               "SH": range(1, 16, 2)},                                         # more motion: ghosts + shaker
    "full": {"K": [0, 4, 8, 11, 12], "S": [2, 6, 10, 14], "T": range(16), "SH": range(1, 16, 2),
             "OH": [15]},                                                      # payoffs: the 184 backbeat
    "ticks": {"Tq": range(0, 16, 4)},                                          # the clock alone
    "tk4": {"TK": range(0, 16, 4)},
    "tk8": {"TK": range(0, 16, 2)},
    "sn8": {"SE": [8, 10, 12, 13, 14, 15]},
}


class Beat:
    def __init__(self, n, kit):
        self.n, self.kit = n, kit
        self.out = np.zeros((n, 2), np.float32)
        self.mutes = []      # (t0, t1, voices)
        self.rr = {}

    def hit(self, t, v, db=0.0, align_end=False):
        x = self.kit["T" if v in ("Tq", "Ta") else v]
        if isinstance(x, list):
            key = "T" if v in ("Tq", "Ta") else v
            i = self.rr.get(key, 0)
            self.rr[key] = i + 1
            x = x[i % len(x)]
        g = 10 ** ((GAIN[v] + db) / 20)
        i0 = int(round(t * R)) - (len(x) if align_end else 0)
        idx = (np.arange(len(x)) + i0) % self.n          # circular: tails wrap onto frame 0
        np.add.at(self.out, idx, x * g)

    def block(self, at, end, bars, b=B, start=None):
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
                        if any(t0 <= t < t1 and v in vs for t0, t1, vs in self.mutes):
                            continue
                        acc = 0.0
                        if v == "T":
                            acc = 3.5 if s % 4 == 0 else (0.0 if s % 2 == 0 else -6.0)
                        if v == "SH":
                            acc = 0.0 if s % 4 == 3 else -3.0
                        if v == "SE":
                            acc = (s - 15) * 1.0
                        self.hit(t, v, acc)
            k += 1


def W(beats, beat, pat, nth=0, edge="start"):
    b = next(x for x in beats if x["beat"] == beat)
    hits = [w for w in b["words"] if re.search(pat, mix._norm(w[0]))]
    w = hits[nth]
    return w[2] if edge == "end" else w[1]


def keys_curve(n, keys, default):
    if not keys:
        return np.full(n, default, np.float32)
    t = np.arange(n) / R
    ks = sorted(keys)
    return np.interp(t, [k[0] for k in ks], [k[1] for k in ks]).astype(np.float32)


def tape_stop(x, t0, dur):
    a, m = int(t0 * R), int(dur * R)
    rate = (1 - np.linspace(0, 1, m)) ** 1.6
    pos = a + np.cumsum(rate)
    seg = np.stack([np.interp(pos, np.arange(len(x)), x[:, c]) for c in range(2)], 1)
    seg *= np.linspace(1, 0.2, m)[:, None]
    seg[-int(0.03 * R):] *= np.linspace(1, 0, int(0.03 * R))[:, None]
    x[a: a + m] = seg
    return x


def video_length(profile):
    """The loop length = the stitched VIDEO stream's length (mixed.mp4 is cut to the video)."""
    import subprocess
    from kit import ffmpeg
    err = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(VD / "build" / profile / "stitched.mp4"), "-map", "0:v",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    h, m_, s = re.findall(r"time=(\d+):(\d+):([\d.]+)", err)[-1]
    return int(h) * 3600 + int(m_) * 60 + float(s)


# scene event offsets (seconds after the anchor word); re-measure from the scenes in phase 2
APPLE2_LAND = 0.12 + 0.65    # s02: t_fall + 0.12 + HA_FALL_T  ("falling" -> the hero apple lands)
BALL1_LAND = 0.97            # s03: ball 1 lands ~0.97 s after the shot (spotting, 34.95)
APPLE4_LAND = 0.95           # s04: let-go = "falls" - 0.05, lands 1.000 s later
APPLE5_LAND = 0.05           # s05: lands on "falls" + 0.05


def build(profile="draft"):
    beats, _ = mix.timeline(VD, profile)
    total = video_length(profile)
    n = int(round(total * R))
    K = kit()
    bt = Beat(n, K)     # the groove: gated by the cuts (dead stops)
    post = Beat(n, K)   # events, count-ins, swells, landings: ride through the stops
    w = lambda *a, **k: W(beats, *a, **k)  # noqa: E731
    end_of = {b["beat"]: b["end"] for b in beats}

    # -- anchors (word timings) --
    tthis = w("B01.1", "^this$")
    tfalls1_e, tmoon1 = w("B01.2", "^falls$", edge="end"), w("B01.2", "^moon$")
    tabout, tnewton, twatch = w("B02.1", "^about$"), w("B02.1", "^newton$"), w("B02.1", "^watching$")
    tland2 = w("B02.1", "^falling$") + APPLE2_LAND
    thit, thead = w("B02.2", "^hit$"), w("B02.2", "^head$")
    tearth, tbut2 = w("B02.3", "^earth$"), w("B02.3", "^but$")
    ttree, tclouds = w("B02.3", "^treetop$"), w("B02.3", "^clouds$")
    tclouds_e, tmoon2 = w("B02.3", "^clouds$", edge="end"), w("B02.3", "^moon$")
    tus_e = w("B03.1", "^us$", edge="end")
    tcannon, tmount_e = w("B03.2", "^cannon$"), w("B03.2", "^mountain$", edge="end")
    tf1 = w("B03.3", "^fire$") + 0.05                           # = s03 t_f1 (the flash)
    tf2, tfar = w("B03.5", "^faster$"), w("B03.6", "^farther$")
    tit3, tf3 = w("B03.7", "^it$"), w("B03.7", "^fast$")
    tcurves, tbeneath_e = w("B03.8", "^curves$"), w("B03.8", "^it$", edge="end")
    taround, tmoon3 = w("B03.8", "^around$"), w("B03.9", "^moon$")
    tracing, tstopped, tstopped_e = w("B03.9", "^racing$"), w("B03.10", "^stopped$"), w("B03.10", "^stopped$", edge="end")
    tcrash = w("B03.10", "^crash$") + 0.05                       # = s03 crash flash
    tgo = end_of["B03.10"] + 0.9                                 # the Moon moves again (s03 t_go)
    tso11 = w("B03.11", "^so$")
    tfw = [w("B03.11", "^forward$", nth=i) for i in range(3)]
    tdn = [w("B03.11", "^little$"), w("B03.11", "^down$", nth=0), w("B03.11", "^down$", nth=1)]
    tdown_e, tcircle = w("B03.11", "^down$", nth=1, edge="end"), w("B03.11", "^circle$")
    tmiss = w("B03.12", "^missing$")
    tnewton4 = w("B04.1", "^newton$")
    tmoon4, tthou = w("B04.2", "^moon$"), w("B04.2", "^3600$")  # draft 4: "3,600 times weaker"
    tweak_e, tsecond_e = w("B04.2", "^weaker$", edge="end"), w("B04.3", "^second$", edge="end")
    tland4 = w("B04.4", "^falls$") + APPLE4_LAND
    tminute = w("B04.5", "^minute$")
    tfive6, tmetres6_e, ttoo6_e = w("B04.6", "^five$"), w("B04.6", "^metres$", edge="end"), w("B04.6", "^metres$", edge="end")  # draft 4: "to fall the same five metres" (no "too")
    tnum, tmatch = w("B04.7", "^sum$"), w("B04.7", "^predicted$")  # draft 4: "That's what Newton's sum predicted"
    tsame, tpull_e = w("B04.7", "^same$"), w("B04.7", "^law$", edge="end")
    tgrav = w("B05.1", "^gravity$")
    tland5 = w("B05.1", "^falls$", nth=0) + APPLE5_LAND
    tmoon5, tit5, tlands = w("B05.1", "^moon$"), w("B05.1", "^it$"), w("B05.1", "^lands$")

    lp = [(0, 20000)]
    blocks = []

    def blk(at, end, bars, name="", start=None):
        blocks.append((name, start if start is not None else at, end, bars))
        bt.block(at, end, bars, B, start)

    def drop(t, db=2.0, tk=True):
        bt.hit(t, "K", db=db)
        if tk:
            bt.hit(t, "TK", db=0.0)

    def kitimpact(t):
        """cannon shots and the crash: the KIT's biggest accent (kick + taiko + sub), not the BOOM"""
        post.hit(t, "K", db=3.0); post.hit(t, "TK", db=2.0); post.hit(t, "SUB", db=0.0)

    def snap(t0, t):
        """nearest beat of the grid anchored at t0"""
        return t0 + round((t - t0) / B) * B

    # mix round 1: keep the backbeat off the four BOOM words (the voice is thin at 1.5-4.5 kHz there)
    for bb, pat in (("B01.2", "^moon$"), ("B02.3", "^moon$"), ("B03.8", "^around$")):
        bt.mutes.append((w(bb, pat) - 0.01, w(bb, pat, edge="end"), ("S", "RIM", "SE")))
    # ---------------- S01 hook: frame 0 = downbeat; stop on "falls,"; DROP + BOOM on "Moon"; drop out ----
    blk(0.0, tfalls1_e, [["intro"]], name="S01 intro (frame 0 downbeat)")
    drop(tmoon1)
    m1_end = tmoon1 + 2 * B                                       # "Moon fall too?" = 2 beats, then out
    blk(tmoon1, m1_end, [["drive"]], name="MOON (BOOM) -> 2 beats")
    # ---------------- S02 apple ----------------
    drop(tabout, 0.0, tk=False)
    blk(tabout, tland2 - 0.1, [["pulse"], ["drive"], ["drive"]], name="About 360 years ago")
    bt.hit(snap(tabout, tnewton), "TK", db=1)                    # Newton
    bt.hit(snap(tabout, twatch) - B / 2, "TK", db=-2); bt.hit(snap(tabout, twatch), "TK", db=0)   # the whip
    post.hit(tland2, "K", db=1.0)                                # the apple lands = a kick
    blk(tabout, thead + 0.05, [["ticks"]], name="  'And no,' the clock waits", start=tland2 + 0.25)
    post.hit(thit, "TK", db=3)                                   # bonk
    post.hit(tearth, "REW", align_end=True)                      # the gag rewinds into "Earth"
    drop(tearth, 1.0)
    blk(tearth, tclouds_e, [["drive"], ["pulse"], ["drive"]], name="Earth pulls / how high / ladder")
    bt.hit(snap(tearth, ttree), "TK", db=1)
    bt.block(tearth, tclouds_e, [["tk8"]], start=snap(tearth, tclouds) - 0.01)
    bt.hit(tclouds_e, "RISER", align_end=True, db=-2)
    # ---------------- "The Moon?" BOOM -> S03 ----------------
    drop(tmoon2)
    g = tmoon2
    bt.mutes.append((g + BAR + 2 * B - 0.01, tus_e, ("K", "S", "T", "HD", "RIM", "SH")))
    blk(tmoon2, tus_e, [["full"], ["drive"]], name="THE MOON? (BOOM) / why doesn't it")
    blk(g, tus_e, [["ticks"]], name="  why doesn't it ever hit us? (clock)", start=g + BAR + 2 * B)
    bt.hit(g + 2 * BAR, "K", db=0)                               # the Moon's lurch ends
    # cannon: heart + riser into the stop on "mountain."
    drop(tcannon, 0.0)
    blk(tcannon, tmount_e, [["pulse"]], name="Put a cannon")
    bt.hit(tmount_e, "RISER", align_end=True)
    kitimpact(tf1)                                               # SHOT 1: the hit alone
    post.hit(tf1 + BALL1_LAND, "K", db=0)
    for k in (3, 2, 1):                                          # the clock counts down to shot 2
        post.hit(tf2 - k * B, "Ta", db=-1.0 + 1.0 * (3 - k) / 2)
    kitimpact(tf2)                                               # SHOT 2: + the heartbeat
    blk(tf2, tit3, [["pulse"], ["pulse", "tk4"], ["drive", "tk8"]], name="SHOT 2 -> build to 'it'")
    bt.hit(tfar, "TK", db=0); bt.hit(tfar + 0.4, "TK", db=-2)
    bt.hit(tit3, "RISER", align_end=True)
    kitimpact(tf3)                                               # SHOT 3: + the first full groove
    bt.mutes.append((tcurves - 0.05, tbeneath_e, ("S", "RIM")))
    blk(tf3, tbeneath_e, [["full"], ["full", "tk8"], ["drive", "tk8", "sn8"]], name="SHOT 3 -> flight -> roll")
    bt.hit(tbeneath_e, "ROLL", align_end=True)
    drop(taround)
    bt.mutes.append((taround + BAR, tracing - 0.05, ("TK",)))
    blk(taround, tstopped + 0.45, [["full"], ["drive"], ["drive2", "tk8"]], name="AROUND (BOOM) / racing")
    bt.hit(snap(taround, tmoon3), "TK", db=1)
    kitimpact(tcrash)                                            # the what-if crash: the kit's impact
    post.hit(tgo, "REWL", align_end=True)                        # the Moon rewinds
    drop(tgo - 0.0, 0.0, tk=False)
    blk(tgo, tso11, [["drive"]], name="the Moon moves again / But it never stops")
    bt.mutes.append((tso11 - 0.01, tdown_e, ("K",)))                # the step kicks own the low end
    blk(tgo, tdown_e, [["pulse"]], name="  forward, and down (ticks + shaker under the steps)", start=tso11)
    for t in tfw:                                                # the steps ARE the beat
        bt.hit(t, "TK", db=0)
    for t in tdn:
        bt.hit(t, "K", db=0)
    drop(tcircle)                                                # restated answer: soft drop, no BOOM
    gc = tcircle
    blk(gc, tnewton4 + 0.3, [["full"], ["drive"], ["drive"], ["drive"]], name="circle / keeps missing / same pull?")
    bt.hit(snap(gc, tnewton4), "TK", db=0)
    g4 = snap(gc, tmoon4)
    blk(gc, g4, [["ticks"]], name="  checked. (clock)", start=tnewton4 + 0.3)
    drop(g4, 0.0)
    blk(g4, tsecond_e, [["drive"], ["drive2"]], name="The Moon is so far away (filter-down on weaker)")
    lp += [(tthou - 0.05, 20000), (tweak_e, 500), (tsecond_e, 500), (tsecond_e + 0.02, 20000)]
    # the literal clock: real seconds, off the grid, ending on the apple's landing (+ the kick) and on
    k = -1  # draft 4: no silent second before B04.4; ticks start at the let-go
    while tland4 + k < tminute - 0.3:
        post.hit(tland4 + k, "Ta", db=0.0 if k else 1.0)
        k += 1
    post.hit(tland4, "K", db=0)
    drop(tminute, 0.0, tk=False)                                 # the clock races: 8ths on the grid
    bt.mutes.append((tfive6 - 0.05, tmetres6_e, ("TK", "HD", "RIM")))
    blk(tminute, ttoo6_e, [["pulse"], ["drive", "tk4"], ["drive2", "tk8"]], name="one whole MINUTE (build)")
    # mix round 2: start at 4.5 kHz, not 700 Hz (700 Hz hid the racing ticks for the whole first bar)
    lp += [(tminute - 0.01, 20000), (tminute, 4500), (ttoo6_e - 0.5, 20000)]
    bt.hit(ttoo6_e, "RISER", align_end=True)
    post.hit(tnum, "Ta", db=0); post.hit(tmatch, "Ta", db=0)    # the two 5 m labels pulse
    drop(tsame, 3.0)                                             # SAME: the biggest drop
    bt.hit(tsame, "CRASH")
    s_end = tsame + 5 * B
    bt.mutes.append((tsame - 0.01, tpull_e, ("S",)))
    blk(tsame, s_end - 0.05, [["full", "tk4"], ["full", "tk8"]], name="SAME (BOOM + crash)")
    post.hit(s_end, "K", db=1); post.hit(s_end, "OH", db=-2)    # the dots arrive at the Moon
    drop(tgrav, 1.0)                                             # title line: soft drop, then the clock alone
    blk(tgrav, tit5 - 0.15, [["ticks"]], name="gravity / the apple falls (clock)")
    post.hit(tland5, "K", db=1)
    blk(tgrav, tit5 - 0.15, [["tk4"]], name="  the Moon falls too (+taiko)", start=snap(tgrav, tmoon5) - 0.01)
    lp += [(snap(tgrav, tmoon5) - 0.02, 20000), (snap(tgrav, tmoon5), 900), (tit5 - 0.4, 20000)]
    # the punchline: no hit on "lands"; one tick; the clock counts the last bar into frame 0
    post.hit(tlands, "Ta", db=0)
    post.hit(total - 2 * B, "Ta", db=0); post.hit(total - B, "Ta", db=1.0)
    post.hit(total - B / 2, "TK", db=-8)

    # -- render --
    x = bt.out
    d = K["DRONE"]
    # rev 2: the drone sits low (-27) and only lifts (+7 dB) in the holds the music carries
    dk = [(0, 0.0)]
    for a, e in ((W(beats, "B02.3", "^moon$", edge="end"), end_of["B02.3"] + 1.0), (tf3 + 0.5, tcurves - 0.6),
                 (tcircle + 0.4, tcircle + 1.9)):
        dk += [(a - 0.01, 0.0), (a + 0.3, 7.0), (e - 0.3, 7.0), (e, 0.0)]
    dg = 10 ** ((GAIN["DRONE"] + keys_curve(n, dk, 0.0)) / 20)
    x += np.concatenate([d] * (int(np.ceil(n / len(d))) + 1))[:n] * dg[:, None]
    x = tape_stop(x, tstopped, tstopped_e - tstopped)            # the Moon stops; so does the beat
    cuts = [(tfalls1_e, tmoon1 - 0.005), (m1_end, tabout - 0.005), (tland2 - 0.1, tland2 + 0.2),
            (thead + 0.05, tearth - 0.005), (tclouds_e, tmoon2 - 0.005), (tus_e, tcannon - 0.005),
            (tmount_e, tf2 - 0.005), (tit3, tf3 - 0.005), (tbeneath_e, taround - 0.005),
            (tstopped_e, tgo - 0.005), (tdown_e, tcircle - 0.005), (tsecond_e, tminute - 0.005),
            (ttoo6_e, tsame - 0.005), (s_end - 0.05, tgrav - 0.005), (tit5 - 0.15, total)]
    keep = np.ones(n, np.float32)
    f = int(0.015 * R)
    for a, e in cuts:
        i, j = int(a * R), min(int(e * R), n)
        keep[i:j] = 0
        keep[max(i - f, 0):i] = np.minimum(keep[max(i - f, 0):i], np.linspace(1, 0, i - max(i - f, 0)))
    x *= keep[:, None]
    x += post.out
    x = mix._lowpass(x, keys_curve(n, lp, 20000))
    pad = int(1.0 * R)                                           # circular padding for zero-phase filters
    xp = np.concatenate([x[-pad:], x, x[:pad]])
    band = sosfiltfilt(butter(2, [1500, 4500], "band", fs=R, output="sos"), xp, axis=0)[pad:-pad]
    x = (x - (1 - 10 ** (-4 / 20)) * band).astype(np.float32)
    xp = np.concatenate([x[-pad:], x, x[:pad]])
    low = sosfiltfilt(butter(2, 70, "low", fs=R, output="sos"), xp, axis=0)[pad:-pad]
    body = sosfiltfilt(butter(2, [90, 220], "band", fs=R, output="sos"), xp, axis=0)[pad:-pad]
    x = (x - 0.6 * low + (10 ** (3 / 20) - 1) * body).astype(np.float32)   # rev 2: -8 dB under 70 Hz
    x /= np.abs(x).max() + 1e-9
    x *= 10 ** (-3 / 20)
    info = dict(total=total, cuts=cuts, booms=[tmoon1, tmoon2, taround, tsame],
                ramps=[(tearth + BAR, tclouds_e, -1.5, 2.0), (tcannon, tmount_e, -1.0, 2.0),
                       (tf3, tbeneath_e, -1.0, 2.5), (tminute, ttoo6_e, -2.0, 2.5)],
                drops=dict(moon1=tmoon1, about=tabout, earth=tearth, moon2=tmoon2, cannon=tcannon, f1=tf1, f2=tf2,
                           f3=tf3, around=taround, crash=tcrash, go=tgo, circle=tcircle, minute=tminute, same=tsame,
                           grav=tgrav, lands=tlands, last_bar=total - BAR))
    return x, blocks, info


def auto_keys(ramps):
    txt, keys = "", [(0.0, 0.0, "hold")]
    for t0, t1, d0, d1 in ramps:
        keys += [(t0 - 0.01, 0.0, "hold"), (t0, d0, "hold"), (t1, d1, "linear"), (t1 + 0.01, 0.0, "hold")]
    for t, db, c in keys:
        txt += f"\n[[auto]]\nt = {t:.3f}\ndb = {db:.1f}\ncurve = \"{c}\"\n"
    return txt


# the BOOM: two questions and two answers. Same file, same gain (hook -8, "Same" -4 as the last word).
BOOMS = [("B01.2", "^moon$", -8), ("B02.3", "^moon$", -6), ("B03.8", "^around$", -6), ("B04.7", "^same$", -4)]
BOOM_FILE = "cinematic/boom_fall.wav"


if __name__ == "__main__":
    import soundfile as sf

    prof = next((a for a in sys.argv[1:] if not a.startswith("--")), "draft")
    x, blocks, info = build(prof)
    total = info["total"]
    out = VD / "build" / "beat"
    out.mkdir(parents=True, exist_ok=True)
    boom = make_boom()
    tag = "poc" if POC else f"stem_{prof}"
    sf.write(out / f"beat_{tag}.wav", x, R, subtype="FLOAT")
    sf.write(out / f"{tag}_boom_fall.wav", boom, R, subtype="FLOAT")
    # preview with the four BOOMs placed (peak on the word, -6 dB re the stem's peak) for the cards
    pk = int(np.argmax(env(boom)))
    y = x.copy()
    for t in info["booms"]:
        i0 = int(t * R) - pk
        idx = (np.arange(len(boom)) + i0) % len(y)
        np.add.at(y, idx, boom * 10 ** (-6 / 20))
    sec = lambda a, b: y[int(a * R): int(b * R)]  # noqa: E731
    sf.write(out / f"{tag}_S01_0-8s.wav", sec(0, 8), R, subtype="FLOAT")
    sf.write(out / f"{tag}_S03_shots_31-53s.wav", sec(31, 53), R, subtype="FLOAT")
    sf.write(out / f"{tag}_S04_88-110s.wav", sec(88, 110), R, subtype="FLOAT")
    sf.write(out / f"{tag}_seam_-6s+4s.wav", np.concatenate([y[-int(6 * R):], y[: int(4 * R)]]), R, subtype="FLOAT")
    if not POC:
        sf.write(VD / "assets" / "sfx" / BOOM_FILE, boom, R, subtype="PCM_24")
        snd = VD / "sound"
        (snd / "music_automation_beat.toml").write_text(
            "# GENERATED by sound/make_beat.py: edit the script, not this file.\n"
            "# The beat stem renders its own stops, filters, tape-stop, count-ins and loop (sound_bible.md).\n\n"
            "[[seg]]\nat = 0.0\n"
            f'src = "../build/beat/beat_stem_{prof}.wav"\n'
            "from = 0.0\nfade_in = 0.0\nfade_out = 0.0\ngain = 0.0\n" + auto_keys(info["ramps"]), encoding="utf-8")
        txt = ("# GENERATED by sound/make_beat.py: the BOOM only (signature 2), peak-aligned on the 4 reveal words.\n"
               "# Same file, same gain every time; a ring that would cross the next dead stop is trimmed to end there.\n")
        beats_, _ = mix.timeline(VD, prof)
        pks = pk / R
        for beat, word, gdb in BOOMS:
            t = W(beats_, beat, word)
            nxt = [a for a, _e in info["cuts"] if t + 0.3 < a < t + 3.2]
            trim = f"dur = {min(nxt) - t + pks:.3f}\nfade_out = 0.25\n" if nxt and beat != "B01.2" else ""
            txt += (f'\n[[cue]]\nbeat = "{beat}"\nword = "{word}"\nfile = "{BOOM_FILE}"\n'
                    f'align = "peak"\ngain = {gdb:.1f}\n{trim}')
        (snd / "sfx_boom.toml").write_text(txt, encoding="utf-8")
        # kit.mix reads ONE sfx_cues file: the BOOMs + the hand-written story SFX (rev 3)
        story = (snd / "sfx_story.toml").read_text(encoding="utf-8")
        (snd / "sfx_cues.toml").write_text(
            "# GENERATED by sound/make_beat.py = sfx_boom.toml + sfx_story.toml. Edit those, not this file.\n\n"
            + txt + "\n\n" + story, encoding="utf-8")
    print(f"total {total:.3f} s, BPM {BPM}, beat {B:.4f} s, bar {BAR:.3f} s, last bar from {total - BAR:.3f}")
    for name, at, end, bars in blocks:
        print(f"{name:46s} {at:7.2f} -> {end:7.2f}  ({(end - at) / BAR:4.1f} bars)  " + " | ".join("+".join(b) for b in bars))
    print("anchors:", {k: round(v, 2) for k, v in info["drops"].items()})
