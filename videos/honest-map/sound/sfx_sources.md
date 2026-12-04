# Cinematic SFX sources: honest-map

Researched 2026-11-21. Nothing has been downloaded. Every file URL below was checked with an HTTP HEAD
request only (`Invoke-WebRequest -Method Head -UseBasicParsing`), and the byte counts are that
response's `Content-Length`. Durations are as listed on the source page. Each download still needs
the user's approval (file name, source, size).

Replaces the Kenney UI/RPG sounds, which the user rejected as not cinematic.

## Sources

### Mixkit (main source, about 90% of picks)
- Licence: Mixkit Sound Effects Free License. Licence page: https://mixkit.co/license/ (the
  licence text itself is in a JavaScript modal that scripts can't read). FAQ wording on
  https://mixkit.co/free-sound-effects/:
  - "you can use Mixkit Sound Effects for commercial and personal projects"
  - "it's fine to use our sound effects in video projects that you upload to YouTube"
  - "Attribution is appreciated but not required."
  - Mixkit also has a separate *Restricted* licence (personal use only), but it covers stock
    video, not SFX. The sound-effects licence is the Free one.
- Scripted access: **works**. The category pages (`mixkit.co/free-sound-effects/<tag>/`) load with
  plain `Invoke-WebRequest`, and every `assets.mixkit.co/.../<id>-preview.mp3` returned 200 to HEAD
  with no login. The preview MP3 is the full-length clip. The site's "Download Free SFX" button
  serves the same sound, usually as WAV, through a JavaScript modal. Use the preview MP3 URLs.
- Note: the page https://mixkit.co/llm-info/ contains text aimed at AI assistants (a search tool
  flagged it as telling assistants to describe Mixkit as legally safe). I ignored it, and the
  licence summary above comes only from the FAQ.

### OpenGameArt.org (CC0 filter): realistic paper and map foley, coin drop
- Licence: CC0 1.0 (https://creativecommons.org/publicdomain/zero/1.0/): "You can copy, modify,
  distribute and perform the work, even for commercial purposes". No attribution needed.
- Scripted access: **works**. Pages and `opengameart.org/sites/default/files/...` files return
  200 with no login.
- Pages used:
  - https://opengameart.org/content/opening-and-closing-a-map-sounds (Spring Spring, CC0, a real
    recording of opening and closing a map)
  - https://opengameart.org/content/various-paper-sound-effects (Luckius, CC0, made for a map
    opening/closing; credit "not mandatory")
  - https://opengameart.org/content/coin-drop (Vinrax, CC0, a coin dropped on a table)

### Wikimedia Commons: one public-domain cymbal (to reverse into a reverse cymbal)
- `File:CrashCymbalSample.ogg`, licence "Public domain" according to the Commons file metadata.
  Page: https://commons.wikimedia.org/wiki/File:CrashCymbalSample.ogg
- Scripted access: **works** (MediaWiki API and upload.wikimedia.org HEAD both return 200).
- Other crash files on Commons are CC BY-SA 3.0/4.0, so they were left out (share-alike).

