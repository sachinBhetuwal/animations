r"""Write sound/sfx_cine.toml (kit.mix [mix] sfx_cues): the cinematic pass (2026-11-21).

    .venv\Scripts\python.exe videos\honest-map\sound\make_sfx_cine.py

Replaces the rejected Kenney list (make_sfx.py / sfx.toml, left in place). Brief: the spotting
sheets sound\spotting_S01-S04.md and spotting_S05-S07.md. Files: assets\sfx\cinematic (Mixkit free
licence, OpenGameArt CC0, one Wikimedia public-domain cymbal; sound\sfx_sources.md).

Palette, one family per meaning (sound_design.md, "Cinematic pass"):
- camera / object moves  -> whooshes (swoosh_*, whoosh_*), low-passed when under words
- reveals                -> sub booms and cinematic impacts, on the reveal word
- the four biggest turns -> braams: 'fourteen', 'four times', 'match exactly', 'honest about size'
- suck-ins               -> reverse swells (reversed cymbal / whoosh / drum, cut dry on the hit)
- builds                 -> risers, low-passed under 900 Hz so they never hash the voice band
- the honest-map answer  -> shimmer, only on 'honest?', 'same area', 'same deal', 'honest about size'
- physical props         -> real foley: paper (map open/close, slide, scroll, rip), glass plate,
                            brass/metal, coins
Rules: no clicks or stutters, no Kenney, no identical sound on neighbouring moments (files or rate
vary), most cues -8..-18 dB, big hits -6..-8 only on the word they ARE.

Gain is dB vs the voice's speech RMS (kit.mix.cue_track). `rev_tail = d` reverses the file and keeps
the d seconds that end on its (forward) loudest point, so the swell cuts dry into the hit.
"""

import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VD = HERE.parent
sys.path[:0] = [str(VD.parents[1])]
from kit import mix  # noqa: E402

C = "cinematic/"

