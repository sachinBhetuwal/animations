# Licences: newton-moon (sound)

Every third-party sound in this video. Images are in `media/CREDITS.md`. Keep the proof links: free
sounds sometimes get Content ID claims anyway, and these links are what you dispute them with.

## Music

**No music track is used.** The music is the beat stem `build/beat/beat_stem_<profile>.wav`, sequenced
by `sound/make_beat.py` from the sound effects below. It needs no credit line.
`[metadata] music_credit` names the sources out of courtesy.

## Sound effects

**Copied 2026-11-23. Nothing was downloaded for this video.** The files come from
`videos/ocean-waves/assets/sfx/` (itself copied from honest-map) and `videos/honest-map/assets/sfx/`.
The original downloads were made for honest-map with the user's yes: the cinematic set on 2026-11-21
and the beat kit on 2026-11-22. Their URLs and HEAD-checked sizes are in
`videos/honest-map/assets/LICENSES.md` and `videos/honest-map/sound/sfx_sources.md`. Sizes below are
the copies on disk; they match the originals.

### `sfx/beat/acoustic_kit/`: Renoise "Acoustic Kit Two Handed" samples (CC0)

| file(s) | bytes | role |
|---|---|---|
| `kick_stop_4.flac`, `kick_stop_5.flac`, `kick_reso_5.flac` | 124,106 / 121,951 / 149,911 | kick (round-robin, trimmed to 0.22 s) |
| `snare_center_l_3.flac`, `snare_center_r_3.flac`, `snare_center_l_4.flac`, `snare_center_r_4.flac` | 317,015 / 280,920 / 251,824 / 256,541 | payoff backbeat |
| `snare_edge_l_2.flac`, `snare_edge_r_2.flac`, `snare_edge_l_3.flac`, `snare_edge_r_3.flac` | 315,418 / 277,951 / 331,249 / 273,058 | crescendo into the stop before "around" |
| `snare_rim_l_2.flac`, `snare_rim_r_4.flac` | 320,016 / 264,063 | rim backbeat |
| `hat_closed_l_2.flac`, `hat_closed_l_3.flac`, `hat_closed_r_2.flac`, `hat_closed_r_3.flac` | 312,972 / 293,706 / 281,190 / 291,778 | shaker (first 60 ms, HP 6.5 kHz) |
| `hat_open_l_2.flac`, `hat_open_r_2.flac` | 775,081 / 775,989 | the wash |
| `../LICENSE_acoustic_kit.txt` | 19 | licence record |

- **Source:** crash_noise_division, "Acoustic Kit Two Handed" (Renoise instrument),
  https://files.renoise.com/forum/downloads/Instruments/Crash_noise_division-Acoustic_Kit_Two_Handed/
  (AcousticKitTwoHanded.xrni, downloaded 2026-11-22). The samples were extracted from that `.xrni`.
- **Licence:** CC0 1.0. Proof: `sfx/beat/LICENSE_acoustic_kit.txt` ("CC0, Public Domain") and
  https://creativecommons.org/publicdomain/zero/1.0/
- **Attribution:** not required.
- **Platforms:** any.

### `sfx/beat/`: Mixkit drums

| file | bytes | source (downloaded 2026-11-22) | role |
|---|---|---|---|
| `taiko_dry.mp3` | 17,695 | Mixkit 558 "Tribal dry drum", https://assets.mixkit.co/active_storage/sfx/558/558-preview.mp3 | taiko, and (varispeeded ×1.45) the small hand drum |
| `taiko_hand.mp3` | 30,057 | Mixkit 562 "Hand tribal drum", https://assets.mixkit.co/active_storage/sfx/562/562-preview.mp3 | taiko, and (varispeeded ×1.6) the small hand drum |
| `roll_tension.mp3` | 433,120 | Mixkit 577 "Tension and suspense drum roll", https://assets.mixkit.co/active_storage/sfx/577/577-preview.mp3 | the roll into the stop before "around" |

### `sfx/cinematic/`

