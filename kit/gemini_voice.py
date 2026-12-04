"""Narration with Gemini TTS: an expressive drop-in twin of `kit.narrate.EdgeVoice`.

`GeminiVoice` is a ManimGX voice (callable text -> m.Speech, frozen dataclass = cache key) with
the same fields the pipeline uses (`phrases`, `lexicon`, `chain`, `render`), so
`kit.cli.base_voice` can return it when project.toml has `[voice] backend = "gemini"`.

Per beat it makes ONE request, so the delivery flows across phrases:
- the prompt uses Google's director's-notes layout (AUDIO PROFILE / DIRECTOR'S NOTES /
  TRANSCRIPT). Newer models read loose direction aloud; this layout keeps it unspoken;
- each phrase's DIR (rate/pitch) becomes a plain-words hint ("slowly", "rising, curious");
- the raw 24 kHz PCM is cached in library/cache/gemini/ (keyed by everything sent), so changing
  the cleanup or alignment never spends quota; bump `take` for a fresh take of the same line;
- Gemini gives no word timings, so Vosk (offline, library/models/vosk-model-small-en-us-0.15)
  recognises the audio and the words are matched back to the script, unmatched ones spread
  between their neighbours by letters;
- phrase pauses from the script are enforced as minimums (Gemini's own longer pauses are kept,
  up to `chain.max_gap`), then the EdgeVoice cleanup chain and loudness run as usual.

Needs GEMINI_API_KEY (process env, the Windows user environment, or ~/.config/gemini/api_key).
"""

from __future__ import annotations

import base64
import difflib
import hashlib
import json
import os
import pathlib
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field

import numpy as np

from kit import ROOT
from kit import audio as A
from kit.narrate import Chain, Phrase, _clean, _loudness, _norm, respell

DEFAULT_MODEL = "gemini-3.8-flash-tts"
DEFAULT_GEMINI_VOICE = "Sadaltager"
DEFAULT_PROFILE = "documentary science narrator"
DEFAULT_STYLE = (
    "Narrating a short science video for curious viewers. Warm, curious and confident, like "
    "telling a friend something amazing. Natural conversational pace; let the key words land; "
    "brief natural pauses at commas and full stops. Questions sound like genuine questions."
)
GEMINI_CHAIN = Chain(max_gap=0.8)  # keep more of Gemini's own dramatic pauses
SRC_RATE = 24000
CACHE = ROOT / "library" / "cache" / "gemini"
BEATS = CACHE / "beats"
VOSK_MODEL = ROOT / "library" / "models" / "vosk-model-small-en-us-0.15"


