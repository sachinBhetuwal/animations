"""honest-map look-dev frame and final-renderer hero stills (Gate C).

    python -m kit.stills videos/honest-map/board/lookdev.py LookDev end videos/honest-map/board/lookdev.png
    python -m kit.stills videos/honest-map/board/lookdev.py LookDevSafe end videos/honest-map/board/lookdev_safe.png
    python -m kit.stills videos/honest-map/board/lookdev.py HeroS01 end videos/honest-map/board/hero_s01.png
    ... HeroS02 … HeroS07  (one per section; the beat is in each docstring, see shots.yaml)

Everything here is the final renderer: PBR desk, lamp spot with shadows, the textured world
mesh from world.py, glowing lines (unlit tubes + bloom), pinned 2D type and the real caption.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parents[2])]

import manimgx as m
import numpy as np

import world as W
from kit import captions, layout, three
from look import LOOK

m.config.pixel_width, m.config.pixel_height = 1080, 1920
m.config.background_color = LOOK.background
X, Q = LOOK.extra, LOOK.q
DEG = m.DEGREES
CORE = layout.STAGE_CORE.center
R = W.R
MLAT = (-W.MERC_LAT, W.MERC_LAT)


def mat(name):
    return m.Material(**X["materials"][name])


def setup(scene, phi, theta, zoom, focal, pin, screen=CORE, room=True, desk=True, lamp_to=None):
    cam = scene.camera
    cam.tone_mapping = "agx"
    cam.exposure = X["exposure"]
    cam.bloom = X["bloom"]
    cam.ambient_occlusion = X["ssao"]
    scene.set_camera_orientation(phi=phi * DEG, theta=theta * DEG, zoom=zoom, focal_distance=focal)
    scene.add(m.EnvironmentLight(intensity=X["env"]),
              # the sun's shadow map is fitted to the whole room (dome r 60): too coarse, so only
              # the lamp (a tight cone) casts shadows
              m.SunLight(np.array(X["key"], float), color=X["key_color"], intensity=X["key_i"], shadows=False),
              m.SunLight(np.array(X["rim"], float), color=X["rim_color"], intensity=X["rim_i"], shadows=False),
              m.SpotLight(location=np.array(X["lamp_pos"], float),
                          toward=np.array(lamp_to if lamp_to is not None else X["lamp_to"], float),
                          color=X["room"]["lamp"], intensity=X["lamp_i"], radius=X["lamp_range"],
                          angle=X["lamp_angle"] * DEG, softness=X["lamp_soft"], shadows=True))
    scene.pin, scene.screen = np.asarray(pin, float), np.asarray(screen, float)
    three.pin_to_screen(scene, scene.pin, scene.screen)
    if room:
        scene.add(W.room_dome(X["room"]))
    if desk:
        scene.add(W.desk(X["room"]))


def at(scene, p):
    """Screen point (pinned 2D layer) of world point p."""
    return W.screen_point(scene, p, scene.pin, scene.screen)


def pinned(scene, *mobs):
    scene.add_fixed_in_frame_mobjects(*mobs)


def caption(text):
    return captions.chunk_mobject(text.split(), None, LOOK.captions)


def label(text, color, size="small", weight=None):
    return m.Text(text, font=LOOK.font, font_size=LOOK.type_scale[size], color=color, weight=weight or m.BOLD)


def tag(text, color, size=34):
    """Cartographic lettering, set straight onto the scene: italic serif in the quantity
    colour with a soft dark halo for legibility (as printed maps do). No boxes, no pills
    (user, Gate C: rounded-rectangle tags read as generic AI video)."""
    L = X["lettering"]
    t = m.Text(text, font=L["font"], slant=m.ITALIC, weight=m.BOLD if L["bold"] else m.NORMAL,
               font_size=size * L["scale"], color=color)
    t.set_stroke(L["halo"], width=L["halo_px"], opacity=L["halo_opacity"], background=True)
    return t


def leader(label_mob, point, color, side=None):
    """A hairline from the label to what it names, ending in a small dot."""
    L = X["lettering"]
    p = np.asarray(point, float)
    c = label_mob.get_center()
    d = p - c
    if side is None:
        side = m.RIGHT if abs(d[0]) > abs(d[1]) * 1.5 and d[0] > 0 else (m.LEFT if abs(d[0]) > abs(d[1]) * 1.5 else (m.UP if d[1] > 0 else m.DOWN))
    start = label_mob.get_edge_center(side) + 0.08 * side
    line = m.Line(start, p, color=color, stroke_width=L["leader_px"], stroke_opacity=0.85)
    line.set_stroke(L["halo"], width=L["leader_px"] + 3, opacity=0.35, background=True)
    dot = m.Dot(p, radius=0.03, color=color)
    return m.VGroup(line, dot)


def globe(center=(0, 0, 0)):
    return W.world_mesh("sphere", W.world_texture(X["globe_tex"]), center=center, material=mat("globe"))


def flat_map(kind, origin=(0.0, 0.0)):
    lat = MLAT if kind == "mercator" else (-90, 90)
    return W.world_mesh(kind, W.world_texture(X["globe_tex"]), lat_range=lat, origin=origin, material=mat("paper"))


def highlight(kind, pred, color, name, lift=0.006, glow=0.0, **pos):
    tex = W.mask_texture(pred, color, name, glow=glow)
    lat = MLAT if kind == "mercator" else (-90, 90)
    return W.world_mesh(kind, tex, lat_range=lat, lit=False, lift=lift, step=0.5, **pos)


def map_dim(kind, opacity=0.5, origin=(0.0, 0.0)):
    """A dark veil over a flat map (everything but the highlights steps back)."""
    lat = MLAT if kind == "mercator" else (-90, 90)
    tex = np.zeros((4, 4, 4), np.uint8)
    tex[..., 3] = int(255 * opacity)
    tex.flags.writeable = False
    return W.world_mesh(kind, tex, lat_range=lat, lit=False, lift=0.003, step=4.0, origin=origin)


def coast_glow(kind, pred, color, radius=None, lift=0.009, min_pts=30, **pos):
    g = m.Group()
    for r in W.rings(pred, min_pts=min_pts):
        g.add(W.glow_tube(W.outline_points(r, kind, lift=lift, **pos), color, radius or X["line_r"], closed=True))
    return g


def greenland_copy(kind, dst, color=None, lift=0.012, opacity=0.9, radius=0.008, **pos):
    """A true-size Greenland moved rigidly on the sphere so its centre sits at `dst`, then
    drawn through `kind`: filled flat polygons + a glowing edge."""
    color = color or Q("greenland")
    g = m.Group()
    for r in W.rings(W.is_greenland, min_pts=30):
        rr = W.rotate_to(r, W.GREENLAND_C, dst)
        pts = W.outline_points(rr, kind, lift=lift, **pos)
        g.add(W.flat_fill(pts, color, opacity))
        g.add(W.glow_tube(pts + [0, 0, 0.002], "#E8FBFF", radius, closed=True))
    return g


def map_frame(kind, color, radius=0.014, lift=0.01, origin=(0.0, 0.0)):
    """The map's outer edge as a glowing line (gold = the honest map)."""
    if kind == "equal_earth":
        la = np.linspace(-90, 90, 181)
        right = np.c_[np.full_like(la, W.LON0 + 180), la]
        left = np.c_[np.full_like(la, W.LON0 - 180), la[::-1]]
        ring = np.r_[right, left]
    else:
        lat = MLAT if kind == "mercator" else (-90, 90)
        e, w_ = W.LON0 + 180, W.LON0 - 180
        ring = np.array([[w_, lat[0]], [e, lat[0]], [e, lat[1]], [w_, lat[1]]], float)
    return W.glow_tube(W.outline_points(ring, kind, lift=lift, origin=origin), color, radius, closed=True)


