// Лицо города: у каждого района и села свой нрав, от него краска домов, фонари, скамьи, остановки и то, что висит на стенах. Всё считается от места, в сохранениях ничего нет.
import * as THREE from 'three';
import { KIT, mat, FAST, LITE } from './gfx.js';
import { seed, windows } from './rooms.js';

const { min, max, abs, hypot, floor, round, PI, sin, cos } = Math;
/** Нрав: wash — краски домов, lamp/bench/bin/stop — уличная мебель, x — чем обрастают стены [вещь, вес], w — что на окнах, r — что на крышах */
export const STYLE = {
  cosy: { n: 'Уютный', wash: ['#fff4e2', '#ffe6d0', '#eef6e4', '#e6f0f8', '#fff0f0'], lamp: 'lamp4', bench: 'bench3', bin: 'bin3', stop: 'busstop', x: [['doorlamp', 5], ['ivy', 4], ['laundry', 3], ['downpipe', 4], ['meter', 2], ['pigeons', 0]], w: [['shutter', 5], ['flowerbox', 5], ['awning', 2]], r: ['flue', 'antenna', 'pigeons'] },
  dead: { n: 'Вымерший', wash: ['#d8d4cc', '#c8c8c4', '#d0ccc0', '#c0c4c0'], lamp: 'lamp2', bench: 'bench2', bin: 'bin2', stop: 'busstop2', x: [['tag', 6], ['smear', 5], ['holes', 5], ['bills', 4], ['ivy', 4], ['downpipe', 3], ['meter', 2]], w: [['boards', 8], ['bars', 2]], r: ['antenna', 'pigeons', 'flue'] },
  work: { n: 'Заводской', wash: ['#e4dccc', '#d8d8d4', '#e0d0bc', '#ccd4d8'], lamp: 'lamp', bench: 'bench2', bin: 'bin', stop: 'busstop2', x: [['ladder', 4], ['vent', 5], ['meter', 5], ['downpipe', 5], ['cam', 2], ['ac', 4], ['bills', 2], ['tag', 2]], w: [['bars', 5], ['ac', 3], ['boards', 1]], r: ['roofunit', 'watertank', 'antenna', 'flue'] },
  fort: { n: 'Военный', wash: ['#d8dcc8', '#ccd0bc', '#dcd8c4'], lamp: 'lamp2', bench: 'bench2', bin: 'bin3', stop: 'busstop2', x: [['bags', 6], ['cam', 5], ['pennant', 3], ['meter', 3], ['holes', 4], ['ladder', 2], ['downpipe', 3]], w: [['bars', 7], ['boards', 2]], r: ['antenna', 'antenna', 'roofunit'] },
  trade: { n: 'Торговый', wash: ['#fff0d8', '#f4e8ff', '#e4f4f4', '#ffe8d8', '#f8f4e0'], lamp: 'lamp', bench: 'bench3', bin: 'bin', stop: 'busstop', x: [['bills', 6], ['doorlamp', 4], ['ac', 5], ['tarp', 2], ['pennant', 2], ['downpipe', 3], ['cam', 2], ['tag', 2]], w: [['awning', 6], ['ac', 4], ['bars', 2]], r: ['roofunit', 'dish', 'antenna'] },
  south: { n: 'Южный', wash: ['#ffeccc', '#fff6e4', '#ffe0c0', '#f4e4c8'], lamp: 'lamp3', bench: 'bench2', bin: 'bin3', stop: 'busstop3', x: [['laundry', 6], ['tarp', 4], ['dish', 5], ['ac', 5], ['doorlamp', 2], ['meter', 3]], w: [['awning', 4], ['ac', 4], ['shutter', 3]], r: ['watertank', 'dish', 'watertank'] },
  north: { n: 'Северный', wash: ['#e4ecf4', '#d8e4ec', '#e8e0d4', '#d0e0dc'], lamp: 'lamp3', bench: 'bench', bin: 'bin2', stop: 'busstop3', x: [['doorlamp', 5], ['downpipe', 3], ['meter', 4], ['vent', 3], ['ladder', 2], ['antenna', 0]], w: [['shutter', 7], ['boards', 2]], r: ['flue', 'flue', 'antenna'] },
  cult: { n: 'Сектантский', wash: ['#e8d8d0', '#d8ccc4', '#e0d4c0'], lamp: 'lamp3', bench: 'bench', bin: 'bin2', stop: 'busstop3', x: [['pennant', 6], ['smear', 4], ['tag', 5], ['ivy', 3], ['bills', 3], ['doorlamp', 2]], w: [['boards', 4], ['shutter', 3]], r: ['flue', 'pigeons'] },
  village: { n: 'Сельский', wash: ['#fff2dc', '#eaf4dc', '#e0ecf4', '#ffe4d0', '#f4ecd8'], lamp: 'lamp3', bench: 'bench', bin: 'bin', stop: 'busstop3', x: [['ivy', 4], ['laundry', 4], ['doorlamp', 4], ['meter', 3], ['ladder', 2], ['downpipe', 3]], w: [['shutter', 7], ['flowerbox', 4]], r: ['flue', 'antenna', 'flue'] },
};
const h2 = (x, y) => { const v = sin(x * 127.1 + y * 311.7) * 43758.5453; return v - floor(v); }, BIO = { sand: ['south'], trop: ['south', 'cosy'], snow: ['north', 'work'], rock: ['work', 'fort'], ash: ['dead', 'cult'], swamp: ['cult', 'village'], steppe: ['village', 'trade'], green: ['cosy', 'village'], taiga: ['village', 'dead'] }, HAND = [];
let env = { inTown: () => 1, reg: 0, biome: 'taiga', towns: [], own: null }; export const setup = o => { env = { ...env, ...o }; memo.clear(); }; const memo = new Map();
/** Какой нрав в этом месте. Соседние кварталы одного города похожи, разные города нет */
export function style(x, z) {
  const k = round(x / 24) + '|' + round(z / 24); if (memo.has(k)) return memo.get(k); let s; const T = env.towns, i = T.reduce((a, t, j) => { const d = hypot(t[0] - x, t[1] - z) - (t[2] || 40); return d < a[1] ? [j, d] : a; }, [-1, 60])[0], L = BIO[env.biome] || BIO.taiga, r = h2(env.reg * 3.7 + i * 1.9, i + env.reg);
  if (i < 0 || !env.inTown(x, z)) s = r < .7 ? L[0] : 'village'; else { const q = h2(round(x / 95) + i * 7, round(z / 95) + env.reg); s = q < .5 ? [L[1] || L[0], 'dead', 'work', 'trade', 'cosy', 'fort'][r * 6 | 0] : ['dead', 'work', 'trade', 'cosy', 'dead', 'fort', 'cult'][q * 14 % 7 | 0]; } memo.set(k, s); return s;
}
/** Уличная мебель по нраву места: имя модели до расстановки */
export function local(n, x, z) { if (!/^(lamp|bench|bin|busstop)$/.test(n) || !KIT.lamp4) return n; const s = STYLE[style(x, z)], m = s[n === 'busstop' ? 'stop' : n]; return KIT[m] ? m : n; }
export const wash = b => { const L = STYLE[style(b.x, b.z)].wash; return L[floor(h2(b.x * 1.7, b.z * 2.3) * L.length)]; };

