# Credits: plane-boarding

## 3D models
All people are rigged low-poly characters by **Quaternius** (https://quaternius.com), licence
**CC0 1.0** (public domain, no attribution required; credited anyway). Downloaded 2026-11-29 from
the Poly Pizza mirror (no login), user-approved ("download good ones for free"):

| file (assets/models/quaternius/) | Poly Pizza page | source GLB |
|---|---|---|
| casual.glb | https://poly.pizza/m/kZ3DmIoGip (Casual Character) | static.poly.pizza/90a9e2d4-053f-42f1-99a2-8f5e1180ea7f.glb |
| business_man.glb | https://poly.pizza/m/JFrLIKqvCH (Business Man) | static.poly.pizza/e599abbe-7d73-488c-9d7e-3ead281e705c.glb |
| woman_a.glb | https://poly.pizza/m/9kF7eTDbhO (Animated Woman) | static.poly.pizza/cf08b740-dd48-443e-9fde-6d3d54abf119.glb |
| woman_b.glb | https://poly.pizza/m/nIItLV9nxS (Animated Woman) | static.poly.pizza/46d6db5a-3c9f-4238-8cdf-8eb7194498dc.glb |
| woman_c.glb | https://poly.pizza/m/qJ2gsTUBHL (Animated Woman) | static.poly.pizza/ba7a1955-ea51-4cb9-a561-188bdef0a6c7.glb |
| man.glb | https://poly.pizza/m/HMnuH5geEG (Man) | static.poly.pizza/3746be88-6799-4817-929b-6bc067c47caa.glb |
| hoodie.glb | https://poly.pizza/m/gKLBoRsyKe (Hoodie Character) | static.poly.pizza/bcd66ec5-5e81-4901-a222-47abc875fe2a.glb |
| woman_dress.glb | https://poly.pizza/m/zMyPlQXBzq (Woman in Dress) | static.poly.pizza/a642af96-e239-4c5f-b50d-7661ff51deec.glb |

Used: casual, business_man, hoodie, woman_b, woman_c, man, woman_dress (woman_a unused: textured
atlas, different style). Top garments repainted to zone colours, skin and hair recoloured, posed
per frame by glb.py (their own Walk / Idle / Sitting clips plus our arm poses).

Everything else (cabin, seats, bins, bags, jet bridges, signs, apron, hangar, sky) is generated
in this folder's code.

## Fonts
Bahnschrift (signs, row numbers), from the system font folder.

## Sound
| File | Source | Licence |
|---|---|---|
| `sfx/kit/` kick_stop_4/5, hat_closed_l/r_2/3, snare_rim_l_2, snare_rim_r_4 (.flac) | crash_noise_division "Acoustic Kit Two Handed", https://files.renoise.com/forum/downloads/Instruments/Crash_noise_division-Acoustic_Kit_Two_Handed/ (copied from braess-paradox) | CC0 1.0 (`sfx/kit/LICENSE_acoustic_kit.txt`) |
| bass, line, accents | synthesized in `sound/light_mix.py` | ours |
