// A Remotion component that draws one PixiJS scene per frame: `build(stage, ctx)` lays the scene
// out (it may rebuild per frame for animation); the canvas is rendered once it returns.
import React, {useEffect, useRef, useState} from 'react';
import {continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {Application, Container} from 'pixi.js';
import {flushGradients} from './gfx';

export type Ctx = {w: number; h: number; frame: number; fps: number; data: any; app: Application};
export type Build = (stage: Container, ctx: Ctx) => void;

let fontReady: Promise<void> | null = null;
const loadFont = () => fontReady ??= (async () => {
  const f = new FontFace('Bahnschrift', `url(${staticFile('bahnschrift.ttf')})`);
  await f.load();
  (document as any).fonts.add(f);
})();

export const PixiStill: React.FC<{build: Build; bg?: string}> = ({build, bg = '#000000'}) => {
  const frame = useCurrentFrame();
  const {width, height, fps} = useVideoConfig();
  const canvas = useRef<HTMLCanvasElement>(null);
  const st = useRef<{app: Application; data: any} | null>(null);
  const [handle] = useState(() => delayRender('pixi'));
  const draw = (f: number) => {
    const s = st.current!;
    s.app.stage.removeChildren().forEach((c) => c.destroy({children: true}));
    build(s.app.stage, {w: width, h: height, frame: f, fps, data: s.data, app: s.app});
    s.app.render();
    flushGradients();
  };
  useEffect(() => {
    (async () => {
      await loadFont();
      const data = await (await fetch(staticFile('stills.json'))).json();
      const app = new Application();
      await app.init({canvas: canvas.current!, width, height, background: bg, antialias: true,
        preserveDrawingBuffer: true, autoStart: false, preference: 'webgl'});
      st.current = {app, data};
      draw(frame);
      continueRender(handle);
    })();
  }, []);
  useEffect(() => {
    if (st.current) {
      const h = delayRender('pixi frame');
      draw(frame);
      continueRender(h);
    }
  }, [frame]);
  return <canvas ref={canvas} width={width} height={height} />;
};
