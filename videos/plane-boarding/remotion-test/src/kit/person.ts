// Cut-out passengers for the lit-flat look. One rig, four views: side (profile), back, seated
// front, top (from above, for the race). Each body part is a lit part (gradient across the key
// light + rim crescent on the lit edge). Limbs are two-bone IK chains to foot and hand targets,
// so poses are just targets: stand, walk, wait, lift.
// Units: feet at (fx, fy) on screen, H = standing height in px; pose targets are in H units,
// x forward (the way the person faces), y up negative.
import {Container, Graphics} from 'pixi.js';
import {PATH, add, flat, ik, Light, limb, limb2, mix, mul, part, PathFn, pick, pool, rng, shade, V, v} from './gfx';

export const SKIN = ['#F1C7A5', '#D9A27C', '#B97E58', '#8A5A3C', '#5E3D2A', '#E8B896'];
export const HAIR = ['#2A1E17', '#141212', '#5A3A22', '#B8925A', '#8B8682', '#3B2418'];
export const LEGS = ['#2E3A55', '#3A3A40', '#6D6252', '#1F2430', '#4B5A6E', '#57483C'];
export const BAGS = ['#2A2D33', '#23355E', '#6B2430', '#4D5A3A', '#B8BCC2', '#8A5A2E', '#3B3F4A'];
const STYLES = ['short', 'long', 'bun', 'curly', 'short', 'long', 'bald', 'crop', 'pony'] as const;
export type Style = typeof STYLES[number];

export type Traits = {skin: string; hair: string; legs: string; bag: string; style: Style; shoe: string; build: number; tall: number};
export const traits = (seed: number): Traits => {
  const r = rng(seed * 7 + 3);
  r(); r();
  return {skin: pick(r, SKIN), hair: pick(r, HAIR), legs: pick(r, LEGS), bag: pick(r, BAGS), style: pick(r, [...STYLES]),
    shoe: pick(r, ['#1C1C22', '#ECE7DD', '#5A3A26', '#1C1C22']), build: 0.92 + r() * 0.18, tall: 0.94 + r() * 0.1};
};

export type SidePose = {
  footBack: V; footFront: V;          // ankle targets
  handNear: V; handFar: V;            // wrist targets
  lean?: number;                      // torso lean (radians, + = forward)
  look?: number;                      // head turn up (+) / down (-) (radians)
  elbowNear?: number; elbowFar?: number;  // bend direction +1 (elbow back/down) / -1
  knee?: number;                      // +1 knees forward (standing), -1 knees up (sitting)
};
export const POSE = {
  stand: {footBack: v(-0.035, 0), footFront: v(0.035, 0), handNear: v(0.0, -0.45), handFar: v(0.03, -0.46)} as SidePose,
  wait: {footBack: v(-0.04, 0), footFront: v(0.03, 0), handNear: v(-0.02, -0.47), handFar: v(0.06, -0.5), lean: -0.03} as SidePose,
  walk: (k: number): SidePose => {
    const s = Math.sin(k * Math.PI * 2);
    return {footBack: v(-0.13 * s, -0.02 * Math.max(0, -s)), footFront: v(0.13 * s, -0.02 * Math.max(0, s)),
      handNear: v(-0.09 * s, -0.46), handFar: v(0.09 * s, -0.46), lean: 0.05};
  },
  sit: {footBack: v(0.33, 0.25), footFront: v(0.38, 0.25), handNear: v(0.2, -0.54), handFar: v(0.24, -0.55), lean: -0.16,
    elbowNear: 1, elbowFar: 1, knee: 1} as SidePose,
  lift: (k: number): SidePose => ({footBack: v(-0.06, 0), footFront: v(0.06, 0),
    handNear: v(0.08 + 0.03 * k, -0.86 - 0.2 * k), handFar: v(0.12 + 0.03 * k, -0.86 - 0.19 * k), lean: -0.06 * k, look: 0.25 * k,
    elbowNear: -1, elbowFar: -1}),
};

const EYE = '#1A1410';

