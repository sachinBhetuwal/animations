// The whole Short: shots on the voice's word times (public/beats.json). Every shot draws a full
// layer; at a shot change the previous layer fades out on top of the new one.
import {Container} from 'pixi.js';
import {finish} from '../kit/finish';
import {aisleScene, ZROW, Actor} from '../stills/Aisle';
import {binScene} from '../stills/Bin';
import {bridgeScene} from './bridge';
import {raceView, Cab} from './race';
import {clamp, clockText, easeOut, lerp, Meth, REAL, simAt, smooth, tickAt} from './anim';
import {VCtx} from './PixiVideo';

const PINK = '#F2639E', ZC = ['#F2639E', '#9C7CFF', '#35C2E0', '#5ED36A'];
type Shot = {a: number; b: number; fade?: number; draw: (world: Container, t: number, c: VCtx) => void;
  look?: Parameters<typeof finish>[4]};
const INSIDE = {bloom: 0.8, threshold: 0.86, vignette: 0.8, grain: 0.05, warm: 0.04, cy: 0.42};
const HANGAR = {bloom: 0.8, threshold: 0.9, vignette: 0.7, grain: 0.05, warm: 0.03, cy: 0.5};

// ── shared pieces ──────────────────────────────────────────────────────────────────────
const RCX = {btf: 250, random: 830}, LANE = {btf: 505, random: 575};
const WIDE = {x: 540, y: 1000, s: 0.86};
const real = (t: number) => clamp((t - 9.6) / 5.2 * 284, 0, 414);          // race clock during the race
function cab(c: VCtx, m: Meth, cx: number, T: number, name: string, extra: Partial<Cab> = {}): Cab {
  const done = T >= REAL[m];
  return {meth: m, cx, state: simAt(c.D.sim, m, tickAt(c.D.sim, m, T)), clock: clockText(Math.min(T, REAL[m])), name, done, ...extra};
}
function twoCabins(c: VCtx, T: number, t: number, extra: {random?: Partial<Cab>} = {}): Cab[] {
  return [cab(c, 'btf', RCX.btf, T, 'BACK TO FRONT', {lane: LANE.btf, door: 1}),
    cab(c, 'random', RCX.random, T, 'RANDOM', {lane: LANE.random, door: -1, ...extra.random})];
}
const btfCam = (rows: number, s: number) => ({x: RCX.btf, y: 560 + (6.3 - rows) * 80, s});

// the random line, first shown sorted like back-to-front, then shuffled into its real order
function shuffled(c: VCtx, k: number) {
  const b0 = c.D.sim.btf.ticks[0], r0 = c.D.sim.random.ticks[0];
  const qk: Record<string, number> = {}, sway: Record<string, number> = {};
  for (const id in r0) {
    qk[id] = lerp(b0[id][4], r0[id][4], k * k * (3 - 2 * k));
    sway[id] = Math.sin(k * Math.PI) * ((+id % 2) ? 1 : -1) * 34;
  }
  return {qk, sway};
}

function aisleActors(t: number, z0: number): Actor[] {
  // 0-1.2 s the bag goes up and in; 1.2-2.2 she steps into her row and sits; from "back rows go first"
  // the line flows aft; a new passenger walks in past the camera; by "anybody" the aisle is moving freely
  const k = 0.3 + 0.7 * smooth(0, 1.1, t);
  const into = smooth(1.2, 1.8, t), sit = smooth(1.8, 2.3, t);
  const go = smooth(2.0, 2.6, t);
  const wz = ZROW(4) + 0.1 + Math.max(0, t - 2.1) * 1.25;
  const fz = ZROW(8) - 0.6 + t * 0.9;
  const nz = lerp(ZROW(1) - 0.55, ZROW(2) + 0.3, easeOut(0, 2.2, t)) + Math.max(0, t - 2.6) * 1.2;
  const out: Actor[] = [
    {z: fz, X: 0, kind: 'walk', seed: 77, shirt: PINK, step: Math.sin(t * 7)},
    {z: ZROW(4) + 0.1 + 0 * go, X: 0.02, kind: go > 0 ? 'walk' : 'wait', seed: 7, shirt: PINK, roller: '#6B2430', step: go > 0 ? Math.sin(t * 7) : 0},
    {z: nz, X: 0.06, kind: 'walk', seed: 44, shirt: PINK, step: Math.sin(t * 7 + 1)},
  ];
  out[1].z = wz;
  if (t < 1.2) out.push({z: ZROW(3) - 0.4, X: -0.62, kind: 'lift', seed: 21, shirt: PINK, k, bag: '#23355E'});
  else out.push({z: ZROW(3) - 0.4, X: -0.62 - 0.55 * into, Y: -0.55 * sit, kind: 'wait', seed: 21, shirt: PINK} as any);
  return out;
}
const pinkBack: Record<string, [number, string]> = {};
for (const r of [10, 11, 12]) for (let i = 0; i < 6; i++) if ((r * 7 + i * 3) % 5 !== 0) pinkBack[`${r}-${i}`] = [r * 6 + i, PINK];

