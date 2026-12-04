// Hero: frame 0. Standing in the BACK TO FRONT aisle looking aft at sunset: rows of seated
// passengers facing us, the low sun pouring through the left windows, and in the aisle a pink
// passenger lifting a bag into an open (gold) bin while the people behind them wait on red lights.
import {BlurFilter, Container, Graphics, Text} from 'pixi.js';
import {flat, LIGHT, lin, mix, part, pool, shade, v} from '../kit/gfx';
import {heldBag, personBack, personSeated, rollerBag} from '../kit/person';
import {finish} from '../kit/finish';
import {Ctx} from '../kit/PixiStill';

const GOLD = '#FFC93C', RED = '#FF4A3D', PINK = '#F2639E';
const F = 980, VPX = 540, VPY = 700, CAMH = 1.6, CAMX = 0.1;
const P = (X: number, Hh: number, Z: number) => v(VPX + (F * (X - CAMX)) / Z, VPY + (F * (CAMH - Hh)) / Z);
const ZROW = (r: number) => 2.35 + 0.8 * (r - 1);
const Z0 = 1.2, Z1 = 11.9;
const SEATX = [-1.4, -0.95, -0.5, 0.5, 0.95, 1.4];

const quad = (a: [number, number], b: [number, number], z0: number, z1: number) => {
  const p = [P(a[0], a[1], z0), P(b[0], b[1], z0), P(b[0], b[1], z1), P(a[0], a[1], z1)];
  return p.flatMap((q) => [q.x, q.y]);
};

export type Actor = {z: number; X: number; Y?: number; kind: 'lift' | 'wait' | 'walk'; seed: number; shirt: string; k?: number; step?: number;
  bag?: string; roller?: string};
export type AisleOpts = {actors: Actor[]; open: [number, number][]; seated: Record<string, [number, string]>; red: [number, number] | null;
  plaque?: number};

export function aisle(stage: Container, {w, h}: Ctx) {
  const world = new Container();
  const seated: Record<string, [number, string]> = {};
  for (const r of [10, 11, 12]) SEATX.forEach((_, i) => { if ((r * 7 + i * 3) % 5 !== 0) seated[`${r}-${i}`] = [r * 6 + i, PINK]; });
  aisleScene(world, w, h, {seated, open: [[-1, 3]], red: [ZROW(2), ZROW(5) + 0.2], plaque: 3, actors: [
    {z: ZROW(8) + 0.1, X: 0, kind: 'walk', seed: 77, shirt: PINK, step: 1},
    {z: ZROW(3) - 0.4, X: -0.62, kind: 'lift', seed: 21, shirt: PINK, k: 1, bag: '#23355E'},
    {z: ZROW(4) + 0.1, X: 0.02, kind: 'wait', seed: 7, shirt: PINK, roller: '#6B2430'},
    {z: ZROW(2) + 0.2, X: 0.06, kind: 'wait', seed: 44, shirt: PINK},
  ]});
  finish(stage, world, w, h, {bloom: 0.8, threshold: 0.86, vignette: 0.8, grain: 0.05, warm: 0.04, cy: 0.42});
}
export {ZROW};

