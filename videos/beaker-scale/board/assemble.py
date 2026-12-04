"""Full cut: motion clips where they exist, approved stills with a slow move elsewhere, the approved
voice take, a synthesized beat and event sounds, then the glass captions.  usage: assemble.py"""
import json, subprocess, sys, tomllib
from pathlib import Path
from types import SimpleNamespace as N
import numpy as np
import soundfile as sf
from PIL import Image

HERE = Path(__file__).resolve().parent
V = HERE.parent
sys.path[:0] = [str(HERE), str(V), str(V.parents[1])]
from kit import ffmpeg
from kit.caption_layer import overlay, settings
from look import LOOK
from kit.captions import chunks
import retime as R

W, H, FPS, DUR, FADE = 1080, 1920, 30, R.DUR, 0.3
B, C = V / "build", V / "build" / "clips"

# (start, source, clip offset or (zoom from, zoom to))
def still(name, z=(1.0, 1.07)):
    return (HERE / f"{name}.png", z)

def clip(path, fallback, z=(1.0, 1.07)):
    return (path, 0.0) if path.exists() else still(fallback, z)

PLAN = [
    (0.00, clip(B / "motion_preview.mp4", "hero_s01")),
    (6.63, clip(C / "B021.mp4", "key_B02_1_a")),
    (13.30, clip(C / "B031.mp4", "key_B03_1_b")),
    (19.38, still("key_B03_2_a", (1.0, 1.12))),
    (28.10, still("key_B03_2_b")),
    (32.65, still("key_B03_3_a")),
    (39.00, still("key_B03_3_b", (1.02, 1.12))),
    (40.86, still("key_B03_4_a", (1.0, 1.06))),
    (44.75, still("key_B03_4_b", (1.0, 1.08))),
    (52.45, clip(C / "B041.mp4", "hero_s04")),
    (70.96, clip(C / "B042.mp4", "key_B04_2_b")),
    (76.57, clip(C / "B051.mp4", "key_B05_1_b")),
    (79.10, still("key_B05_1_b", (1.0, 1.08))),
    (80.65, still("hero_s05", (1.0, 1.12))),
    (89.36, still("key_B05_2_a", (1.0, 1.09))),
    (98.10, clip(C / "B052b.mp4", "key_B05_2_b")),
    (102.80, still("key_B05_2c_a", (1.0, 1.1))),
    (108.19, still("key_B06_1_a", (1.0, 1.1))),
    (111.30, clip(C / "B062.mp4", "hero_s04")),
    (117.23, still("hero_s01", (1.0, 1.0))),
]
PLAN = [(R.warp(t), s) for t, s in PLAN[:-1]] + [(DUR - 0.5, PLAN[-1][1])]


