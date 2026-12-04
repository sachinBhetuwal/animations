"""Flat layout sketch of each section's hero shot on the 9:16 safe-zone grid (shapes only, no look).

    ~/.local/share/uv/tools/manimgx/bin/python videos/phantom-jam/board/layout_sketch.py
Writes board/layout_sketch.png. Grid from kit/layout.py (px of 1080x1920); hard UI = red, strict = orange.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).with_name("layout_sketch.png")
S = 0.25  # panel scale: 270 x 480
W, H = int(1080 * S), int(1920 * S)
STAGE, CORE, TOP, CAP = (60, 470, 880, 1330), (60, 470, 880, 1240), (60, 250, 1020, 460), (60, 1340, 880, 1490)
HARD = [(0, 0, 1080, 230), (0, 1500, 1080, 1920), (920, 900, 1080, 1500)]  # status/search, title block, button rail
STRICT = [(0, 0, 1080, 270), (0, 1250, 1080, 1920)]
RED, CAR, YOU, GOLD, CYAN = (255, 42, 42), (226, 225, 218), (255, 122, 26), (255, 193, 77), (92, 225, 255)
try:
    F = ImageFont.truetype("DejaVuSans.ttf", 13)
    FB = ImageFont.truetype("DejaVuSans-Bold.ttf", 15)
except OSError:
    F = FB = ImageFont.load_default()


def sc(b):
    return tuple(int(v * S) for v in b)


def car(d, x, y, w=60, h=30, c=CAR, brake=0.0):
    d.rounded_rectangle(sc((x - w / 2, y - h / 2, x + w / 2, y + h / 2)), 3, fill=c)
    if brake:
        r = tuple(int(30 + (v - 30) * brake) for v in RED)
        d.rectangle(sc((x + w / 2 - 6, y - h / 2, x + w / 2, y + h / 2)), fill=r)


def ring_oval(d, box, cars=0, knot=None, you=None):
    d.ellipse(sc(box), outline=(235, 235, 235), width=3)
    import math
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    rx, ry = (box[2] - box[0]) / 2, (box[3] - box[1]) / 2
    for i in range(cars):
        a = 2 * math.pi * i / cars
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        c = RED if knot and knot[0] <= i <= knot[1] else (YOU if i == you else CAR)
        d.ellipse(sc((x - 13, y - 13, x + 13, y + 13)), fill=c)


def board(d, box, text):
    d.rectangle(sc(box), fill=(30, 22, 8), outline=GOLD, width=2)
    d.text(sc(((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)), text, fill=GOLD, font=F, anchor="mm")


def gate(d, x, y):
    d.rectangle(sc((x - 70, y - 50, x + 70, y + 50)), fill=(20, 20, 24), outline=(255, 170, 40), width=2)


def panel(title, draw_fn):
    im = Image.new("RGB", (W, H), (58, 64, 74))
    d = ImageDraw.Draw(im, "RGBA")
    d.rectangle((0, 0, W, int(700 * S)), fill=(40, 52, 66))  # stands / dome band
    draw_fn(d)
    for b in STRICT:
        d.rectangle(sc(b), outline=(255, 150, 40, 200), width=1)
    for b in HARD:
        d.rectangle(sc(b), fill=(255, 40, 40, 60), outline=(255, 40, 40, 200))
    d.rectangle(sc(CORE), outline=(120, 255, 160, 200), width=1)
    d.rectangle(sc(TOP), outline=(160, 200, 255, 160), width=1)
    d.rectangle(sc(CAP), fill=(255, 255, 255, 40), outline=(255, 255, 255, 140))
    d.text(sc((470, 1415)), "captions", fill=(255, 255, 255), font=F, anchor="mm")
    return im, title


def hook(d):  # HOOK_LOW: near arc lower right -> upper left, gate at (250, 760)
    board(d, (600, 270, 1000, 440), "CARS 25>30")
    gate(d, 250, 760)
    for i, (x, y) in enumerate([(720, 1150), (580, 1030), (470, 930), (390, 850)]):
        car(d, x, y, 220 - i * 40, 110 - i * 20, brake=1.0 if i == 0 else 0.5)
    for i in range(3):
        car(d, 250, 760 - 25 + i * 0, 60, 30)
    d.line(sc((820, 1220, 370, 820)), fill=RED, width=3)


def circle(d):  # B02.3 chase
    board(d, (300, 280, 760, 430), "CARS 25 / DRIVE SAFELY")
    for i, s in enumerate([1.0, 0.7, 0.5, 0.36]):
        car(d, 470, 1150 - i * 170 * s ** 0.3, 360 * s, 170 * s, brake=0.3 if i == 2 else 0)


def more(d):  # B03.1 YOU_CHASE
    board(d, (300, 280, 760, 430), "CARS 30 / RUN 2")
    for i, s in enumerate([1.0, 0.6, 0.42, 0.32]):
        car(d, 470, 1130 - i * 160 * s ** 0.3, 380 * s, 180 * s, c=YOU if i == 0 else CAR)


def jam(d):  # B04.1 KNOT_LOW
    for i in range(6):
        car(d, 150 + i * 120, 980 - i * 25, 150, 76, brake=1.0)
        d.ellipse(sc((100 + i * 120, 1030 - i * 25, 210 + i * 120, 1060 - i * 25)), fill=(255, 42, 42, 90))
    d.line(sc((150, 760, 860, 690)), fill=(240, 240, 240), width=2)


def why(d):  # B05.1 GAP_SIDE
    car(d, 230, 950, 330, 150, c=YOU)
    car(d, 720, 950, 330, 150)
    d.rectangle(sc((395, 1020, 555, 1032)), fill=GOLD)
    for x in range(395, 560, 22):
        d.line(sc((x, 1036, x, 1050)), fill=(255, 255, 255), width=1)


def drivers(d):  # B06.1 BOARD replay
    board(d, (80, 520, 860, 1180), "")
    ring_oval(d, (220, 560, 720, 830), cars=25)
    ring_oval(d, (220, 880, 720, 1150), cars=30, knot=(4, 11))


def road(d):  # B07.1 HIGHWAY_3Q
    board(d, (380, 300, 700, 420), "7:40 > 7:50")
    for lane in range(3):
        for k in range(5):
            car(d, 160 + k * 150 + lane * 40, 820 + lane * 140, 110, 55, brake=1.0 if k < 3 else 0)


def end(d):  # B08.1 GATE_3Q
    board(d, (600, 270, 1000, 440), "CARS 30>25")
    ring_oval(d, (120, 620, 860, 1220), cars=25)
    gate(d, 200, 1180)


panels = [panel(*a) for a in [("S01 hook", hook), ("S02 circle", circle), ("S03 five more", more),
                              ("S04 it jams", jam), ("S05 why (gap)", why), ("S06 replay", drivers),
                              ("S07 your road", road), ("S08 five less", end)]]
pad = 16
sheet = Image.new("RGB", (4 * W + 5 * pad, 2 * (H + 26) + 3 * pad), (18, 18, 22))
d = ImageDraw.Draw(sheet)
for k, (im, t) in enumerate(panels):
    x, y = pad + (k % 4) * (W + pad), pad + (k // 4) * (H + 26 + pad)
    d.text((x, y), t, fill=(240, 240, 240), font=FB)
    sheet.paste(im, (x, y + 22))
sheet.save(OUT)
print(OUT)