// ── hair, side view (local unit coords, facing +x, head centre at hc) ──────────────────────
function hairSide(style: Style, hc: V, r: number): ((g: Graphics) => Graphics) | null {
  const P = (x: number, y: number) => v(hc.x + x * r, hc.y + y * r);
  if (style === 'bald') return (g) => {
    const a = P(-0.95, -0.15), b = P(-0.5, 0.75), c = P(0.05, 0.25);
    return g.moveTo(a.x, a.y).quadraticCurveTo(P(-1.08, 0.4).x, P(-1.08, 0.4).y, b.x, b.y)
      .quadraticCurveTo(P(-0.35, 0.35).x, P(-0.35, 0.35).y, c.x, c.y).quadraticCurveTo(P(-0.5, 0.0).x, P(-0.5, 0.0).y, a.x, a.y).closePath();
  };
  // the cap: hairline at the forehead, over the crown, down the back to the nape, back over the ear
  const front = style === 'crop' ? P(0.55, -0.72) : P(0.72, -0.55);
  const fringe = style === 'long' || style === 'pony' ? P(0.88, -0.25) : style === 'curly' ? P(0.85, -0.35) : P(0.8, -0.5);
  const lift = style === 'curly' ? 1.22 : style === 'crop' ? 1.04 : 1.1;
  return (g) => {
    const top = P(0.1, -lift), back = P(-1.06, -0.2), nape = style === 'long' ? P(-0.9, 2.3) : P(-0.72, 0.62);
    const ear = P(-0.05, 0.05);
    g.moveTo(fringe.x, fringe.y);
    g.bezierCurveTo(P(0.95, -0.95).x, P(0.95, -0.95).y, P(0.55, -lift - 0.05).x, P(0.55, -lift - 0.05).y, top.x, top.y);
    g.bezierCurveTo(P(-0.6, -lift - 0.05).x, P(-0.6, -lift - 0.05).y, P(-1.1, -0.75).x, P(-1.1, -0.75).y, back.x, back.y);
    if (style === 'long') {
      g.bezierCurveTo(P(-1.15, 0.6).x, P(-1.15, 0.6).y, P(-1.25, 1.6).x, P(-1.25, 1.6).y, nape.x, nape.y);
      g.bezierCurveTo(P(-0.55, 1.9).x, P(-0.55, 1.9).y, P(-0.5, 0.9).x, P(-0.5, 0.9).y, P(-0.35, 0.45).x, P(-0.35, 0.45).y);
    } else {
      g.bezierCurveTo(P(-1.02, 0.2).x, P(-1.02, 0.2).y, P(-0.9, 0.5).x, P(-0.9, 0.5).y, nape.x, nape.y);
      g.quadraticCurveTo(P(-0.45, 0.45).x, P(-0.45, 0.45).y, P(-0.3, 0.2).x, P(-0.3, 0.2).y);
    }
    g.quadraticCurveTo(P(-0.25, -0.2).x, P(-0.25, -0.2).y, ear.x, P(0, -0.3).y);   // over the ear
    g.quadraticCurveTo(P(0.35, -0.45).x, P(0.35, -0.45).y, front.x, front.y);
    g.quadraticCurveTo(P(0.8, -0.45).x, P(0.8, -0.45).y, fringe.x, fringe.y);
    g.closePath();
    if (style === 'bun') g.circle(P(-0.75, -0.95).x, P(-0.75, -0.95).y, r * 0.42);
    if (style === 'pony') {
      const a = P(-0.95, -0.35);
      g.moveTo(a.x, a.y).bezierCurveTo(P(-1.9, -0.2).x, P(-1.9, -0.2).y, P(-1.7, 1.2).x, P(-1.7, 1.2).y, P(-1.3, 1.5).x, P(-1.3, 1.5).y)
        .bezierCurveTo(P(-1.35, 0.9).x, P(-1.35, 0.9).y, P(-1.2, 0.2).x, P(-1.2, 0.2).y, P(-0.85, 0.0).x, P(-0.85, 0.0).y).closePath();
    }
    if (style === 'curly' && !PATH.rimPass) for (let k = 0; k < 7; k++) {
      const a = -2.6 + k * 0.42;
      const c = P(Math.cos(a) * 1.02, Math.sin(a) * 1.05 - 0.05);
      g.circle(c.x, c.y, r * 0.3);
    }
    return g;
  };
}

// ── bags ───────────────────────────────────────────────────────────────────────────────
/** A roller carry-on seen from the side or back, standing on (x, fy); u = px per metre. */
export function rollerBag(parent: Container, x: number, fy: number, u: number, color: string, L: Light, handle = true) {
  const w = 0.24 * u, h = 0.36 * u, x0 = x - w / 2, y0 = fy - 0.025 * u - h;
  pool(parent, x + 0.02 * u, fy, w * 0.75, 0.035 * u, '#0B0D18', 0.55, 'multiply');
  if (handle) {
    flat(parent, (g) => g.roundRect(x0 + 0.08 * w, y0 - 0.2 * u, 0.012 * u, 0.2 * u, 2).roundRect(x0 + 0.24 * w, y0 - 0.2 * u, 0.012 * u, 0.2 * u, 2), '#4A4E58');
    part(parent, (g) => g.roundRect(x0 + 0.04 * w, y0 - 0.22 * u, 0.26 * w, 0.03 * u, 0.012 * u), '#2A2C33', L, [x0, y0 - 0.22 * u, x0 + 0.3 * w, y0 - 0.19 * u], {rim: 0.5});
  }
  flat(parent, (g) => g.circle(x0 + 0.16 * w, fy - 0.022 * u, 0.022 * u).circle(x0 + 0.84 * w, fy - 0.022 * u, 0.022 * u), '#15161B');
  part(parent, (g) => g.roundRect(x0, y0, w, h, 0.035 * u), color, L, [x0, y0, x0 + w, y0 + h], {rim: 1.2});
  flat(parent, (g) => g.roundRect(x0 + 0.13 * w, y0 + 0.12 * h, 0.74 * w, 0.76 * h, 0.02 * u).stroke({width: 0.006 * u, color: shade(color, 0.6)}), '#0000', 0);
  flat(parent, (g) => g.moveTo(x0 + 0.13 * w, y0 + 0.5 * h).lineTo(x0 + 0.87 * w, y0 + 0.5 * h).stroke({width: 0.008 * u, color: shade(color, 0.55)}), '#0000', 0);
}

