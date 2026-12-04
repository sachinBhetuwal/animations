// The "x_sun" frame of the sun-black-hole video (board/explain.py), redrawn in Remotion.
import React, {useEffect, useRef, useState} from 'react';
import {continueRender, delayRender, staticFile} from 'remotion';
import {H, INK, Ink, Pt, RGB, W, blob, ell} from './ink';

const CYAN: RGB = [22, 148, 190], RED: RGB = [214, 60, 46], ORANGE: RGB = [240, 160, 24];
const BLUE: RGB = [52, 134, 206], GREEN: RGB = [90, 160, 90], FAINT: RGB = [118, 108, 140];
const CX = 540, CY = 720, SUN_R = 148, ORBIT = 400, EARTH_AT = -38;
const polar = (r: number, deg: number): Pt => [CX + r * Math.cos((deg * Math.PI) / 180), CY + r * Math.sin((deg * Math.PI) / 180)];
const pull = (r: number) => 130 * (230 / r) ** 2;

function arrow(c: Ink, a: Pt, b: Pt, color: RGB, w: number) {
  const len = Math.hypot(b[0] - a[0], b[1] - a[1]), d = [(b[0] - a[0]) / len, (b[1] - a[1]) / len];
  const n = [-d[1], d[0]], head = Math.min(w * 2.7, len * 0.55);
  c.line([a, [b[0] - d[0] * head * 0.7, b[1] - d[1] * head * 0.7]], w, color, {jitter: 0.35, passes: 1, taper: false, alpha: 1});
  const side = (s: number): Pt => [b[0] - d[0] * head + n[0] * head * s, b[1] - d[1] * head + n[1] * head * s];
  const tri = [b, side(0.62), side(-0.62)];
  c.flat(tri, color);
  c.line([...tri, b], 2.6, color, {jitter: 0.25, passes: 1, taper: false});
}

function draw(c: Ink) {
  for (const [r, turn] of [[230, 7], [326, 29.5]])
    for (let k = 0; k < 8; k++) {
      const deg = turn + 45 * k;
      if (r > 300 && Math.abs(((((deg - EARTH_AT + 180) % 360) + 360) % 360) - 180) < 16) continue;
      const half = pull(r) / 2;
      arrow(c, polar(r + half, deg), polar(r - half, deg), CYAN, r < 300 ? 9 : 7);
    }
  c.glow(CX, CY, SUN_R * 1.35, [255, 196, 70], 0.4);
  c.shape(ell(CX, CY, SUN_R), ORANGE, 0.9, 6, 0.5);
  c.glow(CX - 40, CY - 48, 56, [255, 230, 140], 0.7);
  c.text('Sun', CX, CY, 62);

  const orbit = ell(CX, CY, ORBIT, ORBIT, 240);
  for (let i = 0; i < orbit.length - 3; i += 5) c.line(orbit.slice(i, i + 4), 4.5, FAINT, {alpha: 0.9, jitter: 0.3, passes: 1, taper: false});
  [22, 14, 7].forEach((back, k) => c.dot(...polar(ORBIT, EARTH_AT + back), 34 - 4 * (3 - k), BLUE, 0.16 + 0.1 * k));
  const [x, y] = polar(ORBIT, EARTH_AT), r = 34;
  c.shape(ell(x, y, r), BLUE, 0.92, 5, 0.4);
  for (const [dx, dy, k, seed] of [[-0.38, -0.34, 0.42, 3], [0.34, 0.16, 0.36, 7], [-0.16, 0.56, 0.24, 9]])
    c.flat(blob(x + dx * r, y + dy * r, k * r, 0.3, 9, seed), GREEN, 0.95);
  c.line(ell(x, y, r), 5, INK, {jitter: 0.3, passes: 1, taper: false});
  arrow(c, polar(ORBIT - 38, EARTH_AT), polar(ORBIT - 38 - pull(ORBIT), EARTH_AT), RED, 11);
  c.text('Earth', ...polar(ORBIT + 80, EARTH_AT - 1), 42);

  for (const [ly, a, b] of [[1190, 'mass', '1 Sun'], [1262, 'distance', '93 million miles']] as const) {
    c.text(a, 290, ly, 44, FAINT);
    c.text(b, 620, ly, 48);
    c.line([[170, ly + 36], [910, ly + 36]], 2.5, FAINT, {alpha: 0.55, jitter: 0.5, passes: 1});
  }
  c.finish();
  c.caption(['How heavy it is, and how far', 'away you are.']);
}

export const SunFrame: React.FC = () => {
  const ref = useRef<HTMLCanvasElement>(null);
  const [handle] = useState(() => delayRender());
  useEffect(() => {
    const fonts = [new FontFace('Comfy', `url(${staticFile('comfortaa.otf')})`), new FontFace('Noto', `url(${staticFile('noto.ttf')})`, {weight: '100 900'})];
    Promise.all(fonts.map((f) => f.load())).then((loaded) => {
      loaded.forEach((f) => document.fonts.add(f));
      draw(new Ink(ref.current!));
      continueRender(handle);
    });
  }, [handle]);
  return <canvas ref={ref} width={W} height={H} />;
};
