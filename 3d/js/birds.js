// Птицы: шестнадцать видов, у каждого свой полёт, корм, голос и привычка. Состояние в S.d.fauna, модели fowl.py → kit44.
// Птица собирается из частей: тело, голова, на земле сложенные крылья и лапы, в полёте раскрытые крылья и хвост. Каждая часть вида — один вызов на всю стаю
import * as THREE from 'three';
import { KIT, FAST, worldMat, depthOf, part, mat } from './gfx.js';
import * as W from './world.js';
import * as R from './game.js';
import * as C from './city.js';
import * as D from './data.js';
import * as ui from './ui.js';
import * as Season from './season.js';
import * as Kin from './kin.js';
import * as Pets from './pets.js';

const { sin, cos, PI, hypot, random, min, max, atan2, floor, abs } = Math, N = 16, wrap = a => atan2(sin(a), cos(a)), dist = (a, b) => hypot(a.x - b.x, a.z - b.z), pick = L => L[random() * L.length | 0], rnd = (a, b) => a + random() * (b - a);
/** s — во сколько раз крупнее настоящей (иначе с высоты камеры воробья не видно), v — скорость, fl — [частота взмаха, размах, секунд машет, секунд скользит], alt — высота (выше 9 м птица уходит за край экрана), n — стая, shy — с какого расстояния боится, up — где любит сидеть */
export const KIND = {
  crow: { s: 1.3, v: 8, fl: [11, .75, 3, 1], alt: 8, n: [3, 7], shy: 8, snd: 'caw', up: 'roof', walk: 1 },
  pigeon: { s: 1.35, v: 10, fl: [24, .95, 1.6, 1.4], alt: 7, n: [4, 9], shy: 5, snd: 'coo', up: 'roof', walk: 1 },
  gull: { s: 1.3, v: 9, fl: [9, .5, 1.2, 4], alt: 6, n: [2, 5], shy: 9, snd: 'gullcry', up: 'roof', walk: 1 },
  sparrow: { s: 2, v: 7, fl: [44, .9, .5, .35], alt: 5, n: [5, 11], shy: 4.5, snd: 'tweet', up: 'fence' },
  tit: { s: 2, v: 7, fl: [44, .9, .4, .4], alt: 4, n: [2, 4], shy: 3, snd: 'tit', up: 'tree', dip: 1 },
  bullfinch: { s: 2, v: 6, fl: [36, .8, .8, .5], alt: 4, n: [3, 6], shy: 5, snd: 'finch', up: 'tree' },
  magpie: { s: 1.4, v: 8, fl: [20, .85, .7, .7], alt: 5, n: [1, 2], shy: 9, snd: 'magpie', up: 'fence', dip: .6 },
  owl: { s: 1.5, v: 6, fl: [6, .8, 1.6, 2.4], alt: 5, n: [1, 1], shy: 5, snd: 'owl', up: 'roof', night: 1, mute: 1 },
  eagleowl: { s: 1.3, v: 6.5, fl: [5, .8, 2, 2], alt: 5, n: [1, 1], shy: 0, snd: 'zhora', up: 'roof', night: 1, mute: 1 },
  woodpecker: { s: 1.7, v: 8, fl: [28, .9, .5, .5], alt: 5, n: [1, 1], shy: 7, snd: 'peck', up: 'trunk', dip: 1 },
  duck: { s: 1.25, v: 12, fl: [26, .7, 9, 0], alt: 7, n: [2, 5], shy: 7, snd: 'quack', swim: 1 },
  goose: { s: 1.25, v: 11, fl: [9, .6, 9, 0], alt: 9, n: [7, 11], shy: 11, snd: 'honk', walk: 1 },
  swallow: { s: 1.9, v: 11, fl: [26, .8, .8, 1.2], alt: 4, n: [4, 7], shy: 0, snd: 'swallow', up: 'roof' },
  stork: { s: 1.2, v: 7, fl: [5, .6, 1.5, 6], alt: 9, n: [1, 1], shy: 6, snd: 'stork', up: 'roof', walk: 1 },
  hawk: { s: 1.4, v: 9, fl: [8, .6, 1, 6], alt: 9, n: [1, 1], shy: 12, snd: 'hawk', up: 'tree' },
  heron: { s: 1.25, v: 6, fl: [5, .7, 5, 1], alt: 6, n: [1, 1], shy: 6, snd: 'heron', walk: 1 },
};
let X, F, wait = 2, tick = 0, near = 0; export const flocks = []; const sets = {}, spent = {}, fields = [], nests = [];
export const init = ctx => { X = ctx; };
const say = (t, k = '') => ui.msg(t, k), mood = n => { R.S.morale = max(0, min(100, R.S.morale + n)); }, now = () => R.S.day * 24 + R.S.t, dark = () => X.night() > .7;
/** Засада, пеплопад или ливень: птицы молчат. По тишине её и узнают */
export const hush = () => { const t = X.trap(); return X.ash() || !!t && dist(t, X.hero) < 75; };

