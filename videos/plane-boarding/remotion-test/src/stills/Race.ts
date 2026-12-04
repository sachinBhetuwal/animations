// Hero: the race. Night hangar from above: two cabin mock-ups side by side (BACK TO FRONT left,
// RANDOM right), roofs off, under work lights; the boarding lines run down the centre gap from
// the airstairs at the inner front doors. Real sim state at 2:10 (public/stills.json).
import {BlurFilter, Container, Graphics, Text} from 'pixi.js';
import {flat, LIGHT, lin, mix, part, pool, rng, shade, v} from '../kit/gfx';
import {personTop} from '../kit/person';
import {finish} from '../kit/finish';
import {Ctx} from '../kit/PixiStill';

const GOLD = '#FFC93C', RED = '#FF4A3D';
const PX = 80, RYF = 560;
const CX = {btf: 222, random: 858};

export function race(stage: Container, {w, h, data: d}: Ctx) {
  const world = new Container();
  const L = LIGHT(0.55, 0.8, '#FFE0B0', 1.6);
  const rp = (cx: number, x: number, y: number) => v(cx + x * PX, RYF + (d.front - y) * PX);
  const R = rng(11);
  // ── hangar floor ──
  flat(world, (g) => g.rect(0, 0, w, h), lin(0, 0, 0, h, [[0, '#2A3042'], [0.5, '#20263A'], [1, '#141824']]));
  for (let y = -40; y < h; y += 250) flat(world, (g) => g.moveTo(0, y).lineTo(w, y + 26).stroke({width: 2, color: '#0E111A', alpha: 0.7}), '#000', 0);
  for (const x of [-140, 540, 1220]) flat(world, (g) => g.moveTo(x, 0).lineTo(x - 30, h).stroke({width: 2, color: '#0E111A', alpha: 0.7}), '#000', 0);
  for (let k = 0; k < 80; k++) {
    const x = R() * w, y = R() * h;
    flat(world, (g) => g.moveTo(x, y).lineTo(x + (R() - 0.5) * 120, y + (R() - 0.5) * 14).stroke({width: 1 + R() * 2, color: '#3C4258', alpha: 0.35}), '#000', 0);
  }
  for (const x of [18, w - 18]) flat(world, (g) => g.rect(x - 4, 0, 8, h), '#C9A23A', 0.7);
  flat(world, (g) => g.rect(60, 1846, w - 120, 6), '#C9A23A', 0.6);
  const stands = [[40, 300], [w - 40, 260], [30, 1250], [w - 30, 1300], [w - 40, 1820], [40, 1840]];
  for (const [x, y] of stands) pool(world, x, y, 640, 640, '#FFB46A', 0.32);
  // polished concrete: long soft reflections of the lamps
  for (const [x, y] of stands) pool(world, x + (x < w / 2 ? 90 : -90), y + 260, 60, 420, '#FFD9A6', 0.12);
  // the stand markings painted round each mock-up, and the lead-in chevrons to the stairs
  for (const cx of [CX.btf, CX.random]) {
    const x0 = cx - 2.55 * PX, x1 = cx + 2.55 * PX, y0 = RYF - 2.7 * PX, y1 = RYF + (6.3 + 5.5 + 3.0) * PX;
    flat(world, (g) => g.roundRect(x0, y0, x1 - x0, y1 - y0, 30).stroke({width: 5, color: '#C9A23A', alpha: 0.45}), '#000', 0);
    for (let k = 0; k < 9; k++) flat(world, (g) => g.rect(x0 + 10, y0 + 120 + k * 150, 10, 60).rect(x1 - 20, y0 + 120 + k * 150, 10, 60), '#C9A23A', 0.08);
  }
  for (let k = 0; k < 4; k++) {
    const y = RYF + 140 + k * 46;
    flat(world, (g) => g.moveTo(540 - 40, y).lineTo(540, y + 22).lineTo(540 + 40, y).stroke({width: 6, color: '#E8E2D6', alpha: 0.18}), '#000', 0);
  }
  // power cables snaking from the stands, oil stains
  for (const [x, y] of stands) {
    const tx = x < w / 2 ? x + 160 : x - 160;
    flat(world, (g) => g.moveTo(x, y).bezierCurveTo(tx, y + 60, tx - 40, y + 200, tx + 20, y + 330).stroke({width: 4, color: '#0B0D14', alpha: 0.8}), '#000', 0);
  }
  for (let k = 0; k < 14; k++) pool(world, R() * w, R() * h, 30 + R() * 60, 14 + R() * 30, '#06070C', 0.35, 'multiply', R() * 3);
  pool(world, w / 2, 1000, 760, 1150, '#FFD9A6', 0.1);

  for (const meth of ['btf', 'random'] as const) {
    const cx = CX[meth], top = rp(cx, 0, d.front).y, bot = rp(cx, 0, d.back).y;
    const l = cx - 2 * PX, r = cx + 2 * PX;
    const door = meth === 'btf' ? 1 : -1;   // inner side
    // outline: nose, straight sides, tapered tail
    const shell: number[] = [];
    for (let k = 0; k <= 36; k++) { const a = -Math.PI / 2 + (Math.PI * k) / 36; shell.push(cx + 2 * PX * Math.sin(a), top - 2.1 * PX * Math.pow(Math.cos(a), 0.85)); }
    for (let k = 0; k <= 24; k++) { const t = k / 24; shell.push(cx + 2 * PX * (1 - 0.8 * Math.pow(t, 1.6)), bot + 2.5 * t * PX); }
    for (let k = 24; k >= 0; k--) { const t = k / 24; shell.push(cx - 2 * PX * (1 - 0.8 * Math.pow(t, 1.6)), bot + 2.5 * t * PX); }
    // wing roots (the long one outboard, a stub on the gap side), then the long soft shadow
    for (const side of [-1, 1]) {
      const w0 = cx + side * 2 * PX, span = (side === door ? 0.4 : 1.4) * PX;
      const yA = rp(cx, 0, 1.6).y, yB = rp(cx, 0, -1.4).y;
      const pts = [w0, yA, w0 + side * span, yA + 0.5 * span, w0 + side * span, yB + 0.2 * span, w0, yB];
      const sh = new Graphics().poly(pts.map((p, i) => p + (i % 2 ? 40 : 30))).fill({color: '#04050A', alpha: 0.55});
      sh.filters = [new BlurFilter({strength: 14})];
      world.addChild(sh);
      part(world, (g) => g.poly(pts), '#AEB3BC', L, [Math.min(w0, w0 + side * span), yA, Math.max(w0, w0 + side * span), yB], {rim: 1.2});
    }
    const sh = new Graphics().poly(shell.map((p, i) => p + (i % 2 ? 44 : 32))).fill({color: '#04050A', alpha: 0.6});
    sh.filters = [new BlurFilter({strength: 20})];
    world.addChild(sh);
    part(world, (g) => g.poly(shell), '#CFC9BD', LIGHT(1, 0.2, '#FFF4E0', 3), [l, top - 2.1 * PX, r, bot + 2.5 * PX], {rim: 1.4});
    for (const sd of [-1, 1]) {
      flat(world, (g) => g.rect(cx + sd * 1.93 * PX - 3, top, 6, bot - top), '#22345E');
      flat(world, (g) => g.rect(cx + sd * 1.87 * PX - 1.5, top, 3, bot - top), '#C9A23A', 0.8);
    }
    // blue cheat line along the rim and cockpit windows
    for (let k = 0; k < 4; k++) {
      const a = -0.75 + k * 0.5, wx = cx + 1.42 * PX * Math.sin(a), wy = top - 1.55 * PX * Math.pow(Math.cos(a), 0.85);
      flat(world, (g) => g.roundRect(wx - 11, wy - 6, 22, 12, 3), '#141C30');
      flat(world, (g) => g.roundRect(wx - 8, wy - 4, 8, 3, 1.5), '#9DB8E0', 0.6);
    }
    // the interior: floor, warm light, carpet aisle
    const wall = 0.16 * PX, ix0 = l + wall, ix1 = r - wall, iy0 = top - 0.1 * PX, iy1 = bot + 0.1 * PX;
    flat(world, (g) => g.roundRect(ix0, iy0, ix1 - ix0, iy1 - iy0, 10), lin(0, iy0, 0, iy1, [[0, '#4C455C'], [1, '#2F2D40']]));
    pool(world, cx, (top + bot) / 2, 1.9 * PX, (bot - top) * 0.62, '#FFB36B', 0.28);
    flat(world, (g) => g.rect(cx - 0.25 * PX, iy0, 0.5 * PX, iy1 - iy0), '#5A5070');
    for (let y = iy0 + 10; y < iy1; y += 22) flat(world, (g) => g.circle(cx, y, 2), '#7A6E92', 0.6);
    // the door and its airstair, steps catching the light
    const dx = door > 0 ? r : l, dy0 = rp(cx, 0, 5.95).y, dy1 = rp(cx, 0, 5.3).y;
    flat(world, (g) => g.rect(door > 0 ? dx - wall - 1 : dx - 1, dy0, wall + 2, dy1 - dy0), '#5A5070');
    const sx0 = door > 0 ? dx : dx - 0.9 * PX;
    part(world, (g) => g.roundRect(sx0, dy0 - 6, 0.9 * PX, dy1 - dy0 + 12, 5), '#7E8492', L, [sx0, dy0, sx0 + 0.9 * PX, dy1], {rim: 1});
    for (let k = 0; k < 5; k++) { const x = sx0 + (k + 0.5) * 0.9 * PX / 5; flat(world, (g) => g.rect(x - 1.5, dy0, 3, dy1 - dy0), '#B8BDC8'); }
    flat(world, (g) => g.rect(sx0, dy0 - 8, 0.9 * PX, 4).rect(sx0, dy1 + 4, 0.9 * PX, 4), '#3A3E48');
    for (const [ox, oy] of [[door * 1.25, -0.2], [door * 1.25, 0.9]]) {
      const c = v(dx + ox * PX, dy0 + oy * PX);
      pool(world, c.x + 6, c.y + 8, 18, 14, '#05060A', 0.6, 'multiply');
      flat(world, (g) => g.rect(c.x - 13, c.y - 13, 26, 26), '#2A2D33');
      part(world, (g) => g.circle(c.x, c.y, 11), '#FF7A2A', L, [c.x - 12, c.y - 12, c.x + 12, c.y + 12], {rim: 0.6});
      flat(world, (g) => g.circle(c.x, c.y, 7).stroke({width: 3, color: '#F4F1EA'}), '#000', 0);
      flat(world, (g) => g.circle(c.x, c.y, 3), '#FF9A50');
    }
    // windows glowing out onto the floor
    for (let k = 0; k < 14; k++) {
      const y = top + (0.35 + k * 0.8) * PX;
      for (const [s, x] of [[-1, l + wall / 2], [1, r - wall / 2]] as [number, number][]) {
        if (s === door && y > dy0 - 10 && y < dy1 + 10) continue;
        flat(world, (g) => g.roundRect(x - 2.5, y, 5, 11, 2), '#FFD58F');
        pool(world, x + s * 14, y + 5, 26, 14, '#FF9F4A', 0.4);
      }
    }
    // state at 2:10
    const st = d.race[meth];
    const seatedSet = new Set(st.seated.map((p: any) => `${p.row}${p.seat}`));
    const stows = st.aisle.filter((a: any) => a.state === 'stow');
    for (const a of stows) {     // the gold stow light over that row's bin, glowing onto the seats
      const p = rp(cx, a.side * 1.66, a.y - 0.15);
      flat(world, (g) => g.roundRect(p.x - 5, p.y - 0.36 * PX, 10, 0.72 * PX, 4), GOLD);
      pool(world, p.x - a.side * 20, p.y, 70, 60, GOLD, 0.9);
    }
    d.row_y.forEach((ry: number, i: number) => {
      for (const s of 'ABCDEF') {
        const c = rp(cx, d.seat_x[s], ry - 0.05), sw = 0.21 * PX, shh = 0.25 * PX;
        pool(world, c.x + 3, c.y + 6, sw * 1.3, shh * 1.2, '#08090F', 0.5, 'multiply');
        part(world, (g) => g.roundRect(c.x - sw, c.y - shh, sw * 2, shh * 2, 6), '#33446E', L, [c.x - sw, c.y - shh, c.x + sw, c.y + shh], {rim: 0.7});
        flat(world, (g) => g.roundRect(c.x - sw, c.y + shh * 0.3, sw * 2, shh * 0.7, 5), '#232D48');
        flat(world, (g) => g.roundRect(c.x - sw * 0.55, c.y + shh * 0.45, sw * 1.1, shh * 0.4, 3), '#D8CFBE');
        if (seatedSet.has(`${i + 1}${s}`)) {
          const id = 6 * i + 'ABCDEF'.indexOf(s) + 6;
          const sid = st.seated.find((p: any) => p.row === i + 1 && p.seat === s).id;
          personTop(world, c.x, c.y - 3, PX, d.colors[sid], sid, L, -Math.PI / 2, 'sit');
        }
      }
    });
    for (const a of st.aisle) {
      const p = rp(cx, a.state === 'stow' ? a.side * 0.06 : 0, a.y);
      if (a.state === 'jam') {
        pool(world, p.x, p.y + 4, 46, 30, RED, 1.0);
        for (const dy of [-14, 0, 14]) flat(world, (g) => g.circle(p.x - 0.22 * PX, p.y + dy, 3).circle(p.x + 0.22 * PX, p.y + dy, 3), '#FF8A7A');
      }
      personTop(world, p.x, p.y, PX, d.colors[a.id], a.id, L, Math.PI / 2, a.state, a.id);
    }
    // the line: from the airstair foot down the centre gap
    const lane = meth === 'btf' ? 495 : 585;
    const foot = v(sx0 + 0.45 * PX, (dy0 + dy1) / 2);
    st.waiting.forEach((id: number, k: number) => {
      const y = foot.y + 50 + k * 48;
      if (y > h + 30) return;
      const x = k === 0 ? foot.x + (lane - foot.x) * 0.4 : lane + Math.sin(k * 1.7 + id) * 4;
      personTop(world, x, y, PX, d.colors[id], id, L, -Math.PI / 2, 'queue', id + k);
    });
  }
  // work-light stands: tripod legs, glowing heads
  for (const [x, y] of stands) {
    for (const a of [0.3, 2.4, 4.5]) flat(world, (g) => g.moveTo(x, y).lineTo(x + 38 * Math.cos(a), y + 38 * Math.sin(a)).stroke({width: 5, color: '#2A2D36'}), '#000', 0);
    flat(world, (g) => g.circle(x, y, 14), '#FFF1D0');
    pool(world, x, y, 70, 70, '#FFC27A', 0.9);
  }
  // the gate signs, hung over each nose: name in sign yellow, the amber race clock
  for (const [meth, name] of [['btf', 'BACK TO FRONT'], ['random', 'RANDOM']] as const) gateSign(world, CX[meth], 196, name, d.clock);
  finish(stage, world, w, h, {bloom: 0.8, threshold: 0.9, vignette: 0.7, grain: 0.05, warm: 0.03, cy: 0.5});
}

