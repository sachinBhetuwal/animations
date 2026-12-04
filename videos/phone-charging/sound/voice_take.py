"""Voice the approved phone-charging script in ONE Gemini Puck request at natural conversational
speed (one part per section with speech_metadata.style and <short pause> / <long pause> tags),
then align and cut into per-beat clips in library/cache/gemini/beats/ for vid readthrough & scenes.

    PY=~/.local/share/uv/tools/manimgx/bin/python
    PYTHONPATH=. $PY videos/phone-charging/sound/voice_take.py check
    PYTHONPATH=. $PY videos/phone-charging/sound/voice_take.py send
    PYTHONPATH=. $PY videos/phone-charging/sound/voice_take.py cut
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

SLUG = "phone-charging"
VD = cli.project(SLUG)[0]
TAKE = VD / "sound" / "voice_take"
MODEL = "gemini-3.8-flash-tts"
VOICE = "Puck"

BASE = (
    "Warm, curious storyteller telling one friend something fascinating at a natural, clear "
    "conversational pace; never rushed, never a news reader or an advert. Let key words land "
    "with natural pauses at commas and full stops."
)

PARTS: dict[str, tuple[str, str]] = {
    "S01": (
        "Intrigued and conversational, setting up an everyday puzzle everyone has noticed; "
        "a genuine question on 'last twenty percent take?', then a clear pause before 'Instead' "
        "and real surprise on 'ALMOST as long as the ENTIRE first eighty'.",
        """Plug a dead phone into a fast charger, <short pause> and it races to eighty percent. <short pause> So how long should that tiny last twenty percent take? <long pause>
You'd think just a few more minutes. <long pause> Instead, <short pause> that last twenty percent can take ALMOST as long as the ENTIRE first eighty. <long pause>""",
    ),
    "S02": (
        "Easy and unhurried, guiding your friend inside the battery with your hands; "
        "vivid and clear as you picture the thousands of carbon layers like a giant parking garage.",
        """Even a bigger laptop charger won't speed up the end. <short pause> And that's because charging a battery isn't like pouring water into an empty glass. <long pause>
Inside your battery, <short pause> one side is built from thousands of thin layers of carbon, <short pause> stacked like floors in a giant parking garage. <long pause>
When you plug your phone in, <short pause> billions of lithium ions stream across <short pause> and park themselves between those carbon layers. <long pause>""",
    ),
    "S03": (
        "Clear and physical contrast: light and effortless when the battery is empty and wide open, "
        "then noticeably more crowded and deliberate as the new ions have to squeeze past the crowd "
        "to hunt for a spot deep in the back.",
        """When the battery is empty, <short pause> almost EVERY spot is wide open. <short pause> So the charger can push ions in at full speed, <short pause> and each one slips straight into the first open spot it reaches. <long pause>
But by the time your phone hits eighty percent, <short pause> FOUR out of FIVE spots are already taken. <long pause>
Now each new ion arriving at the front <short pause> has to squeeze past the crowd <short pause> and hunt for one of the few empty spots deep in the back. <long pause>""",
    ),
    "S04": (
        "The stakes rise: deliberate and vivid, letting the listener picture the traffic jam "
        "turning into raw lithium metal and tiny metal spikes.",
        """And if the charger tried to force them in at full speed anyway, <short pause> the ions couldn't squeeze inside fast enough. <long pause>
Instead, <short pause> they would pile up on the outside of the carbon <short pause> and turn into RAW lithium metal, <short pause> growing tiny metal SPIKES that permanently ruin the battery. <long pause>""",
    ),
    "S05": (
        "Relief and clarity as the mechanism clicks into place; the final sentence warm, unhurried "
        "and satisfying, with a pause before 'the SLOWER it has to go'.",
        """So right around eighty percent, <short pause> your phone backs off the flow, <short pause> letting those last ions trickle in only as fast as they can find a seat. <long pause>
That's why stopping at eighty percent saves so much wear on your battery, <short pause> and why the fuller your phone gets, <long pause> the SLOWER it has to go.""",
    ),
}