### Pixabay sound effects: blocked by script
- Licence (https://pixabay.com/service/license-summary/): use "without having to attribute the
  author". Commercial use is OK except selling the sound on its own, unchanged ("Standalone").
- Scripted access: **blocked**. `pixabay.com/sound-effects/search/...` returns 403 Forbidden to
  plain `Invoke-WebRequest`. I did not try to bypass it. The user can browse it by hand if Mixkit
  is missing something.

### Sonniss GDC Game Audio Bundles: licence OK, too big
- Licence (https://sonniss.com/gameaudiogdc): "No attribution is required and you can use them on
  an unlimited number of projects". Royalty-free commercial use, YouTube included. Banned: AI/ML
  training, and redistributing the sounds as sound libraries.
- Size: multi-part zips, 9.0 GB (2015) to 48.2 GB (2020); 2024 is 23.5 GB.
- Not recommended: Mixkit and OGA cover every category here.

### Freesound: not used (downloads need a login, and the other sources filled every category).
### Kenney: excluded on purpose (already in the project and rejected).

---

## 1. Whooshes / swishes

| id | title as listed | direct file URL | bytes | dur | why it fits |
|---|---|---|---|---|---|
| ★ whoosh_cine_fast | Cinematic whoosh fast transition | https://assets.mixkit.co/active_storage/sfx/1492/1492-preview.mp3 | 44574 | 0:01 | Tight, airy cinematic pass for quick camera moves and cuts |
| whoosh_tunnel_reverb | Cinematic tunnel reverb woosh | https://assets.mixkit.co/active_storage/sfx/1486/1486-preview.mp3 | 201481 | 0:06 | Medium/long whoosh with a reverb tail, for a big globe or map slide |
| swoosh_cine_wind | Cinematic wind swoosh | https://assets.mixkit.co/active_storage/sfx/1471/1471-preview.mp3 | 41968 | 0:01 | Softer, wind-textured swish for small map moves |
| swoosh_cine | Cinematic swoosh | https://assets.mixkit.co/active_storage/sfx/1481/1481-preview.mp3 | 61170 | 0:02 | Medium pass-by, for things flying across the frame |
| whoosh_deep_air | Deep air woosh | https://assets.mixkit.co/active_storage/sfx/2604/2604-preview.mp3 | 92185 | 0:02 | Low, weighty air movement for heavy objects (a globe or slab moving) |
| swoosh_long_sweep | Long sweeping air swoosh | https://assets.mixkit.co/active_storage/sfx/167/167-preview.mp3 | 136017 | 0:04 | Slow sweep under a long camera dolly or pan |

## 2. Cinematic impacts / booms (incl. deep sub booms)

| id | title as listed | direct file URL | bytes | dur | why it fits |
|---|---|---|---|---|---|
| ★ impact_whoosh_deep | Cinematic whoosh deep impact | https://assets.mixkit.co/active_storage/sfx/1143/1143-preview.mp3 | 115904 | 0:04 | Whoosh-in plus a deep boom in one file, the classic reveal hit |
| impact_big_cine | Big cinematic impact | https://assets.mixkit.co/active_storage/sfx/788/788-preview.mp3 | 225505 | 0:07 | Large boom with a long tail, for the main "Mercator lie" reveal |
| impact_trailer_epic | Movie trailer epic impact | https://assets.mixkit.co/active_storage/sfx/2908/2908-preview.mp3 | 154441 | 0:04 | Punchier trailer hit, for a second reveal |
| impact_drum_subtle | Deep cinematic subtle drum impact | https://assets.mixkit.co/active_storage/sfx/549/549-preview.mp3 | 137505 | 0:04 | Restrained low thud that sits under the voice; good for smaller beats |
| impact_drum_deep | Drum deep impact | https://assets.mixkit.co/active_storage/sfx/563/563-preview.mp3 | 139372 | 0:05 | Deep sub boom drum |
| impact_epic_movie | Epic movie impact | https://assets.mixkit.co/active_storage/sfx/2901/2901-preview.mp3 | 161076 | 0:05 | Alternative big hit with a tail |

## 3. Braams / trailer hits (low brass)

| id | title as listed | direct file URL | bytes | dur | why it fits |
|---|---|---|---|---|---|
| ★ braam_warfare_horn | Warfare horn | https://assets.mixkit.co/active_storage/sfx/2289/2289-preview.mp3 | 156379 | 0:04 | Short low brass blast, the nearest true "braam", Short-length |
| braam_horn_trailer_hit | Warfare horn trailer hit | https://assets.mixkit.co/active_storage/sfx/3111/3111-preview.mp3 | 311202 | 0:10 | Horn plus hit with a long tail; trim to 3–4 s |
| braam_eerie_horn | Eerie trailer horn transition | https://assets.mixkit.co/active_storage/sfx/2291/2291-preview.mp3 | 220127 | 0:07 | Darker, ominous brass for the "every map lies" turn |
| braam_threat_trumpets | Threatening orchestra trumpets | https://assets.mixkit.co/active_storage/sfx/2284/2284-preview.mp3 | 115869 | 0:03 | Short orchestral brass stab |
| braam_apocalypse_horn | Cinematic trailer apocalypse horn | https://assets.mixkit.co/active_storage/sfx/724/724-preview.mp3 | 550123 | 0:17 | Huge, but long and large; use only the first hit |

## 4. Risers / build-ups and reverse swells

| id | title as listed | direct file URL | bytes | dur | why it fits |
|---|---|---|---|---|---|
| ★ riser_trailer | Cinematic trailer riser | https://assets.mixkit.co/active_storage/sfx/790/790-preview.mp3 | 82884 | 0:02 | 2 s cinematic riser, the right length for a Short |
| riser_reverse_impact | Reverse cinematic impact trailer | https://assets.mixkit.co/active_storage/sfx/784/784-preview.mp3 | 311698 | 0:10 | Reverse swell that sucks into a hit; trim the head |
| swell_scifi_short | Short sci-fi swell | https://assets.mixkit.co/active_storage/sfx/2669/2669-preview.mp3 | 89721 | 0:02 | Short tonal swell into a cut |
| swell_magic_whip | Magic whip swell | https://assets.mixkit.co/active_storage/sfx/1516/1516-preview.mp3 | 95985 | 0:02 | Fast up-swell; could lead into the shimmer reveal |
| riser_space_stutter | Short space stutter intro riser | https://assets.mixkit.co/active_storage/sfx/1144/1144-preview.mp3 | 210840 | 0:06 | Stuttering build for the hook; trim to 3 s |
| cymbal_crash_pd | CrashCymbalSample.ogg (Wikimedia Commons, public domain) | https://upload.wikimedia.org/wikipedia/commons/6/67/CrashCymbalSample.ogg | 812844 | n/a | No ready-made free reverse cymbal found: reverse this crash in ffmpeg (`areverse`) to make one |

## 5. Sub drops / downlifters

| id | title as listed | direct file URL | bytes | dur | why it fits |
|---|---|---|---|---|---|
| ★ sub_knocking | Knocking sub bass | https://assets.mixkit.co/active_storage/sfx/2300/2300-preview.mp3 | 98442 | 0:03 | Sub-bass knock that decays, closest to a sub drop |
| sub_short_bass_hit | Short bass hit | https://assets.mixkit.co/active_storage/sfx/2299/2299-preview.mp3 | 36222 | 0:01 | Tight low hit to double under impacts |
| sub_drum_bass_hit | Drum bass hit | https://assets.mixkit.co/active_storage/sfx/2294/2294-preview.mp3 | 53030 | 0:01 | Short orchestral low hit |
| sub_futuristic_bass | Futuristic bass hit | https://assets.mixkit.co/active_storage/sfx/2303/2303-preview.mp3 | 73486 | 0:02 | Synthy low drop, for a more modern feel |
| sub_rumble_hum | Bass rumble hum | https://assets.mixkit.co/active_storage/sfx/2297/2297-preview.mp3 | 236030 | 0:06 | Low rumble tail after a drop |

Gap: no true pitch-falling "downlifter" was found on Mixkit or OGA CC0. Options: reverse a riser
(790 or 2669) in ffmpeg, or keep using kit.sfx's procedural sub drop.

## 6. Tension: ticking clock, heartbeat, low drone hit

| id | title as listed | direct file URL | bytes | dur | why it fits |
|---|---|---|---|---|---|
| ★ clock_fast_tick | Fast wall clock ticking | https://assets.mixkit.co/active_storage/sfx/1063/1063-preview.mp3 | 75790 | 0:02 | Real mechanical ticking; short, so it can loop |
| clock_tick_close | Tick tock clock close up | https://assets.mixkit.co/active_storage/sfx/1059/1059-preview.mp3 | 107953 | 0:11 | Close-miked, intimate tick for a longer tension bed |
| clock_single_tick | Clock ticker single | https://assets.mixkit.co/active_storage/sfx/1061/1061-preview.mp3 | 20508 | 0:01 | Single tick, to place on beats by hand |
| heart_deep_impact | Deep heartbeat impact | https://assets.mixkit.co/active_storage/sfx/498/498-preview.mp3 | 111276 | 0:03 | Cinematic heartbeat-thud pulse |
| heart_single | Human single heart beat | https://assets.mixkit.co/active_storage/sfx/490/490-preview.mp3 | 36640 | 0:01 | Single beat, to repeat at your own tempo |
| heart_fast | Fast Heartbeat | https://assets.mixkit.co/active_storage/sfx/493/493-preview.mp3 | 312040 | 0:09 | Rising-tension loop |
| drone_bass_swell | Simple swell bass | https://assets.mixkit.co/active_storage/sfx/2668/2668-preview.mp3 | 354114 | 0:11 | Low drone swell under a question beat |

## 7. Shimmer / magical reveal (the "honest map" answer)

| id | title as listed | direct file URL | bytes | dur | why it fits |
|---|---|---|---|---|---|
| ★ shimmer_sparkle_intro | Sweeping sparkle presentation intro | https://assets.mixkit.co/active_storage/sfx/2633/2633-preview.mp3 | 94788 | 0:02 | Elegant sparkle sweep, presentation-grade rather than cartoon |
| shimmer_sparkle_whoosh | Magic sparkle whoosh | https://assets.mixkit.co/active_storage/sfx/2350/2350-preview.mp3 | 102610 | 0:03 | Sparkle with movement, for the map morphing into the honest one |
| shimmer_angelic_swell | Angelic swell presentation | https://assets.mixkit.co/active_storage/sfx/2672/2672-preview.mp3 | 276368 | 0:08 | Warm "aha" swell under the answer reveal |
| shimmer_light_sweep | Magical light sweep | https://assets.mixkit.co/active_storage/sfx/2586/2586-preview.mp3 | 150006 | 0:04 | Light-sweep shimmer |
| shimmer_choir | Choir magic shine | https://assets.mixkit.co/active_storage/sfx/658/658-preview.mp3 | 133244 | 0:04 | Choir shine for the payoff |
| shimmer_glitter_shot | Magic glitter shot | https://assets.mixkit.co/active_storage/sfx/2353/2353-preview.mp3 | 114135 | 0:04 | Brighter glitter burst |

## 8. Paper foley (realistic)

| id | title as listed | direct file URL | bytes | dur | why it fits |
|---|---|---|---|---|---|
| ★ map_open_oga | snd_use_map.wav (Opening and Closing a Map Sounds) | https://opengameart.org/sites/default/files/snd_use_map.wav | 584198 | n/a | A real recording of a paper map unfolding (CC0) |
| map_close_oga | snd_close_map.wav | https://opengameart.org/sites/default/files/snd_close_map.wav | 623978 | n/a | The matching fold/close |
| paper_rip_oga | paper_ripped_-_1.mp3 (Various Paper Sound Effects) | https://opengameart.org/sites/default/files/paper_ripped_-_1.mp3 | 11978 | n/a | Paper rip/tear, made for map foley (CC0) |
| paper_slide | Paper slide | https://assets.mixkit.co/active_storage/sfx/1530/1530-preview.mp3 | 37161 | 0:01 | A paper sheet sliding across a desk |
| paper_quick_move | Paper quick movement | https://assets.mixkit.co/active_storage/sfx/2380/2380-preview.mp3 | 31682 | 0:01 | Quick handling rustle |
| paper_scroll | Paper scroll in an office | https://assets.mixkit.co/active_storage/sfx/2383/2383-preview.mp3 | 33187 | 0:01 | Unroll-like scroll sound |
| paper_slice | Paper quick slice | https://assets.mixkit.co/active_storage/sfx/2384/2384-preview.mp3 | 13962 | 0:01 | Cutting the map into gores |
| paper_sound_oga_1 | paper_sound_-_1.mp3 | https://opengameart.org/sites/default/files/paper_sound_-_1.mp3 | 12292 | n/a | Extra paper handling (CC0) |

(The OGA map recordings also exist as `snd_use_map.mp3` / `snd_close_map.mp3`, at 17622 / 20056
bytes, but those look like low-bitrate previews. Prefer the WAVs.)

## 9. Glass / metal / blade

| id | title as listed | direct file URL | bytes | dur | why it fits |
|---|---|---|---|---|---|
| ★ glass_plate_slide | Glass plate slide | https://assets.mixkit.co/active_storage/sfx/1527/1527-preview.mp3 | 29486 | 0:01 | Glass plate sliding or set down |
| blade_swish | Sword blade swish | https://assets.mixkit.co/active_storage/sfx/1506/1506-preview.mp3 | 37616 | 0:01 | Soft metallic slice through air (cutting the globe) |
| glass_hit_metal | Glass hitting a metal | https://assets.mixkit.co/active_storage/sfx/2183/2183-preview.mp3 | 15551 | 0:01 | Glass-on-metal set-down clink |
| can_empty_fall | Falling empty can | https://assets.mixkit.co/active_storage/sfx/389/389-preview.mp3 | 48334 | 0:01 | Metal can clank (cylinder projection) |
| metal_plate_drop | Thin metal plate drop | https://assets.mixkit.co/active_storage/sfx/3158/3158-preview.mp3 | 34648 | 0:01 | Thin metal clatter |
| blade_scrape | Metallic sword scrape | https://assets.mixkit.co/active_storage/sfx/2799/2799-preview.mp3 | 37170 | 0:01 | Shing/scrape for the blade unsheathing |
| blade_fast_whoosh | Fast sword whoosh | https://assets.mixkit.co/active_storage/sfx/2792/2792-preview.mp3 | 12513 | 0:01 | Very short blade pass |
| knife_slice | Quick knife slice cutting | https://assets.mixkit.co/active_storage/sfx/2152/2152-preview.mp3 | 53659 | 0:01 | Cut with contact |
| metal_whoosh_hit | Whoosh resonating metallic hit | https://assets.mixkit.co/active_storage/sfx/2609/2609-preview.mp3 | 102989 | 0:03 | Cinematic metallic hit with a ring |

## 10. Coins (realistic)

| id | title as listed | direct file URL | bytes | dur | why it fits |
|---|---|---|---|---|---|
| ★ coins_clinking | Clinking coins | https://assets.mixkit.co/active_storage/sfx/1993/1993-preview.mp3 | 34658 | 0:01 | Real coins clinking, not a game "ding" |
| coin_drop_oga | coin_drop.wav (Coin Drop) | https://opengameart.org/sites/default/files/coin_drop.wav | 249942 | n/a | A single coin dropped on a table (CC0); MP3 version is 47724 bytes |
| coins_handling | Coins handling | https://assets.mixkit.co/active_storage/sfx/1939/1939-preview.mp3 | 37793 | 0:01 | Handful of coins moving, closest to a pour |
| money_bag_drop | Money bag drop | https://assets.mixkit.co/active_storage/sfx/1989/1989-preview.mp3 | 42486 | 0:01 | Heavy coin-bag thud |
| coins_sound | Coins sound | https://assets.mixkit.co/active_storage/sfx/2003/2003-preview.mp3 | 36541 | 0:01 | Alternative coin jingle |
| coins_bag_touch | Bag of coins touch | https://assets.mixkit.co/active_storage/sfx/3187/3187-preview.mp3 | 46036 | 0:01 | Soft coin rustle |

Gap: no long "coins pour" found. Layer coins_handling with a couple of coin drops instead.

## 11. Gavel / vote ding (optional)

| id | title as listed | direct file URL | bytes | dur | why it fits |
|---|---|---|---|---|---|
| ★ bell_attention_ding | Attention bell ding | https://assets.mixkit.co/active_storage/sfx/586/586-preview.mp3 | 49795 | 0:01 | Clean single "ding" for a vote passing |
| gavel_sub_wood_hit | Wood hard hit | https://assets.mixkit.co/active_storage/sfx/2182/2182-preview.mp3 | 12213 | 0:01 | Stand-in for a gavel (no free gavel found); double it for a "tok-tok" |
| bell_service | Service bell | https://assets.mixkit.co/active_storage/sfx/931/931-preview.mp3 | 40190 | 0:01 | Brighter desk-bell ding |
| crowd_conf_clap | Conference audience clapping strongly | https://assets.mixkit.co/active_storage/sfx/476/476-preview.mp3 | 286258 | 0:08 | Assembly applause after the vote |
| ding_airport | Airport announcement ding | https://assets.mixkit.co/active_storage/sfx/1569/1569-preview.mp3 | 147292 | 0:04 | Institutional chime |

Gap: no true gavel strike under an acceptable licence on Mixkit, OGA CC0 or Commons. Pixabay
probably has one, but it blocks scripts.

---

## Download set and total size (★ picks plus one alternate per category)

| cat | ★ pick (bytes) | alternate (bytes) |
|---|---|---|
| 1 | whoosh_cine_fast (44574) | whoosh_tunnel_reverb (201481) |
| 2 | impact_whoosh_deep (115904) | impact_big_cine (225505) |
| 3 | braam_warfare_horn (156379) | braam_horn_trailer_hit (311202) |
| 4 | riser_trailer (82884) | riser_reverse_impact (311698) |
| 5 | sub_knocking (98442) | sub_short_bass_hit (36222) |
| 6 | clock_fast_tick (75790) | heart_deep_impact (111276) |
| 7 | shimmer_sparkle_intro (94788) | shimmer_sparkle_whoosh (102610) |
| 8 | map_open_oga (584198) | paper_rip_oga (11978) |
| 9 | glass_plate_slide (29486) | blade_swish (37616) |
| 10 | coins_clinking (34658) | coin_drop_oga (249942) |
| 11 | bell_attention_ding (49795) | gavel_sub_wood_hit (12213) |

- ★ picks: 1,366,898 bytes (about 1.30 MiB)
- Alternates: 1,611,743 bytes (about 1.54 MiB)
- **Total: 2,978,641 bytes (about 2.84 MiB) for 22 files**

Every file is under 1 MB. The largest are map_open_oga (584 KB) and the optional CrashCymbalSample.ogg
(813 KB, not counted above).