export function gateSign(parent: Container, cx: number, y: number, name: string, clock: string, W = 330) {
  const H = W * 0.4, x0 = cx - W / 2;
  const sh = new Graphics().roundRect(x0 + 18, y + 24, W, H, 10).fill({color: '#000', alpha: 0.55});
  sh.filters = [new BlurFilter({strength: 12})];
  parent.addChild(sh);
  for (const px of [x0 + 34, x0 + W - 34]) flat(parent, (g) => g.rect(px - 3, y - 220, 6, 220), '#3A3E48');
  part(parent, (g) => g.roundRect(x0, y, W, H, 10), '#2A2D33', LIGHT(0.4, 1, '#8A8F9A', 2), [x0, y, x0 + W, y + H], {rim: 1});
  const t = new Text({text: name, style: {fontFamily: 'Bahnschrift', fontSize: W * 0.075, fill: '#FFD23F', fontWeight: 'bold', letterSpacing: 1}});
  t.anchor.set(0, 0.5); t.position.set(x0 + 20, y + H * 0.22);
  parent.addChild(t);
  flat(parent, (g) => g.roundRect(x0 + 16, y + H * 0.42, W - 32, H * 0.48, 5), '#0A0A0C');
  pool(parent, cx, y + H * 0.66, W * 0.3, H * 0.28, '#FF9A1F', 0.5);
  const c = new Text({text: clock, style: {fontFamily: 'Bahnschrift', fontSize: W * 0.16, fill: '#FFC43C', fontWeight: 'bold'}});
  c.anchor.set(0.5); c.position.set(cx, y + H * 0.67);
  parent.addChild(c);
}
