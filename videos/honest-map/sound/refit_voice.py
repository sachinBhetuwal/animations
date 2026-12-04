"""Swap the voice in the approved render without re-rendering (2026-11-25: edge -> Gemini).

The scenes were animated to the edge voice's word timings (build/beats/*.json). This lays the
Gemini voice (library/cache/gemini, no API requests) onto that timeline. Each beat is cut only in
real silences (or quiet dips before a cue word); each piece is placed so its cue word (a script
[span] or a boom cue) starts when the old one did, slowed or sped a little to the old length.

    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/honest-map/sound/refit_voice.py
writes build/final/voice_gemini.wav and build/final/stitched.mp4 (the edge one is kept in
build/edge_backup/), then `./vid mix honest-map final` re-mixes as usual.
"""

from __future__ import annotations

import json
import re
import subprocess
import tomllib

import numpy as np
import soundfile as sf

from kit import cli, ffmpeg, script
from kit import audio as A
from kit import mix as M

SLUG = "honest-map"
SLOW, FAST = 0.90, 1.22  # tempo limits
MIN_GAP = 0.05  # silence kept between two pieces
CLEAN_GAP = 0.07  # a recognised gap this long is a cut point
QUIET_DB = -32.0  # ... and so is a dip this far under the beat's peak level, before a cue word


def atempo(x: np.ndarray, tempo: float) -> np.ndarray:
    if abs(tempo - 1) < 0.01:
        return x
    out = subprocess.run([ffmpeg(), "-v", "error", "-f", "f32le", "-ar", str(A.RATE), "-ac", "1", "-i", "pipe:0",
                          "-af", f"atempo={tempo:.4f}", "-f", "f32le", "pipe:1"],
                         input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).copy()


