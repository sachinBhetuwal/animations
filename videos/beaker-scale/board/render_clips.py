import os, subprocess, sys, time
from kit.build import render_lock
out = "videos/beaker-scale/build/clips"
os.makedirs(out, exist_ok=True)
names = sys.argv[1:] or ["B031", "B051", "B042", "B041", "B021", "B062", "B052b"]
with render_lock("beaker-scale clips", polite=True):
    for n in names:
        t = time.time()
        r = subprocess.run(["systemd-run", "--user", "--scope", "-q", "-p", "MemoryMax=7G", "-p", "MemorySwapMax=3G", "--",
                            sys.executable, "-m", "manimgx", "render", "videos/beaker-scale/board/clips.py", n,
                            "-o", f"{out}/{n}.part.mp4"], capture_output=True, text=True, timeout=240)
        if r.returncode == 0:
            os.replace(f"{out}/{n}.part.mp4", f"{out}/{n}.mp4")
        print(n, r.returncode, round(time.time() - t, 1), "" if r.returncode == 0 else (r.stdout + r.stderr)[-1800:], flush=True)
