# Media credits and licences: honest-map

The user approved all five downloads on 2026-11-21 (Gate C session). Everything here is public
domain; credits are given anyway (good practice, and the description in stage 8 lists them).

| File | What | Author, date | Source | Licence | Used in | Status |
|---|---|---|---|---|---|---|
| `ne_50m_admin_0_countries.geojson` | 1:50m country outlines (every coastline, Africa, Greenland) | Natural Earth (naturalearthdata.com), v5 | https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_admin_0_countries.geojson | Public domain | All maps and the globe texture (world.py) | **downloaded** (3.0 MB) |
| `mercator_hogenberg_1574.jpg` | Portrait of Gerardus Mercator, copper engraving | Frans Hogenberg, 1574 | https://commons.wikimedia.org/wiki/File:Gerardus_Mercator_3.jpg (direct: https://upload.wikimedia.org/wikipedia/commons/7/72/Gerardus_Mercator_3.jpg) | Public domain (Wikimedia Commons) | B03.1 portrait card | **pending**: Wikimedia answered HTTP 429 to automated fetches from this IP |
| `fetti_archimedes_1620.jpg` | "Archimedes Thoughtful" (Archimede pensoso), oil | Domenico Fetti, 1620 | https://commons.wikimedia.org/wiki/File:Domenico-Fetti_Archimedes_1620.jpg (direct: https://upload.wikimedia.org/wikipedia/commons/e/e7/Domenico-Fetti_Archimedes_1620.jpg) | Public domain (Wikimedia Commons) | B07.1 portrait card | **pending** (429) |
| `lambert_engelmann_1829.png` | Portrait of Johann Heinrich Lambert, lithograph | Godefroy Engelmann the Elder, 1829 | https://commons.wikimedia.org/wiki/File:Johann_Heinrich_Lambert_1829_Engelmann.png (direct: https://upload.wikimedia.org/wikipedia/commons/1/1d/Johann_Heinrich_Lambert_1829_Engelmann.png) | Public domain (Wikimedia Commons) | B07.1 portrait card | **pending** (429) |
| `blue_marble_8192.jpg` | NASA Blue Marble satellite texture (optional globe look) | NASA Earth Observatory / GSFC, 2002 | https://commons.wikimedia.org/wiki/File:Whole_world_-_land_and_oceans.jpg | Public domain (NASA) | not needed: the chart-room look uses our own hand-coloured texture made from Natural Earth | **not downloaded** (429; NASA mirror timed out) |

## Our own (no licence needed)

- The globe / map texture (`build/cache/world_*.png`): rendered by `world.world_texture` from the Natural Earth outlines (our palette, graticule, coastal shelf).
- Desk wood, room dome, bokeh, orange peel: procedural (world.py).
- The headline strip: our own design, no outlet or UN branding (decisions.md, 2026-11-21).

## To finish the three portraits (one minute, in your own browser)

Open each "direct" link above, save the image into `videos\honest-map\assets\media\` under the
file name in the first column. Wikimedia blocks generic scripted downloads from this connection
(HTTP 429), and spoofing a browser to get around it is not something this pipeline does.

## Credit line for the video description (stage 8)

Map data: Natural Earth (public domain). Portraits: Gerardus Mercator by Frans Hogenberg (1574);
"Archimedes Thoughtful" by Domenico Fetti (1620); Johann Heinrich Lambert by Godefroy Engelmann
(1829); all public domain via Wikimedia Commons.
