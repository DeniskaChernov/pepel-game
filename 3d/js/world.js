// Мир: план местности, рельеф, дороги, растительность, здания, столкновения. Детерминирован: один и тот же при каждом запуске.
import * as THREE from 'three';
import * as Rooms from './rooms.js';
import { biome } from './lands.js';
import * as Facade from './facade.js';
import { NOTES } from './data.js';
import { KIT, U, GRADE, part, mat, worldMat, image , ENV, NOISE, depthOf, LITE, FAST, Std, OWNV, ANISO, light } from './gfx.js';

export { EXITS, METRO } from './plan.js';
import { SIZE, HALF, SPAWN, ROADS, TRAILS, SITES, FIRES, LAKES, WATER_Y, DECO, BUS, PARK, AREAS, RAIL_GAPS, RAIL_END, TOWNS, REG, FAR, under, inTown, rng, mood } from './plan.js';
export * from './plan.js';
import { STATES } from './lands.js';
const hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const vnoise = (x, y) => { const i = Math.floor(x), j = Math.floor(y); let f = x - i, g = y - j; f = f * f * (3 - 2 * f); g = g * g * (3 - 2 * g); const a = hash(i, j), b = hash(i + 1, j), c = hash(i, j + 1), d = hash(i + 1, j + 1); return a + (b - a) * f + (c - a) * g + (a - b - c + d) * f * g; };
const fbm = (x, y) => vnoise(x, y) * .55 + vnoise(x * 2.1 + 7, y * 2.1) * .3 + vnoise(x * 4.3, y * 4.3 + 3) * .15;
const ss = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };

// ---------- маски (0,5 м на точку): R асфальт, G плитка, B грунт; вторая — «плоско» ----------
const RES = 1600, toPx = v => (v + HALF) * RES / SIZE;
let mask, flat, splatCanvas, splat, base, splatTex;
function smoothPts(pts, step = 3) { const c = new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(p[0], 0, p[1])), false, 'centripetal'), n = Math.max(2, Math.round(c.getLength() / step)); return c.getSpacedPoints(n).map(p => [p.x, p.z]); }
export const roads = ROADS.map(([w, town, p, run]) => ({ w, town, run, p: smoothPts(p) })), trails = TRAILS.map(p => smoothPts(p, 4));
/** Готовые маски из tex/mask.webp и tex/flat.webp: рисовать их на телефоне долго (30 с), а размытия в Safari нет. Печёт tools/bake.py */
let baked; export const loadMasks = async () => { if (!FAR && !/[?&]bake/.test(location.search)) baked = await Promise.all([image('tex/mask.webp'), image('tex/flat.webp')]); };
const copyOf = im => { const c = document.createElement('canvas'); c.width = c.height = RES; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); return [c, g, g.getImageData(0, 0, RES, RES).data]; };
function useMasks([m, fl]) { const F = copyOf(fl)[2]; [splatCanvas, splat, mask] = copyOf(m); splat.lineCap = splat.lineJoin = 'round'; splat.globalCompositeOperation = 'lighter'; base = m; flat = new Uint8Array(RES * RES); for (let i = 0; i < flat.length; i++) flat[i] = F[i * 4]; baked = null; }
/** Маски дальних краёв считаются на месте, без размытия холста: по расстоянию до дорог и площадок. Доли секунды вместо 30 с */
function paintFar() {
  const K = RES / SIZE, M = mask = new Uint8ClampedArray(RES * RES * 4), F = flat = new Uint8Array(RES * RES); for (let i = 3; i < M.length; i += 4) M[i] = 255;
  const put = (ch, v) => ch < 0 ? (o, k) => { if (F[o] < v * k) F[o] = v * k; } : (o, k) => { const q = o * 4 + ch; if (M[q] < v * k) M[q] = v * k; };
  const area = (x0, x1, z0, z1, f) => { const a = Math.max(0, Math.floor(toPx(x0))), b = Math.min(RES - 1, Math.ceil(toPx(x1))), c = Math.max(0, Math.floor(toPx(z0))), d = Math.min(RES - 1, Math.ceil(toPx(z1))); for (let j = c; j <= d; j++) for (let i = a; i <= b; i++) f(j * RES + i, i / K - HALF, j / K - HALF); };
  const line = (pts, r0, r1, ...P) => { for (let i = 1; i < pts.length; i++) { const [ax, az] = pts[i - 1], [bx, bz] = pts[i], dx = bx - ax, dz = bz - az, L = dx * dx + dz * dz || 1, r2 = r1 * r1; area(Math.min(ax, bx) - r1, Math.max(ax, bx) + r1, Math.min(az, bz) - r1, Math.max(az, bz) + r1, (o, x, z) => { const t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / L)), ex = ax + dx * t - x, ez = az + dz * t - z, q = ex * ex + ez * ez; if (q < r2) { const k = 1 - ss(r0, r1, Math.sqrt(q)); for (const p of P) p(o, k); } }); } };
  const rect = (x, z, w, d, a, b, ...P) => { const s = Math.sin(a * Math.PI / 180), k = Math.cos(a * Math.PI / 180), R = Math.hypot(w, d) / 2 + b; area(x - R, x + R, z - R, z + R, (o, X, Z) => { const ex = X - x, ez = Z - z, q = Math.max(Math.abs(ex * k - ez * s) - w / 2, Math.abs(ex * s + ez * k) - d / 2); if (q < b) for (const p of P) p(o, 1 - ss(-b, b, q)); }); };
  const every = (p, n) => p.filter((_, i) => i % n === 0 || i === p.length - 1);
  for (const r of roads) { const p2 = every(r.p, 2); line(p2, r.w / 2 + 2, r.w / 2 + 17, put(-1, 255)); r.town ? line(p2, r.w / 2 + 2.9, r.w / 2 + 3.6, put(1, 255)) : line(r.p, r.w / 2, r.w / 2 + 2.6, put(2, 192)); line(r.p, r.w / 2 - .3, r.w / 2 + .35, put(0, 255)); }
  for (const t of trails) { line(t, .3, 2.2, put(2, 170)); line(every(t, 2), 2, 9, put(-1, 119)); }
  for (const [, type, x, z, a, , , late] of SITES) { if (late) continue; if (under(z)) continue; const m = KIT[type], w = m.w + 5, d = m.d + 5, gas = type === 'gas', o = gas ? 7 : 2.5, s = Math.sin(a * Math.PI / 180), k = Math.cos(a * Math.PI / 180), hard = inTown(x, z) && !/house|dacha|adobe/.test(type) || /gas|warehouse|garage|clinic|station|shop|diner|hangar|firest|school|barracks|bar$|sky|metro/.test(type); rect(x, z, w + 14, d + 14, a, 6, put(-1, 255)); rect(x + s * o, z + k * o, w + (gas ? 14 : 2), d + (gas ? 14 : 4), a, 2, put(hard ? 1 : 2, hard ? 216 : 176)); }
  for (const [x, z, w, d] of FAR.plaza || []) { rect(x, z, w, d, 0, 2, put(1, 208)); rect(x, z, w + 12, d + 12, 0, 6, put(-1, 255)); } if (FAR.metro) for (const t of TOWNS) rect((t[0] + t[1]) / 2, (t[2] + t[3]) / 2, t[1] - t[0] - 24, t[3] - t[2] - 24, 0, 6, put(1, 108));
  for (const t of TOWNS) rect((t[0] + t[1]) / 2, (t[2] + t[3]) / 2, t[1] - t[0], t[3] - t[2], 0, 14, put(-1, 200)); for (const [n, x, z, a = 0] of DECO) if (KIT[n] && (KIT[n].sz[1] > 4 && !/palm|mesa|cactus/.test(n) || /plane|heli|tank/.test(n))) rect(x, z, 14, 14, a, 5, put(-1, 255)); rect(SPAWN.x, SPAWN.z, 10, 10, 0, 8, put(-1, 255));
  [splatCanvas, base] = [0, 0].map(() => { const c = document.createElement('canvas'); c.width = c.height = RES; return c; }); splat = splatCanvas.getContext('2d', { willReadFrequently: true }); splat.putImageData(new ImageData(M, RES, RES), 0, 0); base.getContext('2d').drawImage(splatCanvas, 0, 0); splat.lineCap = splat.lineJoin = 'round'; splat.globalCompositeOperation = 'lighter';
}
function paintMasks() {
  const mk = () => { const c = document.createElement('canvas'); c.width = c.height = RES; const g = c.getContext('2d', { willReadFrequently: true }); g.lineCap = g.lineJoin = 'round'; return [c, g]; }, [c, g] = mk(), [cf, f] = mk(), K = RES / SIZE;
  g.fillStyle = f.fillStyle = '#000'; g.fillRect(0, 0, RES, RES); f.fillRect(0, 0, RES, RES); g.globalCompositeOperation = f.globalCompositeOperation = 'lighter';
  const line = (q, pts, w, col, blur = 0) => { q.filter = blur ? `blur(${blur}px)` : 'none'; q.strokeStyle = col; q.lineWidth = w * K; q.beginPath(); pts.forEach((p, i) => q[i ? 'lineTo' : 'moveTo'](toPx(p[0]), toPx(p[1]))); q.stroke(); };
  const rect = (q, x, z, w, d, a, col, blur = 0) => { q.save(); q.filter = blur ? `blur(${blur}px)` : 'none'; q.translate(toPx(x), toPx(z)); q.rotate(-a * Math.PI / 180); q.fillStyle = col; q.fillRect(-w * K / 2, -d * K / 2, w * K, d * K); q.restore(); };
  for (const r of roads) { if (r.town) line(g, r.p, r.w + 6.4, '#00ff00', .8); else line(g, r.p, r.w + 2.6, '#0000c0', 2); line(f, r.p, r.w + 22, '#fff', 10); }
  for (const r of roads) line(g, r.p, r.w, '#ff0000', .6);
  for (const t of trails) { line(g, t, 2.2, '#0000aa', 2); line(f, t, 9, '#777', 7); }
  for (const [, type, x, z, a, , , late] of SITES) { if (late) continue; const m = KIT[type], town = inTown(x, z) && !/house|dacha/.test(type), w = m.w + 5, d = m.d + 5; rect(f, x, z, w + 14, d + 14, a, '#fff', 8); const s = Math.sin(a * Math.PI / 180), k = Math.cos(a * Math.PI / 180), o = type === 'gas' ? 7 : 2.5; rect(g, x + s * o, z + k * o, w + (type === 'gas' ? 14 : 2), d + (type === 'gas' ? 14 : 4), a, town || /gas|warehouse|garage|clinic|station|shop|diner|hangar|firest|school|barracks|bar$/.test(type) ? '#00d800' : '#0000b0', 3); }
  rect(g, 150, 128, 60, 30, 0, '#00e000', 4); rect(f, 150, 130, 80, 60, 0, '#fff', 8); rect(g, 176, -186, 70, 26, 0, '#00e000', 5); rect(f, 176, -196, 90, 60, 0, '#fff', 8); line(f, [[-60, -154.5], [RAIL_END + 4, -154.5]], 26, '#fff', 8); line(g, [[-60, -152], [RAIL_END + 4, -152]], 6.5, '#0000ff', 2); line(g, [[-48, -157.6], [-12, -157.6]], 6, '#0000ff', 2); line(g, [[72, -157.6], [144, -157.6]], 6, '#0000ff', 2); rect(g, 52, -143, 62, 8, 0, '#00ff00', 1); rect(f, 60, 30, 330, 210, 0, '#666', 30); rect(f, -60, 134, 90, 90, 0, '#777', 14);
  rect(f, 388, 16, 190, 250, 0, '#888', 30); rect(f, 350, -362, 260, 70, 0, '#fff', 14); rect(g, 350, -362, 190, 12, 0, '#00e000', 3); rect(f, 366, 350, 120, 150, 0, '#999', 20); rect(g, 366, 356, 84, 70, 0, '#00c000', 8); rect(f, 22, 346, 160, 110, 0, '#999', 20); rect(f, -350, 372, 50, 110, 0, '#fff', 12); rect(g, -368, 370, 30, 96, 0, '#00e000', 5); rect(f, -350, -342, 90, 90, 0, '#aaa', 16); rect(g, -350, -350, 60, 44, 0, '#0000d0', 8); rect(f, -396, -72, 60, 70, 0, '#fff', 12); rect(g, -396, -68, 34, 36, 0, '#00b000', 5); rect(f, -196, 230, 80, 80, 0, '#aaa', 14); rect(g, -204, 226, 26, 34, 0, '#0000d0', 5); rect(f, -60, -338, 110, 60, 0, '#888', 12); rect(g, (PARK[0] + PARK[1]) / 2, (PARK[2] + PARK[3]) / 2, PARK[1] - PARK[0], PARK[3] - PARK[2], 0, '#00d000', 3);
  for (const [n, x, z, a = 0] of DECO) if (KIT[n].sz[1] > 4 || /plane|heli|tank/.test(n)) rect(f, x, z, 14, 14, a, '#fff', 8);
  const s = f.createRadialGradient(toPx(SPAWN.x), toPx(SPAWN.z), 0, toPx(SPAWN.x), toPx(SPAWN.z), 26); s.addColorStop(0, '#fff'); s.addColorStop(1, '#0000'); f.filter = 'none'; f.fillStyle = s; f.fillRect(toPx(SPAWN.x) - 30, toPx(SPAWN.z) - 30, 60, 60);
  window.MASKS = [c.toDataURL('image/png'), cf.toDataURL('image/png')]; mask = g.getImageData(0, 0, RES, RES).data; const F = f.getImageData(0, 0, RES, RES).data; flat = new Uint8Array(RES * RES); for (let i = 0; i < flat.length; i++) flat[i] = F[i * 4]; splatCanvas = c; splat = g; cf.width = cf.height = 1; base = document.createElement('canvas'); base.width = base.height = RES; base.getContext('2d').drawImage(c, 0, 0);
}
/** Дороги, тропы и площади игрока рисуются прямо в покрытие. all — перерисовать с нуля (после сноса) */
const PAVE = { road: [4.4, '#ff0000', 1.2], path: [2, '#0000e0', 0], plaza: [3.4, '#00ff00', 0] }, look = p => p.id === 'path' && p.l > 1 ? [2.3, '#00ff00', 0] : PAVE[p.id];
export function pave(list, all) {
  if (all) { splat.globalCompositeOperation = 'copy'; splat.drawImage(base, 0, 0); splat.globalCompositeOperation = 'lighter'; } else if (!list.length) return; const K = RES / SIZE, B = all ? [0, 0, RES, RES] : [1e9, 1e9, -1e9, -1e9];
  const strip = (p, w, l, col, blur) => { splat.save(); splat.translate(toPx(p.x), toPx(p.z)); splat.rotate(-p.a); splat.fillStyle = col; splat.globalAlpha = 1 / 3; for (const e of [-blur, 0, blur]) splat.fillRect(-l * K / 2, -w * K / 2 - e, l * K, w * K + 2 * e); splat.restore(); };
  for (const p of list) if (look(p)[2]) strip(p, look(p)[0] + 2 * look(p)[2], 3.4, '#0000a0', 1.2); for (const p of list) { strip(p, look(p)[0], 3.5, look(p)[1], .5); if (!all) { B[0] = Math.min(B[0], toPx(p.x) - 9); B[1] = Math.min(B[1], toPx(p.z) - 9); B[2] = Math.max(B[2], toPx(p.x) + 9); B[3] = Math.max(B[3], toPx(p.z) + 9); } }
  const x0 = Math.max(0, B[0] | 0), z0 = Math.max(0, B[1] | 0), w = Math.min(RES, Math.ceil(B[2])) - x0, h = Math.min(RES, Math.ceil(B[3])) - z0, d = splat.getImageData(x0, z0, w, h).data; for (let j = 0; j < h; j++) mask.set(d.subarray(j * w * 4, (j + 1) * w * 4), ((z0 + j) * RES + x0) * 4); splatTex.needsUpdate = true;
}
const px1 = (x, z) => { const u = Math.min(RES - 1.01, Math.max(0, toPx(x))), v = Math.min(RES - 1.01, Math.max(0, toPx(z))), i = u | 0, j = v | 0, f = u - i, g = v - j, o = j * RES + i; return ((flat[o] * (1 - f) + flat[o + 1] * f) * (1 - g) + (flat[o + RES] * (1 - f) + flat[o + RES + 1] * f) * g) / 255; };
const px = (arr, x, z, ch) => { const u = Math.min(RES - 1.01, Math.max(0, toPx(x))), v = Math.min(RES - 1.01, Math.max(0, toPx(z))), i = u | 0, j = v | 0, f = u - i, g = v - j, q = (a, b) => arr[(b * RES + a) * 4 + ch]; return ((q(i, j) * (1 - f) + q(i + 1, j) * f) * (1 - g) + (q(i, j + 1) * (1 - f) + q(i + 1, j + 1) * f) * g) / 255; };
/** Насколько быстрее идти по дороге: асфальт, плитка, гравий */
/** Лёд на озёрах: on ставит yard.js */
export const ice = { on: 0 };
export const pace = (x, z) => px(mask, x, z, 0) > .4 ? 1.3 : px(mask, x, z, 1) > .4 ? 1.25 : px(mask, x, z, 2) > .55 ? 1.2 : 1;
export const ground = (x, z) => ({ road: px(mask, x, z, 0), slab: px(mask, x, z, 1), dirt: px(mask, x, z, 2) });
export const isFree = (x, z, m = .12) => px(mask, x, z, 0) < m && px(mask, x, z, 1) < m && px(mask, x, z, 2) < m + .15;
const AREA0 = FAR ? [] : AREAS.filter(a => !/sev|new/.test(a[0]));
const wild = (x, z) => ss(.42, .56, fbm(x * .013 + 40, z * .013 + 9) + (x < 20 ? .1 : -.02) - (Math.hypot(x - SPAWN.x, z - SPAWN.z) < 9 ? 1 : 0) - (inTown(x, z) ? .5 : 0) - AREA0.reduce((a, q) => a + ((x - q[3]) ** 2 + (z - q[4]) ** 2 < (q[5] * .85) ** 2 ? .3 : 0), 0));
/** Вода ли это: низины вне озёр сухие */
/** Настилы мостов и пристаней: { x, z, s, k, hw, hd, y }. cell — подвал, в котором сейчас герой */
export const piped = [], decks = [], cell = { on: 0, x: 0, z: 0, w: 0, d: 0 }, onDeck = (x, z) => decks.length ? decks.find(q => { const dx = x - q.x, dz = z - q.z; return Math.abs(dx * q.k - dz * q.s) < q.hw && Math.abs(dx * q.s + dz * q.k) < q.hd; }) : undefined;
export const inLake = (x, z) => !onDeck(x, z) && lake(x, z), lake = (x, z) => heightAt(x, z) < WATER_Y + .3 && (FAR?.sea ? !under(z) : 0) || heightAt(x, z) < WATER_Y + .3 && LAKES.some(([a, b, r, k]) => Math.hypot((x - a) * k, z - b) < r * 1.38);
const pads = [];
// ---------- рельеф дальних краёв: большие холмы вдали от домов, берега островов, конус вулкана ----------
const SEA = FAR?.sea, V = FAR?.volc, GN = 125, lerp = (a, b, k) => a + (b - a) * k;
const big = FAR && (() => { const A = new Float32Array(GN * GN); for (let j = 0; j < GN; j++) for (let i = 0; i < GN; i++) { const x = (i - 62) * 8, z = (j - 62) * 8; let c = 1; for (const q of SITES) if (!q[7] && !under(q[3])) c = Math.min(c, ss(13, 74, Math.hypot(q[2] - x, q[3] - z))); for (const [a, b, q, k] of LAKES) c = Math.min(c, ss(q * 1.1, q * 1.1 + 50, Math.hypot((x - a) * k, z - b))); A[j * GN + i] = c * FAR.hill * Math.max(0, (vnoise(x * .0085 + 5, z * .0085 + 2) - .36) * 1.5 + (vnoise(x * .021, z * .021 + 9) - .5) * .5); } return A; })();
const hills = (x, z) => { const u = Math.min(GN - 1.01, Math.max(0, x / 8 + 62)), v = Math.min(GN - 1.01, Math.max(0, z / 8 + 62)), i = u | 0, j = v | 0, o = j * GN + i; return lerp(lerp(big[o], big[o + 1], u - i), lerp(big[o + GN], big[o + GN + 1], u - i), v - j); };
const landAt = (x, z) => { let q = 0; const n = vnoise(x * .028, z * .028) - .5, m = (vnoise(x * .11, z * .11) - .5) * 6; for (const [a, b, R, k] of SEA) q = Math.max(q, 1 - ss(R - 9, R + 7, Math.hypot((x - a) * k, z - b) + n * Math.min(28, R * .22) + m)); return q; };
function farHeight(x, z, f) {
  let lk = 0; for (const [a, b, q, k] of LAKES) { const d = Math.hypot((x - a) * k, z - b); if (d < q * 1.4) lk = Math.max(lk, 1 - ss(q * .55, q * 1.25, d + (vnoise(x * .08, z * .08) - .5) * 9)); }
  let h = ((fbm(x * .016, z * .016) - .3) * 5 + (vnoise(x * .11, z * .11) - .5) * .7) * (1 - Math.min(1, f * 1.1)) + hills(x, z); h = h * (1 - lk) - 3.4 * lk;
  if (V) { const d = Math.hypot(x - V.x, z - V.z), k = 1 - d / V.r; if (k > 0) { h += V.h * k ** 1.3 + (vnoise(x * .06, z * .06) - .5) * 26 * k * (1 - k); if (d < V.cr * 1.7) h = lerp(V.h * .7, h, ss(V.cr * .85, V.cr * 1.7, d)); } }
  if (SEA) h = lerp(-5, Math.max(h, .1) + .15, Math.max(landAt(x, z), ss(.4, .9, f))); else h += Math.max(0, Math.max(Math.abs(x), Math.abs(z)) - HALF + 18) * .16 * (1 - f); return h;
}
/** Лава: клетки по 2 м, в которых горячо */
const hot = V && new Uint8Array(480 * 480), rivers = (FAR?.lava || []).map(p => smoothPts(p, 3)); export const lavaAt = (x, z) => hot ? hot[(Math.floor(z / 2) + 240) * 480 + Math.floor(x / 2) + 240] || 0 : 0;
export function heightAt(x, z) {
  if (under(z)) return 0; if (FAR) { let h = farHeight(x, z, px1(x, z)); return onPads(x, z, h); }
  const f = px1(x, z), e = Math.max(0, Math.max(Math.abs(x), Math.abs(z)) - HALF + 18) * .16; let lk = 0; for (let i = 0; i < LAKES.length; i++) { const L = LAKES[i], r = L[2], dx = (x - L[0]) * L[3], dz = z - L[1], q = dx * dx + dz * dz; if (q < r * r * 1.9) lk = Math.max(lk, 1 - ss(r * .55, r * 1.25, Math.sqrt(q) + (vnoise(x * .08, z * .08) - .5) * 9)); }
  let h = ((fbm(x * .016, z * .016) - .36) * 9 + (vnoise(x * .11, z * .11) - .5) * .7) * (1 - Math.min(1, f * 1.1)); h = h * (1 - lk) - 3.4 * lk + e * (1 - f); return onPads(x, z, h);
}
/** Площадки домов. Под самим домом и в метре от стен решает ближайший дом, иначе насыпь соседа вылезала травой сквозь пол */
function onPads(x, z, h) { let best = 1, y = 0; for (const p of pads) { const dx = x - p.x, dz = z - p.z; if (dx * dx + dz * dz > p.R) continue; h = padded(p, x, z, h); const s = Math.max(Math.abs(dx * p.k - dz * p.s) - p.w + 1, Math.abs(dx * p.s + dz * p.k) - p.d + 1.4); if (s < best) { best = s; y = p.y; } } return best < 1 ? y : h; }
function padded(p, x, z, h) { const dx = x - p.x, dz = z - p.z; if (dx * dx + dz * dz > p.R) return h; const k = 1 - ss(0, 3.2, Math.hypot(Math.max(0, Math.abs(dx * p.k - dz * p.s) - p.w), Math.max(0, Math.abs(dx * p.s + dz * p.k) - p.d))); return h + (p.y - h) * k; }