| file | bytes | source (downloaded 2026-11-21) | role |
|---|---|---|---|
| `clock_tick_close.mp3` | 107,953 | Mixkit 1059 "Tick tock clock close up", https://assets.mixkit.co/active_storage/sfx/1059/1059-preview.mp3 | **the TICK** (signature 1): one tick plus one tock |
| `impact_big_cine.mp3` | 225,505 | Mixkit 788 "Big cinematic impact", https://assets.mixkit.co/active_storage/sfx/788/788-preview.mp3 | part of the BOOM: the swell and the hit tail |
| `heart_deep_impact.mp3` | 111,276 | Mixkit 498 "Deep heartbeat impact", https://assets.mixkit.co/active_storage/sfx/498/498-preview.mp3 | part of the BOOM: the thud |
| `sub_drum_bass_hit.mp3` | 53,030 | Mixkit 2294 "Drum bass hit", https://assets.mixkit.co/active_storage/sfx/2294/2294-preview.mp3 | sub layer under the kick; the kit impact (cannon shots, crash) |
| `sub_rumble_hum.mp3` | 236,030 | Mixkit 2297 "Bass rumble hum", https://assets.mixkit.co/active_storage/sfx/2297/2297-preview.mp3 | the drone |
| `riser_trailer.mp3` | 82,884 | Mixkit 790 "Cinematic trailer riser", https://assets.mixkit.co/active_storage/sfx/790/790-preview.mp3 | risers into the stops (LP 1.4 kHz) |
| `cymbal_crash_pd.ogg` | 812,844 | Wikimedia Commons `File:CrashCymbalSample.ogg`, https://commons.wikimedia.org/wiki/File:CrashCymbalSample.ogg | the crash on "Same", and reversed for the two rewinds |
| `boom_fall.wav` | (generated) | **derived** by `sound/make_beat.py` from Mixkit 788 and Mixkit 498 (above) | **the BOOM** (signature 2), `sound/sfx_boom.toml` |

| `whoosh_cine_fast.mp3` | 44,574 | Mixkit 1492 "Cinematic whoosh fast transition", https://assets.mixkit.co/active_storage/sfx/1492/1492-preview.mp3 (copied from honest-map) | S02 whip pan |
| `whoosh_deep_air.mp3` | 92,185 | Mixkit 2604 "Deep air woosh", https://assets.mixkit.co/active_storage/sfx/2604/2604-preview.mp3 (copied from honest-map) | flight of cannonballs 1 and 2 |
| `swoosh_long_sweep.mp3` | 136,017 | Mixkit 167 "Long sweeping air swoosh", https://assets.mixkit.co/active_storage/sfx/167/167-preview.mp3 (copied from honest-map) | flight of cannonball 3 |

### `sfx/story/`: story SFX (revision 3), downloaded 2026-11-23 with the user's yes

The coordinator downloaded these. Sizes match the HEAD check in `sound/sound_bible.md` ("SFX layer
(revision 3)").

| file | bytes | source | licence | role |
|---|---|---|---|---|
| `cannon_fire_oga.ogg` | 179,939 | OpenGameArt "Cannon fire" by Thimras, https://opengameart.org/content/cannon-fire, file https://opengameart.org/sites/default/files/cannon_fire_0.ogg | **CC0 1.0** (the page's License field; https://creativecommons.org/publicdomain/zero/1.0/) | the cannon blast ×3 |
| `hit_gravel.mp3` | 43,846 | Mixkit 756 "Falling hit on gravel", https://assets.mixkit.co/active_storage/sfx/756/756-preview.mp3 | Mixkit Free | cannonball landings |
| `debris_dust_short.mp3` | 56,264 | Mixkit 404 "Dusty debris short fall", https://assets.mixkit.co/active_storage/sfx/404/404-preview.mp3 | Mixkit Free | dust on the landings |
| `creak_short.mp3` | 25,365 | Mixkit 176 "Short creaking floorboard", https://assets.mixkit.co/active_storage/sfx/176/176-preview.mp3 | Mixkit Free | carriage recoil ×3 |
| `creak_wood_scrap.mp3` | 51,082 | Mixkit 3157 "Creaky wooden scrap", https://assets.mixkit.co/active_storage/sfx/3157/3157-preview.mp3 | Mixkit Free | the cannon rolling in |
| `explosion_rocks_debris.mp3` | 350,345 | Mixkit 1703 "Explosion with rocks debris", https://assets.mixkit.co/active_storage/sfx/1703/1703-preview.mp3 | Mixkit Free | the what-if Moon crash |
| `grass_heavy_step.mp3` | 20,249 | Mixkit 1922 "Heavy grass step", https://assets.mixkit.co/active_storage/sfx/1922/1922-preview.mp3 | Mixkit Free | apple landings (S02, S04, S05) |

- **OGA file:** CC0, so no attribution is required. A courtesy credit is "Cannon fire" by Thimras
  (OpenGameArt). Platforms: any.

**Mixkit files**
- **Licence:** Mixkit Sound Effects Free License. Proof: https://mixkit.co/license/ and the FAQ at
  https://mixkit.co/free-sound-effects/, which says: "fine to use our sound effects in video projects
  that you upload to YouTube".
- **Attribution:** not required.
- **Platforms:** YouTube and Instagram, inside our video. The sounds are never redistributed on
  their own.

**`cymbal_crash_pd.ogg`**
- **Licence:** public domain, according to the Commons file metadata.
- **Attribution:** not required.
- **Platforms:** any.

All of these are used edited: trimmed, filtered, varispeeded, reversed, layered and sequenced. Every
licence above allows that.

## Voice

The narration is Gemini TTS (`gemini-3.8-flash-tts`, voice Sadaltager). See `project.toml [voice]`.
