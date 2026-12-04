"""Run by `vid render` on each scene clip: the whip pans into and out of the sky and the lake.

    post.py <clip.mp4> <beat log.json>

A whip is a motion-blurred pan across a cut (ManimGX has no motion blur): the old set is flung out
to the left and the new one flies in from the right. A cut between two scene files gets one half
at the end of the first clip and the other at the start of the next."""

import json
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[3])]
from kit import ffmpeg  # noqa: E402
from kit import script as S  # noqa: E402

WHIPS = ("B01.2", "B02.3", "B03.3", "B03.4", "B03.6", "B04.1")  # beats that open on a whip
HALF = 0.11  # seconds each side of the cut


def cuts(beats: list, order: list) -> list:
    """(time in the clip, sides) of every whip: -1 the outgoing half, +1 the incoming."""
    made = []
    for i, b in enumerate(beats):
        if b["beat"] in WHIPS:
            made.append((b["start"], (-1, 1) if i else (1,)))
    after = order.index(beats[-1]["beat"]) + 1
    if after < len(order) and order[after] in WHIPS:
        made.append((None, (-1,)))  # at the clip's end
    return made


def blur(frame: np.ndarray, u: float) -> np.ndarray:
    """One frame of the pan at u in (-1, 1): blurred along x and shifted, most at the cut."""
    h, w = frame.shape[:2]
    near = 1 - abs(u)
    shift = int((-1 if u < 0 else 1) * 0.5 * w * near**2)
    length = max(int(0.55 * w * near**1.3), 1)
    wide = np.pad(frame.astype(np.float32), ((0, 0), (w, w), (0, 0)), mode="reflect")
    run = np.cumsum(np.pad(wide, ((0, 0), (1, 0), (0, 0))), axis=1, dtype=np.float64)
    start = w - shift - length // 2
    return np.clip((run[:, start + length : start + length + w] - run[:, start : start + w]) / length + 0.5, 0,
                   255).astype(np.uint8)


def main(clip: Path, log: Path, fps: int = 30) -> None:
    beats = json.loads(log.read_text())
    order = list(S.parse(Path(__file__).resolve().parents[1] / "script" / "script.md").beats)
    todo = cuts(beats, order)
    if not todo:
        return
    probe = subprocess.run([ffmpeg(), "-i", str(clip)], capture_output=True, text=True).stderr
    import re

    w, h = map(int, re.search(r"Video:.*?, (\d{3,5})x(\d{3,5})", probe).groups())
    read = [ffmpeg(), "-v", "error", "-i", str(clip), "-vf", f"fps={fps}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    count = len(subprocess.run(read, capture_output=True, check=True).stdout) // (w * h * 3)
    todo = [(count / fps if t is None else t, sides) for t, sides in todo]
    out = clip.with_name(clip.stem + ".whip.mp4")
    src = subprocess.Popen(read, stdout=subprocess.PIPE)
    dst = subprocess.Popen([ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r",
                            str(fps), "-i", "-", "-i", str(clip), "-map", "0:v", "-map", "1:a", "-c:v", "libx264",
                            "-crf", "15", "-pix_fmt", "yuv420p", "-c:a", "copy", str(out)], stdin=subprocess.PIPE)
    n = 0
    while len(raw := src.stdout.read(w * h * 3)) == w * h * 3:
        t = n / fps
        n += 1
        for at, sides in todo:
            u = (t - at + 1e-4) / HALF
            if -1 < u < 1 and (1 if u > 0 else -1) in sides:
                raw = blur(np.frombuffer(raw, np.uint8).reshape(h, w, 3), u).tobytes()
        dst.stdin.write(raw)
    dst.stdin.close()
    if src.wait() or dst.wait():
        raise SystemExit("whip: ffmpeg failed")
    out.replace(clip)
    print(f"whip    {clip.name}: " + ", ".join(f"{t:.2f}" for t, _ in todo))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
