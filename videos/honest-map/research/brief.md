# Brief: Every map lies (honest-map)

**Audience.** Curious general public; no math beyond "width × height". Target **~90 s**, 9:16.
Gate A approved 2026-11-21: angle 3 (maps lead), with no 4πr² formula. This is its own video, and
the sphere-area pilot is only where the idea came from.

## Narration rule
Every beat answers the question the previous beat raised and raises the next one. Use
"so / but / why?" only where they are true. Each beat holds one idea, with concrete before abstract.

## What they already know
- What a world map looks like; many have heard "Greenland isn't really that big".
- The Earth is a ball; a globe is the honest version.
- Wrapping paper around a box is easy, but around a ball it isn't.

## What they can explain afterwards
"You can't flatten a ball without stretching it, so every map distorts something. Mercator
kept directions true for sailors and blew up the land near the poles. But if you wrap paper
around the globe and push every point straight out sideways, sizes come out right: near the
poles, land gets stretched wide but squashed flat by exactly the same amount."

## Core intuition (one sentence)
Pushing the globe sideways onto a wrapped cylinder stretches land east–west and squashes it
north–south by the same factor at every latitude, so every area keeps its true size.

## The aha (one image, fits 9:16)
Greenland as a small patch near the top of a globe, pushed out onto the wrapped paper. Two
arrows, "3× wider" and "3× flatter", meet and cancel; its area counter does not move. The tall
globe in its tall paper tube suits the vertical frame.

## Misconceptions to handle
| Misconception | How the video handles it |
|---|---|
| "Mercator is a mistake / a conspiracy." | Mercator made a deliberate choice for sailors: straight line = steady compass heading. The cost is size, near the poles. |
| "Some map out there is perfect." | No flat map keeps both sizes and shapes (F7, F13). The honest map pays in shapes, which get squashed flat near the poles. |
| "Pushing outward must make the poles bigger." | This is the build-up. Show the sideways stretch first, then reveal the squash. |
| "Archimedes invented this map." | Archimedes proved the ball-and-can result (band for band). Lambert made the map, in 1772. |
| "The orange peel shows how maps are made." | It only shows that a ball won't lie flat without distortion. |

## Story spine (chosen angle)
1. **Hook.** On the Mercator map Greenland looks as big as Africa, but Africa is 14× bigger.
   Greenland slides south at true size and shrinks. *Why is the most famous map this wrong?*
2. **Why maps lie.** A ball won't lie flat (orange peel), so a flat map has to stretch something.
   Mercator (1569) chose: a map for sailors, where a straight line is a steady compass heading.
   The price is that land swells toward the poles (4× at 60° N). *Can a map at least keep sizes honest?*
3. **The honest map.** Wrap paper around the globe at the equator, push every point straight out
   sideways, and unroll. Greenland is small and Africa is huge. *But how can that be right?*
4. **Why it works.** Near the top the globe is narrow, so the push stretches Greenland about
   3× wide. Seen from the side, the surface there is tilted: a long way north climbs only a
   little height, and the push keeps only the height, so the land is squashed about 3× flat.
   3× wide and 3× flat give the same area, at every latitude.
5. **Payoff + price.** Sizes are honest everywhere: Africa really is fourteen Greenlands. The
   price is that shapes near the poles get squashed. No flat map keeps both; every map picks
   its lie.
6. **Sting.** The trick is 2,000 years old. Archimedes proved a ball and the can around it match
   band for band, and Lambert turned that into this map in 1772. Loops back to frame 0.

## Fact status
F7–F9 were verified on 2026-11-21 (flattening, Lambert 1772, Greenland/Africa). F1 (hat-box)
and F5 (the tomb) carry over from the pilot. F10–F14 (Mercator for sailors, the sec² inflation,
web maps, Lambert's stretch/squash, Archimedes as the basis) are being checked now. F2–F4 and
F6 (the sphere-area formula) are dropped. `checks.py` recomputes every number used.
