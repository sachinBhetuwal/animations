"""The voice alone, mastered to -14 LUFS / -1 dBTP, while the video has no music or effects yet
(`vid mix` needs a music bed). From the workspace root:

    PYTHONPATH=. <manimgx python> videos/braess-paradox/sound/voice_only.py [profile]

writes build/<profile>/mixed.mp4; `vid captions braess-paradox <profile>` draws the captions on it.
"""

import subprocess
import sys
from pathlib import Path

import soundfile as sf

from kit import ffmpeg
from kit.mix import RATE, decode_stereo, loudnorm, lufs, true_peak

V = Path(__file__).resolve().parents[1]
profile = sys.argv[1] if len(sys.argv) > 1 else "final"
stitched = V / "build" / profile / "stitched.mp4"
out = V / "build" / "mix"
out.mkdir(parents=True, exist_ok=True)

voice = decode_stereo(stitched)
sf.write(out / f"premaster_{profile}.wav", voice, RATE, subtype="FLOAT")
# limit the peaks first, so the loudness pass can stay linear
limit = min(10 ** ((-1.6 - (-14.0 - lufs(voice))) / 20), 1.0)
subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(out / f"premaster_{profile}.wav"), "-af",
                f"aresample=192000,alimiter=limit={limit:.4f}:attack=3:release=60:level=disabled,aresample={RATE}",
                "-c:a", "pcm_f32le", str(out / f"limited_{profile}.wav")], check=True)
loudnorm(out / f"limited_{profile}.wav", out / f"master_{profile}.wav")
loud, peak = true_peak(out / f"master_{profile}.wav")
subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(stitched), "-i", str(out / f"master_{profile}.wav"),
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", str(RATE),
                "-ac", "2", str(V / "build" / profile / "mixed.mp4")], check=True)
print(f"{loud} LUFS, {peak} dBTP")
