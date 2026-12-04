"""The scenes already carry voice and effects (as the user approved them), so no `vid mix`:
level the stitched file to -14 LUFS with a true-peak limiter.  python sound/master.py [profile]"""
import subprocess
import sys
from pathlib import Path

from kit import ffmpeg
from kit import mix as MX

d = Path(__file__).resolve().parents[1] / "build" / (sys.argv[1] if len(sys.argv) > 1 else "final")
src, out = d / "stitched.mp4", d / "mixed.mp4"
gain = -14.0 - MX.true_peak(src)[0]
for _ in range(3):
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(src), "-c:v", "copy", "-af",
                    f"volume={gain:.2f}dB,aresample=192000,alimiter=limit=0.82:attack=3:release=60:level=disabled,aresample=48000",
                    "-c:a", "aac", "-b:a", "320k", "-ar", "48000", "-ac", "2", str(out)], check=True)
    i, tp = MX.true_peak(out)
    print(f"gain {gain:.2f} dB -> {i:.1f} LUFS, {tp:.1f} dBTP")
    if abs(i + 14) <= 0.2:
        break
    gain += -14.0 - i