function frame0(world: Container, t: number, push: number) {
  const inner = new Container();
  world.addChild(inner);
  inner.pivot.set(540, 780); inner.position.set(540, 780); inner.scale.set(push);
  aisleScene(inner, 1080, 1920, {seated: pinkBack, open: [[-1, 3]], red: t < 2.0 ? [ZROW(2), ZROW(5) + 0.2] : null, plaque: 3, actors: aisleActors(t, 0)});
}

// ── the shots ──────────────────────────────────────────────────────────────────────────
const SHOTS: Shot[] = [
  // B01.1 frame 0: inside the back-to-front cabin; the camera creeps forward
  {a: 0, b: 4.85, look: INSIDE, draw: (w, t) => frame0(w, t, 1 + 0.12 * smooth(0, 4.8, t))},
  // B01.2 "But…": up and out to the hangar; "random order": the right-hand line shuffles
  {a: 4.85, b: 9.14, fade: 0.45, look: HANGAR, draw: (w, t, c) => {
    const {qk, sway} = shuffled(c, smooth(6.45, 7.25, t));
    raceView(w, c.D.stills, {PX: 80, RYF: 560, t, cabins: twoCabins(c, 0, t, {random: {qk, sway}}),
      cam: {x: 540, y: lerp(960, WIDE.y, easeOut(4.85, 6.0, t)), s: lerp(1.25, WIDE.s, easeOut(4.85, 6.0, t))}});
  }},
  // B02.1 the race runs; random's clock stops at 4:44 on "finished", back-to-front's at 6:54
  {a: 9.14, b: 17.6, fade: 0, look: HANGAR, draw: (w, t, c) => {
    raceView(w, c.D.stills, {PX: 80, RYF: 560, t, cabins: twoCabins(c, real(t), t), cam: WIDE});
  }},
  // B03.1 "one aisle": dive into the back-to-front cabin, aisle packed
  {a: 17.6, b: 20.0, fade: 0.3, look: HANGAR, draw: (w, t, c) => {
    const T = 70 + (t - 17.6) * 6;
    const e = easeOut(17.6, 19.4, t), s = lerp(WIDE.s, 2.3, e);
    raceView(w, c.D.stills, {PX: 80, RYF: 560, t, cabins: [cab(c, 'btf', RCX.btf, T, 'BACK TO FRONT', {lane: LANE.btf, door: 1})],
      cam: {x: lerp(540, RCX.btf, e), y: lerp(WIDE.y, 560 + 9.6 * 80, e), s}});
  }},
  // B03.1 "someone stops to lift a bag… everyone behind them has to wait": the side view
  {a: 20.0, b: 23.02, fade: 0.25, look: INSIDE, draw: (w, t) => {
    const wx = lerp(1300, 1120, easeOut(20.2, 21.9, t));
    const pan = new Container(); pan.pivot.set(0, 1390); pan.position.set(-90, 1390); pan.scale.set(1.09); w.addChild(pan);
    binScene(pan, 1080, 1920, {k: smooth(20.3, 21.4, t), red: smooth(21.45, 21.9, t), walkerX: wx,
      walkPhase: t < 21.9 ? t * 1.6 : 21.9 * 1.6, glow: smooth(20.0, 20.6, t)});
  }},
  // B03.2 back-to-front from above: the pink group piles into the back rows; one bag at a time
  {a: 23.02, b: 30.25, fade: 0.3, look: HANGAR, draw: (w, t, c) => {
    const T = 15 + (t - 23.02) * 11;
    const cam = btfCam(lerp(-3.0, -3.5, smooth(23.0, 30.2, t)), lerp(2.1, 2.5, smooth(28.2, 29.6, t)));
    raceView(w, c.D.stills, {PX: 80, RYF: 560, t, cabins: [cab(c, 'btf', RCX.btf, T, 'BACK TO FRONT', {lane: LANE.btf, door: 1})], cam});
  }},
  // B03.3 "…while the rest of the plane sits empty": pan forward over the empty rows
  {a: 30.25, b: 34.45, fade: 0, look: HANGAR, draw: (w, t, c) => {
    const T = 15 + (t - 23.02) * 11;
    const cam = btfCam(lerp(-3.5, 3.0, smooth(32.6, 34.2, t)), lerp(2.5, 2.1, smooth(30.3, 32.6, t)));
    raceView(w, c.D.stills, {PX: 80, RYF: 560, t, cabins: [cab(c, 'btf', RCX.btf, T, 'BACK TO FRONT', {lane: LANE.btf, door: 1})], cam});
  }},
  // B04.1 random from above: people all over the plane; bags up at the back and the front at once
  {a: 34.45, b: 40.4, fade: 0.35, look: HANGAR, draw: (w, t, c) => {
    const T = 40 + (t - 34.45) * 10;
    const y = 560 + 5.4 * 80 + lerp(0, 4.0 * 80, smooth(37.7, 38.4, t)) - lerp(0, 8.8 * 80, smooth(39.4, 40.1, t));
    raceView(w, c.D.stills, {PX: 80, RYF: 560, t, cabins: [cab(c, 'random', RCX.random, T, 'RANDOM', {lane: LANE.random, door: -1})],
      cam: {x: RCX.random, y, s: lerp(1.6, 2.0, smooth(37.5, 38.3, t))}});
  }},
  // B04.2 inside the random cabin: three bags go up at once, the line keeps moving
  {a: 40.4, b: 43.76, fade: 0.3, look: INSIDE, draw: (w, t) => {
    const seated: Record<string, [number, string]> = {};
    for (let r = 1; r <= 12; r++) for (let i = 0; i < 6; i++) if ((r * 5 + i * 7) % 4 === 0) seated[`${r}-${i}`] = [r * 6 + i + 3, ZC[(r * 3 + i) % 4]];
    const kk = (a: number) => 0.2 + 0.8 * smooth(a, a + 0.9, t);
    const wz = lerp(ZROW(1) - 0.2, ZROW(3) + 0.3, clamp((t - 41.6) / 2.1));
    aisleScene(w, 1080, 1920, {seated, open: [[-1, 2], [1, 5], [-1, 8]], red: null, actors: [
      {z: ZROW(8) - 0.4, X: -0.62, kind: 'lift', seed: 31, shirt: ZC[1], k: kk(40.9), bag: '#6B2430'},
      {z: ZROW(5) - 0.4, X: 0.68, kind: 'lift', seed: 58, shirt: ZC[3], k: kk(41.2), bag: '#4D5A3A'},
      {z: ZROW(2) - 0.4, X: -0.62, kind: 'lift', seed: 12, shirt: ZC[2], k: kk(41.5), bag: '#23355E'},
      {z: wz, X: 0.04, kind: 'walk', seed: 64, shirt: ZC[0], step: Math.sin(t * 7), roller: '#3B3F4A'},
    ]});
  }},
  // B05.1 a third cabin: WINDOWS FIRST; its first group's seats light up on "window seats", "one side", "every second row"
  {a: 43.76, b: 48.21, fade: 0.35, look: HANGAR, draw: (w, t, c) => {
    const g1 = new Set<string>();
    const sel = t < 46.4 ? (r: number, s: string) => s === 'A' || s === 'F' : t < 47.1 ? (r: number, s: string) => s === 'F' : (r: number, s: string) => s === 'F' && r % 2 === 0;
    for (let r = 1; r <= 12; r++) for (const s of 'ABCDEF') if (sel(r, s)) g1.add(`${r}${s}`);
    raceView(w, c.D.stills, {PX: 80, RYF: 560, t, cabins: [cab(c, 'steffen', 540, 0, 'WINDOWS FIRST', {door: 1,
      glowSeats: t > 45.4 ? g1 : new Set(), glow: 0.5 + 0.4 * smooth(45.4, 45.9, t)})],
      cam: {x: 540, y: 690, s: lerp(1.25, 1.55, smooth(43.8, 47.5, t))}});
  }},
  // B05.2 it runs: whole groups stow together (many gold lights at once)
  {a: 48.21, b: 54.43, fade: 0, look: HANGAR, draw: (w, t, c) => {
    const T = clamp((t - 48.3) / 5.9) * 216;
    const cb = cab(c, 'steffen', 540, T, 'WINDOWS FIRST', {door: 1});
    if (t > 50.65 && t < 52.1) {     // "…puts their bags up together": every row in the aisle stows at once, gold
      const last = c.D.sim.steffen.ticks[c.D.sim.steffen.ticks.length - 1];
      for (const id in cb.state) {
        const p = cb.state[id];
        if (p[2] === 'walk' || p[2] === 'jam') cb.state[id] = [p[0], p[1], 'stow', Math.sign(last[id][0]) || 1, 0.5];
      }
    }
    raceView(w, c.D.stills, {PX: 80, RYF: 560, t, cabins: [cb],
      cam: {x: 540, y: 690, s: lerp(1.55, 1.3, smooth(48.2, 54.4, t))}});
  }},
  // B05.3 the three results side by side; "twice as fast": windows-first's sign stands out
  {a: 54.43, b: 58.35, fade: 0.4, look: HANGAR, draw: (w, t, c) => {
    const dim = smooth(55.9, 56.5, t);
    const cabs = ([['btf', 175, 'BACK TO FRONT'], ['random', 470, 'RANDOM'], ['steffen', 765, 'WINDOWS FIRST']] as [Meth, number, string][])
      .map(([m, x, n]) => cab(c, m, x, REAL[m], n, {door: 1, signDim: m === 'steffen' ? 0 : dim}));
    raceView(w, c.D.stills, {PX: 58, RYF: 640, t, cabins: cabs, signW: 280, signY: 300,
      cam: {x: 540, y: 960, s: lerp(1.08, 1.0, smooth(54.4, 56, t))}});
  }},
  // B06.1 the jet bridge: real people out of order; the paid PRIORITY lane walks past
  {a: 58.35, b: 65.36, fade: 0.4, look: INSIDE, draw: (w, t) => {
    bridgeScene(w, 1080, 1920, {t, red: 0, shuffle: smooth(60.6, 62.4, t), sign: smooth(62.9, 63.4, t),
      runnerX: t > 63.3 ? lerp(1300, -150, clamp((t - 63.3) / 2.1)) : null, cam: lerp(1.0, 1.05, smooth(58.3, 65.3, t))});
  }},
  // B06.2 stuck in the jet bridge… "It's the order." back into frame 0 (the loop)
  {a: 65.36, b: 68.85, fade: 0, look: INSIDE, draw: (w, t) => {
    bridgeScene(w, 1080, 1920, {t, red: smooth(65.9, 66.4, t) * (0.75 + 0.25 * Math.sin(t * 5)), shuffle: 1, sign: 1, runnerX: null,
      tube: smooth(65.4, 66.0, t), panX: lerp(0, 120, smooth(65.4, 69, t)), cam: lerp(1.05, 1.2, smooth(65.4, 69.0, t))});
  }},
  {a: 68.85, b: 70.1, fade: 0.6, look: INSIDE, draw: (w) => frame0(w, 0, 1.0)},
];

export function full(stage: Container, c: VCtx) {
  const t = c.t;
  const i = Math.max(0, SHOTS.findIndex((s) => t >= s.a && t < s.b));
  const layer = (s: Shot, alpha: number) => {
    const L = new Container(), world = new Container();
    s.draw(world, t, c);
    finish(L, world, c.w, c.h, s.look);
    L.alpha = alpha;
    stage.addChild(L);
  };
  const cur = SHOTS[i];
  layer(cur, 1);
  const f = cur.fade ?? 0.3;
  if (i > 0 && f > 0 && t - cur.a < f) layer(SHOTS[i - 1], 1 - smooth(0, 1, (t - cur.a) / f));
}