# Keep the approved 0.84x take exactly as heard (script pauses reported, never synthetically inserted)
OPEN_PAUSES = False
TEMPO = 1.0
TEMPOS: dict[str, float] = {}


def voice_and_beats():
    s = script.parse(VD / "script" / "script.md")
    return cli.base_voice(SLUG), s, list(s.beats.values())


def spoken(v, beat) -> list[str]:
    return [t for w in beat.text.split() for t in respell(w, v.lexicon).split()]


def check() -> None:
    """The words sent must match the script's spoken words, section by section."""
    v, s, beats = voice_and_beats()
    assert list(PARTS) == list(s.sections), "one part per script section, in order"
    total = 0
    for sid, (_, txt) in PARTS.items():
        said = [n for n in (_norm(t) for t in re.sub(r"<[^>]+>", " ", txt).split()) if n]
        want = [n for n in (_norm(t) for b in beats if b.section == sid for t in spoken(v, b)) if n]
        assert said == want, (sid, [x for x in zip(said, want) if x[0] != x[1]][:5], len(said), len(want))
        total += len(want)
    print(f"check: {total} words match across {len(PARTS)} sections ({len(beats)} beats)")


def body(v) -> dict:
    return {
        "contents": [{
            "role": "user",
            "parts": [
                {"text": txt, "speech_metadata": {"style": f"{BASE} {style}"}}
                for style, txt in PARTS.values()
            ],
        }],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": v.name}}},
        },
    }


def send() -> None:
    check()
    v, _, _ = voice_and_beats()
    if (TAKE / "response.json").exists():
        print(f"{v.name}: already voiced at {TAKE / 'take.wav'}")
        return
    TAKE.mkdir(parents=True, exist_ok=True)
    req_body = body(v)
    (TAKE / "request.json").write_text(json.dumps(req_body, indent=1), encoding="utf-8")
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{v.model}:generateContent",
        data=json.dumps(req_body).encode(),
        headers={"Content-Type": "application/json", "x-goog-api-key": G.api_key()},
    )
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{v.name}: HTTP {e.code}: {e.read().decode(errors='replace')[:400]}") from e
    (TAKE / "response.json").write_bytes(raw)
    data = json.loads(raw)
    x = np.concatenate([
        G._to48k(base64.b64decode(p["inlineData"]["data"]))
        for p in data["candidates"][0]["content"]["parts"]
        if "inlineData" in p
    ])
    # Pad 0.45 s silence at tail so players don't clip the final word
    x = np.concatenate([x, np.zeros(int(0.45 * A.RATE), np.float32)])
    write_wav(TAKE / "take.wav", x)
    words = sum(len(re.sub(r"<[^>]+>", " ", txt).split()) for _, txt in PARTS.values())
    dur = len(x) / A.RATE
    print(f"{v.name}: {dur:.1f} s, {words / dur * 60:.0f} wpm -> {TAKE / 'take.wav'}")


def tighten(x: np.ndarray, tempo: float) -> np.ndarray:
    if abs(tempo - 1.0) < 1e-4:
        return x.copy()
    out = subprocess.run(
        [ffmpeg(), "-v", "error", "-f", "f32le", "-ar", str(A.RATE), "-ac", "1", "-i", "pipe:0",
         "-af", f"atempo={tempo:.4f}", "-f", "f32le", "pipe:1"],
        input=x.astype(np.float32).tobytes(), capture_output=True, check=True,
    ).stdout
    return np.frombuffer(out, np.float32).copy()


def limit(x: np.ndarray, over_lufs: float = 15.0) -> np.ndarray:
    import pyloudnorm as pyln

    loud = pyln.Meter(A.RATE).integrated_loudness(x.astype(float))
    ceiling = min(1.0, 10 ** ((loud + over_lufs) / 20))
    out = subprocess.run(
        [ffmpeg(), "-v", "error", "-f", "f32le", "-ar", str(A.RATE), "-ac", "1", "-i", "pipe:0", "-af",
         f"aresample=192000,alimiter=limit={ceiling:.4f}:attack=2:release=50:level=disabled:latency=1,"
         f"aresample={A.RATE}", "-f", "f32le", "pipe:1"],
        input=x.astype(np.float32).tobytes(), capture_output=True, check=True,
    ).stdout
    return np.frombuffer(out, np.float32).copy()


