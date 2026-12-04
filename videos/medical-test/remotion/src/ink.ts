// Port of videos/sun-black-hole/ink.py to canvas 2D: paper, watercolour fills, wobbly ink.
export const W = 1080, H = 1920;
export const INK: RGB = [38, 34, 52];
const PAPER: RGB = [243, 235, 216];
export type RGB = [number, number, number];
export type Pt = [number, number];
const css = (c: RGB, a = 1) => `rgba(${c[0]},${c[1]},${c[2]},${a})`;

const rng = (seed: number) => () => {
  seed = (seed + 0x6d2b79f5) | 0;
  let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
  t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};
const gauss = (r: () => number) => Math.sqrt(-2 * Math.log(r() + 1e-12)) * Math.cos(2 * Math.PI * r());

/** Smooth noise with roughly unit spread, features about `cell` px wide. */
const noise = (cell: number, seed: number) => {
  const r = rng(seed), gw = Math.ceil(W / cell) + 2, gh = Math.ceil(H / cell) + 2;
  const g = Float32Array.from({length: gw * gh}, () => gauss(r));
  const out = new Float32Array(W * H);
  for (let y = 0; y < H; y++) {
    const fy = y / cell, iy = fy | 0, ty = (fy - iy) ** 2 * (3 - 2 * (fy - iy));
    for (let x = 0; x < W; x++) {
      const fx = x / cell, ix = fx | 0, tx = (fx - ix) ** 2 * (3 - 2 * (fx - ix)), i = iy * gw + ix;
      const a = g[i] + (g[i + 1] - g[i]) * tx, b = g[i + gw] + (g[i + gw + 1] - g[i + gw]) * tx;
      out[y * W + x] = (a + (b - a) * ty) * 1.25;
    }
  }
  return out;
};

export const ell = (cx: number, cy: number, rx: number, ry = rx, n = 72): Pt[] =>
  Array.from({length: n}, (_, i) => {
    const t = (2 * Math.PI * i) / (n - 1);
    return [cx + rx * Math.cos(t), cy + ry * Math.sin(t)];
  });

export const blob = (cx: number, cy: number, r: number, bumps: number, k: number, seed: number): Pt[] => {
  const g = rng(seed);
  const p: Pt[] = Array.from({length: k}, (_, i) => {
    const t = (2 * Math.PI * i) / k, m = 1 + (g() * 2 - 1) * bumps;
    return [cx + r * m * Math.cos(t), cy + r * m * Math.sin(t)];
  });
  const out: Pt[] = [];
  for (let i = 0; i < k; i++) {
    const [a, b, c, d] = [-1, 0, 1, 2].map((j) => p[(i + j + k) % k]);
    for (let s = 0; s < 10; s++) {
      const t = s / 10;
      out.push([0, 1].map((n) => 0.5 * (2 * b[n] + (c[n] - a[n]) * t + (2 * a[n] - 5 * b[n] + 4 * c[n] - d[n]) * t * t + (3 * b[n] - a[n] - 3 * c[n] + d[n]) * t ** 3)) as Pt);
    }
  }
  return out;
};

const resample = (p: Pt[], step: number): Pt[] => {
  const d = [0];
  for (let i = 1; i < p.length; i++) d.push(d[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]));
  const len = d[d.length - 1];
  if (len <= 0) return p;
  const n = Math.max(Math.floor(len / step) + 1, 2);
  let j = 0;
  return Array.from({length: n}, (_, i) => {
    const s = (len * i) / (n - 1);
    while (j < d.length - 2 && d[j + 1] < s) j++;
    const t = (s - d[j]) / (d[j + 1] - d[j] || 1);
    return [p[j][0] + (p[j + 1][0] - p[j][0]) * t, p[j][1] + (p[j + 1][1] - p[j][1]) * t];
  });
};