# (beat, word or None, file, gain dB, options, visual moment)
CUES = [
    # ── S01 hook: the vote, the lie ──────────────────────────────────────────────────────────
    ("B01.1", None, "sub_drum_bass_hit.mp3", -12, dict(lowpass=100),
     "frame 0: sub-only downbeat (cold open; the loop lands on it)"),
    ("B01.1", "164", "riser_trailer.mp3", -16, dict(**{"from": 1.5}, dur=1.05, lowpass=900, align="peak", offset=-0.03),
     "studs light gold L->R, tally rolls up into 164"),
    ("B01.1", "164", "impact_drum_deep.mp3", -6, dict(offset=-0.02),
     "164 lands with the gold flash (the impact IS the word)"),
    ("B01.1", "1", "metal_whoosh_hit.mp3", -14, dict(rate=0.72, **{"from": 0.2}, dur=0.9, fade_out=0.35, lowpass=1200, align="peak"),
     "the one red stud: dark pitched-down metal strike"),
    ("B01.1", "africa", "whoosh_deep_air.mp3", -16, dict(rev_tail=0.72, lowpass=1500, align="peak", offset=-0.04),
     "camera pulls back, Africa fills orange: reverse swell, dry before 'Af-'"),
    ("B01.2", "on", "gavel_sub_wood_hit.mp3", -16, dict(rate=0.85, lowpass=2500, offset=-0.05),
     "MERCATOR 1569 cartouche stamps in"),
    ("B01.2", "map", "swoosh_cine_wind.mp3", -18, dict(dur=0.85, fade_out=0.25, offset=-0.25),
     "camera tilts north to Greenland"),
    ("B01.2", "looks", "swoosh_long_sweep.mp3", -15, dict(**{"from": 0.3}, dur=1.3, fade_out=0.4, lowpass=1200, offset=0.08),
     "Mercator-size outline slides down the Atlantic onto Africa"),
    ("B01.2", "fourteen", "braam_horn_trailer_hit.mp3", -6, dict(dur=3.0, fade_out=1.5, offset=-0.02),
     "BRAAM 1/4: the outline snaps to Greenland's true size (hook reveal)"),
    ("B01.2", "fourteen", "sub_futuristic_bass.mp3", -10, dict(lowpass=120, offset=-0.02),
     "  sub layer under the braam"),
    ("B01.3", "so", "whoosh_cine_fast.mp3", -16, dict(**{"from": 0.45}, dur=0.85, fade_out=0.15, lowpass=1800),
     "the 14 copies fly north and inflate into Mercator's Greenland"),
    ("B01.3", "this", "impact_trailer_epic.mp3", -8, dict(align="peak", offset=-0.02),
     "pull-back swell into the red rings on 'this wrong?'"),
    # ── S02 the ball won't lie flat ─────────────────────────────────────────────────────────
    ("B02.1", "the", "map_open_oga.wav", -22, dict(rate=0.9, dur=1.0, fade_out=0.3, lowpass=3000, offset=-0.1),
     "the sheet curls into the globe"),
    ("B02.1", "ball", "impact_whoosh_deep.mp3", -12, dict(rate=1.08, align="peak"),
     "the globe spins once and settles: whoosh into a soft thump on 'ball'"),
    ("B02.1", "flat", "paper_slide.mp3", -20, dict(rate=0.9, dur=0.65, fade_out=0.15, lowpass=1500),
     "the orange rolls in on the desk"),
    ("B02.1", "flat", "glass_hit_metal.mp3", -10, dict(nth=1, rate=0.85, offset=-0.04),
     "the glass press plate drops on the peel cap"),
    ("B02.1", "tears", "paper_rip_oga.mp3", -10, dict(align="peak", offset=0.02),
     "the cap rips into eight petals"),
    ("B02.1", "tears", "sub_short_bass_hit.mp3", -14, dict(lowpass=150),
     "  low hit under the rip"),
    ("B02.2", "stretches", "riser_space_stutter.mp3", -13, dict(**{"from": 5.0}, dur=1.5, fade_in=1.0, lowpass=900),
     "petals dragged closed, the grid shears: tension riser, dies dry on 'is:'"),
    ("B02.2", "what", "impact_epic_movie.mp3", -5, dict(rate=0.94, **{"from": 1.2}, dur=2.6, fade_out=1.0, align="peak", offset=-0.02),
     "'what?': candidates pulse, grid flashes; long tail, no bed"),
    # ── S03 Mercator's price ────────────────────────────────────────────────────────────────
    ("B03.1", None, "map_open_oga.wav", -20, dict(rate=0.85, dur=1.1, fade_out=0.3, lowpass=3000, offset=-0.15),
     "the globe unwraps onto the desk as the Mercator sheet"),
    ("B03.1", "mercator", "swoosh_cine.mp3", -18, dict(**{"from": 0.55}, dur=0.6, fade_out=0.2, lowpass=3000, offset=-0.34),
     "Mercator's portrait card slides in"),
    ("B03.1", "map", "glass_hit_metal.mp3", -18, dict(rate=1.25, lowpass=4000, edge="end", offset=-0.05),
     "the brass ship sets down with a bob"),
    ("B03.1", "straight", "whoosh_tunnel_reverb.mp3", -20, dict(dur=2.3, fade_in=0.4, fade_out=0.8, lowpass=3000, offset=-0.1),
     "the ship sails the straight line (sea/air bed)"),
    ("B03.2", "price", "coin_drop_oga.wav", -13, dict(**{"from": 0.42}, dur=0.8, fade_out=0.2, edge="end", offset=0.02),
     "the gold coin sets down on the equator"),
    ("B03.2", "the", "drone_bass_swell.mp3", -14, dict(nth=1, **{"from": 1.5}, dur=3.2, fade_in=2.8, lowpass=800),
     "the coin climbs north and swells, gauge 1x->4x (riser into 'four')"),
    ("B03.2", "four", "braam_eerie_horn.mp3", -8, dict(dur=2.8, fade_out=1.2, offset=-0.02),
     "BRAAM 2/4: gauge hits red 4x, coins pour in"),
    ("B03.3", "swells", "swell_magic_whip.mp3", -14, dict(lowpass=1200, align="peak", edge="end", offset=0.05),
     "true Greenland slides north and inflates onto Mercator's"),
    ("B03.3", "doesn't", "gavel_sub_wood_hit.mp3", -14, dict(rate=0.7, lowpass=1500, edge="end"),
     "Africa's outline fits: a low latch"),
    ("B03.3", "doesn't", "cymbal_crash_pd.ogg", -16, dict(rev_tail=0.8, lowpass=1000, edge="end", offset=-0.05),
     "  reverse swell sucking into the silence"),
    ("B03.4", "honest", "impact_big_cine.mp3", -8, dict(align="peak", offset=-0.02),
     "'honest?': the equator draws as a gold ring (mid-video reveal)"),
    ("B03.4", "honest", "shimmer_sparkle_whoosh.mp3", -18, dict(dur=1.8, fade_in=0.2, fade_out=0.6, offset=0.08),
     "  shimmer follows the ring drawing (honest-map answer)"),
    # ── S04 the cylinder ────────────────────────────────────────────────────────────────────
    ("B04.1", "here's", "paper_slide.mp3", -18, dict(lowpass=2500, offset=-0.1),
     "a paper sheet slides in on the desk and rises"),
    ("B04.1", "wrap", "swoosh_long_sweep.mp3", -16, dict(dur=1.4, fade_out=0.4, lowpass=2500, offset=-0.1),
     "paper rolls around the globe"),
    ("B04.1", "project", "riser_trailer.mp3", -14, dict(rate=0.96, lowpass=900, offset=-0.1),
     "HERO: the scan ring sweeps S->N, rays shoot out, land prints"),
    ("B04.1", "unroll", "swoosh_cine.mp3", -14, dict(rate=0.9, **{"from": 0.2}, dur=0.8, fade_out=0.25, lowpass=2500, offset=-0.15),
     "the tube unrolls and tips onto the desk"),
    ("B04.1", "it", "paper_slide.mp3", -14, dict(nth=0, rate=1.1, lowpass=1200, align="peak", edge="end"),
     "  the sheet lands flat on the wood"),
    ("B04.2", "is", "sub_short_bass_hit.mp3", -14, dict(lowpass=200, offset=-0.4),
     "Mercator's red Greenland deflates onto Lambert's small one"),
    ("B04.2", "huge", "impact_drum_deep.mp3", -14, dict(rev_tail=1.0, lowpass=800, align="peak", offset=-0.03),
     "Africa fills orange, the tiny Greenland tile slides in: reverse swell..."),
    ("B04.2", "huge", "sub_drum_bass_hit.mp3", -10, dict(lowpass=150),
     "  ...into a sub boom on 'huge'"),
    ("B04.2", "lying", "swoosh_cine_wind.mp3", -16, dict(rev_tail=0.5, lowpass=1200, align="peak", edge="end", offset=0.03),
     "true-shape Greenland squeezed: reverse swell, cut dry at the silence"),
    # ── S05 why it works ────────────────────────────────────────────────────────────────────
    ("B05.1", "follow", "map_close_oga.wav", -18, dict(dur=1.0, fade_out=0.3, lowpass=3000, offset=-0.04),
     "the Lambert sheet rolls back into the tube"),
    ("B05.1", "stretches", "swoosh_cine_wind.mp3", -18, dict(rate=0.9, lowpass=800, highpass=150, align="peak", offset=-0.07),
     "the 70-degree ring grows out to the tube"),
    ("B05.1", "wider", "heart_deep_impact.mp3", -12, dict(dur=1.5, fade_out=0.6, edge="end", offset=0.02),
     "three rose bars lock under the long one, '3x wider'"),
    ("B05.2", "bigger", "whoosh_deep_air.mp3", -16, dict(rev_tail=0.55, lowpass=1500, align="peak", offset=-0.02),
     "the rose ghost blooms to 3x (reverse swell into 'bigger')"),
    ("B05.2", "look", "whoosh_tunnel_reverb.mp3", -16, dict(rate=0.9, dur=1.0, fade_out=0.3, lowpass=1000),
     "ONE camera swing to side-on"),
    ("B05.2", "side", "sub_futuristic_bass.mp3", -12, dict(rate=0.9, lowpass=150, edge="end", offset=0.02),
     "camera lands side-on: soft sub boom"),
    ("B05.3", "surface", "glass_plate_slide.mp3", -18, dict(rate=0.9, lowpass=2500, offset=-0.1),
     "the brass-and-glass level slides up the limb"),
    ("B05.4", None, "whoosh_cine_fast.mp3", -20, dict(**{"from": 0.8}, dur=0.4, fade_out=0.1, lowpass=3000, offset=-0.34),
     "gold rays shoot sideways to the tube line"),
    ("B05.4", "height", "glass_hit_metal.mp3", -18, dict(rate=1.35, highpass=300, edge="end", offset=0.02),
     "the gold arc straightens and locks as a bar"),
    ("B05.4", "flatter", "impact_drum_deep.mp3", -16, dict(rev_tail=1.3, rate=0.95, lowpass=800, align="peak", edge="end"),
     "three violet copies stack beside the gold bar (dark reverse swell)..."),
    ("B05.4", "flatter", "heart_deep_impact.mp3", -12, dict(rate=0.9, dur=1.5, fade_out=0.6, edge="end", offset=0.03),
     "  ...into a firm low impact, '3x flatter'"),
    ("B05.5", "three", "swoosh_cine.mp3", -20, dict(rate=1.1, **{"from": 0.4}, dur=0.6, fade_out=0.2, lowpass=1500, offset=0.13),
     "tile square stretches 3x wide"),
    ("B05.5", "three", "riser_space_stutter.mp3", -16, dict(nth=1, **{"from": 5.0}, dur=1.5, fade_in=1.0, lowpass=900, offset=-0.54),
     "tiles squash 3x flat: tonal riser ending dead at the silence"),
    ("B05.5", "same", "impact_epic_movie.mp3", -8, dict(rate=1.06, **{"from": 1.0}, dur=2.4, fade_out=0.8, align="peak"),
     "'same area': strip and square flash gold"),
    ("B05.5", "area", "shimmer_sparkle_whoosh.mp3", -20, dict(rate=1.1, dur=1.0, fade_out=0.4, edge="end"),
     "  shimmer tail, '9 = 9' (honest-map answer)"),
    ("B05.5", "match", "impact_big_cine.mp3", -9, dict(rate=0.97, lowpass=2500, align="peak"),
     "pull-out to 3/4, coins push out: swell into 'match'"),
    ("B05.5", "match", "braam_threat_trumpets.mp3", -12, dict(dur=2.2, fade_out=0.9),
     "BRAAM 3/4: all patches flash gold, x1.00 on every coin"),
    # ── S06 the price ───────────────────────────────────────────────────────────────────────
    ("B06.1", None, "paper_scroll.mp3", -18, dict(rate=0.85, lowpass=3000, offset=-0.05),
     "the tube unrolls onto the desk"),
    ("B06.1", "keeps", "swoosh_long_sweep.mp3", -18, dict(**{"from": 0.2}, dur=1.0, fade_out=0.35, lowpass=2000, offset=0.1),
     "14 true-size Greenlands stream down the Atlantic"),
    ("B06.1", "size", "sub_futuristic_bass.mp3", -12, dict(lowpass=150, edge="end"),
     "they lock beside Africa: callback to 'fourteen'..."),
    ("B06.1", "size", "braam_horn_trailer_hit.mp3", -16, dict(dur=1.5, fade_out=0.8, lowpass=400, edge="end"),
     "  ...the hook's braam, low-passed (an echo, not a 5th braam)"),
    ("B06.1", "price", "sub_short_bass_hit.mp3", -12, dict(rate=0.9, lowpass=200, edge="end", offset=0.02),
     "'The price?': sub drop"),
    ("B06.1", "squashed", "impact_drum_deep.mp3", -14, dict(rate=0.85, lowpass=500, offset=0.3),
     "violet arrows press the true shapes flat"),
    ("B06.2", None, "paper_slide.mp3", -18, dict(rate=0.95, lowpass=2500, offset=-0.08),
     "the Mercator sheet slides in above Lambert"),
    ("B06.2", "shapes", "sub_rumble_hum.mp3", -14, dict(dur=2.0, fade_out=1.2, edge="end"),
     "scorecard complete: low tension drop into S07"),
    # ── S07 back to the news ────────────────────────────────────────────────────────────────
    ("B07.1", "archimedes", "cymbal_crash_pd.ogg", -20, dict(rev_tail=0.95, lowpass=3000, align="peak", offset=-0.05),
     "crane to 3/4 into history (museum-air reverse swell)"),
    ("B07.1", "archimedes", "metal_whoosh_hit.mp3", -16, dict(rate=0.8, **{"from": 0.2}, dur=2.0, fade_out=1.0, lowpass=3500, edge="end"),
     "the tube turns into a brass can: struck brass bowl"),
    ("B07.1", "it", "glass_plate_slide.mp3", -18, dict(nth=0, edge="end", offset=0.03),
     "the glass slicing plane descends and stops"),
    ("B07.1", "slice", "blade_swish.mp3", -20, dict(offset=-0.1),
     "the plane runs down fast, 8 bands stripe ball and can"),
    ("B07.1", "map", "map_open_oga.wav", -18, dict(rate=0.95, dur=1.2, fade_out=0.35, lowpass=3000, edge="end", offset=-0.05),
     "the striped can unrolls onto the desk as Lambert's map"),
    ("B07.2", "equal", "impact_trailer_epic.mp3", -8, dict(rate=0.95, **{"from": 0.5}, align="peak"),
     "edges bend into Equal Earth, 'EQUAL EARTH 2018' stamps in"),
    ("B07.2", "un", "whoosh_cine_fast.mp3", -24, dict(rate=1.15, **{"from": 0.6}, dur=0.35, fade_out=0.1, highpass=1500, offset=-0.35),
     "the headline strip flicks in"),
    ("B07.2", "every", "shimmer_light_sweep.mp3", -20, dict(**{"from": 0.8}, dur=1.4, fade_out=0.5, align="peak"),
     "stripes flash gold from the equator out (honest-map answer)"),
    ("B07.3", "every", "paper_quick_move.mp3", -18, dict(rate=0.75, lowpass=3500),
     "the sheet flips Mercator -> Lambert -> Equal Earth (one riffle)"),
    ("B07.3", "the", "heart_deep_impact.mp3", -14, dict(rate=1.1, dur=1.2, fade_out=0.5, offset=-0.02),
     "the headline strip slides back: news-desk thump"),
    ("B07.3", "world", "riser_space_stutter.mp3", -16, dict(rate=1.05, **{"from": 5.04}, dur=1.15, fade_in=0.8, lowpass=900, offset=-0.07),
     "camera eases in: tonal riser, dies dry on 'that's'"),
    ("B07.3", "honest", "impact_whoosh_deep.mp3", -5, dict(rate=0.95, dur=1.6, fade_out=0.5, align="peak"),
     "THE THESIS: gold frame flashes, Africa and Greenland glow..."),
    ("B07.3", "honest", "braam_warfare_horn.mp3", -8, dict(dur=1.2, fade_out=0.5),
     "  BRAAM 4/4 (ends before the seam)"),
    ("B07.3", "size", "shimmer_glitter_shot.mp3", -20, dict(**{"from": 0.85}, dur=0.55, fade_out=0.25, offset=0.01),
     "  shimmer under 'size' (honest-map answer)"),
    ("B07.3", "size", "cymbal_crash_pd.ogg", -20, dict(rev_tail=0.35, lowpass=3000, edge="end", offset=0.02),
     "loop seam: reverse swell into frame 0's sub downbeat"),
]


