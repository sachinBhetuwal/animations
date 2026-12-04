"""Beat start / duration in the APPROVED paced take (build/readthrough_gemini_paced.wav), for shots.yaml `t`.
Same cuts and atempo factors as even_pace.py (cap 180). Writes build/beat_times.json.
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/braess-long/sound/beat_times.py
"""
import io, contextlib, importlib.util, json
from pathlib import Path
import soundfile as sf
VD = Path(__file__).resolve().parents[1]
CAP = 180.0
with contextlib.redirect_stdout(io.StringIO()):
    spec = importlib.util.spec_from_file_location("bp", VD / "sound/beat_pace.py")
    bp = importlib.util.module_from_spec(spec); spec.loader.exec_module(bp)
rows = bp.rows
info = sf.info(VD / "build/readthrough_gemini.wav"); total = info.frames / info.samplerate
cuts = [0.0] + [(rows[i][2] + rows[i + 1][1]) / 2 for i in range(len(rows) - 1)] + [total]
out, t = {}, 0.0
for i, (bid, s, e, n, w) in enumerate(rows):
    f = max(CAP / w, 0.82) if w > CAP else 1.0
    seg = (cuts[i + 1] - cuts[i]) / f
    speech0 = t + (s - cuts[i]) / f
    out[bid] = {"seg": [round(t, 2), round(seg, 2)], "speech": [round(speech0, 2), round((e - s) / f, 2)]}
    t += seg
(VD / "build/beat_times.json").write_text(json.dumps(out, indent=1))
for k, v in out.items(): print(k, v["seg"])
print("total", round(t, 1))