/** A hard-shell carry-on held flat (lifted), centre (x, y), u px per metre, side view. */
export function heldBag(parent: Container, x: number, y: number, u: number, color: string, L: Light, tilt = 0) {
  const c = new Container();
  c.position.set(x, y);
  c.rotation = tilt;
  const w = 0.42 * u, h = 0.24 * u;
  part(c, (g) => g.roundRect(-w / 2, -h / 2, w, h, 0.04 * u), color, L, [-w / 2, -h / 2, w / 2, h / 2], {rim: 1.4});
  flat(c, (g) => g.roundRect(-w / 2 + 0.03 * u, -h / 2 + 0.03 * u, w - 0.06 * u, h - 0.06 * u, 0.02 * u)
    .stroke({width: 0.006 * u, color: shade(color, 0.62)}), '#0000', 0);
  flat(c, (g) => g.roundRect(-0.06 * u, -h / 2 - 0.018 * u, 0.12 * u, 0.022 * u, 0.008 * u), '#2A2C33');
  parent.addChild(c);
  return c;
}

// ── side view ──────────────────────────────────────────────────────────────────────────
export function personSide(parent: Container, fx: number, fy: number, H: number, shirt: string, seed: number, L: Light,
  pose: SidePose, facing = 1, opts: {shadow?: boolean} = {}) {
  const t = traits(seed);
  H *= t.tall;
  const f = facing, b = t.build;
  const root = new Container();
  parent.addChild(root);
  const hip = v(0, -0.5);
  const lean = pose.lean ?? 0;
  // local (x forward, y up-negative) -> screen, with the upper body rotated about the hip by lean
  const S = (p: V, upper = false): V => {
    let q = p;
    if (upper) {
      const dx = p.x - hip.x, dy = p.y - hip.y, c = Math.cos(lean), s = Math.sin(lean);
      q = v(hip.x + dx * c - dy * s, hip.y + dx * s + dy * c);
    }
    return v(fx + f * q.x * H, fy + q.y * H);
  };
  const bb = (pts: V[], pad = 0.06 * H): [number, number, number, number] => {
    const xs = pts.map((p) => p.x), ys = pts.map((p) => p.y);
    return [Math.min(...xs) - pad, Math.min(...ys) - pad, Math.max(...xs) + pad, Math.max(...ys) + pad];
  };
  if (opts.shadow !== false) pool(root, fx, fy, 0.2 * H, 0.03 * H, '#0A0C16', 0.7, 'multiply');

  const shoulder = S(v(-0.005, -0.785), true);
  const legLen = [0.237 * H, 0.235 * H];
  const armLen = [0.165 * H, 0.155 * H];
  const hipS = S(hip);
  const farShade = (c: string) => shade(c, 0.78);

  const leg = (foot: V, far: boolean) => {
    const ank = S(foot);
    const {joint: knee, end} = ik(add(hipS, v(f * (far ? -0.008 : 0.008) * H, 0)), v(ank.x, ank.y - 0.035 * H), legLen[0], legLen[1], -f * (pose.knee ?? 1));
    const col = far ? farShade(t.legs) : t.legs;
    part(root, limb2(add(hipS, v(0, 0)), knee, end, 0.088 * H * b, 0.062 * H, 0.05 * H), col, L, bb([hipS, knee, end]), {rim: far ? 0.4 : 1});
    // shoe: heel at the ankle, toe forward
    const toe = v(end.x + f * 0.075 * H, ank.y - 0.012 * H);
    const sh: PathFn = (g) => g.moveTo(end.x - f * 0.028 * H, end.y - 0.005 * H)
      .lineTo(end.x - f * 0.03 * H, ank.y).lineTo(toe.x + f * 0.01 * H, ank.y)
      .quadraticCurveTo(toe.x + f * 0.018 * H, ank.y - 0.03 * H, end.x + f * 0.02 * H, end.y - 0.01 * H).closePath();
    part(root, sh, far ? farShade(t.shoe) : t.shoe, L, bb([end, toe], 0.03 * H), {rim: 0.5});
    flat(root, (g) => g.rect(Math.min(end.x - f * 0.03 * H, toe.x + f * 0.01 * H), ank.y - 0.008 * H, Math.abs(toe.x - end.x) + 0.04 * H, 0.008 * H), shade(t.shoe, 0.5));
  };
  const arm = (hand: V, far: boolean, bend: number) => {
    const sh = add(shoulder, v(f * (far ? 0.01 : -0.005) * H, 0));
    const tgt = S(hand);
    const {joint: el, end} = ik(sh, tgt, armLen[0], armLen[1], bend * f);
    const skin = far ? farShade(t.skin) : t.skin, cloth = far ? farShade(shirt) : shirt;
    part(root, limb2(sh, el, end, 0.06 * H, 0.046 * H, 0.038 * H), skin, L, bb([sh, el, end]), {rim: far ? 0.4 : 1});
    // sleeve over the upper arm
    const sl = v(sh.x + (el.x - sh.x) * 0.62, sh.y + (el.y - sh.y) * 0.62);
    part(root, limb(sh, sl, 0.074 * H, 0.062 * H), cloth, L, bb([sh, sl]), {rim: far ? 0.4 : 1});
    // hand
    const dir = v(end.x - el.x, end.y - el.y), n = Math.hypot(dir.x, dir.y) || 1;
    const hc = v(end.x + (dir.x / n) * 0.022 * H, end.y + (dir.y / n) * 0.022 * H);
    part(root, (g) => g.ellipse(hc.x, hc.y, 0.026 * H, 0.03 * H), skin, L, bb([hc], 0.04 * H), {rim: far ? 0.3 : 0.8});
    return {el, end: hc};
  };

  // far side first
  arm(pose.handFar, true, pose.elbowFar ?? 1);
  leg(pose.footBack, true);
  // pelvis + torso (shirt), drawn in the torso's leaned frame
  const T = (x: number, y: number) => S(v(x * b, y), true);
  part(root, (g) => {
    const a = S(v(-0.075 * b, -0.555)), c = S(v(0.075 * b, -0.555)), d = S(v(0.07 * b, -0.47)), e = S(v(-0.07 * b, -0.47));
    return g.moveTo(a.x, a.y).lineTo(c.x, c.y).quadraticCurveTo(S(v(0.09 * b, -0.5)).x, S(v(0.09 * b, -0.5)).y, d.x, d.y)
      .lineTo(e.x, e.y).quadraticCurveTo(S(v(-0.09 * b, -0.5)).x, S(v(-0.09 * b, -0.5)).y, a.x, a.y).closePath();
  }, t.legs, L, bb([S(v(-0.08, -0.56)), S(v(0.08, -0.46))]));
  leg(pose.footFront, false);
  const torso: PathFn = (g) => {
    const p = [T(-0.07, -0.53), T(-0.08, -0.66), T(-0.075, -0.77), T(-0.04, -0.815), T(0.03, -0.81), T(0.07, -0.76),
      T(0.08, -0.66), T(0.075, -0.56), T(0.07, -0.525)];
    g.moveTo(p[0].x, p[0].y);
    g.bezierCurveTo(p[1].x, p[1].y, p[2].x, p[2].y, p[3].x, p[3].y);
    g.quadraticCurveTo(T(0.0, -0.835).x, T(0.0, -0.835).y, p[4].x, p[4].y);
    g.bezierCurveTo(p[5].x, p[5].y, p[6].x, p[6].y, p[7].x, p[7].y);
    g.quadraticCurveTo(p[8].x, p[8].y, T(0.0, -0.515).x, T(0.0, -0.515).y);
    g.closePath();
    return g;
  };
  part(root, torso, shirt, L, bb([T(-0.09, -0.84), T(0.09, -0.5)]), {rim: 1.3});
  // a soft fold where the arm meets the body
  flat(root, (g) => g.moveTo(T(-0.01, -0.73).x, T(-0.01, -0.73).y).quadraticCurveTo(T(0.02, -0.64).x, T(0.02, -0.64).y,
    T(0.0, -0.57).x, T(0.0, -0.57).y).stroke({width: 0.006 * H, color: shade(shirt, 0.7), alpha: 0.6}), '#0000', 0);
  // neck + head
  const look = pose.look ?? 0;
  const neck0 = T(0.005, -0.8), neck1 = T(0.012, -0.85);
  part(root, limb(neck0, neck1, 0.05 * H, 0.046 * H), shade(t.skin, 0.88), L, bb([neck0, neck1]), {rim: 0.6});
  const hr = 0.066 * H;
  const head = new Container();
  const hc = T(0.018, -0.905);
  head.position.set(hc.x, hc.y);
  head.rotation = -f * look;
  root.addChild(head);
  const F = (x: number, y: number) => v(f * x * hr, y * hr);
  part(head, (g) => {
    // skull + face in one silhouette: crown, brow, nose, lips, chin, jaw, nape
    const pts = [F(-0.98, 0.1), F(-0.85, -0.6), F(-0.2, -1.05), F(0.55, -0.92), F(0.92, -0.4), F(0.97, -0.05),
      F(1.18, 0.18), F(0.98, 0.3), F(1.0, 0.5), F(0.92, 0.62), F(0.85, 0.82), F(0.45, 1.0), F(0.0, 0.85), F(-0.55, 0.62)];
    g.moveTo(pts[0].x, pts[0].y);
    g.bezierCurveTo(pts[1].x, pts[1].y, pts[2].x, pts[2].y, pts[3].x, pts[3].y);
    g.quadraticCurveTo(pts[4].x, pts[4].y, pts[5].x, pts[5].y);
    g.lineTo(pts[6].x, pts[6].y).lineTo(pts[7].x, pts[7].y);
    g.quadraticCurveTo(pts[8].x, pts[8].y, pts[9].x, pts[9].y);
    g.quadraticCurveTo(pts[10].x, pts[10].y, pts[11].x, pts[11].y);
    g.quadraticCurveTo(pts[12].x, pts[12].y, pts[13].x, pts[13].y);
    g.quadraticCurveTo(F(-1.0, 0.55).x, F(-1.0, 0.55).y, pts[0].x, pts[0].y).closePath();
    return g;
  }, t.skin, L, [-hr * 1.2, -hr * 1.2, hr * 1.2, hr * 1.2], {rim: 1});
  // ear, eye, brow, blush
  part(head, (g) => g.ellipse(F(-0.15, 0.08).x, F(-0.15, 0.08).y, hr * 0.2, hr * 0.27), shade(t.skin, 0.9), L, [-hr, -hr, hr, hr], {rim: 0.3});
  flat(head, (g) => g.ellipse(F(0.62, -0.08).x, F(0.62, -0.08).y, hr * 0.075, hr * 0.1), EYE);
  flat(head, (g) => g.moveTo(F(0.45, -0.3).x, F(0.45, -0.3).y).quadraticCurveTo(F(0.65, -0.38).x, F(0.65, -0.38).y, F(0.82, -0.3).x, F(0.82, -0.3).y)
    .stroke({width: hr * 0.08, color: shade(t.hair, 0.9), cap: 'round'}), '#0000', 0);
  pool(head, F(0.6, 0.3).x, F(0.6, 0.3).y, hr * 0.28, hr * 0.18, '#E8766A', 0.25, 'normal');
  const hp = hairSide(t.style, v(0, 0), hr);
  if (hp) {
    const hg = new Container();
    hg.scale.x = f;
    part(hg, hp, t.hair, {...L, dir: v(L.dir.x * f, L.dir.y)}, [-hr * 2, -hr * 1.4, hr * 1.2, hr * 2.4], {rim: 0.9});
    head.addChild(hg);
  }
  // near arm last
  const nearHand = arm(pose.handNear, false, pose.elbowNear ?? 1);
  return {root, hand: nearHand.end, H};
}

