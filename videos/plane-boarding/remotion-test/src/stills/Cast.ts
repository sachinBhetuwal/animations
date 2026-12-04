// The cast sheet: every view of the rig at hero size, to judge the people before the scenes.
import {Container, Graphics} from 'pixi.js';
import {LIGHT, lin, pool, v} from '../kit/gfx';
import {heldBag, personBack, personSeated, personSide, personTop, POSE, rollerBag} from '../kit/person';
import {finish} from '../kit/finish';
import {Ctx} from '../kit/PixiStill';

const Z = ['#F2639E', '#9C7CFF', '#35C2E0', '#5ED36A'];
export function cast(stage: Container, {w, h}: Ctx) {
  const world = new Container();
  const bg = new Graphics().rect(0, 0, w, h).fill(lin(0, 0, 0, h, [[0, '#E9DCC8'], [1, '#B9A88E']]));
  world.addChild(bg);
  pool(world, w * 0.2, h * 0.3, 700, 700, '#FFB36B', 0.35);
  const L = LIGHT(1, 0.35, '#FFD9A0', 3.5);
  // row 1: side views (stand, wait, walk, lift)
  const H1 = 520;
  personSide(world, 150, 640, H1, Z[0], 3, L, POSE.wait, 1);
  personSide(world, 400, 640, H1, Z[1], 8, L, POSE.walk(0.2), 1);
  const lifter = personSide(world, 680, 640, H1, Z[2], 21, L, POSE.lift(1), -1);
  heldBag(world, lifter.hand.x - 40, lifter.hand.y - 30, H1 / 1.75, '#23355E', L, 0.08);
  personSide(world, 930, 640, H1, Z[3], 12, L, POSE.stand, -1);
  rollerBag(world, 1010, 640, H1 / 1.75, '#6B2430', L);
  // row 2: back views
  const H2 = 480;
  personBack(world, 150, 1230, H2, Z[0], 5, L, {});
  personBack(world, 400, 1230, H2, Z[1], 17, L, {step: 1});
  const lb = personBack(world, 660, 1230, H2, Z[2], 30, L, {lift: 1});
  heldBag(world, (lb.hands[0].x + lb.hands[1].x) / 2, lb.hands[0].y - 40, H2 / 1.75, '#2A2D33', L);
  personBack(world, 920, 1230, H2, Z[3], 44, L, {});
  // row 3: seated (behind a seat-back strip) and from above
  for (let k = 0; k < 3; k++) personSeated(world, 140 + k * 200, 1640, 480, Z[k], 50 + k, L);
  world.addChild(new Graphics().roundRect(40, 1660, 620, 200, 30).fill(lin(0, 1660, 0, 1860, [[0, '#4C6190'], [1, '#26314C']])));
  for (let k = 0; k < 6; k++) personTop(world, 760 + (k % 2) * 150, 1480 + Math.floor(k / 2) * 150, 160, Z[k % 4], 60 + k, L, Math.PI / 2, k === 4 ? 'stow' : 'walk', k);
  finish(stage, world, w, h, {bloom: 0.4, threshold: 0.85, grain: 0.04, vignette: 0.4});
}