const canvas = () => Object.assign(document.createElement('canvas'), {width: W, height: H});
const path = (c: CanvasRenderingContext2D, p: Pt[]) => {
  c.beginPath();
  p.forEach(([x, y], i) => (i ? c.lineTo(x, y) : c.moveTo(x, y)));
  c.closePath();
};

export class Ink {
  ctx: CanvasRenderingContext2D;
  paperImg = canvas();
  tmp = canvas().getContext('2d', {willReadFrequently: true})!;
  blot = noise(22, 11);
  fine = noise(3, 12);
  n: number;
  constructor(el: HTMLCanvasElement, boil = 0) {
    this.n = boil * 1000;
    this.ctx = el.getContext('2d', {willReadFrequently: true})!;
    const p = this.paperImg.getContext('2d')!, im = p.createImageData(W, H);
    const a = noise(2, 4), b = noise(70, 5);
    for (let y = 0; y < H; y++)
      for (let x = 0; x < W; x++) {
        const i = y * W + x, v = a[i] * 2.3 + b[i] * 1.2;
        const grid = (x >= 40 && (x - 40) % 64 < 2 ? 1 : 0) + (y >= 24 && (y - 24) % 64 < 2 ? 1 : 0);
        [90, 140, 190].forEach((line, k) => {
          let c = PAPER[k] + v;
          for (let g = 0; g < grid; g++) c += (line - c) * 0.18;
          im.data[i * 4 + k] = c;
        });
        im.data[i * 4 + 3] = 255;
      }
    p.putImageData(im, 0, 0);
    this.ctx.drawImage(this.paperImg, 0, 0);
  }

  wobble(p: Pt[], amp: number): Pt[] {
    const q = resample(p, 6), r = rng(++this.n), len = q.length;
    const raw = q.map(() => [gauss(r), gauss(r)]);
    const kernel = Array.from({length: 31}, (_, i) => Math.exp(-((i - 15) ** 2) / 50));
    const sum = kernel.reduce((s, v) => s + v, 0);
    return q.map((pt, i) => pt.map((v, d) => v + (kernel.reduce((s, k, j) => s + k * raw[(((i + j - 15) % len) + len) % len][d], 0) / sum) * amp * 2.6) as Pt);
  }

  flat(p: Pt[], color: RGB, alpha = 1, blur = 0) {
    const c = this.ctx;
    c.save();
    if (blur) c.filter = `blur(${blur}px)`;
    path(c, p);
    c.fillStyle = css(color, alpha);
    c.fill();
    c.restore();
  }

  paper(p: Pt[]) {
    const c = this.ctx;
    c.save();
    path(c, p);
    c.clip();
    c.drawImage(this.paperImg, 0, 0);
    c.restore();
  }

  /** Watercolour: uneven, pooled darker at the edge. */
  wash(p: Pt[], color: RGB, alpha = 0.75, edge = 0.35, blot = 0.12) {
    const xs = p.map((v) => v[0]), ys = p.map((v) => v[1]);
    const x0 = Math.max(Math.floor(Math.min(...xs)) - 30, 0), y0 = Math.max(Math.floor(Math.min(...ys)) - 30, 0);
    const w = Math.min(Math.ceil(Math.max(...xs)) + 30, W) - x0, h = Math.min(Math.ceil(Math.max(...ys)) + 30, H) - y0;
    const t = this.tmp;
    const mask = (blur: number) => {
      t.clearRect(0, 0, W, H);
      t.filter = blur ? `blur(${blur}px)` : 'none';
      path(t, p);
      t.fillStyle = '#000';
      t.fill();
      return t.getImageData(x0, y0, w, h).data;
    };
    const m = mask(0), inner = mask(11), out = this.ctx.getImageData(x0, y0, w, h);
    const dark = color.map((v) => v * 0.72), shift = (++this.n * 137) % H;
    for (let y = 0; y < h; y++)
      for (let x = 0; x < w; x++) {
        const i = (y * w + x) * 4, cover = m[i + 3] / 255;
        if (!cover) continue;
        const j = ((y + y0 + shift) % H) * W + x + x0;
        const bl = this.blot[j] * 0.8 + this.fine[j] * 0.2, rim = Math.max(0, 1 - inner[i + 3] / 255);
        const a = cover * Math.min(1, Math.max(0, alpha * (1 + edge * rim * 1.6 + blot * bl)));
        const e = cover * Math.min(1, Math.max(0, rim - 0.12) * edge);
        for (let k = 0; k < 3; k++) {
          let v = out.data[i + k];
          v += (color[k] - v) * a;
          v += (dark[k] - v) * e;
          out.data[i + k] = v;
        }
      }
    this.ctx.putImageData(out, x0, y0);
  }

