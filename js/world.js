// Генерация мира. Всё детерминировано от seed: сохраняем только изменения.
import { N, PLACES, CITY } from './data.js';

export const T = { GRASS: 0, DIRT: 1, WATER: 2, SAND: 3, ROAD: 4, LROAD: 5, WALK: 6, LOT: 7 };
export const idx = (i, j) => j * N + i;
export const inMap = (i, j) => i >= 0 && j >= 0 && i < N && j < N;

export function hash(i, j, s) { let h = (i * 374761393 + j * 668265263 + s * 982451653) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; }
export function noise(x, y, s) {
  const i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  const a = hash(i, j, s), b = hash(i + 1, j, s), c = hash(i, j + 1, s), d = hash(i + 1, j + 1, s);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
export const fbm = (x, y, s) => noise(x / 9, y / 9, s) * .6 + noise(x / 4, y / 4, s + 1) * .3 + noise(x / 2, y / 2, s + 2) * .1;

// Стили зданий (номера тайлов Kenney buildingTiles)
const OFFICE = [1, 3, 9, 10, 17, 93, 101, 109, 116, 123, 125];
const SHOP = [2, 4, 12, 18, 20, 26, 28, 34, 41, 99, 100, 107, 108, 113, 115, 117, 124];
const HOUSE = [14, 21, 22, 29, 30, 36, 37, 42];
const PLAIN = [85, 92, 106, 114, 122];
const ROOFS = [57, 58, 59, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 74, 75, 76, 77, 80, 81, 82, 83, 84, 88, 89, 90, 91, 96, 97, 98];
const CAPS = [5, 6, 13, 111, 118, 119, 126, 127];

const AVE_X = [92, 100, 108, 116, 124, 132, 140, 148, 154];
const AVE_Y = [28, 36, 44, 52, 60, 68, 76, 84, 94, 104, 114, 124, 134, 142, 150];
export const inCity = (i, j) => i >= CITY[0] && j >= CITY[1] && i <= CITY[2] && j <= CITY[3];
export function district(i, j) {
  if (!inCity(i, j)) return i >= 60 && i <= 84 && j >= 62 && j <= 86 ? 'village' : 'wild';
  if (j > 112 && i > 126) return 'industry';
  const d = Math.hypot(i - 122, j - 66);
  return d < 17 ? 'downtown' : d < 34 ? 'mid' : 'suburb';
}

export function genWorld(seed, meta) {
  const t = new Uint8Array(N * N), objs = {}, r = mkRng(seed + 11);
  const pick = (a, k) => a[Math.floor(hash(k, 7, seed) * a.length)];
  // 1. рельеф: трава, лес, озёра, поля
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const n = fbm(i, j, seed);
    let g = T.GRASS;
    if (n < .3 && !inCity(i - 2, j - 2) && !inCity(i + 2, j + 2) && Math.hypot(i - PLACES.wake.x, j - PLACES.wake.y) > 5) g = T.WATER;
    else if (fbm(i + 300, j, seed) > .66 && !inCity(i, j)) g = T.DIRT;
    if (i < 2 || j < 2 || i > N - 3 || j > N - 3) g = T.WATER;
    t[idx(i, j)] = g;
  }
  // песчаные берега — плавный переход трава→вода
  for (let j = 1; j < N - 1; j++) for (let i = 1; i < N - 1; i++) {
    const k = idx(i, j); if (t[k] === T.WATER) continue;
    if (t[k - 1] === T.WATER || t[k + 1] === T.WATER || t[k - N] === T.WATER || t[k + N] === T.WATER) t[k] = T.SAND;
  }
  // 2. дороги
  const road = (i, j, kind) => { if (inMap(i, j)) t[idx(i, j)] = kind; };
  for (let i = 6; i <= CITY[2]; i++) road(i, 60, inCity(i, 60) ? T.ROAD : T.LROAD);          // трасса на Северск
  for (let j = 33; j < 60; j++) road(32, j, T.LROAD);                                          // лесная дорога к хижине
  for (let j = 61; j <= 86; j++) road(70, j, T.LROAD);                                         // улица Заречного
  for (const y of [68, 78]) for (let i = 62; i <= 80; i++) road(i, y, T.LROAD);
  for (const x of AVE_X) for (let j = CITY[1]; j <= CITY[3]; j++) road(x, j, T.ROAD);
  for (const y of AVE_Y) for (let i = CITY[0]; i <= CITY[2]; i++) road(i, y, T.ROAD);
  // 3. город: кварталы
  const isRoad = k => t[k] === T.ROAD || t[k] === T.LROAD;
  const nearRoad = (i, j) => [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => inMap(i + a, j + b) && isRoad(idx(i + a, j + b)));
  for (let bi = 0; bi < AVE_X.length - 1; bi++) for (let bj = 0; bj < AVE_Y.length - 1; bj++) {
    const x0 = AVE_X[bi] + 1, x1 = AVE_X[bi + 1] - 1, y0 = AVE_Y[bj] + 1, y1 = AVE_Y[bj + 1] - 1;
    const cx = (x0 + x1) / 2, cy = (y0 + y1) / 2, dist = district(cx | 0, cy | 0), roll = hash(bi, bj, seed + 5);
    const park = dist !== 'industry' && dist !== 'downtown' && roll < .12, plaza = dist === 'downtown' && roll < .14;
    for (let j = y0; j <= y1; j++) for (let i = x0; i <= x1; i++) {
      const k = idx(i, j), edge = i === x0 || i === x1 || j === y0 || j === y1;
      if (park) { t[k] = edge ? T.WALK : T.GRASS; if (!edge && r() < .35) objs[k] = tree(r); continue; }
      if (plaza) { t[k] = T.WALK; if (!edge && r() < .08) objs[k] = tree(r); continue; }
      const full = dist === 'downtown' || (dist === 'mid' && roll > .5);
      if (edge || full) { t[k] = T.WALK; if (r() < (dist === 'suburb' ? .7 : .92)) objs[k] = building(dist, k); }
      else { t[k] = dist === 'industry' || roll > .7 ? T.LOT : T.GRASS; if (t[k] === T.GRASS && r() < .2) objs[k] = tree(r); if (t[k] === T.LOT && r() < .12) objs[k] = wreck(r, meta); }
    }
  }
  // 4. посёлок: дома вдоль улиц
  for (let j = 62; j <= 86; j++) for (let i = 61; i <= 81; i++) {
    const k = idx(i, j); if (isRoad(k) || t[k] === T.WATER) continue;
    if (nearRoad(i, j) && r() < .5) { t[k] = T.GRASS; objs[k] = building('village', k); }
    else if (r() < .18) { t[k] = T.DIRT; }  // огороды
  }
  // 5. лес, камни, кусты — вне города и посёлка
  for (let j = 2; j < N - 2; j++) for (let i = 2; i < N - 2; i++) {
    const k = idx(i, j); if (objs[k] || (t[k] !== T.GRASS && t[k] !== T.DIRT)) continue;
    if (inCity(i, j) || district(i, j) === 'village') continue;
    if (Math.hypot(i - PLACES.wake.x, j - PLACES.wake.y) < 2.2) continue;
    const forest = fbm(i + 77, j + 33, seed) + (i + j < 110 ? .18 : -.05);
    const roll = r();
    if (roll < forest * .55 && t[k] === T.GRASS) objs[k] = tree(r);
    else if (roll < forest * .55 + .025) objs[k] = { t: 'rock', s: .7 + r() * .5 };
    else if (roll < forest * .55 + .05) objs[k] = { t: 'bush', s: .8 + r() * .4, berries: r() < .7 };
  }
  // стартовая поляна: камни и ветки рядом, чтобы было с чего начать
  for (const [a, b, o] of [[2, 0, 'rock'], [0, 2, 'rock'], [-2, 1, 'rock'], [1, -2, 'bush']]) {
    const k = idx(Math.floor(PLACES.wake.x) + a, Math.floor(PLACES.wake.y) + b);
    t[k] = T.GRASS; objs[k] = o === 'rock' ? { t: 'rock', s: .9 } : { t: 'bush', s: 1, berries: true };
  }
  // 6. ключевые места
  const place = (key, o, ground) => { const p = PLACES[key], k = idx(Math.floor(p.x), Math.floor(p.y)); t[k] = ground ?? T.WALK; objs[k] = Object.assign(o, { lm: key }); };
  place('hut', { t: 'b', base: 14, floors: [], roof: 71, loot: { wood: 3, cloth: 2, food: 2 } }, T.DIRT);
  for (let i = 52; i <= 60; i++) for (let j = 55; j <= 59; j++) { const k = idx(i, j); t[k] = T.LOT; delete objs[k]; }
  place('gas', { t: 'b', base: 108, floors: [], roof: -1, loot: { scrap: 2, food: 2, tokens: 6 } }, T.LOT);
  objs[idx(54, 58)] = { t: 'pump' }; objs[idx(55, 58)] = { t: 'pump' };
  place('medpoint', { t: 'b', base: 42, floors: [], roof: 67, loot: { cloth: 3, bandage: 2 } }, T.GRASS);
  place('hospital', { t: 'b', base: 3, floors: [16, 16, 16], roof: -1, cross: 1, loot: { medkit: 2, bandage: 3, cloth: 4 } });
  place('police', { t: 'b', base: 41, floors: [45], roof: -1, loot: { ammo9: 12, tokens: 20 }, police: 1 });
  place('lab', { t: 'b', base: 114, floors: [55, 55], roof: 6, loot: { scrap: 6, tokens: 40 }, lab: 1 });
  // брошенные машины на дорогах
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const k = idx(i, j); if (!isRoad(k) || objs[k]) continue;
    if (r() < (t[k] === T.ROAD ? .05 : .025)) objs[k] = wreck(r, meta);
  }
  return { t, objs };

  function building(dist, k) {
    const h = hash(k, 3, seed);
    let base, floors = 0, roof = -1;
    if (dist === 'downtown') { base = h < .55 ? pick(OFFICE, k) : pick(SHOP, k); floors = 2 + Math.floor(hash(k, 9, seed) * 5); if (hash(k, 4, seed) < .3) roof = pick(CAPS, k + 1); }
    else if (dist === 'mid') { base = h < .4 ? pick(SHOP, k) : h < .75 ? pick(PLAIN.concat(HOUSE), k) : pick(OFFICE, k); floors = 1 + Math.floor(hash(k, 9, seed) * 3); }
    else if (dist === 'industry') { base = pick(PLAIN, k); floors = Math.floor(hash(k, 9, seed) * 2); if (hash(k, 4, seed) < .5) roof = pick(CAPS, k + 1); }
    else { base = pick(HOUSE, k); floors = hash(k, 9, seed) < .25 ? 1 : 0; if (hash(k, 4, seed) < .75) roof = pick(ROOFS, k + 2); }
    const m = meta.match[base] || meta.match[17];
    const f = Array.from({ length: floors }, (_, n) => m[(hash(k, 20 + n, seed) < .8 ? 0 : 1) % m.length]);
    const lr = mkRng(k * 31 + seed);
    return { t: 'b', base, floors: f, roof, loot: { scrap: lr() < .6 ? 1 + (lr() * 3 | 0) : 0, cloth: lr() < .5 ? 1 + (lr() * 2 | 0) : 0, food: lr() < .45 ? 1 + (lr() * 2 | 0) : 0, tokens: lr() < .35 ? 1 + (lr() * 5 | 0) : 0, ammo9: lr() < (dist === 'downtown' ? .12 : .05) ? 3 + (lr() * 4 | 0) : 0, shells: lr() < .04 ? 2 : 0 } };
  }
}
function tree(r) { const v = r(); return { t: 'tree', kind: v < .55 ? 'pine' : v < .8 ? 'birch' : 'oak', s: .75 + r() * .5 }; }
function wreck(r, meta) { return { t: 'car', f: meta.cars[(r() * meta.cars.length) | 0], ox: (r() - .5) * .3, oy: (r() - .5) * .3, loot: { scrap: 1 + (r() * 3 | 0), cloth: r() < .3 ? 1 : 0, tokens: r() < .2 ? 2 : 0 } }; }
export function mkRng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let x = Math.imul(seed ^ seed >>> 15, 1 | seed); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; }; }

// Цвета для мини-карты
export const MAPCOL = ['#5f8f3e', '#8a6a42', '#4f8fb0', '#d8cf9a', '#55575c', '#6b6a62', '#b9b2a0', '#6e6e70'];
