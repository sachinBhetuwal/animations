// Hero: the stow. A side cutaway across the aisle toward the left wall at sunset: rows 10-12 in
// profile, low sun pouring through the windows, row 11's bin open and glowing gold while a pink
// passenger lifts a bag into it; behind them the next passenger waits, red path lights under them.
import {BlurFilter, Container, Graphics, Text} from 'pixi.js';
import {flat, LIGHT, lin, mix, part, pool, shade, v} from '../kit/gfx';
import {heldBag, personSide, POSE, rollerBag} from '../kit/person';
import {finish} from '../kit/finish';
import {Ctx} from '../kit/PixiStill';

const GOLD = '#FFC93C', RED = '#FF4A3D', PINK = '#F2639E';
const U = 390;               // px per metre
const FLOOR = 1390;          // screen y of the cabin floor
const PITCH = 0.8;
const z = (m: number) => FLOOR - m * U;

export type BinOpts = {k: number; red: number; walkerX: number | null; walkPhase: number; glow: number};
export function bin(stage: Container, {w, h}: Ctx) {
  const world = new Container();
  binScene(world, w, h, {k: 1, red: 1, walkerX: null, walkPhase: 0, glow: 1});
  finish(stage, world, w, h, {bloom: 0.8, threshold: 0.86, vignette: 0.8, grain: 0.05, warm: 0.04});
}
export function binScene(world: Container, w: number, h: number, o: BinOpts) {
  const L = LIGHT(1, 0.3, '#FFC890', 3.2);
  const X = (row: number) => 560 + (row - 11) * PITCH * U;   // row centre on screen (front = left)

  // ── wall, windows with the sunset outside ──
  flat(world, (g) => g.rect(0, 0, w, h), lin(0, 0, 0, FLOOR, [[0, '#8F806C'], [0.45, '#B5A48B'], [1, '#8C7B66']]));
  const outside = new Container();
  for (let r = 8; r <= 14; r++) {
    const cx = X(r) - 0.08 * U, cy = z(1.25), ww = 0.26 * U, hh = 0.38 * U;
    // the window bezel and its deep reveal
    part(world, (g) => g.roundRect(cx - ww / 2 - 22, cy - hh / 2 - 24, ww + 44, hh + 48, ww / 2 + 22), '#C9BBA4', L, [cx - 90, cy - 120, cx + 90, cy + 120], {rim: 1.5});
    flat(world, (g) => g.roundRect(cx - ww / 2 - 8, cy - hh / 2 - 9, ww + 16, hh + 18, ww / 2 + 8), lin(cx, cy - hh, cx, cy + hh, [[0, '#6E604F'], [1, '#9C8C76']]));
    const sky = new Container();
    flat(sky, (g) => g.rect(cx - ww, cy - hh, ww * 2, hh * 2), lin(0, cy - hh / 2, 0, cy + hh / 2, [[0, '#5B4C8C'], [0.35, '#D9728A'], [0.62, '#FFB36B'], [0.75, '#FFE0A0'], [1, '#8C5A6A']]));
    pool(sky, cx - ww * 0.3, cy + hh * 0.15, ww * 0.5, ww * 0.5, '#FFF1C8', 1.0);
    flat(sky, (g) => g.circle(cx - ww * 0.3, cy + hh * 0.17, ww * 0.12), '#FFF8E6');
    flat(sky, (g) => g.ellipse(cx + ww * 0.1, cy - hh * 0.12, ww * 0.5, hh * 0.04).ellipse(cx - ww * 0.3, cy - hh * 0.2, ww * 0.35, hh * 0.03), '#F5A0A0', 0.6);
    flat(sky, (g) => g.rect(cx - ww, cy + hh * 0.3, ww * 2, hh), lin(0, cy + hh * 0.3, 0, cy + hh, [[0, '#6A4A66'], [1, '#2E2440']]));
    const m = new Graphics().roundRect(cx - ww / 2, cy - hh / 2, ww, hh, ww / 2).fill('#fff');
    sky.addChild(m); sky.mask = m;
    world.addChild(sky);
    flat(world, (g) => g.roundRect(cx - ww / 2 + 6, cy - hh / 2 + 6, ww * 0.25, hh - 12, ww / 4), '#FFFFFF', 0.12);
    // the shade pulled half way up, catching the light
    flat(world, (g) => g.roundRect(cx - ww / 2 - 2, cy - hh / 2 - 4, ww + 4, hh * 0.18, 8), lin(0, cy - hh / 2, 0, cy - hh * 0.3, [[0, '#B9AA92'], [1, '#9A8B74']]));
  }
  // light shafts from the windows, down and to the right
  const shafts = new Container();
  for (let r = 9; r <= 13; r++) {
    const cx = X(r) - 0.08 * U, cy = z(1.25);
    flat(shafts, (g) => g.poly([cx - 40, cy - 60, cx + 40, cy - 70, cx + 330, cy + 520, cx + 170, cy + 560]),
      lin(cx, cy, cx + 260, cy + 540, [[0, '#FFC27A'], [1, '#FF9F4A00']]), 0.75);
  }
  shafts.blendMode = 'add';
  shafts.filters = [new BlurFilter({strength: 26, quality: 4})];
  // ── ceiling, cove light, bins ──
  flat(world, (g) => g.rect(0, 0, w, z(2.14)), lin(0, 0, 0, z(2.14), [[0, '#3E362E'], [1, '#8A7C69']]));
  for (const x of [120, 420, 720, 1020]) {
    flat(world, (g) => g.roundRect(x - 60, 300, 120, 22, 11), '#F4EDE0');
    pool(world, x, 312, 110, 40, '#FFE2B0', 0.35);
  }
  part(world, (g) => g.rect(-10, 380, w + 20, 120), '#9A8C78', LIGHT(0, 1, '#FFE6C0', 3), [0, 380, w, 500]);
  for (let r = 8; r <= 14; r++) {
    const x = X(r) - 40;
    flat(world, (g) => g.roundRect(x - 70, 410, 140, 56, 10), '#6E6355');
    for (const dx of [-38, 0, 38]) {
      flat(world, (g) => g.circle(x + dx, 438, 12), '#3A332C');
      flat(world, (g) => g.circle(x + dx - 2, 436, 6), '#8C8274');
    }
    flat(world, (g) => g.roundRect(x + 90, 420, 60, 36, 8), '#2A2622');
    flat(world, (g) => g.circle(x + 120, 438, 9), '#5A5248');
  }
  flat(world, (g) => g.rect(0, z(2.14) - 24, w, 10), '#FFE9C4');
  pool(world, w / 2, z(2.14) - 30, w * 0.75, 70, '#FFB060', 0.35);
  const binTop = z(2.12), binBot = z(1.6);
  part(world, (g) => g.rect(-20, binTop, w + 40, binBot - binTop), '#C4B6A0', LIGHT(0, 1, '#FFE6C0', 4), [0, binTop, w, binBot]);
  for (let r = 8; r <= 14; r++) {
    const x0 = X(r) - PITCH * U / 2 + 4, x1 = X(r) + PITCH * U / 2 - 4;
    if (r === 11) continue;
    part(world, (g) => g.roundRect(x0, binTop + 14, x1 - x0, binBot - binTop - 30, 14), '#CDBFA9', LIGHT(0.3, 1, '#FFE6C0', 2.5), [x0, binTop, x1, binBot], {rim: 1});
    flat(world, (g) => g.roundRect((x0 + x1) / 2 - 50, binBot - 44, 100, 12, 6), '#8C7F6E');
  }
  // row 11: the door swung up, the gold stow light inside
  {
    const x0 = X(11) - PITCH * U / 2 + 4, x1 = X(11) + PITCH * U / 2 - 4;
    flat(world, (g) => g.rect(x0, binTop + 4, x1 - x0, binBot - binTop - 14), lin(0, binTop, 0, binBot, [[0, '#8A5A12'], [0.6, '#E0A22A'], [1, '#FFD36A']]));
    flat(world, (g) => g.rect(x0 + 10, binBot - 30, x1 - x0 - 20, 14), '#FFF3C4');
    pool(world, (x0 + x1) / 2, binBot - 20, (x1 - x0) * 0.7, 80, GOLD, 0.6);
    // the door, open: its inner face toward us, above the bin
    part(world, (g) => g.poly([x0 - 6, binTop + 6, x1 + 6, binTop + 6, x1 + 22, binTop - 150, x0 - 22, binTop - 150]), '#B9AC96',
      LIGHT(0, -1, '#FFE6A0', 5), [x0, binTop - 150, x1, binTop]);
    flat(world, (g) => g.poly([x0 + 10, binTop - 4, x1 - 10, binTop - 4, x1 + 2, binTop - 130, x0 - 2, binTop - 130]), lin(0, binTop, 0, binTop - 150, [[0, '#FFDF8A'], [1, '#E8D8B4']]), 0.65);
    pool(world, (x0 + x1) / 2, binTop - 40, (x1 - x0) * 0.6, 110, GOLD, 0.25);
  }
  // row numbers on the bin lip (sign yellow on charcoal plaques)
  for (let r = 9; r <= 13; r++) {
    const x = X(r) + PITCH * U / 2 - 70, y = binBot + 18;
    flat(world, (g) => g.roundRect(x - 34, y - 20, 68, 40, 6), '#23262B');
    const t = new Text({text: String(r), style: {fontFamily: 'Bahnschrift', fontSize: 30, fill: r === 11 ? '#FFD23F' : '#D9C88A', fontWeight: 'bold'}});
    t.anchor.set(0.5); t.position.set(x, y + 1);
    world.addChild(t);
    if (r === 11) pool(world, x, y, 60, 30, '#FFD23F', 0.5);
  }
  // ── floor and the aisle carpet ──
  flat(world, (g) => g.rect(0, FLOOR - 10, w, h - FLOOR + 10), lin(0, FLOOR, 0, h, [[0, '#4A4F62'], [1, '#262A38']]));
  flat(world, (g) => g.rect(0, FLOOR - 12, w, 10), '#6E6A62');
  // ── seats in profile, with their passengers: aft to front so a seat hides the legs behind it ──
  const seat = (r: number) => {
    const m = X(r);
    const S = (dx: number, dz: number) => [m + dx * U, z(dz)];
    flat(world, (g) => g.rect(m - 0.05 * U, z(0.42), 0.07 * U, 0.42 * U), '#2A2E38');
    flat(world, (g) => g.rect(m - 0.22 * U, z(0.06), 0.46 * U, 0.05 * U), '#30343E');
    part(world, (g) => g.roundRect(m - 0.29 * U, z(0.535), 0.52 * U, 0.12 * U, 0.05 * U), '#33446E', L, [m - 0.3 * U, z(0.55), m + 0.25 * U, z(0.4)]);
    part(world, (g) => g.poly([...S(0.12, 0.42), ...S(0.27, 0.42), ...S(0.36, 1.16), ...S(0.2, 1.17)]), '#2B3854', L, [m + 0.1 * U, z(1.2), m + 0.4 * U, z(0.4)], {rim: 1.2});
    part(world, (g) => g.roundRect(m + 0.17 * U, z(1.2), 0.2 * U, 0.17 * U, 18), '#F1ECE2', L, [m + 0.15 * U, z(1.22), m + 0.4 * U, z(1.0)], {rim: 1});
    part(world, (g) => g.roundRect(m - 0.22 * U, z(0.7), 0.42 * U, 0.06 * U, 10), '#3A4152', L, [m - 0.22 * U, z(0.72), m + 0.2 * U, z(0.62)]);
  };
  const seated: Record<number, [number, string]> = {10: [12, PINK], 9: [33, '#9C7CFF'], 12: [41, PINK]};
  for (let r = 14; r >= 7; r--) {
    seat(r);
    if (seated[r]) {
      const H = 1.7 * U * 0.95, hipX = X(r) + 0.04 * U, fy = z(0.5) + 0.5 * H, fl = (FLOOR - fy) / H - 0.035;
      const pose = {...POSE.sit, footBack: v(0.22, fl), footFront: v(0.26, fl), handNear: v(0.16, -0.5), handFar: v(0.2, -0.51)};
      personSide(world, hipX, fy, H, seated[r][1], seated[r][0], L, pose, -1, {shadow: false});
    }
  }
  world.addChild(shafts);
  // where the beams land: warm window-shaped patches on the seat backs and the floor
  for (let r = 9; r <= 13; r++) {
    const cx = X(r) - 0.08 * U, cy = z(1.25);
    pool(world, cx + 250, cy + 300, 70, 95, '#FFB36B', 0.35, 'add', -0.5);
    pool(world, cx + 330, FLOOR - 6, 90, 18, '#FFB36B', 0.3);
  }
  // floor path lights along the aisle edge: red under the waiting passenger, dim elsewhere
  for (let k = -2; k < 18; k++) {
    const x = k * 0.4 * U * 0.5 + 10, y = FLOOR + 40;
    const red = x > 760 && x < 1080 && o.red > 0;
    flat(world, (g) => g.roundRect(x - 9, y - 4, 18, 8, 4), red ? mix('#C9B9A0', '#FFB0A0', o.red) : '#C9B9A0', red ? 0.5 + 0.5 * o.red : 0.5);
    if (red) pool(world, x, y, 46, 16, RED, 0.9 * o.red);
  }
  // ── the actors in the aisle (nearer than the seats) ──
  const H = 1.72 * U;
  const waiter = personSide(world, 900, FLOOR + 70, H * 1.02, PINK, 7, L, POSE.wait, -1);
  rollerBag(world, 820, FLOOR + 72, U * 1.02, '#6B2430', L);
  if (o.walkerX !== null) {
    personSide(world, o.walkerX, FLOOR + 74, H * 0.98, PINK, 52, L, POSE.walk(o.walkPhase), -1);
    rollerBag(world, o.walkerX + 95, FLOOR + 76, U, '#2A2D33', L);
  }
  const k = o.k;
  const lifter = personSide(world, X(11) + 10, FLOOR + 60, H, PINK, 21, L, {...POSE.lift(k), look: 0.12 * k,
    handNear: v(0.2 + 0.04 * k, -0.62 - 0.38 * k), handFar: v(0.24 + 0.04 * k, -0.62 - 0.37 * k)}, -1);
  heldBag(world, lifter.hand.x + 20, lifter.hand.y - 42, U, '#23355E', L, -0.04 * k);
  pool(world, lifter.hand.x, lifter.hand.y - 40, 140, 80, GOLD, 0.25 * o.glow);
  // gold light from the bin falling on the lifter's face and arms
  pool(world, X(11), binBot + 140, 240, 220, GOLD, 0.14);
  // ── foreground: the near row's headrests, out of focus ──
  const fg = new Container();
  for (const x of [-60, 320, 700, 1080]) {
    flat(fg, (g) => g.roundRect(x - 150, 1590, 300, 420, 70), lin(0, 1590, 0, 1900, [[0, '#26304E'], [1, '#0E1220']]));
    flat(fg, (g) => g.roundRect(x - 120, 1610, 240, 120, 40), '#7E776C');
  }
  fg.filters = [new BlurFilter({strength: 14, quality: 4})];
  world.addChild(fg);
}