// ---------- части тел ----------
const m4 = new THREE.Matrix4(), w4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(0, 0, 0, 'YXZ'), p = new THREE.Vector3(), s = new THREE.Vector3(1, 1, 1), flip = new THREE.Matrix4().makeScale(-1, 1, 1); let coat = null;
/** Левое крыло: та же сетка, развёрнутая по X вместе с обходом граней */
function mirror(g) { const h = g.clone().applyMatrix4(flip), I = h.index.array; for (let i = 0; i < I.length; i += 3) { const t = I[i]; I[i] = I[i + 2]; I[i + 2] = t; } h.index.needsUpdate = true; return h; }
const PARTS = ['b', 'h', 'f', 'l', 't', 'w', 'w'];
function set(k) {
  return sets[k] ||= PARTS.map((t, i) => { const G = ['', '_lo'].map(x => KIT[`fw_${k}_${t}${x}`].g).map(g => i === 6 ? mirror(g) : g), m = new THREE.InstancedMesh(G[1], coat ||= worldMat({ see: false }), N); m.lod = G; m.frustumCulled = false; m.castShadow = i === 0 || i > 4; m.customDepthMaterial = depthOf('bird'); m.count = 0; m.visible = false; X.scene.add(m); return m; });
}
const lay = (M, i, x, y, z, rx = 0, ry = 0, rz = 0) => { e.set(rx, ry, rz); w4.compose(p.set(x, y, z), q.setFromEuler(e), s.set(1, 1, 1)).premultiply(m4); M.setMatrixAt(i, w4); };
function draw(k, b) {
  const M = set(k), i = spent[k] ||= 0; if (i >= N) return; spent[k]++; const K = KIT[`fw_${k}_b`], fly = b.st === 1, big = KIND[k].s * b.k * (b.kid ? .42 : 1) * (b.sl ? 1.07 : 1);
  e.set(b.px || 0, b.a, b.pz || 0); m4.compose(p.set(b.x, b.y, b.z), q.setFromEuler(e), s.setScalar(big)); M[0].setMatrixAt(i, m4); lay(M[1], i, ...K.hd, b.hx || 0, b.hy || 0);
  const at = (n, on, f) => { if (on) return f(); w4.makeScale(0, 0, 0); M[n].setMatrixAt(i, w4); };
  at(2, !fly, () => M[2].setMatrixAt(i, m4)); at(3, !fly && !b.wet, () => M[3].setMatrixAt(i, m4)); at(4, fly, () => M[4].setMatrixAt(i, m4)); at(5, fly, () => lay(M[5], i, ...K.sh, 0, -(b.sw || 0), b.fw)); at(6, fly, () => lay(M[6], i, -K.sh[0], K.sh[1], K.sh[2], 0, b.sw || 0, -b.fw));
}

// ---------- где сесть ----------
const ray = new THREE.Raycaster(), DOWN = new THREE.Vector3(0, -1, 0); const topOf = (o, x, z) => { ray.set(p.set(x, 120, z), DOWN); return ray.intersectObject(o, true)[0]?.point.y; };
const ground = (x, z) => X.floorY(x, z), good = (x, z) => abs(x) < W.HALF - 14 && abs(z) < W.HALF - 14 && W.isFree(x, z, .6) && !W.buildingAt(x, z, 1) && !W.inLake(x, z) && W.heightAt(x, z) > W.WATER_Y + .15;
const yard = (x, z) => abs(x) < W.HALF - 14 && abs(z) < W.HALF - 14 && !W.buildingAt(x, z, .6) && !W.inLake(x, z);
function spot(o, r0, r1, ok = good) { for (let i = 0; i < 16; i++) { const a = random() * 6.28, r = rnd(r0, r1), x = o.x + sin(a) * r, z = o.z + cos(a) * r; if (ok(x, z)) return { x, z }; } return null; }
const lakeAt = (o, r0, r1) => W.ice.on ? null : spot(o, r0, r1, (x, z) => abs(x) < W.HALF && abs(z) < W.HALF && W.heightAt(x, z) < W.WATER_Y - .35 && W.inLake(x, z)), shore = (o, r0, r1) => spot(o, r0, r1, (x, z) => { const y = W.heightAt(x, z) - W.WATER_Y; return y > -.12 && y < .5 && W.LAKES.some(([a, b, r, k]) => abs(hypot((x - a) * (k || 1), z - b) - r) < 9); });
const ring = (o, n, r = 2.6) => Array.from({ length: n }, () => { const a = random() * 6.28, d = .4 + random() * r, x = o.x + sin(a) * d, z = o.z + cos(a) * d; return { x, z, y: ground(x, z) }; });
const TREE = /^(pine|sosna|larch|birch|aspen|oak|maple|rowan|willow|apple|dead)\d$/; /** Ближайшее дерево, с разбросом, чтобы не садиться всегда на одно */
function tree(o, r) { let best = null, D0 = 1e9; W.entries(o.x, o.z, r, t => { if (!TREE.test(t.b.name) || (t.k ?? 1) <= 0) return; const d = dist(t, o) + random() * 5; if (d < D0) { D0 = d; best = t; } }); return best; }
/** Места на возвышении: конёк крыши, забор, макушка дерева, ствол */
function roost(kind, o, n) {
  const L = []; if (kind === 'roof') { const b = W.buildings.filter(b => !b.cutaway && !W.under(b.z) && dist(b, o) < 48 && dist(b, o) > 4).sort((a, c) => dist(a, o) - dist(c, o))[random() * 3 | 0]; if (b) for (let i = 0; i < n; i++) { let P = null; for (let j = 0; j < 3; j++) { const w = b.toWorld((random() - .5) * b.m.w * .75, (random() - .5) * b.m.d * .75, {}), y = topOf(b.roof, w.x, w.z); if (y != null && (!P || y > P.y)) P = { x: w.x, z: w.z, y }; } if (P) L.push(P); } }
  if (kind === 'fence') { const A = X.placed.filter(q => /wall|fence|gate|laundry|well|bench/.test(q.p.id) && dist(q, o) < 40), g = A.length && pick(A); if (g) for (const t of A.filter(t => dist(t, g) < 7).slice(0, n)) for (let i = 0; i < 2 && L.length < n; i++) { const a = t.p.a || 0, k = (i - .5) * 1.1, x = t.x + cos(a) * k, z = t.z - sin(a) * k, y = topOf(t.mesh, x, z); if (y != null) L.push({ x, z, y }); } }
  if (kind === 'tree' || kind === 'fence' && !L.length) { const t = tree(o, 24); if (t) for (let i = 0; i < n; i++) { const h = KIT[t.b.name].sz[1] * t.s, u = tree({ x: t.x + rnd(-6, 6), z: t.z + rnd(-6, 6) }, 8) || t, H = KIT[u.b.name].sz[1] * u.s; L.push({ x: u.x + rnd(-.2, .2), z: u.z + rnd(-.2, .2), y: u.y + (u === t ? h : H) * .96 }); } }
  if (kind === 'trunk') { const t = tree(o, 26); if (t) L.push({ x: t.x + .3, z: t.z + .3, y: t.y + 2.2 + random(), a: PI * 1.25, trunk: 1 }); }
  return L.length >= min(n, 1) ? L : null;
}

