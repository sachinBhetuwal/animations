"""The video's world model: one seeded gradient noise behind every shot (boards, look-dev, scenes).

- `perlin2(x, y, octave)`: 2D gradient noise (Perlin 1983: random unit gradients on an integer
  lattice, dot with the offset, blend with the S-curve 3t²-2t³). Exactly 0 on lattice points.
- On a lattice line (y integer) it IS 1D gradient noise with slopes = the gradients' x parts, so
  the S03 curve, the S04 layers and the hero terrain's cut profile are literally the same numbers.
- `fbm`: octaves, each twice the frequency and half the amplitude.
- `HERO`: the hook's mountain: a GRID × GRID window of fbm whose peak sits near the centre, and
  `HERO_ROW`, the lattice row through the peak that S01→S04 cut along.
- `slice_density`: the S06 vertical slice (2D cut of the 3D idea): noise minus a height tilt.

All sizes are in blocks; look.extra["block"] converts to scene units.
"""

from __future__ import annotations

import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

_here = Path(__file__).resolve().parent
sys.path[:0] = [p for p in (str(_here), str(_here.parents[1])) if p not in sys.path]
from look import LOOK  # noqa: E402

X = LOOK.extra
SEED = X["seed"]
GRID = X["grid"]  # columns per side
CELL = 8  # blocks per octave-1 lattice cell (4 cells across the 32-block window)
AMP = 16.0  # blocks of height per unit of octave-1 noise
BASE = 9.0  # blocks: the plain's height when the noise is 0
OCTAVES = X["octaves"]
Y_MIN, Y_MAX, SEA = -64, 320, 63  # Java Edition overworld (facts H1/H6)


def fade(t):
    """Perlin's 1983 S-curve."""
    return t * t * (3 - 2 * t)


@lru_cache(maxsize=None)
def _grads(octave: int, size: int = 256):
    """Unit gradient vectors on a size × size lattice (wraps), one table per octave."""
    rng = np.random.default_rng([SEED, octave])
    a = rng.uniform(0, 2 * np.pi, (size, size))
    return np.cos(a), np.sin(a)


def perlin2(x, y, octave: int = 0):
    """Gradient noise at lattice coordinates (x, y) (arrays ok)."""
    gx, gy = _grads(octave)
    n = gx.shape[0]
    x, y = np.asarray(x, float), np.asarray(y, float)
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    tx, ty = x - x0, y - y0

    def corner(dx, dy):
        i, j = (x0 + dx) % n, (y0 + dy) % n
        return gx[i, j] * (tx - dx) + gy[i, j] * (ty - dy)

    u, v = fade(tx), fade(ty)
    a = corner(0, 0) + u * (corner(1, 0) - corner(0, 0))
    b = corner(0, 1) + u * (corner(1, 1) - corner(0, 1))
    return a + v * (b - a)


def slopes(row: int, x0: float, cells: int, octave: int = 0):
    """The 1D slopes (gradient x parts) at lattice points x0 … x0+cells on lattice row `row`."""
    gx, _ = _grads(octave)
    n = gx.shape[0]
    return np.array([gx[int(x0 + k) % n, row % n] for k in range(cells + 1)])


def layer(x, y, k: int):
    """Octave k (0-based) in blocks: frequency 2^k, amplitude AMP / 2^k. x, y in blocks."""
    f = 2 ** k / CELL
    return AMP / 2 ** k * perlin2(x * f, y * f, k)


def fbm(x, y, octaves: int = OCTAVES):
    return sum(layer(x, y, k) for k in range(octaves))


