"""Narration with edge-tts, made the most of.

`EdgeVoice` is a ManimGX voice (any callable text -> m.Speech; a frozen dataclass, so its
repr is the cache key in `voice/`). It adds what edge-tts lacks:

- per-phrase prosody: `phrases` splits the text by word counts, each phrase synthesised with
  its own rate/pitch/volume and joined with exact silences;
- a lexicon: written words are respelled for the voice, captions keep the written words, and
  word timings are mapped back to the written words;
- a deterministic cleanup chain (48 kHz, high-pass, presence lift, de-ess, compression,
  internal-silence tightening, loudness), with word timings following every edit;
- native word timings (`boundary="WordBoundary"`).

The written text it receives is exactly what captions show: one ManimGX word per whitespace
token, so `Scene.say` brackets and `Speech.words` line up.
"""

from __future__ import annotations

import asyncio
import re
from dataclasses import dataclass, field

import numpy as np

from kit import audio as A

DEFAULT_VOICE = "en-US-AndrewMultilingualNeural"


# ── direction ────────────────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class Phrase:
    """One phrase of a line: how many written words it covers, its prosody relative to the
    voice's base, and the silence after it (seconds)."""

    words: int
    rate: int = 0  # percent, added to the voice's base rate
    pitch: int = 0  # Hz, added to the base pitch
    volume: int = 0  # percent
    pause: float = 0.12


@dataclass(frozen=True)
class Chain:
    """The post-processing chain's settings (part of the cache key)."""

    highpass: float = 80.0
    presence_hz: float = 3500.0
    presence_db: float = 2.5
    deess_db: float = 6.0
    comp_threshold: float = -22.0
    comp_ratio: float = 2.5
    max_gap: float = 0.45  # internal silences longer than this are shortened to it
    lufs: float = -16.0  # the voice stem's loudness before the master
    head: float = 0.04  # silence kept before the first word and after the last


@dataclass(frozen=True)
class EdgeVoice:
    """A ManimGX voice backed by edge-tts. See the module docstring."""

    name: str = DEFAULT_VOICE
    rate: int = 0  # percent
    pitch: int = 0  # Hz
    volume: int = 0  # percent
    phrases: tuple[Phrase, ...] = ()
    lexicon: tuple[tuple[str, str], ...] = ()
    chain: Chain = field(default_factory=Chain)

    def __call__(self, text: str):
        from manimgx.audio.sound import Speech, Word

        samples, words = self.render(text)
        return Speech(samples, text=text, words=[Word(*w) for w in words], rate=A.RATE)

    # the work, without ManimGX (also used by the audition)
    def render(self, text: str) -> tuple[np.ndarray, list[tuple[str, float, float]]]:
        tokens = text.split()
        plan = list(self.phrases) or [Phrase(len(tokens), pause=0.0)]
        if sum(p.words for p in plan) != len(tokens):
            raise ValueError(f"phrases cover {sum(p.words for p in plan)} words, text has {len(tokens)}: {text!r}")
        out: list[np.ndarray] = []
        words: list[tuple[str, float, float]] = []
        t0, i = 0.0, 0
        for k, p in enumerate(plan):
            chunk = tokens[i : i + p.words]
            i += p.words
            x, wt = self._phrase(chunk, p)
            words += [(w, a + t0, b + t0) for w, a, b in wt]
            pause = p.pause if k < len(plan) - 1 else 0.0
            x = np.concatenate([x, np.zeros(int(pause * A.RATE), np.float32)])
            out.append(x)
            t0 += len(x) / A.RATE
        y = np.concatenate(out)
        y = _loudness(y, self.chain.lufs)
        return y, words

    def _phrase(self, written: list[str], p: Phrase):
        spoken_tokens: list[list[str]] = [respell(w, self.lexicon).split() for w in written]
        spoken = " ".join(t for ts in spoken_tokens for t in ts)
        mp3, bounds = _edge(spoken, self.name, f"{self.rate + p.rate:+d}%",
                            f"{self.pitch + p.pitch:+d}Hz", f"{self.volume + p.volume:+d}%")
        x = A.decode(mp3)
        flat = [t for ts in spoken_tokens for t in ts]
        st = align(flat, bounds, len(x) / A.RATE)
        # back to written words
        wt, j, last = [], 0, 0.0
        for w, ts in zip(written, spoken_tokens):
            spans = [s for s in st[j : j + len(ts)] if s is not None]
            j += len(ts)
            a, b = (spans[0][0], spans[-1][1]) if spans else (last, last)
            wt.append([w, a, b])
            last = b
        x, wt = _clean(x, wt, self.chain)
        return x, wt


# ── the lexicon ──────────────────────────────────────────────────────────────────────────

_EDGE = re.compile(r"^([^\w²³πθ]*)(.*?)([^\w²³πθ]*)$", re.S)


def respell(token: str, lexicon) -> str:
    """The spoken form of one written token: its core (punctuation stripped) looked up in the
    lexicon (exact first, then case-insensitive), punctuation kept around it."""
    pre, core, post = _EDGE.match(token).groups()
    table = dict(lexicon)
    rep = table.get(core)
    if rep is None:
        low = {k.lower(): v for k, v in lexicon}
        rep = low.get(core.lower())
    return f"{pre}{core if rep is None else rep}{post}"


def load_lexicon(path) -> tuple[tuple[str, str], ...]:
    import yaml

    data = yaml.safe_load(open(path, encoding="utf-8")) or {}
    return tuple(sorted((str(k), str(v)) for k, v in data.items()))