// ---------- стая ----------
/** at — точка на земле или список мест; st: 0 сидит, 1 летит. kids — выводок за матерью */
export function land(k, x, z, n, own, L0) { const K = KIND[k], f = { k, x, z, own, st: 'feed', t: 12 + random() * 25, c: 2 + random() * 9, L: [] }, P = L0 || ring({ x, z }, n, K.swim ? 3.2 : 2.6); for (let i = 0; i < n; i++) f.L.push(hatch(P[i % P.length], K)); if (L0) f.st = 'perch'; if (K.swim) wetIn(f); flocks.push(f); return f; }
const hatch = (o, K) => ({ x: o.x, z: o.z, y: o.y ?? ground(o.x, o.z), a: o.a ?? random() * 6.28, st: 0, t: random() * 3, ph: random() * 6, act: '', hop: 0, v: K.v * rnd(.92, 1.08), k: rnd(.93, 1.07), trunk: o.trunk, px: o.trunk ? -1.25 : 0, slot: [rnd(-1, 1), rnd(-1, 1), rnd(-1, 1)] });
const wetIn = f => { f.st = 'swim'; for (const b of f.L) { b.wet = 1; b.y = W.WATER_Y - (KIT[`fw_${f.k}_b`].leg || .05) * KIND[f.k].s * (b.kid ? .42 : 1) * 1.25; } };
/** Поднять стаю. Ближние к шуму срываются первыми, дальние за ними: взлёт идёт кольцом */
function rise(f, from, goal) {
  const K = KIND[f.k]; f.st = 'go'; f.goal = goal; f.lx = f.L.reduce((a, b) => a + b.x, 0) / f.L.length; f.lz = f.L.reduce((a, b) => a + b.z, 0) / f.L.length; f.ly = K.alt; f.la = from ? atan2(f.lx - from.x, f.lz - from.z) + rnd(-.5, .5) : goal ? atan2(goal.x - f.lx, goal.z - f.lz) : random() * 6.28; f.t = goal ? 30 : 14; f.age = 0; f.wide = min(3.4, .8 + f.L.length * .3);
  for (const b of f.L) { b.wait = (from ? dist(b, from) * .08 : 0) + random() * (from ? .12 : 1.4); b.away = from ? atan2(b.x - from.x, b.z - from.z) : f.la; b.land = null; b.sl = 0; b.trunk = 0; }
}
export function scare(f, x, z) { if (f.st === 'go' || f.st === 'pass' || !KIND[f.k].shy) return; const h = X.hero; rise(f, { x, z }, f.own ? null : undefined); f.home = f.own; if (dist(f, h) < 30 && !KIND[f.k].mute) X.snd('wings', .5, f); if (random() < .6) cry(f); }
const cry = (f, v = 1.3) => { const b = f.L[0]; if (b && dist(b, X.hero) < 60) X.snd(KIND[f.k].snd, v, { x: b.x, z: b.z }); f.c = rnd(5, 16) * (f.k === 'sparrow' || f.k === 'swallow' ? .7 : 1.4); };
/** Куда дальше: еда, насест или прочь */
function next(f) {
  const K = KIND[f.k], n = f.L.length, o = { x: f.L[0].x, z: f.L[0].z }, r = random(), go = (P, st) => { const c = P[0]; rise(f, null, { x: c.x, z: c.z, L: P, st }); };
  if (K.swim) { const l = lakeAt(X.hero, 10, 40); return l && r < .5 ? go(ring(l, n, 3), 'swim') : f.L.some(b => b.kid) ? void (f.t = 30) : rise(f); }
  if (f.k === 'woodpecker') { const P = roost('trunk', spot(o, 6, 18, () => true) || o, 1); return P ? go(P, 'perch') : rise(f); }
  if (f.own) { const h = X.homes()[0], P = h && (random() < .4 ? roost('roof', h, n) : ring(spot(h, 4, 14, yard) || h, n)); return P ? go(P, P[0].y > ground(P[0].x, P[0].z) + 1 ? 'perch' : 'feed') : rise(f); }
  if (r < .22) return rise(f); if (K.up && (r < .6 || dark())) { const P = roost(K.up, o, n); if (P) return go(P, 'perch'); } const g = spot(o, 8, 22, f.k === 'sparrow' || f.k === 'pigeon' ? yard : good); g ? go(ring(g, n), 'feed') : rise(f);
}