@lru_cache(maxsize=None)
def _hero():
    """Find a window (origin on the octave-1 lattice) whose summed peak sits near the centre
    and is tall. Deterministic for SEED."""
    best = None
    ii = np.arange(GRID)
    # ox is offset half a cell: octave 1 is 0 on lattice points, so the centre column must sit
    # mid-cell for a peak to stand there
    for ox in range(CELL // 2, 120 * CELL, CELL):
        for oy in range(0, 40 * CELL, CELL):
            X_, Y_ = np.meshgrid(ox + ii, oy + ii, indexing="ij")
            h = fbm(X_, Y_)
            i, j = np.unravel_index(np.argmax(h), h.shape)
            # the cut row is the centre lattice line, and the peak should sit on it, mid-frame
            row = GRID // 2
            prof = h[:, row]
            off = abs(i - GRID / 2) + abs(j - row) + abs(np.argmax(prof) - GRID / 2)
            inner = h[6:-6, 6:-6].max()
            ring = max(h[:6].max(), h[-6:].max(), h[:, :6].max(), h[:, -6:].max())
            score = (h.max() + 0.6 * prof.max() - 2.0 * off - 0.4 * max(0, -h.min())
                     - 2.0 * max(0.0, ring - (inner - 4)))  # the peak stands clear of the edges
            if best is None or score > best[0]:
                best = (score, ox, oy, row)
    return best[1:]


ORIGIN = _hero()[:2]  # window origin, blocks
HERO_ROW = _hero()[2]  # the cut row (0 … GRID), a lattice line of every octave


def hero_layers(lo: int = 0, hi: int = GRID):
    """The octave layers (blocks), one (hi-lo) × (hi-lo) array each, of columns lo … hi-1 of the hero
    window on both axes (lo < 0 or hi > GRID: the same noise around the window).
    x at block centres (at whole blocks octave 4, one lattice cell per block, would add exactly 0);
    y on each row's front edge, so row HERO_ROW's front face (the cut) lies on a lattice line."""
    ox, oy = ORIGIN
    ii = np.arange(lo, hi)
    X_, Y_ = np.meshgrid(ox + ii + 0.5, oy + ii, indexing="ij")
    return [layer(X_, Y_, k) for k in range(OCTAVES)]


def hero_heights(octaves: int = OCTAVES, grow: float = 1.0, n: int = GRID):
    """Integer column heights (blocks) of the hero window; `grow` scales the noise (0 = flat plain)."""
    return np.maximum(1, np.round(BASE + grow * sum(hero_layers(0, n)[:octaves]))).astype(int)


def profile(octaves=range(OCTAVES), samples: int = 400, span: float = GRID):
    """The cut profile along HERO_ROW: (xs, heights-above-BASE) in blocks, smooth (not quantised).
    `octaves`: which layers to add (e.g. [0], [1], [0, 1])."""
    ox, oy = ORIGIN
    xs = np.linspace(0, span, samples)
    ys = sum(layer(ox + xs, np.full_like(xs, oy + HERO_ROW), k) for k in octaves)
    return xs, ys


def columns(octaves=range(OCTAVES)):
    """Column heights (blocks, ≥ 1) along the cut: the side view of S02/S04. Sampled where
    hero_heights samples, so all octaves give exactly hero_heights()[:, HERO_ROW]."""
    ox, oy = ORIGIN
    xs = np.arange(GRID) + 0.5  # block centres, as hero_heights
    ys = sum(layer(ox + xs, np.full_like(xs, oy + HERO_ROW), k) for k in octaves)
    return np.maximum(1, np.round(BASE + ys)).astype(int)


def random_columns():
    rng = np.random.default_rng([SEED, 99])
    return rng.integers(1, int(BASE + AMP) + 1, GRID)


def band_color(frac: float) -> str:
    c = X["bands"][0][1]
    for f, col in X["bands"]:
        if frac >= f:
            c = col
    return c


def shade(hex_color: str, k: float) -> str:
    r, g, b = (int(hex_color.lstrip("#")[i: i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % tuple(min(255, round(c * k)) for c in (r, g, b))


# ── 3D: the block terrain as one mesh ────────────────────────────────────────────────────
def voxel_mesh(hs, block: float | None = None, hmax: int | None = None, jitter: float = 0.05,
               tint=None, tint_mix: float = 0.0):
    """Visible faces of a column field as unwelded quads (crisp block edges under light).
    Returns (V, F, colors RGBA). Centred on x, y; z = 0 at the ground. One quad per block face,
    coloured by its height band, with a small per-block brightness jitter so blocks read
    (flat tones, no texture). `tint`: an (n, n, 3) RGB (0–1) per column, mixed in by `tint_mix`
    (the grey height-map look of B05.1)."""
    b = X["block"] if block is None else block
    n = hs.shape[0]
    hmax = int(hs.max()) if hmax is None else hmax
    rng = np.random.default_rng([SEED, 7])
    jit = 1 + jitter * rng.uniform(-1, 1, (n, n, max(hmax, int(hs.max())) + 2))
    V, F, C = [], [], []
    cur = [0, 0]  # the column being built (for the tint)

    def rgba(hexc, k):
        r, g, bl = (int(hexc.lstrip("#")[i: i + 2], 16) / 255 for i in (0, 2, 4))
        if tint is not None and tint_mix > 0:
            t = tint[cur[0], cur[1]]
            r, g, bl = (c * (1 - tint_mix) + tc * tint_mix for c, tc in zip((r, g, bl), t))
        return [min(r * k, 1), min(g * k, 1), min(bl * k, 1), 1.0]

    def quad(p, col):
        s = len(V)
        V.extend(p)
        F.extend([[s, s + 1, s + 2], [s, s + 2, s + 3]])
        C.extend([col] * 4)

    off = n * b / 2
    for i in range(n):
        for j in range(n):
            h = int(hs[i, j])
            cur[:] = i, j
            x0, y0, x1, y1 = i * b - off, j * b - off, (i + 1) * b - off, (j + 1) * b - off
            quad([[x0, y0, h * b], [x1, y0, h * b], [x1, y1, h * b], [x0, y1, h * b]],
                 rgba(band_color(h / hmax), jit[i, j, h]))
            # four sides: down to the neighbour (or 0 at the window edge)
            for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ni, nj = i + di, j + dj
                hn = int(hs[ni, nj]) if 0 <= ni < n and 0 <= nj < n else 0
                for k in range(hn, h):
                    z0, z1 = k * b, (k + 1) * b
                    if di == 1:
                        p = [[x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [x1, y0, z1]]
                    elif di == -1:
                        p = [[x0, y1, z0], [x0, y0, z0], [x0, y0, z1], [x0, y1, z1]]
                    elif dj == 1:
                        p = [[x1, y1, z0], [x0, y1, z0], [x0, y1, z1], [x1, y1, z1]]
                    else:
                        p = [[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]]
                    col = band_color((k + 1) / hmax) if k >= h - X["soil"] else LOOK.q("stone")
                    quad(p, rgba(col, 0.9 * jit[i, j, k + 1]))
    return np.array(V, float), np.array(F, np.int64), np.array(C, float)


# ── S06: the vertical slice ──────────────────────────────────────────────────────────────
SLICE_OFF = (1.7, 3.1)  # chosen by slice_search(): 6 open overhang cells, no floating bits
SLICE_AMP = 2.0


def slice_density(cols: int = 24, rows: int = 32, tilt: float = 1.0, noise: float = 1.0, peak: float = 0.0,
                  off=None, amp=None):
    """Density on a cols × rows grid of cells spanning Y_MIN…Y_MAX (bottom row first).
    density = noise·n3 − tilt·(Y − ground)/scale; `peak` (0…1) lifts the ground toward Y 256
    near the centre (what the three maps do in B06.9). Positive = stone."""
    ox, oy = SLICE_OFF if off is None else off
    amp = SLICE_AMP if amp is None else amp
    xs = (np.arange(cols) + 0.5) / cols * 6.0
    Ys = Y_MIN + (np.arange(rows) + 0.5) / rows * (Y_MAX - Y_MIN)
    Xg, Yg = np.meshgrid(xs, Ys)
    ground = 80 + peak * (256 - 80) * np.exp(-((Xg - 3.0) / 1.1) ** 2)
    n3 = perlin2(Xg * 1.3 + ox, Yg / 40 + oy, 7) + 0.5 * perlin2(Xg * 2.6 + oy, Yg / 20 + ox, 8)
    return noise * amp * n3 - tilt * (Yg - ground) / 60.0


def slice_stats(d):
    """(overhang columns, floating solid cells, cave-only air cells) of a density grid."""
    s = d > 0
    rows = s.shape[0]
    over = floating = 0
    for c in range(s.shape[1]):
        col = s[:, c]
        tops = [r for r in range(rows - 1) if col[r] and not col[r + 1]]
        if len(tops) > 1:
            over += 1
    # floating: solid cells with no solid path down (rough: solid cell whose column below has
    # an air gap and whose neighbours are air)
    for r in range(1, rows):
        for c in range(s.shape[1]):
            if s[r, c] and not s[r - 1, c] and not (c > 0 and s[r, c - 1]) and not (c + 1 < s.shape[1] and s[r, c + 1]):
                floating += 1
    return over, floating


def open_overhangs(d):
    """Air cells under solid that open sideways to the sky: what a viewer reads as an overhang."""
    s = d > 0
    rows, cols = s.shape
    sky = np.zeros_like(s)
    for c in range(cols):
        for r in range(rows - 1, -1, -1):
            if s[r, c]:
                break
            sky[r, c] = True
    n = 0
    for c in range(cols):
        for r in range(rows - 1):
            if not s[r, c] and s[r + 1, c] and ((c > 0 and sky[r, c - 1]) or (c + 1 < cols and sky[r, c + 1])):
                n += 1
    return n


def slice_search():
    best = None
    for a in np.arange(0.3, 20, 0.7):
        for b in np.arange(0.3, 20, 0.7):
            for amp in (2.0, 2.6, 3.2):
                d = slice_density(off=(a, b), amp=amp)
                o, f = open_overhangs(d), slice_stats(d)[1]
                f2 = slice_stats(slice_density(off=(a, b), amp=amp, peak=1.0))[1]
                o2 = 0
                score = min(o, 5) - 2 * f - 2 * f2
                if best is None or score > best[0]:
                    best = (score, round(a, 2), round(b, 2), amp, o, f, o2, f2)
    return best


if __name__ == "__main__":
    print("origin", ORIGIN, "row", HERO_ROW)
    h = hero_heights()
    print("heights", h.min(), h.max(), "peak at", np.unravel_index(np.argmax(h), h.shape))
    print("columns", columns().tolist())
    print("slopes", np.round(slopes(ORIGIN[1] // CELL + HERO_ROW // CELL, ORIGIN[0] / CELL, 3), 2))
