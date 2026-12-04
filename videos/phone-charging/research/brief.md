# Brief: Why the last 20% of your phone battery takes as long to charge as the first 80%

## 1. Audience
Mostly 25+, general audience. Everyone has plugged in a dead phone before leaving the house, watched it race to 50% or 80%, and wondered why the last 20% crawls. No electrochemistry jargon or voltage formulas on screen: one everyday race, one crowded space inside the battery, one clear reason the charger *has* to brake (`reference/script-craft.md`).

## 2. What they already know
- A dead phone on a fast charger jumps from 0% to 50% in about half an hour.
- The last 20% (from 80% to 100%) feels painfully slow.
- Buying a bigger, more expensive charger brick makes the start faster, but the end still crawls.
- Phones have an "80% limit" or "Optimized Charging" setting, so many people assume the slowdown past 80% is just a software timer or a trick by Apple/Samsung.

**What they can say afterwards:** "Your battery isn't an empty bucket you pour electricity into—it's more like a parking garage made of thin carbon layers, and charging is billions of lithium ions finding an open spot. When it's empty, they pull right into the front row. Past 80%, almost every spot is taken, so the charger has to slow the flow to a crawl—because if it kept shoving ions in at full speed, they'd pile up on the outside as raw metal spikes and ruin the battery."

## 3. Core intuition
Charging a battery isn't pouring water into an empty tank; it's parking billions of physical ions into tiny layered shelves, and once 4 out of 5 spots are full, you have to slow the doors down or the incoming crowd piles up into destructive metal spikes outside.

## 4. The aha (9:16)
The tall 9:16 frame is the inside of the battery seen edge-on: a towering vertical stack of glowing carbon shelves (the graphite anode) on the bottom/right, with glowing golden lithium ions streaming down from the top.
- **0% to 50% (empty shelves):** Ions rush down in a fast stream and snap immediately into wide-open front spots on every shelf.
- **80% to 100% (crowded shelves):** 4 out of 5 spots are occupied. New ions arrive at the front edge and can't get in—they have to worm slowly past seated ions to reach the few empty gaps deep in the back.
- **What happens if you don't slow down (the danger reveal):** We briefly push the throttle up at 85%—ions slam into the full front edge and crystallize on the outside into jagged silver metallic needles (dendrites) reaching back toward the divider. Then the throttle pulls back, the needles dissolve/rewind, and the remaining ions trickle safely into the back spots.

## 5. Belief and guess (strategy §0)
- **Belief (viewer holds it now):** "A fast charger pushes power in at one steady speed—like filling a glass from a tap."
- **Let it look right:** Plug a dead phone into a fast charger: 0% to 50% flies by in 30 minutes. At that pace, the other half should take another 30 minutes.
- **Guess:** "It just did 0 to 80% in about 45 minutes. How long for that tiny last 20%—10 minutes? 20? Or almost as long as the whole first 80%?"
- **Break:** The timer races on screen: the tiny 80%-to-100% sliver takes ~45 minutes—nearly as long as the first 80% combined (4× slower per percent). Even swapping in a giant laptop brick barely speeds up that last 20%.
- **Why:** The carbon layers inside are 80% full; ions have to squeeze deep inside to find empty spots, and shoving them in fast would plate raw metallic lithium spikes onto the outside.

## 6. Misconceptions
| misconception | how the video handles it |
|---|---|
| Electricity is a weightless fluid poured into an empty tank | Show that charging moves real physical atoms (lithium ions) that have to physically fit into slots between carbon sheets. |
| A bigger charger brick (e.g. 60W laptop brick) will make the last 20% fast | Show that a bigger brick speeds up the empty stage, but the last 20% is bottlenecked by how fast ions can squeeze into crowded carbon layers, not the wall brick (F8). |
| It only slows down at 80% because of iPhone's "Optimized Battery Charging" setting | Clarify that even with every software pause turned off, *every* lithium-ion battery physically tapers its current past ~70–80% (CC-CV charging, F2/F7/F9). |
| The charger keeps "trickle charging" after 100% | Apple casually calls the 80–100% taper "trickle charging", but lithium-ion never trickle-charges once full—at 100% the current shuts off completely (F7). Use "slows to a trickle" for the 80–100% taper, and note it cuts off at 100%. |
| If you charge to 100%, your phone will explode from dendrites | Make it clear the phone slows down *so that* metallic plating and spikes never happen (F5, F6). |

## 7. Angle options

### Angle 1: The Last-20% Race & The Crowded Garage (recommended)
- **Hook:** "Your phone charges from zero to 50% in half an hour. So the other half should take another half hour. Right?"
- **Steps (one idea per section):**
  1. *Belief + guess (~10 s):* Plug in a phone on a nightstand: 0 to 50% in 30 minutes, 80% by ~45 minutes. Ask the guess: how long for that tiny last 20%—10 minutes, or almost as long as the whole first 80%? Hold a beat.
  2. *The break (~10 s):* Time-lapse clock: that last 20% takes another ~45 minutes—four times slower per percent. Even plugging in a giant laptop brick barely speeds up the last 20%.
  3. *Inside the battery (~15 s):* Zoom inside: charging isn't pouring liquid into a bucket. One side of your battery is made of thousands of microscopic carbon shelves, and charging is billions of lithium ions crossing over to park in an empty spot.
  4. *Why 0–80% is fast and 80–100% jams (~15 s):* When the battery is empty, every front-row spot is open—ions pour right in. By 80%, four out of five spots are taken. Incoming ions have to wait and squeeze deep into the back rows to find an empty gap.
  5. *What happens if you don't slow down (~18 s):* Why not just force them in harder? If the charger kept pushing at full speed when the front is jammed, ions couldn't slip inside—they'd pile up on the outside as raw lithium metal, growing tiny metal spikes that permanently steal battery life and can short the battery out.
  6. *Payoff + send line (~10 s):* That's why your phone holds the pressure steady at the end and lets the flow taper down—and why stopping at 80% makes a battery last so much longer. Send line back to Frame 0.
