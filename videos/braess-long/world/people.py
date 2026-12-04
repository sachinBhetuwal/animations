"""The cast: cartoon people in the toy city's style (user, 2026-11-29: viewers want faces and eyes).

Big smooth heads, glossy eyes with catch-lights, brows and mouths that set the expression, simple
low-poly bodies. A character is built facing -y (toward a camera in the south), feet at z = 0 (or
seated: hips at z = 0), head about 0.55 wide: close-ups are their own sets (the car cabin), not the
city's tiny cars.

    person("you", "happy") -> m.Group
    cabin(...) -> the inside of your car, for driver close-ups
"""

from __future__ import annotations

import manimgx as m
import numpy as np

import shapes as G

SKIN = {"light": "#F2C9A6", "tan": "#D9A37A", "brown": "#A8704A", "deep": "#7A4B30"}
CAST = {
    "you": dict(skin="tan", hair="short", hair_col="#2B211C", top="#2E9C8F", extra=()),
    "neighbour": dict(skin="light", hair="curly", hair_col="#C8642E", top="#F2C14E", extra=("glasses",)),
    "planner": dict(skin="brown", hair="bun", hair_col="#B9B4AE", top="#4F6FB0", extra=("scarf", "hardhat")),
    "q_cap": dict(skin="light", hair="short", hair_col="#5A3A28", top="#C94F3D", extra=("cap",)),
    "q_beard": dict(skin="deep", hair="short", hair_col="#1E1A18", top="#6B8E3A", extra=("beard",)),
    "q_pony": dict(skin="tan", hair="pony", hair_col="#3A2A22", top="#8E5AB0", extra=()),
    "q_tache": dict(skin="light", hair="bald", hair_col="#D8D2CC", top="#5C6670", extra=("tache", "glasses")),
}
# brows: (inner lift, outer lift, tilt) ; mouth: (kind, curve) ; lids: how far the upper lid drops (0..1)
EXPR = {
    "neutral": dict(brow=(0.0, 0.0), mouth=("line", 0.02), lids=0.15, pupil=(0, 0)),
    "happy": dict(brow=(0.03, 0.02), mouth=("smile", 0.09), lids=0.1, pupil=(0, 0)),
    "smug": dict(brow=(-0.01, 0.04), mouth=("smirk", 0.07), lids=0.4, pupil=(0.015, 0)),
    "surprised": dict(brow=(0.08, 0.07), mouth=("o", 0.06), lids=0.0, pupil=(0, 0.005)),
    "annoyed": dict(brow=(-0.05, 0.03), mouth=("frown", -0.05), lids=0.35, pupil=(0, -0.005)),
    "tired": dict(brow=(0.03, -0.03), mouth=("frown", -0.03), lids=0.55, pupil=(0, -0.01)),
    "relieved": dict(brow=(0.04, -0.01), mouth=("smile", 0.06), lids=0.45, pupil=(0, 0)),
    "determined": dict(brow=(-0.04, 0.02), mouth=("line", -0.01), lids=0.25, pupil=(0, 0)),
    "thoughtful": dict(brow=(0.03, -0.01), mouth=("smirk", 0.02), lids=0.3, pupil=(-0.02, 0.012)),
}


def ellipsoid(c, r, n=(28, 18)):
    """A smooth ellipsoid (shared vertices, so it shades smoothly): centre c, radii r = (rx, ry, rz)."""
    nu, nv = n
    u = np.linspace(0, 2 * np.pi, nu, endpoint=False)
    v = np.linspace(-np.pi / 2, np.pi / 2, nv)
    U, V = np.meshgrid(u, v, indexing="ij")
    P = np.stack([np.cos(V) * np.cos(U) * r[0], np.cos(V) * np.sin(U) * r[1], np.sin(V) * r[2]], -1).reshape(-1, 3) + c
    F = []
    for i in range(nu):
        for j in range(nv - 1):
            a, b = i * nv + j, ((i + 1) % nu) * nv + j
            F += [[a, b, b + 1], [a, b + 1, a + 1]]
    return P, np.array(F)


