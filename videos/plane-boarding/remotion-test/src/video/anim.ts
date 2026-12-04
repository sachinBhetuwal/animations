// Timing helpers: easing, beat and word times from the voice, sim playback with interpolation.
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const smooth = (a: number, b: number, t: number) => { const k = clamp((t - a) / (b - a)); return k * k * (3 - 2 * k); };
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
export const easeOut = (a: number, b: number, t: number) => 1 - Math.pow(1 - clamp((t - a) / (b - a)), 3);

/** Time (s) a word starts in a beat: first match of `text` (case-insensitive, punctuation ignored) after `from`. */
export function word(beats: any[], beat: string, text: string, nth = 0): number {
  const b = beats.find((x) => x.beat === beat);
  const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9']/g, '');
  const hits = b.words.filter((w: any) => norm(w[0]) === norm(text));
  if (!hits.length) throw new Error(`no word ${text} in ${beat}`);
  return hits[Math.min(nth, hits.length - 1)][1];
}
export const beatStart = (beats: any[], id: string) => beats.find((x) => x.beat === id).start;

export const REAL = {btf: 414, random: 284, steffen: 216} as const;
export type Meth = keyof typeof REAL;
/** The sim tick for a race clock reading (real seconds). */
export const tickAt = (sim: any, m: Meth, real: number) => clamp(real / REAL[m], 0, 1) * (sim[m].ticks.length - 1);
export const clockText = (sec: number) => `${Math.floor(sec / 60)}:${String(Math.floor(sec % 60)).padStart(2, '0')}`;

/** Everyone's state at a fractional tick: positions eased between ticks, state from the nearer tick. */
export function simAt(sim: any, m: Meth, tick: number): Record<string, any[]> {
  const T = sim[m].ticks, i = Math.floor(clamp(tick, 0, T.length - 1)), j = Math.min(i + 1, T.length - 1);
  const k = tick - i, ke = k * k * (3 - 2 * k);
  const a = T[i], b = T[j], out: Record<string, any[]> = {};
  for (const id in a) {
    const p = a[id], q = b[id] ?? p;
    if (p[2] === 'queue' && q[2] === 'queue') out[id] = [0, 0, 'queue', 0, lerp(p[4], q[4], ke)];
    else if (p[2] === 'queue' && q[2] !== 'queue') out[id] = [q[0], q[1] + (1 - ke) * 0.6, q[2] === 'stow' ? 'walk' : q[2], 0, 0, 'entering'];
    else {
      const st = k < 0.5 ? p[2] : q[2];
      out[id] = [lerp(p[0], q[0], ke), lerp(p[1], q[1], ke), st === 'sit' && p[2] !== 'sit' ? 'walk' : st, q[3] || p[3], q[2] === 'stow' ? q[4] : p[4]];
      if (p[2] !== 'sit' && q[2] === 'sit' && k > 0.85) out[id][2] = 'sit';
    }
  }
  return out;
}
