"""Replace only the closing question: keep the delivered video up to the cut, render the new tail, join."""
import importlib.util, json, subprocess, sys
from pathlib import Path
from types import SimpleNamespace as N
import numpy as np
import soundfile as sf
import pyloudnorm as pyln
from PIL import Image

HERE = Path(__file__).resolve().parent
V = HERE.parent
sys.path[:0] = [str(V), str(V.parents[1])]
from kit import ffmpeg
from kit.caption_layer import overlay, settings
from kit.captions import chunks
from look import LOOK

W, H, FPS, SR = 1080, 1920, 30, 48000
B, OLD = V / "build", V / "build" / "v1" / "youtube.mp4"
run = lambda *a: subprocess.run([ffmpeg(), "-v", "error", "-y", *map(str, a)], check=True)

old, sr = sf.read(V / "sound/audition/Puck/take.wav", dtype="float32")
new, sr2 = sf.read(V / "sound/audition/Puck_ending/take.wav", dtype="float32")
assert sr == sr2 == SR and old.ndim == new.ndim == 1
# cut at the quietest 20 ms before "Then" (111.27)
lo, hi, win = int(110.75 * SR), int(111.25 * SR), int(0.02 * SR)
i = min(range(lo, hi, 240), key=lambda k: float(np.mean(old[k:k + win] ** 2))) + win // 2
cut = i / SR
meter = pyln.Meter(SR)
new = new * 10 ** ((meter.integrated_loudness(old) - meter.integrated_loudness(new)) / 20)
new = np.clip(new, -0.97, 0.97)
voice_at = cut + 0.15
DUR = round((voice_at + len(new) / SR + 0.6) * FPS) / FPS
x = np.zeros(int(DUR * SR), np.float32)
x[:i] = old[:i]
x[i - 480:i] *= np.linspace(1, 0, 480)
j = int(voice_at * SR)
x[j:j + len(new)] = new
sf.write(V / "sound" / "take_v2.wav", x, SR)

# the same beat and event sounds, at the new length
src = (HERE / "assemble.py").read_text()
env = {"np": np, "sf": sf, "B": B, "DUR": DUR}
exec(src[src.index("def sound():"):src.index("def main():")], env)
bed = env["sound"]()

# keep whole GOPs of the old video: the last keyframe before the cut
out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-skip_frame", "nokey", "-show_entries",
                      "frame=pts_time", "-of", "csv=p=0", str(OLD)], capture_output=True, text=True, check=True).stdout
K = max(t for t in (float(l.strip(",")) for l in out.split()) if t <= cut - 0.1)
nK = round(K * FPS)
print("cut", round(cut, 3), "keyframe", K, "duration", DUR)
run("-i", OLD, "-map", "0:v", "-c", "copy", "-frames:v", nK, B / "v2_head.mp4")

# the tail: old frames up to the cut, the new shot, then back to frame 0 for the loop
def reader(path, ss=None):
    p = subprocess.Popen([ffmpeg(), "-v", "error", *(["-ss", f"{ss:.4f}"] if ss else []), "-i", str(path), "-vf",
                          f"fps={FPS},scale={W}:{H}:flags=bicubic", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    last = [None]

    def frame():
        buf = p.stdout.read(W * H * 3)
        if len(buf) == W * H * 3:
            last[0] = Image.frombytes("RGB", (W, H), buf)
        return last[0]
    return frame

a, b = reader(OLD, K - 0.001), reader(B / "clips" / "B062.mp4")
hero = Image.open(HERE / "hero_s01.png").convert("RGB").resize((W, H), Image.LANCZOS)
enc = subprocess.Popen([ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                        "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p",
                        str(B / "v2_tail_base.mp4")], stdin=subprocess.PIPE)
held = None
for f in range(nK, round(DUR * FPS)):
    t = f / FPS
    if t < cut:
        img = held = a()
    else:
        img = b()
        if t - cut < 0.3:
            img = Image.blend(held, img, (t - cut) / 0.3)
        if t > DUR - 0.55:
            img = Image.blend(img, hero, min((t - (DUR - 0.55)) / 0.4, 1))
    enc.stdin.write(img.tobytes())
enc.stdin.close()
assert enc.wait() == 0

words = [[w, round(voice_at + s, 3), round(voice_at + e, 3)] for w, s, e in
         json.loads((V / "sound/audition/Puck_ending/words.json").read_text())]
shifted = [{"beat": "B06.1", "words": [[w, s - K, e - K] for w, s, e in words]}]
overlay(B / "v2_tail_base.mp4", B / "v2_tail_cap.mp4", shifted, LOOK, settings(V).get("keywords", []), FPS)
run("-i", B / "v2_tail_cap.mp4", "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", FPS, "-an", B / "v2_tail.mp4")
(B / "v2_list.txt").write_text(f"file '{B / 'v2_head.mp4'}'\nfile '{B / 'v2_tail.mp4'}'\n")

tail_af = "loudnorm=I=-14:TP=-1.5:LRA=11,volume=1.8dB,alimiter=limit=0.84:level=disabled,aresample=48000"
run("-f", "concat", "-safe", "0", "-i", B / "v2_list.txt", "-i", V / "sound/take_v2.wav", "-i", bed, "-filter_complex",
    f"[1:a]aresample=48000[v];[v][2:a]amix=inputs=2:duration=first:normalize=0,{tail_af}[a]", "-map", "0:v", "-map", "[a]",
    "-c:v", "copy", "-c:a", "aac", "-b:a", "224k", "-t", DUR, "-movflags", "+faststart", V / "deliver/youtube.mp4")
run("-i", V / "deliver/youtube.mp4", "-i", V / "sound/take_v2.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af",
    "loudnorm=I=-14:TP=-1.5", "-ar", SR, "-c:a", "aac", "-b:a", "224k", "-movflags", "+faststart", V / "deliver/youtube_voice_only.mp4")
(V / "deliver/instagram.mp4").write_bytes((V / "deliver/youtube.mp4").read_bytes())

# subtitles: the old lines before the cut, then the new ones
lines = []
for bt in json.loads((HERE / "beat_timings.json").read_text()):
    ws = [N(text=w, start=s, end=e) for w, s, e in bt["words"] if s is not None and s < cut]
    if ws:
        lines += [(c[0].start, c[-1].end, " ".join(w.text for w in c)) for c in chunks(ws, LOOK.captions)]
lines += [(c[0].start, c[-1].end, " ".join(w.text for w in c)) for c in
          chunks([N(text=w, start=s, end=e) for w, s, e in words], LOOK.captions)]
f = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t * 1000) % 1000)
(V / "deliver/captions.srt").write_text("".join(f"{k}\n{f(s)} --> {f(e)}\n{t}\n\n" for k, (s, e, t) in enumerate(lines, 1)))
print("done")
