"""The air as fine smoke: a thin, fibrous cloud that shows the flow (user's choice, 2026-11-26:
no drawn streamlines), flowing smoothly like a fluid simulation (2026-11-27: not wavy or curly).

The flow is the exact incompressible solution of flow.py (Navier-Stokes without viscosity, true
outside the thin boundary layer), so the dye stays on its streamline: smooth filaments from every
nozzle that spread a little as they age, melting into a thin soft band where the two streams meet
behind the tail. No waves or curls (user).

Every pixel of a smoke sheet knows which streamline it is on (`s`, height above the dividing line
far upstream) and how long its air has been flying (`tau`), both from flow.py. Noise stretched
along tau and fine across s gives silky strands that follow the true flow; sliding it along tau
moves each puff at the air's real speed. A dyed slug of air is simply a window in tau, so the
race past the wing deforms exactly as the solution says.

    air = Air(wing)
    rgba = air.texture(t=0.0)                      # the whole sheet at time t
    rgba = air.texture(slug=air.nose_tau + 2.0)    # gold/cyan slugs 2 s after they part
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import uniform_filter1d

import flow

HERE = Path(__file__).resolve().parent
X0, X1, Z0, Z1 = -7.5, 8.5, -5.6, 6.2  # the sheet's extent
PPU = 150  # texture pixels per world unit
START = -8.0
NOZZLES = np.r_[-4.6, -3.7, -2.9, -2.2, -1.62, -1.12, -0.68, -0.27, 0.27, 0.68, 1.12, 1.62, 2.2, 2.9, 3.7, 4.6]


def _hex(c: str) -> np.ndarray:
    return np.array([int(c[i : i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def _smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


@lru_cache(maxsize=None)
def _lattice(seed: int, n: int = 512) -> np.ndarray:
    return np.random.default_rng([1903, seed]).random((n, n)).astype(np.float32)


def _noise(u, v, seed: int) -> np.ndarray:
    """Smooth periodic value noise in 0..1 at lattice coordinates (u, v)."""
    g = _lattice(seed)
    n = g.shape[0]
    iu, iv = np.floor(u).astype(np.int32), np.floor(v).astype(np.int32)
    fu, fv = (u - iu).astype(np.float32), (v - iv).astype(np.float32)
    fu, fv = fu * fu * (3 - 2 * fu), fv * fv * (3 - 2 * fv)
    iu, iv = iu % n, iv % n
    ju, jv = (iu + 1) % n, (iv + 1) % n
    a = g[iv, iu] * (1 - fu) + g[iv, ju] * fu
    b = g[jv, iu] * (1 - fu) + g[jv, ju] * fu
    return a * (1 - fv) + b * fv


class Air:
    """The (s, tau) maps of one wing's flow, and the smoke textures painted from them."""

    def __init__(self, w: flow.Wing, ppu: int = PPU):
        self.w, self.ppu = w, ppu
        key = f"air_{w.alpha}_{w.camber}_{w.thick}_{w.chord}_{w.finite}_{ppu}".replace("-", "m")
        path = HERE / "build" / f"{key}.npz"
        if path.exists() and path.stat().st_mtime > max((HERE / n).stat().st_mtime for n in ("flow.py", "wake.stamp")):
            d = np.load(path)
            self.s, self.tau, self.inside, self.wake_line = d["s"], d["tau"], d["inside"], d["wake_line"]
            self.nose_tau = float(d["nose_tau"])
        else:
            self._solve()
            path.parent.mkdir(exist_ok=True)
            np.savez(path, s=self.s, tau=self.tau, inside=self.inside, nose_tau=self.nose_tau, wake_line=self.wake_line)

    def _solve(self):
        w = self.w
        split = w.split_height(START)  # the dividing line's height where these lines are seeded
        u = np.linspace(-1, 1, 361)
        s = np.sinh(u * 3.2) / np.sinh(3.2) * 6.6
        s = np.unique(np.r_[s, -0.004, 0.004, -0.012, 0.012])
        lines = w.streamlines(split + s, x0=START, x1=X1 + 0.3, ds=0.03)
        # column by column: every line's height and clock at that x, then across the lines. Smooth
        # along the flow at full resolution (a triangulated fill left kinks in the filaments).
        full = (int((X1 - X0) * self.ppu), int((Z1 - Z0) * self.ppu))
        gx = np.linspace(X0, X1, full[0])
        gz = np.linspace(Z1, Z0, full[1])
        along = [np.maximum.accumulate(L.x) for L in lines]
        Z = np.array([np.interp(gx, x, L.z) for x, L in zip(along, lines)])
        T_ = np.array([np.interp(gx, x, L.t) for x, L in zip(along, lines)])
        self.s = np.empty((full[1], full[0]), np.float32)
        self.tau = np.empty_like(self.s)
        for i in range(full[0]):
            z = np.maximum.accumulate(Z[:, i])
            self.s[:, i] = np.interp(gz, z, s, left=-99.0, right=99.0)
            self.tau[:, i] = np.interp(gz, z, T_[:, i])
        self.inside = self._cut(full)
        top = lines[int(np.argmin(np.abs(s - 0.3)))]
        bot = lines[int(np.argmin(np.abs(s + 0.3)))]
        self.nose_tau = float((top.t_at_x(w.nose.real) + bot.t_at_x(w.nose.real)) / 2)
        self._part_wake(lines[int(np.searchsorted(s, 0.012))], lines[int(np.searchsorted(s, -0.012))])

    def _cut(self, size):
        """The wing's own shape in the sheet: no smoke there."""
        mask = Image.new("L", size, 0)
        k = self.ppu
        ImageDraw.Draw(mask).polygon([((c.real - X0) * k, (Z1 - c.imag) * k) for c in self.w.profile], fill=255)
        return np.asarray(mask.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255

    @classmethod
    def between(cls, a: "Air", b: "Air", f: float, w: flow.Wing) -> "Air":
        """The air of a pose between two solved ones (about a degree apart): flow maps blended,
        the cut-out drawn for the exact wing."""
        if f <= 1e-3:
            return a
        if f >= 1 - 1e-3:
            return b
        c = object.__new__(cls)
        c.w, c.ppu = w, a.ppu
        c.s = a.s + (b.s - a.s) * np.float32(f)
        c.tau = a.tau + (b.tau - a.tau) * np.float32(f)
        c.nose_tau = a.nose_tau + (b.nose_tau - a.nose_tau) * f
        c.wake_line = a.wake_line + (b.wake_line - a.wake_line) * f
        c.inside = c._cut((c.s.shape[1], c.s.shape[0]))
        return c

    @classmethod
    def free(cls, a: "Air") -> "Air":
        """The same tunnel with nothing in it: `a`'s air as it arrives, carried straight on."""
        c = object.__new__(cls)
        c.w, c.ppu, c.nose_tau, c.wake_line = a.w, a.ppu, a.nose_tau, a.wake_line
        h, w_ = a.s.shape
        row = a.tau[int((Z1 - 4.4) * a.ppu)]
        pace, start = np.polyfit(np.linspace(X0, X1, w_), row, 1)
        c.s = np.repeat(a.s[:, :1], w_, axis=1)
        c.tau = np.repeat((start + pace * np.linspace(X0, X1, w_, dtype=np.float32))[None, :], h, axis=0).astype(np.float32)
        c.inside = np.zeros_like(c.s)
        return c

    def _part_wake(self, top, bot, half=0.16):
        """Behind the tail the air from above and below carries different clocks: keep the two
        apart along the line where they meet instead of blending them."""
        k = self.ppu
        h, w_ = self.s.shape
        s, tau = self.s.copy(), self.tau.copy()
        band = np.zeros((h, w_), bool)
        for i in range(max(int((self.w.tail.real - X0) * k) + 1, 0), w_):
            x = X0 + i / k
            zw = (np.interp(x, top.x, top.z) + np.interp(x, bot.x, bot.z)) / 2
            mid = int((Z1 - zw) * k)
            opened = min(max(x - self.w.tail.real, 0.0) / 0.9, 1.0)
            d = int((0.07 + (half - 0.07) * opened) * k)  # opens gently from the tail
            if mid - d - 2 < 0 or mid + d + 2 >= h:
                continue
            band[mid - d : mid + d + 1, i] = True
            for lo, hi, edge, sign in ((mid - d, mid, mid - d - 2, 1.0), (mid, mid + d + 1, mid + d + 2, -1.0)):
                f = np.abs(np.arange(lo, hi) - mid) / d
                s[lo:hi, i] = sign * (0.004 + f * (abs(self.s[edge, i]) - 0.004))
                tau[lo:hi, i] = self.tau[edge, i]
        # columns meet the line on whole pixels: even out the steps this leaves along the flow
        tau = np.where(band, uniform_filter1d(tau, max(int(0.22 * k), 3), axis=1), tau).astype(np.float32)
        self.s, self.tau = s, tau
        xs = np.linspace(self.w.tail.real - 0.1, X1, 400)
        self.wake_line = np.stack([xs, (np.interp(xs, top.x, top.z) + np.interp(xs, bot.x, bot.z)) / 2])

    def _veil(self, dx: float, dz: float) -> np.ndarray:
        h, w_ = self.s.shape
        mask = Image.new("L", (w_, h), 0)
        d, k = ImageDraw.Draw(mask), self.ppu
        for f in np.linspace(0, 1, 40):
            d.polygon([((c.real + f * dx - X0) * k, (Z1 - c.imag - f * dz) * k) for c in self.w.profile], fill=255)
        return np.asarray(mask.filter(ImageFilter.GaussianBlur(0.05 * k)), np.float32) / 255

    def _front(self, upto, seed: int) -> np.ndarray:
        """1 where smoke released upstream has arrived, 0 ahead of it, softly. upto: the x it has
        reached in the free stream, or (over the top, underneath)."""
        s, tau = self.s, self.tau
        row = tau[int((Z1 - 4.4) * self.ppu)]  # a line far above the wing: x as a clock
        pace, start = np.polyfit(np.linspace(X0, X1, row.size), row, 1)
        if isinstance(upto, tuple):
            upto = np.where(s > 0, np.float32(upto[0]), np.float32(upto[1]))
        ragged = (_noise(s * 1.3, s * 0.5, seed + 9) - 0.5) * 0.5
        due = start + pace * (upto - ragged)
        return 1 - _smooth(due - 0.85 * pace, due + 0.85 * pace, tau)

    # ── painting ─────────────────────────────────────────────────────────────────────────
    def texture(self, t: float = 0.0, seed: int = 0, color: str = "#D7E8FF", opacity: float = 1.0,
                tints=(), slug: float | None = None, slug_width: float = 0.34, slug_band=(0.02, 1.0),
                slug_colors=("#FFC23D", "#45E0F2"), upto: float | None = None, since: float = -5.2,
                wake: float = 0.0, density: float = 1.0, veil=None, focus: float = 0.0, tint_upto=None,
                rest: float = 1.0) -> np.ndarray:
        """RGBA of the sheet at time t.

        tints: ((s_lo, s_hi, colour, strength), …) colours bundles of strands.
        slug: the tau of a dyed packet (gold above the dividing line, cyan below).
        upto: smoke has only reached this x in the free stream; the front is carried by the flow's own
        clock, so it runs ahead over the wing and lags underneath. tint_upto: the same front for the
        tints alone (dye entering smoke that is already there). rest: how strong the untinted smoke
        stays. wake: brightens the strands from the wing back.
        focus: keeps the smoke to the air that passes close to the wing (calmer and brighter
        there, at half strength elsewhere), so the way it leaves the wing can be seen."""
        s, tau = self.s, self.tau
        h, w_ = s.shape
        x = np.linspace(X0, X1, w_, dtype=np.float32)[None, :]
        drift = tau - t
        core = np.exp(-(s / 1.35) ** 4) if focus else 0.0
        # dense smoke carried by the flow: soft masses that visibly travel (and stretch where the
        # air speeds up), fine fibres inside them. Only the along-flow coordinate is ever shifted,
        # so nothing waves or curls (user).
        age = _smooth(self.w.tail.real - 1.0, X1, x)
        drift = drift + (_noise(s * 4.1, s * 1.3, seed + 11) - 0.5) * 0.9  # neighbours out of step
        mass = 0.65 * _noise(drift * 0.36, s * 3.6, seed + 6) + 0.35 * _noise(drift * 0.8, s * 8.5, seed + 5)
        puff = _smooth(0.20, 0.82, mass)
        fine = _noise(drift * 0.55, s * 24.0, seed + 3)
        hair = _noise(drift * 1.1, s * 55.0, seed + 4)
        strands = np.clip((fine - 0.30) * 1.7, 0, 1) * 0.75 + np.clip((hair - 0.45) * 2.0, 0, 1) * 0.45 * (1 - 0.7 * age)
        # behind the tail the two streams mix: their filaments melt into a soft band
        mixing = np.exp(-(s / 0.2) ** 2) * _smooth(self.w.tail.real - 0.2, self.w.tail.real + 1.8, x)
        strands = strands * (1 - 0.75 * mixing) + 0.35 * mixing
        # one broad stream behind every nozzle of the rake, thinner air between them
        tow = np.zeros_like(s)
        for i, c in enumerate(NOZZLES):
            d = np.abs(s - c)
            near = d < 0.9
            width = (0.19 + 0.05 * ((i * 7) % 3) / 2) * (1 + 0.35 * (age * np.ones_like(s))[near])
            tow[near] += np.exp(-(d[near] / width) ** 2)
        tow = np.clip(tow, 0, 1)
        body = 0.22 + 0.78 * tow
        thick = body * (0.48 + 1.05 * puff) * (0.55 + 0.85 * strands)
        alpha = (1 - np.exp(-1.6 * thick)) * density
        if focus:
            alpha = alpha * (1 + focus * (-0.5 + 0.5 * core))
        # thin smoke is blue-grey, thick smoke white: gives the cloud its volume
        lit = _smooth(0.15, 0.85, alpha)[..., None]
        col = _hex("#9DB6D8") * (1 - lit) + _hex(color) * lit
        dyed = np.zeros_like(s) if tints else None
        gate = 1.0 if tint_upto is None or not tints else self._front(tint_upto, seed)
        fibre = np.clip(0.75 * strands + 0.45 * puff, 0, 1) if tints else None
        for lo, hi, c, k in tints:
            m = (_smooth(lo - 0.18, lo + 0.05, s) * (1 - _smooth(hi - 0.05, hi + 0.18, s)) * gate)[..., None]
            # dyed smoke, not paint: darker and thinner between its fibres, paler along them
            dyed_col = np.minimum(_hex(c) * (0.74 + 0.30 * fibre)[..., None], 1.0)  # past 1 wraps round in uint8
            dyed_col = dyed_col + (1 - dyed_col) * (0.28 * _smooth(0.6, 1.0, fibre))[..., None]
            col = col * (1 - m * min(k, 1)) + dyed_col * m * min(k, 1)
            a_dye = min(k, 1) * (0.66 + 0.34 * fibre)
            alpha = alpha + (np.maximum(a_dye, alpha * 0.8) - alpha) * m[..., 0] * min(k, 1)
            dyed = np.maximum(dyed, m[..., 0] * min(k, 1))
        if rest < 1:
            alpha = alpha * (rest + (1 - rest) * (0.0 if dyed is None else dyed))
        if wake:
            m = _smooth(self.w.nose.real, self.w.tail.real + 0.5, x) * np.exp(-(s / 2.1) ** 2)
            alpha = 1 - (1 - np.clip(alpha, 0, 0.95)) ** (1 + 0.5 * wake * m)
        if slug is not None:
            lo, hi = slug_band
            band = _smooth(lo - 0.02, lo + 0.03, np.abs(s)) * (1 - _smooth(hi - 0.2, hi + 0.15, np.abs(s)))
            ragged = (_noise(s * 9.0, tau * 0.7, seed + 8) - 0.5) * 0.12
            window = np.exp(-(np.abs(tau - slug + ragged) / slug_width) ** 4)
            m = np.clip(band * window, 0, 1)[..., None]
            c2 = np.where((s > 0)[..., None], _hex(slug_colors[0]), _hex(slug_colors[1]))
            col = col * (1 - m) + c2 * m
            a2 = m[..., 0] * (0.78 + 0.22 * np.clip(strands + 0.45 * puff, 0, 1))
            alpha = alpha * (1 - m[..., 0]) + np.maximum(alpha, a2) * m[..., 0]
        edge = _smooth(since, since + 1.2, x) * (1 - _smooth(X1 - 1.0, X1, x)) * (1 - _smooth(3.7, 5.1, np.abs(s)))
        if upto is not None:
            edge = edge * self._front(upto, seed)
        alpha = np.clip(alpha * edge * (1 - self.inside) * opacity, 0, 1)
        if veil is not None:
            strength = veil[2] if len(veil) > 2 else 0.72
            alpha = alpha * (1 - strength * self._veil(float(veil[0]), float(veil[1])))
        out = np.dstack([col, alpha])
        out = (out * 255 + 0.5).astype(np.uint8)
        out.setflags(write=False)
        return out


@lru_cache(maxsize=None)
def air(w: flow.Wing) -> Air:
    return Air(w)


@lru_cache(maxsize=None)
def veil_texture(seed: int = 0, color: str = "#FFFFFF", opacity: float = 0.8, strands: float = 46.0, head: float = 0.08,
                 tail: float = 0.45, edge: float = 0.22, w: int = 1024, h: int = 384, phase: float = 0.0,
                 soft: float = 0.0) -> np.ndarray:
    """A free sheet of the same fibrous vapour, for open air: u runs along the flow, v across.
    head/tail: the fraction of u that fades in and out; edge: the same across."""
    u = np.linspace(0, 1, w, dtype=np.float32)[None, :] * np.ones((h, 1), np.float32)
    v = np.linspace(0, 1, h, dtype=np.float32)[:, None] * np.ones((1, w), np.float32)
    sw = v
    along = u - phase  # phase slides the vapour downstream while the sheet's soft ends stay put
    fine = _noise(along * 0.9, sw * strands, seed + 3)
    hair = _noise(along * 1.8, sw * strands * 2.4, seed + 4)
    puff = _noise(along * 2.2, sw * 7.0, seed + 6)
    a = np.clip((fine - 0.42) * 2.2, 0, 1) ** 1.3 * 0.9 + np.clip((hair - 0.55) * 2.4, 0, 1) * 0.5
    a = a * (0.35 + 1.0 * puff) + 0.14 * puff
    if soft:  # a few uneven wisps in a haze
        clump = _noise(along * 0.8, sw * 4.3, seed + 7)
        a = a * (1 - soft) * 1.0 + a * soft * np.clip((clump - 0.35) * 1.8, 0, 1) + soft * 0.55 * np.clip(clump - 0.3, 0, 1) * puff
    a *= _smooth(0, head, u) * (1 - _smooth(1 - tail, 1.0, u)) * _smooth(0, edge, v) * (1 - _smooth(1 - edge, 1.0, v))
    col = np.broadcast_to(_hex(color), (h, w, 3))
    out = (np.dstack([col, np.clip(a * opacity, 0, 1)]) * 255 + 0.5).astype(np.uint8)
    out.setflags(write=False)
    return out
