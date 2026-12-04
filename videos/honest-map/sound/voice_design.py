"""Voice v2 for honest-map (2026-11-26): the whole narration, directed from scratch, in ONE request.

    PY=~/.local/share/uv/tools/manimgx/bin/python
    PYTHONPATH=. $PY videos/honest-map/sound/voice_design.py check   # no request: show what will be sent
    PYTHONPATH=. $PY videos/honest-map/sound/voice_design.py send    # the one request (never repeats)
    PYTHONPATH=. $PY videos/honest-map/sound/voice_design.py cut     # no request: align, cut, store beats

The request follows Gemini 3.8's own format: `text` is read verbatim (inline <short pause> /
<long pause> tags, CAPITALS for stress), and the direction travels beside it in
`speech_metadata.style`, one part per script section. `cut` stores each beat where
kit.gemini_voice looks for it, so `vid readthrough` and the render spend no requests.
The words are script.md's, unchanged; its `/0.3` marks are the shortest pause allowed there.
"""

from __future__ import annotations

import base64
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request

import numpy as np

from kit import audio as A
from kit import cli, ffmpeg, script
from kit import gemini_voice as G
from kit.narrate import _norm, respell, write_wav

SLUG = "honest-map"
VD = cli.project(SLUG)[0]
TAKE = VD / "sound" / "voice_take"

# the same opening words on every part keep one narrator; the rest is the section's colour
BASE = "Warm, curious science storyteller, talking to one friend; clear and alive, never a news reader."

PARTS: dict[str, tuple[str, str]] = {
    "S01": ("A gripping opening, news you can't wait to share: quick and bright, then slow and weighted "
            "on the surprising comparison.",
            """This September... <short pause> the UN voted, a hundred sixty-four to ONE, to stop making Africa look small. <long pause>
On the Mercator map, Greenland looks about as big as Africa. <long pause> Africa is... FOURTEEN times bigger. <long pause>
So why is the world's most famous map... THIS wrong? <long pause>"""),
    "S02": ("Relaxed and playful, explaining with your hands; it ends on a real puzzle.",
            """The Earth is a ball, and a ball won't lie flat. <short pause> Press an orange peel flat... and it TEARS. <long pause>
So every flat map stretches something. <short pause> The question is... <short pause> WHAT? <long pause>"""),
    "S03": ("Vivid storytelling, an old sailors' bargain: adventurous at first, then slower and graver "
            "about its cost, ending on a hopeful question.",
            """In fifteen sixty-nine, Mercator drew a map for sailors: <short pause> a straight line on it is a steady compass heading. <long pause>
The price: <short pause> the land stretches more and more toward the poles... <short pause> FOUR times too big by sixty degrees north. <long pause>
Greenland SWELLS. <short pause> Africa, on the equator... doesn't. <long pause>
So, <short pause> can a map keep sizes... HONEST? <long pause>"""),
    "S04": ("Bright let-me-show-you energy, one clean step at a time; the last question turns thoughtful "
            "and doubtful.",
            """Here's the simplest way. <short pause> Wrap paper around the globe at the equator, <short pause> project every point straight out sideways, <short pause> and UNROLL it. <long pause>
Now Greenland is small, and Africa is HUGE. <short pause> But is this map honest, or lying... <short pause> just differently? <long pause>"""),
    "S05": ("Patient and close, a favourite teacher: unhurried, each step clicking into place, then "
            "delighted at the payoff.",
            """Follow Greenland. <short pause> Up here the globe is narrow, so the projection stretches it, about three times WIDER. <long pause>
That should make it bigger. <long pause> But look... from the side. <long pause>
Up here, the surface tilts. <short pause> A long walk north climbs only... a LITTLE height. <long pause>
The projection keeps only the height, so Greenland gets about three times FLATTER. <long pause>
Three times wider, three times flatter: <short pause> SAME area. <long pause> And at every latitude, the two match EXACTLY. <long pause>"""),
    "S06": ("Candid and matter-of-fact, honestly admitting the catch.",
            """So every country keeps its true size. <short pause> The price? <short pause> Shapes are squashed flat near the poles. <long pause>
No flat map can keep both sizes AND shapes. <long pause>"""),
    "S07": ("Full of wonder, unhurried; the final two sentences are quiet, warm and certain.",
            """The trick goes back to Archimedes: <short pause> a ball and the can around it have the same surface, <short pause> slice for slice. <short pause> Lambert made it a map in seventeen seventy-two. <long pause>
Equal Earth, the map the UN named, is a curvier cousin: <short pause> same deal, every size true. <long pause>
Every map picks its lie. <short pause> The UN just asked the world to pick the one that's honest... about size."""),
}


