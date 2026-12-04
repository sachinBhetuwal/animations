from PIL import Image, ImageDraw
S = 4096; K = S / 1000
def P(*pts): return [(x*K, y*K) for x, y in pts]
bg = (14, 17, 24, 255)
im = Image.new("RGBA", (S, S), bg)
# glass: slightly tapered tumbler
top, bot = 270, 840
def xl(y): return 250 + (y-top)*60/(bot-top)
def xr(y): return 1000 - xl(y)
water = 535
mask = Image.new("L", (S, S), 0); m = ImageDraw.Draw(mask)
m.rounded_rectangle([xl(bot)*K, (bot-200)*K, xr(bot)*K, bot*K], 70*K, fill=255)
m.polygon(P((xl(water), water), (xr(water), water), (xr(bot-80), bot-80), (xl(bot-80), bot-80)), fill=255)
m.rectangle([0, 0, S, water*K], fill=0)
im.paste((46, 134, 222, 255), (0, 0), mask)
d = ImageDraw.Draw(im)
def line(a, b, w, c):
    d.line(P(a, b), fill=c, width=int(w*K))
    for x, y in (a, b): d.ellipse([(x-w/2)*K, (y-w/2)*K, (x+w/2)*K, (y+w/2)*K], fill=c)
# glass outline
white = (244, 246, 250, 255)
line((xl(top), top), (xl(bot-60), bot-60), 24, white)
line((xr(top), top), (xr(bot-60), bot-60), 24, white)
d.arc(P((xl(bot-60)-12, bot-132), (xl(bot-60)+132, bot+12)), 90, 180, fill=white, width=int(24*K))
d.arc(P((xr(bot-60)-132, bot-132), (xr(bot-60)+12, bot+12)), 0, 90, fill=white, width=int(24*K))
line((xl(bot-60)+60, bot), (xr(bot-60)-60, bot), 24, white)
# straw: straight above the water, jumped sideways below it
coral = (255, 107, 74, 255)
def straw(x0, y0, x1, y1, clip, w=62):
    layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(layer).line(P((x0, y0), (x1, y1)), fill=coral, width=int(w*K))
    keep = Image.new("L", (S, S), 0); ImageDraw.Draw(keep).rectangle([0, clip[0]*K, S, clip[1]*K], fill=255)
    im.paste(layer, (0, 0), Image.composite(layer.split()[3], Image.new("L", (S, S), 0), keep))
slope = -0.5  # x per y
fx = lambda y, off=0: 520 + slope*(y-water) + off
straw(fx(90), 90, fx(water+20), water+20, (0, water-9))
low = lambda y: 520 + 145 - 0.3*(y-water)
straw(low(water-20), water-20, low(765), 765, (water+9, 800))
d = ImageDraw.Draw(im)
im.resize((1024, 1024), Image.LANCZOS).convert("RGB").save("seemsnot_logo.png")
# preview: round crop at profile sizes
big = im.resize((1024, 1024), Image.LANCZOS)
sheet = Image.new("RGB", (1500, 640), (255, 255, 255)); x = 40
for s in (560, 320, 176, 98, 48):
    c = big.resize((s, s), Image.LANCZOS)
    a = Image.new("L", (s*4, s*4), 0); ImageDraw.Draw(a).ellipse([0, 0, s*4-1, s*4-1], fill=255)
    sheet.paste(c, (x, (640-s)//2), a.resize((s, s), Image.LANCZOS)); x += s + 50
sheet.save("seemsnot_logo_sizes.png")
