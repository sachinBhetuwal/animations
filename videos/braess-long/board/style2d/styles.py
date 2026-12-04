"""Three 2D diagram looks for the same frame (map + minutes + trip sums), 16:9, to pick one.
    cd videos/braess-long/board/style2d && manimgx inspect styles.py <Scene> -t end -o <name>.png
"""
import numpy as np
import manimgx as m

HOME, A, B, WORK = np.array([-6.1, -0.1, 0]), np.array([-2.7, 0.55, 0]), np.array([-1.9, -0.55, 0]), np.array([1.5, 0.1, 0])


def path(pts):
    v = m.VMobject(); v.set_points_smoothly([np.array(p, float) for p in pts]); return v


def roads():
    n1 = path([HOME, [-4.6, 0.25, 0], [-3.6, 0.6, 0], A])
    n2 = path([B, [-0.9, -0.6, 0], [0.4, -0.25, 0], WORK])
    h1 = path([A, [-1.8, 2.3, 0], [0.0, 3.0, 0], [1.3, 2.0, 0], WORK])
    h2 = path([HOME, [-5.4, -2.0, 0], [-3.6, -3.0, 0], [-2.2, -2.2, 0], B])
    sc = m.Line(A, B)
    return n1, n2, h1, h2, sc


def build(scene, bg, narrow, wide, short, ink, sub, font, glow=False, extra=None):
    scene.add(m.Rectangle(width=14.25, height=8.02).set_fill(bg, 1).set_stroke(width=0))
    if extra: extra(scene)
    n1, n2, h1, h2, sc = roads()
    for mob, col, w in ((h1, wide, 16), (h2, wide, 16), (n1, narrow, 6), (n2, narrow, 6), (sc, short, 10)):
        if glow:
            for k, op in ((3.2, 0.10), (2.0, 0.18)):
                g = mob.copy().set_stroke(col, w * k, opacity=op); scene.add(g)
        mob.set_stroke(col, w); scene.add(mob)
    for p, name in ((HOME, "home"), (WORK, "work")):
        scene.add(m.Dot(p, radius=0.16, color=ink))
        scene.add(m.Text(name, font=font, font_size=30, color=ink).next_to(p, m.UP if name == "home" else m.DOWN + m.LEFT * 0.6, buff=0.3))
    T = lambda s, c, fs=40: m.Text(s, font=font, font_size=fs, color=c, weight=m.BOLD)
    scene.add(T("20", narrow).move_to([-4.3, 0.85, 0]), T("20", narrow).move_to([-0.2, -0.95, 0]),
              T("45", wide).move_to([0.2, 3.45, 0]), T("45", wide).move_to([-4.0, -3.4, 0]),
              T("0", short, 34).move_to([-1.85, 0.35, 0]))
    # traffic dots on the top way
    for t in np.linspace(0.1, 0.9, 7):
        scene.add(m.Dot(n1.point_from_proportion(t), radius=0.07, color=ink))
    for t in np.linspace(0.08, 0.92, 9):
        scene.add(m.Dot(h2.point_from_proportion(t), radius=0.07, color=ink))
    x0 = 4.55
    row1 = m.VGroup(T("20", narrow, 56), T("+", sub, 56), T("45", wide, 56), T("=", sub, 56), T("65", ink, 64)).arrange(m.RIGHT, buff=0.22).move_to([x0, 1.0, 0])
    row2 = m.VGroup(T("40", narrow, 50), T("+", sub, 50), T("0", short, 50), T("+", sub, 50), T("40", narrow, 50), T("=", sub, 50), T("80", ink, 58)).arrange(m.RIGHT, buff=0.15).move_to([x0, -0.9, 0])
    lab1 = m.Text("before", font=font, font_size=26, color=sub).next_to(row1, m.UP, buff=0.22).align_to(row1, m.LEFT)
    lab2 = m.Text("with the shortcut", font=font, font_size=26, color=sub).next_to(row2, m.UP, buff=0.22).align_to(row2, m.LEFT)
    rule = m.Line([x0 - 2.1, 0.3, 0], [x0 + 2.1, 0.3, 0]).set_stroke(sub, 2, opacity=0.6)
    scene.add(row1, row2, lab1, lab2, rule)


def paper_bg(scene):
    rng = np.random.default_rng(1); h, w = 360, 640
    base = np.array([244, 239, 228], float); img = np.ones((h, w, 4)); img[..., :3] = base / 255
    n = rng.normal(0, 0.018, (h, w))[..., None]; img[..., :3] = np.clip(img[..., :3] + n, 0, 1)
    yy, xx = np.mgrid[0:h, 0:w]; vig = 1 - 0.10 * (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    img[..., :3] *= vig[..., None]
    im = m.ImageMobject((img * 255).astype(np.uint8)); im.scale_to_fit_width(14.22); scene.add(im)


def blueprint_bg(scene):
    for x in np.arange(-7, 7.1, 0.5):
        scene.add(m.Line([x, -4.1, 0], [x, 4.1, 0]).set_stroke("#ffffff", 1, opacity=0.12 if x % 2 else 0.22))
    for y in np.arange(-4, 4.1, 0.5):
        scene.add(m.Line([-7.2, y, 0], [7.2, y, 0]).set_stroke("#ffffff", 1, opacity=0.12 if y % 2 else 0.22))


class Paper(m.Scene):
    def construct(self):
        build(self, "#f4efe4", "#d9822b", "#3f6e9e", "#2e9c6a", "#2b2b2b", "#7a7468", "Noto Sans", extra=paper_bg)
        self.wait(0.1)


class Night(m.Scene):
    def construct(self):
        build(self, "#0f1720", "#ffb347", "#5fa8e8", "#5fe0a0", "#f2f2f2", "#8b97a6", "Noto Sans", glow=True)
        self.wait(0.1)


class Blueprint(m.Scene):
    def construct(self):
        build(self, "#1f4f86", "#ffd27a", "#ffffff", "#8ff0c8", "#ffffff", "#bcd3ee", "Noto Sans", extra=blueprint_bg)
        self.wait(0.1)
