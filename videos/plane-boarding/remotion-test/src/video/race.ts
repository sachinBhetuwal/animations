// The hangar race view, animated: any number of cabin mock-ups from above, each showing its sim
// state, its gate sign and clock, and (optionally) its boarding line down the centre gap.
import {BlurFilter, Container, Graphics, Text} from 'pixi.js';
import {flat, LIGHT, lin, part, pool, rng, v} from '../kit/gfx';
import {personTop} from '../kit/person';
import {gateSign} from '../stills/Race';

const GOLD = '#FFC93C', RED = '#FF4A3D';
export type Cab = {meth: string; cx: number; state: Record<string, any[]>; clock: string; name: string;
  lane?: number; door?: number; qk?: Record<string, number>; sway?: Record<string, number>; glowSeats?: Set<string>; glow?: number;
  signDim?: number; done?: boolean};
export type RaceOpts = {PX: number; RYF: number; cabins: Cab[]; t: number; signY?: number; signW?: number;
  cam?: {x: number; y: number; s: number}; floorH?: number};

export function raceView(world: Container, d: any, o: RaceOpts, w = 1080, h = 1920) {
  const {PX, RYF} = o;
  const cam = new Container();
  world.addChild(cam);
  if (o.cam) { cam.pivot.set(o.cam.x, o.cam.y); cam.position.set(w / 2, h / 2); cam.scale.set(o.cam.s); }
  const L = LIGHT(0.55, 0.8, '#FFE0B0', 1.6);
  const rp = (cx: number, x: number, y: number) => v(cx + x * PX, RYF + (d.front - y) * PX);
  const R = rng(11);
  const W0 = -600, W1 = w + 600, H0 = -1200, H1 = h + 1400;
  // ── hangar floor ──
  flat(cam, (g) => g.rect(W0, H0, W1 - W0, H1 - H0), lin(0, H0, 0, H1, [[0, '#2E3448'], [0.45, '#20263A'], [1, '#141824']]));
  for (let y = H0; y < H1; y += 250) flat(cam, (g) => g.moveTo(W0, y).lineTo(W1, y + 26).stroke({width: 2, color: '#0E111A', alpha: 0.7}), '#000', 0);
  for (let x = W0 + 60; x < W1; x += 680) flat(cam, (g) => g.moveTo(x, H0).lineTo(x - 40, H1).stroke({width: 2, color: '#0E111A', alpha: 0.7}), '#000', 0);
  for (let k = 0; k < 120; k++) {
    const x = W0 + R() * (W1 - W0), y = H0 + R() * (H1 - H0);
    flat(cam, (g) => g.moveTo(x, y).lineTo(x + (R() - 0.5) * 120, y + (R() - 0.5) * 14).stroke({width: 1 + R() * 2, color: '#3C4258', alpha: 0.35}), '#000', 0);
  }
  for (let k = 0; k < 18; k++) pool(cam, W0 + R() * (W1 - W0), H0 + R() * (H1 - H0), 30 + R() * 60, 14 + R() * 30, '#06070C', 0.35, 'multiply', R() * 3);
  const stands: [number, number][] = [[40, 300], [w - 40, 260], [30, 1250], [w - 30, 1300], [w - 40, 1820], [40, 1840], [-300, 800], [w + 300, 800]];
  for (const [x, y] of stands) {
    pool(cam, x, y, 640, 640, '#FFB46A', 0.32);
    pool(cam, x + (x < w / 2 ? 90 : -90), y + 260, 60, 420, '#FFD9A6', 0.12);
    const tx = x < w / 2 ? x + 160 : x - 160;
    flat(cam, (g) => g.moveTo(x, y).bezierCurveTo(tx, y + 60, tx - 40, y + 200, tx + 20, y + 330).stroke({width: 4, color: '#0B0D14', alpha: 0.8}), '#000', 0);
  }
  pool(cam, w / 2, 1000, 760, 1150, '#FFD9A6', 0.1);

  for (const c of o.cabins) {
    const cx = c.cx, top = rp(cx, 0, d.front).y, bot = rp(cx, 0, d.back).y;
    const l = cx - 2 * PX, r = cx + 2 * PX;
    const door = c.door ?? 1;
    // stand markings
    const x0 = cx - 2.55 * PX, x1 = cx + 2.55 * PX, y0 = RYF - 2.7 * PX, y1 = RYF + 14.8 * PX;
    flat(cam, (g) => g.roundRect(x0, y0, x1 - x0, y1 - y0, 30).stroke({width: 5, color: '#C9A23A', alpha: 0.45}), '#000', 0);
    const shell: number[] = [];
    for (let k = 0; k <= 36; k++) { const a = -Math.PI / 2 + (Math.PI * k) / 36; shell.push(cx + 2 * PX * Math.sin(a), top - 2.1 * PX * Math.pow(Math.cos(a), 0.85)); }
    for (let k = 0; k <= 24; k++) { const t = k / 24; shell.push(cx + 2 * PX * (1 - 0.8 * Math.pow(t, 1.6)), bot + 2.5 * t * PX); }
    for (let k = 24; k >= 0; k--) { const t = k / 24; shell.push(cx - 2 * PX * (1 - 0.8 * Math.pow(t, 1.6)), bot + 2.5 * t * PX); }
    for (const side of [-1, 1]) {
      const w0 = cx + side * 2 * PX, span = (side === door ? 0.4 : 1.4) * PX;
      const yA = rp(cx, 0, 1.6).y, yB = rp(cx, 0, -1.4).y;
      const pts = [w0, yA, w0 + side * span, yA + 0.5 * span, w0 + side * span, yB + 0.2 * span, w0, yB];
      const sh = new Graphics().poly(pts.map((p, i) => p + (i % 2 ? 40 : 30))).fill({color: '#04050A', alpha: 0.55});
      sh.filters = [new BlurFilter({strength: 14})];
      cam.addChild(sh);
      part(cam, (g) => g.poly(pts), '#AEB3BC', L, [Math.min(w0, w0 + side * span), yA, Math.max(w0, w0 + side * span), yB], {rim: 1.2});
    }
    const sh = new Graphics().poly(shell.map((p, i) => p + (i % 2 ? 44 : 32))).fill({color: '#04050A', alpha: 0.6});
    sh.filters = [new BlurFilter({strength: 20})];
    cam.addChild(sh);
    part(cam, (g) => g.poly(shell), '#CFC9BD', LIGHT(1, 0.2, '#FFF4E0', 3), [l, top - 2.1 * PX, r, bot + 2.5 * PX], {rim: 1.4});
    for (const sd of [-1, 1]) {
      flat(cam, (g) => g.rect(cx + sd * 1.93 * PX - 3, top, 6, bot - top), '#22345E');
      flat(cam, (g) => g.rect(cx + sd * 1.87 * PX - 1.5, top, 3, bot - top), '#C9A23A', 0.8);
    }
    for (let k = 0; k < 4; k++) {
      const a = -0.75 + k * 0.5, wx = cx + 1.42 * PX * Math.sin(a), wy = top - 1.55 * PX * Math.pow(Math.cos(a), 0.85);
      flat(cam, (g) => g.roundRect(wx - 11 * PX / 80, wy - 6 * PX / 80, 22 * PX / 80, 12 * PX / 80, 3), '#141C30');
    }
    const wall = 0.16 * PX, ix0 = l + wall, ix1 = r - wall, iy0 = top - 0.1 * PX, iy1 = bot + 0.1 * PX;
    flat(cam, (g) => g.roundRect(ix0, iy0, ix1 - ix0, iy1 - iy0, 10), lin(0, iy0, 0, iy1, [[0, '#4C455C'], [1, '#2F2D40']]));
    pool(cam, cx, (top + bot) / 2, 1.9 * PX, (bot - top) * 0.62, '#FFB36B', 0.28);
    flat(cam, (g) => g.rect(cx - 0.25 * PX, iy0, 0.5 * PX, iy1 - iy0), '#5A5070');
    const dx = door > 0 ? r : l, dy0 = rp(cx, 0, 5.95).y, dy1 = rp(cx, 0, 5.3).y;
    flat(cam, (g) => g.rect(door > 0 ? dx - wall - 1 : dx - 1, dy0, wall + 2, dy1 - dy0), '#5A5070');
    const sx0 = door > 0 ? dx : dx - 0.9 * PX;
    part(cam, (g) => g.roundRect(sx0, dy0 - 6, 0.9 * PX, dy1 - dy0 + 12, 5), '#7E8492', L, [sx0, dy0, sx0 + 0.9 * PX, dy1], {rim: 1});
    for (let k = 0; k < 5; k++) { const x = sx0 + (k + 0.5) * 0.9 * PX / 5; flat(cam, (g) => g.rect(x - 1.5, dy0, 3, dy1 - dy0), '#B8BDC8'); }
    for (const [ox, oy] of [[door * 1.25, -0.2], [door * 1.25, 0.9]]) {
      const p = v(dx + ox * PX, dy0 + oy * PX), s = PX / 80;
      pool(cam, p.x + 6, p.y + 8, 18 * s, 14 * s, '#05060A', 0.6, 'multiply');
      part(cam, (g) => g.circle(p.x, p.y, 11 * s), '#FF7A2A', L, [p.x - 12, p.y - 12, p.x + 12, p.y + 12], {rim: 0.6});
      flat(cam, (g) => g.circle(p.x, p.y, 7 * s).stroke({width: 3 * s, color: '#F4F1EA'}), '#000', 0);
    }
    for (let k = 0; k < 14; k++) {
      const y = top + (0.35 + k * 0.8) * PX;
      for (const [s, x] of [[-1, l + wall / 2], [1, r - wall / 2]] as [number, number][]) {
        if (s === door && y > dy0 - 10 && y < dy1 + 10) continue;
        flat(cam, (g) => g.roundRect(x - 2.5, y, 5, 11 * PX / 80, 2), '#FFD58F');
        pool(cam, x + s * 14, y + 5, 26, 14, '#FF9F4A', 0.4);
      }
    }
    // state
    const ents = Object.entries(c.state);
    for (const [, p] of ents) if (p[2] === 'stow') {
      const q = rp(cx, p[3] * 1.66, p[1] - 0.15);
      const a = 0.6 + 0.4 * Math.sin(o.t * 6 + p[1]);
      flat(cam, (g) => g.roundRect(q.x - 5, q.y - 0.36 * PX, 10, 0.72 * PX, 4), GOLD);
      pool(cam, q.x - p[3] * 20, q.y, 70 * PX / 80, 60 * PX / 80, GOLD, 0.7 + 0.3 * a);
    }
    d.row_y.forEach((ry: number, i: number) => {
      for (const s of 'ABCDEF') {
        const q = rp(cx, d.seat_x[s], ry - 0.05), sw = 0.21 * PX, shh = 0.25 * PX;
        pool(cam, q.x + 3, q.y + 6, sw * 1.3, shh * 1.2, '#08090F', 0.5, 'multiply');
        part(cam, (g) => g.roundRect(q.x - sw, q.y - shh, sw * 2, shh * 2, 6), '#33446E', L, [q.x - sw, q.y - shh, q.x + sw, q.y + shh], {rim: 0.7});
        flat(cam, (g) => g.roundRect(q.x - sw, q.y + shh * 0.3, sw * 2, shh * 0.7, 5), '#232D48');
        const gl = c.glowSeats?.has(`${i + 1}${s}`);
        flat(cam, (g) => g.roundRect(q.x - sw * 0.55, q.y + shh * 0.45, sw * 1.1, shh * 0.4, 3), gl ? GOLD : '#D8CFBE');
        if (gl) pool(cam, q.x, q.y + shh * 0.6, sw * 2.2, shh * 1.4, GOLD, c.glow ?? 0.8);
      }
    });
    for (const [id, p] of ents) if (p[2] === 'sit') {
      const q = rp(cx, p[0], p[1]);
      personTop(cam, q.x, q.y - 3, PX, d.colors[id], +id, L, -Math.PI / 2, 'sit');
    }
    for (const [id, p] of ents) if (p[2] !== 'sit' && p[2] !== 'queue') {
      const q = rp(cx, p[0], p[1]);
      if (p[2] === 'jam') {
        pool(cam, q.x, q.y + 4, 46 * PX / 80, 30 * PX / 80, RED, 1.0);
        for (const dy of [-14, 0, 14]) flat(cam, (g) => g.circle(q.x - 0.22 * PX, q.y + dy * PX / 80, 3).circle(q.x + 0.22 * PX, q.y + dy * PX / 80, 3), '#FF8A7A');
      }
      personTop(cam, q.x, q.y, PX, d.colors[id], +id, L, Math.PI / 2, p[2] === 'stow' ? 'stow' : p[2] === 'jam' ? 'jam' : 'walk', o.t * 9 + +id);
    }
    if (c.lane !== undefined) {
      const foot = v(sx0 + 0.45 * PX, (dy0 + dy1) / 2);
      for (const [id, p] of ents) if (p[2] === 'queue') {
        const k = c.qk?.[id] ?? p[4];
        const y = foot.y + 50 + k * 48;
        if (y > h + 400) continue;
        const kk = Math.min(1, k);
        const x = foot.x + (c.lane - foot.x) * (0.4 + 0.6 * Math.min(1, Math.max(0, k))) + (k > 1 ? Math.sin(k * 1.7 + +id) * 4 : 0) + (c.sway?.[id] ?? 0);
        personTop(cam, x * (1) , y, PX, d.colors[id], +id, L, -Math.PI / 2, 'queue', o.t * 9 + +id * 0 + k);
      }
    }
  }
  for (const [x, y] of stands) {
    for (const a of [0.3, 2.4, 4.5]) flat(cam, (g) => g.moveTo(x, y).lineTo(x + 38 * Math.cos(a), y + 38 * Math.sin(a)).stroke({width: 5, color: '#2A2D36'}), '#000', 0);
    flat(cam, (g) => g.circle(x, y, 14), '#FFF1D0');
    pool(cam, x, y, 70, 70, '#FFC27A', 0.9);
  }
  for (const c of o.cabins) {
    const sg = new Container();
    gateSign(sg, c.cx, o.signY ?? 196, c.name, c.clock, o.signW ?? 330);
    sg.alpha = 1 - (c.signDim ?? 0) * 0.6;
    cam.addChild(sg);
  }
  return cam;
}