def _curve(pts, r=0.012):
    return G.tube(np.asarray(pts, float), r, 8)


def face(cfg, expr, hc):
    """Eyes, brows, nose, mouth, ears on a head centred at hc (head radii 0.27 x 0.25 x 0.3)."""
    e = EXPR[expr]
    skin = SKIN[cfg["skin"]]
    out = []  # (mesh, colour, material kind)
    for sx in (-1, 1):
        ec = hc + np.array([sx * 0.105, -0.215, 0.035])
        out.append((ellipsoid(ec, (0.07, 0.05, 0.082)), "#FFFFFF", "gloss"))
        p = ec + np.array([e["pupil"][0] + sx * 0.004, -0.04, e["pupil"][1] - 0.005])
        out.append((ellipsoid(p, (0.038, 0.02, 0.045)), "#2A2320", "gloss"))
        out.append((ellipsoid(p + np.array([0.015, -0.018, 0.02]), (0.011, 0.006, 0.011), (10, 8)), "#FFFFFF", "glow"))
        lid = e["lids"]
        if lid > 0:  # the upper lid: a skin cap over the top of the eye
            out.append((ellipsoid(ec + np.array([0, -0.004, 0.08 * (1 - lid) + 0.015]), (0.076, 0.056, 0.05)), skin, "skin"))
        inner, outer = e["brow"]
        b0 = hc + np.array([sx * 0.05, -0.235, 0.135 + inner])
        b1 = hc + np.array([sx * 0.165, -0.2, 0.13 + outer])
        out.append((_curve([b0, (b0 + b1) / 2 + [0, -0.01, 0.012], b1], 0.017), cfg["hair_col"] if cfg["hair"] != "bald" else "#8A7A6A", "matte"))
        out.append((ellipsoid(hc + np.array([sx * 0.265, -0.01, 0.0]), (0.035, 0.05, 0.065), (12, 10)), skin, "skin"))  # ear
    out.append((ellipsoid(hc + np.array([0, -0.27, -0.035]), (0.04, 0.04, 0.035), (14, 10)), G.mix(skin, "#C0705A", 0.25), "skin"))
    kind, k = e["mouth"]
    mc = hc + np.array([0, -0.245, -0.12])
    if kind == "o":
        ring = [mc + [0.035 * np.cos(a), 0, 0.045 * np.sin(a)] for a in np.linspace(0, 2 * np.pi, 17)]
        out.append((_curve(ring, 0.013), "#7A2E2A", "matte"))
        out.append((ellipsoid(mc + [0, 0.004, 0], (0.03, 0.01, 0.04), (12, 8)), "#4A1C1A", "matte"))
    else:
        xs = np.linspace(-0.075, 0.075, 9)
        if kind == "smirk":
            zs = k * ((xs + 0.075) / 0.15) ** 2 - 0.01
        else:
            zs = k * (xs / 0.075) ** 2 - k
        pts = [mc + [x, -0.012 * (1 - (x / 0.075) ** 2), z] for x, z in zip(xs, zs)]
        out.append((_curve(pts, 0.014), "#7A2E2A", "matte"))
    return out


