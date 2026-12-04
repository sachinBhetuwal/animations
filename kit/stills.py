"""Exact stills from a scene through ManimGX's Python API (no video): hero stills, the cover image, QA contact sheets.

    python -m kit.stills <file.py> <Scene> <t1,t2,...|end> <out.png|out_dir>
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def load_scene(file: str | Path, name: str):
    file = Path(file).resolve()
    if str(file.parent) not in sys.path:  # as `manimgx render` does: sibling modules import
        sys.path.insert(0, str(file.parent))
    spec = importlib.util.spec_from_file_location(file.stem, file)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[file.stem] = mod
    spec.loader.exec_module(mod)
    return getattr(mod, name)


def grab(scene_cls, times: list[float | str], fps: int = 30) -> dict[float | str, "object"]:
    """Render the scene without a video and keep the frames at `times` (seconds, or "end").
    Returns {time: PIL.Image}."""
    import manimgx as m
    from PIL import Image

    m.config.frame_rate = fps
    want = sorted((round(float(t) * fps), t) for t in times if t != "end")
    out, last = {}, {}

    def sink(frame):
        lo, hi = frame.index, frame.index + frame.repeat - 1
        hits = [t for k, t in want if lo <= k <= hi and t not in out]
        if hits or "end" in times:
            px = frame.pixels() if hits else None
            if hits:
                img = Image.frombytes("RGBA", (m.config.pixel_width, m.config.pixel_height), px)
                for t in hits:
                    out[t] = img
            last["frame"] = frame

    film = scene_cls().render(frames=sink)
    if "end" in times and "frame" in last:
        out["end"] = Image.frombytes("RGBA", (m.config.pixel_width, m.config.pixel_height), last["frame"].pixels())
    return out


def main(argv):
    file, name, ts, dest = argv
    times = [t if t == "end" else float(t) for t in ts.split(",")]
    got = grab(load_scene(file, name), times)
    dest = Path(dest)
    if len(got) == 1 and dest.suffix == ".png":
        next(iter(got.values())).convert("RGB").save(dest)
        print(dest)
    else:
        dest.mkdir(parents=True, exist_ok=True)
        for t, img in got.items():
            p = dest / f"{name}_{t}.png"
            img.convert("RGB").save(p)
            print(p)


if __name__ == "__main__":
    main(sys.argv[1:])