// ── back view ──────────────────────────────────────────────────────────────────────────
export type BackPose = {step?: number; lift?: number; armOut?: number};
export function personBack(parent: Container, fx: number, fy: number, H: number, shirt: string, seed: number, L: Light,
  pose: BackPose = {}, opts: {shadow?: boolean; bag?: string | null} = {}) {
  const t = traits(seed);
  H *= t.tall;
  const b = t.build;
  const root = new Container();
  parent.addChild(root);
  const P = (x: number, y: number) => v(fx + x * H, fy + y * H);
  const bb = (a: V, c: V, pad = 0.04 * H): [number, number, number, number] =>
    [Math.min(a.x, c.x) - pad, Math.min(a.y, c.y) - pad, Math.max(a.x, c.x) + pad, Math.max(a.y, c.y) + pad];
  if (opts.shadow !== false) pool(root, fx, fy, 0.17 * H, 0.03 * H, '#0A0C16', 0.75, 'multiply');
  const step = pose.step ?? 0, lift = pose.lift ?? 0;
  // legs
  for (const s of [-1, 1]) {
    const lift_ = Math.max(0, s * step) * 0.035;
    const hipP = P(s * 0.042 * b, -0.5), ank = P(s * 0.05, -0.035 - lift_);
    part(root, limb(hipP, ank, 0.085 * H * b, 0.052 * H), t.legs, L, bb(hipP, ank), {rim: 0.8});
    const sh = P(s * 0.052, -lift_);
    part(root, (g) => g.ellipse(sh.x, sh.y - 0.02 * H, 0.036 * H, 0.024 * H), t.shoe, L, bb(sh, sh), {rim: 0.4});
  }
  part(root, (g) => g.roundRect(P(-0.09 * b, -0.56).x, P(0, -0.56).y, 0.18 * b * H, 0.1 * H, 0.03 * H), t.legs, L,
    bb(P(-0.1, -0.56), P(0.1, -0.46)));
  // arms (behind the torso when lifting, they rise above the head)
  const shL = P(-0.105 * b, -0.775), shR = P(0.105 * b, -0.775);
  const handsUp = lift > 0;
  const handT = (s: number) => handsUp ? P(s * (0.08 + 0.02 * (1 - lift)), -0.86 - 0.2 * lift) : P(s * (0.118 * b + (pose.armOut ?? 0)), -0.455);
  const arm = (sh: V, s: number) => {
    const {joint: el, end} = ik(sh, handT(s), 0.165 * H, 0.155 * H, handsUp ? s : -s);
    part(root, limb2(sh, el, end, 0.064 * H, 0.05 * H, 0.04 * H), t.skin, L, bb(sh, end), {rim: 0.9});
    const sl = v(sh.x + (el.x - sh.x) * 0.6, sh.y + (el.y - sh.y) * 0.6);
    part(root, limb(sh, sl, 0.08 * H, 0.066 * H), shirt, L, bb(sh, sl), {rim: 1});
    part(root, (g) => g.circle(end.x, end.y + (handsUp ? -0.01 * H : 0.02 * H), 0.03 * H), t.skin, L, bb(end, end), {rim: 0.6});
    return end;
  };
  if (handsUp) { arm(shL, -1); arm(shR, 1); }
  // torso: broad shoulders, taper to the waist
  part(root, (g) => {
    const a = P(-0.08 * b, -0.52), c = P(0.08 * b, -0.52);
    g.moveTo(a.x, a.y);
    g.bezierCurveTo(P(-0.1 * b, -0.62).x, P(-0.1 * b, -0.62).y, P(-0.125 * b, -0.72).x, P(-0.125 * b, -0.72).y, P(-0.115 * b, -0.79).x, P(-0.115 * b, -0.79).y);
    g.quadraticCurveTo(P(-0.1 * b, -0.82).x, P(-0.1 * b, -0.82).y, P(-0.03, -0.83).x, P(-0.03, -0.83).y);
    g.lineTo(P(0.03, -0.83).x, P(0.03, -0.83).y);
    g.quadraticCurveTo(P(0.1 * b, -0.82).x, P(0.1 * b, -0.82).y, P(0.115 * b, -0.79).x, P(0.115 * b, -0.79).y);
    g.bezierCurveTo(P(0.125 * b, -0.72).x, P(0.125 * b, -0.72).y, P(0.1 * b, -0.62).x, P(0.1 * b, -0.62).y, c.x, c.y);
    g.closePath();
    return g;
  }, shirt, L, bb(P(-0.13, -0.84), P(0.13, -0.5)), {rim: 1.3});
  // spine shadow + shoulder blades
  flat(root, (g) => g.moveTo(P(0, -0.8).x, P(0, -0.8).y).lineTo(P(0, -0.58).x, P(0, -0.58).y)
    .stroke({width: 0.008 * H, color: shade(shirt, 0.72), alpha: 0.5}), '#0000', 0);
  if (!handsUp) { arm(shL, -1); arm(shR, 1); }
  // neck, head from behind: ears, nape, hair covering most of it
  const hc = P(0, -0.91), hr = 0.066 * H;
  part(root, limb(P(0, -0.82), P(0, -0.86), 0.05 * H, 0.046 * H), shade(t.skin, 0.85), L, bb(P(-0.03, -0.87), P(0.03, -0.8)), {rim: 0.4});
  for (const s of [-1, 1])
    part(root, (g) => g.ellipse(hc.x + s * hr * 0.98, hc.y + hr * 0.1, hr * 0.18, hr * 0.27), shade(t.skin, 0.92), L, bb(hc, hc, hr * 1.3), {rim: 0.4});
  part(root, (g) => g.ellipse(hc.x, hc.y, hr * 0.98, hr * 1.06), t.skin, L, bb(hc, hc, hr * 1.2), {rim: 0.8});
  if (t.style !== 'bald') {
    const long = t.style === 'long';
    part(root, (g) => {
      const low = long ? 2.4 : t.style === 'crop' ? 0.7 : 0.88;
      g.moveTo(hc.x - hr * 1.04, hc.y + hr * 0.1);
      g.bezierCurveTo(hc.x - hr * 1.15, hc.y - hr * 1.3, hc.x + hr * 1.15, hc.y - hr * 1.3, hc.x + hr * 1.04, hc.y + hr * 0.1);
      g.bezierCurveTo(hc.x + hr * (long ? 1.25 : 0.95), hc.y + hr * low * 0.7, hc.x + hr * 0.6, hc.y + hr * low, hc.x, hc.y + hr * (low + 0.08));
      g.bezierCurveTo(hc.x - hr * 0.6, hc.y + hr * low, hc.x - hr * (long ? 1.25 : 0.95), hc.y + hr * low * 0.7, hc.x - hr * 1.04, hc.y + hr * 0.1);
      g.closePath();
      if (t.style === 'bun') g.circle(hc.x, hc.y - hr * 0.95, hr * 0.42);
      if (t.style === 'pony') g.moveTo(hc.x - hr * 0.2, hc.y).bezierCurveTo(hc.x - hr * 0.35, hc.y + hr * 1.2, hc.x + hr * 0.35, hc.y + hr * 1.2, hc.x + hr * 0.2, hc.y).closePath()
        .ellipse(hc.x, hc.y + hr * 1.25, hr * 0.3, hr * 0.45);
      if (t.style === 'curly' && !PATH.rimPass) for (let k = 0; k < 7; k++) {
        const a = Math.PI + 0.15 + k * 0.47;
        g.circle(hc.x + Math.cos(a) * hr * 1.0, hc.y + Math.sin(a) * hr * 1.0 + hr * 0.1, hr * 0.32);
      }
      return g;
    }, t.hair, L, bb(hc, hc, hr * 1.3), {rim: 1});
    // a couple of strand lines catching light
    flat(root, (g) => g.moveTo(hc.x - hr * 0.35, hc.y - hr * 0.8).quadraticCurveTo(hc.x - hr * 0.5, hc.y - hr * 0.1, hc.x - hr * 0.25, hc.y + hr * 0.4)
      .moveTo(hc.x + hr * 0.25, hc.y - hr * 0.85).quadraticCurveTo(hc.x + hr * 0.4, hc.y - hr * 0.2, hc.x + hr * 0.3, hc.y + hr * 0.35)
      .stroke({width: hr * 0.06, color: shade(t.hair, 1.25), alpha: 0.5, cap: 'round'}), '#0000', 0);
  } else part(root, (g) => g.ellipse(hc.x, hc.y + hr * 0.35, hr * 1.0, hr * 0.45), t.hair, L, bb(hc, hc, hr * 1.2), {rim: 0.4});
  if (handsUp) {
    // the bag rides on the hands
  }
  return {root, H, hands: [handT(-1), handT(1)]};
}