  line(p: Pt[], w = 6, color: RGB = INK, {alpha = 0.94, jitter = 1.3, passes = 2, taper = true} = {}) {
    for (let k = 0; k < passes; k++) {
      const q = this.wobble(p, jitter * (1 + 0.6 * k)), t = this.tmp;
      t.filter = 'none';
      t.clearRect(0, 0, W, H);
      t.strokeStyle = css(color);
      t.lineCap = 'round';
      const base = w * (k ? 0.42 : 1);
      for (let i = 0; i < q.length - 1; i++) {
        const u = i / Math.max(q.length - 1, 1);
        t.lineWidth = Math.max(taper ? base * (0.68 + 0.32 * Math.sin(Math.PI * Math.min(Math.max(u, 0.08), 0.92))) : base, 1);
        t.beginPath();
        t.moveTo(...q[i]);
        t.lineTo(...q[i + 1]);
        t.stroke();
      }
      this.ctx.globalAlpha = k ? alpha * 0.5 : alpha;
      this.ctx.drawImage(t.canvas, 0, 0);
      this.ctx.globalAlpha = 1;
    }
  }

  shape(p: Pt[], color: RGB, alpha = 0.85, w = 6, jitter = 0.9) {
    this.paper(p);
    this.wash(p, color, alpha);
    this.line([...p, ...p.slice(0, 6)], w, INK, {jitter, taper: false});
  }

  dot(x: number, y: number, r: number, color: RGB, alpha = 1) { this.flat(ell(x, y, r), color, alpha); }
  glow(x: number, y: number, r: number, color: RGB, alpha = 0.6) { this.flat(ell(x, y, r), color, alpha, r * 0.35); }

  text(s: string, x: number, y: number, size: number, color: RGB = INK) {
    const c = this.ctx;
    c.font = `${size}px Comfy`;
    c.textAlign = 'center';
    c.textBaseline = 'middle';
    c.fillStyle = css(color);
    c.fillText(s, x, y);
  }

  /** A warm lamp on the page and darker edges. */
  finish() {
    const im = this.ctx.getImageData(0, 0, W, H);
    for (let y = 0; y < H; y++)
      for (let x = 0; x < W; x++) {
        const r = Math.hypot((x - W * 0.34) / W, (y - H * 0.3) / H);
        const k = Math.min(1.11, Math.max(0.6, 1.11 - 0.52 * r ** 1.4)), i = (y * W + x) * 4;
        im.data[i] *= k * 1.02;
        im.data[i + 1] *= k * 0.99;
        im.data[i + 2] *= k * 0.93;
      }
    this.ctx.putImageData(im, 0, 0);
  }

  caption(lines: string[], y = 1362) {
    const c = this.ctx;
    c.font = '600 54px Noto';
    c.textAlign = 'left';
    c.textBaseline = 'alphabetic';
    lines.forEach((s, i) => {
      const w = c.measureText(s).width, x = (W - w) / 2, yy = y + i * 96;
      c.fillStyle = 'rgba(0,0,0,0.59)';
      c.beginPath();
      c.roundRect(x - 28, yy - 14, w + 56, 92, 22);
      c.fill();
      c.fillStyle = '#fff';
      c.fillText(s, x, yy + 55);
    });
  }
}
