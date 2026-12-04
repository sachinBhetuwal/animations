"""Put the event-timed master (sound/academa.py) on the finished picture. The master is already
mixed and mastered, so nothing is re-encoded: picture and sound are stream copies. Do NOT run
`vid mix` for this video.

    PYTHONPATH=<animations> ~/.local/share/uv/tools/manimgx/bin/python videos/braess-paradox/sound/apply_academa.py

Updates build/final/mixed.mp4, build/final/captioned.mp4, deliver/braess-paradox_final.mp4 and
build/mix/audio_final.m4a. After a new render or captions pass, rebuild the master first
(academa.py) if any timing changed, then run this again.
"""

import shutil
import subprocess
from pathlib import Path

from kit import ffmpeg
from kit.mix import true_peak

V = Path(__file__).resolve().parents[1]
MASTER = V / "build" / "sound_test" / "braess_academa_v2.m4a"  # the version the user accepted


def swap(video: Path) -> None:
    tmp = video.with_suffix(".tmp.mp4")
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(video), "-i", str(MASTER),
                    "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", str(tmp)], check=True)
    tmp.replace(video)
    print(video.relative_to(V), "(LUFS, peak)", true_peak(video))


if __name__ == "__main__":
    for video in (V / "build" / "final" / "mixed.mp4", V / "build" / "final" / "captioned.mp4",
                  V / "deliver" / "braess-paradox_final.mp4"):
        swap(video)
    shutil.copy2(MASTER, V / "build" / "mix" / "audio_final.m4a")
