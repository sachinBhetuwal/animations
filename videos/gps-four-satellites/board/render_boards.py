"""Render every board still (540x960) and contact sheets: board/frames/B*.png, boards-1.png..."""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PY = ROOT / ".venv" / "Scripts" / "python.exe"
sys.path[:0] = [str(HERE)]
import boards  # noqa: E402

out = HERE / "frames"
out.mkdir(exist_ok=True)
only = sys.argv[1:]
files = []
for b in boards.STATES:
    f = out / f"{b}.png"
    files.append(str(f))
    if only and b not in only:
        continue
    name = "Board_" + b.replace(".", "_")
    r = subprocess.run([str(PY), "-m", "kit.stills", str(HERE / "boards.py"), name, "end", str(f)],
                       cwd=ROOT, capture_output=True, text=True)
    print(b, "ok" if r.returncode == 0 else r.stderr[-800:])
for i in range(0, len(files), 6):
    subprocess.run([str(PY), str(HERE / "sheet.py"), str(HERE / f"boards-{i // 6 + 1}.png"), *files[i:i + 6]], cwd=ROOT)
