// The cover poster: one passenger blocking the whole aisle with a bag overhead under a gold bin,
// a long line of passengers frozen behind on red lights, and a split-flap departures board
// hanging above: YOU BOARD / WRONG.
import {Container, Graphics, Text} from 'pixi.js';
import {flat, LIGHT, lin, part, pool} from '../kit/gfx';
import {finish} from '../kit/finish';
import {Ctx} from '../kit/PixiStill';
import {aisleScene, ZROW} from './Aisle';

const PINK = '#F2639E';
export function poster(stage: Container, {w, h}: Ctx) {
  const world = new Container();
  flat(world, (g) => g.rect(0, 0, w, 420), lin(0, 0, 0, 420, [[0, '#1E1914'], [1, '#4A3F34']]));
  const inner = new Container();
  inner.pivot.set(540, 900); inner.position.set(540, 1060); inner.scale.set(1.0);
  world.addChild(inner);
  const seated: Record<string, [number, string]> = {};
  aisleScene(inner, w, h, {seated, open: [[-1, 2], [1, 2]], red: [ZROW(1), ZROW(12)], plaque: 2, actors: [
    {z: ZROW(2) - 0.35, X: -0.42, kind: 'lift', seed: 21, shirt: PINK, k: 1, bag: '#23355E'},
    ...[0, 1, 2, 3, 4, 5, 6, 7].map((i) => ({z: ZROW(3) + i * 0.75, X: 0.12 + (i % 2 ? 0.04 : -0.04), kind: 'wait' as const,
      seed: 7 + i * 11, shirt: ['#9C7CFF', '#F2639E', '#35C2E0', '#5ED36A'][i % 4], roller: i % 3 ? undefined : '#6B2430'})),
  ]});
  pool(world, 540, 900, 420, 260, '#FFC93C', 0.22);
  // split-flap board on two hangers
  const board = new Container();
  const lines = ['YOU BOARD', 'WRONG'];
  const TW = 84, TH = 124, GAP = 7;
  const top = 270;
  const bw = 9 * (TW + GAP) + 40, bx = (w - bw) / 2, bh = 2 * (TH + 16) + 50;
  for (const x of [bx + 80, bx + bw - 80]) flat(board, (g) => g.rect(x - 4, 0, 8, top), '#2A2D33');
  const sh = new Graphics().roundRect(bx + 16, top + 22, bw, bh, 16).fill({color: '#000', alpha: 0.5});
  board.addChild(sh);
  part(board, (g) => g.roundRect(bx, top, bw, bh, 16), '#1E2026', LIGHT(0.3, 1, '#8A8F9A', 3), [bx, top, bx + bw, top + bh]);
  lines.forEach((ln, r) => {
    const n = ln.length, x0 = (w - n * (TW + GAP) + GAP) / 2, y = top + 25 + r * (TH + 16);
    [...ln].forEach((ch, i) => {
      const x = x0 + i * (TW + GAP);
      if (ch === ' ') { flat(board, (g) => g.roundRect(x, y, TW, TH, 8), '#141519'); return; }
      flat(board, (g) => g.roundRect(x, y, TW, TH, 8), lin(0, y, 0, y + TH, [[0, '#2E3138'], [0.5, '#24262C'], [0.5, '#1A1B20'], [1, '#22242A']]));
      const t = new Text({text: ch, style: {fontFamily: 'Bahnschrift', fontSize: TH * 0.86, fill: '#FFD23F', fontWeight: 'bold'}});
      t.anchor.set(0.5); t.position.set(x + TW / 2, y + TH / 2 + 4);
      board.addChild(t);
      flat(board, (g) => g.rect(x, y + TH / 2 - 1, TW, 2), '#08090C', 0.7);
    });
  });
  pool(board, w / 2, top + bh / 2, bw * 0.55, bh * 0.6, '#FFC43C', 0.18);
  world.addChild(board);
  finish(stage, world, w, h, {bloom: 0.8, threshold: 0.86, vignette: 0.85, grain: 0.05, warm: 0.04, cy: 0.5});
}