def rev_from(file, d, rate, within=None):
    """`from` that keeps the last d s of the reversed (and rate-changed) file before its forward peak."""
    x = mix.decode_stereo(VD / "assets" / "sfx" / C / file)
    w = int(0.01 * mix.RATE)
    e = np.convolve(np.abs(x).max(1), np.ones(w) / w, "same")
    pk = int(np.argmax(e[: int(within * mix.RATE)] if within else e))
    rev_peak = (len(x) - 1 - pk) / mix.RATE / rate
    return round(max(rev_peak - d, 0.0), 3)


lines = ["# GENERATED by sound/make_sfx_cine.py: edit the script, not this file.", ""]
for beat, word, f, g, o, what in CUES:
    o = dict(o)
    lines += [f"# {what}", "[[cue]]", f'beat = "{beat}"']
    if word:
        lines.append(f'word = "^{word}$"')
    if "rev_tail" in o:
        d = o.pop("rev_tail")
        o["reverse"] = True
        o["from"] = rev_from(f, d, o.get("rate", 1.0), 2.0 if f.startswith("cymbal") else None)
        o["dur"] = d
    for k in ("nth", "edge", "offset"):
        if k in o:
            v = o.pop(k)
            lines.append(f'{k} = "{v}"' if isinstance(v, str) else f"{k} = {v}")
    lines += [f'file = "{C}{f}"', f"gain = {float(g)}"]
    for k, v in o.items():
        if isinstance(v, bool):
            lines.append(f"{k} = {'true' if v else 'false'}")
        elif isinstance(v, str):
            lines.append(f'{k} = "{v}"')
        else:
            lines.append(f"{k} = {v}")
    lines.append("")
(HERE / "sfx_cine.toml").write_text("\n".join(lines), encoding="utf-8")

beats, _ = mix.timeline(VD, "draft")
import tomllib  # noqa: E402

for c in tomllib.loads((HERE / "sfx_cine.toml").read_text(encoding="utf-8")).get("cue", []):
    print(f"{mix.cue_time(beats, c):7.2f}  {c['gain']:6.1f}  {c['file'][len(C):]}")
print(f"{len(CUES)} cues")