def take_audio() -> np.ndarray:
    import soundfile as sf

    x, sr = sf.read(TAKE / "take.wav", dtype="float32")
    assert sr == A.RATE, sr
    return x if x.ndim == 1 else x.mean(axis=1)


def envelope(x: np.ndarray, hop: int = 240) -> np.ndarray:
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
    cuts = [0.0]
    for k in range(len(beats) - 1):
        lo, hi = last[k] - 0.35, first[k + 1] + 0.35
        near = [(a, e) for a, e in quiet if e > lo and a < hi]
        if not near:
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
        cdb = envelope(clip)
        on = np.flatnonzero(cdb > floor)
        onset, offset = on[0] / 200, min(len(clip) / A.RATE, (on[-1] + 1) / 200)
        real = [j for j, s in enumerate(sp) if s]
        sp[real[0]][0] = max(onset, sp[real[0]][0] - 0.1)
        sp[real[-1]][1] = offset
        tempo = TEMPOS.get(b.id, TEMPO)
        clip = limit(tighten(clip, tempo))
        sp = [[s[0] / tempo, min(s[1] / tempo, len(clip) / A.RATE)] if s else None for s in sp]
        onset, offset = onset / tempo, offset / tempo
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
            for s, f in silences(envelope(clip), floor, 0.04):
                if s - 0.01 <= at <= f + 0.01:
                    sp[left] = [min(sp[left][0], s - 0.03), s]
                    sp[right] = [f, max(sp[right][1], f + 0.03)]
        gaps = silences(envelope(clip), floor, 0.08)
        for s_ in filter(None, sp):
            for a_, b_ in gaps:
                if a_ - 0.02 <= s_[0] < b_ < s_[1]:
                    s_[0] = b_
                if s_[0] < a_ < s_[1] <= b_ + 0.02:
                    s_[1] = a_
        spans = np.array([s if s else [np.nan, np.nan] for s in sp], float)
        np.savez(G.BEATS / f"{v.beat_key(tokens[k])}.npz", x=clip.astype(np.float32), spans=spans)
        words = [[w, round(t0 + s_[0], 2), round(t0 + s_[1], 2)] if s_ else [w, None, None] for w, s_ in zip(tokens[k], sp)]
        report.append({
            "words": words, "beat": b.id, "from": round(t0, 2), "to": round(t1, 2),
            "tempo": tempo, "speech": round(offset - onset, 2),
            "wpm": round(len(tokens[k]) / (offset - onset) * 60),
            "pauses (word, had, floor)": notes,
            "unmatched": [flat[j] for j in range(a, e) if st[j] and not any(
                _norm(flat[j]) == _norm(w) and abs(st[j][0] - s0) < 0.01 for w, s0, _ in heard)],
        })
    timings = [
        {"beat": r["beat"], "start": r["from"], "end": r["to"], "dur": round(r["to"] - r["from"], 2),
         "wpm": r["wpm"], "words": r["words"]}
        for r in report
    ]
    (VD / "board").mkdir(exist_ok=True)
    (VD / "board" / "beat_timings.json").write_text(json.dumps(timings, indent=1), encoding="utf-8")
    (TAKE / "cut_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    # ManimGX's speech cache in scenes/voice/ doesn't see that library/cache/gemini/beats/ changed: clear it
    for f in (VD / "scenes" / "voice").glob("*"):
        f.unlink()
    for r in report:
        print(r["beat"], f"{r['from']:7.2f}-{r['to']:7.2f}  {r['wpm']:3} wpm", r["pauses (word, had, floor)"],
              "| unmatched:", r["unmatched"] or "-")
    print("heard:", " ".join(w for w, _, _ in heard))


if __name__ == "__main__":
    {"check": check, "send": send, "cut": cut}[sys.argv[1]]()