def headline_strip(date="4 SEPT 2026", line="UN GENERAL ASSEMBLY VOTES TO RETIRE MERCATOR"):
    """Our own news strip (no outlet or UN branding): ink bar, gold rule, white type."""
    x0, y0, x1, y1 = layout.TOP.units
    w = x1 - x0
    bar = m.Rectangle(width=w, height=0.62, fill_color="#0B1730", fill_opacity=0.92, stroke_width=0)
    rule = m.Rectangle(width=w, height=0.05, fill_color=Q("area"), fill_opacity=1, stroke_width=0)
    tg = m.Rectangle(width=1.55, height=0.62, fill_color=Q("lie"), fill_opacity=1, stroke_width=0)
    tg_t = m.Text("WORLD", font=LOOK.font, weight=m.HEAVY, font_size=30, color="#FFFFFF")
    head = m.Text(line, font=LOOK.font, weight=m.BOLD, font_size=24, color="#FFFFFF")
    sub = m.Text(date + "  ·  RESOLUTION “CORRECT THE MAP”", font=LOOK.font, weight=m.MEDIUM, font_size=20,
                 color="#C9D3E3")
    top = y1 - 0.08
    bar.move_to([0, top - 0.31, 0])
    rule.next_to(bar, m.DOWN, buff=0)
    tg.move_to([x0 + 0.775, bar.get_center()[1], 0])
    tg_t.move_to(tg)
    head.next_to(tg, m.RIGHT, buff=0.18).align_to(bar, m.UP).shift(0.09 * m.DOWN)
    if head.get_right()[0] > x1 - 0.1:
        head.scale_to_fit_width(x1 - 0.1 - head.get_left()[0]).next_to(tg, m.RIGHT, buff=0.18).align_to(bar, m.UP).shift(0.09 * m.DOWN)
    sub.next_to(head, m.DOWN, buff=0.07, aligned_edge=m.LEFT)
    if sub.get_right()[0] > x1 - 0.1:
        sub.scale_to_fit_width(x1 - 0.1 - head.get_left()[0]).next_to(head, m.DOWN, buff=0.07, aligned_edge=m.LEFT)
    return m.VGroup(bar, rule, tg, tg_t, head, sub)


