r"""Sound you can look at: audiograms of a mix, and 'sound cards' of single files.

    .venv\Scripts\python.exe -m kit.audiogram mix <slug> [profile]          -> qa\audio\S0N_audiogram.png
    .venv\Scripts\python.exe -m kit.audiogram card <out.png> <file> [file …] -> one card per file

A mix audiogram (one PNG per scene section, the video's own timeline):
  1. frames from build\<profile>\mixed.mp4, one per second
  2. words (beat boundaries labelled), as the voice says them
  3. log-frequency spectrogram of the master (30 Hz – 16 kHz)
  4. level lanes, RMS dBFS over 50 ms: voice (white), music (orange), sfx (cyan), master (grey)
  5. events: SFX cues (file + gain), stingers (red), music section cuts (yellow), dead silences
     (red shading over every lane), low-pass regions (blue shading)

A sound card: spectrogram + envelope of one file, with duration, attack (time to peak), tail
(peak → -30 dB), spectral centroid, sub-bass share (< 120 Hz) and a plain-words character.
Made so a subagent (or a person with the sound off) can judge sound by eye.
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import signal

from kit import mix as MX

ROOT = Path(__file__).resolve().parents[1]
SR = 24000
LUT = np.array([[0, 0, 4], [40, 11, 84], [101, 21, 110], [159, 42, 99], [212, 72, 66], [245, 125, 21], [250, 193, 39],
                [252, 255, 164]], float)  # inferno-like


def font(sz):
    for f in ("segoeui.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(f, sz)
        except OSError:
            pass
    return ImageFont.load_default()


F12, F14, F18 = font(12), font(14), font(18)


def load(path, sr=SR) -> np.ndarray:
    raw = subprocess.run([MX.ffmpeg(), "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def colorize(v):  # v in [0,1]
    x = np.clip(v, 0, 1) * (len(LUT) - 1)
    i = np.minimum(x.astype(int), len(LUT) - 2)
    f = (x - i)[..., None]
    return (LUT[i] * (1 - f) + LUT[i + 1] * f).astype(np.uint8)


def spectrogram(x, w, h, fmin=30.0, fmax=16000.0, floor=-90.0):
    f, t, Z = signal.stft(x, SR, nperseg=2048, noverlap=2048 - 240)
    P = 20 * np.log10(np.abs(Z) + 1e-9)
    rows = np.geomspace(fmin, fmax, h)[::-1]
    idx = np.clip(np.searchsorted(f, rows), 0, len(f) - 1)
    P = P[idx]
    cols = np.linspace(0, P.shape[1] - 1, w).astype(int)
    P = P[:, cols]
    top = np.percentile(P, 99.5)
    return Image.fromarray(colorize((P - floor) / (top - floor)))


def rms_db(x, sr=SR, win=0.05):
    n = int(win * sr)
    k = len(x) // n
    r = np.sqrt(np.mean(x[: k * n].reshape(k, n) ** 2, 1)) + 1e-9
    return 20 * np.log10(r)


def freq_y(hz, h, fmin=30.0, fmax=16000.0):
    return h - h * (np.log(hz / fmin) / np.log(fmax / fmin))


# ── mix audiogram ────────────────────────────────────────────────────────────────────────────
def frames(video, t0, t1, height):
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([MX.ffmpeg(), "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{t1 - t0:.3f}", "-i", str(video), "-vf",
                        f"fps=1,scale=-2:{height}", str(Path(d) / "f%03d.png")], check=True)
        return [Image.open(p).copy() for p in sorted(Path(d).glob("f*.png"))]


def mix_audiogram(slug, profile="draft"):
    vd = ROOT / "videos" / slug
    cfg = tomllib.loads((vd / "project.toml").read_text(encoding="utf-8-sig")).get("mix", {})
    beats, total = MX.timeline(vd, profile)
    md = vd / "build" / "mix"
    stems = {"master": load(md / f"master_{profile}.wav"), "voice": load(vd / "build" / profile / "stitched.mp4"),
             "music": load(md / f"music_{profile}.wav"), "sfx": load(md / f"sfx_{profile}.wav")}
    video = vd / "build" / profile / "mixed.mp4"
    cues = []
    if cfg.get("sfx_cues"):
        for c in tomllib.loads((vd / cfg["sfx_cues"]).read_text(encoding="utf-8-sig")).get("cue", []):
            cues.append((MX.cue_time(beats, c), Path(c["file"]).stem, c.get("gain", 0.0)))
    auto = tomllib.loads((vd / cfg["music_automation"]).read_text(encoding="utf-8-sig")) if cfg.get("music_automation") else {}
    stingers = [(s["at"], Path(s["src"]).stem) for s in auto.get("stinger", [])]
    segs = [(s["at"], Path(s["src"]).stem, s.get("from", 0.0)) for s in auto.get("seg", [])]
    sils = [(s["t0"], s["t1"]) for s in auto.get("silence", [])]
    lps, lp = [], auto.get("lp", [])
    for a, b in zip(lp, lp[1:]):
        if min(a["hz"], b["hz"]) < 15000:
            lps.append((a["t"], b["t"]))
    out = vd / "qa" / "audio"
    out.mkdir(parents=True, exist_ok=True)
    sections = {}
    for b in beats:
        sections.setdefault(b["beat"][:3], []).append(b)
    paths = []
    for sec, bs in sections.items():
        t0, t1 = max(bs[0]["start"] - 0.4, 0), min(bs[-1]["end"] + 0.6, total)
        paths.append(render_section(out / f"S{sec[1:]}_audiogram.png", f"S{sec[1:]}  {t0:.2f}–{t1:.2f} s", t0, t1, bs,
                                    stems, video, cues, stingers, segs, sils, lps))
    return paths


def render_section(path, title, t0, t1, bs, stems, video, cues, stingers, segs, sils, lps):
    L, W = 70, 1900  # left gutter, plot width
    pps = W / (t1 - t0)
    X = lambda t: L + (t - t0) * pps  # noqa: E731
    th = 150
    fr = frames(video, t0, t1, th)
    H_SP, H_LV, H_EV, H_WD = 300, 230, 150, 70
    y_fr, y_wd = 30, 30 + th + 8
    y_sp = y_wd + H_WD
    y_lv = y_sp + H_SP + 8
    y_ev = y_lv + H_LV + 8
    img = Image.new("RGB", (L + W + 20, y_ev + H_EV + 30), (18, 18, 22))
    d = ImageDraw.Draw(img, "RGBA")
    d.text((10, 6), title + "   (frames 1/s · words · spectrogram · levels · events)", fill=(230, 230, 230), font=F18)
    for i, f in enumerate(fr):
        x = int(X(t0 + i))
        if x + 4 < L + W:
            img.paste(f.crop((0, 0, min(f.width, L + W - x), f.height)), (x, y_fr))
    # words + beats
    for b in bs:
        d.line([(X(b["start"]), y_wd), (X(b["start"]), y_ev + H_EV)], fill=(255, 255, 255, 60), width=1)
        d.text((X(b["start"]) + 3, y_wd), b["beat"], fill=(255, 220, 120), font=F14)
        for k, w in enumerate(b["words"]):
            d.text((X(w[1]), y_wd + 20 + 22 * (k % 2)), w[0], fill=(235, 235, 235), font=F14)
    a, b_ = int(t0 * SR), int(t1 * SR)
    sp = spectrogram(stems["master"][a:b_], W, H_SP)
    img.paste(sp, (L, y_sp))
    for hz in (50, 100, 250, 500, 1000, 2000, 4000, 8000):
        y = y_sp + freq_y(hz, H_SP)
        d.line([(L - 6, y), (L, y)], fill=(200, 200, 200))
        d.text((6, y - 7), f"{hz if hz < 1000 else str(hz // 1000) + 'k'} Hz", fill=(200, 200, 200), font=F12)
    # levels
    d.rectangle([L, y_lv, L + W, y_lv + H_LV], fill=(28, 28, 34))
    lo, hi = -60.0, 0.0
    Y = lambda db: y_lv + H_LV * (hi - np.clip(db, lo, hi)) / (hi - lo)  # noqa: E731
    for db in (-12, -24, -36, -48):
        d.line([(L, Y(db)), (L + W, Y(db))], fill=(255, 255, 255, 35))
        d.text((10, Y(db) - 7), f"{db} dB", fill=(170, 170, 170), font=F12)
    cols = {"master": (150, 150, 150), "music": (255, 150, 40), "sfx": (60, 220, 255), "voice": (255, 255, 255)}
    for name in ("master", "music", "sfx", "voice"):
        r = rms_db(stems[name][a:b_])
        xs = L + np.arange(len(r)) * 0.05 * pps
        d.line(list(zip(xs, Y(r))), fill=cols[name], width=2 if name != "master" else 1)
    for i, name in enumerate(("voice", "music", "sfx", "master")):
        d.text((L + 8 + 80 * i, y_lv + 4), name, fill=cols[name], font=F14)
    # events
    d.rectangle([L, y_ev, L + W, y_ev + H_EV], fill=(26, 26, 30))
    for s0, s1 in lps:
        if s1 > t0 and s0 < t1:
            d.rectangle([X(max(s0, t0)), y_sp, X(min(s1, t1)), y_ev + H_EV], fill=(60, 120, 255, 45))
            d.text((X(max(s0, t0)) + 3, y_ev + H_EV - 18), "low-pass", fill=(120, 170, 255), font=F12)
    for s0, s1 in sils:
        if s1 > t0 and s0 < t1:
            d.rectangle([X(max(s0, t0)), y_sp, X(min(s1, t1)), y_ev + H_EV], fill=(255, 40, 40, 55))
            d.text((X(max(s0, t0)) + 2, y_ev + 2), "SILENCE", fill=(255, 110, 110), font=F12)
    for t, name, frm in segs:
        if t0 <= t <= t1:
            d.line([(X(t), y_sp), (X(t), y_ev + H_EV)], fill=(255, 230, 60), width=2)
            d.text((X(t) + 3, y_ev + 18), f"music → {name} @{frm:.0f}s", fill=(255, 230, 60), font=F12)
    for t, name in stingers:
        if t0 <= t <= t1:
            d.polygon([(X(t), y_ev + 40), (X(t) - 6, y_ev + 52), (X(t) + 6, y_ev + 52)], fill=(255, 70, 70))
            d.text((X(t) - 10, y_ev + 54), name.replace("impact_", "imp ").replace("riser_", "rise "), fill=(255, 120, 120), font=F12)
    k = 0
    for t, name, g in sorted(cues):
        if t0 <= t <= t1:
            d.line([(X(t), y_ev + 72), (X(t), y_ev + 84)], fill=(60, 220, 255), width=2)
            d.text((X(t) + 2, y_ev + 86 + 16 * (k % 3)), f"{name} {g:+.0f}", fill=(120, 230, 255), font=F12)
            k += 1
    # time axis
    for s in range(int(np.ceil(t0)), int(t1) + 1):
        d.line([(X(s), y_ev + H_EV), (X(s), y_ev + H_EV + 5)], fill=(200, 200, 200))
        d.text((X(s) - 8, y_ev + H_EV + 7), f"{s}s", fill=(200, 200, 200), font=F12)
    img.save(path)
    return path


# ── sound cards ──────────────────────────────────────────────────────────────────────────────
def describe(x):
    env = rms_db(x, win=0.01)
    pk = int(np.argmax(env))
    peak = env[pk]
    dur = len(x) / SR
    attack = pk * 0.01
    after = np.where(env[pk:] < peak - 30)[0]
    tail = (after[0] if len(after) else len(env) - pk) * 0.01
    f, P = signal.welch(x, SR, nperseg=4096)
    cent = float((f * P).sum() / (P.sum() + 1e-12))
    sub = float(P[f < 120].sum() / (P.sum() + 1e-12))
    hi = float(P[f > 4000].sum() / (P.sum() + 1e-12))
    first, last = env[: max(1, len(env) // 5)].mean(), env[-max(1, len(env) // 5):].mean()
    words = []
    words.append("instant hit" if attack < 0.03 else "fast onset" if attack < 0.15 else "slow swell" if attack > 0.6 else "soft onset")
    if attack > 0.6 and attack > 0.6 * dur:
        words.append("RISER (builds to the end)")
    if last < first - 15 and attack < 0.15:
        words.append("decays")
    words.append("deep/sub-heavy" if sub > 0.35 else "bassy" if sub > 0.15 else "bright/airy" if hi > 0.3 else "mid-range")
    words.append("long tail" if tail > 1.5 else "short" if tail < 0.3 else "")
    return dict(dur=dur, attack=attack, tail=tail, cent=cent, sub=sub, hi=hi, peak=peak, words=", ".join(w for w in words if w))


def cards(out, files, per_row=3):
    cw, ch = 620, 300
    rows = (len(files) + per_row - 1) // per_row
    img = Image.new("RGB", (cw * min(per_row, len(files)), ch * rows), (18, 18, 22))
    d = ImageDraw.Draw(img, "RGBA")
    for i, p in enumerate(files):
        p = Path(p)
        x = load(p)
        s = describe(x)
        ox, oy = (i % per_row) * cw, (i // per_row) * ch
        d.text((ox + 8, oy + 4), p.name[:60], fill=(255, 220, 120), font=F14)
        d.text((ox + 8, oy + 22), f"{s['dur']:.2f} s · attack {s['attack']:.2f} s · tail {s['tail']:.2f} s · centroid {s['cent']:.0f} Hz"
               f" · sub {s['sub'] * 100:.0f}% · >4k {s['hi'] * 100:.0f}%", fill=(220, 220, 220), font=F12)
        d.text((ox + 8, oy + 38), s["words"], fill=(120, 230, 255), font=F12)
        sp = spectrogram(x, cw - 60, 150)
        img.paste(sp, (ox + 50, oy + 58))
        for hz in (100, 1000, 8000):
            d.text((ox + 4, oy + 58 + freq_y(hz, 150) - 7), f"{hz if hz < 1000 else str(hz // 1000) + 'k'}", fill=(190, 190, 190), font=F12)
        env = rms_db(x, win=0.01)
        yy = lambda db: oy + 215 + 75 * (0 - np.clip(db, -60, 0)) / 60  # noqa: E731
        xs = ox + 50 + np.arange(len(env)) * (cw - 60) / max(len(env), 1)
        d.rectangle([ox + 50, oy + 215, ox + cw - 10, oy + 290], fill=(28, 28, 34))
        d.line(list(zip(xs, yy(env))), fill=(255, 255, 255), width=2)
        d.text((ox + 4, oy + 215), "0dB", fill=(170, 170, 170), font=F12)
        d.text((ox + 4, oy + 278), "-60", fill=(170, 170, 170), font=F12)
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    return out


if __name__ == "__main__":
    if sys.argv[1] == "mix":
        for p in mix_audiogram(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "draft"):
            print(p)
    elif sys.argv[1] == "card":
        print(cards(sys.argv[2], sys.argv[3:]))
