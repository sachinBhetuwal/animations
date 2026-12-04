// The jet bridge at sunset, seen from the side: a corrugated tube with a glass wall onto the apron,
// the aircraft door glowing at the left end, a line of passengers waiting on red floor lights,
// and a PRIORITY stanchion sign by the door (the airline's paid lane).
import {Container, Text} from 'pixi.js';
import {flat, LIGHT, lin, mix, part, pool, rng, v} from '../kit/gfx';
import {personSide, POSE, rollerBag, traits} from '../kit/person';

const GOLD = '#FFC93C', RED = '#FF4A3D';
const ZC = ['#F2639E', '#9C7CFF', '#35C2E0', '#5ED36A'];
export type BridgeOpts = {t: number; red: number; sign: number; runnerX: number | null; shuffle: number; cam: number; tube?: number; panX?: number};

export function bridgeScene(world: Container, w: number, h: number, o: BridgeOpts) {
  const U = 340, FLOOR = 1250, CEIL = FLOOR - 2.3 * U;
  const cam = new Container();
  world.addChild(cam);
  cam.pivot.set(540 + (o.panX ?? 0), 960); cam.position.set(540, 960); cam.scale.set(o.cam);
  const L = LIGHT(-1, 0.3, '#FFC890', 3);   // sunset through the glass, from the right
  // outside: sky, apron, a parked jet's tail far off
  flat(cam, (g) => g.rect(-300, -400, w + 600, FLOOR + 400), lin(0, CEIL, 0, FLOOR, [[0, '#4B3F78'], [0.45, '#D9728A'], [0.7, '#FFB36B'], [0.82, '#FFE0A0'], [1, '#6A4A66']]));
  pool(cam, 860, FLOOR - 0.75 * U, 260, 200, '#FFF1C8', 0.9);
  flat(cam, (g) => g.circle(860, FLOOR - 0.72 * U, 46), '#FFF8E6');
  flat(cam, (g) => g.rect(-300, FLOOR - 0.55 * U, w + 600, 0.55 * U), lin(0, FLOOR - 0.55 * U, 0, FLOOR, [[0, '#5A4560'], [1, '#2C2438']]));
  flat(cam, (g) => g.poly([180, FLOOR - 0.55 * U, 240, FLOOR - 1.45 * U, 300, FLOOR - 1.45 * U, 330, FLOOR - 0.55 * U]), '#3A2E48');
  flat(cam, (g) => g.rect(60, FLOOR - 0.75 * U, 520, 0.22 * U), '#3A2E48');
  // glass wall: mullions, a warm reflection band
  for (let x = -200; x < w + 300; x += 0.9 * U) flat(cam, (g) => g.rect(x, CEIL, 16, FLOOR - CEIL), '#2A2430');
  flat(cam, (g) => g.rect(-300, CEIL + 0.12 * U, w + 600, 10), '#2A2430');
  flat(cam, (g) => g.poly([-300, CEIL, w + 300, CEIL, w + 300, CEIL + 0.6 * U, -300, CEIL + 1.1 * U]), '#FFFFFF', 0.05);
  if (o.tube) {   // inside the jet bridge: accordion walls with small windows, warm strip lights
    const tb = new Container();
    flat(tb, (g) => g.rect(-300, CEIL, w + 600, FLOOR - CEIL), lin(0, CEIL, 0, FLOOR, [[0, '#3A3442'], [1, '#26222E']]));
    for (let x = -260; x < w + 300; x += 0.55 * U) {
      flat(tb, (g) => g.rect(x, CEIL, 0.1 * U, FLOOR - CEIL), '#4C4556');
      flat(tb, (g) => g.rect(x + 0.1 * U, CEIL, 6, FLOOR - CEIL), '#6A6276', 0.8);
    }
    for (let x = -200; x < w + 300; x += 1.65 * U) {
      flat(tb, (g) => g.roundRect(x, CEIL + 0.35 * U, 0.5 * U, 0.3 * U, 14), lin(0, CEIL + 0.55 * U, 0, CEIL + 0.97 * U, [[0, '#6E4A62'], [1, '#9A6A58']]));
      pool(tb, x + 0.35 * U, CEIL + 0.76 * U, 0.5 * U, 0.3 * U, '#FFB36B', 0.12);
    }
    tb.alpha = o.tube;
    cam.addChild(tb);
  }
  // ceiling and floor of the tube
  flat(cam, (g) => g.rect(-300, -400, w + 600, CEIL + 400), lin(0, 0, 0, CEIL, [[0, '#1C1A22'], [1, '#4A4250']]));
  for (let x = -260; x < w + 300; x += 110) flat(cam, (g) => g.rect(x, CEIL - 120, 50, 120), '#3A3440', 0.8);
  for (let x = -100; x < w + 300; x += 330) { flat(cam, (g) => g.roundRect(x, CEIL - 30, 140, 16, 8), '#FFE9C4'); pool(cam, x + 70, CEIL - 10, 160, 60, '#FFD8A0', 0.35); }
  flat(cam, (g) => g.rect(-300, FLOOR, w + 600, h - FLOOR + 400), lin(0, FLOOR, 0, h, [[0, '#3E3A4A'], [1, '#17151E']]));
  for (let x = -300; x < w + 300; x += 70) flat(cam, (g) => g.rect(x, FLOOR, 3, 60), '#2A2632');
  // the aircraft door at the left end, light pouring out
  flat(cam, (g) => g.rect(-300, CEIL - 200, 300, FLOOR - CEIL + 400), '#C9BCA6');
  flat(cam, (g) => g.roundRect(-110, FLOOR - 1.95 * U, 120, 1.95 * U, 30), lin(0, FLOOR - 2 * U, 0, FLOOR, [[0, '#FFF1D6'], [1, '#FFC27A']]));
  pool(cam, 0, FLOOR - U, 220, 420, '#FFD8A0', 0.5);
  // floor lights: red under the waiting line
  for (let x = 40; x < w + 300; x += 70) {
    const red = x > 260 && o.red > 0;
    flat(cam, (g) => g.roundRect(x - 9, FLOOR + 26, 18, 7, 3), red ? mix('#C9B9A0', '#FFB0A0', o.red) : '#C9B9A0', 0.6);
    if (red) pool(cam, x, FLOOR + 30, 40, 14, RED, 0.85 * o.red);
  }
  // the PRIORITY stanchion: post, belt, sign board (sign yellow on charcoal)
  const sx = 190;
  part(cam, (g) => g.roundRect(sx - 7, FLOOR - 1.0 * U, 14, 1.0 * U, 6), '#8A8F9A', L, [sx - 8, FLOOR - U, sx + 8, FLOOR]);
  flat(cam, (g) => g.ellipse(sx, FLOOR - 4, 40, 10), '#3A3E48');
  flat(cam, (g) => g.rect(sx, FLOOR - 0.86 * U, 260, 10), '#7A1E2A');
  const bw = 210, by = FLOOR - 1.0 * U - 110;
  part(cam, (g) => g.roundRect(sx - bw / 2, by, bw, 110, 10), '#2A2D33', LIGHT(0.4, 1, '#8A8F9A', 2), [sx - bw / 2, by, sx + bw / 2, by + 110]);
  const tx = new Text({text: 'PRIORITY', style: {fontFamily: 'Bahnschrift', fontSize: 40, fill: mix('#9A8A50', '#FFD23F', o.sign), fontWeight: 'bold', letterSpacing: 2}});
  tx.anchor.set(0.5); tx.position.set(sx, by + 55); cam.addChild(tx);
  if (o.sign > 0) pool(cam, sx, by + 55, 170, 70, GOLD, 0.5 * o.sign);
  // the line, facing the door
  // the line: sorted by zone colour at first, then people cut in and the colours scramble
  const n = 8;
  const zones = [0, 0, 1, 1, 2, 2, 3, 3];
  const mixed = [5, 0, 7, 2, 4, 1, 6, 3];              // slot each person ends up in
  const k = o.shuffle * o.shuffle * (3 - 2 * o.shuffle);
  const people = zones.map((z, i) => {
    const slot = i + (mixed[i] - i) * k;
    return {i, z, slot, x: 380 + slot * 0.75 * U, lift: Math.sin(k * Math.PI) * (i % 2 ? 1 : -1)};
  }).sort((a, b) => b.x - a.x);
  for (const p of people) {
    const seed = 100 + p.i * 13, H = 1.7 * U * (0.95 + ((p.i * 7) % 5) * 0.02);
    const sway = Math.sin(o.t * 1.3 + p.i) * 0.01;
    const moving = Math.abs(p.lift) > 0.15;
    rollerBag(cam, p.x + 0.27 * U, FLOOR + 12 + p.lift * 18, U, traits(seed).bag, L);
    personSide(cam, p.x, FLOOR + 10 + p.lift * 18, H, ZC[p.z], seed, L, moving ? POSE.walk(o.t * 1.6 + p.i) : {...POSE.wait, lean: -0.03 + sway}, -1);
  }
  if (o.runnerX !== null) {
    personSide(cam, o.runnerX, FLOOR + 40, 1.72 * U, '#F2639E', 909, L, POSE.walk(o.t * 1.6), -1);
    rollerBag(cam, o.runnerX + 0.3 * U, FLOOR + 42, U, '#B8BCC2', L);
  }
}