// ---------- кого привести ----------
const wood = o => { let n = 0; W.entries(o.x, o.z, 20, t => { if (TREE.test(t.b.name)) n++; }); return n; };
const has = k => flocks.some(f => f.k === k), put = (k, o, L0) => { const K = KIND[k], n = L0 ? min(L0.length, floor(rnd(K.n[0], K.n[1] + 1))) : floor(rnd(K.n[0], K.n[1] + 1)); return land(k, o.x, o.z, n, 0, L0); };
const perch = (k, o) => { const L = roost(KIND[k].up, o, KIND[k].n[1]); return L && put(k, L[0], L); };
/** Кружить над точкой: ястреб, аист, ласточки, вороны над полем боя */
/* Камера смотрит сверху и сбоку: чтобы круг виделся над точкой, его центр сдвинут к камере */
export function orbit(k, x, z, r, n, t = 40) { const up = KIND[k].alt * .7; x += up; z += up; const f = land(k, x, z, n || KIND[k].n[0]); f.st = 'orbit'; f.t = t; f.r = r; f.fr = random() * 6.28; f.L.forEach((b, i) => { const a = f.fr + i * 1.1; b.st = 1; b.x = x + sin(a) * r; b.z = z + cos(a) * r; b.y = ground(x, z) + KIND[k].alt + b.slot[1] * 2; b.a = a + PI / 2; }); return f; }
/** Клин в небе: проходит над головой и не садится */
export function wedge() {
  const h = X.hero, a = Season.now() === 1 ? .2 : PI + .2, f = land('goose', h.x, h.z, 11); f.st = 'pass'; f.t = 26; f.la = a; f.lx = h.x + 6 - sin(a) * 62; f.lz = h.z + 6 - cos(a) * 62; f.ly = 9; f.L.forEach((b, i) => { const n = (i + 1) >> 1, side = i % 2 ? 1 : -1; b.slot = [side * n * 1.25, 0, -n * 1.35]; b.st = 1; b.a = a; b.x = f.lx + cos(a) * b.slot[0] + sin(a) * b.slot[2]; b.z = f.lz - sin(a) * b.slot[0] + cos(a) * b.slot[2]; b.y = f.ly; }); f.c = 1;
  say(Season.now() === 1 ? 'Клин гусей тянет на юг. Осень' : 'Гуси вернулись. Весна, как ни странно'); for (const m of X.men) if (!m.gun && dist(m, h) < 24 && random() < .5) X.float(m.x, ground(m.x, m.z) + 2.3, m.z, pick(D.GEESE), '#ffe7a0', 2.4); return f;
}
function populate() {
  const h = X.hero, S = R.S, home = X.homes()[0], hd = home ? dist(home, h) : 1e9, se = Season.now(), t = S.t, night = dark(); if (h.car && abs(h.car.v || 0) > 12 || W.cell.on || W.under(h.z) || hush()) return;
  if ((se === 1 || se === 3) && Season.left() === Season.LEN && F.goose !== S.day && t > 9 && t < 18 && !W.FAR?.sea) { F.goose = S.day; return void wedge(); }
  const monk = !W.FAR && W.buildings.find(b => b.id === 'k1'); if (monk && dist(monk, h) < 70 && !has('eagleowl')) { const L = roost('roof', monk, 1), y = topOf(monk.roof, monk.x, monk.z); if (L) { if (y) Object.assign(L[0], { x: monk.x, z: monk.z, y }); const f = put('eagleowl', L[0], L); f.stay = 1; } }
  if (Kin.count() && se !== 2 && !night && hd < 80 && !has('stork')) { const b = W.buildings.filter(b => dist(b, home) < 60).sort((a, b) => b.top - a.top)[0], y = b && topOf(b.roof, b.x, b.z); if (y) { const f = put('stork', b, [{ x: b.x, z: b.z, y }]); f.stay = 1; if (!F.stork) { F.stork = 1; C.log('На самой высокой крыше поселился аист. Бабы считают на пальцах'); mood(3); } } }
  const own = flocks.filter(f => f.own).length, want = min(3, floor((S.d.pets?.birds || 0) / 3)); if (!night && own < want && home && hd < 60) { const g = spot(home, 4, 11, yard); if (g) return void land('pigeon', g.x, g.z, 4 + floor(random() * 3), 1); }
  if (flocks.length - own >= (FAST ? 5 : 7)) return;
  const field = fields.find(q => q.t > 120 && !q.done && dist(q, h) < 75); if (field && !night) { field.done = 1; const f = orbit('crow', field.x, field.z, 6, 5, 22); f.body = field; return; }
  const c = F.cache; if (c && c.till > now() && !night && dist(c, h) < 80 && !flocks.some(f => f.cache)) { const f = orbit('crow', c.x, c.z, 5, 4, 1e9); f.cache = 1; return; }
  if (night) { if (has('owl')) return; return void ((home && hd < 60 || wood(h) > 8) && perch('owl', hd < 60 ? home : h)); }
  const town = W.inTown(h.x, h.z), w = wood(h), L = [], add = (k, n, f) => { if (n > 0 && !has(k) || n > 2) L.push([n, f]); };
  add('crow', town ? 2 : 1.6, () => { const g = spot(h, 20, 42); if (g) put('crow', g); }); add('pigeon', town ? 3 : 0, () => { const g = spot(h, 14, 36, yard); if (g) put('pigeon', g); }); add('sparrow', hd < 50 ? 2 : town ? 1.5 : .3, () => { const g = spot(hd < 50 ? home : h, 7, 24, yard); if (g) put('sparrow', g); });
  add('tit', w > 4 && se !== 2 || hd < 50 && se === 2 ? 1.2 : 0, () => perch('tit', h)); add('bullfinch', se === 2 || se === 1 && Season.left() === 1 ? 1.6 : 0, () => { if (perch('bullfinch', h) && se === 1 && F.finch !== S.day) { F.finch = S.day; say('Снегири прилетели раньше срока. Завтра ударит мороз'); } });
  add('magpie', w > 2 || hd < 50 ? 1.4 : .3, () => perch('magpie', hd < 50 ? home : h)); add('woodpecker', w > 7 ? 1.3 : 0, () => perch('woodpecker', h)); add('swallow', se === 0 && (town || hd < 60) ? 1.2 : 0, () => { const b = W.buildings.filter(b => dist(b, h) < 34)[0]; if (b) orbit('swallow', b.x, b.z, 9, 5, 45); });
  add('hawk', !town && se !== 2 ? .6 : 0, () => { const L = Pets.all().filter(b => b.k === 'hen'), a = L.length && random() < .6 && now() > (F.hawk || 0) ? L[0] : null, g = a || spot(h, 12, 34, () => true); if (!g) return; const f = orbit('hawk', g.x, g.z, a ? 5 : 11, 1, a ? 34 : 45); if (a) { f.prey = 1; F.hawk = now() + 30; cry(f, 2); say('Ястреб кружит над курами. Подойди, пока он выбирает', 'bad'); } });
  const lake = se === 2 ? null : lakeAt(h, 10, 46); if (lake) { add('duck', 2, () => { const f = put('duck', lake); f.L.forEach((b, i) => b.fem = i % 2); if (se === 3) { for (let i = 0; i < 5; i++) { const b = hatch({ x: lake.x - i * .4, z: lake.z - i * .3 }, KIND.duck); b.kid = i + 1; b.fem = 1; f.L.push(b); } f.L.splice(2, max(0, f.L.length - 7)); f.L[0].fem = 1; } wetIn(f); }); add('gull', 1.6, () => { const g = shore(h, 10, 44); g ? put('gull', g) : orbit('gull', lake.x, lake.z, 8, 3, 40); }); add('heron', 1, () => { const g = shore(h, 14, 44); if (g) put('heron', g); }); }
  if (!W.FAR && h.z < -360) add('gull', 2.5, () => orbit('gull', h.x + 14, h.z, 9, 4, 40)); add('goose', (se === 1 || se === 3) && !town ? .7 : 0, () => { const g = spot(h, 24, 44); if (g) put('goose', g); });
  let r = random() * L.reduce((a, q) => a + q[0], 0); (L.find(q => (r -= q[0]) < 0) || L[0])?.[1]();
}

