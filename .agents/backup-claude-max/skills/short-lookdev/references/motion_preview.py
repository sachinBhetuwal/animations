"""Motion preview (Gate C, step 2): the hook only, about 5-10 s, animated in the approved look.
Copy to videos/<slug>/board/motion.py, set BEATS and fill in construct(). From the workspace root:

    # Linux (Fedora, under memory cap; use 7G/3G with other apps open, 9G/4G when dedicated):
    systemd-run --user --scope -q -p MemoryMax=7G -p MemorySwapMax=3G -- \
      ~/.local/share/uv/tools/manimgx/bin/python -m manimgx render videos/<slug>/board/motion.py MotionPreview -o videos/<slug>/build/motion_preview.mp4

Then the same python adds glass captions (if the video uses them) and writes the review
filmstrip board/motion_strip_*.png (frames 0.5 s apart):

    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/<slug>/board/motion.py

Renders with voice at the "final" profile. build/ must exist.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import kit.short as ks

# If you import from lookdev.py (it sets its own pixel size), do that ABOVE this line.
ks.configure(__file__, "final")

import manimgx as m

BEATS = ["B01.1"]  # the hook's opening beats, 5-10 s in total, cut at a beat boundary


class MotionPreview(ks.Short2D):  # ks.Short3D for 3D
    def construct(self):
        look = self.look
        # Real geometry, materials, environment, lighting and camera from shots.yaml: no
        # schematic stand-ins. One animation per [span] of each beat, on its words.
        hero = m.Circle(radius=2, color=look.primary)
        self.add(hero)
        for beat in BEATS:
            spans = self.script.beats[beat].spans
            self.beat(beat, *[m.Indicate(hero) for _ in range(spans)])  # replace with the planned moves


def finish():
    """After the render: the caption layer, then the filmstrip."""
    import json
    import subprocess

    from kit import ffmpeg
    from kit.caption_layer import overlay, settings

    vdir, build = HERE.parent, HERE.parent / "build"
    video = build / "motion_preview.mp4"
    cfg = settings(vdir)
    if cfg:  # the scene rendered without captions: draw them, as `vid captions` does
        from look import LOOK

        beats = json.loads((build / "beats" / "MotionPreview.json").read_text())
        video = overlay(video, build / "motion_preview_captioned.mp4", beats, LOOK,
                        cfg.get("keywords", []), int(m.config.frame_rate))
    for old in HERE.glob("motion_strip_*.png"):
        old.unlink()
    subprocess.run([ffmpeg(), "-v", "error", "-i", str(video), "-vf", "fps=2,scale=270:-1,tile=8x3",
                    str(HERE / "motion_strip_%d.png")], check=True)
    print("show the user:", video)


if __name__ == "__main__":
    finish()
