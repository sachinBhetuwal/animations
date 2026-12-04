# Licences: honest-map

Every third-party asset in this video. Keep the proof links: free tracks are sometimes hit by
Content ID claims anyway, and this is what disputes them.

## Images and map data

See `media/CREDITS.md`. Natural Earth outlines are public domain. The three portraits (Mercator,
Archimedes, Lambert) are public domain but **not downloaded yet**: the video shows placeholder
cards until they are saved by hand.

## Music

| file | track | author | source | licence | proof | attribution (must appear) | cleared for |
|---|---|---|---|---|---|---|---|
| `music/investigations.mp3` (3,745,876 bytes, 93.5 s) | "Investigations" | Kevin MacLeod | https://incompetech.com/music/royalty-free/mp3-royaltyfree/Investigations.mp3, downloaded 2026-11-21 (user's pick) | CC BY 4.0 | https://incompetech.com/music/royalty-free/licenses/ · http://creativecommons.org/licenses/by/4.0/ | "Investigations" Kevin MacLeod (incompetech.com) Licensed under Creative Commons: By Attribution 4.0 License http://creativecommons.org/licenses/by/4.0/ | YouTube Shorts and Instagram Reels, with the attribution text in the description / caption. |

Underscore candidates (downloaded 2026-11-21 with the user's yes, Gate E round 1: "beats that show anticipation", not a song). All are by Kevin MacLeod, from `https://incompetech.com/music/royalty-free/mp3-royaltyfree/<Title>.mp3`, CC BY 4.0, with the same proof links. The attribution text is the same as above with the title swapped: "<Title>" Kevin MacLeod (incompetech.com) Licensed under Creative Commons: By Attribution 4.0 License http://creativecommons.org/licenses/by/4.0/

| file | title | bytes |
|---|---|---|
| `music/hitman.mp3` | Hitman | 8,035,387 |
| `music/volatile_reaction.mp3` | Volatile Reaction | 5,293,585 |
| `music/movement_proposition.mp3` | Movement Proposition | 5,642,584 |
| `music/impact_moderato.mp3` | Impact Moderato | 3,031,166 |
| `music/impact_intermezzo.mp3` | Impact Intermezzo | 2,598,578 |
| `music/impact_andante.mp3` | Impact Andante | 6,758,317 |
| `music/impact_lento.mp3` | Impact Lento | 8,427,019 |
| `music/interloper.mp3` | Interloper | 10,639,852 |

Every track used in the final mix must be credited in the description, one line each.

**Final mix (2026-11-22, "The clock and the boom"): NO MacLeod track is used any more.** The music
is the beat stem sequenced by `sound/make_beat.py` from the sound effects below. Investigations,
Hitman, Volatile Reaction, Movement Proposition, Impact Moderato, Impact Intermezzo, Impact Andante,
Impact Lento and Interloper all stay on disk for the round-4 A/B (`music_automation.toml`) but are
not in `mixed.mp4`, so no MacLeod credit line is needed unless that mix is restored.

The track is cut into sections (sound/make_score.py) and low-passed in places; CC BY allows
adaptation with the credit.

## Sound effects

| folder | pack | author | licence | used |
|---|---|---|---|---|
| `sfx/kenney_interfaceSounds/Audio/` | Interface Sounds | Kenney (kenney.nl) | CC0 1.0 | plucks, confirmations, glass, error blips, maximize/minimize, scratches |
| `sfx/RPGsounds_Kenney/OGG/` | RPG Audio | Kenney (kenney.nl) | CC0 1.0 | book flips, cloth, coins, creaks, knife slices, metal pot, footsteps |
| `sfx/gen/` | impact_low, impact_soft, riser_1s5, riser_2s | our own (rendered in-house for gps-four-satellites) | none needed | music stingers |

Copied from `videos\gps-four-satellites\assets\sfx\`; no credit is required (CC0). These were rejected as not cinematic (Gate E round 1) and are replaced by the set below.

### Cinematic set: `sfx/cinematic/` (63 files, 8,486,464 bytes, downloaded 2026-11-21 with the user's yes)

Per-file URLs, sizes and the reason for each pick are in `sound/sfx_sources.md`. Every byte count matched the HEAD request.

| source | files | licence | proof | credit | cleared for |
|---|---|---|---|---|---|
| Mixkit (assets.mixkit.co preview MP3s) | 58 (all `*.mp3` except `paper_rip_oga`) | Mixkit Sound Effects Free License | https://mixkit.co/license/ · FAQ https://mixkit.co/free-sound-effects/ ("fine to use our sound effects in video projects that you upload to YouTube") | not required ("appreciated") | YouTube and Instagram, inside our video; never redistributed as sounds on their own |
| OpenGameArt | `map_open_oga.wav`, `map_close_oga.wav` (Spring Spring), `paper_rip_oga.mp3` (Luckius), `coin_drop_oga.wav` (Vinrax) | CC0 1.0 | https://opengameart.org/content/opening-and-closing-a-map-sounds · /various-paper-sound-effects · /coin-drop | not required | any platform |
| Wikimedia Commons | `cymbal_crash_pd.ogg` (CrashCymbalSample.ogg) | Public domain | https://commons.wikimedia.org/wiki/File:CrashCymbalSample.ogg | not required | any platform |

Mixkit's llm-info page carries text aimed at AI assistants, so the licence terms above come only from its FAQ and licence page.

### Beat kit: `sfx/beat/` (downloaded 2026-11-22 with the user's yes; sizes matched HEAD)

| file | source | licence | proof | credit | used |
|---|---|---|---|---|---|
| `AcousticKitTwoHanded.xrni` (18,768,099 bytes; Renoise instrument = zip) and the 17 samples extracted to `acoustic_kit/` (kick stop 4/5, kick reso 4/5/6, snare centre L/R 2-4, snare edge L/R 2-3, rim L2, rim R4) | crash_noise_division, https://files.renoise.com/forum/downloads/Instruments/Crash_noise_division-Acoustic_Kit_Two_Handed/ | CC0 1.0 | `LICENSE_acoustic_kit.txt` ("CC0, Public Domain", from the same folder) · description.html there | not required | kick, backbeat snare, 8th roll, rim |
| `taiko_dry.mp3` (Mixkit 558 "Tribal dry drum", 17,695 bytes) | https://assets.mixkit.co/active_storage/sfx/558/558-preview.mp3 | Mixkit Sound Effects Free License | https://mixkit.co/license/ | not required | taiko build layer |
| `taiko_hand.mp3` (Mixkit 562 "Hand tribal drum", 30,057 bytes) | https://assets.mixkit.co/active_storage/sfx/562/562-preview.mp3 | Mixkit SFX Free License | same | not required | taiko build layer (alternate hand) |
| `roll_tension.mp3` (Mixkit 577 "Tension and suspense drum roll", 433,120 bytes) | https://assets.mixkit.co/active_storage/sfx/577/577-preview.mp3 | Mixkit SFX Free License | same | not required | crescendo rolls into "Equal" and "honest" |

The beat also uses, from `sfx/cinematic/`: clock_tick_close (the TICK), sub_drum_bass_hit,
sub_knocking, sub_rumble_hum, riser_trailer, cymbal_crash_pd (reversed) and impact_whoosh_deep (the
BOOM). No credit line is required for anything in the final mix except the voice note below.

## Voice

Narration synthesised with Microsoft Edge neural TTS via edge-tts 7.3.1 (voice
en-US-AndrewMultilingualNeural). No commercial licence is granted for edge-tts output; see the
pipeline note in videos\sphere-area\assets\LICENSES.md. Swappable backend if needed: Azure AI
Speech free tier, Kokoro-82M.