def vote_counter(yes=164, no=1):
    big = LOOK.type_scale["vote"]
    serif = X["lettering"]["font"]
    a = m.Text(str(yes), font=serif, weight=m.BOLD, font_size=big, color=Q("area"))
    d = m.Text("–", font=serif, weight=m.BOLD, font_size=big * 0.8, color=LOOK.highlight)
    b = m.Text(str(no), font=serif, weight=m.BOLD, font_size=big, color=LOOK.muted)
    row = m.VGroup(a, d, b).arrange(m.RIGHT, buff=0.22, aligned_edge=m.DOWN)
    d.move_to([d.get_center()[0], b.get_center()[1], 0])  # old-style figures: centre on the short "1"
    rule = m.Line(row.get_corner(m.DL) + 0.12 * m.DOWN, row.get_corner(m.DR) + 0.12 * m.DOWN, color=Q("area"),
                  stroke_width=2)
    la = m.Text("in favour", font=serif, slant=m.ITALIC, weight=m.BOLD, font_size=34, color=Q("area"))
    lb = m.Text("against", font=serif, slant=m.ITALIC, weight=m.BOLD, font_size=34, color=LOOK.muted)
    la.next_to(rule, m.DOWN, buff=0.1).align_to(a, m.LEFT)
    lb.next_to(rule, m.DOWN, buff=0.1).align_to(b, m.RIGHT)
    g = m.VGroup(row, rule, la, lb)
    for t in (a, d, b, la, lb):  # a soft halo, no plate
        t.set_stroke("#05070D", width=5, opacity=0.45, background=True)
    return g


def paper_tube(opacity_rims=1.0):
    """Lambert's paper: the world pushed onto a translucent gold tube + glowing gold rims."""
    tube = W.world_mesh("tube", W.land_texture(X["tube_tex"]), lit=False, lift=0.0)
    th = np.linspace(0, 2 * np.pi, 181)
    rims = m.Group(*[W.glow_tube(np.c_[R * np.cos(th), R * np.sin(th), np.full_like(th, z)], Q("area"), 0.012,
                                 opacity=opacity_rims) for z in (-R, R)])
    return tube, rims