// ---------- столкновения ----------
const CELL = 8, grid = new Map(), key = (i, j) => i * 4096 + j;
export function addCollider(c) {   // {x,z,r} или {x,z,w,d,a}
  const R = c.r || Math.hypot(c.w, c.d) / 2; c.R = R; c.cells = []; if (c.w) { c.s = Math.sin(c.a || 0); c.k = Math.cos(c.a || 0); c.box = [-c.w / 2, -c.d / 2, c.w / 2, c.d / 2]; }
  for (let i = Math.floor((c.x - R) / CELL); i <= Math.floor((c.x + R) / CELL); i++) for (let j = Math.floor((c.z - R) / CELL); j <= Math.floor((c.z + R) / CELL); j++) { const k = key(i + 512, j + 512); (grid.get(k) || grid.set(k, []).get(k)).push(c); c.cells.push(k); } if (c.wall) walls.add(c); return c;
}
export function removeCollider(c) { walls.delete(c); for (const k of c.cells || []) { const a = grid.get(k), i = a.indexOf(c); if (i >= 0) a.splice(i, 1); } c.cells = []; }
/** Все препятствия, которых касается круг */
export function around(x, z, r, fn) {
  const seen = new Set(); for (let i = Math.floor((x - r) / CELL); i <= Math.floor((x + r) / CELL); i++) for (let j = Math.floor((z - r) / CELL); j <= Math.floor((z + r) / CELL); j++) for (const c of grid.get(key(i + 512, j + 512)) || []) {
    if (c.off || seen.has(c)) continue; const dx = x - c.x, dz = z - c.z; let d; if (c.r) d = Math.hypot(dx, dz) - c.r; else { const lx = Math.abs(dx * c.k - dz * c.s) - c.w / 2, lz = Math.abs(dx * c.s + dz * c.k) - c.d / 2; d = Math.hypot(Math.max(0, lx), Math.max(0, lz)); } if (d < r) seen.add(c); }
  seen.forEach(fn);
}
export const buildings = [];
/** Стену передаём массивом: восемь отдельных чисел на вызов давали мегабайты мусора в секунду */
const pushBox = (o, r, w) => { const x0 = w[0], z0 = w[1], x1 = w[2], z1 = w[3], cx = Math.max(x0, Math.min(o.x, x1)), cz = Math.max(z0, Math.min(o.z, z1)); let dx = o.x - cx, dz = o.z - cz, d = dx * dx + dz * dz; if (d >= r * r) return false; if (d > 1e-8) { d = Math.sqrt(d); o.x = cx + dx / d * r; o.z = cz + dz / d * r; } else { const a = o.x - x0, b = x1 - o.x, c = o.z - z0, e = z1 - o.z, m = Math.min(a, b, c, e); if (m === a) o.x = x0 - r; else if (m === b) o.x = x1 + r; else if (m === c) o.z = z0 - r; else o.z = z1 + r; } return true; };
const _l = { x: 0, z: 0 };
/** Выталкивает круг (p.x, p.z, r) из препятствий. skip — свой коллайдер. Возвращает true при касании. */
export function collide(p, r, skip) {
  let hit = false; for (let it = 0; it < 2; it++) {
    for (const c of grid.get(key(Math.floor(p.x / CELL) + 512, Math.floor(p.z / CELL) + 512)) || []) {
      if (c === skip || c.off || c.gate && skip === 'me') continue; const dx = p.x - c.x, dz = p.z - c.z; if (c.r) { const R = c.r + r, d = dx * dx + dz * dz; if (d < R * R && d > 1e-8) { const q = R / Math.sqrt(d); p.x = c.x + dx * q; p.z = c.z + dz * q; hit = true; } }
      else { _l.x = dx * c.k - dz * c.s; _l.z = dx * c.s + dz * c.k; if (pushBox(_l, r, c.box)) { p.x = c.x + _l.x * c.k + _l.z * c.s; p.z = c.z - _l.x * c.s + _l.z * c.k; hit = true; } }
    }
    for (const b of cellB(p.x, p.z) || []) { const dx = p.x - b.x, dz = p.z - b.z; if (dx * dx + dz * dz > b.R * b.R) continue; b.toLocal(p.x, p.z, _l); let h = false; for (const w of b.m.walls) if (pushBox(_l, r, w)) h = true; if (h) { b.toWorld(_l.x, _l.z, p); hit = true; } }
  }
  if (cell.on && under(p.z)) { p.x = Math.max(cell.x - cell.w + r, Math.min(cell.x + cell.w - r, p.x)); p.z = Math.max(cell.z - cell.d + r, Math.min(cell.z + cell.d - r, p.z)); return hit; }
  if (under(p.z)) { const b = buildings.reduce((a, q) => q.type === 'subway' && (!a || Math.abs(q.x - p.x) < Math.abs(a.x - p.x)) ? q : a, null); if (b) { p.x = Math.max(b.x - b.m.w / 2 - 1.6, Math.min(b.x + b.m.w / 2 + 1.6, p.x)); p.z = Math.max(b.z - b.m.d / 2 + .5, Math.min(b.z + b.m.d / 2 - .5, p.z)); } return hit; }
  const lim = HALF - 8; p.x = Math.max(-lim, Math.min(lim, p.x)); p.z = Math.max(-lim, Math.min(lim, p.z));
  // рывок, толчок или редкий кадр не должны проносить сквозь тонкую стену
  if (p.cx !== undefined) { const m = (p.x - p.cx) ** 2 + (p.z - p.cz) ** 2; if (m > 1e-4 && m < 6 && cast(p.cx, p.cz, p.x, p.z, 1, skip === 'me') < 1) { p.x = p.cx; p.z = p.cz; hit = true; } } p.cx = p.x; p.cz = p.z; return hit;
}
/** Где отрезок упрётся в стену: доля пути 0…1 (1 — чисто). low: 1 — и низкие заборы, 0 — высокие стены, -1 — только здания (свои бьют через бойницы) */
export function cast(ax, az, bx, bz, low = 0, me) {
  let t = 1; const dx = bx - ax, dz = bz - az, L = Math.sqrt(dx * dx + dz * dz) / 2, mx = (ax + bx) / 2, mz = (az + bz) / 2, A = _a, D = _d;
  for (const b of buildings) { if ((b.x - mx) ** 2 + (b.z - mz) ** 2 > (b.R + L) ** 2) continue; b.toLocal(ax, az, A); D.x = dx * b.k - dz * b.s; D.z = dx * b.s + dz * b.k; for (const w of b.m.walls) if (w[2] - w[0] < .42 || w[3] - w[1] < .42) t = Math.min(t, slab(A, D, w)); }
  if (low >= 0) for (const c of walls) { if (c.wall < 2 && !low || c.gate && me || (c.x - mx) ** 2 + (c.z - mz) ** 2 > (c.R + L) ** 2) continue; const x = ax - c.x, z = az - c.z; A.x = x * c.k - z * c.s; A.z = x * c.s + z * c.k; D.x = dx * c.k - dz * c.s; D.z = dx * c.s + dz * c.k; t = Math.min(t, slab(A, D, c.box)); }
  return t;
}
const _a = {}, _d = {}, walls = new Set(), slab = (A, D, w) => {
  const x0 = w[0], z0 = w[1], x1 = w[2], z1 = w[3]; let a = 0, b = 1; if (Math.abs(D.x) < 1e-9) { if (A.x < x0 || A.x > x1) return 1; } else { const p = (x0 - A.x) / D.x, q = (x1 - A.x) / D.x; a = Math.max(a, Math.min(p, q)); b = Math.min(b, Math.max(p, q)); }
  if (Math.abs(D.z) < 1e-9) { if (A.z < z0 || A.z > z1) return 1; } else { const p = (z0 - A.z) / D.z, q = (z1 - A.z) / D.z; a = Math.max(a, Math.min(p, q)); b = Math.min(b, Math.max(p, q)); } return a <= b ? a : 1;
};
/** Есть ли прямая видимость: для выстрелов, ударов и слуха */
export const clear = (ax, az, bx, bz, low, me) => cast(ax, az, bx, bz, low, me) === 1;
const near8 = new Map(); let nearN = 0, nearL = null;   // здания по клеткам 16 м: проверка идёт сотни раз за кадр
const cellB = (x, z) => { if (buildings.length !== nearN || buildings[nearN - 1] !== nearL) { near8.clear(); nearN = buildings.length; nearL = buildings[nearN - 1]; for (const b of buildings) { const r = b.R + 1; for (let i = Math.floor((b.x - r) / 16); i <= Math.floor((b.x + r) / 16); i++) for (let j = Math.floor((b.z - r) / 16); j <= Math.floor((b.z + r) / 16); j++) { const k = key(i + 512, j + 512); (near8.get(k) || near8.set(k, []).get(k)).push(b); } } } return near8.get(key(Math.floor(x / 16) + 512, Math.floor(z / 16) + 512)); };
export const buildingAt = (x, z, pad = 0) => { const L = pad > 1 ? buildings : cellB(x, z); if (L) for (const b of L) { b.toLocal(x, z, _l); if (Math.abs(_l.x) < b.m.w / 2 + pad && Math.abs(_l.z) < b.m.d / 2 + pad) return b; } };

