// Engine test: 10 s of random boarding in one cabin, seen from above at night under work lights,
// camera pushing in to the aisle. PixiJS (WebGL) inside Remotion, real sim data from hook.json.
import React, {useEffect, useLayoutEffect, useRef, useState} from 'react';
import {continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Application, BlurFilter, Container, FillGradient, Graphics} from 'pixi.js';
import {AdvancedBloomFilter, DropShadowFilter} from 'pixi-filters';

const S = 92; // px per metre
const SKIN = ['#F1C7A5', '#D9A27C', '#B97E58', '#8A5A3C', '#5E3D2A', '#E8B896'];
const HAIR = ['#2A1E17', '#141212', '#5A3A22', '#C9A46A', '#8B8682', '#3B2418'];
const BAGS = ['#2A2D33', '#23355E', '#6B2430', '#4D5A3A', '#B8BCC2', '#8A5A2E'];

type Data = {frames: Record<string, any[]>[]; colors: Record<string, string>; row_y: number[];
  seat_x: Record<string, number>; front: number; back: number; palette: {gold: string; red: string}};

const lin = (x0: number, y0: number, x1: number, y1: number, stops: [number, string][]) => {
  const g = new FillGradient({type: 'linear', start: {x: x0, y: y0}, end: {x: x1, y: y1}, textureSpace: 'global'});
  stops.forEach(([o, c]) => g.addColorStop(o, c));
  return g;
};
const smooth = (a: number, b: number, t: number) => {
  const k = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return k * k * (3 - 2 * k);
};

function buildStatic(d: Data, world: Container) {
  // the hangar floor and its work-light pools
  const floor = new Graphics();
  floor.rect(-1400, -2600, 2800, 5200).fill(lin(0, -2600, 0, 2600, [[0, '#2B3044'], [1, '#141724']]));
  for (let y = -2600; y < 2600; y += 240) floor.moveTo(-1400, y).lineTo(1400, y + 20).stroke({width: 2, color: '#0F111A', alpha: 0.7});
  floor.moveTo(-560, -2600).lineTo(-560, 2600).stroke({width: 8, color: '#C9A23A', alpha: 0.6});
  world.addChild(floor);
  const pools = new Graphics();
  for (const [x, y, r] of [[-620, -500, 520], [640, 200, 560], [-600, 700, 480], [0, -1500, 700]])
    pools.circle(x, y, r).fill({color: '#FFB46A', alpha: 0.16});
  pools.filters = [new BlurFilter({strength: 120, quality: 6})];
  world.addChild(pools);

  const top = -d.front * S, bot = -d.back * S, half = 2.0 * S;
  // long soft shadow, then the shell (roof off), nose and tail
  const shadow = new Graphics();
  shadow.roundRect(-half + 40, top - 140, 2 * half, bot - top + 300, half).fill({color: '#000', alpha: 0.6});
  shadow.filters = [new BlurFilter({strength: 30})];
  world.addChild(shadow);
  const shell = new Graphics();
  shell.roundRect(-half, top - 170, 2 * half, bot - top + 300, half * 0.95)
    .fill(lin(-half, 0, half, 0, [[0, '#D9D4CA'], [0.55, '#B9B3A8'], [1, '#6E6A64']]));
  const w = 0.16 * S;
  shell.roundRect(-half + w, top - 10, 2 * half - 2 * w, bot - top + 20, 10)
    .fill(lin(0, top, 0, bot, [[0, '#4A4258'], [1, '#2B2A3A']]));
  shell.rect(-0.24 * S, top - 10, 0.48 * S, bot - top + 20).fill({color: '#5E5470'});
  for (let k = 0; k < 4; k++) {
    const a = -0.6 + k * 0.4;
    shell.roundRect(Math.sin(a) * 1.4 * S - 10, top - 150 + Math.abs(a) * 40, 20, 12, 3).fill('#26344E');
  }
  world.addChild(shell);
  const warm = new Graphics();
  warm.ellipse(0, (top + bot) / 2, half * 0.9, (bot - top) * 0.55).fill({color: '#FFB36B', alpha: 0.22});
  warm.filters = [new BlurFilter({strength: 60})];
  world.addChild(warm);
  // windows: warm slots in the wall, light spilling out onto the floor
  const win = new Graphics();
  for (let k = 0; k < 14; k++) {
    const y = top + (0.35 + k * 0.8) * S;
    for (const x of [-half + w / 2, half - w / 2]) win.roundRect(x - 3, y, 6, 12, 2).fill('#FFD08A');
  }
  world.addChild(win);
  const spill = win.clone();
  spill.filters = [new BlurFilter({strength: 10})];
  spill.scale.set(1.0);
  world.addChild(spill);
  // seats
  const seats = new Graphics();
  d.row_y.forEach((ry) => Object.values(d.seat_x).forEach((sx) => {
    const x = sx * S, y = -ry * S;
    seats.roundRect(x - 0.21 * S + 3, y - 0.25 * S + 5, 0.42 * S, 0.5 * S, 7).fill({color: '#05060A', alpha: 0.45});
    seats.roundRect(x - 0.21 * S, y - 0.25 * S, 0.42 * S, 0.5 * S, 7).fill(lin(0, y - 0.25 * S, 0, y + 0.25 * S, [[0, '#4C6190'], [1, '#26314C']]));
    seats.roundRect(x - 0.21 * S, y + 0.08 * S, 0.42 * S, 0.17 * S, 6).fill('#222C44');
    seats.roundRect(x - 0.12 * S, y + 0.12 * S, 0.24 * S, 0.09 * S, 3).fill('#D8CFBE');
  }));
  world.addChild(seats);
}