# ── edge-tts ─────────────────────────────────────────────────────────────────────────────


def _edge(text, voice, rate, pitch, volume, tries=12):
    import edge_tts

    async def go():
        c = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, volume=volume,
                                 boundary="WordBoundary")
        data, bounds = bytearray(), []
        async for ch in c.stream():
            if ch["type"] == "audio":
                data += ch["data"]
            elif ch["type"] == "WordBoundary":
                s = ch["offset"] / 1e7
                bounds.append((ch["text"], s, s + ch["duration"] / 1e7))
        return bytes(data), bounds

    async def bounded():
        return await asyncio.wait_for(go(), timeout=25)

    import random
    import time

    err = None
    for k in range(tries):
        try:
            got = asyncio.run(bounded())
            time.sleep(0.4)  # be gentle: the service throttles bursts
            return got
        except Exception as e:  # the service often answers "No audio was received" under load
            err = e
            time.sleep(min(2.0 * (k + 1), 10) + random.random())
    raise RuntimeError(f"edge-tts failed for {text!r}: {err}")


def _norm(s: str) -> str:
    return re.sub(r"[^0-9a-zπθ²³]", "", s.lower())


def align(tokens: list[str], bounds, total: float):
    """Each spoken token's (start, end) from edge's word boundaries, by matching normalised
    characters in order; tokens with nothing speakable get None. Falls back to spreading
    by letters when the boundaries don't match the text (e.g. edge read "2" as "two")."""
    norms = [_norm(t) for t in tokens]
    stream = "".join(norms)
    owner = [k for k, n in enumerate(norms) for _ in n]
    spans: list[list[float] | None] = [None] * len(tokens)
    cur, ok = 0, True
    for btext, a, b in bounds:
        nb = _norm(btext)
        if not nb:
            continue
        at = stream.find(nb, cur)
        if at < 0 or at - cur > 12:
            ok = False
            break
        for k in set(owner[at : at + len(nb)]):
            if spans[k] is None:
                spans[k] = [a, b]
            else:
                spans[k][0], spans[k][1] = min(spans[k][0], a), max(spans[k][1], b)
        cur = at + len(nb)
    if ok and all(s is not None for s, n in zip(spans, norms) if n):
        return spans
    # fallback: letters share the voiced span between the first and last boundary
    a0 = bounds[0][1] if bounds else 0.0
    b1 = bounds[-1][2] if bounds else total
    weights = np.array([max(len(n), 1) if n else 0 for n in norms], float)
    edges = a0 + (b1 - a0) * np.concatenate([[0], np.cumsum(weights)]) / max(weights.sum(), 1)
    return [[edges[k], edges[k + 1]] if n else None for k, n in enumerate(norms)]


# ── cleanup ──────────────────────────────────────────────────────────────────────────────


def _clean(x: np.ndarray, wt: list[list], c: Chain):
    from scipy import signal

    x = A.highpass(x, c.highpass)
    b, a = A.biquad_peak(c.presence_hz, c.presence_db, 1.0)
    x = signal.lfilter(b, a, x).astype(np.float32)
    if c.deess_db > 0:
        x = A.deess(x, max_cut_db=c.deess_db)
    x = A.compress(x, c.comp_threshold, c.comp_ratio)
    # tighten: keep [first word - head, last word + head]; shorten long internal silences
    mask, hop = A.voiced_mask(x)
    keep = []  # (src_start, src_end) in samples
    first = max(0.0, min((w[1] for w in wt if w[2] > w[1]), default=0.0) - c.head)
    last = min(len(x) / A.RATE, max((w[2] for w in wt), default=len(x) / A.RATE) + c.head)
    s, e = int(first * A.RATE), int(last * A.RATE)
    cursor = s
    run = None
    gap = int(c.max_gap / (hop / A.RATE))
    for f in range(s // hop, e // hop):
        if not mask[f] if f < len(mask) else True:
            run = f if run is None else run
        else:
            if run is not None and f - run > gap:
                cut_a = (run + gap // 2) * hop
                cut_b = (f - gap // 2) * hop
                keep.append((cursor, cut_a))
                cursor = cut_b
            run = None
    keep.append((cursor, e))
    pieces = [A.fade_edges(x[a:b], 0.004) for a, b in keep if b > a]
    y = np.concatenate(pieces) if pieces else x[s:e]

    def remap(t):
        n = t * A.RATE
        out = 0
        for a, b in keep:
            if n <= a:
                break
            out += min(n, b) - a
        return out / A.RATE

    wt = [[w, remap(a), remap(b)] for w, a, b in wt]
    return y.astype(np.float32), wt


def _loudness(y: np.ndarray, lufs: float) -> np.ndarray:
    import pyloudnorm as pyln

    if len(y) < A.RATE * 0.5:
        pad = np.concatenate([y, np.zeros(int(A.RATE * 0.5), np.float32)])
    else:
        pad = y
    meter = pyln.Meter(A.RATE)
    cur = meter.integrated_loudness(pad.astype(np.float64))
    if np.isfinite(cur):
        y = y * A.db(lufs - cur)
    peak = np.abs(y).max() if len(y) else 0
    if peak > A.db(-1.5):
        y = y * (A.db(-1.5) / peak)
    return y.astype(np.float32)


def write_wav(path, y: np.ndarray) -> None:
    import soundfile as sf

    sf.write(str(path), y, A.RATE, subtype="PCM_16")
