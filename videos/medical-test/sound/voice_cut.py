"""Cut the approved Puck take (sound/voice_take/take.wav, one Gemini request; 86.5 s)
into per-beat clips + word spans, so scenes and the shot plan follow the real voice.

    PY=~/.local/share/uv/tools/manimgx/bin/python
    PYTHONPATH=. $PY videos/medical-test/sound/voice_cut.py check   # script words == take words
    PYTHONPATH=. $PY videos/medical-test/sound/voice_cut.py cut     # no request: align, cut, store beats

The `cut` step is copied from videos/braess-paradox/sound/voice_design.py. Differences: the take
is read from take.wav (it was trimmed after the request, so it is NOT rebuilt from response.json),
and check() compares the whole script to the words actually sent (sound/voice_audition.py text()).
Writes sound/voice_take/cut_report.json and board/beat_timings.json (absolute times in the take).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys

import numpy as np

from kit import audio as A
from kit import cli, ffmpeg, script
from kit import gemini_voice as G
from kit.narrate import _norm, respell

SLUG = "medical-test"
VD = cli.project(SLUG)[0]
TAKE = VD / "sound" / "voice_take"

# the approved take is kept exactly as heard: script pauses are reported, never inserted
OPEN_PAUSES = False
TEMPO = 1.0
TEMPOS: dict[str, float] = {}


def tighten(x: np.ndarray, tempo: float) -> np.ndarray:
    out = subprocess.run([ffmpeg(), "-v", "error", "-f", "f32le", "-ar", str(A.RATE), "-ac", "1", "-i", "pipe:0",
                          "-af", f"atempo={tempo:.4f}", "-f", "f32le", "pipe:1"],
                         input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).copy()


def limit(x: np.ndarray, over_lufs: float = 15.0) -> np.ndarray:
    """Hold stray peaks to `over_lufs` dB above the beat's loudness, so every beat can be
    levelled to the same [voice] lufs (kit.narrate scales a whole beat down for one peak)."""
    import pyloudnorm as pyln

    loud = pyln.Meter(A.RATE).integrated_loudness(x.astype(float))
    ceiling = min(1.0, 10 ** ((loud + over_lufs) / 20))
    out = subprocess.run([ffmpeg(), "-v", "error", "-f", "f32le", "-ar", str(A.RATE), "-ac", "1", "-i", "pipe:0", "-af",
                          f"aresample=192000,alimiter=limit={ceiling:.4f}:attack=2:release=50:level=disabled:latency=1,"
                          f"aresample={A.RATE}", "-f", "f32le", "pipe:1"],
                         input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).copy()


def voice_and_beats():
    s = script.parse(VD / "script" / "script.md")
    return cli.base_voice(SLUG), s, list(s.beats.values())


def spoken(v, beat) -> list[str]:
    # "%" is punctuation to the kit's lexicon, so say it here
    return [t for w in beat.text.split() for t in respell(w, v.lexicon).replace("%", " percent").split()]


def check() -> None:
    """The words sent in the take's request must be the script's words."""
    v, s, beats = voice_and_beats()
    sys.path.insert(0, str(VD / "sound"))
    import voice_audition
    text = voice_audition.text()
    said = [n for n in (_norm(t) for t in re.sub(r"<[^>]+>", " ", text).split()) if n]
    want = [n for n in (_norm(t) for b in beats for t in spoken(v, b)) if n]
    assert said == want, ([x for x in zip(said, want) if x[0] != x[1]][:5], len(said), len(want))
    print(f"check: {len(want)} words match ({len(beats)} beats)")


def take_audio() -> np.ndarray:
    import soundfile as sf
    x, sr = sf.read(TAKE / "take.wav", dtype="float32")
    assert sr == A.RATE, sr
    return x if x.ndim == 1 else x.mean(axis=1)


# ── cutting the take into beats ──────────────────────────────────────────────────────────


def envelope(x: np.ndarray, hop: int = 240) -> np.ndarray:
    """RMS in dB per 5 ms hop (15 ms window)."""
    w = 3 * hop
    p = np.concatenate([[0.0], np.cumsum(np.pad(x, (hop, w)).astype(float) ** 2)])
    i = np.arange(0, len(x), hop)
    return 10 * np.log10((p[i + w] - p[i]) / w + 1e-12)


def quietest(db: np.ndarray, a: float, b: float) -> float:
    i, j = int(a * 200), max(int(b * 200), int(a * 200) + 1)
    seg = db[i:j]
    return (i + int(np.argmin(seg))) / 200 if len(seg) else a


def silences(db: np.ndarray, floor: float, min_s: float) -> list[tuple[float, float]]:
    out, start = [], None
    for k, quiet in enumerate(np.append(db < floor, False)):
        if quiet and start is None:
            start = k
        elif not quiet and start is not None:
            if (k - start) / 200 >= min_s:
                out.append((start / 200, k / 200))
            start = None
    return out


def cut() -> None:
    check()
    v, _, beats = voice_and_beats()
    x = take_audio()  # the approved, trimmed take.wav (never rebuilt from response.json)
    tokens = [spoken(v, b) for b in beats]
    flat = [t for ts in tokens for t in ts]
    st = G.vosk_align(flat, x)
    heard = G.recognise(x)
    db = envelope(x)
    floor = np.percentile(db, 95) - 42
    quiet = silences(db, floor, 0.12)
    idx, i = [], 0
    for ts in tokens:
        idx.append((i, i + len(ts)))
        i += len(ts)
    first = [next(st[j][0] for j in range(a, b) if st[j]) for a, b in idx]
    last = [next(st[j][1] for j in range(b - 1, a - 1, -1) if st[j]) for a, b in idx]
    # between beats: the middle of the longest real silence around the aligned boundary
    cuts = [0.0]
    for k in range(len(beats) - 1):
        lo, hi = last[k] - 0.35, first[k + 1] + 0.35
        near = [(a, e) for a, e in quiet if e > lo and a < hi]
        if not near:  # fast take: beats run together; cut at the quietest 5 ms between the words
            q = quietest(db, last[k] - 0.05, first[k + 1] + 0.05)
            print(f"  {beats[k].id}|{beats[k + 1].id}: no silence >= 0.12 s, quietest point {q:.2f}")
            cuts.append(q)
            continue
        a, e = max(near, key=lambda s: s[1] - s[0])
        cuts.append((a + e) / 2)
    cuts.append(len(x) / A.RATE)
    G.BEATS.mkdir(parents=True, exist_ok=True)
    report = []
    for k, (b, (a, e)) in enumerate(zip(beats, idx)):
        t0, t1 = cuts[k], cuts[k + 1]
        clip = x[int(t0 * A.RATE):int(t1 * A.RATE)].copy()
        sp = [[min(max(s[0], t0), t1) - t0, min(max(s[1], t0), t1) - t0] if s else None for s in st[a:e]]
        # the first and last words reach to the real onset and decay, so nothing is clipped
        cdb = envelope(clip)
        on = np.flatnonzero(cdb > floor)
        onset, offset = on[0] / 200, min(len(clip) / A.RATE, (on[-1] + 1) / 200)
        real = [j for j, s in enumerate(sp) if s]
        sp[real[0]][0] = max(onset, sp[real[0]][0] - 0.1)  # (a breath before the first word is not the word)
        sp[real[-1]][1] = offset
        tempo = TEMPOS.get(b.id, TEMPO)
        clip = limit(tighten(clip, tempo))
        sp = [[s[0] / tempo, min(s[1] / tempo, len(clip) / A.RATE)] if s else None for s in sp]
        onset, offset = onset / tempo, offset / tempo
        # the script's shortest pauses, opened at the quietest point of that word boundary
        n, plan = 0, []
        for p in b.phrases[:-1]:
            n += p.words
            j = sum(len(respell(w, v.lexicon).split()) for w in b.text.split()[:n])
            plan.append((j, p.pause, b.text.split()[n - 1]))
        notes = []
        for j, need, word in plan:
            left = next((i for i in range(j - 1, -1, -1) if sp[i]), None)
            right = next((i for i in range(j, len(sp)) if sp[i]), None)
            if left is None or right is None:
                continue
            cdb = envelope(clip)
            end, start = sp[left][1], sp[right][0]
            sil = [(s, f) for s, f in silences(cdb, floor, 0.04) if f > end - 0.15 and s < start + 0.15]
            have = max((f - s for s, f in sil), default=0.0)
            if sil:
                s, f = max(sil, key=lambda r: r[1] - r[0])
                at = (s + f) / 2
            else:
                at = quietest(cdb, max(0.0, end - 0.08), start + 0.08)
            add = need - have
            notes.append((word, round(have, 2), need))
            if OPEN_PAUSES and add > 0.03 and need >= 0.15:
                i0, m = int(at * A.RATE), int(add * A.RATE)
                r = int(0.008 * A.RATE)
                head, tail = clip[:i0].copy(), clip[i0:].copy()
                head[-r:] *= np.linspace(1, 0, r)[-len(head[-r:]):]
                tail[:r] *= np.linspace(0, 1, r)[:len(tail[:r])]
                clip = np.concatenate([head, np.zeros(m, np.float32), tail])
                for i, s_ in enumerate(sp):
                    if s_:
                        if i >= j:
                            sp[i] = [s_[0] + add, s_[1] + add]
                        else:
                            sp[i] = [min(s_[0], at), min(s_[1], at)]
                at += add / 2
            # the two words end and start at the silence's real edges (so render adds nothing)
            for s, f in silences(envelope(clip), floor, 0.04):
                if s - 0.01 <= at <= f + 0.01:
                    sp[left] = [min(sp[left][0], s - 0.03), s]
                    sp[right] = [f, max(sp[right][1], f + 0.03)]
        # a word neither starts nor ends inside a silence (guessed spans of unheard words do)
        gaps = silences(envelope(clip), floor, 0.08)
        for s_ in filter(None, sp):
            for a_, b_ in gaps:
                if a_ - 0.02 <= s_[0] < b_ < s_[1]:
                    s_[0] = b_
                if s_[0] < a_ < s_[1] <= b_ + 0.02:
                    s_[1] = a_
        spans = np.array([s if s else [np.nan, np.nan] for s in sp], float)
        # the kit looks a beat up by its own tokens ("99%" is one, "nine%"): join "nine" + "percent"
        mine, kit_spans, j = list(spans), [], 0
        kit_tokens = [t for w in b.text.split() for t in respell(w, v.lexicon).split()]
        for t_ in kit_tokens:
            m_ = 2 if "%" in t_ else 1
            part = np.array(mine[j:j + m_])
            kit_spans.append([np.nanmin(part[:, 0]), np.nanmax(part[:, 1])] if not np.isnan(part).all() else [np.nan, np.nan])
            j += m_
        assert j == len(mine), (b.id, j, len(mine))
        np.savez(G.BEATS / f"{v.beat_key(kit_tokens)}.npz", x=clip.astype(np.float32), spans=np.array(kit_spans))
        words = [[w, round(t0 + s_[0], 2), round(t0 + s_[1], 2)] if s_ else [w, None, None] for w, s_ in zip(tokens[k], sp)]
        report.append({"words": words, "beat": b.id, "from": round(t0, 2), "to": round(t1, 2), "tempo": tempo, "speech": round(offset - onset, 2),
                       "wpm": round(len(tokens[k]) / (offset - onset) * 60), "pauses (word, had, floor)": notes,
                       "unmatched": [flat[j] for j in range(a, e) if st[j] and not any(
                           _norm(flat[j]) == _norm(w) and abs(st[j][0] - s0) < 0.01 for w, s0, _ in heard)]})
    timings = [{"beat": r["beat"], "start": r["from"], "end": r["to"], "dur": round(r["to"] - r["from"], 2), "wpm": r["wpm"],
                "words": r["words"]}
               for r in report]
    (VD / "board").mkdir(exist_ok=True)
    (VD / "board" / "beat_timings.json").write_text(json.dumps(timings, indent=1), encoding="utf-8")
    (TAKE / "cut_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    for r in report:
        print(r["beat"], f"{r['from']:7.2f}-{r['to']:7.2f}  {r['wpm']:3} wpm", r["pauses (word, had, floor)"],
              "| unmatched:", r["unmatched"] or "-")
    print("heard:", " ".join(w for w, _, _ in heard))


if __name__ == "__main__":
    {"check": check, "cut": cut}[sys.argv[1]]()