def hair(cfg, hc):
    col, kind = cfg["hair_col"], cfg["hair"]
    out = []
    if kind in ("short", "pony", "bun"):
        out.append((ellipsoid(hc + [0, 0.025, 0.07], (0.285, 0.265, 0.26)), col, "matte"))
        out.append((ellipsoid(hc + [0, -0.16, 0.2], (0.2, 0.09, 0.07)), col, "matte"))  # fringe
    if kind == "curly":
        rng = np.random.default_rng(4)
        for a in np.linspace(0, 2 * np.pi, 14, endpoint=False):
            for zz in (0.12, 0.22):
                p = hc + [0.24 * np.cos(a), 0.22 * np.sin(a) + 0.03, zz + rng.uniform(-0.02, 0.02)]
                if np.sin(a) < -0.7 and zz < 0.2:
                    continue
                out.append((ellipsoid(p, (0.075, 0.075, 0.075), (12, 8)), col, "matte"))
        out.append((ellipsoid(hc + [0, 0.02, 0.24], (0.2, 0.18, 0.1)), col, "matte"))
    if kind == "pony":
        out.append((ellipsoid(hc + [0, 0.27, 0.0], (0.07, 0.07, 0.16)), col, "matte"))
    if kind == "bun":
        out.append((ellipsoid(hc + [0, 0.12, 0.3], (0.1, 0.1, 0.09)), col, "matte"))
    if kind == "bald":
        out.append((ellipsoid(hc + [0, 0.08, -0.02], (0.27, 0.2, 0.16)), col, "matte"))
    return out


def extras(cfg, hc, chest):
    out = []
    for x in cfg["extra"]:
        if x == "glasses":
            for sx in (-1, 1):
                c = hc + [sx * 0.105, -0.268, 0.035]
                out.append((_curve([c + [0.075 * np.cos(a), 0, 0.065 * np.sin(a)] for a in np.linspace(0, 2 * np.pi, 21)], 0.008), "#2B2B2B", "gloss"))
            out.append((_curve([hc + [-0.03, -0.268, 0.04], hc + [0.03, -0.268, 0.04]], 0.008), "#2B2B2B", "gloss"))
        if x == "hardhat":
            out.append((ellipsoid(hc + [0, 0.0, 0.18], (0.3, 0.29, 0.2)), "#F2C14E", "gloss"))
            out.append((G.cyl(tuple(hc + [0, -0.02, 0.15]), 0.34, 0.025, n=28), "#F2C14E", "gloss"))
        if x == "cap":
            out.append((ellipsoid(hc + [0, 0.02, 0.17], (0.285, 0.27, 0.16)), "#2F5FA8", "matte"))
            out.append((G.box(tuple(hc + [0, -0.27, 0.19]), (0.3, 0.16, 0.025)), "#2F5FA8", "matte"))
        if x == "beard":
            out.append((ellipsoid(hc + [0, -0.12, -0.16], (0.22, 0.16, 0.14)), cfg["hair_col"], "matte"))
        if x == "tache":
            out.append((_curve([hc + [-0.08, -0.26, -0.085], hc + [0, -0.275, -0.07], hc + [0.08, -0.26, -0.085]], 0.022), "#D8D2CC", "matte"))
        if x == "scarf":
            ring = [chest + [0.17 * np.cos(a), 0.15 * np.sin(a), 0.2] for a in np.linspace(0, 2 * np.pi, 25)]
            out.append((_curve(ring, 0.05), "#D9382E", "matte"))
    return out


