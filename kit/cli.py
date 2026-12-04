"""`vid` command line (vid.cmd). Only the commands the pilot has needed so far."""

from __future__ import annotations

import html
import json
import sys
import tomllib
from dataclasses import replace
from pathlib import Path

import numpy as np

from kit import ROOT
from kit import audio as A


def project(slug: str) -> tuple[Path, dict]:
    d = ROOT / "videos" / slug
    return d, tomllib.loads((d / "project.toml").read_text(encoding="utf-8"))


def base_voice(slug: str):
    from kit.narrate import DEFAULT_VOICE, EdgeVoice, load_lexicon

    d, cfg = project(slug)
    v = cfg.get("voice", {})
    lex = d / "script" / "lexicon.yaml"
    if v.get("backend") == "gemini":
        from kit import gemini_voice as G

        return G.GeminiVoice(
            name=v.get("voice") or G.DEFAULT_GEMINI_VOICE,
            model=v.get("model") or G.DEFAULT_MODEL,
            profile=v.get("profile") or G.DEFAULT_PROFILE,
            style=v.get("style") or G.DEFAULT_STYLE,
            chain=replace(G.GEMINI_CHAIN, lufs=float(v.get("lufs", G.GEMINI_CHAIN.lufs))),
            lexicon=load_lexicon(lex) if lex.exists() else (),
        )
    return EdgeVoice(
        name=v.get("voice") or DEFAULT_VOICE,
        rate=int(str(v.get("rate", "0")).rstrip("%") or 0),
        pitch=int(str(v.get("pitch", "0")).replace("Hz", "") or 0),
        lexicon=load_lexicon(lex) if lex.exists() else (),
    )


def speech_for(slug: str, beat):
    """The beat's Speech through ManimGX's own cache (scenes\\voice), so scenes reuse it."""
    from manimgx.audio import cached

    d, _ = project(slug)
    return cached(beat.voice(base_voice(slug)), beat.text, d / "scenes" / "voice")


