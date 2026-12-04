"""Continuity check across scene files: last frame of each clip next to the first of the next,
plus the mean absolute pixel difference (0-255). Also the loop seam (last clip -> first).

    python -m kit.seams <slug> <profile>
"""

from __future__ import annotations

import subprocess
import sys

import numpy as np
from PIL import Image

from kit import ROOT, ffmpeg


def frame(mp4, which: str) -> Image.Image:
    """First or last frame. ManimGX writes a held frame once with a long duration, so seeking
    a fraction of a second before the end can find nothing: decode the last 3 s and keep the
    final frame (`-update 1` overwrites one file)."""
    import tempfile
    from pathlib import Path

    with tempfile.TemporaryDirectory() as td:
        png = Path(td) / "f.png"
        if which == "last":
            cmd = [ffmpeg(), "-v", "error", "-sseof", "-3", "-i", str(mp4), "-update", "1", "-y", str(png)]
        else:
            cmd = [ffmpeg(), "-v", "error", "-i", str(mp4), "-frames:v", "1", "-y", str(png)]
        subprocess.run(cmd, check=True)
        return Image.open(png).convert("RGB")


def seams(slug: str, profile: str):
    d = ROOT / "videos" / slug / "build" / profile
    clips = sorted(d.glob("s[0-9][0-9]_*.mp4"))
    pairs = [(a, b) for a, b in zip(clips, clips[1:])] + [(clips[-1], clips[0])]
    rows, report = [], []
    for a, b in pairs:
        fa, fb = frame(a, "last"), frame(b, "first")
        diff = float(np.abs(np.asarray(fa, float) - np.asarray(fb, float)).mean())
        report.append((a.stem, b.stem, round(diff, 2)))
        row = Image.new("RGB", (fa.width * 2 + 8, fa.height), "white")
        row.paste(fa, (0, 0))
        row.paste(fb, (fa.width + 8, 0))
        rows.append(row)
    sheet = Image.new("RGB", (rows[0].width * len(rows) + 16 * (len(rows) - 1), rows[0].height), (40, 40, 40))
    for i, r in enumerate(rows):
        sheet.paste(r, (i * (r.width + 16), 0))
    out = ROOT / "videos" / slug / "qa"
    out.mkdir(exist_ok=True)
    sheet.save(out / f"seams_{profile}.png")
    return report, out / f"seams_{profile}.png"


if __name__ == "__main__":
    rep, p = seams(*sys.argv[1:3])
    for a, b, dlt in rep:
        print(f"{a} -> {b}: mean |diff| {dlt}")
    print(p)