def person(name, expr="neutral", seated=False, turn=0.0, at=(0.0, 0.0, 0.0)):
    """A character, facing -y turned by `turn` radians, at `at`. Seated: no legs, hips at z = 0."""
    cfg = CAST[name]
    base = np.array([0, 0, 0.0 if seated else 0.6])
    chest = base + [0, 0, 0.32]
    hc = base + [0, -0.02, 0.92]
    parts = [((G.cyl(tuple(base + [0, 0, 0.3]), 0.2, 0.6, n=18, r1=0.17)), cfg["top"], "matte"),
             (ellipsoid(base + [0, 0, 0.58], (0.24, 0.17, 0.1)), cfg["top"], "matte"),  # shoulders
             ((G.cyl(tuple(base + [0, 0, 0.66]), 0.07, 0.12, n=12)), SKIN[cfg["skin"]], "skin"),  # neck
             (ellipsoid(hc, (0.27, 0.25, 0.3), (40, 26)), SKIN[cfg["skin"]], "skin")]
    for sx in (-1, 1):  # arms down to the hands
        sh = base + [sx * 0.24, 0, 0.55]
        hand = base + [sx * 0.2, -0.22, 0.15] if seated else base + [sx * 0.28, -0.02, 0.05]
        parts.append((G.tube(np.array([sh, (sh + hand) / 2 + [sx * 0.03, 0, 0], hand]), 0.06, 10), cfg["top"], "matte"))
        parts.append((ellipsoid(hand, (0.055, 0.055, 0.055), (12, 8)), SKIN[cfg["skin"]], "skin"))
    if not seated:
        for sx in (-1, 1):
            parts.append(((G.cyl((sx * 0.09, 0, 0.3), 0.075, 0.6, n=12)), "#3B4252", "matte"))
            parts.append((ellipsoid(np.array([sx * 0.09, -0.05, 0.03]), (0.07, 0.11, 0.04), (12, 8)), "#2B2B2B", "matte"))
    parts += face(cfg, expr, hc) + hair(cfg, hc) + extras(cfg, hc, chest)
    c, s_ = np.cos(turn), np.sin(turn)
    R = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1]])
    groups = {"skin": [], "matte": [], "gloss": [], "glow": []}
    for (V, F), col, kind in parts:
        groups[kind].append(((np.asarray(V) @ R.T + at, F), col))
    g = m.Group()
    mats = {"skin": dict(roughness=0.55, reflectance=0.35), "matte": dict(roughness=0.8, reflectance=0.25),
            "gloss": dict(roughness=0.12, reflectance=0.7)}
    for kind, items in groups.items():
        if not items:
            continue
        if kind == "glow":
            g.add(G.coloured(items, lit=False))
        else:
            g.add(G.coloured(items, **mats[kind]))
    return g


def cabin(clock="65", clock_color="#FFB21A"):
    """The inside of your car seen from the passenger seat: dash with a dot-matrix clock, wheel,
    seat, window frame. The driver sits at the origin facing +x (turn the person by +pi/2)."""
    import signs

    parts = []
    parts.append((G.box((0.75, 0.0, 0.25), (0.5, 1.6, 0.35)), "#3A3F48"))  # dashboard
    parts.append((G.box((0.55, 0.0, 0.44), (0.12, 1.6, 0.05)), "#2B2F36"))
    parts.append((G.box((-0.15, 0.0, -0.05), (0.6, 0.6, 0.12)), "#4A4F5A"))  # seat base
    parts.append((G.box((-0.42, 0.0, 0.45), (0.12, 0.62, 0.95)), "#4A4F5A"))  # seat back
    parts.append((G.box((-0.47, 0.0, 1.05), (0.14, 0.34, 0.22)), "#4A4F5A"))  # headrest
    wheel = [np.array([0.42, 0.25 * np.cos(a), 0.62 + 0.25 * np.sin(a)]) for a in np.linspace(0, 2 * np.pi, 33)]
    g = m.Group(G.coloured(parts, roughness=0.7))
    g.add(G.solid(G.tube(np.array(wheel), 0.03, 10), "#22252B", roughness=0.5))
    g.add(G.solid(G.tube(np.array([[0.62, 0, 0.42], [0.45, 0, 0.6]]), 0.035, 8), "#22252B"))
    face = signs.dots(((clock, clock_color, 2), ("MIN", clock_color, 1)))
    g.add(signs.board((0.53, 0.35, 0.56), 0.22, face, 70, ground=0.5, posts=1, yaw=np.pi / 2 * 0 - np.pi / 2, rim=0.01, depth=0.02))
    frame = [(G.box((0.2, 0.75, 1.0), (1.8, 0.06, 0.07)), "#E8E6E0"), (G.box((1.05, 0.75, 0.75), (0.07, 0.06, 0.6)), "#E8E6E0"),
             (G.box((-0.7, 0.75, 0.75), (0.07, 0.06, 0.6)), "#E8E6E0"), (G.box((0.2, 0.75, 1.32), (2.2, 1.7, 0.05)), "#D7D3CC")]
    g.add(G.coloured(frame, roughness=0.5))
    return g
