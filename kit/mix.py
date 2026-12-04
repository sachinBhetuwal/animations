"""Music bed + master.

    vid mix <slug> <profile>

1. voice+SFX stem = the stitched render's audio (scenes render voice and SFX only);
2. speech intervals from the real word timings (build/beats/*.json, offset by scene start);
3. music: looped/trimmed to length, levelled to sit `bed_db` under the voice in pauses, ducked
   a further `duck_db` while anyone speaks (attack/release ramps), lifted at `lift` beats;
4. master: ffmpeg loudnorm, two passes (measure, then linear normalise) to -14 LUFS / -1 dBTP,
   verified with pyloudnorm (integrated) and ffmpeg ebur128 (true peak);
5. mux: video stream copied, AAC 320 kbps 48 kHz stereo.
Settings live in project.toml [mix].
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import numpy as np

from kit import ROOT, ffmpeg
from kit import audio as A

RATE = A.RATE


def duration(mp4: Path) -> float:
    err = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(mp4)], capture_output=True, text=True).stderr
    h, mi, s = re.search(r"Duration: (\d+):(\d+):([\d.]+)", err).groups()
    return int(h) * 3600 + int(mi) * 60 + float(s)


def decode_stereo(path: Path) -> np.ndarray:
    out = subprocess.run([ffmpeg(), "-v", "error", "-i", str(path), "-ac", "2", "-ar", str(RATE), "-f", "f32le", "pipe:1"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).reshape(-1, 2).copy()


def timeline(vdir: Path, profile: str) -> tuple[list[dict], float]:
    """All beats with global times, and the total length, from the scene clips + beat logs."""
    from kit.build import scene_class, scene_files

    out, t0 = [], 0.0
    for f in scene_files(vdir):
        mp4 = vdir / "build" / profile / f"{f.stem}.mp4"
        log = json.loads((vdir / "build" / "beats" / f"{scene_class(f)}.json").read_text())
        for b in log:
            out.append({**b, "start": b["start"] + t0, "end": b["end"] + t0, "scene": f.stem,
                        "words": [[w, a + t0, e + t0] for w, a, e in b["words"]]})
        t0 += duration(mp4)
    return out, t0


def speech_mask(beats, n: int, merge: float = 0.35) -> np.ndarray:
    spans = sorted((w[1], w[2]) for b in beats for w in b["words"])
    merged = []
    for a, e in spans:
        if merged and a - merged[-1][1] < merge:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([a, e])
    mask = np.zeros(n, np.float32)
    for a, e in merged:
        mask[int(a * RATE): int(e * RATE)] = 1
    return mask, merged


def ramp(mask: np.ndarray, attack: float, release: float) -> np.ndarray:
    """0..1 envelope that rises `attack` s *before* speech and falls over `release` s after."""
    k = int(attack * RATE)
    pre = mask.copy()
    if k:
        pre[:-k] = np.maximum(pre[:-k], mask[k:])  # speech k samples ahead counts now: dip early
    # smooth: one-pole up (attack/3, so it is down when the word starts) / down (release)
    attack = attack / 3
    hop = 480
    m = pre[::hop]
    out = np.zeros_like(m)
    up, dn = np.exp(-hop / (attack * RATE)), np.exp(-hop / (release * RATE))
    v = 0.0
    for i, x in enumerate(m):
        k = up if x > v else dn
        v = k * v + (1 - k) * x
        out[i] = v
    return np.interp(np.arange(len(mask)) / hop, np.arange(len(out)), out).astype(np.float32)


def lufs(x: np.ndarray) -> float:
    import pyloudnorm as pyln

    return float(pyln.Meter(RATE).integrated_loudness(x.astype(np.float64)))


def loudnorm(src: Path, dst: Path, i=-14.0, tp=-1.0, lra=11.0) -> dict:
    f1 = f"loudnorm=I={i}:TP={tp}:LRA={lra}:print_format=json"
    err = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(src), "-af", f1, "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    meas = json.loads(err[err.rindex("{"): err.rindex("}") + 1])
    f2 = (f"loudnorm=I={i}:TP={tp}:LRA={lra}:measured_I={meas['input_i']}:measured_TP={meas['input_tp']}"
          f":measured_LRA={meas['input_lra']}:measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}"
          f":linear=true:print_format=json")
    err = subprocess.run([ffmpeg(), "-hide_banner", "-y", "-i", str(src), "-af", f2, "-ar", str(RATE), "-c:a", "pcm_f32le",
                          str(dst)], capture_output=True, text=True).stderr
    second = json.loads(err[err.rindex("{"): err.rindex("}") + 1])
    return {"pass1": meas, "pass2": second}


def true_peak(path: Path) -> tuple[float, float]:
    err = subprocess.run([ffmpeg(), "-hide_banner", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", err)[-1])
    p = float(re.findall(r"Peak:\s+(-?[\d.inf]+) dBFS", err)[-1])
    return i, p


def _norm(w: str) -> str:
    return re.sub(r"[^\w']", "", w.lower())


def cue_time(beats, cue) -> float:
    """Global time of a cue: beat start, or the start (or end, `edge = "end"`) of the first word
    matching `word` (regex on the lower-cased word, punctuation stripped), plus `offset`."""
    b = next(x for x in beats if x["beat"] == cue["beat"])
    t = b["start"]
    if "word" in cue:
        hits = [w for w in b["words"] if re.search(cue["word"], _norm(w[0]))]
        if not hits:
            raise ValueError(f"cue {cue}: no word matches in {cue['beat']}")
        w = hits[cue.get("nth", 0)]
        t = w[2] if cue.get("edge") == "end" else w[1]
    return t + cue.get("offset", 0.0)


def cue_track(vdir: Path, cfg: dict, beats, n: int, voice: np.ndarray, mask: np.ndarray) -> np.ndarray:
    """Sampled SFX from `[mix] sfx_cues` (a TOML file of [[cue]] tables: beat, word?, nth?, edge?,
    offset?, file (under assets/sfx), gain (dB vs the voice's speech RMS), rate? (speed/pitch),
    reverse?, from? / dur? (trim, seconds after rate/reverse), fade_in? / fade_out? (s),
    align? ("start" = the sample starts at the cue time; "peak" = its loudest 10 ms land there, for
    reverse swells and whoosh-into-boom hits), lowpass? / highpass? (Hz, to keep it off the voice band)).
    Each sample is scaled so its RMS over its loud part equals the voice's, then by gain."""
    out = np.zeros((n, 2), np.float32)
    path = cfg.get("sfx_cues")
    if not path:
        return out
    cues = tomllib.loads((vdir / path).read_text(encoding="utf-8-sig")).get("cue", [])
    sp = voice[mask > 0] if mask.any() else voice
    v_rms = float(np.sqrt(np.mean(sp ** 2)) + 1e-9)
    cache = {}
    for c in cues:
        key = tuple(c.get(k) for k in ("file", "rate", "reverse", "from", "dur", "fade_in", "fade_out", "lowpass", "highpass"))
        if key not in cache:
            x = decode_stereo(vdir / "assets" / "sfx" / c["file"])
            r = c.get("rate", 1.0)
            if r != 1.0:
                idx = np.arange(0, len(x) - 1, r)
                x = np.stack([np.interp(idx, np.arange(len(x)), x[:, k]) for k in range(2)], 1).astype(np.float32)
            if c.get("reverse"):
                x = x[::-1].copy()
            if "from" in c or "dur" in c:
                a = int(c.get("from", 0.0) * RATE)
                x = x[a: a + int(c["dur"] * RATE)] if "dur" in c else x[a:]
                x = x.copy()
            if c.get("lowpass") or c.get("highpass"):
                from scipy.signal import butter, sosfiltfilt
                if c.get("lowpass"):
                    x = sosfiltfilt(butter(4, c["lowpass"], "low", fs=RATE, output="sos"), x, axis=0).astype(np.float32)
                if c.get("highpass"):
                    x = sosfiltfilt(butter(4, c["highpass"], "high", fs=RATE, output="sos"), x, axis=0).astype(np.float32)
            x = _fade(x, c.get("fade_in", 0.0), c.get("fade_out", 0.03 if ("from" in c or "dur" in c) else 0.0))
            env = np.abs(x).max(1)
            loud = x[env > 0.1 * env.max()] if env.max() > 0 else x
            x = x / (np.sqrt(np.mean(loud ** 2)) + 1e-9) * v_rms
            w = int(0.01 * RATE)
            e = np.convolve(np.abs(x).max(1), np.ones(w) / w, "same")
            cache[key] = (x, int(np.argmax(e)))
        x, pk = cache[key]
        x = x * A.db(c.get("gain", -12.0))
        i0 = int(cue_time(beats, c) * RATE) - (pk if c.get("align") == "peak" else 0)
        if i0 >= n:
            continue
        if i0 < 0:
            x, i0 = x[-i0:], 0
        k = min(len(x), n - i0)
        out[i0: i0 + k] += x[:k]
    return out


# ── music automation (`[mix] music_automation` = a TOML file; see videos\perlin-minecraft\sound) ──
def _fade(x: np.ndarray, fi: float, fo: float) -> np.ndarray:
    a, b = min(int(fi * RATE), len(x)), min(int(fo * RATE), len(x))
    if a > 0:
        x[:a] *= np.linspace(0, 1, a)[:, None]
    if b > 0:
        x[len(x) - b:] *= np.linspace(1, 0, b)[:, None]
    return x


def _load(vdir: Path, src: str, cache: dict) -> np.ndarray:
    if src not in cache:
        cache[src] = decode_stereo(vdir / "assets" / src)
    return cache[src]


def _keys(keys, n: int, field: str, default: float) -> np.ndarray:
    """Piecewise curve from [{t, <field>, curve}] keyframes over n samples."""
    if not keys:
        return np.full(n, default, np.float32)
    keys = sorted(keys, key=lambda k: k["t"])
    out = np.full(n, keys[0][field], np.float32)
    for k0, k1 in zip(keys, keys[1:]):
        a, b = int(k0["t"] * RATE), int(k1["t"] * RATE)
        a, b = max(a, 0), min(b, n)
        if b <= a:
            continue
        s = np.linspace(0, 1, b - a, endpoint=False)
        c = k1.get("curve", "linear")  # a key's curve = how we arrive at it ("hold": step at its t)
        if c == "hold":
            s = np.zeros_like(s)
        elif c == "exp":
            s = s ** 2
        out[a:b] = k0[field] + (k1[field] - k0[field]) * s
    out[int(keys[-1]["t"] * RATE):] = keys[-1][field]
    return out


def _lowpass(x: np.ndarray, hz: np.ndarray, block: int = 480) -> np.ndarray:
    """Time-varying 2-pole (two cascaded one-pole) low-pass; hz per sample (>= 18 kHz = bypass)."""
    if hz.min() >= 18000:
        return x
    from scipy.signal import lfilter

    y = np.empty_like(x)
    z1 = np.zeros((1, 2))
    z2 = np.zeros((1, 2))
    for i in range(0, len(x), block):
        seg = x[i: i + block].astype(np.float64)
        a = 1 - np.exp(-2 * np.pi * min(float(hz[i]), 23000.0) / RATE)
        b_, a_ = [a], [1, -(1 - a)]
        s1, z1 = lfilter(b_, a_, seg, axis=0, zi=z1)
        s2, z2 = lfilter(b_, a_, s1, axis=0, zi=z2)
        y[i: i + block] = s2
    return y.astype(np.float32)


def automation(vdir: Path, spec_path: str, n: int):
    """Returns (music_raw (n,2), gain_db (n,), lp_hz (n,), stingers (n,2) raw, silence gate (n,))."""
    spec = tomllib.loads((vdir / spec_path).read_text(encoding="utf-8-sig"))
    cache = {}
    bus = np.zeros((n, 2), np.float32)
    for s in spec.get("seg", []):
        x = _load(vdir, s["src"], cache)
        a = int(s.get("from", 0.0) * RATE)
        d = int(s.get("dur", (len(x) - a) / RATE) * RATE)
        seg = x[a: a + d].copy()
        if len(seg) < d:  # loop the source to fill
            seg = np.concatenate([x[a:]] + [x] * (d // max(len(x), 1) + 1))[:d].copy()
        seg = _fade(seg, s.get("fade_in", 0.02), s.get("fade_out", 0.02)) * A.db(s.get("gain", 0.0))
        i0 = int(s["at"] * RATE)
        if i0 >= n:
            continue
        k = min(len(seg), n - i0)
        bus[i0: i0 + k] += seg[:k]
    gain = _keys(spec.get("auto", []), n, "db", 0.0)
    lp = _keys(spec.get("lp", []), n, "hz", 20000.0)
    st = np.zeros((n, 2), np.float32)
    for s in spec.get("stinger", []):
        x = _load(vdir, s["src"], cache)
        r = s.get("rate", 1.0)
        if r != 1.0:
            idx = np.arange(0, len(x) - 1, r)
            x = np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in range(2)], 1).astype(np.float32)
        x = x * A.db(s.get("gain", 0.0))
        i0 = int(s["at"] * RATE)
        if i0 >= n:
            continue
        k = min(len(x), n - i0)
        st[i0: i0 + k] += x[:k]
    gate = np.ones(n, np.float32)
    f = int(0.03 * RATE)
    for w in spec.get("silence", []):
        a, b = int(w["t0"] * RATE), int(w["t1"] * RATE)
        gate[a:b] = 0
        gate[max(a - f, 0):a] = np.minimum(gate[max(a - f, 0):a], np.linspace(1, 0, a - max(a - f, 0)))
        gate[b:b + f] = np.minimum(gate[b:b + f], np.linspace(0, 1, len(gate[b:b + f])))
    return bus, gain, lp, st, gate


def mix(slug: str, profile: str = "draft") -> dict:
    vdir = ROOT / "videos" / slug
    cfg = tomllib.loads((vdir / "project.toml").read_text(encoding="utf-8-sig")).get("mix", {})
    bdir = vdir / "build" / profile
    out = vdir / "build" / "mix"
    out.mkdir(parents=True, exist_ok=True)
    stitched = bdir / "stitched.mp4"
    # opt-in (not for a stitched file whose voice was replaced afterwards)
    voice = decode_stereo(stitched)
    n = len(voice)
    beats, total = timeline(vdir, profile)
    mask, spans = speech_mask(beats, n)
    if cfg.get("loop"):  # opt-in: the video loops, so the duck envelope wraps across the seam
        k = min(int(2.0 * RATE), n)
        wrapped = np.concatenate([mask[-k:], mask, mask[:k]])
        duck = ramp(wrapped, cfg.get("attack", 0.25), cfg.get("release", 0.6))[k: k + n]
    else:
        duck = ramp(mask, cfg.get("attack", 0.25), cfg.get("release", 0.6))

    auto = None
    if cfg.get("music_automation"):
        music, a_gain, a_lp, stingers, gate = automation(vdir, cfg["music_automation"], n)
        auto = True
    else:
        music = decode_stereo(vdir / cfg["music"])
        start = int(cfg.get("music_start", 0.0) * RATE)
        music = music[start:]
        if len(music) < n:
            music = np.concatenate([music] * (n // len(music) + 1))
        music = music[:n].copy()
    # level: music sits bed_db under the voice (measured on the speech-only voice stem)
    v_l = lufs(voice[mask > 0]) if mask.any() else lufs(voice)
    nz = np.abs(music).max(1) > 1e-4
    m_l = lufs(music[nz]) if nz.sum() > RATE else lufs(music)
    bed = A.db(v_l - cfg.get("bed_db", 12.0) - m_l)
    music *= bed
    if auto:
        music = _lowpass(music, a_lp)
        music *= (10 ** (a_gain / 20))[:, None]
        stingers *= bed
    gain_db = -cfg.get("duck_db", 12.0) * duck
    for name in cfg.get("lift", []):  # payoff lift: +lift_db over that beat (outside speech)
        b = next(x for x in beats if x["beat"] == name)
        a0, a1 = int((b["start"] - 0.3) * RATE), int((b["end"] + 1.2) * RATE)
        w = np.zeros(n, np.float32)
        w[max(a0, 0): min(a1, n)] = 1
        gain_db += cfg.get("lift_db", 4.0) * ramp(w, 0.5, 1.0) * (1 - 0.5 * duck)
    music *= (10 ** (gain_db / 20))[:, None]
    fi, fo = int(cfg.get("fade_in", 0.3) * RATE), int(cfg.get("fade_out", 1.5) * RATE)
    music[:fi] *= np.linspace(0, 1, fi)[:, None]
    if fo > 0:  # fade_out = 0 (a looping stem) used to fail here; any fo > 0 behaves as before
        music[-fo:] *= np.linspace(1, 0, fo)[:, None]
    sfx = cue_track(vdir, cfg, beats, n, voice, mask)
    if auto:  # stingers ride over the duck; silence windows stop everything but the voice
        music = (music + stingers) * gate[:, None]
        sfx = sfx * gate[:, None]
    pre = voice + music + sfx
    pk = np.abs(pre).max()
    if pk > 0.98:
        pre *= 0.98 / pk
    import soundfile as sf

    sf.write(out / f"premaster_{profile}.wav", pre, RATE, subtype="FLOAT")
    sf.write(out / f"music_{profile}.wav", music, RATE, subtype="FLOAT")
    # pre-limit so loudnorm can stay linear: after the +gain to -14 LUFS, peaks must land
    # under -1 dBTP; limit to (-1.6 dB - gain) with a short, transparent limiter (4x oversampled)
    gain = -14.0 - lufs(pre)
    lim = 10 ** ((-1.6 - gain) / 20)
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(out / f"premaster_{profile}.wav"), "-af",
                    f"aresample=192000,alimiter=limit={min(lim, 1.0):.4f}:attack=3:release=60:level=disabled,aresample={RATE}",
                    "-c:a", "pcm_f32le", str(out / f"limited_{profile}.wav")], check=True)
    ln = loudnorm(out / f"limited_{profile}.wav", out / f"master_{profile}.wav")
    i, p = true_peak(out / f"master_{profile}.wav")
    final = bdir / "mixed.mp4"
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(stitched), "-i", str(out / f"master_{profile}.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
                    "-ac", "2", str(final)], check=True)  # no -shortest: it drops the last frames
    # music-to-voice ratio while speaking (dB): music loudness under speech vs voice
    under = lufs(music[mask > 0]) - v_l if mask.any() else None
    rep = {"integrated_lufs": i, "true_peak_dbtp": p, "voice_lufs_stem": round(v_l, 1),
           "music_under_speech_db": round(under, 1) if under is not None else None,
           "loudnorm_linear": ln["pass2"].get("normalization_type"), "duration": round(total, 2), "out": str(final)}
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(out / f"master_{profile}.wav"), "-c:a", "aac",
                    "-b:a", "256k", str(out / f"audio_{profile}.m4a")], check=True)  # audio-only preview
    if sfx.any():
        sf.write(out / f"sfx_{profile}.wav", sfx, RATE, subtype="FLOAT")
    (out / f"report_{profile}.json").write_text(json.dumps(rep, indent=1))
    (out / f"timeline_{profile}.json").write_text(json.dumps(beats, indent=1))
    return rep


if __name__ == "__main__":
    print(json.dumps(mix(*sys.argv[1:3]), indent=1))
