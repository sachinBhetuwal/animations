"""Shared by every caption style: fonts, word timings, easing and the video writer.
Each style file defines draw(frame, t) and calls render(draw, name)."""
import json, re, subprocess
from pathlib import Path
import manimgx_fonts, imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SRC, OUT = ROOT / "source", ROOT / "videos"
FF = imageio_ffmpeg.get_ffmpeg_exe()
W, H, FPS = 1080, 1920, 30
CX, CY, MAXW = 470, 1410, 800          # caption band centre / width (platform safe zone)
SIZE, GOLD, WHITE = 88, (255, 194, 77), (255, 255, 255)
FONT_FILE = str(Path(manimgx_fonts.__file__).parent / "NotoSans[wght].ttf")
words = json.loads((SRC / "words.json").read_text())   # [text, start, end]

def load_font(size, weight):
    f = ImageFont.truetype(FONT_FILE, size)
    f.set_variation_by_axes([weight])
    return f

font = load_font(SIZE, 900)

def chunked(n, chars):
    """Groups of at most n words / chars characters, broken at punctuation."""
    out, cur = [], []
    for w in words:
        if cur and len(" ".join(x[0] for x in cur + [w])) > chars: out.append(cur); cur = []
        cur.append(w)
        if len(cur) == n or re.search(r"[.,!?:;]$", w[0]): out.append(cur); cur = []
    return out + ([cur] if cur else [])

def current(chunks, t, hold=0.5):
    """(chunk, start) on screen at time t, or None."""
    for i, c in enumerate(chunks):
        start = c[0][1]
        end = min(c[-1][2] + hold, chunks[i + 1][0][1] if i + 1 < len(chunks) else 1e9)
        if start <= t < end: return c, start

def back(x, s=2.6):                    # ease-out with overshoot, 0 -> 1
    x = min(max(x, 0), 1) - 1
    return 1 + (s + 1) * x**3 + s * x**2

def ease(x):
    return 1 - (1 - min(max(x, 0), 1)) ** 3

def sprite(text, color):
    """One outlined word with a soft drop shadow."""
    l, _, r, _ = font.getbbox(text, stroke_width=9)
    im = Image.new("RGBA", (r - l + 24, int(SIZE * 1.6)))
    d = ImageDraw.Draw(im)
    d.text((12 - l, SIZE * 1.15 + 6), text, font=font, anchor="ls", fill=(0, 0, 0, 150), stroke_width=9, stroke_fill=(0, 0, 0, 150))
    d.text((12 - l, SIZE * 1.15), text, font=font, anchor="ls", fill=color, stroke_width=9, stroke_fill=(0, 0, 0))
    return im

def paste(frame, img, cx, cy, scale=1.0, alpha=1.0):
    """Composite img centred on (cx, cy), scaled and faded."""
    if abs(scale - 1) > 1e-3:
        img = img.resize((max(1, round(img.width * scale)), max(1, round(img.height * scale))), Image.BICUBIC)
    if alpha < 1:
        img = img.copy(); img.putalpha(img.getchannel("A").point(lambda p: int(p * max(alpha, 0))))
    frame.alpha_composite(img, (round(cx - img.width / 2), round(cy - img.height / 2)))

def clean_frames():
    dec = subprocess.Popen([FF, "-v", "error", "-i", str(SRC / "s04_clean.mp4"), "-vf", f"scale={W}:{H}:flags=lanczos",
                            "-f", "rawvideo", "-pix_fmt", "rgba", "-"], stdout=subprocess.PIPE)
    while len(buf := dec.stdout.read(W * H * 4)) == W * H * 4:
        yield Image.frombytes("RGBA", (W, H), buf)

def writer(path, w=W, h=H):
    return subprocess.Popen([FF, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-",
        "-i", str(SRC / "s04_audio.m4a"), "-map", "0:v", "-map", "1:a", "-shortest", "-c:v", "libx264", "-crf", "19",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", str(path)], stdin=subprocess.PIPE)

def render(draw, name):
    OUT.mkdir(exist_ok=True)
    enc = writer(OUT / f"{name}.mp4")
    for n, f in enumerate(clean_frames()):
        draw(f, n / FPS); enc.stdin.write(f.tobytes())
    enc.stdin.close(); enc.wait(); print(OUT / f"{name}.mp4")