// ---------- привычки ----------
let alarm = 0, still = 0, quiet = false;
function habits(dt) {
  const h = X.hero; alarm -= dt; for (const c of X.corpses) if (!c.crowed) { c.crowed = 1; const q = fields.find(q => dist(q, c) < 14); q ? q.done || 0 : fields.push({ x: c.x, z: c.z, t: 0 }); if (fields.length > 12) fields.shift(); } for (const q of fields) q.t += 1;
  const mag = flocks.find(f => f.k === 'magpie' && f.st !== 'go'); if (mag && alarm < 0) { const z = X.foes.find(z => z.hp > 0 && dist(z, mag.L[0]) < 26 && dist(z, h) > 9 && dist(z, h) < 46); if (z) { alarm = 50; cry(mag, 2.4); const b = mag.L[0]; X.float(b.x, b.y + .7, b.z, 'Тр-р-р-р!', '#ff8a7a', 2.2); say(`Сорока трещит: чужой ${z.x - h.x - (z.z - h.z) > 0 ? 'справа' : 'слева'}, метрах в ${Math.round(dist(z, h) / 5) * 5}`, 'bad'); X.after(1.6, () => flocks.includes(mag) && scare(mag, z.x, z.z)); } }
  // письмо приносит голубь
  { const n = R.S.d.mail?.length || 0, home = X.homes()[0]; if (n > (F.post ?? n) && home && dist(home, h) < 50 && !dark() && !h.car) { const f = land('pigeon', h.x + 24, h.z + 6, 1, 0, [{ x: h.x + 24, z: h.z + 6, y: ground(h.x, h.z) + 7 }]), L = ring(h, 1, 1.6); rise(f, null, { x: L[0].x, z: L[0].z, L, st: 'feed' }); f.L[0].wait = 0; X.after(4, () => { if (flocks.includes(f)) { cry(f, 2); X.float(L[0].x, L[0].y + 1, L[0].z, 'Почта', '#ffe7a0', 2); } }); } F.post = n; }
  const hu = hush(); if (hu !== quiet) { quiet = hu; if (hu) { for (const f of flocks) if (f.st !== 'go' && !f.stay) rise(f); if (!X.ash()) say('Птицы разом замолчали. Тут кто-то есть', 'bad'); } }
  // синица садится на того, кто стоит смирно
  still = !h.car && !h.ride && !(h.busy > 0) && (h.idle || 0) > 7 ? still + 1 : 0; if (still > 1 && F.tit !== R.S.day) { const f = flocks.find(f => f.k === 'tit' && f.st !== 'go' && dist(f.L[0], h) < 22); if (f) { F.tit = R.S.day; const b = f.L[0]; b.st = 1; b.ph = 0; b.land = { x: h.x + sin(h.a) * .1 + cos(h.a) * .24, z: h.z + cos(h.a) * .1 - sin(h.a) * .24, y: ground(h.x, h.z) + 1.5, hand: 1 }; b.wait = 0; f.st = 'hand'; f.t = 9; X.after(2.5, () => { say('Синица села на плечо. Весит как письмо. Настроение +2', 'good'); mood(2); X.snd('tit', 1.2); }); } }
  for (const f of flocks) { if (f.prey && dist(f, h) < 9) { f.prey = 0; rise(f, h); cry(f, 2); R.xp(25); say('Ястреб ушёл несолоно хлебавши. Куры сделали вид, что так и было', 'good'); } if (f.cache && !(F.cache?.till > now())) { f.cache = 0; rise(f); } }
  for (const n of nests) { const s = Season.now(), on = (s === 3 || s === 0) && F.nest[n.i] !== year(); if (n.m) n.m.visible = on && dist(n, h) < 60; if (on && !n.m || on && n.s !== s) { n.m?.removeFromParent(); n.s = s; n.m = part(s === 3 ? 'nest_egg' : 'nest_kid', mat('prop')); n.m.position.set(n.x, n.y, n.z); n.m.scale.setScalar(1.6); n.m.castShadow = true; X.scene.add(n.m); } }
}
const year = () => floor((R.S.day - 1) / (Season.LEN * 4));

