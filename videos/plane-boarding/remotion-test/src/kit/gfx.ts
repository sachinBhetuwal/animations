// Drawing helpers for the lit-flat 2D look on PixiJS: colours, seeded randomness, gradients,
// soft light sprites (additive pools and glows) and "lit parts" (a shape with a light-to-shade
// gradient across the key light and a rim crescent on the lit edge, clipped to its silhouette).
import {Container, FillGradient, Graphics, Sprite, Texture} from 'pixi.js';

export type V = {x: number; y: number};
export const v = (x: number, y: number): V => ({x, y});

// ── colour ─────────────────────────────────────────────────────────────────────────────
const rgb = (h: string) => {
  const n = parseInt(h.replace('#', ''), 16);
  return [(n >> 16) & 255, (n >> 8) & 255, n & 255];
};
const hex = (c: number[]) => '#' + c.map((x) => Math.round(Math.min(255, Math.max(0, x))).toString(16).padStart(2, '0')).join('');
export const mix = (a: string, b: string, k: number) => {
  const A = rgb(a), B = rgb(b);
  return hex(A.map((x, i) => x * (1 - k) + B[i] * k));
};
/** k < 1 darkens (multiply, pulled toward a cool shadow), k > 1 lightens toward a warm white. */
export const shade = (h: string, k: number) => {
  if (k < 1) return mix(hex(rgb(h).map((x) => x * k)), '#1C2450', (1 - k) * 0.35);
  return mix(h, '#FFF4E2', Math.min(1, k - 1));
};

// ── randomness (deterministic per seed) ────────────────────────────────────────────────
export const rng = (seed: number) => {
  let s = (seed * 2654435761) >>> 0 || 1;
  return () => {
    s ^= s << 13; s >>>= 0; s ^= s >> 17; s ^= s << 5; s >>>= 0;
    return s / 4294967296;
  };
};
export const pick = <T,>(r: () => number, a: T[]) => a[Math.floor(r() * a.length) % a.length];

// ── gradients ──────────────────────────────────────────────────────────────────────────
/** Gradients made while drawing a frame; destroyed after it renders (each owns a GPU texture). */
export const GRADS: FillGradient[] = [];
export const flushGradients = () => { GRADS.splice(0).forEach((g) => g.destroy()); };
export const lin = (x0: number, y0: number, x1: number, y1: number, stops: [number, string][]) => {
  const g = new FillGradient({type: 'linear', start: {x: x0, y: y0}, end: {x: x1, y: y1}, textureSpace: 'global'});
  GRADS.push(g);
  stops.forEach(([o, c]) => g.addColorStop(o, c));
  return g;
};

// ── soft light ─────────────────────────────────────────────────────────────────────────
let _glow: Texture | null = null;
/** A white radial falloff texture (1 at the centre, 0 at the rim). */
export const glowTex = () => {
  if (_glow) return _glow;
  const c = document.createElement('canvas');
  c.width = c.height = 256;
  const x = c.getContext('2d')!;
  const g = x.createRadialGradient(128, 128, 0, 128, 128, 128);
  for (let k = 0; k <= 10; k++) {
    const t = k / 10;
    g.addColorStop(t, `rgba(255,255,255,${Math.pow(1 - t, 2.2).toFixed(3)})`);
  }
  x.fillStyle = g;
  x.fillRect(0, 0, 256, 256);
  _glow = Texture.from(c);
  return _glow;
};
/** A soft elliptical pool of light (additive by default) or shade (blend 'multiply'). */
export const pool = (parent: Container, x: number, y: number, rx: number, ry: number, color: string, alpha = 1,
  blend: 'add' | 'screen' | 'multiply' | 'normal' = 'add', rot = 0) => {
  const s = new Sprite(glowTex());
  s.anchor.set(0.5);
  s.position.set(x, y);
  s.width = rx * 2;
  s.height = ry * 2;
  s.rotation = rot;
  s.tint = color;
  s.alpha = alpha;
  s.blendMode = blend;
  parent.addChild(s);
  return s;
};

// ── lit parts ──────────────────────────────────────────────────────────────────────────
export type Light = {dir: V; rim: string; rimW: number; shadeK: number; litK: number};
export const LIGHT = (dx: number, dy: number, rim = '#FFE2B0', rimW = 3): Light => {
  const n = Math.hypot(dx, dy) || 1;
  return {dir: {x: dx / n, y: dy / n}, rim, rimW, shadeK: 0.62, litK: 1.12};
};
export type PathFn = (g: Graphics) => Graphics;
/** True while a part's rim is being stroked: paths can skip inner sub-shapes (curls) so they leave no rings. */
export const PATH = {rimPass: false};

/** One body part / object: base gradient from lit to shaded across the light, rim on the lit side.
 * `dir` points FROM the light. bbox = rough extent for the gradient. */