# ── look-dev frame ──────────────────────────────────────────────────────────────────────
class LookDev(m.ThreeDScene):
    """The set and every colour role: the globe floating over the desk under the lamp, the
    paper tube's gold rim, the Mercator sheet on the desk, title in TOP, the palette as
    labelled chips, a real caption."""

    def construct(self):
        setup(self, 66, -80, 1.15, 24, [0, -0.6, -0.4], CORE + np.array([0.0, 0.25, 0]))
        self.add(flat_map("mercator", origin=(0.4, 3.2)))
        self.add(globe())
        th = np.linspace(0, 2 * np.pi, 181)
        self.add(W.glow_tube(np.c_[R * np.cos(th), R * np.sin(th), np.zeros_like(th)], Q("area"), 0.012))
        title = m.Text("Every map lies", font=LOOK.font, weight=m.HEAVY, font_size=LOOK.type_scale["title"] * 0.8,
                       color=LOOK.highlight)
        layout.place(title, "TOP", align="top")
        chips = m.VGroup()
        for name in ("greenland", "africa", "stretch", "squash", "area", "lie"):
            dot = m.Circle(radius=0.11, fill_color=Q(name), fill_opacity=1, stroke_width=0)
            txt = m.Text(name, font=LOOK.font, weight=m.MEDIUM, font_size=24, color=LOOK.text)
            chips.add(m.VGroup(dot, txt).arrange(m.RIGHT, buff=0.1))
        chips.arrange_in_grid(rows=2, buff=(0.35, 0.18)).next_to(title, m.DOWN, buff=0.22)
        pinned(self, title, chips, caption("Every map picks its lie."))
        self.wait(0.1)


class LookDevSafe(LookDev):
    def construct(self):
        super().construct()
        self.add_fixed_in_frame_mobjects(layout.overlay())
        self.wait(0.1)


# ── S01 hook ─────────────────────────────────────────────────────────────────────────────
class HeroS01(m.ThreeDScene):
    """B01.1 end 'to stop making Africa look small': the Mercator map lies on the desk under
    the lamp; our headline strip in TOP; the 164–1 counter has slammed in; Africa lit."""

    def construct(self):
        pin = W.on_desk(W.mercator(-14.0, 33.0))
        setup(self, 14, -90, 1.7, 22, pin, CORE + np.array([0.0, -0.45, 0]))
        self.add(flat_map("mercator"))
        self.add(highlight("mercator", W.is_africa, Q("africa"), "africa", glow=0.6))
        self.add(coast_glow("mercator", W.is_africa, "#FFD2A6", radius=0.007))
        strip = headline_strip()
        votes = vote_counter().scale(0.62)
        votes.next_to(strip, m.DOWN, buff=0.25).align_to(strip, m.LEFT)
        pinned(self, strip, votes, caption("to stop making Africa look small."))
        self.wait(0.1)


# ── S02 a ball won't lie flat ───────────────────────────────────────────────────────────
class HeroS02(m.ThreeDScene):
    """B02.1 'Press an orange peel flat, and it tears.': the globe floats over the desk; in
    front, an orange-skin dome pressed most of the way flat, its eight petals torn apart."""

    def construct(self):
        setup(self, 58, -90, 1.6, 22, [0, -1.5, -0.9], CORE + np.array([0.0, -0.2, 0]),
              lamp_to=(0.0, -1.5, -1.9))
        self.add(globe(center=(0.1, 0.5, 0.0)))
        V, F, S, A = W.peel_points(0.8, Rp=0.95, center=(-0.05, -2.45), res=(192, 32))
        rng = np.random.default_rng(4)
        n = len(V)
        dimple = 0.86 + 0.14 * rng.random(n) ** 2  # pitted skin
        tip = np.clip((S - 1.35) / 0.25, 0, 1)  # the torn petal tips show the pale pith
        base = W._rgb("#F2780C")
        pith = W._rgb("#F6E7C8")
        col = base[None] * dimple[:, None] * (1 - tip[:, None]) + pith[None] * tip[:, None]
        peel = m.MeshMobject(V, F, vertex_colors=np.c_[np.clip(col, 0, 1), np.ones(n)], shade_in_3d=True)
        peel.set_material(mat("peel"))
        self.add(peel)
        pinned(self, caption("Press an orange peel flat,"))
        self.wait(0.1)


