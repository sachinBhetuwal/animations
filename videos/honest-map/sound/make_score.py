r"""Write sound/music_automation.toml from the real word timings (kit.mix.timeline), so every
silence, cut, lift and filter move lands on its word. Re-run after any re-render:

    .venv\Scripts\python.exe videos\honest-map\sound\make_score.py draft mixed

Variant "mixed" (cinematic pass, 2026-11-21; brief: sound\spotting_S01-S04.md, spotting_S05-S07.md).
Sections hide their cuts in dead silences:
- S01-S02: Volatile Reaction from 0 (full tempo on frame 0, no fade-in), +3 dB vs before; dips on
  'small', dead silence 'Africa.' -> 'fourteen', +3 held after 'fourteen', build into 'this wrong',
  gear-down for S02, build from 'stretches', the music dies at 'is:' and stays out over 'what?'.
- S03: Movement Proposition (+4.5 dB vs before) on 'In 1569'; warm lift on the sailing line;
  900 Hz low-pass only from 'price' to 'four', snapping open on 'four'; sucked out with the reverse
  swell after 'doesn't'; dead silence 'So, can a map keep sizes'.
- S04: Impact Andante on 'honest?', builds through the scan to 'unroll', +2 on 'huge', turns on 'But'.
- S05: Andante again, rising B05.1 -> B05.5 (+1/+2/+4), out 'bigger' -> the side-on landing, dead
  silence before 'same', peak on 'match'; crossfade (no silence) into S06 under the tail.
- S06-S07.1: Interloper from 182 s (the 76 s excerpt had a 1.24 kHz line 30 dB proud of its
  neighbours, in the voice's presence band), -3 on 'No flat map', lowest at the verdict, then one
  continuous rise to 'Equal'.
- S07: Impact Lento on 'Equal Earth' (+2), then from 'The UN' back to Volatile Reaction, cut so the
  excerpt ends at VR 109.48 s, a spot whose onset pattern best matches VR's first 3 s: the last
  bar flows into frame 0 like a bar line (no fade, no silence, no finale).
Hits, risers and swells are SFX cues now (sound\make_sfx_cine.py); no stingers in this variant.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VD = HERE.parent
sys.path[:0] = [str(VD.parents[1])]
from kit import mix  # noqa: E402

profile = sys.argv[1] if len(sys.argv) > 1 else "draft"
VARIANT = sys.argv[2] if len(sys.argv) > 2 else "mixed"
beats, total = mix.timeline(VD, profile)
B = {b["beat"]: b for b in beats}


def norm(w):
    return re.sub(r"[^\w']", "", w.lower())


def w(beat, word, edge="start", nth=0):
    hits = [x for x in B[beat]["words"] if norm(x[0]) == word]
    x = hits[nth]
    return x[1] if edge == "start" else x[2]


END = mix.duration(VD / "build" / profile / "stitched.mp4")  # the loop point (video length; the AAC runs ~0.17 s longer)
VR, MP, IA, IL, IN = ("music/volatile_reaction.mp3", "music/movement_proposition.mp3", "music/impact_andante.mp3",
                      "music/impact_lento.mp3", "music/interloper.mp3")
VR_SEAM = 109.48  # VR position whose next 3 s best match VR 0-3 s (onset correlation, scratch scan)

# ── times ────────────────────────────────────────────────────────────────────────────────────
T_SMALL = w("B01.1", "small")
SIL_14 = (w("B01.2", "africa", "end") + 0.05, w("B01.2", "fourteen") - 0.02)  # 'Africa.' -> 'fourteen'
T_14 = SIL_14[1] + 0.02
T_THIS = w("B01.3", "this")
T_WRONG_END = w("B01.3", "wrong", "end")
T_FLAT2 = w("B02.1", "flat", nth=1)
T_TEARS = w("B02.1", "tears")
T_STRETCH = w("B02.2", "stretches")
SIL_WHAT = (w("B02.2", "is") - 0.01, w("B02.2", "what") - 0.02)  # music dies at 'is:'
T_B31 = B["B03.1"]["start"] - 0.1  # music re-enters with the unwrap (no bed under 'what?')
T_SAIL = w("B03.1", "straight") - 0.1
T_HEADING = w("B03.1", "heading", "end")
T_PRICE = w("B03.2", "price")
T_CLIMB = w("B03.2", "the", nth=1)
T_FOUR = w("B03.2", "four")
T_DOESNT = w("B03.3", "doesn't", "end")
SIL_HON = (w("B03.4", "so", "end") + 0.05, w("B03.4", "honest") - 0.02)
T_HON = SIL_HON[1]
T_WRAP = w("B04.1", "wrap")
T_PROJECT = w("B04.1", "project")
T_UNROLL = w("B04.1", "unroll")
T_HUGE = w("B04.2", "huge")
T_BUT = w("B04.2", "but")
SIL_DIFF = (w("B04.2", "lying", "end") + 0.05, B["B05.1"]["start"] - 0.02)
T_B51 = SIL_DIFF[1]
T_BIGGER = w("B05.2", "bigger")
SIL_SIDE = (w("B05.2", "bigger", "end"), w("B05.2", "but") + 0.08)  # voice runs on; music stays out
T_LAND = w("B05.2", "side", "end") + 0.02  # side-on landing: Andante re-enters under the sub boom
T_B54 = B["B05.4"]["start"]
T_THREE3 = w("B05.4", "three")
T_FLATTER = w("B05.4", "flatter", "end")
T_RISE = w("B05.5", "three", nth=1)
SIL_SAME = (w("B05.5", "flatter", "end"), w("B05.5", "same") - 0.02)
T_SAME = SIL_SAME[1] + 0.02
T_AND = w("B05.5", "and")
T_MATCH = w("B05.5", "match")
T_X6 = w("B05.5", "exactly", "end") + 0.16  # crossfade centre into S06 (under the 'match' tail)
T_PRICE2 = w("B06.1", "price")
T_SHAPES = w("B06.1", "shapes")
T_B62 = B["B06.2"]["start"]
T_VERDICT = w("B06.2", "shapes", "end")
SIL_EQ = (w("B07.1", "1772", "end") + 0.03, w("B07.2", "equal") - 0.02)
T_EE = SIL_EQ[1]
SIL_LIE = (w("B07.3", "lie", "end") + 0.05, w("B07.3", "the", nth=0) - 0.02)
T_UN = SIL_LIE[1]
T_WORLD = w("B07.3", "world")
SIL_THATS = (w("B07.3", "one", "end") - 0.03, w("B07.3", "honest") - 0.01)  # music-only breath on "that's"
T_HONEST = SIL_THATS[1]
T_SIZE = w("B07.3", "size")

# (at, until, src, from, intent dB, fade_in, fade_out). Each excerpt is loudness-matched
# (pyloudnorm, -20 LUFS over its own span), then offset by its intent dB.
if VARIANT == "one":  # P1 (rejected): Volatile Reaction carries everything
    cuts = [(0.0, SIL_HON[0], VR, 0.0, 0.0, 0, 0.03), (T_HON, SIL_DIFF[0], VR, 28.0, 1.0, 0, 0.03),
            (T_B51, SIL_SIDE[0], VR, 92.0, -1.0, 0, 0.03), (T_LAND, T_X6, VR, 100.0, 0.0, 0, 0.03),
            (T_X6, T_EE, VR, 114.0, -2.0, 0, 0.03), (T_EE, END, VR, 132.0, 1.0, 0, 0.03)]
else:
    cuts = [(0.0, SIL_WHAT[0], VR, 0.0, 3.0, 0.0, 0.03),
            (T_B31, SIL_HON[0], MP, 8.0, 3.5, 0.08, 0.03),
            (T_HON, SIL_DIFF[0], IA, 44.0, 1.0, 0.0, 0.03),   # Andante's lift (52 s) lands on 'unroll'
            (T_B51, SIL_SIDE[0], IA, 60.0, 1.5, 0.0, 0.03),
            (T_LAND, T_X6 + 0.15, IA, 68.0, 2.0, 0.02, 0.3),
            (T_X6 - 0.15, T_EE, IN, 182.0, -1.0, 0.3, 0.03),  # clean excerpt (no 1.2 kHz line)
            (T_EE, T_UN - 0.26, IL, 120.0, -1.0, 0.0, 0.03),  # sub-heavy swell: kept ~13 dB under
            (T_UN, END + 0.3, VR, VR_SEAM - (END - T_UN), 3.0, 0.0, 0.0)]

import numpy as np  # noqa: E402
import pyloudnorm as pyln  # noqa: E402

_meter = pyln.Meter(mix.RATE)


def match_db(src, frm, dur, ref=-20.0):
    x = mix.decode_stereo(VD / "assets" / src)[int(frm * mix.RATE): int((frm + dur) * mix.RATE)].astype(np.float64)
    return ref - _meter.integrated_loudness(x)


# the seam: the closing VR excerpt and the opening one are levelled to the same reference
vr_open = match_db(VR, 0.0, SIL_WHAT[0])
lines = ["# GENERATED by sound/make_score.py from build timings: edit the script, not this file.",
         f"# variant: {VARIANT}", ""]
for at, until, src, frm, intent, fi, fo in cuts:
    g = (vr_open if (src == VR and at == T_UN and VARIANT != "one") else match_db(src, frm, until - at)) + intent
    lines += ["[[seg]]", f"at = {at:.3f}", f'src = "{src}"', f"from = {frm:.3f}", f"dur = {until - at + 0.03:.3f}",
              f"fade_in = {fi}", f"fade_out = {fo}", f"gain = {g:.2f}", ""]

if VARIANT == "one":
    sils = (SIL_14, SIL_WHAT, SIL_HON, SIL_DIFF, SIL_LIE)
    autos = [(0.0, 0.0, "hold")]
    lps = [(0.0, 20000.0)]
else:
    sils = (SIL_14, SIL_WHAT, SIL_HON, SIL_DIFF, SIL_SIDE, SIL_SAME, SIL_EQ, SIL_LIE, SIL_THATS)
    # (t, dB, curve): a key's curve is how the gain arrives at it ("hold" = step at t)
    autos = [
        (0.0, 0.0, "hold"),
        (T_SMALL, 0.0, "hold"), (T_SMALL + 0.15, -3.0, "linear"), (T_SMALL + 0.6, -3.0, "hold"),  # 'small' feels small
        (T_SMALL + 0.9, 0.0, "linear"),
        (T_14, 3.0, "hold"), (B["B01.2"]["end"], 3.0, "hold"),                    # 'fourteen': a gear up, held
        (T_THIS - 1.2, 2.0, "linear"), (T_THIS, 4.0, "linear"),                   # build into 'this wrong?'
        (T_WRONG_END, 4.0, "hold"), (T_WRONG_END + 0.5, -2.0, "linear"),          # gear-down into S02
        (T_FLAT2, -2.0, "hold"), (T_FLAT2 + 0.2, -5.0, "linear"),                 # the press: duck under 'tears'
        (T_TEARS + 0.1, -5.0, "hold"), (T_TEARS + 0.6, -2.0, "linear"),
        (T_STRETCH, -2.0, "hold"), (SIL_WHAT[0], 2.0, "linear"),                  # 'stretches' -> 'is:' build
        (T_B31, 0.0, "hold"),                                                     # B03.1: new section
        (T_SAIL, 0.0, "hold"), (T_SAIL + 0.5, 2.0, "linear"), (T_HEADING, 2.0, "hold"),  # warm sailing lift
        (T_HEADING + 0.4, 0.0, "linear"),
        (T_CLIMB, 0.0, "hold"), (T_FOUR - 0.05, 2.0, "linear"),                   # the coin climbs (filtered)
        (T_FOUR, 3.0, "hold"), (T_FOUR + 1.5, 3.0, "hold"), (T_FOUR + 2.3, 1.0, "linear"),  # filter snaps open
        (T_DOESNT - 0.05, 1.0, "hold"), (SIL_HON[0], -8.0, "linear"),             # sucked out with the swell
        (T_HON, 2.0, "hold"), (T_WRAP, 1.0, "linear"),                            # 'honest?' re-entry
        (T_PROJECT, 1.0, "hold"), (T_UNROLL - 0.1, 3.0, "linear"), (T_UNROLL + 0.3, 4.0, "linear"),  # scan -> unroll
        (T_UNROLL + 1.2, 1.0, "linear"),
        (T_HUGE - 0.25, 1.0, "hold"), (T_HUGE, 3.0, "linear"), (T_BUT - 0.05, 3.0, "hold"),  # 'huge', then doubt
        (T_BUT + 0.45, 0.0, "linear"),
        (T_B51, 0.0, "hold"), (T_BIGGER - 0.5, 0.0, "hold"), (T_BIGGER, 1.0, "linear"),  # S05: base, lean up
        (T_LAND, 1.0, "hold"), (B["B05.3"]["end"], 2.0, "linear"),                # +1 ramp across B05.3
        (T_THREE3, 2.0, "hold"), (T_FLATTER, 3.0, "linear"),
        (T_RISE, 3.0, "hold"), (SIL_SAME[0], 4.5, "linear"),                      # rises with the riser
        (T_SAME, 3.0, "hold"), (T_AND - 0.2, 3.0, "hold"), (T_MATCH, 5.5, "linear"),  # swell to 'match'
        (T_X6 - 0.2, 5.5, "hold"), (T_X6 + 0.25, 0.0, "linear"),                  # S06: calmer
        (T_B62 - 0.1, 0.0, "hold"), (T_B62 + 0.5, -3.0, "linear"),                # 'No flat map': -3
        (T_VERDICT, -3.0, "hold"), (T_VERDICT + 0.4, -4.5, "linear"),             # lowest point
        (SIL_EQ[0], 1.0, "linear"),                                               # one rise to 'Equal'
        (T_EE, 2.0, "hold"), (T_EE + 2.5, 0.0, "linear"),                         # Equal Earth lift
        (T_UN, 0.0, "hold"), (T_WORLD - 0.1, 0.0, "hold"), (SIL_THATS[0], 2.0, "linear"),  # build to the thesis
        (T_HONEST, 2.0, "hold"), (T_SIZE, 0.5, "linear"),                         # resolve on 'size.'
        (w("B07.3", "size", "end"), 0.5, "hold"),                                 # the duck releases after "size."...
        (END, -8.0, "linear"),                                                    # ...so ride it down to frame 0's ducked level
    ]
    lps = [(0.0, 20000.0), (T_PRICE, 20000.0), (T_PRICE + 0.4, 900.0), (T_FOUR - 0.05, 900.0), (T_FOUR, 20000.0),
           (T_BUT, 20000.0), (T_BUT + 0.3, 2500.0), (SIL_DIFF[0], 2500.0), (SIL_DIFF[0] + 0.01, 20000.0),
           (T_PRICE2, 20000.0), (T_PRICE2 + 0.3, 900.0), (T_SHAPES + 1.2, 900.0), (T_SHAPES + 1.8, 20000.0)]
for t0, t1 in sils:
    lines += ["[[silence]]", f"t0 = {t0:.3f}", f"t1 = {t1:.3f}", ""]
for t, db, c in autos:
    lines += ["[[auto]]", f"t = {t:.3f}", f"db = {db}", f'curve = "{c}"', ""]
for t, hz in lps:
    lines += ["[[lp]]", f"t = {t:.3f}", f"hz = {hz}", ""]
(HERE / "music_automation.toml").write_text("\n".join(lines), encoding="utf-8")
print(f"score for {total:.1f} s ({VARIANT}); silences: " + ", ".join(f"{a:.2f}-{b:.2f}" for a, b in sils))