class Source:
    def __init__(self, src, arg):
        self.video = src.suffix == ".mp4"
        self.arg, self.proc, self.n, self.last = arg, None, -1, None
        if self.video:
            self.proc = subprocess.Popen([ffmpeg(), "-v", "error", "-i", str(src), "-vf", f"fps={FPS},scale={W}:{H}:flags=bicubic",
                                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        else:
            self.im = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS)

    def frame(self, t, length):
        if not self.video:
            k = min(max(t / length, 0), 1)
            z = self.arg[0] + (self.arg[1] - self.arg[0]) * k
            w, h = W / z, H / z
            x, y = (W - w) / 2, (H - h) * 0.45
            return self.im.resize((W, H), Image.BILINEAR, box=(x, y, x + w, y + h))
        want = int(t * FPS + 1e-6)
        while self.n < want:
            buf = self.proc.stdout.read(W * H * 3)
            if len(buf) < W * H * 3:
                break          # past the end: hold the last frame
            self.last, self.n = Image.frombytes("RGB", (W, H), buf), self.n + 1
        return self.last


def sound():
    """A soft pulse under the voice, plus a drop on the dip, a knock when the balance lands."""
    sr = 48000
    n = int(DUR * sr)
    out = np.zeros(n, np.float32)
    rng = np.random.default_rng(3)

    def put(t, x, g):
        i = int(t * sr)
        j = min(n, i + len(x))
        if j > i:
            out[i:j] += g * x[:j - i]

    tt = lambda d: np.arange(int(d * sr)) / sr
    k = tt(0.28)
    kick = np.sin(2 * np.pi * (48 * k + 3.2 * (1 - np.exp(-k * 30)))) * np.exp(-k * 14)
    h = tt(0.05)
    hat = np.diff(rng.standard_normal(len(h) + 1)) * np.exp(-h * 90)
    beat = 60 / 92
    quiet = [(R.warp(a), R.warp(b)) for a, b in ((5.9, 6.63), (12.2, 13.3), (75.7, 77.0))]       # silence for the questions
    for i in range(int(DUR / (beat / 2))):
        t = i * beat / 2
        if any(a <= t < b for a, b in quiet):
            continue
        if i % 2 == 0:
            put(t, kick, 0.16 if i % 4 == 0 else 0.09)
        else:
            put(t, hat, 0.018)
    d = tt(0.22)
    drop = np.sin(2 * np.pi * (380 * d + 1500 * d * d)) * np.exp(-d * 18)
    for t in (0.47, R.warp(13.86)):
        put(t, drop, 0.2)
    kk = tt(0.5)
    knock = (np.sin(2 * np.pi * 95 * kk) + 0.4 * np.sin(2 * np.pi * 231 * kk)) * np.exp(-kk * 11)
    put(R.warp(76.57 + 25 / 30), knock, 0.5)
    for t in (15.2, 15.35, 15.5, 15.65):                     # the digits climbing
        b = tt(0.05)
        put(R.warp(t), np.sin(2 * np.pi * 1250 * b) * np.exp(-b * 60), 0.12)
    sf.write(B / "bed.wav", out, sr)
    return B / "bed.wav"


def main():
    bed = sound()
    base, final = B / "full_base.mp4", B / "beaker-scale_full.mp4"
    enc = subprocess.Popen([ffmpeg(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                            "-i", "-", "-i", str(V / "sound/audition/Puck/take.wav"), "-i", str(bed), "-filter_complex",
                            "[1:a]aresample=48000,pan=mono|c0=c0[v];[v][2:a]amix=inputs=2:duration=first:normalize=0,"
                            "apad,loudnorm=I=-14:TP=-1.5:LRA=11,volume=1.8dB,alimiter=limit=0.84:level=disabled,aresample=48000[a]",
                            "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p",
                            "-c:a", "aac", "-b:a", "224k", "-t", str(DUR), str(base)], stdin=subprocess.PIPE)
    i, cur, prev = 0, Source(*PLAN[0][1]), None
    for f in range(int(DUR * FPS)):
        t = f / FPS
        while i + 1 < len(PLAN) and t >= PLAN[i + 1][0] - 1e-6:
            prev = (cur, i)
            i += 1
            cur = Source(*PLAN[i][1])
        end = PLAN[i + 1][0] if i + 1 < len(PLAN) else DUR
        img = cur.frame(t - PLAN[i][0], end - PLAN[i][0])
        age = t - PLAN[i][0]
        if prev and age < FADE:
            s, j = prev
            old = s.frame(t - PLAN[j][0], PLAN[j + 1][0] - PLAN[j][0])
            img = Image.blend(old, img, age / FADE)
        enc.stdin.write(img.tobytes())
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("encode failed")
    words = json.loads((HERE / "beat_timings.json").read_text())
    beats = []
    for b in words:
        ws, last = [], b["start"]
        for w, a, e in b["words"]:
            a = last if a is None else a
            e = a + 0.2 if e is None else e
            ws.append([w, a, e]); last = e
        beats.append({"beat": b["beat"], "words": ws})
    overlay(base, final, beats, LOOK, settings(V).get("keywords", []), FPS)
    lines = []
    for b in beats:
        lines += [(c[0].start, c[-1].end, " ".join(w.text for w in c)) for c in
                  chunks([N(text=w, start=a, end=e) for w, a, e in b["words"]], LOOK.captions)]
    f = lambda t: "%02d:%02d:%02d,%03d" % (t // 3600, t // 60 % 60, t % 60, round(t * 1000) % 1000)
    D = V / "deliver"
    (D / "captions.srt").write_text("".join(f"{k}\n{f(a)} --> {f(e)}\n{s}\n\n" for k, (a, e, s) in enumerate(lines, 1)))
    run = lambda *a: subprocess.run([ffmpeg(), "-v", "error", "-y", *map(str, a)], check=True)
    run("-i", final, "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy",
        "-movflags", "+faststart", D / "youtube.mp4")
    (D / "instagram.mp4").write_bytes((D / "youtube.mp4").read_bytes())
    run("-i", D / "youtube.mp4", "-i", V / "sound/audition/Puck/take.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af",
        "apad,loudnorm=I=-14:TP=-1.5", "-ar", "48000", "-c:a", "aac", "-b:a", "224k", "-t", DUR, "-movflags", "+faststart",
        D / "youtube_voice_only.mp4")
    print("done", final, [p[1][0].name for p in PLAN])


main()
