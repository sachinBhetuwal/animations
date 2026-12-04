"""Render each smoke scene to MP4 (timed), then grab stills with kit.stills, then print the
manifold-side timing log. Writes PNG/MP4 next to this file.

  .\\.venv\\Scripts\\python.exe lab\\manifold\\run_smoke.py [Scene ...]
"""

import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1]), str(HERE)]

KIT = "--kit" in sys.argv
args = [a for a in sys.argv[1:] if a != "--kit"]
if KIT:
    import smoke_kit as smoke  # noqa: E402  (kit.meshes only)
else:
    import smoke  # noqa: E402  (sets config 540x960)
import meshlab as ml  # noqa: E402
from kit import stills  # noqa: E402

STILLS = {
    "SteinmetzPBR": [0.0, 1.5, 2.9],
    "SteinmetzCut": [0.5],
    "MovingCut": [0.2, 1.5, 2.8],
    "MorphCut": [0.2, 1.0, 1.3, 2.5],
    "MorphWarp": [0.2, 1.3, 2.5],
} if not KIT else {
    "KitHero": [0.0, 1.5],
    "KitCut": [0.2, 1.5, 2.8],
    "KitSlabs": [0.2, 1.2, 2.2],
    "KitMorph": [0.2, 1.3, 2.5],
}

names = args or list(STILLS)
result = {}
for name in names:
    cls = getattr(smoke, name)
    ml.TIMES.clear()
    t = time.perf_counter()
    film = cls().render(str(HERE / f"{name}.mp4"))
    render_s = time.perf_counter() - t
    log = ml.report()
    t = time.perf_counter()
    imgs = stills.grab(cls, STILLS[name])
    grab_s = time.perf_counter() - t
    from PIL import Image

    tiles = [imgs[k].convert("RGB") for k in STILLS[name]]
    sheet = Image.new("RGB", (sum(i.width for i in tiles), tiles[0].height))
    x = 0
    for i in tiles:
        sheet.paste(i, (x, 0))
        x += i.width
    sheet.save(HERE / f"{name}.png")
    result[name] = dict(render_s=round(render_s, 2), stills_s=round(grab_s, 2), manifold=log)
    print(f"== {name}: render {render_s:.2f} s (mp4), stills pass {grab_s:.2f} s\n{log}\n", flush=True)

(HERE / ("timings_kit.json" if KIT else "timings.json")).write_text(json.dumps(result, indent=2))
