# The shortcut that made everyone slower (Braess's Paradox, long form): script (draft 3)

Angle 1, "Your new shortcut" (Gate A, 2026-11-29). 16:9. Drafts 1-2: script_draft1.md, script_draft2.md.
Draft 3 on the user's notes about the draft 2 voice (decisions.md, 2026-11-29):
- the cold open starts from today's trip (65) before any "slower";
- the slow links are **narrow one-lane roads**, and the script says why they slow down (everyone
  queues behind the car in front) and that they stand for any road that slows as it fills;
- no river, so the shortcut is never a third bridge; the script answers "why doesn't the shortcut jam?";
- Veritasium style: the narrator talks as "I" now and then, and every SHOT names its mode:
  **3D** (the lit town, the world), **2D** (flat animated diagrams: the map, the sums, the springs,
  the logic), **IMAGE** (real photos and documents, slow push-ins; free licences only, see MEDIA).
Journey structure and pace: reference/longform-narration.md. Target about 160-170 wpm.
`/` = phrase break (0.12 s), `/0.3` = exact pause. No DIR lines (the Gemini voice ignores them).
Facts: research/facts.yaml. Every `[span]` is one animation in the scene.

## S01 · Cold open                             {scene: s01_hook}

### B01.1
VO:   Every morning, your drive to work takes [65 minutes]. / Then one day, / the city opens [a brand-new shortcut]. / And that sounds like great news. / More road means more room, / so the traffic [spreads out], / and you get there sooner. / Right? /0.4 So tomorrow, is your drive [faster], / [the same], / [or slower]? /0.9
SHOT: 3D. Frame 0: low view from behind your car in morning traffic, dashboard clock and a trip sign reading 65 MIN; cut to barriers swinging open on a fresh, wide shortcut; the town's dot-matrix sign cycles FASTER / SAME / SLOWER on the three options
KEEP: town, your car, shortcut, sign

