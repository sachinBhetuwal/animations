r"""Write sound/sfx.toml (kit.mix [mix] sfx_cues): sampled SFX on the words where the picture acts.

    .venv\Scripts\python.exe videos\honest-map\sound\make_sfx.py

Sources (assets\sfx, all CC0, assets\LICENSES.md): Kenney Interface Sounds, Kenney RPG Audio.
One sound family per meaning (sound_design.md): paper = sheets (book flips, cloth), coins = the
gold coins and Greenland copies, gold chime = 'honest' / equal area, metal = the brass can,
knife = slices, plucks = candidates/verdicts, error blips = the lie. No rapid clicks.
"""

from pathlib import Path

HERE = Path(__file__).resolve().parent
UI = "kenney_interfaceSounds/Audio/"
RPG = "RPGsounds_Kenney/OGG/"

# (beat, word regex or None, offset, file, gain dB, rate)
CUES = [
    # S01 hook: the vote, the lie
    ("B01.1", "^un$", 0.2, UI + "maximize_002.ogg", -17, 0.8),     # studs lighting
    ("B01.1", "^164$", 0.0, UI + "confirmation_001.ogg", -11, 0.8),  # the gold count lands
    ("B01.1", "^1$", 0.0, UI + "error_004.ogg", -15, 0.7),          # the red one
    ("B01.1", "^small$", 0.0, UI + "minimize_004.ogg", -16, 0.7),   # the swollen north tints
    ("B01.2", "^mercator$", 0.0, RPG + "bookPlace1.ogg", -13, 1.0),  # cartouche stamp
    ("B01.2", "^looks$", 0.0, RPG + "cloth2.ogg", -17, 1.0),         # Greenland slides south
    ("B01.2", "^times$", 0.0, RPG + "handleCoins.ogg", -14, 1.0),    # 13 copies drop into Africa
    ("B01.3", "^why$", 0.0, RPG + "cloth3.ogg", -16, 1.3),           # they fly home
    ("B01.3", "^this$", -0.1, UI + "scratch_001.ogg", -12, 0.8),     # red pen
    ("B01.3", "^wrong$", 0.1, UI + "scratch_002.ogg", -13, 0.9),
    # S02
    ("B02.1", "^earth$", 0.0, RPG + "bookFlip1.ogg", -14, 0.8),      # the sheet curls into the globe
    ("B02.1", "^won't$", 0.0, RPG + "creak1.ogg", -16, 1.0),         # the globe refuses
    ("B02.1", "^press$", -0.6, RPG + "dropLeather.ogg", -15, 1.2),   # the orange rolls in
    ("B02.1", "^flat$", -0.05, UI + "glass_002.ogg", -12, 0.6),      # the glass plate lands (2nd 'flat')
    ("B02.1", "^tears$", 0.0, RPG + "cloth4.ogg", -10, 1.2),         # rip
    ("B02.2", "^stretches$", 0.0, RPG + "creak2.ogg", -14, 1.2),
    ("B02.2", "^question$", 0.0, UI + "pluck_001.ogg", -15, 0.9),    # three candidates
    ("B02.2", "^question$", 0.16, UI + "pluck_001.ogg", -15, 1.0),
    ("B02.2", "^question$", 0.32, UI + "pluck_001.ogg", -15, 1.12),
    # S03
    ("B03.1", "^mercator$", 0.0, RPG + "bookOpen.ogg", -14, 1.0),    # portrait card
    ("B03.1", "^sailors$", -0.1, RPG + "bookPlace2.ogg", -14, 1.3),  # the ship sets down
    ("B03.1", "^straight$", 0.0, RPG + "cloth1.ogg", -17, 0.7),      # sailing
    ("B03.1", "^compass$", 0.0, UI + "confirmation_002.ogg", -14, 0.9),  # 'one heading'
    ("B03.2", None, 0.2, RPG + "handleCoins2.ogg", -15, 1.0),        # the coin sets down
    ("B03.2", "^four$", 0.0, RPG + "handleCoins.ogg", -12, 0.9),     # four coins pour in
    ("B03.2", "^sixty$", 0.0, UI + "pluck_002.ogg", -14, 0.8),
    ("B03.3", "^greenland$", 0.0, UI + "maximize_006.ogg", -13, 0.7),   # swells on the way home
    ("B03.3", "^doesn't$", 0.0, RPG + "metalClick.ogg", -12, 1.0),      # Africa's copy fits
    ("B03.4", "^keep$", 0.0, RPG + "handleCoins2.ogg", -14, 1.1),       # coins land on the globe
    ("B03.4", "^honest$", 0.0, UI + "glass_001.ogg", -10, 0.75),        # the gold equator
    # S04
    ("B04.1", "^here's$", 0.0, RPG + "bookFlip2.ogg", -14, 1.0),     # the sheet slides in
    ("B04.1", "^wrap$", 0.0, RPG + "cloth2.ogg", -14, 0.8),
    ("B04.1", "^project$", 0.0, UI + "maximize_008.ogg", -14, 0.6),  # the scan sweeps
    ("B04.1", "^unroll$", 0.0, RPG + "bookFlip3.ogg", -12, 0.7),
    ("B04.2", "^greenland$", 0.1, UI + "minimize_004.ogg", -14, 0.8),  # Mercator's giant collapses
    ("B04.2", "^africa$", 0.1, UI + "drop_002.ogg", -15, 1.0),
    ("B04.2", "^honest$", 0.0, UI + "glass_003.ogg", -15, 1.0),
    ("B04.2", "^just$", 0.0, UI + "error_006.ogg", -15, 0.8),         # the doubt
    # S05
    ("B05.1", None, 0.0, RPG + "bookFlip1.ogg", -15, 0.7),            # re-roll
    ("B05.1", "^narrow$", 0.0, UI + "pluck_001.ogg", -15, 0.8),
    ("B05.1", "^stretches$", 0.0, UI + "maximize_004.ogg", -13, 0.7),
    ("B05.1", "^wider$", 0.0, UI + "confirmation_003.ogg", -14, 1.0),
    ("B05.2", "^bigger$", -0.2, UI + "maximize_002.ogg", -14, 1.2),   # the ghost blooms
    ("B05.2", "^look$", -0.4, RPG + "cloth3.ogg", -14, 0.6),          # the swing
    ("B05.3", "^tilts$", -0.3, RPG + "creak3.ogg", -15, 1.2),         # the level lies down
    ("B05.3", "^walk$", 0.0, RPG + "footstep01.ogg", -17, 1.0),       # the walker
    ("B05.3", "^walk$", 0.33, RPG + "footstep02.ogg", -17, 1.0),
    ("B05.3", "^walk$", 0.66, RPG + "footstep03.ogg", -17, 1.0),
    ("B05.3", "^little$", 0.0, UI + "tick_002.ogg", -13, 1.4),
    ("B05.4", "^projection$", 0.0, UI + "drop_003.ogg", -15, 1.0),    # rays
    ("B05.4", "^keeps$", 0.2, UI + "maximize_003.ogg", -15, 0.8),     # the arc straightens
    ("B05.4", "^flatter$", 0.0, UI + "minimize_002.ogg", -13, 0.7),   # three heights, squash
    ("B05.5", "^wider$", 0.0, UI + "maximize_004.ogg", -15, 1.0),
    ("B05.5", "^flatter$", 0.0, UI + "minimize_004.ogg", -15, 1.0),
    ("B05.5", "^same$", 0.0, UI + "confirmation_001.ogg", -12, 0.9),
    ("B05.5", "^latitude$", 0.0, RPG + "handleCoins2.ogg", -15, 1.0),  # coins push out
    ("B05.5", "^exactly$", 0.0, UI + "confirmation_004.ogg", -13, 1.0),
    # S06
    ("B06.1", "^country$", 0.0, UI + "maximize_009.ogg", -16, 0.8),   # the ripple
    ("B06.1", "^true$", -0.2, RPG + "handleCoins.ogg", -14, 1.0),     # 14 copies stream
    ("B06.1", "^squashed$", 0.0, UI + "minimize_007.ogg", -12, 0.6),
    ("B06.2", None, 0.0, RPG + "bookFlip3.ogg", -14, 1.0),            # Mercator's sheet slides in
    ("B06.2", "^sizes$", 0.0, UI + "pluck_001.ogg", -13, 0.8),
    ("B06.2", "^shapes$", 0.0, UI + "pluck_002.ogg", -13, 1.2),
    # S07
    ("B07.1", None, 0.1, RPG + "bookFlip1.ogg", -15, 0.8),            # rolls into the tube
    ("B07.1", "^archimedes$", 0.1, RPG + "metalPot1.ogg", -12, 0.8),  # brass can
    ("B07.1", "^same$", -0.2, RPG + "knifeSlice.ogg", -12, 1.0),      # the plane cuts
    ("B07.1", "^slice$", 0.0, RPG + "knifeSlice2.ogg", -13, 1.0),
    ("B07.1", "^slice$", 0.45, RPG + "knifeSlice.ogg", -14, 1.1),
    ("B07.1", "^lambert$", 0.0, RPG + "bookOpen.ogg", -14, 1.0),
    ("B07.1", "^map$", 0.0, RPG + "bookFlip3.ogg", -12, 0.7),         # unrolls
    ("B07.2", "^equal$", 0.1, RPG + "cloth1.ogg", -15, 0.8),          # the bend
    ("B07.2", "^un$", 0.0, RPG + "bookPlace1.ogg", -15, 1.0),         # strip flick
    ("B07.2", "^same$", 0.0, UI + "confirmation_001.ogg", -13, 0.9),
    ("B07.2", "^size$", 0.0, RPG + "handleCoins2.ogg", -15, 1.0),     # ghosts
    ("B07.3", "^every$", 0.05, RPG + "bookFlip1.ogg", -13, 1.0),      # the flip-through
    ("B07.3", "^every$", 0.53, RPG + "bookFlip2.ogg", -13, 1.0),
    ("B07.3", "^every$", 1.01, RPG + "bookFlip3.ogg", -13, 1.0),
    ("B07.3", "^un$", 0.0, RPG + "bookPlace2.ogg", -14, 1.0),         # the strip returns
    ("B07.3", "^honest$", 0.0, UI + "confirmation_001.ogg", -11, 0.8),
]

lines = ["# GENERATED by sound/make_sfx.py: edit the script, not this file.", ""]
for beat, word, off, f, g, r in CUES:
    lines += ["[[cue]]", f'beat = "{beat}"']
    if word:
        lines.append(f'word = "{word}"')
        if beat == "B02.1" and word == "^flat$":
            lines.append("nth = 1")
    if off:
        lines.append(f"offset = {off}")
    lines += [f'file = "{f}"', f"gain = {float(g)}", f"rate = {r}", ""]
(HERE / "sfx.toml").write_text("\n".join(lines), encoding="utf-8")
print(f"{len(CUES)} cues")