# ── S03 Mercator's choice ───────────────────────────────────────────────────────────────
class HeroS03(m.ThreeDScene):
    """B03.2 'four times too big by sixty degrees north': equal circles on the globe,
    drawn by Mercator at 0°, 30°, 60°: they grow toward the poles; '4×' at 60°N."""

    def construct(self):
        pin = W.on_desk(W.mercator(10.0, 30.0))
        setup(self, 14, -90, 1.6, 22, pin, CORE + np.array([0.0, -0.3, 0]))
        self.add(flat_map("mercator"), map_dim("mercator", 0.4))
        labels = []
        for lon in (-20.0, 30.0, 80.0):
            for lat in (0.0, 30.0, 60.0):
                ring = W.small_circle((lon, lat), 9.0)
                pts = W.outline_points(ring, "mercator", lift=0.012)
                self.add(W.flat_fill(pts, Q("stretch"), 0.3))
                self.add(W.glow_tube(pts, Q("stretch"), 0.012, closed=True))
        # area factor sec²(lat): 1, 1.33, 4
        for lat, txt, col in ((0.0, "1×", LOOK.highlight), (30.0, "1.3×", LOOK.highlight), (60.0, "4×", Q("lie"))):
            p = W.on_desk(W.mercator(-62.0, lat))
            t = tag(txt, col, 34 if txt != "4×" else 52)
            t.move_to(at(self, p))
            edge = at(self, W.on_desk(W.mercator(-20.0 - 9.0 / np.cos(np.radians(lat)), lat)))
            labels += [t, leader(t, edge, col, side=m.RIGHT)]
        pinned(self, *labels, caption("four times too big by sixty degrees north."))
        self.wait(0.1)


# ── S04 the honest map ──────────────────────────────────────────────────────────────────
class HeroS04(m.ThreeDScene):
    """B04.1 'push every point straight out sideways': the globe inside Lambert's translucent
    gold paper tube; gold push arrows carry points straight out onto the paper, where the
    continents land (squashed near the top and bottom)."""

    def construct(self):
        setup(self, 74, -66, 2.0, 22, [0, 0, 0.05], CORE + np.array([0.0, 0.05, 0]))
        self.add(globe())
        tube, rims = paper_tube()
        self.add(tube, rims)
        for lon in (-25.0, 15.0, 55.0):
            for lat in (-60.0, -35.0, 35.0, 60.0):
                p0 = W.sphere(lon, lat, R * 1.01)
                p1 = W.tube(lon, lat, R * 0.995)
                self.add(W.glow_arrow(p0, p1, Q("area"), radius=0.011, head=0.09, head_r=0.035))
        pinned(self, caption("push every point straight out sideways,"))
        self.wait(0.1)


# ── S05 why it works ────────────────────────────────────────────────────────────────────
class HeroS05(m.ThreeDScene):
    """B05.4 'so Greenland gets about three times flatter': exactly side-on, near-orthographic,
    pushed in on the globe's limb at Greenland's latitude. Gold: the long walk north along the
    surface (65°–75°N); violet: the short height it climbs, carried by gold push arrows onto
    the tube's edge; '3× flatter' beside the bar."""

    def construct(self):
        aG = W.lam(W.GREENLAND_C[0]) - np.pi / 2  # Greenland's azimuth on the globe
        theta = np.degrees(aG) - 90  # camera so Greenland sits on the right limb (right = -sinθ, cosθ)
        right, up = three.camera_basis(90 * DEG, theta * DEG)
        lim = lambda la: R * (np.cos(np.radians(la)) * right + np.sin(np.radians(la)) * np.array([0, 0, 1.0]))
        pin = lim(70.0)
        # the tube line must stay left of the button rail (x ≤ 880 px): arc→tube is 0.79 units
        setup(self, 88, theta, 5.5, 90, pin, CORE + np.array([-1.75, 0.9, 0]), lamp_to=(0.0, 0.0, 0.0))
        self.add(globe())
        # S05 light change: the camera has swung to the far side of the lamp, so a cool fill
        # from camera-right keeps the limb readable
        fwd = np.cross(up, right)  # from the globe toward the camera
        self.add(m.SunLight(0.7 * fwd + 0.6 * right + 0.5 * up, color="#CFE0FF", intensity=1.6, shadows=False))
        tube_x = R * right
        zax = np.array([0, 0, 1.0])
        # the side view: the globe as a circle, the tube as two vertical lines (all glowing)
        th = np.linspace(0, 2 * np.pi, 241)
        self.add(W.glow_tube([R * 1.003 * (np.cos(t) * right + np.sin(t) * zax) for t in th], "#E9EEF5", 0.006,
                             opacity=0.85))
        for sgn in (1, -1):
            self.add(W.glow_tube([sgn * tube_x - 1.0 * R * zax, sgn * tube_x + 1.0 * R * zax], Q("area"), 0.008))
        # the long walk north: arc 65°→75°
        la = np.linspace(65, 75, 40)
        arc = np.array([lim(v) for v in la]) * 1.006
        self.add(W.glow_tube(arc, Q("area"), 0.02))
        # its height: the short violet bar on the tube line, push arrows to it
        z0, z1 = R * np.sin(np.radians(65)), R * np.sin(np.radians(75))
        bar = [tube_x + [0, 0, z0], tube_x + [0, 0, z1]]
        self.add(W.glow_tube(bar, Q("squash"), 0.016))
        for v in (65, 75):
            self.add(W.glow_arrow(lim(v) * 1.004, tube_x + [0, 0, R * np.sin(np.radians(v))] - 0.012 * right,
                                  Q("area"), radius=0.004, head=0.03, head_r=0.012))
        # tangent at 70°: the tilt
        t70 = np.array([-np.sin(np.radians(70)) * right + np.cos(np.radians(70)) * np.array([0, 0, 1.0])])[0]
        c = lim(70) * 1.002
        self.add(W.glow_tube([c - 0.32 * t70, c + 0.32 * t70], "#E9EEF5", 0.004, opacity=0.7))
        bar_mid = at(self, (bar[0] + bar[1]) / 2)
        lb = tag("3× flatter", Q("squash"), 40)
        lb.move_to(bar_mid + np.array([-0.35 - lb.width / 2, -1.0, 0]))  # clear of the tube line
        lw = tag("a long walk", Q("area"), 32).move_to(at(self, lim(70)) + np.array([0.35, 0.95, 0]))
        pinned(self, lb, leader(lb, bar_mid + np.array([-0.06, 0, 0]), Q("squash"), side=m.UP),
               lw, leader(lw, at(self, lim(70)), Q("area"), side=m.DOWN),
               caption("so Greenland gets about three times flatter."))
        self.wait(0.1)