// ---------- стены ----------
/** Слить детали в одну сетку: [[модель, x, y, z, поворот, масштаб], …]. Один вызов отрисовки на весь фасад или комнату */
export function merge(L) {
  let nv = 0, ni = 0; L = L.filter(q => KIT[q[0]]); for (const [n] of L) { const g = KIT[n].g; nv += g.attributes.position.count; ni += g.index.count; } if (!nv) return null;
  const P = new Float32Array(nv * 3), N = new Int8Array(nv * 4), U = new Float32Array(nv * 2), C = new Uint8Array(nv * 4), A = new Float32Array(nv), I = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni); let o = 0, k = 0;
  for (const [n, x, y, z, a = 0, sc = 1] of L) { const g = KIT[n].g, p = g.attributes.position, q = g.attributes.normal, u = g.attributes.uv, c = g.attributes.aCol, l = g.attributes.aLayer, s = sin(a), e = cos(a), m = p.count; for (let i = 0; i < m; i++) { const j = o + i, px = p.getX(i) * sc, pz = p.getZ(i) * sc, nx = q.getX(i), nz = q.getZ(i); P[j * 3] = x + px * e + pz * s; P[j * 3 + 1] = y + p.getY(i) * sc; P[j * 3 + 2] = z - px * s + pz * e; N[j * 4] = (nx * e + nz * s) * 127; N[j * 4 + 1] = q.getY(i) * 127; N[j * 4 + 2] = (-nx * s + nz * e) * 127; U[j * 2] = u.getX(i); U[j * 2 + 1] = u.getY(i); C[j * 4] = c.getX(i) * 255; C[j * 4 + 1] = c.getY(i) * 255; C[j * 4 + 2] = c.getZ(i) * 255; C[j * 4 + 3] = c.getW(i) * 255; A[j] = l.getX(i); } const x0 = g.index; for (let i = 0; i < x0.count; i++) I[k++] = x0.getX(i) + o; o += m; }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(P, 3)); G.setAttribute('normal', new THREE.BufferAttribute(N, 4, true)); G.setAttribute('uv', new THREE.BufferAttribute(U, 2)); G.setAttribute('aCol', new THREE.BufferAttribute(C, 4, true)); G.setAttribute('aLayer', new THREE.BufferAttribute(A, 1)); G.setIndex(new THREE.BufferAttribute(I, 1)); G.computeBoundingSphere(); return G;
}
const NOFACE = /^(ruin|metro|subway|bushome|wagonhome|sky|bunker|hangar)/;
/** Чем оброс дом: список для merge в осях дома */
export function grow(b) {
  if (NOFACE.test(b.type) || !KIT.x_ac) return []; const S = STYLE[style(b.x, b.z)], rnd = seed('f' + b.id + round(b.x) + round(b.z)), pick = L => L[floor(rnd() * L.length)], pickW = L => { let s = rnd() * L.reduce((a, q) => a + q[1], 0); for (const [n, w] of L) if ((s -= w) < 0) return n; return L[0][0]; };
  const w = b.m.w / 2, d = b.m.d / 2, h = b.m.h, own = b.owner === 'me', L = [], W = windows(b.type).filter(o => abs(o[0]) > w - .5 || abs(o[1]) > d - .5), side = (x, z) => abs(abs(x) - w) < abs(abs(z) - d) ? x > 0 ? 1 : 3 : z > 0 ? 0 : 2, ROT = [0, PI / 2, PI, -PI / 2], out = .02, used = [];
  const at = (s, t) => s === 0 ? [t, d + out] : s === 2 ? [t, -d - out] : s === 1 ? [w + out, t] : [-w - out, t], doors = b.m.doors || [];
  for (const [x, z, r, y0, y1] of W) { const s = side(x, z), [px, pz] = at(s, s % 2 ? z : x); used.push([s, s % 2 ? z : x, r + .25]); if (y1 - y0 < .5 || r > 1.3) continue; const c = own ? .5 : .62; if (rnd() > c) continue; let n = pickW(S.w), y = (y0 + y1) / 2; if (own && /boards|bars/.test(n)) n = 'flowerbox'; const k = min(1.5, max(.6, r / .62));
    if (n === 'ac') { if (rnd() < .5) L.push(['x_ac', px, y0 - .42, pz, ROT[s], .9]); } else if (n === 'flowerbox') L.push(['x_flowerbox', px, y0 - .1, pz, ROT[s], k]); else if (n === 'awning') L.push(['x_awning', px, y1 + .12, pz, ROT[s], k]); else if (n === 'shutter') L.push(['x_shutter' + (1 + floor(h2(b.x, b.z) * 3)), px, y, pz, ROT[s], (y1 - y0) / 1.24]); else L.push(['x_' + n, px, y, pz, ROT[s], (n === 'boards' ? max(k, (y1 - y0) / 1.5) : (y1 - y0) / 1.24)]); }
  for (const [x, z, r] of doors) { const s = side(x, z), t = s % 2 ? z : x; used.push([s, t, r / 2 + .5]); if (rnd() < .55) L.push(['x_doorlamp', ...(([a, c]) => [a, min(h - .25, 2.45), c])(at(s, t + (rnd() < .5 ? -1 : 1) * (r / 2 + .3))), ROT[s], 1]); }
  const HALF = { ivy: 1, laundry: 1, tag: 1.1, bills: .7, bags: 1, ladder: .3, tarp: 1.2, smear: .5, holes: .8, downpipe: .15, meter: .35, vent: .3, ac: .55, dish: .4, cam: .15, doorlamp: .2, pennant: .45 }, Y = { ivy: .05, laundry: 2.3, tag: 1.55, bills: 1.45, bags: 0, ladder: 0, tarp: 2.35, smear: 1.35, holes: 1.5, downpipe: 0, meter: 1.35, vent: 2.3, ac: 2.3, dish: 2.4, cam: 2.6, doorlamp: 2.4, pennant: 2.6 };
  const m = LITE ? 2 : FAST ? 5 : 8; for (let i = 0, n = 0; i < 34 && n < m; i++) { let k = pickW(S.x); if (own && /tag|smear|holes/.test(k)) k = 'doorlamp'; const s = floor(rnd() * 4), H = HALF[k] ?? .5, lim = (s % 2 ? d : w) - H - .12; if (lim < 0) continue; const t = k === 'downpipe' ? (rnd() < .5 ? -1 : 1) * ((s % 2 ? d : w) - .2) : (rnd() * 2 - 1) * lim, low = /tag|smear|holes|bills|bags|ivy|meter|ladder/.test(k); if (used.some(u => u[0] === s && abs(u[1] - t) < u[2] + H - (low ? 0 : .3))) continue; used.push([s, t, H]); const [x, z] = at(s, t); L.push(['x_' + (k === 'tag' ? 'tag' + (1 + floor(rnd() * 8)) : k), x, min(Y[k] ?? 1.5, h - .15), z, ROT[s], k === 'ivy' ? min(1.1, h / 2.9) : 1]); n++; }
  return L;
}
/** Есть ли у всех нравов свои модели */
export const check = () => Object.entries(STYLE).flatMap(([k, s]) => [s.lamp, s.bench, s.bin, s.stop, ...[...s.x, ...s.w].map(q => 'x_' + q[0]), ...s.r.map(q => 'x_' + q)].filter(n => !KIT[n] && !/tag|shutter/.test(n)).map(n => k + ' ' + n)).join();