// ---------- движение ----------
function idle(f, b, K, dt) {
  b.t -= dt; const guard = b === f.L[0] && f.L.length > 2; if (b.t < 0) { b.t = rnd(.7, 2.8); const r = random(); b.act = b.sl ? '' : guard ? 'look' : f.st === 'feed' && r < .55 ? 'peck' : r < .68 ? 'look' : r < .8 ? f.k === 'sparrow' && f.st === 'feed' ? 'bath' : 'preen' : f.st === 'feed' ? 'go' : 'look'; b.ty = rnd(-1.1, 1.1); if (b.act === 'go') b.ta = b.a + rnd(-1.3, 1.3); if (f.k === 'heron' && b.act === 'peck' && random() < .3) X.snd('splash', .5, b); if (f.st === 'perch' && !b.trunk && r > .93) b.a += rnd(-1, 1); }
  let hx = 0, hy = 0; if (b.sl) { hx = .5; hy = 2.5; } else if (b.trunk) { const on = (f.c % 6) < 1; hx = on ? sin(b.ph += dt * 60) * .35 : 0; } else if (b.act === 'peck') { b.ph += dt * 9; hx = max(0, sin(b.ph)) * (K.walk ? 1.25 : 1); b.px = max(0, sin(b.ph)) * .35; } else if (b.act === 'look') hy = b.ty; else if (b.act === 'bath') { b.ph += dt * 30; b.pz = sin(b.ph) * .5; b.px = .15; if (random() < dt * 9) X.puff(b.x, b.y + .06, b.z, { life: .7, size: .1, grow: .3, vy: .4, spread: .6, a: .35, col: [.6, .52, .4] }); } else if (b.act === 'preen') { b.ph += dt * 12; hy = 2.1; hx = .5 + sin(b.ph) * .15; }
  if (b.act !== 'peck' && b.act !== 'bath' && !b.trunk) b.px = 0; b.hx = (b.hx || 0) + (hx - (b.hx || 0)) * min(1, dt * (b.trunk ? 40 : 10)); b.hy = (b.hy || 0) + (hy - (b.hy || 0)) * min(1, dt * 7); if (b.act !== 'bath') b.pz = 0;
  if (f.st === 'swim') { b.a += (b.kid ? wrap(atan2(f.L[0].x - b.x, f.L[0].z - b.z) - b.a) : sin(b.ph += dt * .3) * .3) * dt * (b.kid ? 3 : 1); const v = b.kid ? min(1.1, max(0, dist(b, f.L[0]) - b.kid * .42)) : .32, x = b.x + sin(b.a) * v * dt, z = b.z + cos(b.a) * v * dt; if (W.inLake(x, z) && W.heightAt(x, z) < W.WATER_Y - .25) { b.x = x; b.z = z; } else b.a += dt * 2; if (random() < dt * .12) X.puff(b.x, W.WATER_Y + .05, b.z, { life: 1.4, size: .2, grow: .7, vy: 0, spread: .1, a: .35, col: [.8, .9, .95] }); return; }
  if (f.st !== 'feed') return; if (b.act === 'go') { b.a += wrap(b.ta - b.a) * min(1, dt * 4); const v = K.walk ? .45 * K.s : abs(sin((b.ph += dt * 13))) * 1.1, x = b.x + sin(b.a) * v * dt, z = b.z + cos(b.a) * v * dt; if (yard(x, z)) { b.x = x; b.z = z; } b.hop = K.walk ? 0 : abs(sin(b.ph)) * .09; if (K.walk) b.hx = sin(b.ph += dt * 14) * .12; } else b.hop = 0; b.y = ground(b.x, b.z) + b.hop;
}
function wing(f, b, K, dt, up) {   // частота, размах, сколько машет и сколько скользит
  const [w, amp, on, off] = K.fl, T = on + off, u = (b.fy = (b.fy || random() * T) + dt) % T, go = up > .35 || off === 0 || u < on; b.ph += dt * w * (go ? 1 + max(0, up) * .5 : 0); const want = go ? sin(b.ph) * amp + .1 : .12; b.fw = (b.fw ?? 0) + (want - (b.fw ?? 0)) * min(1, dt * (go ? 40 : 7)); b.sw = (b.sw || 0) + ((go ? 0 : .12) - (b.sw || 0)) * min(1, dt * 4); return go;
}
function soar(f, b, K, dt, tx, ty, tz, v) {
  const land = b.land, dx = tx - b.x, dz = tz - b.z, d = hypot(dx, dz), turn = K.v > 9 ? 3.4 : 2.6, w = max(-turn, min(turn, wrap(atan2(dx, dz) - b.a) * 3.2)); b.a += w * dt; const s0 = b.v0 = (b.v0 ?? 1.5) + (v - (b.v0 ?? 1.5)) * min(1, dt * 2.5); let up;
  if (land && d < 3.2) { const k = min(1, dt * 2.6); b.x += dx * k; b.z += dz * k; up = (ty - b.y); b.y += up * k; b.px = -.55 * min(1, d); b.pz = 0; wing(f, b, K, dt, 1); if (d < .14 && abs(ty - b.y) < .12) { b.st = 0; b.x = tx; b.y = ty; b.z = tz; b.v0 = 1.5; b.px = land.trunk ? -1.25 : 0; b.trunk = land.trunk; if (land.a != null) b.a = land.a; b.hand = land.hand; b.land = null; b.act = 'look'; b.t = 1; } return; }
  b.x += sin(b.a) * s0 * dt; b.z += cos(b.a) * s0 * dt; const go = wing(f, b, K, dt, (ty - b.y) * .25), wave = K.dip ? (go ? .9 : -.9) * K.dip : 0; up = max(-3.2, min(3.4, (ty - b.y) * 1.3)) + wave; b.y += up * dt; b.px = max(-.5, min(.6, -up * .12)); b.pz = (b.pz || 0) + (-w * .28 - (b.pz || 0)) * min(1, dt * 5); b.hx = b.hy = 0; const g = ground(b.x, b.z) + .5; if (b.y < g) b.y = g;
}
function fly(f, dt) {
  const K = KIND[f.k], n = f.L.length; f.age = (f.age || 0) + dt; let gone = 0;
  if (f.st === 'orbit') { f.fr += dt * K.v / f.r * .8; f.L.forEach((b, i) => { const a = f.fr + i * (f.k === 'swallow' ? 1.7 + sin(f.age * .5 + i) : 2 * PI / n + sin(i * 3) * .3), r = f.r * (1 + b.slot[0] * .3 + (f.k === 'swallow' ? sin(f.age * 1.3 + i * 2) * .5 : 0)), y = ground(f.x, f.z) + K.alt * (f.prey ? .75 : 1) + b.slot[1] * 1.6 + (f.k === 'swallow' ? sin(f.age * 1.7 + i) * 2.4 : 0); soar(f, b, K, dt, f.x + sin(a) * r, y, f.z + cos(a) * r, K.v); });
    if (f.t < 0) { if (f.prey) { f.prey = 0; const st = R.S.stock; st.egg = max(0, (st.egg || 0) - 2); say('Ястреб упал камнем и разорил гнездо наседки: минус два яйца', 'bad'); cry(f, 2); } if (f.body) { const P = ring(f.body, n, 1.8); f.x = f.body.x; f.z = f.body.z; f.goal = { x: f.x, z: f.z, L: P, st: 'feed' }; f.st = 'go'; f.lx = f.x; f.lz = f.z; f.ly = K.alt; f.la = 0; f.t = 20; f.body = null; for (const b of f.L) { b.wait = random() * 2; b.away = b.a; } } else rise(f); } return; }
  const g = f.goal, D0 = g ? hypot(g.x - f.lx, g.z - f.lz) : 0; if (g) f.la += max(-1.6 * dt, min(1.6 * dt, wrap(atan2(g.x - f.lx, g.z - f.lz) - f.la))); else if (f.st !== 'pass') f.la += sin(f.age * .7) * .3 * dt;
  if (!g || D0 > 3) { f.lx += sin(f.la) * K.v * dt; f.lz += cos(f.la) * K.v * dt; } if ((f.tw = (f.tw || 0) - dt) < 0) { f.tw = .45; const t = K.dip || f.k === 'swallow' ? null : tree({ x: f.lx + sin(f.la) * 3, z: f.lz + cos(f.la) * 3 }, 4); f.th = t ? KIT[t.b.name].sz[1] * t.s + 1 : 0; }   /* над деревом стая поднимается */ const ob = W.buildingAt(f.lx, f.lz, 2), alt = max(g ? min(K.alt, 3 + D0 * .5 + (g.L?.[0].y || 0) - ground(g.x, g.z)) : K.alt + (f.st === 'go' ? min(7, f.age) : 0), ob ? ob.top - 2 : 0, !g || D0 > 7 ? f.th || 0 : 0); f.ly += (alt - f.ly) * min(1, dt * 1.2); const gy = ground(f.lx, f.lz);
  f.L.forEach((b, i) => {
    if (!b.st) { if (b.wait > 0) { b.wait -= dt; return; } if (g && b.done === g) return idle({ ...f, st: g.st }, b, K, dt); b.st = 1; b.wet = 0; b.a = b.away ?? b.a; b.v0 = 1.2; b.up = .7; b.fy = 0; }
    if (g && D0 < 9 && !b.land && f.age > .8 + i * .22) b.land = g.L[i % g.L.length]; if (b.up > 0) { b.up -= dt; return soar(f, b, K, dt, b.x + sin(b.away ?? b.a) * 5, b.y + 3, b.z + cos(b.away ?? b.a) * 5, K.v * .7); }
    const L = b.land, c = cos(f.la), s = sin(f.la), k = f.st === 'pass' ? 1 : f.wide, tx = L ? L.x : f.lx + c * b.slot[0] * k + s * b.slot[2] * k, tz = L ? L.z : f.lz - s * b.slot[0] * k + c * b.slot[2] * k, behind = f.st === 'pass' ? K.v * .35 : 2; soar(f, b, K, dt, L ? tx : tx + s * behind, L ? L.y : gy + f.ly + b.slot[1] * .8, L ? tz : tz + c * behind, L ? max(2.4, min(K.v, dist(b, L) * 1.1)) : b.v * (1 + max(-.3, min(.5, (hypot(tx - b.x, tz - b.z) - 1) * .12)))); if (!b.st) b.done = g; if (dist(b, X.hero) > 78) gone++;
  });
  if (g && f.L.every(b => !b.st && b.done === g)) { f.st = g.st; f.x = g.x; f.z = g.z; f.t = rnd(14, 40); f.goal = null; if (g.st === 'swim') wetIn(f); } else if (!g && (gone === n || f.t < -9 && f.st === 'go')) { if (f.own && f.t > -20) return; flocks.splice(flocks.indexOf(f), 1); } else if (g && f.t < -10) flocks.splice(flocks.indexOf(f), 1);
}
export function step(dt) {
  if (!F || !KIT.fw_heron_l_lo?.ok) return; if ((wait -= dt) < 0) { wait = 1.6 + random() * 2.6; populate(); } if ((tick -= dt) < 0) { tick = 1; habits(1); } const h = X.hero, night = dark(); for (const k in spent) spent[k] = 0;
  for (const f of [...flocks]) {
    const K = KIND[f.k], b0 = f.L[0], d = dist(b0, h); f.t -= dt; if ((f.c -= dt) < 0) { if (hush() || f.L[0].sl && !K.night || K.night && !night) f.c = 6; else cry(f); }
    if (d > 95 && f.st !== 'pass' || h.car && d > 80) { flocks.splice(flocks.indexOf(f), 1); continue; }
    if (f.st === 'go' || f.st === 'orbit' || f.st === 'pass') { if (f.own && f.st === 'go' && !f.goal && f.age > 6) next(f); else fly(f, dt); }
    else if (f.st === 'hand') { const b = f.L[0]; if (b.land) { b.land.x = h.x + cos(h.a) * .24; b.land.z = h.z - sin(h.a) * .24; soar(f, b, K, dt, b.land.x, b.land.y, b.land.z, max(2.4, min(K.v, dist(b, h) * 1.2))); } else if (f.t > 0 && (h.idle || 0) > .2) { b.x = h.x + cos(h.a) * .24; b.z = h.z - sin(h.a) * .24; idle(f, b, K, dt); } else { rise(f, h); } for (const o of f.L.slice(1)) o.st ? 0 : idle(f, o, K, dt); }
    else {
      const sleep = K.night ? !night : night; for (const b of f.L) { b.sl = sleep && f.st !== 'feed' ? 1 : 0; idle(f, b, K, dt); }
      const r = K.shy * (f.own ? .35 : 1) * (h.quiet > 0 || h.crouch ? .55 : 1) * (h.car ? 1.9 : 1) * (f.st === 'perch' ? .35 : 1), low = f.st !== 'perch' || !f.stay; let by = null; for (const b of f.L) if (dist(b, h) < r) { by = h; break; }
      if (!by && low && !f.own && K.shy && d < min(34, (h.noise || 0) * (K.walk ? 1 : .8))) by = h; if (!by && f.st === 'feed') { const z = X.foes.find(z => dist(z, b0) < 2.6); if (z) by = z; } if (by && low) scare(f, by.x, by.z); else if (f.t < 0) f.stay ? f.t = 60 : sleep ? f.st === 'feed' || f.st === 'swim' ? next(f) : f.t = 20 : next(f);
    }
    for (const b of f.L) draw(f.k === 'duck' && b.fem ? 'duckf' : f.k, b);
  }
  const lo = X.view.h > 12 || FAST && X.view.h > 9 ? 1 : 0; for (const k in sets) { const n = spent[k] || 0; for (const m of sets[k]) { m.count = n; m.visible = n > 0; if (!n) continue; m.instanceMatrix.needsUpdate = true; if (m.geometry !== m.lod[lo]) m.geometry = m.lod[lo]; } }
}
KIND.duckf = KIND.duck;

