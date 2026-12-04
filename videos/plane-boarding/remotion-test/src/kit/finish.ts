// The whole-frame finish for the lit-flat look: bloom on the bright parts, a warm/cool grade,
// a vignette and film grain. Put everything in `world`; call finish() last.
import {ColorMatrixFilter, Container, NoiseFilter, Sprite, Texture} from 'pixi.js';
import {AdvancedBloomFilter} from 'pixi-filters';

const VIG: Record<string, Texture> = {};
const vignetteTex = (w: number, h: number, cy: number) => {
  const key = `${w}x${h}@${cy}`;
  if (VIG[key]) return VIG[key];
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const x = c.getContext('2d')!;
  x.translate(w / 2, h * cy);
  x.scale(1, h / w);
  const g = x.createRadialGradient(0, 0, w * 0.3, 0, 0, w * 0.82);
  g.addColorStop(0, 'rgba(5,6,14,0)');
  g.addColorStop(0.6, 'rgba(5,6,14,0.35)');
  g.addColorStop(1, 'rgba(5,6,14,0.85)');
  x.fillStyle = g;
  x.fillRect(-w, -w, w * 2, w * 2);
  return (VIG[key] = Texture.from(c));
};

export function finish(stage: Container, world: Container, w: number, h: number,
  o: {bloom?: number; threshold?: number; vignette?: number; grain?: number; warm?: number; blur?: number; cy?: number} = {}) {
  const grade = new ColorMatrixFilter();
  const k = o.warm ?? 0.04;
  grade.matrix = [1 + k, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1 - k, 0, 0.015, 0, 0, 0, 1, 0];
  world.filters = [new AdvancedBloomFilter({threshold: o.threshold ?? 0.72, bloomScale: o.bloom ?? 0.9, brightness: 1.0,
    blur: o.blur ?? 12, quality: 8}), grade];
  stage.addChild(world);
  const vig = new Sprite(vignetteTex(w, h, o.cy ?? 0.46));
  vig.alpha = o.vignette ?? 0.8;
  stage.addChild(vig);
  stage.filters = [new NoiseFilter({noise: o.grain ?? 0.05, seed: 0.37})];
}
