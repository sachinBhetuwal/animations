"""Delivery for braess-long, the first 16:9 long-form video (kit/deliver.py is still 9:16 only, see
NOTES.md). Puts the approved soundtrack (build/sound_test/master.wav.keep, from sound/soundtrack.py
final) on the stitched final picture and writes deliver/:
  youtube.mp4   1920x1080, 30 fps CFR, H.264 High CRF 16, bt709, AAC 320k (720p final upscaled)
  captions.srt  from the beat logs
  metadata.md   titles, description with chapters, sources, photo + music credits
  cover.png     only if board/poster.png exists (the thumbnail needs the user's yes first)

    PYTHONPATH=<animations> ~/.local/share/uv/tools/manimgx/bin/python videos/braess-long/deliver16x9.py
"""
import re
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
VD = Path(__file__).resolve().parent
sys.path.insert(0, str(VD))
from kit import ffmpeg  # noqa: E402
from kit import deliver as DL  # noqa: E402
from kit import mix as MX  # noqa: E402

D = VD / "deliver"
SRC = VD / "build" / "final" / "stitched.mp4"
WAV = VD / "build" / "sound_test" / "master.wav.keep"


def ts(t):
    m, s = divmod(int(t), 60)
    return f"{m}:{s:02}"


def main():
    cfg = tomllib.loads((VD / "project.toml").read_text(encoding="utf-8"))
    D.mkdir(exist_ok=True)
    mixed = VD / "build" / "final" / "mixed.mp4"
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(SRC), "-i", str(WAV), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "pcm_s24le", "-shortest", str(mixed.with_suffix(".mov"))], check=True)
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(mixed.with_suffix(".mov")), "-vf",
                    "fps=30,scale=1920:1080:flags=lanczos:in_range=tv:out_range=tv:out_color_matrix=bt709,"
                    "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv", *DL.ENC,
                    str(D / "youtube.mp4")], check=True)
    beats, _ = MX.timeline(VD, "final")
    from look import LOOK
    DL.srt(beats, LOOK, D / "captions.srt")
    # chapters from the section titles in script.md
    titles = dict(re.findall(r"^## S(\d\d) · (.+?)\s+\{scene", (VD / "script" / "script.md").read_text(encoding="utf-8"), re.M))
    starts = {}
    for b in beats:
        starts.setdefault(b["beat"][1:3], 0.0 if b["beat"] == "B01.1" else b["start"])
    chapters = "\n".join(f"{ts(t)} {titles[s]}" for s, t in sorted(starts.items()))
    m = cfg["metadata"]
    m["description"] = m["description"] + "\n\nChapters:\n" + chapters + "\n\nPhotos:\n" + "\n".join(
        l[2:] for l in (VD / "assets" / "LICENSES.md").read_text(encoding="utf-8").splitlines() if l.startswith("- ") and "commons" in l)
    DL.metadata(VD, cfg, D / "metadata.md")
    poster = VD / "board" / "poster.png"
    if poster.exists():
        shutil.copy(poster, D / "cover.png")
    else:
        print("no board/poster.png yet: the thumbnail is still to make")
    print(MX.true_peak(D / "youtube.mp4"))


if __name__ == "__main__":
    main()
