/* A sea of cumulus seen from an aircraft: volumetric raymarch with sun self-shadowing.
 * Built and called from sky/clouds.py.  World units are about a kilometre, z up; the cloud
 * layer sits between z = 0 and z = top.  Output is 8-bit sRGB, ready to show unchanged. */
#include <math.h>
#include <stdint.h>
#include <stdlib.h>

#define N 128 /* tiling noise volume, N^3 */
#define MASK (N - 1)

static float *SHAPE, *DETAIL, *WEATHER;

typedef struct { float x, y, z; } v3;
static inline v3 V(float x, float y, float z) { v3 r = {x, y, z}; return r; }
static inline v3 add(v3 a, v3 b) { return V(a.x + b.x, a.y + b.y, a.z + b.z); }
static inline v3 mul(v3 a, float s) { return V(a.x * s, a.y * s, a.z * s); }
static inline v3 had(v3 a, v3 b) { return V(a.x * b.x, a.y * b.y, a.z * b.z); }
static inline float dot(v3 a, v3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
static inline v3 norm(v3 a) { return mul(a, 1.0f / sqrtf(dot(a, a))); }
static inline v3 mix3(v3 a, v3 b, float t) { return add(mul(a, 1 - t), mul(b, t)); }
static inline float clamp01(float x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
static inline float smooth(float a, float b, float x) { float t = clamp01((x - a) / (b - a)); return t * t * (3 - 2 * t); }

static inline uint32_t hash3(int x, int y, int z, uint32_t s) {
    uint32_t h = (uint32_t)x * 374761393u + (uint32_t)y * 668265263u + (uint32_t)z * 2147483647u + s * 2246822519u;
    h = (h ^ (h >> 13)) * 1274126177u;
    return h ^ (h >> 16);
}
static inline float rnd(int x, int y, int z, uint32_t s) { return (hash3(x, y, z, s) & 0xffffff) / 16777216.0f; }

/* periodic value noise and Worley noise on a lattice of `p` cells across the volume */
static float vnoise(float x, float y, float z, int p, uint32_t s) {
    int ix = (int)floorf(x), iy = (int)floorf(y), iz = (int)floorf(z);
    float fx = x - ix, fy = y - iy, fz = z - iz;
    fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); fz = fz * fz * (3 - 2 * fz);
    float c[8];
    for (int k = 0; k < 8; k++)
        c[k] = rnd((ix + (k & 1)) % p, (iy + ((k >> 1) & 1)) % p, (iz + (k >> 2)) % p, s);
    float a = c[0] + (c[1] - c[0]) * fx, b = c[2] + (c[3] - c[2]) * fx;
    float d = c[4] + (c[5] - c[4]) * fx, e = c[6] + (c[7] - c[6]) * fx;
    float u = a + (b - a) * fy, v = d + (e - d) * fy;
    return u + (v - u) * fz;
}
static float worley(float x, float y, float z, int p, uint32_t s) {
    int ix = (int)floorf(x), iy = (int)floorf(y), iz = (int)floorf(z);
    float best = 9;
    for (int a = -1; a <= 1; a++)
        for (int b = -1; b <= 1; b++)
            for (int c = -1; c <= 1; c++) {
                int cx = ix + a, cy = iy + b, cz = iz + c;
                int wx = (cx % p + p) % p, wy = (cy % p + p) % p, wz = (cz % p + p) % p;
                float dx = cx + rnd(wx, wy, wz, s) - x, dy = cy + rnd(wx, wy, wz, s + 1) - y,
                      dz = cz + rnd(wx, wy, wz, s + 2) - z;
                float d = dx * dx + dy * dy + dz * dz;
                if (d < best) best = d;
            }
    return clamp01(1 - sqrtf(best)); /* 1 at the centre of a billow */
}

static void stretch(float *v, int n) {
    float lo = 1e9f, hi = -1e9f;
    for (int i = 0; i < n; i++) { if (v[i] < lo) lo = v[i]; if (v[i] > hi) hi = v[i]; }
    for (int i = 0; i < n; i++) v[i] = (v[i] - lo) / (hi - lo);
}

void init_noise(uint32_t seed) {
    if (!SHAPE) {
        SHAPE = malloc(sizeof(float) * N * N * N);
        DETAIL = malloc(sizeof(float) * N * N * N);
        WEATHER = malloc(sizeof(float) * 1024 * 1024);
    }
#pragma omp parallel for schedule(dynamic)
    for (int z = 0; z < N; z++)
        for (int y = 0; y < N; y++)
            for (int x = 0; x < N; x++) {
                float u = (float)x / N, v = (float)y / N, w = (float)z / N;
                float billow = 0.62f * worley(u * 6, v * 6, w * 6, 6, seed + 11) + 0.26f * worley(u * 12, v * 12, w * 12, 12, seed + 21) +
                               0.12f * worley(u * 24, v * 24, w * 24, 24, seed + 31);
                float soft = 0.6f * vnoise(u * 5, v * 5, w * 5, 5, seed + 41) + 0.28f * vnoise(u * 10, v * 10, w * 10, 10, seed + 42) +
                             0.12f * vnoise(u * 20, v * 20, w * 20, 20, seed + 43);
                SHAPE[(z * N + y) * N + x] = 0.72f * billow + 0.28f * soft;
                DETAIL[(z * N + y) * N + x] = 0.55f * worley(u * 10, v * 10, w * 10, 10, seed + 51) +
                                              0.3f * worley(u * 20, v * 20, w * 20, 20, seed + 61) +
                                              0.15f * worley(u * 40, v * 40, w * 40, 40, seed + 71);
            }
    stretch(SHAPE, N * N * N);
    stretch(DETAIL, N * N * N);
#pragma omp parallel for
    for (int y = 0; y < 1024; y++)
        for (int x = 0; x < 1024; x++) {
            float u = x / 1024.0f, v = y / 1024.0f, s = 0, a = 0.55f;
            for (int o = 0, p = 7; o < 5; o++, p *= 2, a *= 0.55f) s += a * vnoise(u * p, v * p, 0.5f, p, seed + 81 + o);
            WEATHER[y * 1024 + x] = 0.7f * s + 0.3f * worley(u * 11, v * 11, 0.5f, 11, seed + 97);
        }
    stretch(WEATHER, 1024 * 1024);
}

static inline float tri(const float *t, float x, float y, float z) { /* x,y,z in tiles */
    x *= N; y *= N; z *= N;
    int ix = (int)floorf(x), iy = (int)floorf(y), iz = (int)floorf(z);
    float fx = x - ix, fy = y - iy, fz = z - iz;
    int x0 = ix & MASK, x1 = (ix + 1) & MASK, y0 = (iy & MASK) * N, y1 = ((iy + 1) & MASK) * N;
    int z0 = (iz & MASK) * N * N, z1 = ((iz + 1) & MASK) * N * N;
    float a = t[z0 + y0 + x0] + (t[z0 + y0 + x1] - t[z0 + y0 + x0]) * fx;
    float b = t[z0 + y1 + x0] + (t[z0 + y1 + x1] - t[z0 + y1 + x0]) * fx;
    float c = t[z1 + y0 + x0] + (t[z1 + y0 + x1] - t[z1 + y0 + x0]) * fx;
    float d = t[z1 + y1 + x0] + (t[z1 + y1 + x1] - t[z1 + y1 + x0]) * fx;
    float u = a + (b - a) * fy, v = c + (d - c) * fy;
    return u + (v - u) * fz;
}
static inline float weather(float x, float y) {
    x *= 1024; y *= 1024;
    int ix = (int)floorf(x), iy = (int)floorf(y);
    float fx = x - ix, fy = y - iy;
    int x0 = ix & 1023, x1 = (ix + 1) & 1023, y0 = (iy & 1023) << 10, y1 = ((iy + 1) & 1023) << 10;
    float a = WEATHER[y0 + x0] + (WEATHER[y0 + x1] - WEATHER[y0 + x0]) * fx;
    float b = WEATHER[y1 + x0] + (WEATHER[y1 + x1] - WEATHER[y1 + x0]) * fx;
    return a + (b - a) * fy;
}

/* Parameter block: keep in step with clouds.py (NAMES). */
enum {
    CAMX, CAMY, CAMZ, FX, FY, FZ, RX, RY, RZ, UX, UY, UZ, TANV, SUNX, SUNY, SUNZ,
    COVER, TOP, THICK, SHAPESCALE, DETAILAMT, WEATHERSCALE, HAZE,
    ZENR, ZENG, ZENB, MIDR, MIDG, MIDB, HORR, HORG, HORB,
    SUNR, SUNG, SUNB, AMBR, AMBG, AMBB, SHAR, SHAG, SHAB, SEAR, SEAG, SEAB,
    SUNGLOW, SUNDISC, EXPOSURE, DRIFTX, DRIFTY, NPAR
};

static float density(const float *P, v3 p, int fine) {
    if (p.z < 0 || p.z > P[TOP]) return 0;
    float x = p.x + P[DRIFTX], y = p.y + P[DRIFTY];
    float w = weather(x / P[WEATHERSCALE], y / P[WEATHERSCALE]);
    float cov = smooth(1 - P[COVER] - 0.18f, 1 - P[COVER] + 0.30f, w);
    if (cov <= 0) return 0;
    float height = P[TOP] * (0.28f + 0.72f * cov); /* thicker weather, taller heap */
    float h = p.z / height;
    if (h > 1) return 0;
    float profile = smooth(0.0f, 0.12f, h) * (1 - smooth(0.45f, 1.0f, h));
    float s = P[SHAPESCALE];
    float base = tri(SHAPE, x / s, y / s, p.z / s);
    float d = base - (1 - cov * profile);
    if (d <= -0.05f) return 0;
    d = clamp01(d / (cov * profile + 0.05f));
    if (fine) {
        float e = tri(DETAIL, x / (s * 0.29f), y / (s * 0.29f), p.z / (s * 0.29f));
        d = clamp01(d - (1 - e) * P[DETAILAMT] * (1 - 0.6f * d));
    }
    return d * P[THICK];
}

static inline float hg(float mu, float g) { float g2 = g * g; return (1 - g2) / (4 * 3.14159265f * powf(1 + g2 - 2 * g * mu, 1.5f)); }

static v3 sky(const float *P, v3 d) {
    v3 zen = V(P[ZENR], P[ZENG], P[ZENB]), mid = V(P[MIDR], P[MIDG], P[MIDB]), hor = V(P[HORR], P[HORG], P[HORB]);
    float el = d.z > 0 ? d.z : 0;
    v3 c = mix3(hor, mid, smooth(0.0f, 0.11f, el));
    c = mix3(c, zen, smooth(0.08f, 0.5f, el));
    v3 s = V(P[SUNX], P[SUNY], P[SUNZ]);
    float mu = clamp01(dot(d, s));
    v3 sc = V(P[SUNR], P[SUNG], P[SUNB]);
    c = add(c, mul(sc, P[SUNGLOW] * (0.22f * powf(mu, 6) + 0.5f * powf(mu, 40))));
    c = add(c, mul(sc, P[SUNDISC] * (smooth(0.99955f, 0.99985f, mu) * 3.0f + 0.9f * powf(mu, 600))));
    return c;
}

static inline float film(float x) { /* gentle shoulder: leaves midtones as set, rolls off highlights */
    if (x <= 0.75f) return x < 0 ? 0 : x;
    return 0.75f + 0.25f * (1 - expf(-(x - 0.75f) / 0.25f));
}

void render(const float *P, int W, int H, int samples, uint8_t *out) {
    v3 cam = V(P[CAMX], P[CAMY], P[CAMZ]), f = V(P[FX], P[FY], P[FZ]), r = V(P[RX], P[RY], P[RZ]), u = V(P[UX], P[UY], P[UZ]);
    v3 sun = V(P[SUNX], P[SUNY], P[SUNZ]);
    v3 sc = V(P[SUNR], P[SUNG], P[SUNB]), amb = V(P[AMBR], P[AMBG], P[AMBB]), sha = V(P[SHAR], P[SHAG], P[SHAB]);
    v3 sea = V(P[SEAR], P[SEAG], P[SEAB]);
    float tv = P[TANV], th = tv * W / H, pix = 2 * tv / H;
#pragma omp parallel for schedule(dynamic, 2)
    for (int j = 0; j < H; j++)
        for (int i = 0; i < W; i++) {
            v3 acc = V(0, 0, 0);
            for (int k = 0; k < samples; k++) {
                float ox = samples > 1 ? rnd(i, j, k, 5) : 0.5f, oy = samples > 1 ? rnd(i, j, k, 6) : 0.5f;
                float sx = (2 * (i + ox) / W - 1) * th, sy = (1 - 2 * (j + oy) / H) * tv;
                v3 d = norm(add(f, add(mul(r, sx), mul(u, sy))));
                v3 bg = sky(P, d);
                if (d.z < 0) { /* far below the clouds: sea in haze */
                    float t = fmaxf((cam.z + 2.5f) / -d.z, 0);
                    float fog = 1 - expf(-t / (P[HAZE] * 0.8f));
                    v3 under = mix3(sea, V(P[HORR], P[HORG], P[HORB]), fog);
                    bg = mix3(bg, under, smooth(0.0f, 0.012f, -d.z));
                }
                /* the part of the ray inside the layer */
                float t0 = 0, t1 = 0;
                if (fabsf(d.z) > 1e-5f && !(cam.z < 0 && d.z < 0.004f)) {
                    float a = (0 - cam.z) / d.z, b = (P[TOP] - cam.z) / d.z;
                    t0 = a < b ? a : b; t1 = a < b ? b : a;
                    if (t0 < 0) t0 = 0;
                    if (t1 > 220) t1 = 220;
                }
                float T = 1, wsum = 0, dist = 0;
                v3 col = V(0, 0, 0);
                if (t1 > t0) {
                    float jit = rnd(i, j, k, 9);
                    float t = t0, step = 0;
                    t += jit * fmaxf(0.025f, 0.006f * t0);
                    float mu = dot(d, sun);
                    float phase = 4 * 3.14159265f * (0.72f * hg(mu, -0.12f) + 0.28f * hg(mu, 0.55f));
                    while (t < t1 && T > 0.012f) {
                        step = fmaxf(0.025f, 0.006f * t);
                        v3 p = add(cam, mul(d, t));
                        float rough = density(P, p, 0);
                        if (rough <= 0) { t += step * 1.6f; continue; }
                        float den = density(P, p, t * pix < 0.12f);
                        if (den > 0) {
                            float od = 0, ls = 0.05f, lt = 0;
                            for (int l = 0; l < 7; l++) {
                                lt += ls;
                                od += density(P, add(p, mul(sun, lt - 0.5f * ls)), l < 3) * ls;
                                ls *= 1.55f;
                            }
                            float direct = expf(-od * 1.0f) * 0.82f + expf(-od * 0.18f) * 0.18f;
                            float powder = 1 - 0.45f * expf(-den * 0.55f);
                            float hr = clamp01(p.z / P[TOP] * 1.25f);
                            v3 light = add(mul(sc, direct * phase * powder), mix3(sha, amb, hr));
                            float a = 1 - expf(-den * step);
                            col = add(col, mul(light, a * T));
                            dist += t * a * T; wsum += a * T;
                            T *= 1 - a;
                        }
                        t += step;
                    }
                }
                if (T < 0.012f) T = 0;
                float alpha = 1 - T;
                if (wsum > 0) { /* aerial perspective on what the cloud covers */
                    float md = dist / wsum;
                    float fog = 1 - expf(-powf(md / P[HAZE], 1.35f));
                    v3 hz = sky(P, norm(V(d.x, d.y, fmaxf(d.z, 0.004f))));
                    col = mix3(mul(col, 1 / fmaxf(alpha, 1e-4f)), hz, fog);
                    col = mul(col, alpha);
                }
                v3 c = add(col, mul(bg, 1 - alpha));
                acc = add(acc, c);
            }
            acc = mul(acc, P[EXPOSURE] / samples);
            float dith = (rnd(i, j, 0, 77) - 0.5f) / 255.0f;
            float rgb[3] = {acc.x, acc.y, acc.z};
            for (int c = 0; c < 3; c++) out[(j * W + i) * 3 + c] = (uint8_t)(clamp01(film(rgb[c]) + dith) * 255 + 0.5f);
        }
}