def cmd_readthrough(slug: str, gap: float = 0.25) -> None:
    """Voice every beat, join them with `gap` s, write build/readthrough.wav + .json."""
    from kit import narrate, script

    d, _ = project(slug)
    s = script.parse(d / "script" / "script.md")
    parts, rows, t = [], [], 0.0
    for b in s.beats.values():
        sp = speech_for(slug, b)
        y = sp.samples[:, 0]
        rows.append({"beat": b.id, "start": round(t, 3), "dur": round(len(y) / A.RATE, 3),
                     "words": [[w.text, round(w.start + t, 3), round(w.end + t, 3)] for w in sp.words]})
        parts += [y, np.zeros(int(gap * A.RATE), np.float32)]
        t += len(y) / A.RATE + gap
        spoken = len(" ".join(narrate.respell(w, base_voice(slug).lexicon) for w in b.text.split()).split())
        print(f"{b.id:7} {len(y)/A.RATE:5.2f} s  {spoken / (len(y)/A.RATE) * 60:4.0f} wpm  {b.text}")
    out = d / "build"
    out.mkdir(exist_ok=True)
    narrate.write_wav(out / "readthrough.wav", np.concatenate(parts))
    (out / "readthrough.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    print(f"total {t:.1f} s -> {out / 'readthrough.wav'}")


AUDITION_TEXT = (
    "Painting this ball takes exactly as much paint as the side of this can. "
    "Not roughly. Exactly. / But why would a ball match a can? /0.3 "
    "Slice both with two parallel cuts. The band on the ball, and the band on the can, "
    "have the same area. / Two pi r, times two r, /0.3 is four pi r squared."
)
AUDITION_VOICES = [
    "en-US-AndrewMultilingualNeural", "en-US-BrianMultilingualNeural",
    "en-US-AvaMultilingualNeural", "en-US-EmmaMultilingualNeural",
    "en-US-ChristopherNeural", "en-GB-RyanNeural", "en-GB-SoniaNeural",
    "en-AU-WilliamMultilingualNeural",
]


def cmd_audition(rates: str = "0,8") -> None:
    """Read the same test script with each voice at each rate; write library/audition/index.html."""
    from kit import script as S
    from kit.narrate import EdgeVoice, write_wav

    out = ROOT / "library" / "audition"
    out.mkdir(parents=True, exist_ok=True)
    b = S.Beat("A", "", "", vo=AUDITION_TEXT, dir="rate +0 | pitch +3 | rate +0 | rate +0 | rate -10, pitch -3")
    S._finish(b)
    cells = []
    for v in AUDITION_VOICES:
        row = []
        for r in (int(x) for x in rates.split(",")):
            f = out / f"{v}_{r:+d}.wav"
            if not f.exists():
                y, _ = EdgeVoice(name=v, rate=r, phrases=b.phrases).render(b.text)
                write_wav(f, y)
            row.append(f'<td><audio controls preload="none" src="{f.name}"></audio><br><small>rate {r:+d}%</small></td>')
            print("ok", f.name)
        cells.append(f"<tr><th>{html.escape(v)}</th>{''.join(row)}</tr>")
    (out / "index.html").write_text(
        "<!doctype html><meta charset=utf-8><title>Voice audition</title>"
        "<style>body{font:15px system-ui;margin:24px;background:#111;color:#eee}td,th{padding:8px 14px;text-align:left}</style>"
        f"<h2>edge-tts audition</h2><p>{html.escape(b.text)}</p>"
        "<p>Same per-phrase direction and cleanup chain as the video. Pick one voice and rate.</p>"
        f"<table>{''.join(cells)}</table>", encoding="utf-8")
    print(out / "index.html")


def cmd_voice(slug: str, *sections: str) -> None:
    """Gemini backend: voice each script section (or the given S-ids) in ONE request, so the
    free tier's ~10 requests/day cover a whole script. Sections already voiced are skipped;
    run `vid readthrough` afterwards (it then spends no requests)."""
    from kit import script
    from kit.narrate import respell

    v = base_voice(slug)
    if not hasattr(v, "voice_batch"):
        print("vid voice is for [voice] backend = \"gemini\"; edge voices per beat in readthrough")
        return
    d, _ = project(slug)
    s = script.parse(d / "script" / "script.md")
    for sid in sections or list(s.sections):
        beats = [b for b in s.beats.values() if b.section == sid]
        todo = [b for b in beats if v._from_batch(
            [t for w in b.text.split() for t in respell(w, v.lexicon).split()]) is None]
        if not todo:
            print(f"{sid}: already voiced ({len(beats)} beats)")
            continue
        try:
            v.voice_batch([b.text for b in beats])
        except RuntimeError as e:
            print(f"{sid}: FAILED, stopping: {str(e)[:400]}")
            return
        print(f"{sid}: voiced {len(beats)} beats in one request")


def main(argv: list[str]) -> None:
    if not argv:
        print("vid readthrough <slug> | voice <slug> [S01 ...] | audition [rates]")
        return
    cmd, *rest = argv
    if cmd == "mix":
        from kit import mix

        print(json.dumps(mix.mix(*rest), indent=1))
        return
    if cmd == "captions":
        from kit import caption_layer

        print(caption_layer.apply(*rest))
        return
    if cmd in ("qa", "deliver"):
        import kit.short as ks

        ks.configure(ROOT / "videos" / rest[0] / "look.py")
        if cmd == "qa":
            from kit import qa

            rep = qa.run(*rest)
            for c in rep["checks"]:
                print(f"{c['status'].upper():7} {c['name']}: {c['detail'][:150]}")
            print("blockers:", rep["blockers"] or "none")
        else:
            from kit import deliver

            deliver.run(*rest)
        return
    if cmd == "render":
        from kit import build

        build.main(rest)
        return
    {"readthrough": cmd_readthrough, "audition": cmd_audition, "voice": cmd_voice}[cmd](*rest)


if __name__ == "__main__":
    main(sys.argv[1:])