@dataclass(frozen=True)
class GeminiVoice:
    name: str = DEFAULT_GEMINI_VOICE
    model: str = DEFAULT_MODEL
    profile: str = DEFAULT_PROFILE
    style: str = DEFAULT_STYLE
    phrases: tuple[Phrase, ...] = ()
    lexicon: tuple[tuple[str, str], ...] = ()
    chain: Chain = field(default_factory=lambda: GEMINI_CHAIN)
    take: int = 1

    def __call__(self, text: str):
        from manimgx.audio.sound import Speech, Word

        samples, words = self.render(text)
        return Speech(samples, text=text, words=[Word(*w) for w in words], rate=A.RATE)

    # the work, without ManimGX
    def render(self, text: str) -> tuple[np.ndarray, list[tuple[str, float, float]]]:
        written = text.split()
        plan = list(self.phrases) or [Phrase(len(written), pause=0.0)]
        if sum(p.words for p in plan) != len(written):
            raise ValueError(f"phrases cover {sum(p.words for p in plan)} words, text has {len(written)}: {text!r}")
        spoken = [respell(w, self.lexicon).split() for w in written]
        flat = [t for ts in spoken for t in ts]
        got = self._from_batch(flat)
        if got is not None:  # voiced together with its section by `vid voice`
            x, st = got
        else:  # one request for this beat alone
            x = _to48k(self._pcm(self.prompt(written, spoken, plan)))
            st = vosk_align(flat, x)
        # back to written words
        wt, j, last = [], 0, 0.0
        for w, ts in zip(written, spoken):
            spans = [s for s in st[j:j + len(ts)] if s is not None]
            j += len(ts)
            a, b = (spans[0][0], spans[-1][1]) if spans else (last, last)
            wt.append([w, a, b])
            last = b
        x, wt = _enforce_pauses(x, wt, plan)
        x, wt = _clean(x, wt, self.chain)
        return _loudness(x, self.chain.lufs), [tuple(w) for w in wt]

    def prompt(self, written, spoken, plan) -> str:
        # Only the global notes: per-line hints ('"…": slowly') get read aloud by the model.
        # DIR rate/pitch are therefore not used by this backend; phrase pauses still are.
        transcript = " ".join(t for ts in spoken for t in ts)
        return (f"# AUDIO PROFILE: {self.profile}\n### DIRECTOR'S NOTES\n{self.style}\n"
                f"#### TRANSCRIPT\n{transcript}")

    # ── batches: several beats in one request (free tier: ~10 requests a day per model) ──

    def beat_key(self, flat: list[str]) -> str:
        return hashlib.sha256(json.dumps(
            [self.model, self.name, self.profile, self.style, self.take, " ".join(flat)]).encode()).hexdigest()[:24]

    def _from_batch(self, flat: list[str]):
        f = BEATS / f"{self.beat_key(flat)}.npz"
        if not f.exists():
            return None
        z = np.load(f)
        return z["x"], [None if np.isnan(a) else [float(a), float(b)] for a, b in z["spans"]]

    def voice_batch(self, beats: list[str]) -> None:
        """Voice several beats' written texts in ONE request (one paragraph each), align, cut
        between beats at the middle of the silence, and store each beat's raw audio and token
        spans in library/cache/gemini/beats/ for `render` to pick up."""
        spoken = [[t for w in text.split() for t in respell(w, self.lexicon).split()] for text in beats]
        prompt = (f"# AUDIO PROFILE: {self.profile}\n### DIRECTOR'S NOTES\n{self.style}\n"
                  f"#### TRANSCRIPT\n" + "\n\n".join(" ".join(s) for s in spoken))
        x = _to48k(self._pcm(prompt))
        flat = [t for s in spoken for t in s]
        st = vosk_align(flat, x)
        idx, i = [], 0
        for s in spoken:
            idx.append((i, i + len(s)))
            i += len(s)
        first = [next((st[j][0] for j in range(a, b) if st[j]), None) for a, b in idx]
        last = [next((st[j][1] for j in range(b - 1, a - 1, -1) if st[j]), None) for a, b in idx]
        cuts = [0.0]
        for k in range(len(spoken) - 1):
            cuts.append((last[k] + first[k + 1]) / 2 if last[k] is not None and first[k + 1] is not None else last[k] or 0.0)
        # end just after the last word Vosk heard: the model sometimes ends a take with a loud
        # noise burst (ocean-waves S01: -3 dB hiss after "1802"), which alignment folds into the
        # last word
        heard = recognise(x)
        end = min(len(x) / A.RATE, heard[-1][2] + 0.25) if heard else len(x) / A.RATE
        cuts.append(max(end, cuts[-1] + 0.1))
        BEATS.mkdir(parents=True, exist_ok=True)
        for k, (a, b) in enumerate(idx):
            t0, t1 = cuts[k], cuts[k + 1]
            clip = x[int(t0 * A.RATE):int(t1 * A.RATE)]
            spans = np.array([[min(s[0], t1) - t0, min(s[1], t1) - t0] if s else [np.nan, np.nan] for s in st[a:b]], float)
            np.savez(BEATS / f"{self.beat_key(spoken[k])}.npz", x=clip.astype(np.float32), spans=spans)

    def _pcm(self, prompt: str) -> bytes:
        """Raw PCM for this prompt, cached. A take where the model added words mid-line (read
        notes aloud) is rejected and re-requested, up to 3 extra takes."""
        tokens = prompt.split("#### TRANSCRIPT\n", 1)[1].split()
        for extra in range(4):
            key = hashlib.sha256(json.dumps([self.model, self.name, prompt, self.take + 100 * extra]).encode()).hexdigest()[:24]
            f = CACHE / f"{key}.pcm"
            if f.exists():
                pcm = f.read_bytes()
            else:
                pcm = _request(self.model, self.name, prompt)
                CACHE.mkdir(parents=True, exist_ok=True)
                f.write_bytes(pcm)
                (CACHE / f"{key}.txt").write_text(f"{self.model} {self.name} take {self.take}+{extra}\n\n{prompt}",
                                                  encoding="utf-8")
            # Vosk splits hard words ("Gerstner" -> "care center"), so allow ~2 % on long batches
            if inserted_words(tokens, _to48k(pcm)) <= max(2, len(tokens) // 50):
                return pcm
            f.with_suffix(".rejected").write_bytes(pcm)
            f.unlink()
        raise RuntimeError(f"Gemini kept adding words to: {' '.join(tokens)!r}")


# ── the API ──────────────────────────────────────────────────────────────────────────────


def api_key() -> str:
    k = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not k and os.name == "nt":  # set with [Environment]::SetEnvironmentVariable(..., "User")
        import winreg

        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                k = winreg.QueryValueEx(h, "GEMINI_API_KEY")[0]
        except OSError:
            k = None
    f = pathlib.Path.home() / ".config" / "gemini" / "api_key"  # Linux/macOS: chmod 600
    if not k and f.exists():
        k = f.read_text(encoding="utf-8").strip()
    if not k:
        raise RuntimeError(f"GEMINI_API_KEY is not set and {f} is missing (free key: aistudio.google.com)")
    return k


def _request(model: str, voice: str, prompt: str, tries: int = 6) -> bytes:
    body = json.dumps({
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
        },
    }).encode()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    err = None
    for k in range(tries):
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json",
                                                               "x-goog-api-key": api_key()})
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                data = json.load(r)
            return base64.b64decode(data["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
        except urllib.error.HTTPError as e:
            err = f"HTTP {e.code}: {e.read().decode(errors='replace')[:300]}"
            if e.code not in (429, 500, 502, 503, 504):
                break
        except (TimeoutError, urllib.error.URLError, KeyError) as e:
            err = repr(e)
        time.sleep(min(10 * (k + 1), 60))
    raise RuntimeError(f"Gemini TTS failed: {err}")


def wav_data(b: bytes) -> bytes:
    """The samples of a WAV response (its `data` chunk); raw PCM passes through. Newer models send
    WAV with a trailing C2PA chunk, which plays as a loud noise burst if read as audio."""
    if b[:4] != b"RIFF":
        return b
    i = 12
    while i + 8 <= len(b):
        n = int.from_bytes(b[i + 4:i + 8], "little")
        if b[i:i + 4] == b"data":
            return b[i + 8:i + 8 + n]
        i += 8 + n + (n & 1)
    raise ValueError("WAV response without a data chunk")


def _to48k(pcm: bytes) -> np.ndarray:
    from scipy.signal import resample_poly

    x = np.frombuffer(wav_data(pcm), "<i2").astype(np.float32) / 32768.0
    return resample_poly(x, A.RATE // SRC_RATE, 1).astype(np.float32) if A.RATE != SRC_RATE else x


# ── word timings ─────────────────────────────────────────────────────────────────────────

_vosk = None


def recognise(x: np.ndarray) -> list[tuple[str, float, float]]:
    """Vosk's words with times for 48 kHz float audio."""
    global _vosk
    import vosk
    from scipy.signal import resample_poly

    if _vosk is None:
        vosk.SetLogLevel(-1)
        _vosk = vosk.Model(str(VOSK_MODEL))
    rec = vosk.KaldiRecognizer(_vosk, 16000)
    rec.SetWords(True)
    y = resample_poly(x, 1, A.RATE // 16000) if A.RATE != 16000 else x
    pcm = (np.clip(y, -1, 1) * 32767).astype("<i2").tobytes()
    out = []
    for i in range(0, len(pcm), 32000):
        if rec.AcceptWaveform(pcm[i:i + 32000]):
            out += json.loads(rec.Result()).get("result", [])
    out += json.loads(rec.FinalResult()).get("result", [])
    return [(w["word"], float(w["start"]), float(w["end"])) for w in out]


def vosk_align(tokens: list[str], x: np.ndarray):
    """(start, end) per spoken token: recognised words matched to the script in order;
    the rest spread by letters between their matched neighbours (or the voiced span)."""
    norms = [_norm(t) for t in tokens]
    rec = recognise(x)
    spans: list[list[float] | None] = [None] * len(tokens)
    sm = difflib.SequenceMatcher(None, norms, [_norm(w) for w, _, _ in rec], autojunk=False)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            if norms[a + k]:
                spans[a + k] = [rec[b + k][1], rec[b + k][2]]
    # voiced span for the edges
    mask, hop = A.voiced_mask(x)
    on = np.flatnonzero(mask)
    v0, v1 = (on[0] * hop / A.RATE, (on[-1] + 1) * hop / A.RATE) if len(on) else (0.0, len(x) / A.RATE)
    k = 0
    while k < len(tokens):
        if spans[k] is not None or not norms[k]:
            k += 1
            continue
        e = k
        while e < len(tokens) and spans[e] is None:
            e += 1
        lo = next((spans[j][1] for j in range(k - 1, -1, -1) if spans[j]), v0)
        hi = spans[e][0] if e < len(tokens) else v1
        hi = max(hi, lo + 0.05)
        wts = np.array([max(len(norms[j]), 1) if norms[j] else 0 for j in range(k, e)], float)
        edges = lo + (hi - lo) * np.concatenate([[0], np.cumsum(wts)]) / max(wts.sum(), 1)
        for j in range(k, e):
            if norms[j]:
                spans[j] = [edges[j - k], edges[j - k + 1]]
        k = e
    return [s if n else None for s, n in zip(spans, norms)]


def inserted_words(tokens: list[str], x: np.ndarray) -> int:
    """Recognised words between the first and last script match that the script doesn't have
    (the model speaking its notes mid-line). Extra words at the edges are trimmed by the
    cleanup chain anyway, so they don't count."""
    norms = [n for n in (_norm(t) for t in tokens) if n]
    heard = [_norm(w) for w, _, _ in recognise(x)]
    blocks = [b for b in difflib.SequenceMatcher(None, norms, heard, autojunk=False).get_matching_blocks() if b.size]
    if not blocks:
        return 0
    lo, hi = blocks[0].b, blocks[-1].b + blocks[-1].size
    matched = sum(b.size for b in blocks)
    script_gap = sum(1 for _ in range(blocks[0].a, blocks[-1].a + blocks[-1].size)) - matched
    return max(0, (hi - lo - matched) - script_gap)  # unmatched heard words beyond misheard ones


def match_rate(tokens: list[str], x: np.ndarray) -> float:
    """Share of speakable tokens Vosk found (a quick health check for the alignment)."""
    norms = [n for n in (_norm(t) for t in tokens) if n]
    sm = difflib.SequenceMatcher(None, norms, [_norm(w) for w, _, _ in recognise(x)], autojunk=False)
    return sum(n for _, _, n in sm.get_matching_blocks()) / max(len(norms), 1)


# ── pauses ───────────────────────────────────────────────────────────────────────────────


def _enforce_pauses(x: np.ndarray, wt: list[list], plan) -> tuple[np.ndarray, list[list]]:
    """Make each phrase boundary's silence at least the script's pause (inserted mid-gap)."""
    inserts = []  # (sample position, samples to insert)
    i = 0
    for k, p in enumerate(plan[:-1]):
        i += p.words
        end, start = wt[i - 1][2], wt[i][1]
        need = p.pause - max(0.0, start - end)
        if need > 0.01:
            inserts.append((int((end + max(0.0, start - end) / 2) * A.RATE), int(need * A.RATE)))
    if not inserts:
        return x, wt
    pieces, cur = [], 0
    for pos, n in inserts:
        pos = min(max(pos, cur), len(x))
        pieces += [x[cur:pos], np.zeros(n, np.float32)]
        cur = pos
    pieces.append(x[cur:])

    def shift(t):
        n = t * A.RATE
        return (n + sum(m for pos, m in inserts if pos <= n)) / A.RATE

    return np.concatenate(pieces), [[w, shift(a), shift(b)] for w, a, b in wt]