export function part(parent: Container, path: PathFn, color: string, L: Light, bbox: [number, number, number, number],
  opts: {rim?: number; flat?: boolean; alpha?: number} = {}) {
  const [x0, y0, x1, y1] = bbox;
  const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, r = Math.max(x1 - x0, y1 - y0) / 2;
  const box = new Container();
  box.alpha = opts.alpha ?? 1;
  const mask = path(new Graphics()).fill('#fff');
  box.addChild(mask);
  box.mask = mask;
  const rimW = (opts.rim ?? 1) * L.rimW;
  const a = shade(color, L.litK), b = shade(color, L.shadeK);
  const p0 = {x: cx - L.dir.x * r, y: cy - L.dir.y * r}, p1 = {x: cx + L.dir.x * r, y: cy + L.dir.y * r};
  box.addChild(path(new Graphics()).fill(opts.flat ? color : lin(p0.x, p0.y, p1.x, p1.y, [[0, a], [0.45, color], [1, b]])));
  if (rimW > 0) {
    // rim: a stroke along the silhouette, bright on the lit side, fading out round the form
    const rc = mix(L.rim, a, 0.2);
    const g = new FillGradient({type: 'linear', start: p0, end: p1, textureSpace: 'global'});
    GRADS.push(g);
    g.addColorStop(0, rc + 'FF'); g.addColorStop(0.28, rc + 'C0'); g.addColorStop(0.5, rc + '00'); g.addColorStop(1, rc + '00');
    PATH.rimPass = true;
    const rg = path(new Graphics());
    PATH.rimPass = false;
    box.addChild(rg.stroke({width: rimW * 2, fill: g, join: 'round'}));
  }
  parent.addChild(box);
  return box;
}

/** A shape filled flat (no lighting): emissive things, dark details. */
export const flat = (parent: Container, path: PathFn, color: string | FillGradient, alpha = 1) => {
  const g = path(new Graphics());
  if (alpha <= 0) { /* stroke-only path */ } else if (typeof color === 'string') g.fill({color, alpha}); else g.fill({fill: color, alpha});
  parent.addChild(g);
  return g;
};

// ── geometry ───────────────────────────────────────────────────────────────────────────
export const add = (a: V, b: V) => v(a.x + b.x, a.y + b.y);
export const sub = (a: V, b: V) => v(a.x - b.x, a.y - b.y);
export const mul = (a: V, k: number) => v(a.x * k, a.y * k);
export const len = (a: V) => Math.hypot(a.x, a.y);
export const norm = (a: V) => mul(a, 1 / (len(a) || 1));
export const perp = (a: V) => v(-a.y, a.x);
export const lerp = (a: V, b: V, k: number) => v(a.x + (b.x - a.x) * k, a.y + (b.y - a.y) * k);

/** Two-bone IK: joint position for a limb from root to target with bone lengths a, b; bend = +1/-1. */
export function ik(root: V, target: V, a: number, b: number, bend: number): {joint: V; end: V} {
  let d = sub(target, root);
  let L = len(d);
  const maxL = (a + b) * 0.999;
  if (L > maxL) { d = mul(d, maxL / L); L = maxL; }
  const end = add(root, d);
  const cosA = (a * a + L * L - b * b) / (2 * a * L);
  const ang = Math.acos(Math.max(-1, Math.min(1, cosA)));
  const u = norm(d), p = perp(u);
  const joint = add(root, add(mul(u, Math.cos(ang) * a), mul(p, Math.sin(ang) * a * bend)));
  return {joint, end};
}

/** A tapered limb along a polyline (one outline, round ends): widths per point. */
export const limbN = (pts: V[], ws: number[]): PathFn => (g) => {
  const n = pts.length;
  const segN = (i: number) => perp(norm(sub(pts[i + 1], pts[i])));
  const nrm = pts.map((_, i) => i === 0 ? segN(0) : i === n - 1 ? segN(n - 2) : norm(add(segN(i - 1), segN(i))));
  const Lp = pts.map((p, i) => add(p, mul(nrm[i], ws[i] / 2))), Rp = pts.map((p, i) => sub(p, mul(nrm[i], ws[i] / 2)));
  g.moveTo(Lp[0].x, Lp[0].y);
  for (let i = 1; i < n; i++) g.lineTo(Lp[i].x, Lp[i].y);
  const ae = Math.atan2(nrm[n - 1].y, nrm[n - 1].x);
  g.arc(pts[n - 1].x, pts[n - 1].y, ws[n - 1] / 2, ae, ae + Math.PI, true);
  for (let i = n - 2; i >= 0; i--) g.lineTo(Rp[i].x, Rp[i].y);
  const as = Math.atan2(nrm[0].y, nrm[0].x);
  g.arc(pts[0].x, pts[0].y, ws[0] / 2, as + Math.PI, as, true);
  return g.closePath();
};
export const limb = (p0: V, p1: V, w0: number, w1: number): PathFn => limbN([p0, p1], [w0, w1]);
export const limb2 = (p0: V, p1: V, p2: V, w0: number, w1: number, w2: number): PathFn => limbN([p0, p1, p2], [w0, w1, w2]);