# ── S06 the price ───────────────────────────────────────────────────────────────────────
class HeroS06(m.ThreeDScene):
    """B06.1 'So every country keeps its true size.': the Lambert map; Africa beside 14
    true-size Greenlands (each moved rigidly on the globe, then drawn by Lambert); '14' tag."""

    def construct(self):
        pin = W.on_desk(W.lambert(55.0, 2.0))
        setup(self, 12, -90, 1.85, 22, pin, CORE + np.array([0.0, -0.1, 0]))
        self.add(flat_map("lambert"), map_dim("lambert", 0.45))
        self.add(highlight("lambert", W.is_africa, Q("africa"), "africa", glow=0.6))
        self.add(map_frame("lambert", Q("area")))
        k = 0
        for lat, lons in ((25.0, (66, 81, 96, 111, 126)), (0.0, (66, 81, 96, 111, 126)), (-25.0, (73.5, 88.5, 103.5, 118.5))):
            for lon in lons:
                self.add(greenland_copy("lambert", (float(lon), lat), opacity=0.85))
                k += 1
        t = tag(f"{k} Greenlands", Q("greenland"), 34).move_to(at(self, W.on_desk(W.lambert(96.0, -62.0))))
        a = tag("Africa", Q("africa"), 34).move_to(at(self, W.on_desk(W.lambert(22.0, -62.0))))
        pinned(self, t, leader(t, at(self, W.on_desk(W.lambert(96.0, -38.0))), Q("greenland"), side=m.UP),
               a, leader(a, at(self, W.on_desk(W.lambert(24.0, -30.0))), Q("africa"), side=m.UP),
               caption("So every country keeps its true size."))
        self.wait(0.1)


# ── S07 back to the news ────────────────────────────────────────────────────────────────
class HeroS07(m.ThreeDScene):
    """B07.3 'to pick the one that's honest about size': the Equal Earth sheet on the desk,
    its curved gold edge glowing; Africa and Greenland at true relative size; the headline
    strip from frame 0 returns."""

    def construct(self):
        pin = W.on_desk(W.equal_earth(-5.0, 28.0))
        setup(self, 16, -90, 1.65, 22, pin, CORE + np.array([0.0, -0.3, 0]))
        self.add(flat_map("equal_earth"))
        self.add(highlight("equal_earth", W.is_africa, Q("africa"), "africa", glow=0.6))
        self.add(highlight("equal_earth", W.is_greenland, Q("greenland"), "greenland", glow=0.6))
        self.add(map_frame("equal_earth", Q("area")))
        strip = headline_strip()
        pinned(self, strip, caption("to pick the one that's honest about size."))
        self.wait(0.1)
