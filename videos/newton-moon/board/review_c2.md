# Review C2: newton-moon hero stills (hero2_*)

VERDICT: FAIL. A big step up from the rejected S01 draft (real leaf-card trees, stone house, textured Earth and Moon), but three of six frames still have hero props at placeholder level (s02 leaves, s03 cannon/mountain), the S01/S05 idea prop reads wrong (floating ghost apples), and s04's payoff sits under the caption band. No frame reaches 4 on every axis.

Bar used: 16 pass stills + 4 pass strips, 4 fail stills + 2 fail strips (library\bar). No topic references folder exists for this video. Look judged against decisions.md: "moonlit orchard", photoreal/cinematic, textures on ManimGX-built models.

## Yardstick (traits of pass frames that fail frames lack)

1. The hero object is large: 60-90 % of frame width, readable at thumbnail size (perlin_t000, honestmap_t050, honestmap_t075).
2. Every visible object is a finished model: no smooth primitive or flat polygon stands in for something with real structure (voxel terrain fully built; globe with full map; fail = sphere-blob canopy, box house).
3. Surfaces carry texture or material at the scale they are seen (dirt/grass voxels, wood desk grain, map paper) vs flat colour.
4. Coherent light: one key direction, shading on every object, glints and soft falloff; objects sit IN the world (contact, shadow, horizon), not pasted on.
5. A designed environment behind the hero (dusk sky + horizon, wooden desk); never a void.
6. The idea is a solid lit prop doing the verb (glass cylinder, rising columns, gold measuring bars as objects), not thin glow lines or translucent ghosts drawn over the scene.
7. Lettering is set on the scene, sparing, and nothing important is in the bottom ~30 % caption band or the right-hand rail.

## Scores (1-5; PASS needs >= 4 on every axis; motion n/a for single stills)

| Frame | Models | Surfaces | Light/depth | Environment | Explanatory objects | Phone comp. | Closest pass | Closest fail |
|---|---|---|---|---|---|---|---|---|
| hero2_s01 (hook, "does the Moon fall too?") | 4 | 4 | 3 | 4 | 2 | 3 | perlin_t100 (world at night with Moon) | newtonmoon_s01_t2.4 (same composition: tree + house + Moon, small apples) |
| hero2_s02 ("The Moon?") | 2 | 3 | 3 | 3 | 4 | 4 | honestmap_t015 (single hero, centred) | newtonmoon_s01_t5.9 (Moon disc on starfield, foliage as flat shapes) |
| hero2_s03_fire ("Fire.") | 3 | 4 | 4 | 4 | 3 | 3 | perlin_t115 (object standing in a landscape) | none closely; cannon carriage nearest to the box-house primitives |
| hero2_s03 ("falls all the way around") | 4 | 4 | 4 | 4 | 3 | 3 | honestmap_t050 (globe + ring prop) | oceanwaves strips (glow line carrying the idea) |
| hero2_s04 (1 second / 1 minute) | 4 | 4 | 3 | 3 | 4 | 2 | honestmap_t080 (measurement as bars) | none closely |
| hero2_s05 ("It just never lands.") | 4 | 4 | 3 | 4 | 2 | 3 | perlin_t100 | newtonmoon_s01_t0.0 (identical framing to the rejected opener) |

Note: hero2_s05 is pixel-for-pixel hero2_s01 with a new caption. The ending has no image of its own.

## Defects, worst first

1. **s02 leaves and branch (whole upper half and across the Moon).** Leaves are 6-8-sided flat polygons with faceted edges, one flat green, no vein, no translucency, no serration; at this scale they are the biggest objects in the frame. The branch is a uniform thin cylinder with no taper, no nodes or twigs; the apple is a smooth glossy ellipsoid with a straight-line stem. This is the same class of stand-in as the fail canopy (newtonmoon_s01_t0.0), now in close-up. Fix: leaf mesh with a midrib fold, serrated outline from an alpha leaf texture (Poly Haven leaf atlas), back-light translucency so leaves over the Moon glow green at the edges; tapered branch with bark texture, node bumps and two side twigs; apple with a russet/stripe colour texture, a dimpled top round the stem and a thicker woody stem. Hold to the Moon's own quality, which is already reference-grade.
2. **s01/s05 ghost apples (top centre, y 370-790).** Four translucent pink spheres float above and in front of the canopy, higher than the branch the real apple hangs from: they read as balloons or bubbles rising, not an apple falling. This is the "thin overlay over a lit scene" failure (newtonmoon_s01_t4.9, oceanwaves_t052 strip). Fix: drop the strobe ghosts in hero stills; show one solid apple caught mid-fall between branch and grass with a slight motion-blur streak and its shadow on the grass, like the solid props of honestmap_t060. If a trail is kept, start it AT the branch and go DOWN.
3. **s04 payoff under the caption band and in the button rail.** The apple's landing, the bottom of both 5 m posts and the end of the Moon's cyan arc all sit at y 1390-1600, under and around the caption; the right-hand post and its "5 m" sit at x 900-960, in the rail. The one thing this frame must show (both fall the same 5 m) ends where a phone hides it. Fix: move the camera to frame both posts in y 250-1300 (shorter posts or pull back), set the right post at x <= 860, and put the right panel's Moon arc ending on a visible ground or Earth-limb reference. Also give the right panel an environment (Earth limb lit across the lower third, as in hero2_s03) instead of a black void; currently it scores 2 for environment next to the rich orchard panel.
4. **s03_fire cannon and mountain (centre).** Carriage = two flat planks and a box; trail = one rectangular beam; the mountain is a smooth displaced cone whose base ends in a straight glowing cut where it meets the Earth, so it looks pasted onto the globe. The cannon is only ~35 % of frame width and sits at the top while the mountain's flank fills the middle. Fix: carriage with cheeks, axle, iron straps and wood-grain texture; mountain with a ragged base that blends into terrain (noise falloff, scree, snow line irregular) and a ridge silhouette; frame closer so the cannon fills ~60 % width with the muzzle flash centre-frame, Earth curve below.
5. **s03 orbit tubes and tiny cannon (whole frame).** The orbit and the three trajectories are glowing cyan tubes: they carry the idea, and the stones on them are dark specks 30 px wide. The cannon on the summit is unreadable (~25 px). The ring's lower arc crosses the caption. Fix: make the stone a bright lit ball 3-4x larger with a short fading trail behind it (the object does the falling-around, the path is secondary); tilt or scale the orbit ring so its lower arc clears y 1340; drop the mountain to a readable but smaller peak.
6. **s01 light and composition.** House and tree are lit flat from the camera; the Moon at upper right throws no shadows, no rim light, no contact shadow at the trunk. The bottom 40 % is grass with nothing in it; the hero apple is ~75 px wide. Compared with perlin_t000, where the hero fills the middle third, the subject here is the whole scene. Fix: key light from the Moon's direction with long soft shadows across the grass, warm spill from the windows onto the ground, camera lower and closer so the apple branch is large in the upper middle.
7. **s05 reuses s01 exactly.** "It just never lands" ends on the same image as the hook, so the ending has no visual payoff. Fix: an ending frame that resolves the hook, e.g. the same orchard with the camera tilted up to a large Moon and its orbit implied, or apple and Moon in one framed shot.
8. **Minor:** s03_fire stars are large soft blobs (unlike the fine starfield of s01/s02); s04 green bar at the top of the right post is unexplained.

## Single weakest thing in the set

The s02 leaves: flat faceted polygons, the largest objects in a close-up hero frame, directly next to a reference-grade Moon. They are exactly the "primitive stand-in" the user rejected, now enlarged.
