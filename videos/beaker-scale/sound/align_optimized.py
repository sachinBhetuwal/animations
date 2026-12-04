"""Align Puck_optimized/take.wav to script_optimized.md via Vosk.

Writes videos/beaker-scale/board/beat_timings_optimized.json without touching any OG files.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import soundfile as sf

ROOT = Path(__file__).resolve().parents[3]
VD = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from kit import cli, gemini_voice as G, script  # noqa: E402
from kit.narrate import respell  # noqa: E402


def _interpolate_spans(spans: list[list[float | None]], total_dur: float) -> list[tuple[float, float]]:
    """Fill any None start/end values monotonically between neighboring valid timestamps."""
    n = len(spans)
    # Collect anchor points (index, start, end)
    valid_idx = [i for i, (a, e) in enumerate(spans) if a is not None and e is not None]
    if not valid_idx:
        raise RuntimeError("vosk_align returned no valid word timestamps")

    out: list[list[float]] = [[0.0, 0.0] for _ in range(n)]
    for i in valid_idx:
        out[i] = [float(spans[i][0]), float(spans[i][1])]

    # Leading missing words
    first = valid_idx[0]
    if first > 0:
        t0, t1 = 0.0, max(out[first][0], 0.01 * first)
        step = (t1 - t0) / first
        for i in range(first):
            out[i] = [round(t0 + i * step, 3), round(t0 + (i + 1) * step, 3)]

    # Interior gaps
    for idx_pos in range(len(valid_idx) - 1):
        i0, i1 = valid_idx[idx_pos], valid_idx[idx_pos + 1]
        if i1 - i0 > 1:
            t0 = out[i0][1]
            t1 = max(out[i1][0], t0 + 0.02 * (i1 - i0))
            step = (t1 - t0) / (i1 - i0 - 1)
            for k, i in enumerate(range(i0 + 1, i1)):
                out[i] = [round(t0 + k * step, 3), round(t0 + (k + 1) * step, 3)]

    # Trailing missing words
    last = valid_idx[-1]
    if last < n - 1:
        t0 = out[last][1]
        t1 = min(total_dur, t0 + 0.25 * (n - 1 - last))
        step = max((t1 - t0) / (n - 1 - last), 0.05)
        for k, i in enumerate(range(last + 1, n)):
            out[i] = [round(t0 + k * step, 3), round(t0 + (k + 1) * step, 3)]

    # Enforce monotonic non-decreasing starts/ends
    prev_end = 0.0
    res: list[tuple[float, float]] = []
    for a, e in out:
        a = max(round(a, 3), prev_end)
        e = max(round(e, 3), round(a + 0.04, 3))
        res.append((a, e))
        prev_end = e
    return res


def main() -> None:
    v = cli.base_voice("beaker-scale")
    s = script.parse(VD / "script" / "script_optimized.md")
    beats = list(s.beats.values())

    wav_path = VD / "sound" / "audition" / "Puck_optimized" / "take.wav"
    x, sr = sf.read(wav_path, dtype="float32")
    if x.ndim > 1:
        x = x.mean(axis=1)
    total_dur = len(x) / sr

    word_records: list[tuple[int, str, int]] = []  # (beat_idx, display_word, n_tokens)
    flat_tokens: list[str] = []
    for b_idx, b in enumerate(beats):
        for w in b.text.split():
            toks = respell(w, v.lexicon).split()
            if not toks:
                toks = [w]
            word_records.append((b_idx, w, len(toks)))
            flat_tokens.extend(toks)

    aligned = G.vosk_align(flat_tokens, x)
    assert len(aligned) == len(flat_tokens), (len(aligned), len(flat_tokens))

    raw_spans: list[list[float | None]] = []
    k = 0
    none_words = 0
    for _, _, n_toks in word_records:
        chunk = [c for c in aligned[k:k + n_toks] if c is not None]
        k += n_toks
        if chunk:
            raw_spans.append([chunk[0][0], chunk[-1][1]])
        else:
            raw_spans.append([None, None])
            none_words += 1

    print(f"Vosk aligned {len(word_records) - none_words}/{len(word_records)} display words ({none_words} interpolated)")
    if none_words > 0.10 * len(word_records):
        raise SystemExit(f"Too many unaligned words: {none_words}/{len(word_records)}")

    clean_spans = _interpolate_spans(raw_spans, total_dur)

    # Snap every word span to actual voiced audio frames so no caption appears during silence
    from kit import audio as A
    import numpy as np
    mask, hop = A.voiced_mask(x)
    dt = hop / sr
    snapped: list[tuple[float, float]] = []
    prev_end = 0.0
    for a, e in clean_spans:
        f0 = max(0, int(a / dt))
        f1 = min(len(mask), max(f0 + 1, int(np.ceil(e / dt))))
        on = np.flatnonzero(mask[f0:f1])
        if len(on):
            na = max(round((f0 + int(on[0])) * dt, 3), a)
            ne = min(round((f0 + int(on[-1]) + 1) * dt, 3), e)
            if ne <= na:
                na, ne = a, e
        else:
            na, ne = a, e
        na = max(na, prev_end)
        ne = max(ne, round(na + 0.04, 3))
        snapped.append((na, ne))
        prev_end = ne
    clean_spans = snapped

    per_beat: list[list[tuple[str, float, float]]] = [[] for _ in beats]
    for (b_idx, w, _), (a, e) in zip(word_records, clean_spans):
        per_beat[b_idx].append((w, a, e))

    out_data = []
    for b, wlist in zip(beats, per_beat):
        start = round(wlist[0][1], 3)
        end = round(wlist[-1][2], 3)
        dur = round(end - start, 3)
        wpm = round(len(wlist) / max(dur / 60.0, 1e-4))
        out_data.append({
            "beat": b.id,
            "start": start,
            "end": end,
            "dur": dur,
            "wpm": wpm,
            "words": [[w, a, e] for w, a, e in wlist],
        })
        print(f"{b.id:6s} {start:6.2f} -> {end:6.2f} ({dur:5.2f}s, {wpm:3d} wpm)")

    out_path = VD / "board" / "beat_timings_optimized.json"
    out_path.write_text(json.dumps(out_data, indent=1))
    print(f"Wrote {out_path} (WAV={total_dur:.2f}s)")

    # Print key cue words
    by = {row["beat"]: row for row in out_data}
    cues = [
        ("B01.1", "finger"), ("B01.2", "number"), ("B02.1", "budge"),
        ("B03.2", "bottle"), ("B03.2", "push"), ("B03.2", "scale"),
        ("B03.3", "lift"), ("B03.3", "Gravity"), ("B03.3", "weight"),
        ("B04.2", "left"), ("B04.2", "right"), ("B05.1", "steel"),
        ("B05.1", "wire"), ("B05.2", "system"), ("B05.2", "shoelaces"),
        ("B05.2", "cancels"), ("B06.1", "floats"),
    ]
    print("\nKey cue words:")
    for bid, target in cues:
        hits = [w for w in by[bid]["words"] if target.lower() in w[0].lower()]
        print(f"  {bid} '{target}': {hits[0] if hits else 'MISSING'}")


if __name__ == "__main__":
    main()
