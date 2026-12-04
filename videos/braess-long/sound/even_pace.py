"""Slow only the rushed beats of the joined Gemini take (time-stretch, pitch kept), others untouched.
    PYTHONPATH=. ~/.local/share/uv/tools/manimgx/bin/python videos/braess-long/sound/even_pace.py [cap_wpm=180]
Reads beat times from beat_pace.py's alignment; cuts at the middle of each gap between beats;
beats above the cap get atempo = cap / wpm (never below 0.82). Writes build/readthrough_gemini_paced.wav.
"""
import io, contextlib, importlib.util, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from kit import ffmpeg
from kit.narrate import write_wav
VD = Path(__file__).resolve().parents[1]
CAP = float(sys.argv[1]) if len(sys.argv) > 1 else 180.0
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    spec = importlib.util.spec_from_file_location("bp", VD / "sound/beat_pace.py")
    bp = importlib.util.module_from_spec(spec); spec.loader.exec_module(bp)
rows = bp.rows
x, sr = sf.read(VD / "build/readthrough_gemini.wav")
cuts = [0.0] + [(rows[i][2] + rows[i + 1][1]) / 2 for i in range(len(rows) - 1)] + [len(x) / sr]
out, total_before = [], len(x) / sr
for i, (bid, s, e, n, w) in enumerate(rows):
    seg = x[int(cuts[i] * sr):int(cuts[i + 1] * sr)]
    if w > CAP:
        f = max(CAP / w, 0.82)
        p = subprocess.run([ffmpeg(), "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", str(seg.shape[1] if seg.ndim > 1 else 1),
                            "-i", "-", "-filter:a", f"atempo={f:.4f}", "-f", "f32le", "-"],
                           input=seg.astype(np.float32).tobytes(), capture_output=True, check=True).stdout
        ch = seg.shape[1] if seg.ndim > 1 else 1
        seg = np.frombuffer(p, np.float32).reshape(-1, ch) if ch > 1 else np.frombuffer(p, np.float32)
        print(f"{bid}: {w:.0f} -> {w * f:.0f} wpm")
    out.append(seg)
y = np.concatenate(out)
write_wav(VD / "build/readthrough_gemini_paced.wav", y)
words = sum(r[3] for r in rows)
print(f"{total_before:.1f} s -> {len(y) / sr:.1f} s ({len(y) / sr / 60:.2f} min), {words / (len(y) / sr) * 60:.0f} wpm overall")