// ---------- здание ----------
/** Снаружи дом рисуется просто: без изнанки стен и обоев. Полный вид включается, когда вошли: на улице он стоил трети кадра */
export function skinOf(m, inn) { if (m.userData.inn === inn) return m; m.userData.inn = inn; m.side = inn ? THREE.DoubleSide : THREE.FrontSide; if (inn && !LITE) m.defines.ROOMS = 1; else delete m.defines.ROOMS; m.needsUpdate = true; return m; }
export class Building {
  constructor([id, type, x, z, deg, owner, name]) {
    Object.assign(this, { id, type, x, z, deg, owner, m: { ...KIT[type] }, fl: {}, level: 1, cond: owner ? 85 : 45 + Math.floor(hash(x, z) * 25), name: name || KIT[type].title, looted: {} }); const a = this.a = deg * Math.PI / 180; this.s = Math.sin(a); this.k = Math.cos(a); this.R = Math.hypot(this.m.w, this.m.d) / 2 + 1.2; this.y = heightAt(x, z);
    const g = this.obj = new THREE.Group(); g.position.set(x, this.y, z); g.rotation.y = a; this.mat = skinOf(worldMat({ cut: 1, std: { shadowSide: THREE.DoubleSide } }), false); this.shell = part(type, this.mat); this.roof = part(type + '_roof', this.mat); this.roof.renderOrder = -1; g.add(this.shell, this.roof); if (KIT[type + '_canopy']) { this.canopy = part(type + '_canopy', this.mat); g.add(this.canopy); } this.refresh(); g.updateMatrixWorld(true);
  }
  toLocal(x, z, o) { const dx = x - this.x, dz = z - this.z; o.x = dx * this.k - dz * this.s; o.z = dx * this.s + dz * this.k; return o; }
  toWorld(x, z, o) { o.x = this.x + x * this.k + z * this.s; o.z = this.z - x * this.s + z * this.k; return o; }
  get doors() { return this._d ||= this.m.doors.map(d => { const p = this.toWorld(d[0], d[1], {}), c = this.toWorld(0, 0, {}), out = this.toWorld(d[0] + Math.sign(d[0]) * (Math.abs(d[0]) > this.m.w / 2 - .3 ? 1.3 : 0), d[1] + Math.sign(d[1]) * (Math.abs(d[1]) > this.m.d / 2 - .3 ? 1.3 : 0), {}), inn = { x: 2 * p.x - out.x, z: 2 * p.z - out.z }; return { ...p, w: d[2], out, inn }; }); }
  /** Где обыскивать. Если у здания есть запись, а полки под неё нет, она лежит в столе */
  get spots() { if (this.at) return this._fs; if (this._s) return this._s; const L = this.m.loot, n = NOTES[this.id] && !L.some(l => l[2] === 'note') ? L.findIndex(l => l[2] === 'home' || l[2] === 'cash') : -1; return this._s = L.map((l, i) => ({ ...this.toWorld(l[0], l[1], {}), kind: i === n ? 'note' : l[2], i, b: this })); }
  /** Двор растёт с домом: сначала хлам и коробки, потом фонарь и клумбы, скамейка, столик. Только у своих зданий и только где свободно */
  court() {
    const key = this.owner === 'me' && KIT.bloom1 ? this.level + (this.est || 0) * 10 : 0; if (this.ck === key) return; this.ck = key; this.yard?.removeFromParent(); this.yard = null; if (!key) return;
    const [dx, dz] = this.m.doors[0], f = this.m.d / 2, w = this.m.w / 2, g = this.yard = new THREE.Group(), front = dz > f - .5, v = hash(this.x, this.z), x0 = front ? dx : 0, b = 'bloom' + (1 + (v * 3 | 0)), q = {};
    const lv = key % 10, est = key / 10 | 0, L = lv < 2 ? [['boxes', w - .4, f + 1, 20], ['bags', -w + .5, f + 1.1, 50], ['pallet', w + 1, 0, 80]] : [['lantern', x0 + 1.9, f + 2.2, 0], ['mailbox', x0 - 1.8, f + 2.3, 0], [b, x0 + 3, f + 1.9, 0], ...(lv > 2 ? [['bench', x0 - 3.4, f + 2.1, 0], [b, x0 - 5, f + 1.9, 90]] : []), ...(lv > 3 ? [['tub', x0 + 1.5, f + 3.4, 0], ['tub', x0 - 1.5, f + 3.4, 0], ['bloom2', x0 + 4.4, f + 2.1, 40]] : []), ...(lv > 4 ? [['picnic', w + 2, f - 1.4, 90], ['lantern', x0 - 1.9, f + 4.4, 180], ['bloom3', w + 2, f - 3.4, 0]] : [])];
    for (const [n, x, z, a] of L) { this.toWorld(x, z, q); if (Math.abs(x) > w + 2.5 || ground(q.x, q.z).road > .2 || buildingAt(q.x, q.z, .3)) continue; const m = part(n, mat(/bloom|tub/.test(n) ? 'leaf' : n === 'lantern' ? 'lit' : 'prop')); m.position.set(x, heightAt(q.x, q.z) - this.y, z); m.rotation.y = a * Math.PI / 180; g.add(m); }
    // усадьба позади дома: каждая вещь встаёт, только если место свободно
    if (est && KIT.y_beds) for (const [n, x, z, a] of [['y_fence', -1.6, -f - 6.2, 0], ['y_fence', 1.6, -f - 6.2, 0], ['y_fence', -3.3, -f - 4.6, 90], ['y_fence', 3.3, -f - 4.6, 90], ['y_fence', -3.3, -f - 1.8, 90], ['y_beds', -1.5, -f - 2.6, 0], ['y_wood', 2.7, -f - .7, 0], ...(est > 1 ? [['y_shed', 1.8, -f - 4.7, 180], ['y_coop', -1.8, -f - 5.1, 0]] : []), ...(est > 2 ? [['orchtree', -4.9, -f - 2, 0], ['orchtree', 5, -f - 3.4, 70], ['y_table', 4.8, -f - .6, 20]] : [])]) {
      this.toWorld(x, z, q); if (ground(q.x, q.z).road > .2 || buildingAt(q.x, q.z, .4) || inLake(q.x, q.z)) continue; const m = part(n, mat(n === 'orchtree' ? 'leaf' : 'prop')); m.position.set(x, heightAt(q.x, q.z) - this.y, z); m.rotation.y = a * Math.PI / 180; g.add(m); }
    this.obj.add(g); g.updateMatrixWorld(true);
  }
  refresh() {   // внешний вид по уровню и состоянию
    this.court();
    const lift = this.extra * this.sh; this._top = 0; this.fls ||= []; while (this.fls.length > this.extra) this.fls.pop().removeFromParent(); while (this.fls.length < this.extra) this.fls.push(this.storey('_fl', this.fls.length)); if (this.lift !== lift) { this.lift = lift; this.roof.position.y = lift; this.roof.updateMatrixWorld(true); }
    for (const n of [2, 3, 4, 5]) { const k = 'up' + n; if (!KIT[`${this.type}_${k}`]) continue; if (n !== 2 && n !== 4 && this[k] && this[k].position.y !== lift) { this[k].position.y = lift; this[k].updateMatrixWorld(true); } if (this.level >= n && !this[k]) { this[k] = part(`${this.type}_${k}`, this.mat); this.obj.add(this[k]); if (n !== 2 && n !== 4) this[k].position.y = lift; this[k].updateMatrixWorld(true); } else if (this.level < n && this[k]) { this[k].removeFromParent(); this[k] = null; } }
    const u = this.mat.userData.u; u.uDamage.value = Math.max(0, 1 - this.cond / 100) * .8; u.uTint.value.set(this.tint || Facade.wash(this)); u.uClean.value = [0, .2, .5, .72, .85][this.level - 1] * this.cond / 100; u.uLit.value = this.owner ? this.pw === false ? .06 : .85 : hash(this.x * 1.7, this.z) > .72 ? .16 : this.neon ? .02 : 0;
  }
  /** Этажи: sh — высота, extra — достроено уровнями, floors — всего доступно (у многоэтажек есть и свои) */
  get sh() { return KIT[this.type + '_fl']?.sh || 0; } get extra() { return this.sh ? (this.level > 2) + (this.level > 4) + (this.sh > 2 && this.plus || 0) : 0; } get nat() { return this.sh > 2 ? KIT[this.type + '_fl'].nat : 1; } get floors() { return this.sh > 2 ? this.nat + this.extra : 1; }
  /** Деталь этажа i (0 — второй этаж). Нечётные повёрнуты: балконы с разных сторон */
  storey(suf, i) { const m = part(this.type + suf, this.mat); m.position.y = this.m.h + i * this.sh; m.rotation.y = i % 2 ? Math.PI : 0; m.renderOrder = -1; this.obj.add(m); m.updateMatrixWorld(true); return m; }
  /** Герой переходит на этаж f: снизу остаётся стопка этажей, сверху всё скрыто */
  setFloor(f) {
    this.at = f; for (const m of this.stack || []) m.removeFromParent(); this.stack = []; this.fls.forEach((m, i) => m.visible = i < f); for (let i = this.fls.length; i < f; i++) this.stack.push(this.storey('_fl', i)); if (this.fur) this.fur.visible = !f;
    if (!f) { this.furKey = null; this.furnish(); return; } this.stack.push(this.storey('_fi', f - 1)); const K = KIT[this.type + '_fl'], q = f % 2 ? 1 : -1, pt = (x, z) => this.toWorld(x * q, z * q, {}); this.m.walls = K.walls.map(w => q > 0 ? w : [-w[2], -w[3], -w[0], -w[1]]); this.dressUp(f);
    this._fs = f < this.nat ? K.loot.map((l, i) => ({ ...pt(l[0], l[1]), kind: l[2], i: f * 50 + i, b: this })) : []; this._lf = K.lights.map(l => ({ ...pt(l[0], l[2]), y: this.y + this.floorH - .1 + l[1], power: 26, range: 11, always: 1 }));
  }
  get floorH() { return this.at ? this.m.h + (this.at - 1) * this.sh + .06 : 0; }
  /** Лестница: куда подойти, чтобы подняться и спуститься */
  get stairs() { const d = this.doors[0].inn; if (!this.at) return { up: this.floors > 1 ? this.st ? this.climb.foot : d : null }; const q = this.at % 2 ? 1 : -1, w = -this.m.w / 2 + 1.95, z = -this.m.d / 2; return { up: this.at + 1 < this.floors ? this.toWorld(w * q, (z + 2.7) * q, {}) : null, down: this.toWorld(w * q, (z + 1.1) * q, {}) }; }
  /** Ступени на первом этаже: st = [x, z, поворот°, полдлины] в осях дома; foot — где стоять, a и b — низ и верх */
  get climb() { const [x, z, ry, l] = this.st, a = ry * Math.PI / 180, s = Math.sin(a), c = Math.cos(a), at = q => this.toWorld(x + s * q, z + c * q, {}); return { foot: at(l + .4), a: at(l + .1), b: at(-l) }; }
  /** Мебель по уровням (fl: {вид: уровень}) и мелочи: тумбочки у кроватей, уют вдоль стен. Ставится, когда внутрь смотрят */
  furnish() {
    let base = KIT[this.type].walls; const L = (this.m.furn || []).map(f => [`f_${f[0]}${this.fl[f[0]] || 1}`, f[1], f[2], f[3], f[0]]), bed = this.fl.bed || 1, extra = [], hit = (x, z, hx, hz) => [...base, ...extra].some(w => x + hx > w[0] && x - hx < w[2] && z + hz > w[1] && z - hz < w[3]);
    const add = (n, x, z, ry, hx, hz, t) => { if (ry % 180) [hx, hz] = [hz, hx]; extra.push([x - hx, z - hz, x + hx, z + hz]); L.push([n, x, z, ry, t]); };
    for (const [t, x, z, ry] of this.m.furn || []) if (t === 'bed') { const a = ry * Math.PI / 180; for (const s of [1, -1]) { const px = x + Math.cos(a) * .76 * s - Math.sin(a) * .8, pz = z - Math.sin(a) * .76 * s - Math.cos(a) * .8; if (Math.abs(px) < this.m.w / 2 - .5 && Math.abs(pz) < this.m.d / 2 - .45 && !hit(px, pz, .23, .22)) { add('d_night' + bed, px, pz, ry, .25, .22, 'bed'); break; } } }
    const W = this.m.w / 2 - .27, Dp = this.m.d / 2 - .27, cozy = (this.fl.cozy || 1) - 1; for (const [n, hx, hz] of [['phone', .37, .24], ['plant', .28, .28], ['books', .36, .19], ['tv', .56, .3], ['sofa', .86, .46], ['fridge', .36, .36]].slice(0, cozy * 3)) {
      let ok = false; for (let k = 0; k < 4 && !ok; k++) { const side = (k + n.length) % 4, len = (side % 2 ? Dp : W) - hx, off = (side % 2 ? W : Dp) - hz; for (let q = -len; q <= len && !ok; q += .35) { const [x, z, ry] = [[q, -off, 0], [-off, q, 90], [q, off, 180], [off, q, 270]][side], [ax, az] = side % 2 ? [hz, hx] : [hx, hz]; if (hit(x, z, ax + .12, az + .12) || this.m.doors.some(d => Math.hypot(d[0] - x, d[1] - z) < 1.5) || (this.m.loot || []).some(l => Math.hypot(l[0] - x, l[1] - z) < .8)) continue; add('d_' + n, x, z, ry, hx, hz, 'cozy'); ok = true; } } }
    this.st = null; if (this.floors > 1) if (/^(flats|panel)/.test(this.type)) this.st = [-.75, -3.15, 0, 1.25]; else if (KIT.stairs1) {   /* лестница встаёт вдоль стены, где свободно и ей, и подходу к ней */
      const from = Rooms.inner(this.m.doors), goal = (this.m.loot || []).map(l => [l[0], l[1]]), can = L => Rooms.walkable(from, goal, L, this.m.w, this.m.d), n0 = can([...base, ...extra]), free = (x, z, ry) => { const a = ry * Math.PI / 180, s = Math.round(Math.sin(a)), c = Math.round(Math.cos(a)), hx = s ? 1.32 : .52, hz = s ? .52 : 1.32, fx = x + s * 1.75, fz = z + c * 1.75; return !hit(x, z, hx, hz) && !hit(fx, fz, .42, .42) && Math.abs(fx) < this.m.w / 2 - .6 && Math.abs(fz) < this.m.d / 2 - .6 && !this.m.doors.some(d => Math.hypot(d[0] - x, d[1] - z) < 2.7) && !(this.m.loot || []).some(l => Math.abs(l[0] - x) < hx + .35 && Math.abs(l[1] - z) < hz + .35) && can([...base, ...extra, [x - hx, z - hz, x + hx, z + hz]]) >= n0; }, X = this.m.w / 2 - .84, Z = this.m.d / 2 - .84;
      find: for (const [ax, az, dx, dz, R] of [[-1, 0, 0, 1, [0, 180]], [0, -1, 1, 0, [90, 270]], [1, 0, 0, 1, [0, 180]], [0, 1, 1, 0, [90, 270]], [-.4, 0, 0, 1, [0, 180]], [.4, 0, 0, 1, [0, 180]], [0, -.3, 1, 0, [90, 270]], [0, .3, 1, 0, [90, 270]]].map(w => [w, (w[0] * this.k + w[1] * this.s) + (w[1] * this.k - w[0] * this.s)]).sort((a, b) => a[1] - b[1]).map(w => w[0]))   /* сперва дальние от камеры стены: там ступени видно целиком */
        for (let q = 0; q < (dx ? X : Z) - 1; q += .3) for (const s of [-1, 1]) for (const ry of R) { const x = ax * X + dx * q * s, z = az * Z + dz * q * s; if (free(x, z, ry)) { this.st = [x, z, ry, 1.25]; add('stairs1', x, z, ry, .5, 1.3, 'st'); break find; } }
    }
    this.m.walls = [...base, ...extra]; if (this.br) base = base.filter(w => !(w[2] - w[0] > .3 && w[3] - w[1] > .3 && this.br.some(i => L[i] && L[i][1] > w[0] - .2 && L[i][1] < w[2] + .2 && L[i][2] > w[1] - .2 && L[i][2] < w[3] + .2))); this.m.walls = [...base, ...extra.filter(w => !this.br?.some(i => L[i] && Math.abs(L[i][1] - (w[0] + w[2]) / 2) + Math.abs(L[i][2] - (w[1] + w[3]) / 2) < .05))];   /* разбитая мебель не мешает ходить */ this.xt = extra; this.dressUp(0); const key = L.map(l => l[0]).join() + (this.br || ''); if (this.furKey === key) return; this.furKey = key; if (!this.fur) this.obj.add(this.fur = new THREE.Group()); this.fur.clear(); this.fl0 = L;
    for (const [i, [n, x, z, ry]] of L.entries()) { if (this.br?.includes(i)) continue; const m = part(n, n === 'stairs1' ? mat('prop') : this.mat); m.userData.i = i; m.position.set(x, .06, z); m.rotation.y = ry * Math.PI / 180; if (n === 'stairs1') { m.scale.y = this.m.h / 3; this.stm = m; } this.fur.add(m); } this.fur.updateMatrixWorld(true);
  }
  /** Фасад вырастает, когда дом рядом, и исчезает вдали: одна сетка на дом */
  face(near) {
    if (!near === !this.fac) return; if (!near) { this.fac.removeFromParent(); this.fac.geometry.dispose(); this.fac = null; return; } const G = Facade.merge(Facade.grow(this)); this.fac = G ? new THREE.Mesh(G, mat('prop')) : new THREE.Object3D(); if (!G) this.fac.geometry = { dispose() {} }; this.fac.castShadow = this.fac.receiveShadow = !!G; this.fac.visible = !this.cutaway; this.obj.add(this.fac); this.fac.updateMatrixWorld(true);
  }
  /** Обстановка этажа f: своя у каждой комнаты, см. rooms.js. Вещи получают и место в проходимости */
  dressUp(f = 0) {
    const D = Rooms.dress(this, f), q = f && !(f % 2) ? -1 : 1, key = D ? f + '|' + D.items.length : ''; if (D && !f) this.m.walls = [...this.m.walls, ...D.items.filter(o => o[8]).map(o => o[8])]; if (D && f) this.m.walls = [...this.m.walls, ...D.items.filter(o => o[8]).map(({ 8: w }) => q > 0 ? w : [-w[2], -w[3], -w[0], -w[1]])];
    if (this.mat.userData.u.uRoomN) Rooms.tint(this, D, this.floorH, q); if (this.dkey === key && this.deco) return; this.dkey = key; this.deco?.removeFromParent(); this.deco?.geometry.dispose(); this.deco = null; if (!D) return;
    const G = Facade.merge(D.items.map(([n, x, y, z, ry]) => [n, x, y, z, ry * Math.PI / 180])); if (!G) return; const g = this.deco = new THREE.Mesh(G, this.mat); g.castShadow = g.receiveShadow = true; g.position.y = f ? this.floorH : .06; g.rotation.y = q < 0 ? Math.PI : 0; this.obj.add(g); g.updateMatrixWorld(true);
  }
  setInside(on, look) { skinOf(this.mat, on); if (this.at) this.setFloor(0); if (on) this.furnish(); if (this.fur) this.fur.visible = on; if (this.deco) this.deco.visible = on; this.cutaway = on; if (this.fac) this.fac.visible = !on; this.roof.visible = !on; for (const m of this.fls) m.visible = !on; if (this.up3) this.up3.visible = !on; if (this.up5) this.up5.visible = !on; this.roof.castShadow = true; this.mat.userData.u.uCut.value = on ? look ? 2 : 1 : 0; if (this.canopy) this.canopy.visible = !this.under; }
  /** Башня между камерой и героем срезается сверху, чтобы улица была видна */
  slice(on, y, dt) { const u = this.mat.userData.u.uTop, full = this.obj.position.y + this.top; if (!on && u.value > 900) return; if (u.value > 900) u.value = full; u.value += ((on ? y : full + 1) - u.value) * Math.min(1, dt * 5); if (!on && u.value > full) u.value = 1e3; }
  get top() { return this._top ||= this.m.h + (this.nat - 1) * this.sh + this.extra * this.sh + 6; }
  get lights() { return this.at ? this._lf : this.owner ? this._li ||= [...(this.m.lights || []), ...(this.level > 1 ? this.m.lights2 || [] : [])].map(l => ({ ...this.toWorld(l[0], l[2], {}), y: this.y + l[1], power: this.pw === false ? 9 : 22, range: this.pw === false ? 7 : 11, flick: this.pw === false, always: 1 })) : []; }
}

// ---------- рельеф: один материал со смешиванием пяти покрытий, границами владений и мокрым асфальтом ----------
export const ZCOL = ['#ffa54a', '#6fd08a', '#6fb4e8', '#e0503c', '#c9b6ff', ...Object.values(STATES).map(s => s.c)], zones = { value: Array.from({ length: 24 }, () => new THREE.Vector4(0, 0, 0, -1)) }, zoneN = { value: 0 }, zoneCol = { value: ZCOL.map(c => new THREE.Color(c)) };
/** Все владения: {x, z, r, c, id}. В шейдер уходят 24 ближайших */
export const lands = []; export function nearLands(x, z) { const L = lands.map(q => [q, (q.x - x) ** 2 + (q.z - z) ** 2]).filter(q => q[1] < (q[0].r + 190) ** 2).sort((a, b) => a[1] - b[1]).slice(0, 24).map(q => q[0]).sort((a, b) => a.c - b.c); zoneN.value = L.length; L.forEach((q, i) => zones.value[i].set(q.x, q.z, q.r, q.c)); }
export const myc = { value: Array.from({ length: 24 }, () => new THREE.Vector4(0, 0, 0, 0)) }, mycN = { value: 0 };
const SOIL = { sand: 'mix(vec3(.50,.29,.145), vec3(.62,.40,.21), n3) * (.62 + L * 1.7 + .09 * sin(vW.x * 1.15 + vW.z * .5 + n1 * 4. + n3 * 24.) * (1. - far))', rock: 'vec3(.085,.078,.08) * (.5 + L * 5.)', trop: 'c * vec3(.98, 1.16, .74)', green: 'c * vec3(1.02, 1.17, .66)' };
const BIO = !FAR ? '' : `{ float L = dot(c, vec3(.35, .55, .1)), md = texture2D(uMood, vW.xz / ${SIZE}. + .5).r * 2. - 1.; ${FAR.sand ? `c = mix(${SOIL.sand}, c * vec3(1., 1.12, .8), smoothstep(.5, .85, md + nn * .4));` : FAR.rock ? `c = mix(${SOIL.rock}, c * vec3(.9, 1., .75), smoothstep(-.1, .5, md + nn * .5));` : FAR.trop ? `c = ${SOIL.trop};` : REG === 6 ? `c = ${SOIL.green};` : ''} ${SEA ? `float bc = 1. - smoothstep(${(WATER_Y + 1.).toFixed(2)}, ${(WATER_Y + 2.1).toFixed(2)}, vW.y + nn * .7); c = mix(c, ${FAR.rock ? 'vec3(.075,.07,.072)' : FAR.snow ? 'vec3(.3,.3,.31)' : 'vec3(.66,.52,.33)'} * (.6 + L * 1.6), bc); c *= mix(1., .55, 1. - smoothstep(${(WATER_Y - .1).toFixed(2)}, ${(WATER_Y + .35).toFixed(2)}, vW.y));` : ''} }`, HOT = !V ? '' : `{ float vd = length(vW.xz - vec2(${V.x}., ${V.z}.)), a = 1. - smoothstep(${V.cr}., ${V.cr * 4}., vd); if (a > .01) { float v1 = 1. - smoothstep(.008, .03, abs(vn(vW.xz * .32 + n1 * .5) - .5)); emi += vec3(1.7, .34, .05) * v1 * a * (.55 + .45 * sin(uTime * 1.1 + n3 * 40.)); } }`;
const SOFT = `{ float l0 = dot(c, vec3(.3, .58, .12)); c = mix(vec3(l0), c, .8) * vec3(.88, .93, .98); } c *= .8 + .5 * n3 + .14 * nn;   /* трава без кислоты */ float under = c.g; { float sn = texture2D(uMood, vW.xz / ${SIZE}. + .5).r * 2. - 1.; if (sn > .1 && uSeason.y < .5) { vec2 q = vW.xz * 2.6, i = floor(q); float h = h21(i), r2 = length(fract(q) - .5 - (vec2(h21(i + 7.), h21(i + 13.)) - .5) * .6); float fl = step(1. - .2 * sn * smoothstep(.35, .7, n3 + .3 * n1), h) * smoothstep(.19, .12, r2) * (1. - smoothstep(.3, .6, vWild)) * (1. - max(mk.r, max(mk.g, mk.b)) * 2.) * (1. - uSeason.x); if (fl > 0.) c = mix(c, fract(h * 57.) < .4 ? vec3(.85, .82, .7) : fract(h * 57.) < .7 ? vec3(.85, .6, .1) : vec3(.42, .3, .72), min(1., fl) * .9); } }`, SLOW = `vec3 c = vec3(0.), tn = vec3(0., 0., 1.); lay(c, tn, 1., 14., 4.); lay(c, tn, smoothstep(.42, .58, vn(vW.xz * .13 + 13.)), 14., 6.3); float far = smoothstep(.07, .3, max(length(dX), length(dY))); if (far > .01) c = mix(c, textureGrad(uCol, vec3(vW.xz * .25, 14.), dX * 24., dY * 24.).rgb * (.9 + .2 * n1), far * .8);   /* вдали рисунок усредняется, иначе видна плитка */ lay(c, tn, smoothstep(.2, .82, vWild + nn * .9 - (texture2D(uMood, vW.xz / ${SIZE}. + .5).r * 2. - 1.) * .3), 15., 4.); float mb = texture2D(uMask, (vW.xz + (vec2(vn(vW.xz * .62 + 5.), vn(vW.xz * .62 + 47.)) - .5) * 2.2 + (vec2(n2, vn(vW.xz * 3.3 + 9.)) - .5) * .5) / ${SIZE}. + .5).b; float kd = smoothstep(.2, .8, mb + nn * 1.1 * smoothstep(1., .5, mb) + (n3 - .5) * .3);   /* край тропы гуляет, а не идёт по линейке */ lay(c, tn, kd, 16., 3.); ${BIO} c *= mix(vec3(1.), vec3(.7, .62, .52), kd); { float rd = smoothstep(.0, .06, c.r - c.g); c = mix(c, vec3(c.r * .86, c.g * 1.1, c.b * 1.04), rd); }   /* лесная подстилка не должна краснеть на закате */ ${SOFT}
      float ks = smoothstep(.42, .52, mk.g + nn * .42), kr = smoothstep(.46, .53, mk.r + nn * .16); lay(c, tn, ks, 13., 3.4); lay(c, tn, kr, 12., 4.); c *= mix(1., .82, ks * (1. - kr)); float hard = max(ks, kr); c *= mix(1., .82 + .36 * vn(vW.xz * .21), hard); c = mix(c, c * vec3(.62, .58, .52), hard * smoothstep(.62, .8, vn(vW.xz * .5 + 9.)) * .6); `;
