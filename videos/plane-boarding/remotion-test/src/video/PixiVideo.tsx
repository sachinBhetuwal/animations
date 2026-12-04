// The full video: one PixiJS canvas redrawn every frame. Scenes draw in design units
// (1080 x 1920); the stage is scaled to the output size (720 x 1280 for finals).
import React, {useEffect, useRef, useState} from 'react';
import {continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Application, Container} from 'pixi.js';
import {flushGradients} from '../kit/gfx';

export type VCtx = {w: number; h: number; t: number; frame: number; fps: number; D: Data};
export type Data = {stills: any; sim: any; beats: any[]};
export type Draw = (stage: Container, ctx: VCtx) => void;

let fontReady: Promise<void> | null = null;
const loadFont = () => fontReady ??= (async () => {
  const f = new FontFace('Bahnschrift', `url(${staticFile('bahnschrift.ttf')})`);
  await f.load();
  (document as any).fonts.add(f);
})();

export const PixiVideo: React.FC<{draw: Draw}> = ({draw}) => {
  const frame = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();
  const canvas = useRef<HTMLCanvasElement>(null);
  const st = useRef<{app: Application; D: Data} | null>(null);
  const [handle] = useState(() => delayRender('pixi'));
  const paint = (f: number) => {
    const s = st.current!;
    s.app.stage.removeChildren().forEach((c) => c.destroy({children: true}));
    const root = new Container();
    root.scale.set(width / 1080);
    s.app.stage.addChild(root);
    draw(root, {w: 1080, h: 1920, t: f / fps, frame: f, fps, D: s.D});
    s.app.render();
    flushGradients();
  };
  useEffect(() => {
    (async () => {
      await loadFont();
      const j = async (n: string) => (await fetch(staticFile(n))).json();
      const D = {stills: await j('stills.json'), sim: await j('sim.json'), beats: await j('beats.json')};
      const app = new Application();
      await app.init({canvas: canvas.current!, width, height, background: '#000', antialias: true,
        preserveDrawingBuffer: true, autoStart: false, preference: 'webgl'});
      st.current = {app, D};
      paint(frame);
      continueRender(handle);
    })();
  }, []);
  useEffect(() => {
    if (st.current) {
      const h = delayRender('pixi frame');
      paint(frame);
      continueRender(h);
    }
  }, [frame]);
  return <canvas ref={canvas} width={width} height={height} />;
};