// ── seated, facing the camera ──────────────────────────────────────────────────────────
export function personSeated(parent: Container, cx: number, seatY: number, H: number, shirt: string, seed: number, L: Light,
  opts: {look?: number} = {}) {
  // seatY = screen y of the seat cushion top; H = standing-height scale
  const t = traits(seed);
  const b = t.build;
  const root = new Container();
  parent.addChild(root);
  const P = (x: number, y: number) => v(cx + x * H, seatY + y * H);
  const bb = (a: V, c: V, pad = 0.04 * H): [number, number, number, number] =>
    [Math.min(a.x, c.x) - pad, Math.min(a.y, c.y) - pad, Math.max(a.x, c.x) + pad, Math.max(a.y, c.y) + pad];
  // torso (hips sink into the seat)
  part(root, (g) => {
    g.moveTo(P(-0.1 * b, 0.02).x, P(0, 0.02).y);
    g.bezierCurveTo(P(-0.12 * b, -0.12).x, P(0, -0.12).y, P(-0.13 * b, -0.22).x, P(0, -0.22).y, P(-0.115 * b, -0.29).x, P(0, -0.29).y);
    g.quadraticCurveTo(P(-0.1 * b, -0.32).x, P(0, -0.32).y, P(-0.03, -0.33).x, P(0, -0.33).y);
    g.lineTo(P(0.03, -0.33).x, P(0, -0.33).y);
    g.quadraticCurveTo(P(0.1 * b, -0.32).x, P(0, -0.32).y, P(0.115 * b, -0.29).x, P(0, -0.29).y);
    g.bezierCurveTo(P(0.13 * b, -0.22).x, P(0, -0.22).y, P(0.12 * b, -0.12).x, P(0, -0.12).y, P(0.1 * b, 0.02).x, P(0, 0.02).y);
    return g.closePath();
  }, shirt, L, bb(P(-0.13, -0.34), P(0.13, 0.02)), {rim: 1.2});
  // collar
  flat(root, (g) => g.moveTo(P(-0.035, -0.33).x, P(0, -0.33).y).quadraticCurveTo(P(0, -0.29).x, P(0, -0.29).y, P(0.035, -0.33).x, P(0, -0.33).y)
    .stroke({width: 0.008 * H, color: shade(shirt, 0.65)}), '#0000', 0);
  // arms resting on the armrests / lap
  for (const s of [-1, 1]) {
    const sh = P(s * 0.11 * b, -0.28), el = P(s * 0.15 * b, -0.12), hand = P(s * 0.07, -0.03);
    part(root, limb2(sh, el, hand, 0.062 * H, 0.05 * H, 0.04 * H), t.skin, L, bb(sh, hand), {rim: 0.8});
    const sl = v(sh.x + (el.x - sh.x) * 0.6, sh.y + (el.y - sh.y) * 0.6);
    part(root, limb(sh, sl, 0.078 * H, 0.064 * H), shirt, L, bb(sh, sl), {rim: 1});
    part(root, (g) => g.ellipse(hand.x, hand.y, 0.03 * H, 0.025 * H), t.skin, L, bb(hand, hand), {rim: 0.5});
  }
  // neck, head with a face
  const hc = P(0, -0.42 + (opts.look ?? 0)), hr = 0.066 * H;
  part(root, limb(P(0, -0.32), P(0, -0.37), 0.05 * H, 0.046 * H), shade(t.skin, 0.85), L, bb(P(-0.03, -0.38), P(0.03, -0.31)), {rim: 0.3});
  if (t.style === 'long' || t.style === 'pony')
    part(root, (g) => g.roundRect(hc.x - hr * 1.15, hc.y - hr * 0.5, hr * 2.3, hr * 2.4, hr * 0.9), shade(t.hair, 0.8), L, bb(hc, hc, hr * 1.5), {rim: 0.3});
  for (const s of [-1, 1])
    part(root, (g) => g.ellipse(hc.x + s * hr * 0.98, hc.y + hr * 0.1, hr * 0.18, hr * 0.27), shade(t.skin, 0.92), L, bb(hc, hc, hr * 1.3), {rim: 0.3});
  part(root, (g) => g.moveTo(hc.x - hr * 0.95, hc.y - hr * 0.2)
    .bezierCurveTo(hc.x - hr * 1.0, hc.y - hr * 1.4, hc.x + hr * 1.0, hc.y - hr * 1.4, hc.x + hr * 0.95, hc.y - hr * 0.2)
    .bezierCurveTo(hc.x + hr * 0.95, hc.y + hr * 0.8, hc.x + hr * 0.4, hc.y + hr * 1.12, hc.x, hc.y + hr * 1.12)
    .bezierCurveTo(hc.x - hr * 0.4, hc.y + hr * 1.12, hc.x - hr * 0.95, hc.y + hr * 0.8, hc.x - hr * 0.95, hc.y - hr * 0.2).closePath(),
  t.skin, L, bb(hc, hc, hr * 1.2), {rim: 0.8});
  for (const s of [-1, 1]) {
    flat(root, (g) => g.ellipse(hc.x + s * hr * 0.36, hc.y + hr * 0.05, hr * 0.085, hr * 0.12), EYE);
    pool(root, hc.x + s * hr * 0.55, hc.y + hr * 0.45, hr * 0.25, hr * 0.15, '#E8766A', 0.25, 'normal');
  }
  flat(root, (g) => g.moveTo(hc.x - hr * 0.18, hc.y + hr * 0.6).quadraticCurveTo(hc.x, hc.y + hr * 0.7, hc.x + hr * 0.18, hc.y + hr * 0.6)
    .stroke({width: hr * 0.07, color: shade(t.skin, 0.6), cap: 'round'}), '#0000', 0);
  if (t.style !== 'bald') part(root, (g) => {
    const low = t.style === 'crop' ? -0.55 : -0.35;
    g.moveTo(hc.x - hr * 1.05, hc.y + hr * 0.15);
    g.bezierCurveTo(hc.x - hr * 1.2, hc.y - hr * 1.45, hc.x + hr * 1.2, hc.y - hr * 1.45, hc.x + hr * 1.05, hc.y + hr * 0.15);
    g.quadraticCurveTo(hc.x + hr * 0.95, hc.y + hr * low, hc.x + hr * 0.7, hc.y + hr * (low - 0.05));
    g.bezierCurveTo(hc.x + hr * 0.3, hc.y + hr * (low - 0.25), hc.x - hr * 0.1, hc.y + hr * (low + 0.1), hc.x - hr * 0.45, hc.y + hr * (low - 0.1));
    g.quadraticCurveTo(hc.x - hr * 0.85, hc.y + hr * (low - 0.1), hc.x - hr * 1.05, hc.y + hr * 0.15);
    if (t.style === 'bun') g.circle(hc.x, hc.y - hr * 1.15, hr * 0.38);
    if (t.style === 'curly' && !PATH.rimPass) for (let k = 0; k < 7; k++) {
      const a = Math.PI + 0.1 + k * 0.49;
      g.circle(hc.x + Math.cos(a) * hr * 1.02, hc.y + Math.sin(a) * hr * 1.02, hr * 0.3);
    }
    return g.closePath();
  }, t.hair, L, bb(hc, hc, hr * 1.4), {rim: 0.9});
  return root;
}