/** Быстрая земля: из пяти покрытий берём два самых заметных в этой точке, по одной выборке цвета. Повтор рисунка прячет крупный шум */
const QUICK = `float md0 = texture2D(uMood, vW.xz / ${SIZE}. + .5).r * 2. - 1., far = smoothstep(.07, .3, max(length(dX), length(dY)));
      float kf = smoothstep(.2, .82, vWild + nn * .9 - md0 * .3), kd = smoothstep(.2, .8, mk.b + nn * 1.1 * smoothstep(1., .5, mk.b) + (n3 - .5) * .3), ks = smoothstep(.42, .52, mk.g + nn * .42), kr = smoothstep(.46, .53, mk.r + nn * .16), hard = max(ks, kr);
      float w = 1. - kr, w3 = ks * w; w *= 1. - ks; float w2 = kd * w; w *= 1. - kd; float w1 = kf * w, w0 = w - w1; vec4 A = vec4(12., kr, 14., 0.);
      if (w0 > A.y) A = vec4(14., w0, A.xy); else A.zw = vec2(14., w0); if (w1 > A.y) A = vec4(15., w1, A.xy); else if (w1 > A.w) A.zw = vec2(15., w1); if (w2 > A.y) A = vec4(16., w2, A.xy); else if (w2 > A.w) A.zw = vec2(16., w2); if (w3 > A.y) A = vec4(13., w3, A.xy); else if (w3 > A.w) A.zw = vec2(13., w3);
      vec2 u = vW.xz * vec2(1., -1.) * .25; float bs = mix(-.5, 2.6, far); vec3 c = mix(texture(uCol, vec3(u, A.z), bs).rgb, texture(uCol, vec3(u, A.x), bs).rgb, A.y / (A.y + A.w + 1e-4)), tn = texture(uNrm, vec3(u, A.x)).xyz * 2. - 1., h0 = c;
      ${BIO} c *= mix(vec3(1.), vec3(.7, .62, .52), kd); { float rd = smoothstep(.0, .06, c.r - c.g); c = mix(c, vec3(c.r * .86, c.g * 1.1, c.b * 1.04), rd); } ${SOFT}
      c = mix(c, h0 * mix(1., .82, ks * (1. - kr)) * (.82 + .36 * vn(vW.xz * .21)), hard); `;
/** Границы владений и грибница: сетка земли через 2 м, расстояния между вершинами почти прямые */
const VZONE = `\nvarying float vOd, vZd; varying vec3 vZc; varying vec2 vMy; uniform vec4 uBuild, uOwn[16], uMyc[24], uZones[24]; uniform int uMycN, uZoneN; uniform vec3 uZoneCol[${ZCOL.length}];`, VZONES = `
  { vMy = vec2(9., 99.); for (int i = 0; i < 24; i++) { if (i >= uMycN) break; float l = length(vW.xz - uMyc[i].xy); vMy = min(vMy, vec2(l / max(uMyc[i].z, .1), l)); }
    float d = 1e3, bd = 1e3; int o = 0, co = -1; for (int i = 0; i < 24; i++) { if (i >= uZoneN) break; int w = int(uZones[i].w + .5); if (w != co) { if (d < bd) { bd = d; o = co; } d = 1e3; co = w; } float e = length(vW.xz - uZones[i].xy) - uZones[i].z, h = clamp(.5 + .5 * (d - e) / 9., 0., 1.); d = mix(d, e, h) - 9. * h * (1. - h); } if (d < bd) { bd = d; o = co; } vZd = min(bd, 40.); vZc = uZoneCol[max(o, 0)]; }`;
function terrainMat() {
  const t = splatTex = new THREE.CanvasTexture(splatCanvas); t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = ANISO; const m = new Std({ roughness: 1 });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uCol: U.uCol, uNrm: U.uNrm, uTime: U.uTime, uHeroPos: U.uHeroPos, uWet: U.uWet, uAsh: U.uAsh, uSeason: U.uSeason, uNight: U.uNight, uMyc: myc, uMycN: mycN, uMask: { value: t }, uMood: U.uMood, uNz: U.uNz, uBuild: U.uBuild, uOwn: U.uOwn, uSky: U.uSky, uGnd: U.uGnd, uSunD: U.uSunD, uSunC: U.uSunC, uZones: zones, uZoneN: zoneN, uZoneCol: zoneCol });
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aWild; varying float vWild; varying vec3 vW;' + (FAST ? VZONE : '')).replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = (modelMatrix * vec4(position, 1.)).xyz; vWild = aWild;' + (FAST ? VZONES + OWNV('vW') : ''));
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      precision highp sampler2DArray; uniform sampler2DArray uCol, uNrm; uniform sampler2D uMask, uMood; uniform vec3 uHeroPos; uniform float uTime, uWet, uAsh, uNight; uniform vec4 uBuild, uOwn[16]; uniform vec2 uSeason; uniform vec4 uMyc[24]; uniform int uMycN; uniform vec4 uZones[24]; uniform int uZoneN; uniform vec3 uZoneCol[${ZCOL.length}]; varying float vWild; varying vec3 vW; ${FAST ? 'varying float vOd, vZd; varying vec3 vZc; varying vec2 vMy;' : ''}
      float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
      ${NOISE}
      ${ENV} float pud = 0.;
      void lay(inout vec3 c, inout vec3 n, float k, float l, float sc) { if (k > .004) { vec2 u = vW.xz * vec2(1., -1.) / sc; c = mix(c, textureGrad(uCol, vec3(u, l), dX / sc, dY / sc).rgb, k); n = mix(n, textureGrad(uNrm, vec3(u, l), dX / sc, dY / sc).xyz * 2. - 1., k); } }`.replace('void lay(', 'vec2 dX, dY;\n void lay('))
      .replace('#include <map_fragment>', `dX = dFdx(vW.xz * vec2(1., -1.)); dY = dFdy(vW.xz * vec2(1., -1.)); vec4 mk = texture2D(uMask, vW.xz / ${SIZE}. + .5); float n1 = vn(vW.xz * .8), n2 = vn(vW.xz * 3.3), n3 = vn(vW.xz * .045), nn = (n1 * .6 + n2 * .4 - .5);
      ${FAST ? QUICK : SLOW}
      if (kr > .5) c = mix(c, vec3(.03), smoothstep(.72, .8, vn(vW.xz * .33 + 31.)) * .35);
      ${LITE ? '' : `if (hard > .3) {   // трещины с травой, следы шин, пятна
        float cp = smoothstep(.46, .66, vn(vW.xz * .09 + 21.)), cr = abs(vn(vW.xz * .62 + vec2(n2, n1) * .55) - .5), cw = 1. - smoothstep(.006, .03 + .012 * cp, cr); c = mix(c, c * .28, cw * cp * hard); float gw = cw * cp * smoothstep(.45, .7, n2) * hard; c = mix(c, vec3(.05, .085, .022), gw * .85); tn = mix(tn, vec3(0., 0., 1.), gw * .5); }
      { vec2 q = vW.xz * 3.4, i = floor(q); float h = h21(i + 5.), a = h * 40., k = smoothstep(.38, .62, vn(vW.xz * .12 + 40.)) * (.35 + .65 * vWild); vec2 o = fract(q) - .5 - (vec2(h21(i + 3.), h21(i + 11.)) - .5) * .6; o = mat2(cos(a), -sin(a), sin(a), cos(a)) * o; float lf = step(1. - .42 * k, h) * (1. - smoothstep(.75, 1., length(o * vec2(5.2, 9.)))) * (1. - uSeason.y) * (1. - far); c = mix(c, mix(vec3(.2, .1, .03), vec3(.3, .2, .05), fract(h * 91.)) * (.6 + .5 * n2), lf * .85); }   /* опавшие листья */`}
      float edge = smoothstep(.02, .1, abs(mk.r + nn * .16 - .495)); c *= mix(.62, 1., max(edge, 1. - step(.25, mk.r)));
      diffuseColor.rgb = c * 1.08; float puddle = hard * smoothstep(.62, .7, vn(vW.xz * .16 + 4.) + nn * .1); float rgh = mix(.96, .1, puddle * uWet); diffuseColor.rgb *= 1. - puddle * (.18 + .3 * uWet); float ps = hard * smoothstep(.76, .87, vn(vW.xz * .7 + 60.) + nn * .09); diffuseColor.rgb *= 1. - ps * .5 * (1. - puddle); tn = mix(tn, vec3(0., 0., 1.), max(puddle, ps)); rgh = mix(rgh, .1, ps); pud = max(ps * ps * .7, puddle * uWet) * (1. - uSeason.y);   /* мелкие лужи есть всегда, большие — в дождь */
      if (uSeason.y > .01) { float sn = uSeason.y * mix(smoothstep(.12, .42, n1 * .5 + n3 * .5 + .12), .62 * smoothstep(.3, .62, n1 * .55 + n2 * .45), kr) * (1. - ks * .25); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.32, .365, .44) * (.84 + .2 * n2 + .14 * n3), sn * .95); tn = mix(tn, vec3(0., 0., 1.), sn * .7); rgh = mix(rgh, .85, sn); } diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(1.16, .96, .72), uSeason.x * (1. - uSeason.y) * (1. - hard) * .7);
      vec3 emi = vec3(0.); ${HOT} float my = 0., ml = 99.; ${FAST ? 'my = uMycN > 0 ? 1. - smoothstep(.5, 1., vMy.x + nn * .4) : 0.; ml = vMy.y;' : `for (int i = 0; i < 24; i++) { if (i >= uMycN) break; float l = length(vW.xz - uMyc[i].xy); my = max(my, 1. - smoothstep(uMyc[i].z * .5, uMyc[i].z, l + nn * 5.)); ml = min(ml, l); }`}
      if (my > .01) { float v1 = abs(vn(vW.xz * .5 + n1 * .8) - .5), v2 = abs(vn(vW.xz * 1.6 + 7.) - .5); float vein = max(1. - smoothstep(.01, .034, v1), .75 * (1. - smoothstep(.01, .055, v2))) * my; diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * .35 + vec3(.035, .032, .036), my * .85); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.4, .38, .34), vein * .8); emi += vec3(.3, .4, .13) * vein * (.12 + .5 * uNight) * (.55 + .45 * sin(uTime * 1.4 - ml * .8)); rgh = mix(rgh, .7, my); }
      diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.17, .163, .158) * (.75 + .5 * n1), uAsh * (.62 + .3 * n2)); if (uZoneN > 0) { ${FAST ? 'float d = vZd; vec3 zc = vZc;' : `float d = 1e3, bd = 1e3; int o = 0, co = -1; for (int i = 0; i < 24; i++) { if (i >= uZoneN) break; int w = int(uZones[i].w + .5); if (w != co) { if (d < bd) { bd = d; o = co; } d = 1e3; co = w; } float e = length(vW.xz - uZones[i].xy) - uZones[i].z; float h = clamp(.5 + .5 * (d - e) / 9., 0., 1.); d = mix(d, e, h) - 9. * h * (1. - h); } if (d < bd) { bd = d; o = co; } d = bd;   /* земли отсортированы по хозяину: хватает одного прохода */ vec3 zc = uZoneCol[o];`} vec2 dg = vec2(dFdx(d), dFdy(d)); float dj = dX.x * dY.y - dX.y * dY.x; d /= clamp(length(vec2(dY.y * dg.x - dX.y * dg.y, dX.x * dg.y - dY.x * dg.x)) / max(abs(dj), 1e-7), .12, 1.4); if (d < 3.) { float a = atan(vW.z, vW.x); float ln = exp(-d * d * 9.), gl = exp(-abs(d) * 1.1) * .28, dash = .65 + .35 * smoothstep(-.2, .2, sin((vW.x + vW.z) * 2.2 - uTime * 1.6)); emi += zc * (ln * dash * .85 + gl * step(d, .3)); diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * (zc * .5 + .75), step(d, 0.) * .22); } }`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = rgh;')
      .replace('#include <normal_fragment_maps>', 'normal = normalize(normal + (viewMatrix * vec4(tn.x, 0., -tn.y, 0.)).xyz * .85);').replace('#include <emissivemap_fragment>', `totalEmissiveRadiance += emi; if (pud > .02) { vec3 vw = normalize(vViewPosition), wn = normalize(vec3(sin(vW.x * 5. + uTime * 1.3) * .018, 1., cos(vW.z * 4.3 - uTime * 1.1) * .018)); vec3 rv = reflect(-inverseTransformDirection(vw, viewMatrix), wn); totalEmissiveRadiance += env(rv, vW) * pud * (.17 + .3 * pow(1. - clamp(vw.z, 0., 1.), 2.)); }`).replace('#include <opaque_fragment>', GRADE('vW'));
  }; return m;
}

// ---------- куски карты 48×48 м: рельеф и россыпь собираются, когда камера подходит ближе ----------
const CH = 48, chunks = new Map(), ck = (i, j) => i * 512 + j, batch = new Map(); let ground0, root; export { batch };
const chunkAt = (i, j) => chunks.get(ck(i, j)) || chunks.set(ck(i, j), { i, j, L: [], g: null, t: null }).get(ck(i, j));
function meshTerrain(c) {
  const S = 2, n = CH / S, N = n + 3, H = new Float32Array(N * N), cx = c.i * CH, cz = c.j * CH, P = [], Nn = [], W = [], I = []; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) H[j * N + i] = heightAt(cx + (i - 1) * S, cz + (j - 1) * S);
  for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const o = (j + 1) * N + i + 1, x = cx + i * S, z = cz + j * S, h = H[o], nx = H[o - 1] - H[o + 1], nz = H[o - N] - H[o + N], l = Math.hypot(nx, 4, nz); P.push(x, h, z); Nn.push(nx / l, 4 / l, nz / l); W.push(Math.min(1, wild(x, z) + (h < WATER_Y + .7 ? 1 : 0))); if (i < n && j < n) { const a = j * (n + 1) + i; I.push(a, a + n + 1, a + 1, a + 1, a + n + 1, a + n + 2); } }
  if (holes.length) carve(cx, cz, P, Nn, W, I); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(Nn, 3)); g.setAttribute('aWild', new THREE.Float32BufferAttribute(W, 1)); g.setIndex(I); c.t?.geometry.dispose(); c.t?.removeFromParent(); c.t = new THREE.Mesh(g, ground0); c.t.renderOrder = .5;   /* земля последней: под домами и кронами её не красим */ c.t.receiveShadow = true; c.t.matrixAutoUpdate = false; c.g.add(c.t);
}
/** Ямы в рельефе: каждый треугольник режется по четырём краям, внутренняя часть выбрасывается. Стены и дно рисует модель */
const holes = []; const inHole = (x, z) => holes.some(h => { const X = x - h.x, Z = z - h.z, u = h.c * X - h.s * Z, v = h.s * X + h.c * Z; return Math.abs(u) < h.w + .15 && v > h.z0 - .15 && v < h.z1 + .15; });
const recut = h => { for (const c of chunks.values()) if (c.t && Math.abs(c.i * CH + 24 - h.x) < 30 && Math.abs(c.j * CH + 24 - h.z) < 30) meshTerrain(c); };
export function dig(h) { h.s = Math.sin(h.a); h.c = Math.cos(h.a); holes.push(h); recut(h); return h; } export function fill(h) { const i = holes.indexOf(h); if (i >= 0) holes.splice(i, 1); recut(h); }
function carve(cx, cz, P, N, W, I) {
  for (const h of holes) {
    if (h.x < cx - 5 || h.x > cx + CH + 5 || h.z < cz - 5 || h.z > cz + CH + 5) continue; const E = [[1, 0, h.w], [-1, 0, h.w], [0, 1, h.z1], [0, -1, -h.z0]], side = (e, a) => { const X = P[a * 3] - h.x, Z = P[a * 3 + 2] - h.z; return e[0] * (h.c * X - h.s * Z) + e[1] * (h.s * X + h.c * Z) - e[2]; };
    const mid = (a, b, k) => { const n = P.length / 3; for (const A of [P, N]) for (let i = 0; i < 3; i++) A.push(A[a * 3 + i] + (A[b * 3 + i] - A[a * 3 + i]) * k); W.push(W[a] + (W[b] - W[a]) * k); return n; }, src = I.splice(0);
    for (let i = 0; i < src.length; i += 3) { let T = [src[i], src[i + 1], src[i + 2]]; if (Math.abs(P[T[0] * 3] - h.x) > 7 || Math.abs(P[T[0] * 3 + 2] - h.z) > 7) { I.push(...T); continue; }
      for (const e of E) { const out = [], inn = []; T.forEach((a, j) => { const b = T[(j + 1) % T.length], p = side(e, a), q = side(e, b); (p >= 0 ? out : inn).push(a); if (p >= 0 !== q >= 0) { const m = mid(a, b, p / (p - q)); out.push(m); inn.push(m); } }); for (let j = 1; j + 1 < out.length; j++) I.push(out[0], out[j], out[j + 1]); T = inn; if (T.length < 3) break; } }
  }
}
function buildChunk(c) { c.g = new THREE.Group(); c.g.userData.still = 1; c.g.matrixAutoUpdate = false; root.add(c.g); if (Math.max(Math.abs(c.i * CH + CH / 2), Math.abs(c.j * CH + CH / 2)) < HALF + CH * 1.5) meshTerrain(c); for (const b of c.L) flush(b); }
/** Кусок остался далеко позади: земля и списки вещей уходят из памяти. Вернёшься — соберутся заново по тем же записям */
function dropChunk(c) { c.t?.geometry.dispose(); c.g.removeFromParent(); c.g = c.t = null; for (const b of c.L) b.M = b.P = b.at = b.O = b.C = null; }
/** Показать куски вокруг (x, z); all — собрать всё сразу, иначе не больше двух за кадр */
/** С какого расстояния виден фасад со всеми мелочами */
const FACE = FAST ? 52 : 78;
export function stream(x, z, r = 96, all) {
  let left = all ? 1e9 : 2; const R = r + CH / 2, i0 = Math.floor((x - r) / CH), i1 = Math.floor((x + r) / CH), j0 = Math.floor((z - r) / CH), j1 = Math.floor((z + r) / CH), want = []; for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) { const d = Math.max(Math.abs(i * CH + CH / 2 - x), Math.abs(j * CH + CH / 2 - z)); if (d < R) want.push([d, chunkAt(i, j)]); }
  want.sort((a, b) => a[0] - b[0]); const on = new Set(); for (const [, c] of want) { if (!c.g) { if (left-- <= 0) continue; buildChunk(c); } on.add(c); } for (const c of chunks.values()) if (c.g && !(c.g.visible = on.has(c)) && Math.max(Math.abs(c.i * CH + CH / 2 - x), Math.abs(c.j * CH + CH / 2 - z)) > R + 130) dropChunk(c); if (on.size !== shown.length || shown.some(c => !on.has(c))) { shown = [...on]; stale = 1; } let one = all ? 99 : 1; for (const b of buildings) { b.obj.visible = Math.abs(b.x - x) < R + 6 && Math.abs(b.z - z) < R + 6; if (!KIT.x_ac?.ok || LITE && !b.fac) continue; const d = Math.hypot(b.x - x, b.z - z); if (!b.fac && d < FACE && one-- > 0) b.face(1); else if (b.fac && d > FACE + 14) b.face(0); }
}
/** Дальний вид на деревню: мелочь под ногами не видна, тень бросает только крупное */
export let wideOn = 0; /** Пришли поздние модели: россыпь пересобрать, обстановку домов переставить */
export const fresh = () => { stale = 1; Rooms.forget(); for (const b of buildings) if (b.fur) b.furnish(); };
export function wide(on) { wideOn = on; stale = 1; }
/** Дом на склоне: земля под ним выше пола хотя бы в одном углу */
const sloped = b => Array.from({ length: 25 }, (_, i) => [i % 5 / 2 - 1, (i / 5 | 0) / 2 - 1]).some(([p, q]) => { const o = b.toWorld(p * b.m.w / 2.1, q * b.m.d / 2.1, {}); return Math.abs(heightAt(o.x, o.z) - b.y) > .05; });
/** Ровная площадка под новым домом: земля подтягивается к его высоте */
export function addPad(b) {
  const w = b.m.w / 2 + 1, d = b.m.d / 2 + 1.4; pads.push({ x: b.x, z: b.z, k: b.k, s: b.s, w, d, y: b.y, R: (Math.hypot(w, d) + 3.4) ** 2 }); const q = Math.hypot(w, d) + 6; for (let i = Math.floor((b.x - q) / CH); i <= Math.floor((b.x + q) / CH); i++) for (let j = Math.floor((b.z - q) / CH); j <= Math.floor((b.z + q) / CH); j++) { const c = chunkAt(i, j); if (c.g) meshTerrain(c); for (const l of c.L) for (const e of l.L) if (Math.abs(e.x - b.x) < q && Math.abs(e.z - b.z) < q) { e.y = heightAt(e.x, e.z); setM(e); } }
}
export function dropPad(b) { const i = pads.findIndex(p => p.x === b.x && p.z === b.z); if (i < 0) return; pads.splice(i, 1); for (const c of chunks.values()) if (c.g && Math.abs(c.i * CH + 24 - b.x) < 50 && Math.abs(c.j * CH + 24 - b.z) < 50) meshTerrain(c); }
function water(scene, [LX, LZ, LR, KX]) {
  const w = new THREE.Mesh(new THREE.CircleGeometry(LR * 1.35, 48).rotateX(-Math.PI / 2).scale(1 / KX, 1, 1), new THREE.MeshStandardMaterial({ color: '#1d3538', roughness: .08, metalness: .2, transparent: true, opacity: .86 })); w.position.set(LX, WATER_Y, LZ); w.receiveShadow = true;
  w.material.onBeforeCompile = s => { s.uniforms.uTime = U.uTime; s.uniforms.uIce = U.uIce; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = (modelMatrix * vec4(position, 1.)).xyz;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vW; uniform float uTime, uIce;
float wh(vec2 p) { p = fract(p * vec2(.1031, .1137)); p += dot(p, p.yx + 19.19); return fract(p.x * p.y * 7.13); }
vec3 wn(vec2 p) { vec2 i = floor(p), f = p - i, u = f * f * (3. - 2. * f), du = 6. * f * (1. - f); float a = wh(i), b = wh(i + vec2(1, 0)), c = wh(i + vec2(0, 1)), d = wh(i + 1.), k = a - b - c + d; return vec3(a + (b - a) * u.x + (c - a) * u.y + k * u.x * u.y, du * (vec2(b - a, c - a) + k * u.yx)); }`)
    .replace('#include <color_fragment>', `#include <color_fragment>
vec2 q = vW.xz; const mat2 rt = mat2(.8, .6, -.6, .8); vec3 w1 = wn(q * .22 + uTime * vec2(.12, .07)), w2 = wn(rt * q * .75 - uTime * vec2(.2, .28)), w3 = wn(rt * rt * q * 2.1 + uTime * vec2(.5, -.35));
float px = max(length(dFdx(q)), length(dFdy(q))); diffuseColor.rgb *= .72 + .6 * w1.x; diffuseColor.rgb += vec3(.07, .10, .10) * smoothstep(.86, 1., 1. - abs(w2.x + w3.x * .35 - .68) * 2.) * smoothstep(.35, .8, w1.x) * (1. - smoothstep(.05, .3, px));
if (uIce > .01) { vec3 i1 = wn(q * .16), i2 = wn(rt * q * .5 + i1.x * 2.), i3 = wn(q * 2.3); float ln = 1. - smoothstep(.0, .035, abs(i2.x - .5)), l2 = 1. - smoothstep(.0, .05, abs(wn(q * .9 + i1.x * 3.).x - .47)); vec3 ic = mix(vec3(.20, .33, .40), vec3(.36, .47, .53), i1.x) + ln * .16 + l2 * .06; ic = mix(ic, vec3(.62, .68, .74), smoothstep(.55, .8, i1.x * .7 + i3.x * .3) * .85); diffuseColor.rgb = mix(diffuseColor.rgb, ic, uIce); diffuseColor.a = mix(diffuseColor.a, 1., uIce); }`)
    .replace('#include <normal_fragment_maps>', `vec2 gr = w1.yz * .035 + w2.yz * .05 * (1. - smoothstep(.2, .9, px)) + w3.yz * .045 * (1. - smoothstep(.08, .35, px)); gr *= 1. - uIce * .92; normal = normalize(normal - (viewMatrix * vec4(gr.x, 0., gr.y, 0.)).xyz);`); }; scene.add(w);
}

