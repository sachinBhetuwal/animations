"""Glass-pop captions over the Remotion render, on the voice's word times; voice levelled to -14 LUFS.
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/plane-boarding/remotion-test/caption.py
out/full.mp4 -> ../build/remotion/captioned.mp4 (1080x1920, 30 fps)"""
import importlib.util
import json
import subprocess
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
VDIR = HERE.parent
from kit.caption_layer import overlay
from kit import ffmpeg

spec = importlib.util.spec_from_file_location("look", VDIR / "look.py")
look = importlib.util.module_from_spec(spec)
spec.loader.exec_module(look)
cfg = tomllib.loads((VDIR / "project.toml").read_text(encoding="utf-8-sig"))["captions"]
beats = json.load(open(VDIR / "board" / "beat_timings.json"))
out = VDIR / "build" / "remotion"
out.mkdir(parents=True, exist_ok=True)
lev = out / "levelled.mp4"
subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(HERE / "out" / "full.mp4"), "-c:v", "copy",
                "-af", "loudnorm=I=-14:TP=-1:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "224k", str(lev)], check=True)
print(overlay(lev, out / "captioned.mp4", beats, look.LOOK, cfg.get("keywords", []), 30))