// ---------- с чем можно что-то сделать ----------
export function cand(c, f) {
  if (!F) return; const h = X.hero; if (h.car) return;
  for (const n of nests) if (n.m?.visible && hypot(n.x - f.x, n.z - f.z) < 1.9) c(.4, { t: 'Гнездо', x: n.x, z: n.z, do: () => peep(n) });
  if (F.cache && dist(F.cache, f) < 2.6 && F.cache.till > now()) c(-1, { t: 'Раскопать', x: F.cache.x, z: F.cache.z, do: () => { const o = F.cache; F.cache = null; X.busy?.(1.2, 'Gather', o.x, o.z); X.snd('chop', .5); R.give(R.roll(D.LOOT.trunk || D.LOOT.trash, 1.4)); R.xp(30); say('Вороны знали, над чем кружить: под листвой чей-то рюкзак', 'good'); } });
  const z = flocks.find(f => f.k === 'eagleowl' && f.st === 'perch'); if (z && F.zh !== R.S.day && dist(z.L[0], h) < 17 && R.avail('meat')) c(1.3, { t: 'Угостить Прокопа', x: h.x, z: h.z, do: () => { if (!R.pay({ meat: 1 })) return; F.zh = R.S.day; const g = ring(h, 1, 1)[0]; rise(z, null, { x: g.x, z: g.z, L: [g], st: 'feed' }); z.t = 25; cry(z, 2); X.after(5, () => { const got = pick([['tokens', 6], ['bandage', 1], ['parts', 1], ['ammo9', 8]]); R.give([got]); R.xp(20); say('Филин Прокоп взял мясо, а взамен уронил на ногу подарок. С колокольни виднее, что где лежит', 'good'); }); } });
}
function peep(n) {
  const egg = Season.now() === 3, S = R.S, gold = F.hid || 0, take = () => { F.nest[n.i] = year(); n.m.visible = false; F.sin = S.day + 3; if (egg) R.give([['egg', 2]]); mood(-5); X.snd('caw', 1); C.log('Кто-то разорил гнездо у дороги. Дети видели кто. Теперь все смотрят в суп'); say('Настроение деревни −5. Птицы запомнили', 'bad'); const o = flocks.find(f => f.k !== 'eagleowl'); if (o) scare(o, n.x, n.z); };
  ui.dialog(egg ? 'Четыре яйца' : 'Три голодных рта', `${egg ? 'Голубоватые, тёплые, размером с большой палец. Мать сидит на ветке над тобой и подбирает слова.' : 'Птенцы открыли рты и ждут. Им всё равно, что ты человек: ты большой и пришёл.'}${gold ? `\n\nНа дне блестит мелочь со склада: ${gold} ${gold === 1 ? 'жетон' : gold < 5 ? 'жетона' : 'жетонов'}. Вот куда она девалась.` : ''}`, [...(gold ? [[`Забрать мелочь: ${gold}`, () => { F.hid = 0; R.add('tokens', gold); say(`Вернул ${gold}. Ворона подаёт жалобу`, 'good'); }]] : []), ...(egg || !F.fed?.[n.i] ? [[egg ? 'Не трогать' : 'Накормить: 1 ягода', () => { if (egg) return R.xp(5); if (!R.pay({ berry: 1 })) return say('Ягод нет. Рты закрылись с укором', 'bad'); (F.fed ||= {})[n.i] = S.day; mood(1); R.xp(12); say('Проглотили не жуя. Настроение +1', 'good'); }, 'pri']] : []), [egg ? 'Забрать на яичницу' : 'Разорить', take, 'bad'], ['Уйти']]);
}