/** Реки лавы: лента по склону и озеро в кратере. Под дорогами лава уходит в трубу */
function lavaFlow(scene) {
  const P = [], K = [], I = [], stamp = (x, z, q) => { for (let j = Math.floor((z - q) / 2); j <= Math.floor((z + q) / 2); j++) for (let i = Math.floor((x - q) / 2); i <= Math.floor((x + q) / 2); i++) if (Math.hypot(i * 2 + 1 - x, j * 2 + 1 - z) < q + .6) hot[(j + 240) * 480 + i + 240] = 1; };
  for (const p of rivers) { let prev = 0; p.forEach(([x, z], i) => { const a = p[Math.max(0, i - 1)], b = p[Math.min(p.length - 1, i + 1)], l = Math.hypot(b[0] - a[0], b[1] - a[1]), nx = -(b[1] - a[1]) / l, nz = (b[0] - a[0]) / l, w = 1.7 + 1.1 * vnoise(i * .3, x), road = ground(x, z).road > .15 || ground(x, z).dirt > .5; if (road || heightAt(x, z) < WATER_Y) { prev = 0; return; } stamp(x, z, w - .3); const o = P.length / 3; for (const s of [-1.5, -.75, 0, .75, 1.5]) { const X = x + nx * w * s, Z = z + nz * w * s; P.push(X, heightAt(X, Z) + .1, Z); K.push(1 - Math.abs(s) / 1.5); } if (prev) for (let k = 0; k < 4; k++) { const q = o - 5 + k, t = o + k; I.push(q, t, q + 1, q + 1, t, t + 1); } prev = 1; if (i % 7 === 3) lamps.push({ x, y: heightAt(x, z) + 1.8, gy: heightAt(x, z), z, power: 46, range: 15, on: 1, always: 1, flick: 1, color: '#ff6a24', lava: 1 }); }); }
  { const y = heightAt(V.x, V.z) + .35, o = P.length / 3; P.push(V.x, y, V.z); K.push(1); for (let i = 0; i <= 40; i++) { const a = i / 40 * 6.2832; P.push(V.x + Math.sin(a) * V.cr, y, V.z + Math.cos(a) * V.cr); K.push(.25); if (i) I.push(o, o + i, o + i + 1); } stamp(V.x, V.z, V.cr * .94); for (let i = 0; i < 5; i++) lamps.push({ x: V.x + Math.sin(i * 1.26) * 13, y: y + 3, gy: y, z: V.z + Math.cos(i * 1.26) * 13, power: 90, range: 24, on: 1, always: 1, flick: 1, color: '#ff6a24', lava: 1 }); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aK', new THREE.Float32BufferAttribute(K, 1)); g.setIndex(I); const m = new THREE.MeshBasicMaterial({ side: THREE.DoubleSide, transparent: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
  m.onBeforeCompile = s => { s.uniforms.uTime = U.uTime; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aK; varying float vK; varying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = position; vK = aK;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vK; varying vec3 vW; uniform float uTime; float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); } float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }').replace('#include <color_fragment>', `#include <color_fragment>
    vec2 q = vW.xz * .55 + vec2(vn(vW.xz * .2 + uTime * .12), vW.y * .4 + uTime * .16); float n = vn(q) * .6 + vn(q * 2.7 + uTime * .1) * .4, crust = smoothstep(.36, .6, n + (1. - vK) * .32); float e = smoothstep(.0, .22, vK + (n - .5) * .3); if (e < .03) discard; diffuseColor = vec4(mix(mix(vec3(3.2, 1.25, .2), vec3(1.7, .28, .03), smoothstep(.15, .42, n)), vec3(.05, .032, .03), crust * .92), e);`); };
  const w = new THREE.Mesh(g, m); w.renderOrder = 1; w.frustumCulled = false; scene.add(w);
}

// ---------- разметка, бордюры ----------
const nearOther = (r, x, z, pad) => roads.some(o => o !== r && o.p.some(p => (p[0] - x) ** 2 + (p[1] - z) ** 2 < (o.w / 2 + pad) ** 2));
function roadDetails(scene, r) {
  const P = [], C = [], I = [], cu = { P: [], N: [], I: [] }, quad = (a, b, w, col, y = .035) => { const dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, nx = -dz / l * w / 2, nz = dx / l * w / 2, i = P.length / 3; for (const [x, z] of [[a[0] + nx, a[1] + nz], [a[0] - nx, a[1] - nz], [b[0] - nx, b[1] - nz], [b[0] + nx, b[1] + nz]]) { P.push(x, heightAt(x, z) + y, z); C.push(...col); } I.push(i, i + 2, i + 1, i, i + 3, i + 2); };
  const Y = [.72, .5, .1], Wt = [.72, .72, .68];
  {
    let acc = 0; const off = (i, d) => { const a = r.p[Math.max(0, i - 1)], b = r.p[Math.min(r.p.length - 1, i + 1)], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz); return [r.p[i][0] - dz / l * d, r.p[i][1] + dx / l * d]; };
    for (let i = 0; i < r.p.length - 1; i++) {
      const [x, z] = r.p[i], x2 = nearOther(r, x, z, 1.5) || nearOther(r, ...r.p[i + 1], 1.5); acc++; if (x2) continue; if (r.town && i > 1 && i < r.p.length - 3 && (nearOther(r, ...r.p[i + 2], 1.5) || nearOther(r, ...r.p[i - 1], 1.5))) { const a = r.p[i], b = r.p[i + 1], dx = (b[0] - a[0]), dz = (b[1] - a[1]), l = Math.hypot(dx, dz); for (let k = -r.w / 2 + .6; k < r.w / 2 - .3; k += .95) quad([a[0] - dz / l * k, a[1] + dx / l * k], [b[0] - dz / l * k, b[1] + dx / l * k], .5, Wt); continue; }
      if (r.w > 8) { quad(off(i, .14), off(i + 1, .14), .1, Y); quad(off(i, -.14), off(i + 1, -.14), .1, Y); } else if (r.w > 6.5 && acc % 2) quad(off(i, 0), off(i + 1, 0), .13, Wt); if (!r.town && r.w > 7) for (const s of [1, -1]) quad(off(i, s * (r.w / 2 - .5)), off(i + 1, s * (r.w / 2 - .5)), .11, Wt); else if (r.w > 8 && acc % 2) for (const s of [1, -1]) quad(off(i, s * r.w * .27), off(i + 1, s * r.w * .27), .1, Wt);
      if (r.town) for (const s of [1, -1]) { if (hash(x, z + s) > .94) continue; const d = s * (r.w / 2 + .05), e = s * (r.w / 2 + .3), a = off(i, d), b = off(i + 1, d), a2 = off(i, e), b2 = off(i + 1, e); if (nearOther(r, ...a, .4) || nearOther(r, ...b, .4)) continue; const ya = heightAt(...a), yb = heightAt(...b), n = [a[0] - a2[0], a[1] - a2[1]], l = Math.hypot(...n), k = cu.P.length / 3; const f = s > 0; for (const [p, y, N] of [[a, ya - .05, [n[0] / l, 0, n[1] / l]], [b, yb - .05, [n[0] / l, 0, n[1] / l]], [b, yb + .15, [n[0] / l, .3, n[1] / l]], [a, ya + .15, [n[0] / l, .3, n[1] / l]], [a, ya + .15, [0, 1, 0]], [b, yb + .15, [0, 1, 0]], [b2, yb + .15, [0, 1, 0]], [a2, ya + .15, [0, 1, 0]], [a2, ya + .15, [-n[0] / l, 0, -n[1] / l]], [b2, yb + .15, [-n[0] / l, 0, -n[1] / l]], [b2, yb - .05, [-n[0] / l, 0, -n[1] / l]], [a2, ya - .05, [-n[0] / l, 0, -n[1] / l]]]) { cu.P.push(p[0], y, p[1]); cu.N.push(...N); } for (const q of [0, 4, 8]) f ? cu.I.push(k + q, k + q + 2, k + q + 1, k + q, k + q + 3, k + q + 2) : cu.I.push(k + q, k + q + 1, k + q + 2, k + q, k + q + 2, k + q + 3); }
    }
  }
  if (!P.length) return; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(P.map((_, i) => i % 3 === 1 ? 1 : 0), 3)); g.setIndex(I);
  /* плоская разметка рисуется в один проход: два прохода заставляли three.js каждый кадр заново подбирать шейдер */ const m = roadDetails.m ||= new THREE.MeshStandardMaterial({ forceSinglePass: true, vertexColors: true, roughness: .9, transparent: true, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, side: THREE.DoubleSide, depthWrite: false });
  m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = position;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vW; float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); } float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y); }').replace('#include <color_fragment>', '#include <color_fragment>\nvec2 wp = mat2(.8, .6, -.6, .8) * vW.xz, wq = mat2(.28, .96, -.96, .28) * vW.xz; float wr = vn(wp * .7) * .4 + vn(wq * 4.3) * .3 + vn(wp * 13.) * .18 + vn(wq * 34.) * .12; diffuseColor.a = .82 * smoothstep(.3, .62, wr) * (.7 + .3 * vn(wp * 40.));'); };
  const q = new THREE.Mesh(g, m); q.receiveShadow = true; q.renderOrder = 1; scene.add(q);
  if (!cu.P.length) return; const c = new THREE.BufferGeometry(); c.setAttribute('position', new THREE.Float32BufferAttribute(cu.P, 3)); c.setAttribute('normal', new THREE.Float32BufferAttribute(cu.N, 3)); c.setIndex(cu.I); const cm = new THREE.Mesh(c, roadDetails.c ||= new THREE.MeshStandardMaterial({ color: '#8f8a80', roughness: .95, side: THREE.DoubleSide })); cm.receiveShadow = true; scene.add(cm);
}

// ---------- россыпь: одинаковые предметы кусков карты рисуются одним вызовом ----------
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
export const nodes = new Map();        // ресурсы: дерево, камень, куст, машина, мусор …
let uid = 0;
/** Ставит деталь. o: {a, s, col, kind, hp, ck: материал, tilt} */
/** Какое именно дерево выросло: решает место, а не случай, поэтому номера находок в старых сохранениях не сдвигаются */
const KINDRED = { pine1: h => h < .30 ? 'sosna1' : h < .40 ? 'larch1' : 0, pine2: h => h < .34 ? 'sosna1' : 0, birch1: h => h < .34 ? 'aspen1' : h < .48 ? 'rowan1' : 0, birch2: (h, wet) => wet ? 'willow1' : h < .16 ? 'aspen1' : 0, oak1: (h, wet, town) => town && h < .4 ? 'apple1' : h < .5 ? 'maple1' : 0,
  weed1: h => h < .34 ? 'weed3' : h > .93 ? 'weed4' : 0, weed2: (h, wet) => wet && h < .5 ? 'weed4' : h < .36 ? 'weed5' : 0, bloom1: h => h < .34 ? 'bloom4' : 0, bloom2: h => h < .34 ? 'bloom5' : 0, bloom3: h => h < .16 ? 'bloom4' : h < .3 ? 'bloom5' : 0, twigs: (h, wet, town) => !town && h < .16 ? 'mushroom2' : 0 };
const kindred = (n, x, z) => { const k = !FAR && KINDRED[n]?.(hash(x * 1.31 + 7, z * .77), LAKES.some(([a, b, r, q]) => Math.hypot((x - a) * (q || 1), z - b) < r + 13), inTown(x, z)); return k && KIT[k] ? k : n; };
function put(name, x, z, o = {}) { name = kindred(Facade.local(name, x, z), x, z);
  const k = KIT[name], mk = o.mat || 'prop', ci = Math.floor(x / CH), cj = Math.floor(z / CH), id = `${name}|${mk}|${ci}|${cj}`; let b = batch.get(id); if (!b) { batch.set(id, b = { id, name, mk, L: [] }); chunkAt(ci, cj).L.push(b); } const a = o.a ?? 0, s = o.s ?? 1, e = { x, z, y: o.y ?? heightAt(x, z), a, s, col: o.col, b, i: b.L.length, tilt: o.tilt }; b.L.push(e);
  if (!o.ghost) { if (k.box) e.c = addCollider({ x: x + (k.box[2] || 0) * Math.sin(a) * s, z: z + (k.box[2] || 0) * Math.cos(a) * s, w: k.box[0] * s, d: k.box[1] * s, a, h: k.sz[1] }); else if (k.r) e.c = addCollider({ x, z, r: k.r * s, h: k.sz[1] }); else if (k.L) e.c = addCollider({ x, z, w: k.W, d: k.L, a, h: 1.6 }); if (e.c) e.c.e = e; }
  if (o.kind) { const n = { id: ++uid, x, z, kind: o.kind, name, hp: o.hp ?? 3, max: o.hp ?? 3, e, r: e.c ? e.c.R : .5 }; e.node = n; nodes.set(n.id, n); if (e.c) e.c.node = n; }
  return e;
}
const setM = (e, k = e.k ?? 1, fall = 0) => {
  e.k = k; const b = e.b, i = e.i; if (!b.M) return; _q.setFromAxisAngle(UP, e.a); if (fall && e.fa != null) _q.premultiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(Math.cos(e.fa), 0, -Math.sin(e.fa)), fall));   /* дерево падает туда, куда его подрубили */ else if (fall || e.tilt) _q.multiply(new THREE.Quaternion().setFromAxisAngle(new THREE.Vector3(1, 0, 0), fall || e.tilt)); _m.compose(_p.set(e.x, e.y, e.z), _q, _s.setScalar(Math.max(.0001, e.s * k))); _m.toArray(b.M, i * 16); b.P[i * 4] = e.x; b.P[i * 4 + 1] = e.y; b.P[i * 4 + 2] = e.z; b.P[i * 4 + 3] = k > 0 ? e.s * k : 0;
  const at = b.at[i], q = b.pool; if (at >= 0 && q) { _m.toArray(q.M, at * 16); const m = q.mesh.instanceMatrix; m.addUpdateRange(at * 16, 16); m.needsUpdate = true; } else if (k > 0) stale = 1;
};
/** Всё, что стоит россыпью ближе r: и с преградой, и без неё */
export function entries(x, z, r, fn) { for (let i = Math.floor((x - r) / CH); i <= Math.floor((x + r) / CH); i++) for (let j = Math.floor((z - r) / CH); j <= Math.floor((z + r) / CH); j++) for (const b of chunks.get(ck(i, j))?.L || []) for (const e of b.L) if (Math.abs(e.x - x) < r && Math.abs(e.z - z) < r) fn(e); }
export const transformNode = (n, k, fall) => setM(n.e, k, fall);
export function hideNode(n) { setM(n.e, 0); if (n.e.c) n.e.c.off = true; n.gone = true; }
export function showNode(n) { setM(n.e, 1); if (n.e.c) n.e.c.off = false; n.gone = false; n.hp = n.max; }
const wreckMat = worldMat({ car: 1 }); wreckMat.userData.u.uDamage.value = .62; const goodMat = worldMat({ car: 1 }); goodMat.userData.u.uDamage.value = .2;
const special = { wreck: wreckMat, good: goodMat };
/** Низкая мелочь тени не бросает: её не видно, а рисовать пришлось бы дважды */
const LOW = /^(grass|tramrail|debris|bloom|weed|fern|twigs|mushroom|sapling|manhole|body)/;
/** Кусок карты хранит матрицы своих вещей. На экран они идут через общие списки: в списке только то, что видно сейчас или бросает видимую тень */
function flush(b) {
  const n = b.L.length; b.M = new Float32Array(n * 16); b.P = new Float32Array(n * 4); b.at = new Int32Array(n).fill(-1); b.O = Uint32Array.from(b.L.keys()).sort((p, q) => b.L[q].x + b.L[q].z - b.L[p].x - b.L[p].z);   // ближние к камере первыми: видеокарта не красит то, что закрыто
  if (b.L.some(e => e.col)) { b.C = new Float32Array(n * 3); b.L.forEach((e, i) => _c.set(e.col || '#ffffff').toArray(b.C, i * 3)); } b.L.forEach(e => setM(e)); stale = 1;
}
const pools = new Map(); let farOn = false, stale = 1, shown = [], used = []; const cut = { p: new THREE.Vector3(1e9), d: new THREE.Vector3(), x: 0, y: 0, t: 0 }, _f = new THREE.Frustum(), _dir = new THREE.Vector3();
function pool(b) {
  const k = (b.mk === 'prop' && KIT[b.name].sz[1] < 1.3 ? 'low' : b.mk) + (b.C ? '#c' : '#i'), id = b.name + '|' + k; let q = pools.get(id); if (q) return q; const z = KIT[b.name].sz, big = Math.max(...z);
  pools.set(id, q = { name: b.name, k, mk: b.mk, col: !!b.C, n: 0, cap: 0, h: z[1], r: KIT[b.name].g.boundingSphere?.radius || big, cast: !LOW.test(b.name), wide: big > .85 && !LOW.test(b.name) }); grow(q, 64); return q;
}
function grow(q, cap) {
  const M = new Float32Array(cap * 16), C = q.col ? new Float32Array(cap * 3) : null; if (q.M) M.set(q.M); if (q.C) C.set(q.C); for (const m of [q.mesh, q.pre]) if (m) { m.removeFromParent(); m.dispose(); } Object.assign(q, { M, C, cap }); const two = q.mk === 'leaf', me = q.mesh = new THREE.InstancedMesh(KIT[q.name].g, special[q.mk] || mat(q.k + (two ? 'd' : '')), 0);
  me.instanceMatrix = new THREE.InstancedBufferAttribute(M, 16); me.instanceMatrix.setUsage(THREE.DynamicDrawUsage); if (C) { me.instanceColor = new THREE.InstancedBufferAttribute(C, 3); me.instanceColor.setUsage(THREE.DynamicDrawUsage); } me.customDepthMaterial = depthOf(q.k); me.receiveShadow = true; me.frustumCulled = me.matrixAutoUpdate = false; me.userData.still = 1; root.add(me);
  if (two) { const p = q.pre = new THREE.InstancedMesh(KIT[q.name].g, mat(q.k + 'p'), 0); p.instanceMatrix = me.instanceMatrix; if (C) p.instanceColor = me.instanceColor; p.frustumCulled = p.matrixAutoUpdate = false; p.userData.still = 1; p.renderOrder = -2; root.add(p); }
}
/** Пересобрать списки, когда камера сдвинулась. h — высота обзора: чем она больше, тем реже пересборка и шире запас по краям */
export function cull(cam, h, t) {
  const E = cam.projectionMatrix.elements, mv = Math.max(1.6, h * .06); _dir.setFromMatrixColumn(cam.matrixWorld, 2); if (!stale && cut.p.distanceToSquared(cam.position) < mv * mv && cut.d.dot(_dir) > .9996 && cut.x === E[0] && cut.y === E[5] && t - cut.t < 2) return;
  stale = 0; farOn = h > (farOn ? 26 : 30); cut.p.copy(cam.position); cut.d.copy(_dir); cut.x = E[0]; cut.y = E[5]; cut.t = t; _m.copy(cam.matrixWorld).invert().premultiply(cam.projectionMatrix); _f.setFromProjectionMatrix(_m); const F = _f.planes, S = U.uSunD.value, k = Math.min(2.4, 1 / Math.max(.05, S.y)), pad = mv * 1.35 + .4;
  const see = (x, y, z, r) => { for (let i = 0; i < 6; i++) { const p = F[i], n = p.normal; if (n.x * x + n.y * y + n.z * z + p.constant < -r) return false; } return true; };
  for (const b of used) b.at?.fill(-1); used.length = 0; for (const q of pools.values()) q.n = 0;
  for (const c of shown) { if (!see(c.i * CH + 24, cam.position.y * .1, c.j * CH + 24, 60)) continue; for (const b of c.L) {
    if (!b.M) continue; const q = b.pool ||= pool(b); if (wideOn && !q.wide) continue; const cast = q.cast && (!wideOn || q.h > 2.4), P = b.P, O = b.O; used.push(b);
    for (let o = 0; o < O.length; o++) { const i = O[o], s = P[i * 4 + 3]; if (!s) continue; const x = P[i * 4], y = P[i * 4 + 1] + q.h * s * .5, z = P[i * 4 + 2], r = q.r * s + pad; if (!see(x, y, z, r) && !(cast && see(x - S.x * k * q.h * s, y - q.h * s * .5, z - S.z * k * q.h * s, r))) continue;
      if (q.n === q.cap) grow(q, q.cap * 2); const at = q.n++; b.at[i] = at; for (let u = at * 16, v = i * 16, e = u + 16; u < e;) q.M[u++] = b.M[v++]; if (q.C) { q.C[at * 3] = b.C[i * 3]; q.C[at * 3 + 1] = b.C[i * 3 + 1]; q.C[at * 3 + 2] = b.C[i * 3 + 2]; } }
  } }
  for (const q of pools.values()) { const m = q.mesh, G = farOn || FAST && q.mk !== 'leaf' ? light(q.name) : KIT[q.name].g; if (m.geometry !== G) m.geometry = G; m.count = q.n; m.visible = q.n > 0 && !(ice.on && q.name.startsWith('lily')); if (q.pre) { q.pre.geometry = m.geometry; q.pre.count = q.n; q.pre.visible = m.visible; } m.castShadow = q.cast && (!wideOn || q.h > 2.4); if (!q.n) continue; const A = m.instanceMatrix; A.clearUpdateRanges(); A.addUpdateRange(0, q.n * 16); A.needsUpdate = true; if (q.C) { const C = m.instanceColor; C.clearUpdateRanges(); C.addUpdateRange(0, q.n * 3); C.needsUpdate = true; } }
}
const _c = new THREE.Color();

/** Разметка улиц: переходы, люки, стрелки. Одна сетка на весь город */
function markings() {
  const cv = document.createElement('canvas'); cv.width = 384; cv.height = 128; const g = cv.getContext('2d'); g.fillStyle = '#e9e6dc'; for (let i = 0; i < 6; i++) g.fillRect(4 + i * 21, 3, 12, 122); g.fillRect(186, 40, 12, 84); g.beginPath(); g.moveTo(192, 4); g.lineTo(214, 46); g.lineTo(170, 46); g.fill();
  g.fillStyle = '#26282a'; g.beginPath(); g.arc(320, 64, 58, 0, 7); g.fill(); g.strokeStyle = '#5d5f60'; g.lineWidth = 5; for (const r of [54, 36, 18]) { g.beginPath(); g.arc(320, 64, r, 0, 7); g.stroke(); } for (let a = 0; a < 6.28; a += .52) { g.beginPath(); g.moveTo(320 + 18 * Math.cos(a), 64 + 18 * Math.sin(a)); g.lineTo(320 + 54 * Math.cos(a), 64 + 54 * Math.sin(a)); g.stroke(); }
  g.globalCompositeOperation = 'destination-out'; const r = rng(5); for (let i = 0; i < 900; i++) { g.globalAlpha = .25 + r() * .6; g.fillRect(r() * 256, r() * 128, 1 + r() * 5, 1 + r() * 4); } const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = ANISO; const P = [], V = [], I = [];
  const quad = (x, z, a, w, l, u) => { const c = Math.cos(a), s = Math.sin(a), o = P.length / 3; for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const X = x + c * i * w / 2 + s * j * l / 2, Z = z - s * i * w / 2 + c * j * l / 2; P.push(X, heightAt(X, Z) + .045, Z); V.push((u + (i + 1) / 2) / 3, (1 + j) / 2); } I.push(o, o + 2, o + 1, o, o + 3, o + 2); };
  for (const rd of roads) { if (!rd.town) continue; const n = rd.p.length; let run = 0, next = 9, k = 0; for (let i = 1; i < n - 1; i++) { const [x, z] = rd.p[i], [x2, z2] = rd.p[i + 1], [x0, z0] = rd.p[i - 1], a = Math.atan2(x2 - x0, z2 - z0); run += Math.hypot(x - x0, z - z0); if (run < next || px(mask, x, z, 0) < .5) continue; next = run + 17; const cr = Math.cos(a), sr = -Math.sin(a); if (k % 3 === 0) quad(x, z, a, rd.w * .92, 2.6, 0); else if (k % 3 === 1) quad(x + cr * rd.w * .22, z + sr * rd.w * .22, a, 1.05, 1.05, 2); else { quad(x + cr * rd.w * .25, z + sr * rd.w * .25, a, 1.1, 3.2, 1); quad(x - cr * rd.w * .25, z - sr * rd.w * .25, a + Math.PI, 1.1, 3.2, 1); } k++; } }
  if (!P.length) return; const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); G.setAttribute('uv', new THREE.Float32BufferAttribute(V, 2)); G.setIndex(I); G.computeVertexNormals();
  const m = new THREE.MeshStandardMaterial({ map: t, transparent: true, depthWrite: false, roughness: .85, opacity: .72, polygonOffset: true, polygonOffsetFactor: -2 }); m.onBeforeCompile = s => { s.uniforms.uSeason = U.uSeason; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec2 uSeason;').replace('#include <opaque_fragment>', '#include <opaque_fragment>\ngl_FragColor.a *= 1. - uSeason.y * .85;'); }; const M = new THREE.Mesh(G, m); M.receiveShadow = true; root.add(M);
}
export const uiZoom = { v: 1 }; export const lamps = [], spins = [], neons = [];   // {x,y,z}
function populate() {
  Facade.setup({ inTown, reg: REG, biome: biome(REG), towns: (TOWNS || []).map(t => [(t[0] + t[1]) / 2, (t[2] + t[3]) / 2, Math.max(t[1] - t[0], t[3] - t[2]) / 2]) }); for (const b of buildings) b.refresh();
  const r = rng(77), R0 = r, pick = a => a[r() * a.length | 0], R = (a, b) => a + (b - a) * r(), far = (x, z, d) => !buildings.some(b => { const w = b.m.w + b.m.d + d + 8; if (Math.abs(b.x - x) > w || Math.abs(b.z - z) > w) return false; b.toLocal(x, z, _l); return Math.abs(_l.x) < b.m.w / 2 + d && Math.abs(_l.z) < b.m.d / 2 + d + (b.type === 'gas' && _l.z > 0 ? 8 : 0); }) && (FAR || !(Math.abs(z + 154.5) < 8 && x > -66)), taken = new Map(), occ = { push(o) { const c = Math.floor(o[0] / 8) * 4096 + Math.floor(o[1] / 8); taken.has(c) ? taken.get(c).push(o) : taken.set(c, [o]); big = Math.max(big, o[2]); } }; let big = 0;   // занятые места лежат по клеткам 8 м: перебор всех съедал секунды запуска
  const ok = (x, z, d) => { const m = big + d; for (let i = Math.floor((x - m) / 8); i <= Math.floor((x + m) / 8); i++) for (let j = Math.floor((z - m) / 8); j <= Math.floor((z + m) / 8); j++) for (const o of taken.get(i * 4096 + j) || []) if ((o[0] - x) ** 2 + (o[1] - z) ** 2 < (o[2] + d) ** 2) return false; if (!far(x, z, 1.2)) return false; occ.push([x, z, d]); return true; };
  const KIN = { sedan: ['sedan', 'hatch', 'sedan', 'hatch', 'sport'], wagon: ['wagon', 'limo', 'wagon'], van: ['van', 'buhan'], pickup: ['pickup', 'niva'], truck: ['truck', 'dump', 'tanker', 'fire'] };   // родня кузова: место и номер узла те же, машины разные
  const wreck = (t, X, Z, A, col, r = R0, o = { kind: 'wreck', hp: 4 }) => { { const L = KIN[t]; if (L) t = L[hash(X * 7.7, Z * 3.3) * L.length | 0]; } put('car_' + t, X, Z, { a: A, col: /sedan|wagon|hatch|sport|limo/.test(t) ? col : 0, mat: 'wreck', ...o }); const k = KIT['car_' + t]; for (const wz of k.wz) for (const sx of [1, -1]) if (r() < .85) put(k.wr > .43 ? 'wheel_big' : 'wheel', X + Math.sin(A) * wz + Math.cos(A) * sx * k.wx, Z + Math.cos(A) * wz - Math.sin(A) * sx * k.wx, { a: A, y: heightAt(X, Z) + k.wr, ghost: 1 }); };
  // --- город: фонари, машины, мусор
  for (const rd of roads) {
    const n = rd.p.length; for (let i = 2; i < n - 2; i++) {
      const [x, z] = rd.p[i], [x2, z2] = rd.p[i + 1], a = Math.atan2(x2 - x, z2 - z), nx = Math.cos(a), nz = -Math.sin(a), s = i % 2 ? 1 : -1;
      if (rd.town && i % 8 === 3 && !nearOther(rd, x, z, 3)) { const d = s * (rd.w / 2 + .7), X = x + nx * d, Z = z + nz * d; if (far(X, Z, .4)) { occ.push([X, Z, .5]); put('lamp', X, Z, { a: a - s * Math.PI / 2 }); lamps.push({ x: X - nx * s * 1.4, y: heightAt(X, Z) + 5.9, z: Z - nz * s * 1.4, power: 60, range: 17, on: hash(X, Z) > .3, flick: hash(Z, X) > .75 }); } }
      if (rd.run) { if (i % 6 === 2) for (const q of [1, -1]) { const d = q * (rd.w / 2 + 1), X = x + nx * d, Z = z + nz * d; put('lantern', X, Z, { a: a + q * Math.PI / 2 }); lamps.push({ x: X, y: heightAt(X, Z) + 3.6, z: Z, power: 26, range: 11, on: hash(X, Z) > .5, flick: 1 }); } continue; }
      if (!rd.town && rd.w > 8 && i % 9 === 4) { const d = rd.w / 2 + 2.6; put('pole', x + nx * d, z + nz * d, { a }); }
      if (r() < (rd.town ? .17 : .04)) { const d = s * R(rd.w * .16, rd.w * .4), X = x + nx * d, Z = z + nz * d; if (ok(X, Z, 3.2)) { const t = pick(['sedan', 'sedan', 'wagon', 'van', 'pickup', 'police', 'sedan', 'truck', 'bus']), big = t === 'bus' || t === 'truck'; if (big && r() < .45) continue; const A = a + (s > 0 ? 0 : Math.PI) + R(-.35, .35) * (r() < .4 ? 3 : 1), col = pick(['#b8382c', '#3f6a94', '#d8d4c8', '#c89a34', '#5a7a5a', '#8a8d92', '#2f3338', '#a86a3a']); wreck(t, X, Z, A, col); } }
      // мелочь вдоль тротуара: своя случайность, чтобы остальной город не сдвинулся
      if (rd.town && !rd.run) for (const q of [1, -1]) { const v = hash(x * 3.1 + q, z * 1.7), side = (nm, off, o) => { const d = q * (rd.w / 2 + off), X = x + nx * d, Z = z + nz * d; if (ground(X, Z).slab < .4 || nearOther(rd, x, z, 2) || !ok(X, Z, .7)) return; occ.push([X, Z, .9]); put(nm, X, Z, { a: a - q * Math.PI / 2, ...o }); }, w = (i + (q > 0 ? 3 : 0)) % 6;
        if (w === 0) side(v < .55 ? 'planter' : 'tub', 1.15, { mat: 'leaf' }); else if (w === 3 && v < .5) side(['hydrant', 'bin', 'powerbox', 'bin'][v * 8 | 0], 1.1); else if (w === 5 && v < .45) side(v < .2 ? 'cafe' : 'bikes', 2.1, v < .2 ? {} : { a: a - q * Math.PI / 2 + Math.PI / 2 }); else if (w === 1 && v < .4) for (const t of [-1, 0, 1]) { const d = q * (rd.w / 2 + .55), X = x + nx * d + Math.sin(a) * t * 1.5, Z = z + nz * d + Math.cos(a) * t * 1.5; if (ground(X, Z).slab > .4 && far(X, Z, .3)) put('bollard', X, Z, {}); } }
      // машины у бордюра: своя случайность и без ресурсов, чтобы старые сохранения не сдвинулись
      if (rd.town && !rd.run && hash(z * 2.3, x * 1.1) < .3 && !nearOther(rd, x, z, 5)) { const v = hash(x * 5.3, z), q = v < .5 ? 1 : -1, d = q * (rd.w / 2 - 1.05), X = x + nx * d, Z = z + nz * d, t = ['sedan', 'wagon', 'van', 'pickup', 'police', 'moto', 'sedan', 'tractor', 'wagon', 'truck'][hash(z, x * 3.7) * 10 | 0]; if (KIT['car_' + t]?.wz && ok(X, Z, 3)) wreck(t, X, Z, a + (q > 0 ? 0 : Math.PI) + (v - .5) * .14, ['#b8382c', '#3f6a94', '#d8d4c8', '#c89a34', '#5a7a5a', '#8a8d92', '#6a4a7a', '#a86a3a'][v * 97 % 8 | 0], () => hash(X, Z + v), {}); }
      if (rd.town && !rd.run && nearOther(rd, x, z, 7) && !nearOther(rd, x, z, 3) && hash(x, z) < .5) { const d = rd.w / 2 + .8, X = x + nx * d, Z = z + nz * d; if (ground(X, Z).road < .3 && far(X, Z, .4) && ok(X, Z, .6)) { occ.push([X, Z, .8]); put('signal', X, Z, { a: a - Math.PI / 2 - Math.PI / 2 }); } }
      if (rd.town && r() < .5) { const d = s * R(rd.w * .3, rd.w / 2 + 2.6); put('debris' + (1 + (r() * 3 | 0)), x + nx * d, z + nz * d, { a: R(0, 6.3), ghost: 1 }); }
      if (rd.town && r() < .1) { const d = s * (rd.w / 2 + R(1.4, 2.8)), X = x + nx * d, Z = z + nz * d; if (ground(X, Z).road < .1 && ok(X, Z, 1.6)) put(pick(['rubble1', 'rubble1', 'rubble2', 'barrels', 'bench', 'dumpster']), X, Z, { a: a - s * Math.PI / 2, kind: 'trash', hp: 1 }); }
    }
  }
  const fix = (n, x, z, deg = 0, o = {}) => { occ.push([x, z, 2.4]); return put(n, x, z, { a: deg * Math.PI / 180, ...o }); };
  for (const [, x, z, a] of BUS) fix('busstop', x, z, a); if (!FAR) { fix('billboard', -128, 28, 150); fix('billboard', 24, 34, 200); fix('sign_road', -40, 16, -80); fix('watertower', 22, -20); fix('sign_stop', 93.6, 12.5, 90); fix('sign_stop', 172, 12.5, 90);
  for (const [x, z, a] of [[128, 120, 0], [135, 120, 4], [128, 122.8, 0], [172, 128, 90], [172, 121, 88], [130, 156, 12]]) fix('container', x, z, a, { col: pick(['#b8482c', '#3f6a94', '#c8862e', '#6a7a5a']), kind: 'crate', hp: 1 }); }
  for (const [x, z] of FIRES) fix('fire', x, z, 0, { mat: 'lit' });
  if (!FAR) for (const [x, z, a] of [[30, 16, 90], [30, 20, 84], [30, 24.5, 96], [214, 17, 90], [214, 22, 85]]) fix('jersey', x, z, a);
  for (const [n, x, z, a = 0] of DECO) { if (FAR && (lavaAt(x, z) || n[0] === 'c' && n.startsWith('car_'))) { if (n.startsWith('car_')) wreck(n.slice(4), x, z, a * Math.PI / 180); continue; } if (FAR && /palm|cactus|mesa|basalt|bones|hay|wild|reed|totem|lounge|spikes|wire/.test(n) && (ground(x, z).road > .1 || !far(x, z, .8) || heightAt(x, z) < WATER_Y + .2 && n !== 'reed')) continue; const e = fix(n, x, z, a, /container/.test(n) ? { kind: 'crate', hp: 1, col: pick(['#b8482c', '#3f6a94', '#c8862e', '#6a7a5a']) } : /barrels|rubble/.test(n) ? { kind: 'trash', hp: 1 } : /^rock/.test(n) ? { kind: 'rock', hp: 6 } : /palm|cactus|wild|reed/.test(n) ? { mat: 'leaf' } : /basalt/.test(n) ? { kind: 'rock', hp: 6 } : /specimen|pod|fumarole|totem/.test(n) ? { mat: 'lit' } : n === 'ship' ? { y: WATER_Y - .2 } : /boat|buoy/.test(n) ? { y: WATER_Y - .1 } : /pier/.test(n) ? { y: WATER_Y + .15, ghost: 1 } : n === 'coaster' ? { mat: 'lit', ghost: 1 } : /ferris|lighthouse|stall|carousel/.test(n) ? { mat: 'lit' } : {}); if (KIT[n].spin) spins.push({ n, x, z, y: e.y, a: e.a }); if (KIT[n].light) lamps.push({ x: x + KIT[n].light[0], y: e.y + KIT[n].light[1], z: z + KIT[n].light[2], power: 60, range: 22, on: 1, flick: n === 'stall' }); }
  if (!FAR) { for (let x = -54; x < RAIL_END; x += 12) if (!RAIL_GAPS.some(g => g.includes(x))) put('rail', x, -152, { a: Math.PI / 2, ghost: 1 }); for (const x of [-42, -30, -18, 78, 90, 102, 114, 126, 138]) put('rail', x, -157.6, { a: Math.PI / 2, ghost: 1 }); for (const x of [-40, -26, 96, 110, 124]) fix('wagon', x, -157.6, 90, { kind: 'crate', hp: 1, y: heightAt(x, -157.6) + .2 });
  for (const [x, z] of [[205, -214], [210, -208], [203, -207]]) fix('silo', x + 8, z); fix('barrels', 178, -194); fix('barrels', 171, -196, 40);
  for (let i = 0; i < 9; i++) { fix('fence_net', 128 + i * 3 - 6, 159, 0); fix('fence_net', 150 + i * 3, -182 + 0, 0); } }
  for (const b of buildings) { if (b.type === 'house' || b.type === 'brickhouse' || b.type === 'barn') { const W = b.m.w / 2 + 4, D = b.m.d / 2 + 3.6, q = {}; for (let x = -W + 1.5; x < W; x += 3) { if (r() < .85) { b.toWorld(x, -D, q); if (isFree(q.x, q.z, .4)) put('fence_wood', q.x, q.z, { a: b.a }); } } for (let z = -D + 1.5; z < D - 1; z += 3) for (const s of [1, -1]) if (r() < .8) { b.toWorld(s * W, z, q); if (isFree(q.x, q.z, .4) && far(q.x, q.z, .5)) put('fence_wood', q.x, q.z, { a: b.a + Math.PI / 2 }); } }
    if (r() < .7) { const q = b.toWorld(b.m.w / 2 + 1.4, R(-2, 2), {}); if (ok(q.x, q.z, 1)) put(pick(['dumpster', 'barrels', 'rubble1']), q.x, q.z, { a: b.a + Math.PI / 2, kind: 'trash', hp: 1 }); } }
  // --- природа
  /** Растения дальнего края: три набора — обычный, мрачный, светлый */
  const farTree = (x, z, w, q, out, town) => { const md = mood(x, z), k = w * .62 * FAR.wood * (md > .5 && FAR.sand ? 4 : 1), T = FAR.trees || [['oak1', 'birch1', 'dead1'], ['dead1', 'dead2'], ['oak1', 'birch2']]; if (V && Math.hypot(x - V.x, z - V.z) < 120) return 1; if (q < k || town && q > .95) { const [a, b, c] = T, t = pick(md < -.35 && r() < .7 ? b : md > .3 && r() < .75 ? c : a); put(t, x, z, { a: R(0, 6.3), s: R(.78, 1.18), mat: 'leaf', kind: out ? 0 : 'tree', hp: 4, col: `hsl(${R(20, 50)},12%,${R(80, 97)}%)` }); if (r() < .3 && !out && !FAR.sand && !FAR.rock) put(pick(['bush1', 'bush2', FAR.trop ? 'wild1' : 'mushroom']), x + R(-1.8, 1.8), z + R(-1.8, 1.8), { a: R(0, 6), s: R(.7, 1.1), mat: 'leaf', ghost: 1 }); return 1; }
    if (q < k + .045) { put(pick(FAR.rock ? ['basalt1', 'basalt2', 'rock4'] : ['rock1', 'rock2', 'rock4', 'rock3']), x, z, { a: R(0, 6), s: R(.7, 1.1), kind: 'rock', hp: 4 }); return 1; } if (q < k + .08 && !out && (FAR.sand || FAR.rock ? md > .4 : 1)) return 0 * put(pick(['berry', 'log', 'stump', 'berry', 'bush2']), x, z, { a: R(0, 6), mat: 'leaf', s: R(.85, 1.15) }).a || 1; return 1; };
  for (let gx = -HALF - 40; gx < HALF + 40; gx += 4.4) for (let gz = -HALF - 40; gz < HALF + 40; gz += 4.4) {
    const x = gx + R(-1.9, 1.9), z = gz + R(-1.9, 1.9), out = Math.max(Math.abs(x), Math.abs(z)) > HALF - 6, w = out ? 1 : wild(x, z), h = heightAt(x, z); if (h < WATER_Y + .25 || !out && (!isFree(x, z) || !far(x, z, 2.6)) || !FAR && Math.abs(z + 154.5) < 8.5 && x > -66 || lavaAt(x, z)) continue;
    const town = inTown(x, z), q = r(); if (FAR && farTree(x, z, w, q, out, town)) continue;
    if (q < w * .62) { const con = fbm(x * .02 + 3, z * .02) > .44, md = mood(x, z), t = md < -.35 && r() < .6 ? pick(['dead1', 'dead2', 'pine3', 'dead1']) : md > .3 && r() < .7 ? pick(['birch1', 'birch2', 'oak1', 'birch2']) : con ? pick(['pine1', 'pine2', 'pine3', 'pine1', 'pine2', 'birch1', 'dead1']) : pick(['birch1', 'birch2', 'oak1', 'birch2', 'pine3', 'pine1', 'dead2']); put(t, x, z, { a: R(0, 6.3), s: R(.78, 1.18), mat: 'leaf', kind: out ? 0 : 'tree', hp: 4, col: `hsl(${R(20, 50)},${con ? 8 : 18}%,${R(80, 97)}%)` }); if (r() < .35 && !out) put(pick(['bush1', 'bush2', 'mushroom']), x + R(-1.8, 1.8), z + R(-1.8, 1.8), { a: R(0, 6), s: R(.7, 1.1), mat: 'leaf', ghost: 1 }); }
    else if (q < w * .62 + .035) put(pick(['rock1', 'rock2', 'rock1', 'rock4', 'rock3']), x, z, { a: R(0, 6), s: R(.8, 1.2), kind: 'rock', hp: 4 }); else if (q < w * .62 + .075 && !out) put(pick(['berry', 'log', 'stump', 'berry', 'bush2', 'mushroom']), x, z, { a: R(0, 6), mat: 'leaf', s: R(.85, 1.15), }).name = 0; else if (town && q > .93) put(pick(['oak1', 'birch1', 'bush2', 'bush1', 'birch2']), x, z, { a: R(0, 6), s: R(.6, .9), mat: 'leaf', kind: 'tree', hp: 4 });
  }
  for (const b of batch.values()) if (b.name === 'berry' || b.name === 'log' || b.name === 'mushroom') for (const e of b.L) if (!e.node && isFree(e.x, e.z, .5)) { const n = { id: ++uid, x: e.x, z: e.z, kind: b.name === 'log' ? 'log' : 'berry', name: b.name, hp: b.name === 'log' ? 3 : 1, max: b.name === 'log' ? 3 : 1, e, r: .6 }; e.node = n; nodes.set(n.id, n); if (e.c) e.c.node = n; }
  // стартовая поляна: сразу есть что собрать
  if (!FAR) for (const [n, x, z, k, hp] of [['log', -168.5, -151, 'log', 3], ['rock1', -174.5, -144, 'rock', 4], ['rock4', -170, -144.5, 'rock', 4], ['berry', -176.5, -149, 'berry', 1], ['stump', -167.5, -146, 0, 1]]) put(n, x, z, { a: x, mat: n === 'berry' ? 'leaf' : 'prop', kind: k, hp });
  /** Дома, вставшие после расстановки: волна 1 до мелочей, волна 2 после всего, чтобы номера старых находок не сдвинулись */
  const wave = k => { const late = SITES.filter(q => q[7] === k).map(q => { const b = new Building(q); buildings.push(b); root.add(b.obj); if (!under(b.z) && sloped(b)) addPad(b); return b; }); wipe(e => late.some(b => { b.toLocal(e.x, e.z, _l); return Math.abs(_l.x) < b.m.w / 2 + 1.4 && Math.abs(_l.z) < b.m.d / 2 + 1.8 || k > 1 && e.b.mk && /leaf|low/.test(e.b.mk) && Math.abs(_l.x) < b.m.w / 2 + 1 && _l.z > 0 && _l.z < b.m.d / 2 + 11; })); };
  wave(1); litter(ok, far, wreck); signs(); if (TRAM) tramway(ok); wave(2);
}
/** Убрать уже расставленное с занятого места; номера остальных находок не меняются */
function wipe(hit) { for (const b of batch.values()) for (const e of b.L) if (hit(e)) { e.k = 0; if (e.c) e.c.off = true; if (e.node) nodes.delete(e.node.id); } }
/** Трамвай: ось пути z, концы, остановки, места обрыва провода. Только в родном крае */
export const TRAM = FAR ? null : { z: 20, x0: 38, x1: 470, stops: [[64, 'Аптека'], [122, 'Больница'], [166, 'Универсам'], [246, 'Заправка'], [336, 'Новый Северск'], [396, 'Торговый дом'], [456, 'Поликлиника']], wires: [90, 224, 372] }, tramPoles = [], tramStops = [];
function tramway(ok) {
  const { z, x0, x1, stops } = TRAM; if (!KIT.tramrail) return; wipe(e => Math.abs(e.z - z) < 3.1 && e.x > x0 && e.x < x1 && !/^(car_|wr_|wheel|manhole)/.test(e.b.name)); for (let x = x0 + 6; x < x1; x += 12) put('tramrail', x, z, { a: Math.PI / 2, ghost: 1 });
  for (let x = x0 + 2; x <= x1; x += 24) for (const [k, s] of [[0, 1], [0, -1], [4, 1], [4, -1], [-4, 1], [-4, -1]]) { const X = x + k, Z = z + s * 5.3; if (ground(X, Z).road > .3 || !ok(X, Z, .3)) continue; put('trampole', X, Z, { a: s * Math.PI / 2 }); tramPoles.push(X); break; }
  for (const [x] of stops) for (const [k, s] of [...Array(27).keys()].map(i => (i + 1 >> 1) * (i % 2 ? 1 : -1)).flatMap(k => [[k, 1], [k, -1]])) { const X = x + k, Z = z + s * 6.6; if (ground(X, Z).road > .3 || !ok(X, Z, 1.9)) continue; put('tramstop', X, Z, { a: s > 0 ? Math.PI : 0 }); tramStops.push([X, Z]); break; }
}
/** Спрятать мелочь набора в круге: колёса убранной машины */
export function sweep(x, z, r, re) { for (const b of batch.values()) if (re.test(b.name)) for (const e of b.L) if ((e.x - x) ** 2 + (e.z - z) ** 2 < r * r) setM(e, 0); }
/** Вывески, объявления и пожарные лестницы на городских домах: живут на стене и прячутся вместе с ней */
function signs() {
  for (const b of buildings) { if (!KIT.blade1 || !/^(flats|panel|stalin|town|pharm|bakery|sky\d)$/.test(b.type) || !inTown(b.x, b.z)) continue; const v = hash(b.x * 1.3, b.z * 2.1), { w, d } = b.m, L = [];
    if (v < .75) { b.neon = v < .55; L.push([b.roof, 'blade' + (1 + (v * 997 % 5 | 0)), (v * 31 % 1 > .5 ? 1 : -1) * (w / 2 - .35), 3.5, d / 2, 0, 1]); if (b.neon) { const q = b.toWorld(L[0][2], d / 2 + .6, {}); neons.push({ x: q.x, y: b.y, z: q.z, r: 4.6, h: -1, k: .8, col: ['#7ad8ff', '#ffb84a', '#ff7ac8', '#ffe070', '#7affc0'][v * 997 % 5 | 0], b, f: v * 71 % 1 < .4 ? v * 9 : 0 }); b.refresh(); } } if (v * 53 % 1 < .7) L.push([b.shell, 'posters', w / 2 + .01, .95, 0, 90, .72]); if (w > 14 && v * 17 % 1 < .6) L.push([b.roof, 'fireesc', -w / 2, 3.1, 0, -90, 1]);
    for (const [g, n, x, y, z, a, k] of L) { const m = part(n, b.mat); m.position.set(x, y, z); m.rotation.y = a * Math.PI / 180; m.scale.setScalar(k); g.add(m); m.updateMatrixWorld(true); } }
}

/** Мелочи мира: папоротник и находки в лесу, цветы на лугу, брошенные вещи у дорог. Случайность своя (hash), ресурсов нет: старые сохранения не сдвигаются */
/** Места сцен из saga.js: здесь обломки на дороге встали бы между камерой и людьми */
const STAGE = [[-65, 114, 40], [136, -57, 22], [89, -3, 18], [160, -198, 26], [-394, 372, 24]];
let LQ = 1; function litter(ok, near, wreck) {
  const WOOD = ['logmoss', 'anthill', 'twigs', 'fern', 'twigs', 'camp', 'fern', 'logmoss', 'stand', 'fern', 'twigs', 'picnic', 'fern', 'logmoss', 'case', 'fern'], SIDE = ['tires', 'case', 'twigs', 'cart', 'mattress', 'boxes', 'pram', 'bags', 'pallet', 'bags', 'tires', 'case'], TOWN = ['bags', 'boxes', 'pallet', 'bags', 'mailbox', 'cart', 'vending', 'boxes', 'pram', 'phonebox', 'bags', 'mattress', 'case', 'tires'], SOFT = /weed|sapling|rose|cattail|fern|twigs|bloom|case|cart|pram|bags|boxes|mattress/, G = 5;
  const lay = (n, x, z, a, s = 1) => KIT[n] && (LQ || !SOFT.test(n) || hash(x, z) > .5) && put(n, x, z, { a, s, ghost: SOFT.test(n), ...(/bloom|fern|weed|sapling|rose|cattail/.test(n) ? { mat: 'leaf' } : {}) });
  if (!FAR || !FAR.sand && !FAR.rock) for (let gx = -HALF + 12; gx < HALF - 12; gx += G) for (let gz = -HALF + 12; gz < HALF - 12; gz += G) {
    const h = hash(gx * .37, gz * .91), k = hash(gz * .53, gx * .29), x = gx + (h - .5) * 5, z = gz + (k - .5) * 5; if (heightAt(x, z) < WATER_Y + .3 || !isFree(x, z, .15) || lavaAt(x, z) || inTown(x, z) && k > .3) continue; const w = wild(x, z), q = hash(x, z * 1.3);
    if (w > .5) { if (q < .62 && ok(x, z, .9)) { const n = q < .38 ? (k < .7 ? 'fern' : 'twigs') : WOOD[k * 16 | 0]; lay(n, x, z, h * 6.28, .8 + k * .4); if (n === 'fern') for (const t of [1, 2]) lay('fern', x + Math.sin(h * 9 + t * 2.2) * 1.1, z + Math.cos(h * 9 + t * 2.2) * 1.1, t + k, .55 + h * .4); } }
    else if (vnoise(x * .045 + 7, z * .045) > .5 ? q < .75 : q < .1) { if (!near(x, z, 1)) continue; const c = 1 + (vnoise(x * .02, z * .02 + 50) * 3 | 0) % 3; lay('bloom' + c, x, z, h * 6.28, .75 + k * .6); if (k < .5) lay('bloom' + (1 + c % 3), x + 1.2, z + h, k * 6, .6 + h * .4); }
    else if (q > .994 && ok(x, z, 2)) lay('scare', x, z, h * 6.28);
  }
  for (const rd of roads) for (let i = 3; i < rd.p.length - 3; i++) for (const s of [1, -1]) {
    const [x, z] = rd.p[i], [x2, z2] = rd.p[i + 1], a = Math.atan2(x2 - x, z2 - z), v = hash(x * 2.7 + s, z * 3.3), u = hash(z * 1.9, x * .7 + s), town = rd.town && !rd.run; if (v > (town ? .34 : rd.w > 8 ? .26 : .1)) continue;
    const L = town ? TOWN : SIDE, n = !town && rd.w > 8 && u > .72 ? 'guard' : L[u * 1.38 * L.length % L.length | 0], fix = /mailbox|vending|phonebox|guard/.test(n), d = s * (rd.w / 2 + (n === 'guard' ? .9 : fix ? 1.3 : 1 + u * 2)), X = x + Math.cos(a) * d, Z = z - Math.sin(a) * d; if (ground(X, Z).road > .25 || heightAt(X, Z) < WATER_Y + .3 || lavaAt(X, Z) || nearOther(rd, X, Z, 2) || !ok(X, Z, n === 'guard' ? 2 : .9)) continue;
    lay(n, X, Z, n === 'guard' ? a + Math.PI / 2 : fix ? a - s * Math.PI / 2 : v * 60);
  }
  // --- разруха: остовы, тела, развалины. Всё своё, поэтому старые сохранения не сдвигаются
  const by = (a, h) => a[h * 997 % a.length | 0], node = (n, x, z, a, kind, hp, o = {}) => KIT[n] && put(n, x, z, { a, kind, hp, ...o });
  for (const rd of roads) if (!rd.run) for (let i = 3; i < rd.p.length - 3; i++) {
    const [x, z] = rd.p[i], [x2, z2] = rd.p[i + 1], a = Math.atan2(x2 - x, z2 - z), v = hash(x * 4.1, z * 2.9), u = hash(z * 5.7, x * 1.3), s = u > .5 ? 1 : -1, at = d => [x + Math.cos(a) * d, z - Math.sin(a) * d]; if (nearOther(rd, x, z, 4)) continue;
    if (v < (rd.town ? .05 : .045)) { const [X, Z] = at(s * rd.w * (rd.w > 8 ? .3 : .42)); if (heightAt(X, Z) > WATER_Y + .3 && !lavaAt(X, Z) && ok(X, Z, 3.4)) { node(by(['wr_burnt', 'wr_crush', 'wr_flip', 'wr_burnt', 'wr_crush'], u), X, Z, a + (u - .5) * 2.6, 'wreck', 6); if (u < .7) node(by(['body1', 'body2', 'body3'], v * 7), X + Math.cos(a) * s * -2.6, Z - Math.sin(a) * s * -2.6, u * 40, 'trash', 1, { ghost: 1 }); } }
    else if (v < (rd.town ? .12 : .07)) { const [X, Z] = at((u - .5) * rd.w * 1.2); if (!lavaAt(X, Z) && heightAt(X, Z) > WATER_Y + .2 && near(X, Z, .8)) node(by(['body1', 'body2', 'bodybag', 'body3', 'body1'], u), X, Z, v * 90, 'trash', 1, { ghost: 1 }); }
    else if (v < (rd.town ? .135 : .1)) { const [X, Z] = at(s * (rd.w / 2 + 5.5)); if (heightAt(X, Z) > WATER_Y + .4 && isFree(X, Z, 4) && near(X, Z, 5) && ok(X, Z, 5)) node(by(['wr_bus', 'crater', 'wr_tank', 'wr_heli', 'barrier', 'wr_bus', 'grave2'], hash(X, Z)), X, Z, a + (u - .5) * 1.2, u > .8 ? 0 : 'wreck', 10); }
  }
  if (!FAR || !FAR.sand && !FAR.rock) for (let gx = -HALF + 30; gx < HALF - 30; gx += 27) for (let gz = -HALF + 30; gz < HALF - 30; gz += 27) {
    const h = hash(gx * 1.7, gz * .43), k = hash(gz * 1.1, gx * .77), x = gx + (h - .5) * 18, z = gz + (k - .5) * 18; if (h * 7 % 1 > .42 || heightAt(x, z) < WATER_Y + .5 || Math.hypot(x - SPAWN.x, z - SPAWN.z) < 24 || !isFree(x, z, 4.5) || !near(x, z, 5) || ground(x, z).road > .1 || Math.abs(heightAt(x + 3, z) - heightAt(x - 3, z)) > 1.3 || !ok(x, z, 4.6)) continue;
    const t = inTown(x, z); node(by(t ? ['derel1', 'derel3', 'derel1', 'derel3'] : ['derel2', 'derel4', 'derel1', 'derel4', 'derel2', 'grave2'], k), x, z, Math.round(k * 4) * Math.PI / 2 + (h - .5) * .5, 'trash', 5); if (k > .35) node(k > .6 ? 'skelet' : 'body2', x + 3.9 * (h > .2 ? 1 : -1), z + 2.4, k * 50, 'trash', 1, { ghost: 1 }); lay('sapling1', x + 4.2, z - 2.4, h * 9, .8 + k * .5); lay('weed1', x - 3.8, z + 2.6, k * 9); lay('rosebush', x - 1, z + 3.9, k * 5, .8);
  }
  // --- плотный город: тумбы, ларьки и реклама на тротуарах, баррикады на мостовой, бельё, песочницы и гаражи во дворах
  if (KIT.tumba) { const SIZE = { kiosk1: 2.2, kiosk2: 2.4, garbage: 1.9, roadjunk: 2.8, garages: 5.8, laundry2: 3, trafo: 2.3, sandpit: 2.4, polefall: 3 }, set = (n, x, z, a, d) => { const R = SIZE[n] || 1; if (lavaAt(x, z) || heightAt(x, z) < WATER_Y + .3 || !near(x, z, R + (d || .4)) || !ok(x, z, R)) return; if (R > 2) wipe(e => /leaf/.test(e.b.mk) && (e.x - x) ** 2 + (e.z - z) ** 2 < R * R); put(n, x, z, { a, ghost: n === 'manhole' }); };
    for (const rd of roads) if (rd.town && !rd.run) for (let i = 3; i < rd.p.length - 3; i++) for (const s of [1, -1]) {
      const [x, z] = rd.p[i], [x2, z2] = rd.p[i + 1], a = Math.atan2(x2 - x, z2 - z), v = hash(x * 6.1 + s, z * 2.3), u = hash(z * 4.7, x * 3.9 + s), at = d => [x + Math.cos(a) * d * s, z - Math.sin(a) * d * s]; if (nearOther(rd, x, z, 4)) continue;
      if (v < .3) { const n = ['tumba', 'kiosk1', 'adbox', 'clock', 'garbage', 'kiosk2', 'adbox', 'tumba', 'garbage'][u * 9 | 0], [X, Z] = at(rd.w / 2 + (/kiosk/.test(n) ? 2.7 : 1.7)); if (ground(X, Z).road < .15) set(n, X, Z, a + s * Math.PI / 2 + (n === 'adbox' ? Math.PI / 2 : 0) + Math.PI); }
      else if (v > .955) { const [X, Z] = at(rd.w * .28); set(['roadjunk', 'manhole', 'polefall', 'manhole'][u * 4 | 0], X, Z, u < .25 ? a + (v - .97) * 9 : a + (u - .6) * .8); }
    }
    for (let gx = -HALF + 20; gx < HALF - 20; gx += 13) for (let gz = -HALF + 20; gz < HALF - 20; gz += 13) { const h = hash(gx * 1.9, gz * 2.7), k = hash(gz * 3.1, gx * 1.3), x = gx + (h - .5) * 6, z = gz + (k - .5) * 6; if (!inTown(x, z) || h * 13 % 1 > .7) continue; const n = ['laundry2', 'sandpit', 'garages', 'laundry2', 'trafo', 'garbage'][k * 6 | 0], R = SIZE[n]; if ([[0, 0], [R, 0], [-R, 0], [0, R], [0, -R]].some(([p, q]) => ground(x + p, z + q).road > .1)) continue; set(n, x, z, Math.round(h * 4) * Math.PI / 2, 1.2); }
  }
  // --- поросль: бурьян вдоль дорог, молодняк в поле, рогоз у воды
  if (!FAR || !FAR.sand && !FAR.rock) for (let gx = -HALF + 10; gx < HALF - 10; gx += 3.7) for (let gz = -HALF + 10; gz < HALF - 10; gz += 3.7) {
    const h = hash(gx * 2.3, gz * 1.9), k = hash(gz * 2.9, gx * 1.7), x = gx + (h - .5) * 3.4, z = gz + (k - .5) * 3.4, y = heightAt(x, z); if (lavaAt(x, z)) continue;
    if (y < WATER_Y + .3) { if (y > WATER_Y - .45 && h < .55) lay('cattail', x, z, k * 6, .8 + h * .7); else if (y > WATER_Y - 1.7 && y < WATER_Y - .3 && h > .8 && !FAR?.sea) put(k < .5 ? 'lily1' : 'lily2', x, z, { a: k * 60, s: .8 + k * .7, y: WATER_Y + .015, ghost: 1 }); else if (y > WATER_Y && h > .55) put(h > .985 ? 'driftwood' : k < .5 ? 'pebble1' : 'pebble2', x, z, { a: k * 60, s: .9 + k * .8, ghost: 1 }); continue; } if (h > (LQ ? .34 : .16) || !isFree(x, z, .3) || !near(x, z, .8)) continue; const w = wild(x, z), g = ground(x, z); if (g.road > .12 || g.slab > .3) continue;
    const q = k * 10 % 1; if (w > .5 ? q < .35 : q < .42) lay(k < .5 ? 'weed1' : 'weed2', x, z, k * 60, .7 + h * 1.6); else if (q < .6) lay('fern', x, z, k * 60, .6 + h); else if (q < .74 && ok(x, z, 1.2)) lay(k < .5 ? 'sapling1' : 'sapling2', x, z, k * 60, .75 + h * 1.8); else if (q < .84 && ok(x, z, 1.2)) lay('rosebush', x, z, k * 60, .7 + h);
  }
  // --- заторы: брошенные машины по две-четыре у края дороги. В самом конце, чтобы номера старых находок не сдвинулись
  for (const rd of roads) if (!rd.run && rd.w > 4) for (let i = 4; i < rd.p.length - 4; i++) {
    const [x, z] = rd.p[i], [x2, z2] = rd.p[i + 1], a = Math.atan2(x2 - x, z2 - z), v = hash(x * 7.7, z * 3.3), s = hash(z * 2.1, x * 9.1) > .5 ? 1 : -1; if (v > (rd.town ? .075 : .05) || nearOther(rd, x, z, 6) || !FAR && STAGE.some(([a, b, r]) => Math.hypot(x - a, z - b) < r)) continue;
    const n = 2 + (v * 991 | 0) % 3; for (let k = 0; k < n; k++) { const h = hash(x + k * 3.7, z - k), l = k * 5.6 + h * 1.4, d = s * rd.w * (rd.w > 8 ? .3 : .44) + (h - .5) * .9, X = x + Math.sin(a) * l + Math.cos(a) * d, Z = z + Math.cos(a) * l - Math.sin(a) * d, u = hash(X, Z); if (heightAt(X, Z) < WATER_Y + .3 || lavaAt(X, Z) || !ok(X, Z, 2.7)) continue; if (u < .22) node(by(['wr_burnt', 'wr_crush', 'wr_flip'], h), X, Z, a + (u - .1) * 3, 'wreck', 6); else { const t = by(['sedan', 'wagon', 'van', 'pickup', 'sedan', 'police', 'wagon', 'truck'], u); wreck(t, X, Z, a + (s > 0 ? 0 : Math.PI) + (h - .5) * .7, ['#b8382c', '#3f6a94', '#d8d4c8', '#c89a34', '#5a7a5a', '#8a8d92', '#6a4a7a'][h * 97 % 7 | 0], () => hash(X, Z + k)); } }
  }
}

// ---------- трава вокруг камеры ----------
const BARE = FAR?.sand ? .4 : FAR?.rock ? .1 : 0;
/** Метры, по которым ездят караваны: трава там не растёт */
export const ruts = new Set(), rut = (x, z) => Math.round(x) * 8192 + Math.round(z);
class Grass {
  constructor(scene, n) { this.n = n; this.m = new THREE.InstancedMesh(KIT.grass.g, mat('grass#c'), n); this.m.receiveShadow = true; this.m.frustumCulled = false; this.m.setColorAt(0, _c.set('#fff')); scene.add(this.m); this.cx = 1e9; this.cells = new Map(); }
  /** Клетка 8 на 8 м считается один раз: на ходу добавляется только новая полоска */
  cell(ci, cj) {
    const S = this.n > 2000 ? .7 : 1.05, M = [], C = [], N = Math.round(8 / S);
    for (let a = 0; a < N; a++) for (let b = 0; b < N; b++) { const i = ci * N + a, j = cj * N + b, h = hash(i, j); if (h > .8) continue; const x = ci * 8 + (a + hash(j, i)) * 8 / N, z = cj * 8 + (b + hash(i + 9, j)) * 8 / N; if (under(z) || ruts.has(rut(x, z)) || !isFree(x, z, .2) || holes.length && inHole(x, z) || BARE && mood(x, z) < BARE + h * .4) continue; const d = vnoise(x * .16, z * .16), wd = wild(x, z); if (d < .27 + wd * .2 || buildingAt(x, z, .4)) continue; const y = heightAt(x, z); if (y < WATER_Y + .1) continue; const s = (.55 + d * .95 + h * .35) * (h < .05 ? 1.7 : 1); _q.setFromAxisAngle(UP, h * 9); _m.compose(_p.set(x, y - .03, z), _q, _s.set(s * .85, s * (.6 + h * .6), s * .85)); M.push(..._m.elements); const v = (.62 + .34 * vnoise(x * .05, z * .05)) * (1 - wd * .35); C.push(v * (.92 + h * .3), v, v * .85); }
    return [new Float32Array(M), new Float32Array(C)];
  }
  update(c, span) {
    const R = Math.min(30, span + 5); if (Math.hypot(c.x - this.cx, c.z - this.cz) < 3 && Math.abs(R - this.R) < 2) return; if (this.cx > 1e8) this.cells = new Map();   // cx = 1e9: рядом что-то построили
    this.cx = c.x; this.cz = c.z; this.R = R; let k = 0; const mm = this.m.instanceMatrix, cc = this.m.instanceColor, near = [];
    for (let i = Math.floor((c.x - R) / 8); i * 8 < c.x + R; i++) for (let j = Math.floor((c.z - R) / 8); j * 8 < c.z + R; j++) { const d = Math.hypot(i * 8 + 4 - c.x, j * 8 + 4 - c.z); if (d < R + 5) near.push([d, i, j]); }
    near.sort((a, b) => a[0] - b[0]); if (this.cells.size > 400) this.cells.clear();
    for (const [, i, j] of near) { const id = i * 4096 + j; let q = this.cells.get(id); if (!q) this.cells.set(id, q = this.cell(i, j)); const n = q[0].length / 16; if (k + n > this.n) break; mm.array.set(q[0], k * 16); cc.array.set(q[1], k * 3); k += n; }
    this.m.count = k; mm.needsUpdate = cc.needsUpdate = true;
  }
}

export function buildWorld(scene, quality = 1) { LQ = quality;
  root = scene;  FAR ? paintFar() : baked ? useMasks(baked) : paintMasks(); ground0 = terrainMat(); for (const s of SITES) { if (s[7]) continue; const b = new Building(s); buildings.push(b); scene.add(b.obj); } for (const b of buildings) if (!under(b.z) && (FAR || sloped(b))) addPad(b); for (const l of SEA ? [...LAKES, [0, 0, 700, 1]] : LAKES) water(scene, l); if (V) lavaFlow(scene); for (const r of roads) if (!r.run) roadDetails(scene, r); populate(); markings(); return { grass: new Grass(scene, quality > 0 ? 6000 : 1100) };
}
/** Карта местности для экрана карты */
export function drawMap(size) {
  const c = document.createElement('canvas'); c.width = c.height = size; const g = c.getContext('2d'), im = g.createImageData(size, size), k = SIZE / size;
  for (let j = 0; j < size; j++) for (let i = 0; i < size; i++) { const x = i * k - HALF, z = j * k - HALF, h = heightAt(x, z), sh = 1 + (h - heightAt(x + 2.5, z + 2.5)) * .3, m = ground(x, z), w = wild(x, z); let q = lavaAt(x, z) ? [226, 92, 34] : h < WATER_Y ? SEA ? [34, 78, 92] : [38, 66, 74] : m.road > .5 ? [122, 116, 106] : m.slab > .5 ? [92, 86, 76] : m.dirt > .5 ? [104, 86, 62] : FAR?.sand ? [168 - 40 * w, 122 - 20 * w, 76 - 14 * w] : FAR?.rock ? [62 - 10 * w, 56 - 6 * w, 56 - 8 * w] : FAR?.snow ? [150 - 50 * w, 164 - 46 * w, 176 - 50 * w] : FAR?.trop || REG === 6 ? [92 - 34 * w, 118 - 34 * w, 52 - 12 * w] : [58 + 14 * (1 - w), 66 + 12 * (1 - w), 42 + 8 * (1 - w)]; const n = .94 + hash(i, j) * .12, o = (j * size + i) * 4; for (let t = 0; t < 3; t++) im.data[o + t] = q[t] * sh * n; im.data[o + 3] = 255; }
  g.putImageData(im, 0, 0); for (const b of buildings) { if (under(b.z)) continue; g.save(); g.translate((b.x + HALF) / k, (b.z + HALF) / k); g.rotate(-b.a); g.fillStyle = '#d9cfba'; g.strokeStyle = '#2a241c'; g.lineWidth = 1; g.fillRect(-b.m.w / k / 2, -b.m.d / k / 2, b.m.w / k, b.m.d / k); g.strokeRect(-b.m.w / k / 2, -b.m.d / k / 2, b.m.w / k, b.m.d / k); g.restore(); } return c;
}