function person(g: Graphics, x: number, y: number, id: number, color: string, state: string, t: number, side: number, gold: string) {
  const skin = SKIN[(id * 7) % SKIN.length], hair = HAIR[(id * 5) % HAIR.length], bag = BAGS[(id * 3) % BAGS.length];
  const face = state === 'sit' ? -1 : 1; // sitters face the front (up), walkers head aft (down)
  const swing = state === 'walk' || state === 'queue' ? Math.sin(t * 9 + id) * 7 : 0;
  g.ellipse(x + 8, y + 10, 22, 14).fill({color: '#000', alpha: 0.35});
  if (state === 'walk' || state === 'jam' || state === 'queue') {
    g.roundRect(x + 14, y - 18 * face - 6, 13, 20, 4).fill(bag);
    g.roundRect(x + 15, y - 18 * face - 5, 4, 18, 2).fill({color: '#FFFFFF', alpha: 0.18});
  }
  if (state === 'stow') {
    const bx = x + side * 30;
    g.roundRect(bx - 14, y - 10, 28, 20, 5).fill(bag);
    g.roundRect(bx - 14, y - 10, 28, 20, 5).stroke({width: 3, color: gold});
    g.moveTo(x + side * 10, y - 6).lineTo(bx - side * 10, y - 6).stroke({width: 5, color: skin, cap: 'round'});
    g.moveTo(x + side * 10, y + 6).lineTo(bx - side * 10, y + 6).stroke({width: 5, color: skin, cap: 'round'});
  } else {
    g.circle(x - 16, y + face * 3 + swing, 5).fill(skin);
    g.circle(x + 16, y + face * 3 - swing, 5).fill(skin);
  }
  g.roundRect(x - 19, y - 10, 38, 20, 10).fill(lin(x - 19, y - 10, x + 19, y + 10, [[0, '#FFFFFF'], [0.08, color], [1, '#3A2030']]));
  g.roundRect(x - 19, y - 10, 38, 20, 10).fill({color, alpha: 0.75});
  g.circle(x, y + face * 2, 10).fill(skin);
  g.ellipse(x, y + face * 2 - face * 3, 10, 8).fill(hair);
  g.circle(x - 3, y + face * 2 - face * 5, 3).fill({color: '#FFFFFF', alpha: 0.25});
  if (state === 'jam') g.ellipse(x, y + 16, 24, 6).stroke({width: 3, color: '#FF4A3D'});
}

export const Hook: React.FC = () => {
  const frame = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();
  const canvas = useRef<HTMLCanvasElement>(null);
  const st = useRef<any>(null);
  const [handle] = useState(() => delayRender('pixi init'));

  useEffect(() => {
    (async () => {
      const d: Data = await (await fetch(staticFile('hook.json'))).json();
      const app = new Application();
      await app.init({canvas: canvas.current!, width, height, background: '#141724', antialias: true,
        preserveDrawingBuffer: true, autoStart: false, preference: 'webgl'});
      const world = new Container();
      app.stage.addChild(world);
      buildStatic(d, world);
      const glow = new Graphics(), people = new Graphics(), lights = new Graphics();
      people.filters = [new DropShadowFilter({offset: {x: 6, y: 8}, blur: 3, alpha: 0.4})];
      lights.filters = [new BlurFilter({strength: 14})];
      world.addChild(glow, people, lights);
      world.filters = [new AdvancedBloomFilter({threshold: 0.82, bloomScale: 0.9, brightness: 1.0, blur: 10, quality: 6})];
      const vignette = new Graphics();
      vignette.rect(-200, -200, width + 400, height + 400).stroke({width: 520, color: '#05060C', alpha: 0.7});
      vignette.filters = [new BlurFilter({strength: 140})];
      app.stage.addChild(vignette);
      st.current = {app, d, world, glow, people, lights};
      draw(st.current, frameRef.current);
      continueRender(handle);
    })();
  }, []);

  const frameRef = useRef(frame);
  frameRef.current = frame;
  const draw = (s: any, frame: number) => {
    const {app, d, world, glow, people, lights} = s;
    const t = frame / fps;
    // camera: from the whole cabin to a low push into the middle rows
    const k = smooth(0, 10, t);
    world.scale.set(0.62 + 0.9 * k);
    world.rotation = (-6 * k * Math.PI) / 180;
    const cy = -2.2 * S + (1.2 * S) * k;
    world.position.set(width / 2 - 0 * world.scale.x, height * 0.47 - cy * world.scale.y);
    glow.clear(); people.clear(); lights.clear();
    const fr = d.frames[Math.min(frame, d.frames.length - 1)];
    const gold = d.palette.gold;
    const entries = Object.entries(fr).sort((a, b) => (a[1][2] === 'sit' ? -1 : 0) - (b[1][2] === 'sit' ? -1 : 0));
    for (const [id, p] of entries) {
      const [x, y, state, side] = p;
      const X = x * S, Y = -y * S;
      if (state === 'stow') {
        const ry = Y;
        glow.roundRect(side * 1.62 * S - 0.14 * S, ry - 0.38 * S, 0.28 * S, 0.76 * S, 5).fill(gold);
        lights.roundRect(side * 1.62 * S - 0.3 * S, ry - 0.5 * S, 0.6 * S, S, 20).fill({color: gold, alpha: 0.9});
      }
      if (state === 'jam') lights.ellipse(X, Y + 16, 30, 10).fill({color: '#FF4A3D', alpha: 0.8});
      person(people, X, Y, Number(id), d.colors[id], state, t, side, gold);
    }
    app.render();
  };
  useLayoutEffect(() => {
    if (st.current) draw(st.current, frame);
  }, [frame]);

  return <canvas ref={canvas} width={width} height={height} />;
};