export function aisleScene(world: Container, w: number, h: number, o: AisleOpts) {
  const L = LIGHT(1, 0.25, '#FFC890', 2.6);
  flat(world, (g) => g.rect(0, 0, w, h), '#3A3128');
  // ── the cabin shell: strips along the cabin, shaded by how they face the light ──
  const prof: [number, number][] = [[0.0, 2.32], [0.8, 2.24], [0.9, 2.14], [0.9, 1.62], [1.86, 1.62], [1.97, 1.2], [1.92, 0.7], [1.8, 0.0]];
  const cols = ['#B2A48E', '#C2B49E', '#D6CAB6', '#CBBDA6', '#8E806C', '#B9AA92', '#A39480'];
  for (const s of [-1, 1]) for (let i = prof.length - 2; i >= 0; i--) {
    const a: [number, number] = [s * prof[i][0], prof[i][1]], b: [number, number] = [s * prof[i + 1][0], prof[i + 1][1]];
    const c = s < 0 ? shade(cols[i], 1.05) : shade(cols[i], 0.82);
    const pts = quad(a, b, Z0, Z1);
    flat(world, (g) => g.poly(pts), lin(pts[0], pts[1], VPX, VPY, [[0, c], [1, shade(c, 0.55)]]));
  }
  // aft bulkhead with the galley curtain, warm light behind
  const bw = [P(-1.9, 0, Z1), P(1.9, 0, Z1), P(1.9, 2.3, Z1), P(-1.9, 2.3, Z1)];
  flat(world, (g) => g.poly(bw.flatMap((q) => [q.x, q.y])), '#8A7C68');
  const c0 = P(-0.45, 0, Z1), c1 = P(0.45, 2.0, Z1);
  flat(world, (g) => g.rect(c0.x, c1.y, c1.x - c0.x, c0.y - c1.y), lin(0, c1.y, 0, c0.y, [[0, '#3C4A72'], [1, '#26304E']]));
  pool(world, VPX, (c0.y + c1.y) / 2, 140, 120, '#FFB36B', 0.35);
  // floor + carpet aisle with its path lights
  flat(world, (g) => g.poly(quad([-1.8, 0], [1.8, 0], Z0, Z1)), lin(0, h, 0, VPY, [[0, '#3A3F52'], [1, '#22263A']]));
  flat(world, (g) => g.poly(quad([-0.27, 0.001], [0.27, 0.001], Z0, Z1)), lin(0, h, 0, VPY, [[0, '#55506E'], [1, '#2E2C44']]));
  for (let z = Z0 + 0.3; z < Z1; z += 0.4) {
    const red = !!o.red && z > o.red[0] && z < o.red[1];
    for (const s of [-1, 1]) {
      const p = P(s * 0.29, 0, z), r = Math.max(1.5, 22 / z);
      flat(world, (g) => g.ellipse(p.x, p.y, r * 1.6, r * 0.6), red ? '#FFB0A0' : '#E6D6B8', red ? 1 : 0.6);
      if (red) pool(world, p.x, p.y, r * 7, r * 2.5, RED, 0.8);
    }
  }
  // ceiling light strip down the middle, cove lights over the bins
  flat(world, (g) => g.poly(quad([-0.06, 2.31], [0.06, 2.31], 1.6, Z1)), '#FFF0D0');
  pool(world, VPX, P(0, 2.3, 4).y, 260, 120, '#FFD8A0', 0.35);
  for (const s of [-1, 1]) flat(world, (g) => g.poly(quad([s * 0.9, 2.15], [s * 0.86, 2.2], Z0, Z1)), '#FFE2B0', 0.9);
  // windows on both walls, sunset outside; light shafts from the left
  const shafts = new Container();
  for (let r = 1; r <= 13; r++) {
    const z = ZROW(r) - 0.15;
    for (const s of [-1, 1]) {
      const pts = [P(s * 1.96, 1.05, z - 0.13), P(s * 1.96, 1.05, z + 0.13), P(s * 1.94, 1.42, z + 0.13), P(s * 1.94, 1.42, z - 0.13)];
      const xs = pts.map((q) => q.x), ys = pts.map((q) => q.y);
      const cx = xs.reduce((a, b) => a + b) / 4, cy = ys.reduce((a, b) => a + b) / 4;
      const ww = Math.abs(xs[0] - xs[1]), hh = Math.abs(ys[3] - ys[0]);
      flat(world, (g) => g.ellipse(cx, cy, ww * 0.62 + 2, hh * 0.56 + 2), s < 0 ? '#E8DCC8' : '#A89A84');
      flat(world, (g) => g.ellipse(cx, cy, ww * 0.5, hh * 0.47), s < 0 ? lin(0, cy - hh / 2, 0, cy + hh / 2, [[0, '#FFB36B'], [0.6, '#FFE6A8'], [1, '#C46A6A']])
        : lin(0, cy - hh / 2, 0, cy + hh / 2, [[0, '#5B4C8C'], [1, '#D9728A']]));
      if (s < 0) {
        pool(world, cx, cy, ww * 1.4, hh * 1.1, '#FFC27A', 0.5);
        const f = P(0.3, 0.6, z + 0.5);
        flat(shafts, (g) => g.poly([cx, cy - hh / 2, cx, cy + hh / 2, f.x, f.y + 60 / z, f.x - 10, f.y - 140 / z]), '#FFC27A', 0.2);
      }
    }
  }
  shafts.blendMode = 'add';
  shafts.filters = [new BlurFilter({strength: 20, quality: 4})];
  world.addChild(shafts);
  // bins: one door per row each side; row 5 left open with the gold stow light
  for (const s of [-1, 1]) for (let r = 13; r >= 1; r--) {
    const z0 = ZROW(r) - 0.55, z1 = ZROW(r) + 0.25;
    const open = o.open.some(([os, or]) => os === s && or === r);
    const pts = quad([s * 0.9, 1.64], [s * 0.9, 2.13], z0 + 0.02, z1 - 0.02);
    if (open) {
      flat(world, (g) => g.poly(pts), lin(0, P(0, 2.1, z0).y, 0, P(0, 1.64, z0).y, [[0, '#8A5A12'], [1, '#FFD36A']]));
      const d = [P(s * 0.9, 2.13, z0), P(s * 0.9, 2.13, z1), P(s * 0.45, 2.42, z1), P(s * 0.45, 2.42, z0)];
      part(world, (g) => g.poly(d.flatMap((q) => [q.x, q.y])), '#D9CDB8', LIGHT(0, -1, '#FFE6A0', 3), [d[2].x, d[2].y, d[0].x, d[0].y]);
      const m = P(s * 0.9, 1.8, (z0 + z1) / 2);
      pool(world, m.x, m.y, 150, 110, GOLD, 0.75);
    } else {
      part(world, (g) => g.poly(pts), s < 0 ? '#D7CBB7' : '#B3A590', LIGHT(-s, 0.4, '#FFF0D8', 1.5), [Math.min(...pts.filter((_, i) => i % 2 === 0)), P(0, 2.13, z0).y, Math.max(...pts.filter((_, i) => i % 2 === 0)), P(0, 1.64, z0).y], {rim: 0.6});
      // door details: a recessed seam, the latch, the lit lip catching the cove light
      const q = (X: number, Hh: number, zz: number) => P(s * X, Hh, zz);
      const e0 = q(0.9, 1.7, z0 + 0.06), e1 = q(0.9, 1.7, z1 - 0.06), e2 = q(0.9, 2.07, z1 - 0.06), e3 = q(0.9, 2.07, z0 + 0.06);
      flat(world, (g) => g.poly([e0.x, e0.y, e1.x, e1.y, e2.x, e2.y, e3.x, e3.y]).stroke({width: Math.max(1, 6 / z0), color: s < 0 ? '#B8AA92' : '#8E8070', alpha: 0.8}), '#000', 0);
      const lt = q(0.9, 1.74, (z0 + z1) / 2), lw = 70 / ((z0 + z1) / 2);
      flat(world, (g) => g.roundRect(lt.x - lw / 2, lt.y - lw * 0.12, lw, lw * 0.24, lw * 0.12), '#6E6456');
      const l0 = q(0.9, 1.64, z0), l1 = q(0.9, 1.64, z1);
      flat(world, (g) => g.moveTo(l0.x, l0.y).lineTo(l1.x, l1.y).stroke({width: Math.max(1.5, 10 / z0), color: '#F4E6C8', alpha: 0.85}), '#000', 0);
    }
    // row number plaque on the bin lip
    if (r <= 9) {
      const p = P(s * 0.9, 1.6, ZROW(r) - 0.15), k = 1 / ZROW(r);
      flat(world, (g) => g.roundRect(p.x - 70 * k, p.y - 26 * k, 140 * k, 52 * k, 8 * k), '#23262B');
      const t = new Text({text: String(r), style: {fontFamily: 'Bahnschrift', fontSize: 40 * k, fill: r === o.plaque ? '#FFD23F' : '#CDBB80', fontWeight: 'bold'}});
      t.anchor.set(0.5); t.position.set(p.x, p.y); world.addChild(t);
    }
  }
  // ── rows far to near, with the aisle people slotted in by depth ──
  const seated = o.seated;
  const actors: [number, () => void][] = o.actors.map((a) => [a.z, () => {
    const p = P(a.X, a.Y ?? 0, a.z), H = (F * 1.72) / a.z;
    if (a.roller && a.kind !== 'lift') rollerBag(world, p.x + 0.19 * H, p.y + 4, H / 1.68, a.roller, L);
    if (a.kind === 'lift') {
      const k = a.k ?? 1;
      const lb = personBack(world, p.x, p.y, H, a.shirt, a.seed, L, {lift: k});
      heldBag(world, (lb.hands[0].x + lb.hands[1].x) / 2 - 14 * k, lb.hands[0].y - 0.06 * H, H / 1.72, a.bag ?? '#23355E', L, -0.14 * k);
    } else personBack(world, p.x, p.y, H, a.shirt, a.seed, L, {step: a.step ?? 0});
  }]);
  const draws: [number, () => void][] = [...actors];
  for (let r = 12; r >= 1; r--) {
    const z = ZROW(r);
    draws.push([z + 0.05, () => {
      for (const i of [0, 5, 1, 4, 2, 3]) {
        const X = SEATX[i], k = 1 / z;
        const b0 = P(X - 0.22, 0.45, z), b1 = P(X + 0.22, 1.12, z);
        part(world, (g) => g.roundRect(b0.x, b1.y, b1.x - b0.x, b0.y - b1.y, 60 * k), '#2B3854', L, [b0.x, b1.y, b1.x, b0.y], {rim: 0.8});
        const hc0 = P(X - 0.16, 0.98, z - 0.01), hc1 = P(X + 0.16, 1.1, z - 0.01);
        flat(world, (g) => g.roundRect(hc0.x, hc1.y, hc1.x - hc0.x, hc0.y - hc1.y, 30 * k), mix('#EDE6DA', '#2B3854', Math.min(0.6, z / 25)));
        const sp = seated[`${r}-${i}`];
        const cu = P(X, 0.48, z - 0.25);
        if (sp) personSeated(world, cu.x, cu.y, (F * 1.68) / (z - 0.2), sp[1], sp[0], L);
        const t0 = P(X - 0.23, 0.5, z - 0.46), t1 = P(X + 0.23, 0.5, z - 0.46), t2 = P(X + 0.22, 0.5, z), t3 = P(X - 0.22, 0.5, z);
        flat(world, (g) => g.poly([t0.x, t0.y, t1.x, t1.y, t2.x, t2.y, t3.x, t3.y]), '#3C4F80');
        const c0 = P(X - 0.23, 0.4, z - 0.46), c1 = P(X + 0.23, 0.5, z - 0.46);
        part(world, (g) => g.roundRect(c0.x, c1.y, c1.x - c0.x, c0.y - c1.y, 16 * k), '#2A3860', L, [c0.x, c1.y, c1.x, c0.y], {rim: 0.6});
      }
    }]);
  }
  draws.sort((a, b) => b[0] - a[0]).forEach(([, f]) => f());
  // foreground: the front row's headrests right at the lens, out of focus
  const fg = new Container();
  for (const [x, wd] of [[30, 520], [1060, 520]] as [number, number][]) {
    flat(fg, (g) => g.roundRect(x - wd / 2, 1300, wd, 800, 150), lin(0, 1300, 0, 1920, [[0, '#33416A'], [0.5, '#1C2440'], [1, '#0A0D18']]));
    flat(fg, (g) => g.roundRect(x - wd / 2 + 60, 1330, wd - 120, 200, 80), '#7A7266');
    pool(fg, x + (x < 500 ? 140 : -140), 1350, 140, 40, '#FFC27A', 0.25);
  }
  // the aisle carpet in front of us catches the window light
  pool(world, 540, 1500, 260, 380, '#FFB36B', 0.12);
  fg.filters = [new BlurFilter({strength: 12, quality: 5})];
  world.addChild(fg);
}