### B01.2
VO:   [It's slower]. /0.4 That 65 minute drive / now takes [80]. / Fifteen minutes slower, / for you, / and for [every single driver in town]. / And nothing went wrong. / No crash, / no roadworks, / and [not one extra car]. / The city just added a road.
SHOT: 3D. The town in fast motion: traffic pours onto the shortcut; the trip sign flips 65 to 80; cut to a driver's dashboard clock
KEEP: town, cars, trip sign
CHECK: F3, F7

### B01.3
VO:   So by the end of this video, / I'll show you the same trick / in [a weight hanging from two springs].
SHOT: 3D. The camera rises off the open shortcut (barriers stay up: closing it is B05.1's reveal); a quick look ahead: a brass weight on springs in a workshop, scissors open at the short string, no cut shown (the result is the S06 guess); back to the town at dawn
NOTE: 2026-11-30: two spoilers cut: 'you'll see why the smartest thing this city could do is close that shortcut again' (gave away B05.1) and 'where cutting the string that holds it up makes it float higher' (gave away B06.4). Voice spliced from the approved take + B06.1's sentence-final 'two springs.' (sound/trim_b013.py), no new request.
KEEP: town, shortcut, barriers
CHECK: F10

## S02 · The town                              {scene: s02_town}

### B02.1
VO:   But to see why, / we need the town [before the shortcut]. / So let's rewind. / Every morning, [everyone drives] from home, / over here, / to work, / over there.
SHOT: 3D. Time rewinds (cars reverse, the shortcut lifts out); wide view: home district on the left, work on the right, green hills between; cars stream out of home
KEEP: town, home, work, cars
CHECK: F2

### B02.2
VO:   And there are [two ways] to get there. / Each way is made of [one narrow road] / and [one big highway], / just in a different order. / The top way starts on its narrow road, / then joins its highway. / The bottom way starts on its highway, / then finishes on its narrow road.
SHOT: 3D. The top way lights up (narrow road, then highway), then the bottom way (highway, then narrow road); camera glides low along each
KEEP: town, both ways, narrow roads, highways
CHECK: F2

### B02.3
VO:   Now, the highways are [huge]. / Lots of lanes, / so they never fill up. / They're just long. / However many cars use one, / it always takes [45 minutes].
SHOT: 3D. A highway at speed, cars well spaced in many lanes; 45 MIN painted on the surface; the count of cars rises and the speed doesn't change
KEEP: town, highways, 45 paint
CHECK: F2

### B02.4
VO:   The narrow roads are the opposite. / They're short, / but they only have [one lane], / so every car has to wait for [the car in front of it]. / On an empty road, / you're across in no time. / But the more cars squeeze on, / the longer [the line], / and the longer it takes [everyone].
SHOT: 3D. Close on a narrow road: one car zips through, then a crowd stacks into a single slow queue; the road's lamp sign counts minutes up as its car places fill
KEEP: town, narrow roads, road signs
CHECK: F2, F7

### B02.5
VO:   And it doesn't have to be a narrow road. / It could be a bridge, / a tunnel, / or a busy junction. / What matters is just this: / some roads [get slower the busier they are], / and some [take the same time no matter what].
SHOT: 2D. The town flattens into a clean map: two dots (home, work), two kinds of line. Small icons morph along the narrow-road line (bridge, tunnel, traffic light), then settle as a plain amber "gets slower when busy" line; the highway lines turn calm blue "always 45"
KEEP: 2D map
CHECK: F1, F2

### B02.6
VO:   So drivers [split up], / about half each way, / because if one way got busier, / people would just switch to the other. / With half the cars on it, / a narrow road takes [20 minutes]. / So every trip is 20 on a narrow road, / plus 45 on a highway. / [65 minutes]. / Not fast, / but it's the same for everyone, / and [nobody can beat it].
SHOT: 2D. Dots of traffic flow along the map, splitting evenly; each amber line shows 20, each blue line 45; the sum 20 + 45 = 65 builds beside each way
KEEP: 2D map, sums
CHECK: F2

## S03 · One driver at a time                  {scene: s03_shortcut}

### B03.1
VO:   And then the city builds [the shortcut]. / It joins [the end of the top narrow road] / to [the start of the bottom one]. / It's short, / and it's wide, / so it takes [almost no time at all]. / And hold on to that, / because the shortcut itself [never jams]. / That's what makes this so strange.
SHOT: 3D. The shortcut drops in across the valley between the two narrow roads: short, wide, two lanes each way, 0 MIN painted; camera low at its mouth. Then 2D: the map gains a short vertical line labelled 0
KEEP: town, shortcut, 2D map
CHECK: F3

### B03.2
VO:   So now there's [a third way]. / Take the top narrow road, / [hop across the shortcut], / take the bottom narrow road, / and you [skip both highways]. / So, / would you try it?
SHOT: 3D. Chase cam behind one car: narrow road, shortcut, narrow road
KEEP: town, shortcut, your car
CHECK: F3

### B03.3
VO:   Say you're [the first one] who does. / Both narrow roads still have their usual crowd, / so that's about 20 minutes, / then 20 more. / [40 minutes] instead of 65. / You just [saved 25 minutes]. /0.5 So that's it, / the shortcut works. / Right? /0.4 Well, / [not for long].
SHOT: 2D. One highlighted dot takes the zig-zag path; its sum builds 20 + 0 + 20 = 40 beside the old 65; a beat, then a second dot appears behind it
KEEP: 2D map, sums
CHECK: F13

### B03.4
VO:   Because your neighbour sees you [getting home early], / and tomorrow, / they try it too. / And every driver who switches / adds one more car [to both narrow roads], / so they both get [a little slower], / for everyone.
SHOT: 3D. A few more cars switch each morning; both narrow roads' signs tick up a minute at a time; highway drivers watch the queues grow
KEEP: town, cars, road signs
CHECK: F13, F7

### B03.5
VO:   So why does anyone keep switching, / if it's getting worse? / Because even when a narrow road is [completely packed], / with every car in town on it, / it only takes [40 minutes]. / And 40 [still beats] the 45 minute highway. / So for each driver, every single morning, / the shortcut is [the smart choice].
SHOT: 2D. Side by side: an amber line at its worst, 40, against a blue line, 45; a "less than" sign snaps between them. Then 3D: another driver at the junction, indicator ticking, turns onto the shortcut
KEEP: 2D comparison, town, cars
CHECK: F3, F13

### B03.6
VO:   Until one morning, / [everyone] is taking it. / And now [look at the narrow roads]. / Before, each driver used [just one of them]. / Now, every driver uses [both].
SHOT: 3D. The last car turns on; high view: every car funnels down both narrow roads; low view of a narrow road packed nose to tail
KEEP: town, narrow roads, cars
CHECK: F7

### B03.7
VO:   So each narrow road has [twice the cars it used to], / and takes [40 minutes] instead of 20. / Which makes your trip 40, / plus 40. /1.0 [80 minutes]. / Fifteen minutes worse / than before the city [built anything at all].
SHOT: 2D. Both amber lines read 40; the sum 40 + 0 + 40 = 80 builds under the old 20 + 45 = 65. Then 3D: hold on the jammed town at golden light, the best-looking frame of the town
KEEP: 2D sums, town
CHECK: F3, F7

## S04 · Who goes first?                       {scene: s04_trap}

### B04.1
VO:   Okay, / so everyone's losing fifteen minutes. / Why doesn't everyone just [go back]? /0.3 Well, / who's going first?
SHOT: 3D. Close on a driver tapping the wheel; the highways sit nearly empty beside the queues
KEEP: town, cars, highways

### B04.2
VO:   Say it's you. / Tomorrow, you take [your old way]. / But your narrow road is still carrying [everyone else], / so it still takes 40 minutes. / Then you drive [the 45 minute highway]. /0.4 [85]. / You just made your own morning [five minutes worse], / and nobody else even noticed.
SHOT: 2D. One dot leaves the zig-zag for the old top way; its sum builds 40 + 45 = 85 beside everyone's 80; it turns red
KEEP: 2D map, sums
CHECK: F4

### B04.3
VO:   So the next day, / you're [back on the shortcut], / and so is anyone else who tries. / Nobody here is stupid. / Every driver is [picking the quickest way for them], / and [every driver is losing].
SHOT: 3D. The car rejoins the queue; slow aerial of the whole town in its new 80-minute rhythm
KEEP: town, cars
CHECK: F4, F11

### B04.4
VO:   Mathematicians call this [a Nash equilibrium]. / It just means / nobody can do better by changing [on their own]. / So it's [perfectly stable], /0.3 and it's [worse for everyone].
SHOT: 2D. A grid of tiny drivers; each one in turn tries the other ways (85, 85) and snaps back to 80; the whole grid settles and locks
KEEP: 2D drivers grid
CHECK: F11

## S05 · A backwards idea                      {scene: s05_close}

### B05.1
VO:   So how do you get out? / You can't ask every driver / to [sacrifice their own morning]. / But the city can do something / that sounds completely backwards. /0.5 [Close the shortcut].
SHOT: 3D. Barriers swing shut across the shortcut (the opening's barriers, reversed)
KEEP: town, shortcut, barriers
CHECK: F7

### B05.2
VO:   And the very next morning, / drivers [split up again], / the narrow roads [drop back to 20], / and everyone's trip is [back to 65]. / Same town, / same drivers, / one road less, / and every single person [gets fifteen minutes back].
SHOT: 3D. Traffic divides; the road signs fall to 20. 2D: the map's shortcut line greys out, sums return to 20 + 45 = 65
KEEP: town, cars, road signs, 2D map
CHECK: F2, F8

### B05.3
VO:   And one man [wouldn't have been surprised] at all. / A German mathematician, [Dietrich Braess], / worked this out back in 1968. / Add a road to a busy network, / and you can make [every trip slower]. / That's [Braess's Paradox].
SHOT: IMAGE. Photo of Dietrich Braess, then the title page of his 1968 paper "Über ein Paradoxon aus der Verkehrsplanung", slow push-in; the title's key word highlights
MEDIA: photo of Dietrich Braess (free licence only; if none is free, skip the photo and use the paper alone); first page of Braess 1968, Unternehmensforschung 12 (check reuse terms; otherwise redraw the title as type)
KEEP: none
CHECK: F1, F5, F12

## S06 · Not even about cars                   {scene: s06_springs}

### B06.1
VO:   Now, / you might think this is about traffic, / or about people being selfish. / But here's something with [no commute and no opinions]. / A weight, hanging from two springs.
SHOT: 3D. A warm workshop bench at the edge of town; ceiling hook, spring, short string, spring, brass weight; low close-up (the real-looking object, before the diagram)
KEEP: workshop, springs, string, weight
CHECK: F10

### B06.2
VO:   Let me draw it out. / From the hook hangs [the first spring]. / Under it, / [a short piece of string], / then [the second spring], / then the weight. / So the weight's whole pull runs [through both springs], / one after the other, / and each one stretches all the way.
SHOT: 2D. The workshop dissolves into a clean side-view diagram: hook, spring, short string (blue), spring, weight; the force arrow runs down through both springs, each spring drawn long
KEEP: 2D spring diagram
CHECK: F10

### B06.3
VO:   There are also two [loose safety strings]. / One runs from the hook / down to the top of the lower spring. / The other runs from the bottom of the upper spring / down to the weight. / Right now they're [hanging slack], / holding nothing at all.
SHOT: 2D. The red and the green safety strings draw on in turn, loose loops, each marked "slack"
KEEP: 2D spring diagram
CHECK: F10

### B06.4
VO:   So here's the question. / That short string in the middle / is the only thing [holding the weight up]. / If I cut it, / the weight loses its support, / so surely it [drops]. / And yes, / you've watched enough of this video to be suspicious. / So pause, / and make your guess. / Does it [drop], / [stay put], / [or rise]? /0.9
SHOT: 3D. Back on the real bench: scissors open at the short string; a chalk line on the wall level with the bottom of the weight
KEEP: workshop, springs, strings, weight, scissors, chalk line
CHECK: F10

### B06.5
VO:   [It rises]. /0.6 You cut the only string [carrying the load], / and the weight [goes up].
SHOT: 3D. Snip, in slow motion; the weight bobs and settles clearly above the chalk line: the reveal frame of this section
KEEP: workshop, springs, strings, weight, chalk line
CHECK: F10

### B06.6
VO:   Here's why. / Back to the drawing. / Now the weight hangs from [two paths side by side], / each one a spring and a safety string. / So each spring holds [only half the weight], / and stretches only half as much. / The safety strings are longer than the bit they replaced, / but the springs shrink [even more than that], / so the weight comes up.
SHOT: 2D. The diagram after the cut: two parallel paths, each spring drawn shorter; force arrows split in half; thin guide lines compare the old and new heights, the gap highlighted
KEEP: 2D spring diagram, guide lines
CHECK: F10

### B06.7
VO:   And that's [our town]. / The short string was [the shortcut]. / With it, / the whole load had to go [through both springs], / just like every car went [down both narrow roads]. / Cut it, / and the load [splits between two paths], / just like the drivers did / the morning the city closed the road.
SHOT: 2D. The spring diagram and the road map side by side; matching parts light up in the same colours (string = shortcut, springs = narrow roads, safety strings = highways)
KEEP: 2D spring diagram, 2D map
CHECK: F10

### B06.8
VO:   And it keeps turning up. / Two scientists, / Joel Cohen and Paul Horowitz, / built it with [springs and with electric circuits]. / Physicists have found it in models of [power grids], / where adding a power line can knock the grid [out of step], / and in [tiny channels of water], / where closing one / let [more water through].
SHOT: IMAGE + 3D. A freely licensed photo of power lines at dusk; a 3D glass chip with flowing dye; a simple 2D circuit sketch (our own drawing, not the paper's figure)
MEDIA: power-line photo (Wikimedia Commons, CC0 or CC BY)
KEEP: none
CHECK: F10, R7

## S07 · Real cities                           {scene: s07_cities}

### B07.1
VO:   So does it happen in [real cities]? / That's hard to prove, / because a real city never holds still for an experiment. / But the stories [keep coming].
SHOT: 3D. The town pulls out into a wider, denser city at morning, still our model world
KEEP: city

### B07.2
VO:   One early story, / from a German textbook in 1969, / says [Stuttgart built a new road] downtown, / traffic got worse, / and it only got better / once the city [closed part of it again].
SHOT: IMAGE. A freely licensed photo of central Stuttgart (period photo if one is free), slow push-in, warm story light; a thin 2D road line draws over it, then a barrier mark
MEDIA: photo of central Stuttgart, ideally 1960s (Wikimedia Commons, free licence)
KEEP: none
CHECK: R1

### B07.3
VO:   In 1990, / New York [closed 42nd Street] for Earth Day. / The New York Times reported / that traffic [flowed better], / and suggested this paradox might be why.
SHOT: IMAGE. A freely licensed photo of 42nd Street, Manhattan; then a newspaper-style headline set in our own type, paraphrasing (no copy of the article)
MEDIA: photo of 42nd Street, Manhattan (Wikimedia Commons, free licence)
KEEP: none
CHECK: R2

### B07.4
VO:   Now, / maybe people just [stayed home] that day. / Fair enough. / So look at Seoul, / which [tore down a whole elevated highway] / and put [a stream] where it used to be. / People expected gridlock, / and [it never came]. / Though, to be fair, / the city also [upgraded its buses] at the same time, / and fewer people drove downtown.
SHOT: IMAGE. Before and after: the Cheonggye elevated highway, then the Cheonggyecheon stream park (wipe between them); a bus in a centre lane
MEDIA: Cheonggye overpass before demolition and Cheonggyecheon stream after (Wikimedia Commons, free licence)
KEEP: none
CHECK: R3

### B07.5
VO:   So the best evidence is a model. / In 2008, / physicists [rebuilt the main roads] / of Boston, London and New York in a computer. / And for one busy trip in each city, / they found [a handful of streets] / where closing just that one street / would make the average trip [faster].
SHOT: 2D. Three simplified street networks (our own drawing), one per city; a few streets glow red and get a barrier; a trip time ticks down beside each
KEEP: 2D networks
CHECK: R5

## S08 · How far does it go?                   {scene: s08_limits}

### B08.1
VO:   So should we start [closing roads everywhere]? / No. / Plenty of new roads [really do help]. / The trap only springs / when a road pulls everyone [onto the same bottlenecks].
SHOT: 2D. Two maps: one new road that opens a third, separate narrow road spreads the dots out (sums fall); the shortcut funnels every dot through both amber lines (sums rise)
KEEP: 2D maps
CHECK: F1

### B08.2
VO:   And you might think this is just [new roads filling up]. / That's a different thing: / build more lanes, / more people start driving, / and the jams come back. / But here, / nobody new showed up. / It was [the same drivers], / on [the same trips], / and [all of them got slower].
SHOT: 3D. Two quick contrasts: a widened highway filling with new cars from new houses; our town with exactly the same cars, just rerouted
KEEP: town
CHECK: R6

### B08.3
VO:   So how bad can it get? / Could a new road make traffic [twice as slow]? /0.5 For roads like ours, / that slow down steadily as they fill, / mathematicians proved it can't. / Drivers choosing for themselves / are never more than [a third slower] / than the best possible plan. / And our little town, / at 80 instead of 65, / was already [most of the way there].
SHOT: 2D. A bar from 65 to "a third more" (about 87); 80 lands on it, most of the way along
KEEP: 2D bar
CHECK: F9

## S09 · One road less                         {scene: s09_end}

### B09.1
VO:   So the next time a city [closes a road], / and everyone says it'll be chaos, / remember this little town, / where every driver made [the smart choice], / and every one of them [got home later].
SHOT: 3D. Back to frame 0's view behind your car: the shortcut, barriers now shut, traffic flowing freely in late light; trip sign 65 MIN
KEEP: town, your car, shortcut, barriers
CHECK: F3

### B09.2
VO:   Because sometimes, / the fastest way to fix traffic /0.5 is [one road less].
SHOT: 3D. The camera rises from the closed shortcut over the moving town; last frame echoes frame 0
KEEP: town, shortcut, barriers
CHECK: F1