- **Estimated length:** ~75–85 s at 150 wpm with pauses.
- **Demand:** **2.42M** biggest direct Short ("Why does my phone stop charging at 80%", CarterPCs, 25 s, https://www.youtube.com/shorts/426WApXmjPE; adjacent 80% charging Shorts at **7.0M** https://www.youtube.com/shorts/mE5watGDgW8 and **3.8M** https://www.youtube.com/shorts/XG-7gDa48a8). Top existing Shorts only talk about iOS settings or repair; the highest-viewed physics explainer on Shorts has just 6.6k views.
- **Score:** Seems 2 · Unknown answer 2 · Personal 2 · Play 2 · Retell 2 · Frame 0 2 (a phone plugged in on a desk with its battery bar racing to 80% while a second clock splits off for the last 20%) = **12/12**.
- **Picture that makes it click:** Empty carbon shelves where golden ions snap into the front row vs 80%-full shelves where forcing ions at full speed makes silver metallic spikes grow on the outside edge.
- **Seems / not:** Seems like a fast charger fills your battery at one steady speed (or slows down at 80% just because of a software setting). Not: the last 20% takes nearly as long as the first 80% because the carbon layers inside are crowded, and pushing fast would plate raw metal spikes onto the outside (F1, F2, F4, F5, F6).
- **Send sentence:** "The last 20% of your phone battery takes almost as long to charge as the first 80%, because if it didn't slow down when the carbon layers get crowded, the lithium would pile up outside as metal spikes." (F2, F4, F5, F6)
- **Friend test:** "wait, really? why?" — Yes: everyone has experienced the slow last 20%, and almost nobody knows that lithium ions physically park in carbon layers or turn into metal spikes if pushed too fast.

### Angle 2: The 100-Watt Brick Test (Why a bigger charger doesn't fix the end)
- **Hook:** "Plug your phone into a giant laptop charger. It starts off flying—until it hits 80%."
- **Steps:**
  1. *Belief + guess (~10 s):* Compare a standard fast charger and a huge laptop charger. Guess: how much faster does the big brick finish the last 20%?
  2. *The break (~10 s):* Almost zero difference on the last 20%—the phone refuses the extra power (F8).
  3. *The carbon shelves (~20 s):* Empty vs crowded layers inside the anode (F3, F4).
  4. *The metal spike danger (~18 s):* Lithium plating and dendrites if forced (F5, F6).
  5. *Payoff (~10 s):* Why the last 20% is always a slow trickle, no matter how big the brick in the wall is.
- **Estimated length:** ~70–80 s.
- **Demand:** same (2.42M direct / 7.0M adjacent).
- **Score:** Seems 2 · Unknown answer 2 · Personal 2 · Play 2 · Retell 2 · Frame 0 2 = **12/12**.
- **Trade-off:** Strong everyday object contrast (tiny brick vs giant laptop brick on the desk), though slightly less universal than the simple time race of 0–80% vs 80–100%. (We can keep the laptop-brick beat inside Angle 1's break!)

### Angle 3: Why the "80% Limit" Exists (Longevity first)
- **Hook:** "Why did phones suddenly add a setting to stop charging at 80%?"
- **Steps:**
  1. *Belief + guess (~10 s):* Is the top 20% of your battery the same as the bottom 80%, or does that last 20% do most of the wear?
  2. *The break (~12 s):* That last 20% takes nearly half the charging time and puts the battery under its highest voltage stress (F2, F7, F9).
  3. *Why (~25 s):* Crowded carbon layers and metallic plating stress (F4, F5, F6).
  4. *Payoff (~10 s):* Why skipping the last 20% saves both half your wait and years of battery health.
- **Estimated length:** ~65–75 s.
- **Demand:** 2.42M direct ("Why does my phone stop charging at 80%").
- **Score:** Seems 1 (starts from a settings toggle rather than an intuitive physics belief) · Unknown answer 2 · Personal 2 · Play 1 · Retell 2 · Frame 0 1 (a settings screen is flatter than a charging race) = **9/12**.
- **Trade-off:** Closely matches the 2.42M CarterPCs title, but starting on a software toggle is weaker for Frame 0 than starting on the physical charging clock race and bringing in the 80% limit as the payoff sting.

**Recommendation: Angle 1 (with the giant-charger mention inside step 2 and the 80%-limit sting in step 6).** It obeys `channel-strategy.md` §0 ("wrong belief first, then the guess"), gives a playable 3-second time-guess everyone has felt in real life, and turns an invisible electrical curve (CC-CV) into a concrete 3D physical drama (crowded carbon shelves + metallic spikes).

## 8. Fact status
All 9 claims in `facts.yaml` are verified against sources opened this session (Apple Support 102574 & 108055, Apple "Why Lithium-ion?", Battery University BU-409, Wikipedia "Lithium-ion battery", and 2024–2025 peer-reviewed fast-charging / lithium-plating reviews in *Energy & Environmental Science* and *Energy Storage Materials*). `checks.py` recomputes every ratio, the two-stage CC-CV exponential saturation time ratio, the $\text{LiC}_6$ theoretical capacity ($372\text{ mAh/g}$), the 9× drop in open slots from 10% to 90%, and why doubling current doesn't speed up Stage 2: **6/6 PASS**.