// ---------- утро и вход ----------
/** Вклад птиц в настроение посёлка и в борьбу с крысами */
export const moods = () => !F ? [] : [['Ласточки под крышей', Season.now() === 0 && X.homes().length > 1 ? 2 : 0], ['Аист на крыше', Kin.count() && Season.now() !== 2 ? 2 : 0], ['Разорённое гнездо', F.sin > R.S.day ? -4 : 0]];
export const owls = () => R.hasBase() && (R.num('storage') > 0 || R.mine().some(s => s[1] === 'barn')) ? 8 : 0;
export function dawn() {
  if (!F) return; const S = R.S; F.sin ||= 0; if (R.hasBase() && (S.stock.tokens || 0) > 25 && random() < .12) { const n = 1 + floor(random() * 4); S.stock.tokens -= n; F.hid = (F.hid || 0) + n; C.log(`Со складского стола пропала мелочь: ${n}. На подоконнике чёрное перо и ни капли стыда`); }
  if (R.num('mast') && random() < .07) { mood(1); C.log('Дятел полночи стучал по столбу связи. Радист ответил ему морзянкой и утверждает, что они договорились'); }
  if (!F.cache && S.day > 2 && random() < .3 && !W.FAR?.sea) { const g = spot(X.hero, 40, 75); if (g) F.cache = { ...g, till: S.day * 24 + 48 }; } else if (F.cache && F.cache.till < now()) F.cache = null;
}
const NEST = [[-70, 40], [-150, 20], [-40, -90], [30, 110], [-210, -60], [-110, 170]];
export function enter() {
  F = R.S.d.fauna = { nest: {}, hid: 0, ...R.S.d.fauna }; flocks.length = 0; fields.length = 0; wait = 1; quiet = false; still = 0; for (const n of nests) n.m?.removeFromParent(); nests.length = 0;
  NEST.forEach(([x, z], i) => { const t = tree({ x: x * W.HALF / 480, z: z * W.HALF / 480 }, 30); if (t) nests.push({ i, x: t.x + .34, z: t.z + .34, y: t.y + 1.75 }); });
}
/** Туша в лесу: через две минуты над ней вороны */
export const carrion = (x, z) => { fields.push({ x, z, t: 60 }); if (fields.length > 12) fields.shift(); };
export const calm = () => { alarm = 0; }, state = () => ({ F, nests, fields, sets });