// ── from above (the race) ──────────────────────────────────────────────────────────────
/** heading: angle the person faces (0 = +x, PI/2 = down the screen). s = px per metre. */
export function personTop(parent: Container, x: number, y: number, s: number, shirt: string, seed: number, L: Light,
  heading: number, kind: 'walk' | 'sit' | 'stow' | 'jam' | 'queue' = 'walk', phase = 0) {
  const t = traits(seed);
  const c = new Container();
  c.position.set(x, y);
  c.rotation = heading - Math.PI / 2;  // local +y = forward
  parent.addChild(c);
  const sw = kind === 'walk' || kind === 'queue' ? Math.sin(phase) * 0.06 * s : 0;
  pool(c, 0.05 * s, 0.06 * s, 0.32 * s, 0.26 * s, '#05060C', 0.6, 'multiply');
  const Lr = {...L, dir: v(Math.cos(-c.rotation) * L.dir.x - Math.sin(-c.rotation) * L.dir.y, Math.sin(-c.rotation) * L.dir.x + Math.cos(-c.rotation) * L.dir.y)};
  const bx = [-0.3 * s, 0.3 * s];
  if (kind === 'stow') {
    for (const k of [-1, 1]) part(c, limb(v(k * 0.17 * s, 0.02 * s), v(k * 0.1 * s, 0.32 * s), 0.08 * s, 0.07 * s), t.skin, Lr, [bx[0], bx[0], bx[1], bx[1]], {rim: 0.5});
  } else {
    for (const k of [-1, 1]) part(c, limb(v(k * 0.19 * s, 0), v(k * 0.2 * s, k * sw + 0.04 * s), 0.08 * s, 0.07 * s), t.skin, Lr, [bx[0], bx[0], bx[1], bx[1]], {rim: 0.5});
  }
  if (kind === 'walk' || kind === 'queue' || kind === 'jam')   // the roller bag trailing behind
    part(c, (g) => g.roundRect(0.1 * s, -0.42 * s, 0.17 * s, 0.24 * s, 0.03 * s), t.bag, Lr, [0.1 * s, -0.42 * s, 0.27 * s, -0.18 * s], {rim: 0.8});
  const sw2 = 0.235 * s * t.build;
  part(c, (g) => g.roundRect(-sw2, -0.1 * s, sw2 * 2, 0.19 * s, 0.085 * s), shirt, Lr, [bx[0], bx[0], bx[1], bx[1]], {rim: 1.4});
  part(c, (g) => g.ellipse(0, 0.04 * s, 0.1 * s, 0.11 * s), t.skin, Lr, [-0.11 * s, -0.11 * s, 0.11 * s, 0.11 * s], {rim: 0.6});
  if (t.style !== 'bald') part(c, (g) => g.ellipse(0, 0.0, 0.106 * s, 0.1 * s), t.hair, Lr, [-0.11 * s, -0.11 * s, 0.11 * s, 0.11 * s], {rim: 0.8});
  if (t.style === 'bun') part(c, (g) => g.circle(0, -0.07 * s, 0.045 * s), t.hair, Lr, [-0.05 * s, -0.12 * s, 0.05 * s, -0.02 * s], {rim: 0.5});
  return c;
}