# the take reads a touch slow, the hook most of all: tightened after the fact, pitch unchanged
TEMPO = 1.05
TEMPOS = {"B01.1": 1.10, "B01.2": 1.08, "B03.3": 1.07, "B03.4": 1.03, "B05.5": 1.04, "B07.3": 1.03}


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
    return [t for w in beat.text.split() for t in respell(w, v.lexicon).split()]


def check() -> None:
    """The words sent must be the script's words, section by section."""
    v, s, beats = voice_and_beats()
    assert list(PARTS) == list(s.sections), "one part per script section, in order"
    for sid, (_, text) in PARTS.items():
        said = [n for n in (_norm(t) for t in re.sub(r"<[^>]+>", " ", text).split()) if n]
        want = [n for n in (_norm(t) for b in beats if b.section == sid for t in spoken(v, b)) if n]
        assert said == want, (sid, [x for x in zip(said, want) if x[0] != x[1]][:5], len(said), len(want))


def body(v) -> dict:
    return {
        "contents": [{"role": "user", "parts": [
            {"text": text, "speech_metadata": {"style": f"{BASE} {style}"}} for style, text in PARTS.values()]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": v.name}}},
        },
    }


def send() -> None:
    check()
    v, _, _ = voice_and_beats()
    if (TAKE / "response.json").exists():
        raise SystemExit(f"already voiced: {TAKE / 'response.json'} (delete it by hand to spend another request)")
    TAKE.mkdir(parents=True, exist_ok=True)
    req_body = body(v)
    (TAKE / "request.json").write_text(json.dumps(req_body, indent=1), encoding="utf-8")
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{v.model}:generateContent",
        data=json.dumps(req_body).encode(), headers={"Content-Type": "application/json", "x-goog-api-key": G.api_key()})
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:  # no retry: the caller decides
        raise SystemExit(f"HTTP {e.code}: {e.read().decode(errors='replace')[:1500]}")
    (TAKE / "response.json").write_bytes(raw)  # saved before any parsing: the take is never lost
    data = json.loads(raw)
    cand = data["candidates"][0]
    audio = [p["inlineData"] for p in cand["content"]["parts"] if "inlineData" in p]
    print("finish:", cand.get("finishReason"), "| audio parts:", len(audio), [a.get("mimeType") for a in audio])
    print("usage:", json.dumps(data.get("usageMetadata")))
    x = take_audio()
    print(f"take: {len(x) / A.RATE:.1f} s -> {TAKE / 'take.wav'}")


def take_audio() -> np.ndarray:
    data = json.loads((TAKE / "response.json").read_bytes())
    x = np.concatenate([G._to48k(base64.b64decode(p["inlineData"]["data"]))
                        for p in data["candidates"][0]["content"]["parts"] if "inlineData" in p])
    write_wav(TAKE / "take.wav", x)
    return x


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
    x = take_audio()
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
        if not near:
            raise SystemExit(f"no silence between {beats[k].id} and {beats[k + 1].id} ({last[k]:.2f}..{first[k + 1]:.2f})")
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
            if add > 0.03 and need >= 0.15:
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
        np.savez(G.BEATS / f"{v.beat_key(tokens[k])}.npz", x=clip.astype(np.float32), spans=spans)
        report.append({"beat": b.id, "from": round(t0, 2), "to": round(t1, 2), "tempo": tempo, "speech": round(offset - onset, 2),
                       "wpm": round(len(tokens[k]) / (offset - onset) * 60), "pauses (word, had, floor)": notes,
                       "unmatched": [flat[j] for j in range(a, e) if st[j] and not any(
                           _norm(flat[j]) == _norm(w) and abs(st[j][0] - s0) < 0.01 for w, s0, _ in heard)]})
    # ManimGX's speech cache can't see that a stored beat changed: drop what was built from this take
    for f in (VD / "scenes" / "voice").glob("*"):
        if f.stat().st_mtime > (TAKE / "response.json").stat().st_mtime:
            f.unlink()
    (TAKE / "cut_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    for r in report:
        print(r["beat"], f"{r['from']:7.2f}-{r['to']:7.2f}  {r['wpm']:3} wpm", r["pauses (word, had, floor)"],
              "| unmatched:", r["unmatched"] or "-")
    print("heard:", " ".join(w for w, _, _ in heard))


if __name__ == "__main__":
    {"check": check, "send": send, "cut": cut}[sys.argv[1]]()
    if sys.argv[1] == "check":
        print(json.dumps(body(voice_and_beats()[0]), indent=1))