def fade(x: np.ndarray, s: float = 0.006) -> np.ndarray:
    n = min(int(s * A.RATE), len(x) // 2)
    if n:
        r = np.linspace(0, 1, n, dtype=np.float32)
        x[:n] *= r
        x[-n:] *= r[::-1]
    return x


def dip(x: np.ndarray, a: float, b: float) -> tuple[float, float]:
    """(time, level in dB under the beat's loud level) of the quietest 15 ms in [a, b]."""
    w, hop = int(0.015 * A.RATE), int(0.003 * A.RATE)
    ref = np.percentile([np.sqrt(np.mean(x[i:i + w] ** 2)) for i in range(0, len(x) - w, w)], 95)
    i0, i1 = max(0, int(a * A.RATE)), min(len(x) - w, int(b * A.RATE))
    lv = [(np.sqrt(np.mean(x[i:i + w] ** 2)), i) for i in range(i0, max(i1, i0 + 1), hop)]
    v, i = min(lv)
    return (i + w / 2) / A.RATE, 20 * np.log10(v / ref + 1e-9)


def cue_words(vd, s) -> dict[str, set[int]]:
    """Word indices that drive a picture or a boom: first word of each [span], and sfx cues."""
    out = {}
    md = (vd / "script" / "script.md").read_text(encoding="utf-8")
    for block in re.split(r"^### ", md, flags=re.M)[1:]:
        bid = block.split()[0]
        vo = re.search(r"^VO:\s*(.*)$", block, re.M).group(1)
        vo = re.sub(r"(?<!\S)/(\d*\.?\d+)?(?!\S)", " ", vo)
        idx, i = set(), 0
        for tok in vo.split():
            if "[" in tok:
                idx.add(i)
            i += 1
        assert i == len(s.beats[bid].text.split()), (bid, vo)
        out[bid] = idx
    cfg = tomllib.loads((vd / "project.toml").read_text(encoding="utf-8"))["mix"]
    for c in tomllib.loads((vd / cfg["sfx_cues"]).read_text(encoding="utf-8")).get("cue", []):
        words = s.beats[c["beat"]].text.split()
        hits = [i for i, w in enumerate(words) if re.search(c["word"], re.sub(r"[^\w]", "", w), re.I)]
        out[c["beat"]].add(hits[c.get("nth", 0)])
    return out


def main() -> None:
    vd, _ = cli.project(SLUG)
    s = script.parse(vd / "script" / "script.md")
    base = cli.base_voice(SLUG)
    old, total = M.timeline(vd, "final")
    cues = cue_words(vd, s)
    pieces = []
    for ob in old:
        b = s.beats[ob["beat"]]
        x, nw = b.voice(base).render(b.text)
        ow = ob["words"]
        assert len(ow) == len(nw), b.id
        cuts = [(0, max(0.0, nw[0][1] - 0.04))]
        for i in range(1, len(ow)):
            gap = nw[i][1] - nw[i - 1][2]
            t, db = dip(x, nw[i - 1][2] - 0.04, nw[i][1] + 0.04)
            if gap >= CLEAN_GAP or (i in cues[b.id] and db <= QUIET_DB):
                cuts.append((i, t))
        cuts.append((len(ow), min(len(x) / A.RATE, nw[-1][2] + 0.12)))
        for (a, t0), (e, t1) in zip(cuts, cuts[1:]):
            c = next((i for i in range(a, e) if i in cues[b.id]), a)
            hits = [i for i in range(a, e) if i in cues[b.id]]
            if len(hits) > 1:  # two cues in one piece: match the time between them
                tempo = (nw[hits[-1]][1] - nw[hits[0]][1]) / max(ow[hits[-1]][1] - ow[hits[0]][1], 0.05)
            else:
                tempo = (nw[e - 1][2] - nw[a][1]) / max(ow[e - 1][2] - ow[a][1], 0.05)
            # a beat that reads longer than before may not be slowed anywhere
            floor = np.clip((nw[-1][2] - nw[0][1]) / (ow[-1][2] - ow[0][1]), SLOW, FAST)
            tempo = float(np.clip(tempo, floor, FAST))
            # trim the cut silences off both ends, so only MIN_GAP separates pieces when tight
            raw = x[int(t0 * A.RATE):int(t1 * A.RATE)]
            on = np.flatnonzero(np.abs(raw) > A.db(-45))
            h = max(0, on[0] - int(0.025 * A.RATE)) if len(on) else 0
            z = min(len(raw), on[-1] + int(0.06 * A.RATE)) if len(on) else len(raw)
            t0, t1 = t0 + h / A.RATE, t0 + z / A.RATE
            seg = fade(atempo(raw[h:z].astype(np.float32), tempo))
            pieces.append({"beat": b.id, "seg": seg, "tempo": tempo, "cue": c - a,
                           "text": " ".join(w[0] for w in ow[a:e]),
                           "lead": [(nw[i][1] - t0) / tempo for i in range(a, e)],
                           "old": [ow[i][1] for i in range(a, e)],
                           "cue_ids": [i - a for i in range(a, e) if i in cues[b.id]]})
    # wanted start of each piece: its cue word on the old time
    want = [p["old"][p["cue"]] - p["lead"][p["cue"]] for p in pieces]
    dur = [len(p["seg"]) / A.RATE for p in pieces]
    # latest start that still lets everything after it finish in time, then place greedily
    latest = [0.0] * len(pieces)
    limit = total - 0.02
    for k in range(len(pieces) - 1, -1, -1):
        latest[k] = min(want[k], limit - dur[k])
        limit = latest[k] - MIN_GAP
    n = int(total * A.RATE)
    out = np.zeros(n, np.float32)
    report, cursor, errs = [], 0.0, []
    for k, p in enumerate(pieces):
        start = max(latest[k], cursor, 0.0)
        i = int(start * A.RATE)
        seg = p["seg"][:max(0, n - i)]
        out[i:i + len(seg)] += seg
        cursor = start + dur[k] + MIN_GAP
        e = {j: round(start + p["lead"][j] - p["old"][j], 3) for j in p["cue_ids"]}
        words = p["text"].split()
        errs += [(v, p["beat"], words[j]) for j, v in e.items()]
        report.append({"beat": p["beat"], "text": p["text"], "start": round(start, 3),
                       "end": round(start + dur[k], 3), "tempo": round(p["tempo"], 3),
                       "cue_error": {words[j]: v for j, v in e.items()}})
    # match the old stem's loudness so the mix settings still hold
    old_video = vd / "build" / "edge_backup" / "stitched.mp4"
    old_voice = M.decode_stereo(old_video).mean(axis=1)
    out *= 10 ** ((M.lufs(old_voice) - M.lufs(out)) / 20)
    peak = float(np.abs(out).max())
    stitched = vd / "build" / "final" / "stitched.mp4"
    wav = stitched.with_name("voice_gemini.wav")
    sf.write(wav, np.stack([out, out], 1), A.RATE, subtype="FLOAT")
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-i", str(old_video), "-i", str(wav), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "448k", "-ar", str(A.RATE), "-shortest", str(stitched)],
                   check=True)
    stitched.with_name("refit_report.json").write_text(json.dumps(report, indent=1))
    gaps = [(round(b["start"] - a["end"], 2), a["beat"], a["text"][-30:]) for a, b in zip(report, report[1:])]
    t = [r["tempo"] for r in report]
    print(f"{len(report)} pieces; tempo {min(t):.2f}..{max(t):.2f}; peak {peak:.2f}")
    print(f"cue words: {len(errs)}; within 0.15 s: {sum(abs(v) <= .15 for v, *_ in errs)}; "
          f"within 0.35 s: {sum(abs(v) <= .35 for v, *_ in errs)}")
    for v, bid, w in sorted(errs, key=lambda r: -abs(r[0]))[:12]:
        print(f"  {bid} {w:14} {v:+.2f} s")
    print("longest silences:", sorted(gaps, reverse=True)[:8])


if __name__ == "__main__":
    main()
