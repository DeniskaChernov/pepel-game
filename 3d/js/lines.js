// Рудники и пути: захват, горняки, охрана, дорога и караван, который ходит на глазах. По тем же дорогам ездят торговцы к соседям и общие машины посёлка.
// Состояние в S.d.ln = { m: {рудник: {o, l, g, tw, q, line}}, t: {сосед: line} }, line = { v, c, s, p, r, b, s0, dir, load, wait }
import * as THREE from 'three';
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as ui from './ui.js';
import * as Auto from './auto.js';
import * as Home from './home.js';
import * as Car from './car.js';
import * as Garage from './garage.js';
import * as Tribes from './tribes.js';
import * as States from './states.js';
import { Actor } from './anim.js';
import { KIT, part, mat, worldMat } from './gfx.js';

const { min, max, abs, floor, round, ceil, random, hypot, sin, cos, atan2, PI } = Math, dist = (a, b) => hypot(a.x - b.x, a.z - b.z), pick = L => L[random() * L.length | 0], clamp = (v, a, b) => max(a, min(b, v)), low = s => s.toLowerCase();
let X, d = null, last = 0, sel = '', slow = 0; export const init = ctx => { X = ctx; };
const live = new Map(), sites = new Map(), ways = new Map(), raids = new Map();      // караваны рядом с героем, рудники на карте, дороги
const now = () => R.S.day * 24 + R.S.t, st = () => R.S.stock, here = () => !!d && !W.FAR && R.hasBase() && R.baseReg() === W.REG, say = (t, k) => ui.msg(t, k);
export const line = () => ({ v: 0, c: 0, s: 0, p: 0, r: 0, g: 0, b: 0, at: 0, dir: 1, load: 0, wait: 0 });
const fresh = () => ({ o: '', l: 1, n: 0, g: 0, tw: 0, q: 0, line: line() });
export const mineOf = id => d.m[id] ||= fresh(), all = () => d ? [...Object.keys(d.m).filter(k => d.m[k].o === 'me').map(k => ({ id: 'm:' + k, k, M: d.m[k], L: d.m[k].line, O: D.ORES[k] })), ...Object.keys(d.t).filter(k => R.S.routes.includes(k)).map(k => ({ id: 't:' + k, k, L: d.t[k] })), ...(d.road ? [{ id: 'r:road', k: 'road', L: d.road }] : [])] : [];

// ---------- числа ----------
/** Платим со склада, где бы ни стоял герой: материалы несут свои же люди */
const has = c => Object.entries(c).every(([k, n]) => R.count(k) + (st()[k] || 0) >= n);
const T = L => D.HAUL[L.v]; export const cap = L => round(T(L).cap * (1 + L.c * .3)), speed = L => T(L).v * (1 + L.s * .2) * D.TRACK[L.r].v, shield = L => min(.95, L.p * .18 + L.g * .16 + L.r * .05 + (T(L).car ? .12 : 0));
/** Мест рядом с возчиком: на двухместной машине троих не увезёшь */
export const seats = L => (L.car ? min(D.CARS[L.car.t].seats || 5, 5) + (T(L).trail ? 2 : 0) : T(L).crew) - 1;
export const rate = (k, M = d.m[k]) => D.ORES[k].k * M.l * M.n * (States.miners() ? 1.5 : 1), fort = M => M.tw * 3 + M.g * 2.2 + M.l * .5, store = M => 40 + M.l * 60;
const crew = (id, role) => R.S.folk.filter(f => f.ln === id && f.lr === role), idle = () => R.S.folk.filter(f => !f.post && !f.el && !f.amb && !/away|mate/.test(f.job)).sort((a, b) => (b.job === 'free') - (a.job === 'free') || (b.job === 'haul') - (a.job === 'haul'));
function hire(id, role) { const f = idle()[0]; if (!f) return say('Свободных людей нет', 'bad'); f.was = f.job; f.job = 'away'; f.ln = id; f.lr = role; return f; }
function fire(id, role, n = 1) { for (const f of crew(id, role).slice(-n)) { f.job = f.was && f.was !== 'away' ? f.was : 'free'; delete f.ln; delete f.lr; delete f.was; } }
/** Число людей в деле берём из списка жителей: погиб или ушёл, место свободно */
function count() { for (const q of all()) { q.L.g = crew(q.id, 'g').length; q.L.w = crew(q.id, 'd').length; if (q.M) { q.M.n = crew(q.id, 'n').length; q.M.g = crew(q.id, 'w').length; } } }

// ---------- дорога ----------
const FAC = { zar: 'medpoint', vok: 'station', gar: 'lab', lake: 'lakev', monk: 'monk', mine: 'mine', air: 'airfield', light: 'light', bunker: 'pine' };
function home() { const o = X.placed.find(o => o.p.id === 'storage' && Home.ours(o)), b = Home.heart(); return o ? { x: o.x + 1.6, z: o.z + 1.6 } : b ? { x: b.doors[0].out.x, z: b.doors[0].out.z } : null; }
const front = O => ({ x: O.x + sin(O.a * PI / 180) * 5.5, z: O.z + cos(O.a * PI / 180) * 5.5 });
const goal = id => { const [q, k] = id.split(':'); if (q === 'm') return front(D.ORES[k]); if (q === 'r') return trunk(); const p = W.PLACES[FAC[k]]; return p ? { x: p[0] + 4, z: p[1] + 4 } : null; };
/** Ближайшая точка большой дороги от склада */
function trunk() { const h = home(); let b = null, n = 1e9; if (h) for (const r of W.ROADS) for (let i = 1; i < r[2].length; i++) { const [p, q] = [r[2][i - 1], r[2][i]], dx = q[0] - p[0], dz = q[1] - p[1], t = clamp(((h.x - p[0]) * dx + (h.z - p[1]) * dz) / (dx * dx + dz * dz || 1), 0, 1), c = { x: p[0] + dx * t, z: p[1] + dz * t }, k = dist(c, h); if (k < n) { n = k; b = c; } } return b; }
/** Путь от склада до цели: ищем один раз, дальше храним. Углы сглажены, шаг 2 м */
export function way(id) {
  const h = home(), key = h && `${round(h.x)}:${round(h.z)}`; let q = ways.get(id); if (!h || q?.key === key) return q; const g = goal(id); drop(id); if (!g) return null; const L = Auto.path(h.x, h.z, g.x, g.z); if (!L) return null;
  const V = new THREE.CatmullRomCurve3([h, ...L.filter((_, i) => i % 3 === 1), g].map(p => new THREE.Vector3(p.x, 0, p.z)), false, 'centripetal'), n = max(2, ceil(V.getLength() / 2)), P = V.getSpacedPoints(n).map(p => ({ x: p.x, z: p.z })); let len = 0; P.forEach((p, i) => { if (i) len += dist(p, P[i - 1]); p.s = len; }); ways.set(id, q = { key, P, len }); return q;
}
export const along = (w, s) => { const P = w.P, i = clamp(floor(s / w.len * (P.length - 1)), 0, P.length - 2); let k = i; while (k > 0 && P[k].s > s) k--; while (k < P.length - 2 && P[k + 1].s < s) k++; const a = P[k], b = P[k + 1], t = clamp((s - a.s) / (b.s - a.s || 1), 0, 1); return { x: a.x + (b.x - a.x) * t, z: a.z + (b.z - a.z) * t, a: atan2(b.x - a.x, b.z - a.z) }; };
const TONE = [[.17, .12, .075], [.2, .145, .092], [.27, .245, .21], [.17, .172, .18]], WIDE = [.75, 1.15, 1.45, 1.75];
/** Зерно гравия: без него дорога выглядит закрашенной полосой */
const grain = () => { const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d'); g.fillStyle = '#b4b4b4'; g.fillRect(0, 0, 256, 256); for (let i = 0; i < 2600; i++) { const v = 90 + random() * 165 | 0, r = .6 + random() ** 3 * 4; g.fillStyle = `rgba(${v},${v},${v},.55)`; g.beginPath(); g.ellipse(random() * 256, random() * 256, r, r * .7, random() * 3, 0, 7); g.fill(); } const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; };
function pave(id, L) {
  const w = way(id); if (!w) return; const key = L.r + ':' + floor(L.b * 40); if (w.m && w.mk === key) return; w.m?.removeFromParent(); w.m?.geometry.dispose(); w.lamps?.removeFromParent(); w.lamps?.dispose?.(); w.lamps = null; w.posts = []; w.mk = key; const n = floor((w.P.length - 1) * min(1, L.b)); if (n < 2) return void (w.m = null); const V = [], K = [], I = [], N = [], U = [], c = TONE[L.r], hw = WIDE[L.r];
  for (let i = 0; i <= n; i++) { const p = w.P[i], q = w.P[min(n, i + 1)], o = w.P[max(0, i - 1)], a = atan2(q.x - o.x, q.z - o.z), G = W.ground(p.x, p.z), bare = G.road > .35 || W.buildingAt(p.x, p.z) ? 0 : 1; for (const u of [-1, -.62, 0, .62, 1]) { const x = p.x + cos(a) * u * hw, z = p.z - sin(a) * u * hw, j = 1 + (sin(x * 3.1 + z * 1.7) * .5 + sin(x * .7 - z * 2.3) * .5) * .13, rut = L.r < 3 && abs(u) === .62 ? .8 : 1; V.push(x, X.floorY(x, z) + .045, z); N.push(0, 1, 0); U.push(x * .42, z * .42); if (L.r && bare) W.ruts.add(W.rut(x, z)); K.push(c[0] * j * rut, c[1] * j * rut, c[2] * j * rut, bare * (abs(u) === 1 ? 0 : L.r ? .95 : .62) * (i === n || !i ? 0 : 1)); } if (i) for (let u = 0; u < 4; u++) { const a0 = (i - 1) * 5 + u, b0 = i * 5 + u; I.push(a0, b0, a0 + 1, a0 + 1, b0, b0 + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(V, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(K, 4)); g.setIndex(I); w.m = new THREE.Mesh(g, pave.m ||= new THREE.MeshStandardMaterial({ map: grain(), vertexColors: true, transparent: true, roughness: .96, side: THREE.DoubleSide, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 })); w.m.receiveShadow = true; X.scene.add(w.m); if (L.r) X.mow();
  if (L.r > 2) { for (let s = 14; s < w.len * L.b - 8; s += 24) { const p = along(w, s); if (W.ground(p.x, p.z).road < .3) w.posts.push({ x: p.x + cos(p.a) * 2.3, z: p.z - sin(p.a) * 2.3 }); } const M = w.lamps = new THREE.InstancedMesh(KIT.lantern.g, mat('prop#i'), max(1, w.posts.length)), o = new THREE.Object3D(); M.count = w.posts.length; w.posts.forEach((p, i) => { p.y = X.floorY(p.x, p.z); o.position.set(p.x, p.y, p.z); o.updateMatrix(); M.setMatrixAt(i, o.matrix); }); M.castShadow = true; M.computeBoundingSphere(); X.scene.add(M); }
}
function drop(id) { const w = ways.get(id); if (w) { w.m?.removeFromParent(); w.m?.geometry.dispose(); w.lamps?.removeFromParent(); ways.delete(id); } gone(id); }

// ---------- рудник на местности ----------
const prop = (id, x, z, a = 0) => { const m = part(id, mat('prop')); m.position.set(x, X.floorY(x, z), z); m.rotation.y = a; X.scene.add(m); return m; };
function build(k) {
  const O = D.ORES[k], M = d.m[k], a = O.a * PI / 180, l = M?.l || 1, key = l + ':' + (M?.tw || 0) + ':' + (M?.o || ''); let q = sites.get(k); if (q?.key === key) return; wreck(k); Tribes.glade({ x: O.x - 3 + sin(a) * 5, z: O.z - 3 + cos(a) * 5 }, 14); q = { key, L: [], c: [], folk: [] }; const to = (x, z) => ({ x: O.x + cos(a) * x + sin(a) * z, z: O.z - sin(a) * x + cos(a) * z }), m = prop('ore_' + l, O.x, O.z, a), s = to(-4.6, 4.4), t = to(5.6, 3.4); q.L.push(m);
  { const h = part('ln_load', tint(O.col)); const p = to([-2.1, -2.6, -3.4][l - 1], [.9, 1.2, 1.6][l - 1]); h.position.set(p.x, X.floorY(p.x, p.z) + .12, p.z); h.scale.set(1.9 + l * .3, 1.7, 1.2 + l * .2); X.scene.add(h); q.L.push(h); }
  q.L.push(prop('ln_sign', s.x, s.z, a)); const back = to(0, -2.4); q.c.push(W.addCollider({ x: back.x, z: back.z, w: 8.6, d: 4.4, a, h: 3 }), W.addCollider({ x: s.x, z: s.z, r: .2 })); if (M?.tw) { q.L.push(prop(['tower', 'tower2', 'tower3'][M.tw - 1], t.x, t.z, a)); q.c.push(W.addCollider({ x: t.x, z: t.z, r: 1.1, h: 4 })); } q.at = to; q.tw = t; sites.set(k, q);
}
function wreck(k) { const q = sites.get(k); if (!q) return; q.L.forEach(m => m.removeFromParent()); q.c.forEach(W.removeCollider); q.folk.forEach(A => { A.obj.removeFromParent(); A.dispose(); }); sites.delete(k); }
const tints = {}, tint = c => tints[c] ||= worldMat({ see: false, tint: c });
/** Горняки и охрана у входа: видно, что рудник живой */
function people(k, q, dt, near) {
  const M = d.m[k], n = near && M?.o === 'me' ? min(3, M.n) : 0, g = near && M?.o === 'me' ? min(2, M.g) : 0; if (q.folk.length !== n + g) { q.folk.forEach(A => { A.obj.removeFromParent(); A.dispose(); }); q.folk = []; const F = [...crew('m:' + k, 'n').slice(0, n), ...crew('m:' + k, 'w').slice(0, g)]; F.forEach((f, i) => { const A = new Actor(f.m, f.look), w = i >= n, p = w ? q.at(i - n ? 2.6 : -3.4, 5.4) : q.at([1.6, -1.5, .3][i], [.6, 1.4, 2.2][i]); A.obj.position.set(p.x, X.floorY(p.x, p.z), p.z); A.obj.rotation.y = D.ORES[k].a * PI / 180 + (w ? 0 : [PI, 2.4, -2.2][i]); if (w) A.hold('rifle'); else { A.wear('hard'); A.hold('axe'); } A.job = !w; A.t = i * .7; A.move('Idle'); X.scene.add(A.obj); q.folk.push(A); }); }
  for (const A of q.folk) { A.update(dt); if (A.job && (A.t -= dt) < 0) { A.t = 1.6 + random() * .5; A.do('Chop', { full: true }); const p = A.obj.position; X.after(.45, () => { if (dist(p, X.hero) < 22) X.snd('chop', .25); X.puff(p.x + sin(A.obj.rotation.y) * .8, p.y + .3, p.z + cos(A.obj.rotation.y) * .8, { life: .8, size: .3, grow: .8, vy: .5, spread: .8, a: .3, col: [.6, .56, .5] }); }); } }
}

// ---------- караван ----------
function gone(id) { const g = live.get(id); if (!g) return; g.folk.forEach(A => { A.obj.removeFromParent(); A.dispose(); }); g.ass?.removeFromParent(); g.box?.removeFromParent(); if (g.rig) { g.rig.g.removeFromParent(); g.rig.m.dispose(); const i = Car.still.indexOf(g.rig); if (i >= 0) Car.still.splice(i, 1); } g.trail?.removeFromParent(); live.delete(id); }
function donkey() { const m = part('donkey_b', tint('#b4a89c')), J = KIT.donkey_b.j, g = new THREE.Group(); g.add(m); const h = part('donkey_h', tint('#b4a89c')); h.position.set(...J[0]); g.add(h); g.legs = [[1, 1, 'f'], [1, -1, 'f'], [2, 1, 'r'], [2, -1, 'r']].map(([i, s, k]) => { const l = part('donkey_' + k, tint('#b4a89c')); l.position.set(J[i][0] * s, J[i][1], J[i][2]); g.add(l); return l; }); g.head = h; X.scene.add(g); return g; }
function show(id, L, O) {
  const V = T(L), F = [...crew(id, 'd'), ...crew(id, 'g')].slice(0, 5), g = { v: L.v, n: F.length, folk: [], ph: 0, full: null, key: `${L.v}:${F.length}:${L.car?.t || ''}` }, D0 = F[0] || { m: 'hero_m', look: { hair: 'hair_short', hairColor: '#5a3a24', skin: '#ffffff', jacket: '#6a5a44', pants: '#4a4a50' } };
  if (V.ass) { g.ass = donkey(); if (L.v > 1) { g.box = part(L.v > 2 ? 'ln_cart' : 'ln_sled', mat('prop')); X.scene.add(g.box); } }
  if (V.car) { g.rig = Car.model({ t: L.car?.t || V.car[0], hp: 100, col: L.car?.col || '', x: 0, z: 0, a: 0 }); X.scene.add(g.rig.g); Car.still.push(g.rig); if (V.trail) { g.trail = part('tr_cart', mat('prop')); X.scene.add(g.trail); } }
  const open = V.car && D.CARS[g.rig.s.t].open; for (const [i, f] of (V.car ? open ? [D0] : [] : F.length ? F : [D0]).entries()) { const A = new Actor(f.m, f.look || {}); if (i && f.lr === 'g') A.hold('rifle'); if (!i) A.wear('straw'); if (!V.ass && !V.car && !i) { const s = part('ln_load', tint(O?.col || '#b0a080')); s.scale.setScalar(.42); s.position.set(0, .05, -.24); g.sack = s; A.b.spine_03?.add(s); } X.scene.add(A.obj); g.folk.push(A); }
  if (g.box || g.trail || g.ass) { const l = g.cargo = part('ln_load', tint(O?.col || '#b89a6a')); (g.box || g.trail || g.ass).add(l); l.position.set(0, g.trail ? .72 : g.box ? L.v > 2 ? .74 : .24 : 1.12, g.box ? -.15 : 0); l.scale.set(g.trail ? 2 : 1, g.trail ? 2.2 : 1.3, g.trail ? 1.9 : g.box ? 1 : .55); }
  live.set(id, g); return g;
}
const put = (o, p, dy = 0) => { o.position.set(p.x, X.floorY(p.x, p.z) + dy, p.z); o.rotation.y = p.a; };
function draw(id, q, w, dt, moving) {
  const L = q.L, O = q.O, F = crew(id, 'd').length + crew(id, 'g').length; let g = live.get(id); if (g && g.key !== `${L.v}:${min(5, F)}:${L.car?.t || ''}`) { gone(id); g = null; } g ||= show(id, L, O); const V = T(L), side = L.dir > 0 ? 1 : -1, at = (back, dx = 0) => { const p = along(w, clamp(L.at - side * back, 0, w.len)), a = p.a + (side < 0 ? PI : 0); return { x: p.x + cos(a) * dx, z: p.z - sin(a) * dx, a }; }, sp = moving ? speed(L) : 0; g.p = at(0); g.ph += sp * dt; const full = L.load > 0; if (g.cargo) g.cargo.visible = full; if (g.sack) g.sack.visible = full;
  if (g.rig) { const s = g.rig.s; Object.assign(s, at(0)); Car.pose(g.rig, 0); for (const k of g.rig.wheels) k.w.rotation.x += sp * dt / g.rig.k.wr; if (g.trail) put(g.trail, at(g.rig.k.L / 2 + 2.6)); if (moving && random() < dt * 6) X.puff(s.x - sin(s.a) * 2, X.floorY(s.x, s.z) + .2, s.z - cos(s.a) * 2, { life: 1, size: .35, grow: 1.1, vy: .4, spread: .6, a: .2, col: [.55, .48, .4] }); }
  if (g.ass) { put(g.ass, at(1.6)); const t = g.ph * 3.4; g.ass.legs.forEach((l, i) => { l.rotation.x = moving ? sin(t + (i === 0 || i === 3 ? 0 : PI)) * .42 : 0; }); g.ass.position.y += moving ? abs(sin(t)) * .025 : 0; g.ass.head.rotation.x = moving ? sin(t * 2) * .05 : .35 + sin(now() * 40) * .12; if (g.box) put(g.box, at(L.v > 2 ? 3.75 : 3.6)); }
  g.folk.forEach((A, i) => { if (g.rig) { A.obj.position.set(g.rig.s.x, g.rig.g.position.y + (({ tractor: .62, buggy: -.05 })[g.rig.s.t] ?? 0), g.rig.s.z); A.obj.rotation.y = g.rig.s.a; A.move('Sit'); } else { const p = i ? at(1 + i * 1.5, i % 2 ? 1.25 : -1.25) : at(0, g.ass ? .55 : 0); put(A.obj, p); A.move(sp ? sp > 2.6 ? 'Run' : 'Walk' : 'Idle', sp ? sp > 2.6 ? sp / 4.4 : sp / 1.5 : 1); } A.update(dt); });
}

// ---------- ход дела ----------
const gang = (x, z, n, to) => { const was = new Set(X.men); X.band(x, z, n, to); return X.men.filter(m => !was.has(m)); };
/** Засада: рядом с героем она настоящая, далеко решает охрана */
function holdup(q, w) {
  const L = q.L, p = along(w, L.at), n = 2 + (R.S.day > 8) + (R.S.day > 18); if (dist(p, X.hero) < 170 && !X.hero.ride) { L.hold = 75; raids.set(q.id, gang(p.x + 6, p.z + 4, n, p)); ui.banner(['Засада', name(q), pick(D.HOLDUP), '#e0503c']); X.snd('siren', .3); return; }
  lost(q, random() < shield(L) + States.escort() * .15);
}
function lost(q, won) { const L = q.L; L.hold = 0; raids.delete(q.id); if (won) { C.log(`${name(q)}: отбились от засады`); return say(`${name(q)}: караван отбился`, 'good'); } const n = L.load; L.load = 0; say(`${name(q)}: караван ограбили${n ? `, пропало ${round(n)}` : ''}`, 'bad'); C.log(`${name(q)}: груз отобрали бандиты`); if (L.g && random() < .35) { const f = pick(crew(q.id, 'g')); if (f) { f.hurt = R.S.day + 2; say(`${f.n}: ранение в дороге`, 'bad'); } } }
export const name = q => q.O ? q.O.n : q.k === 'road' ? 'Дорога к трассе' : `Путь: ${C.who(q.k).n}`;
const pack = q => q.O ? floor(cap(q.L) / (D.ITEMS[q.O.out].w || .1)) : 1;
function arrive(q, w) {
  const L = q.L; L.wait = 8; L.dir = -L.dir; const hero = dist(along(w, L.at), X.hero) < 30 && L.esc; if (L.at <= 0) { if (q.O && L.load) { st()[q.O.out] = (st()[q.O.out] || 0) + L.load; L.sum = (L.sum || 0) + L.load; if (dist(along(w, 0), X.hero) < 60) X.float(along(w, 0).x, X.floorY(along(w, 0).x, along(w, 0).z) + 2, along(w, 0).z, `+${L.load} ${low(ui.name(q.O.out))}`, '#84a857'); L.load = 0; } if (!q.O) { L.trips = (L.trips || 0) + 1; L.load = 1; } if (hero) { L.esc = 0; R.xp(45); R.train('leader', 6); say('Довёл караван до дома. Люди это запомнили', 'good'); R.S.morale = min(100, R.S.morale + 2); } } else if (q.O) { L.load = min(floor(q.M.q), pack(q)); q.M.q -= L.load; } else L.load = 1;
}
function run(q, sec, dt) {
  const L = q.L, w = ways.get(q.id); if (!w) return; if (L.b < 1) { L.b = min(1, L.b + sec / (50 + w.len * .35) * (1 + min(2, L.w || 0) * .5)); if (L.b >= 1) { say(`${name(q)}: дорога готова`, 'good'); L.at = 0; L.dir = 1; } return; } if (!L.w) return;
  if (L.hold) { if (dt) { const F = (raids.get(q.id) || []).filter(m => X.men.includes(m) && m.hp > 0); raids.set(q.id, F); if (!F.length && L.hold < 73) { L.hold = 0; R.xp(60); say(`${name(q)}: засада перебита, караван идёт дальше`, 'good'); return; } } if ((L.hold -= sec) <= 0) lost(q, random() < shield(L) * .7); return; }
  for (let k = 0; sec > 0 && k < 400; k++) { if (L.wait > 0) { const t = min(sec, L.wait); L.wait -= t; sec -= t; continue; } const left = L.dir > 0 ? w.len - L.at : L.at, t = min(sec, left / speed(L)); L.at = clamp(L.at + L.dir * speed(L) * t, 0, w.len); sec -= t; if (L.load && !L.safe && L.at < w.len * .55 && L.dir < 0) { L.safe = 1; if (random() < .16 * (1 - shield(L)) * (States.escort() ? .6 : 1)) return holdup(q, w); } if (t === left / speed(L) || L.at <= 0 || L.at >= w.len) { L.safe = 0; arrive(q, w); } }
}
export function step(dt) {
  if (!d || W.FAR) return; const h = X.hero, t = now(), hrs = clamp(t - last, 0, 48), sec = hrs * D.DAY / 24; last = t; if ((slow -= dt) < 0) { slow = .6; count(); const L = here() ? all() : []; for (const q of L) if (!ways.has(q.id) || ways.get(q.id)?.key === undefined) { way(q.id) || ways.set(q.id, { P: [], len: 0, key: `${round(home()?.x)}:${round(home()?.z)}` }); break; }   /* по одному поиску за раз: он дорогой */
    for (const id of [...ways.keys()]) if (!L.some(q => q.id === id)) drop(id); for (const q of L) if (ways.get(q.id)?.len) pave(q.id, q.L); for (const k in D.ORES) if (dist(D.ORES[k], h) < 150) build(k); else if (sites.has(k)) wreck(k); if (random() < .02) way(L[0]?.id || ''); }
  for (const q of all()) { if (q.M) q.M.q = min(store(q.M), q.M.q + rate(q.k) * hrs); const w = ways.get(q.id); if (!w?.len || !here()) continue; run(q, sec, dt); const p = q.L.b < 1 ? along(w, w.len * q.L.b) : along(w, q.L.at), near = dist(p, h) < 95 && !W.under(h.z); if (!near || !q.L.w && q.L.b >= 1) { gone(q.id); continue; } if (q.L.b < 1) { q.L.at = w.len * q.L.b; q.L.dir = 1; draw(q.id, q, w, dt, 0); if (random() < dt * 3) X.puff(p.x, X.floorY(p.x, p.z) + .1, p.z, { life: .9, size: .4, grow: 1, vy: .5, spread: 1.4, a: .3, col: [.55, .47, .38] }); if (random() < dt * .9) X.snd('chop', .2); } else draw(q.id, q, w, dt, !q.L.wait && !q.L.hold); }
  for (const [k, q] of sites) { const O = D.ORES[k], n = dist(O, h); people(k, q, dt, n < 60); siege(k, q, n); }
}
/** Бандиты внутри: просыпаются, когда герой рядом. Перебьёшь всех, рудник можно занять */
function siege(k, q, n) { const M = d.m[k]; if (M?.o === 'me' || n > 46 || W.under(X.hero.z)) return; if (!q.men) { if (M?.free > R.S.day) return; const p = front(D.ORES[k]); q.men = gang(p.x, p.z, D.ORES[k].foe + (R.S.day > 14 ? 1 : 0), p); say(`${D.ORES[k].n}: внутри чужие, ${q.men.length} чел.`, 'bad'); return; } if (q.men.length && !q.men.some(m => X.men.includes(m) && m.hp > 0)) { q.men = []; mineOf(k).free = R.S.day + 2; R.xp(80); ui.banner(['Рудник пуст', D.ORES[k].n, 'Подойди к указателю и займи его', '#84a857']); } }
export function take(k) { const M = mineOf(k); if (!R.S.d.town) return say('Сначала оснуй посёлок: руду надо куда-то везти', 'bad'); if (M.o === 'me') return; if (!R.haul({ wood: 10, scrap: 5 })) return say('Нужно: дерево 10, лом 5', 'bad'); Object.assign(M, { o: 'me', free: 0 }); for (const r of ['n', 'n', 'd']) if (idle().length > 2) hire('m:' + k, r); count(); R.H.sync(); build(k); X.snd('good'); R.xp(120); C.log(`${D.ORES[k].n}: теперь наш`); ui.banner([D.ORES[k].n, 'Рудник твой', 'Дорогу к складу уже топчут', '#84a857']); }
/** Рудник могут отбить: вышка и охрана решают, хватит ли сил */
function assault(k) { const M = d.m[k], pow = 2 + R.S.day * .22 + random() * 4; if (fort(M) >= pow) { C.log(`${D.ORES[k].n}: отбили налёт`); R.xp(20); return say(`${D.ORES[k].n}: охрана отбила налёт`, 'good'); } M.o = ''; M.q = 0; M.free = 0; for (const r of ['n', 'w', 'd', 'g']) fire('m:' + k, r, 9); if (M.line.car) back(M.line); count(); R.H.sync(); wreck(k); say(`${D.ORES[k].n}: рудник отбили бандиты. Люди вернулись домой`, 'bad'); C.log(`${D.ORES[k].n}: потерян`); }
export function dawn() { if (!here()) return; for (const k of R.S.routes) if (!d.t[k]) d.t[k] = line(); for (const k in d.m) if (d.m[k].o === 'me' && R.S.day > 5 && random() < (States.escort() ? .05 : .1)) return assault(k); }
/** Прибавка к торговле от обоза: чем лучше возят, тем больше товара доходит. Пока дорогу строят, торговли нет */
export const gain = k => { const L = d?.t[k]; return !L || !goal('t:' + k) || !here() ? 1 : L.b < 1 || !L.w ? .6 : 1 + L.v * .12 + L.c * .05 + L.r * .04 + (d.road?.b >= 1 ? .1 + d.road.r * .05 : 0); };

// ---------- улучшения ----------
const STEP = { c: ['Вместимость', L => ({ planks: 6 + L.v * 2, cloth: 2 + L.v }), L => `Груз ${cap(L)} кг, станет ${round(T(L).cap * (1 + (L.c + 1) * .3))}`], s: ['Скорость', L => L.v > 3 ? { parts: 3 + L.v, fuel: 2 } : { cloth: 3, planks: 4 + L.v * 2 }, L => `${(speed(L) * 3.6).toFixed(1)} км/ч, станет на пятую часть быстрее`], p: ['Безопасность', L => ({ scrap: 6 + L.v * 3, metal: 1 + L.v }), L => `Засаду переживут с шансом ${round(shield(L) * 100)}%`] };
const spare = L => { const t = D.HAUL[L.v + 1]?.car; return t && Garage.cars().filter(c => t.includes(c.t) && c !== X.hero.car && c.hp >= 40).sort((a, b) => Object.keys(a.up || {}).length - Object.keys(b.up || {}).length)[0]; };
/** Что мешает перейти на следующий вид перевозки */
export function stop(L) { const N = D.HAUL[L.v + 1]; if (!N) return 'Лучше уже некуда'; if (L.c + L.s + L.p < 5) return `Сначала доведи нынешний: ступеней ${L.c + L.s + L.p} из 5`; if (N.car && !spare(L)) return N.t; return N.cost && !has(N.cost) ? 'Не хватает материалов' : ''; }
function back(L) { const p = Garage.berth(); if (p && L.car) { R.S.cars.push({ ...L.car, x: p.x, z: p.z, a: p.a }); Car.enter(); } L.car = null; }
function next(q) {
  const L = q.L, why = stop(L); if (why) return say(why, 'bad'); const N = D.HAUL[L.v + 1]; if (N.cost && !R.haul(N.cost)) return; const c = N.car && spare(L), old = L.car; if (c) { const K = R.S.d.kit ||= {}; let n = 0; for (const k in c.up || {}) if (c.up[k]) { const q = Car.kitKey(k, Car.lvl(c, k)); K[q] = (K[q] || 0) + 1; n++; } for (const [k, v] of Object.entries(c.box || {})) st()[k] = (st()[k] || 0) + v; R.S.cars.splice(R.S.cars.indexOf(c), 1); if (n) say(`Обвес снят и лежит на складе запчастей: ${n}`, ''); if (old) back(L); Car.enter(); L.car = { t: c.t, hp: c.hp, fuel: c.fuel, col: c.col || '' }; }
  L.v++; L.c = L.s = L.p = 0; const s = seats(L), g = crew(q.id, 'g').length; if (g > s) { fire(q.id, 'g', g - s); say(`Мест только ${s + 1}. Лишняя охрана вернулась домой`, ''); } gone(q.id); count(); R.H.sync(); X.snd('good'); R.xp(40); ui.banner(['Перевозка', N.n, N.t, '#84a857']);
}
const TRUNK = { wood: 16, stone: 12 };
const pay = c => R.haul(c) || (say('Не хватает материалов', 'bad'), false), cur = () => all().find(q => q.id === sel) || all()[0];
export const acts = {
  'ln-trunk': () => { if (!d.road && pay(TRUNK)) { d.road = line(); sel = 'r:road'; X.snd('chop'); } ui.refresh(); },
  'ln-sel': id => { sel = id.replace('~', ':'); ui.refresh(); }, 'ln-up': k => { const q = cur(), L = q.L; if (L[k] < 2 && pay(STEP[k][1](L))) { L[k]++; X.snd('chop'); } ui.refresh(); }, 'ln-next': () => { next(cur()); ui.refresh(); },
  'ln-road': () => { const q = cur(), N = D.TRACK[q.L.r + 1]; if (N && pay(N.cost)) { q.L.r++; X.snd('chop'); R.xp(25); } ui.refresh(); }, 'ln-lvl': () => { const q = cur(), N = D.ORELVL[q.M.l]; if (N && pay(N.cost)) { q.M.l++; build(q.k); X.snd('good'); R.xp(60); } ui.refresh(); }, 'ln-tw': () => { const q = cur(), N = D.OREGUARD[q.M.tw]; if (N && pay(N)) { q.M.tw++; build(q.k); X.snd('chop'); } ui.refresh(); },
  'ln-man': (r, n) => { const q = cur(); if (+n > 0) hire(q.id, r); else fire(q.id, r); count(); gone(q.id); R.H.sync(); ui.refresh(); }, 'ln-map': id => { const q = D.ORES[id]; ui.close(); Auto.to(front(q).x, front(q).z, q.n); }, 'ln-to': () => { const q = cur(), g = goal(q.id); ui.close(); if (g) Auto.to(g.x, g.z, name(q)); },
};
export const PAGES = {
  lines() {
    if (!d) return ['Пути', '', '']; count(); const { btn, cost, esc, img } = ui, L = all(), q = cur(), free = Object.keys(D.ORES).filter(k => d.m[k]?.o !== 'me'); if (q) sel = q.id;
    const who = (r, t, note, n, top) => `<div class="row np"><div><b>${t}: ${n}${top < 9 ? ` из ${top}` : ''}</b><p>${note}</p></div><div class="step"><button data-a="ln-man:${r}:-1" aria-label="Убрать" ${n ? '' : 'disabled'}>−</button><button data-a="ln-man:${r}:1" aria-label="Добавить" ${n >= top || !idle().length ? 'disabled' : ''}>+</button></div></div>`, up = (a, t, note, c, why, label = 'Улучшить') => `<div class="row np"><div><b>${t}</b><p>${note}</p>${c ? cost(c) : ''}</div>${btn(a, label, 'pri', !!why || !!c && !has(c))}</div>`;
    const side = () => { if (q.k === 'road') { const l = q.L, P = D.TRACK[l.r + 1]; return `<h3>Дорога к трассе</h3><p>${l.b < 1 ? `Прокладывают: ${round(l.b * 100)}%.` : `Готова. Соседям ближе ехать: товара доходит на ${10 + l.r * 5}% больше.`}</p><h3 class="t">Сейчас: ${D.TRACK[l.r].n}</h3>${P ? up('ln-road', P.n, 'Товара от соседей ещё +5%', P.cost) : '<p class="dim">Асфальта лучше нет от моря до моря.</p>'}`; } const V = T(q.L), l = q.L, M = q.M, w = ways.get(q.id), N = D.HAUL[l.v + 1], P = D.TRACK[l.r + 1], why = stop(l), trip = w?.len ? round(w.len * 2 / speed(l) + 16) : 0;
      return `<h3>${esc(name(q))}</h3><p>${l.b < 1 ? `Дорогу прокладывают: ${round(l.b * 100)}%.` : l.hold ? 'Караван остановила засада.' : !l.w ? 'Некому возить: назначь возчика.' : `${V.n}. ${l.wait ? 'Стоят под погрузкой' : l.dir > 0 ? 'Идут туда' : 'Возвращаются'}.`} ${w?.len ? `Путь ${round(w.len)} м, рейс ${trip} с.` : ''}</p>
        ${M ? `<div class="nums">${ui.stat(round(rate(q.k) * 24), low(ui.name(q.O.out)) + ' в сутки')}${ui.stat(`${floor(M.q)}/${store(M)}`, 'на руднике')}${ui.stat(round(fort(M) * 10) / 10, 'защита')}</div>` : `<div class="nums">${ui.stat('×' + gain(q.k).toFixed(2), 'товара доходит')}${ui.stat(l.trips || 0, 'рейсов')}${ui.stat(round(shield(l) * 100) + '%', 'отобьются')}</div>`}
        <h3 class="t">Люди. Свободны: ${idle().length}</h3>${M ? who('n', 'Горняки', 'Каждый копает свою долю', M.n, 2 + M.l * 2) + who('w', 'Охрана рудника', 'Держит рудник, когда приходят чужие', M.g, 1 + M.tw + M.l) : ''}${who('d', 'Возчик', 'Без него караван стоит', l.w || 0, 1)}${who('g', 'Охрана каравана', `Рядом с возчиком мест: ${seats(l)}`, l.g, seats(l))}
        <h3 class="t">Перевозка: ${V.n}</h3>${Object.entries(STEP).map(([k, s]) => l[k] > 1 ? `<div class="row np"><div><b>${s[0]}</b><p>Доведено до предела</p></div></div>` : up('ln-up:' + k, `${s[0]}, ступень ${l[k]} из 2`, s[2](l), s[1](l))).join('')}${N ? up('ln-next', `Дальше: ${N.n}`, why || `Груз ${N.cap} кг, ${round(N.v * 3.6)} км/ч, мест ${N.crew}`, N.cost, why, 'Перейти') : ''}
        <h3 class="t">Дорога: ${D.TRACK[l.r].n}</h3>${P ? up('ln-road', P.n, P.t, P.cost) : '<p class="dim">Лучшая дорога в области. Фонари горят всю ночь.</p>'}
        ${M ? `<h3 class="t">Рудник, уровень ${M.l}</h3>${D.ORELVL[M.l] ? up('ln-lvl', `Уровень ${M.l + 1}`, D.ORELVL[M.l].t, D.ORELVL[M.l].cost) : '<p class="dim">Глубже только ад, и там своя администрация.</p>'}${D.OREGUARD[M.tw] ? up('ln-tw', ['Вышка', 'Обшитая вышка', 'Стальная вышка'][M.tw], 'Защита рудника +3', D.OREGUARD[M.tw], '', M.tw ? 'Улучшить' : 'Поставить') : ''}` : ''}<div class="wb">${btn('ln-to', 'Проложить маршрут')}</div>`; };
    return ['Рудники и пути', `Рудников ${L.filter(q => q.M).length} из ${Object.keys(D.ORES).length}, торговых путей ${L.filter(q => q.id[0] === 't').length}`, `<div class="two nb"><div class="list one">${L.map(q => `<button class="row np pick ${q.id === sel ? 'on' : ''}" data-a="ln-sel:${q.id.replace(':', '~')}"><div><b>${esc(name(q))}</b><p>${q.L.b < 1 ? 'Строят дорогу' : q.k === 'road' ? D.TRACK[q.L.r].n : T(q.L).n}${q.M ? `. ${round(rate(q.k) * 24)} в сутки` : ''}</p></div></button>`).join('')}${d.road ? '' : `<div class="row np"><div><b>Дорога к трассе</b><p>Соединит посёлок с большой дорогой. Торговля пойдёт бойчее</p>${cost(TRUNK)}</div>${btn('ln-trunk', 'Проложить', 'pri', !has(TRUNK))}</div>`}${free.length ? `<h3 class="t">Ещё не наши</h3>${free.map(k => `<div class="row np">${img(D.ORES[k].out)}<div><b>${D.ORES[k].n}</b><p>${D.ORES[k].t}</p></div>${btn('ln-map:' + k, 'Туда')}</div>`).join('')}` : ''}</div><div class="side">${q ? side() : '<h3>Пока пусто</h3><p>Выбей бандитов с рудника и займи его у указателя. Торговый путь открывают в разделе «Соседи».</p>'}</div></div>`];
  },
};

// ---------- общие машины ----------
/** Жители берут отданные посёлку машины и привозят лом с обочин. Машину видно у ворот, рейс считается раз в день */
export const pool = () => here() ? R.S.cars.filter(c => c.sh && c.hp > 30 && c !== X.hero.car && Garage.reach(c)) : [];
export function errands() { let n = 0; for (const c of pool()) { const V = D.CARS[c.t], fuel = V.foot ? 0 : 2; if (fuel && !R.haul({ fuel: 1 })) { say('Общим машинам не хватает топлива', 'bad'); break; } const k = V.bag / 40 * (.7 + random() * .6), g = [['scrap', 5], ['wood', 7], ['parts', 1.2]]; for (const [i, v] of g) { const q = round(v * (.6 + k)); st()[i] = (st()[i] || 0) + q; n += q; } c.hp = max(30, c.hp - random() * 3); } if (n) { C.log(`Общие машины привезли ${n} ед. добычи`); say(`Люди съездили на общих машинах: +${n} на склад`, 'good'); } }

// ---------- общее ----------
export function enter() { for (const k of [...ways.keys()]) drop(k); for (const k of [...sites.keys()]) wreck(k); for (const id of [...live.keys()]) gone(id); d = R.S.d.ln = { m: {}, t: {}, ...R.S.d.ln }; for (const k in d.m) d.m[k] = { ...fresh(), ...d.m[k], line: { ...line(), ...d.m[k].line } }; for (const k in d.t) d.t[k] = { ...line(), ...d.t[k] }; if (d.road) d.road = { ...line(), ...d.road }; raids.clear(); for (const q of all()) q.L.hold = 0; last = now(); slow = 0; if (here()) for (const k of R.S.routes) d.t[k] ||= { ...line(), b: 1 }; }
export function opened(k) { if (!d || !goal('t:' + k)) return; d.t[k] = line(); if (idle().length > 1) hire('t:' + k, 'd'); count(); R.H.sync(); }
export function shut(k) { if (!d?.t[k]) return; for (const r of ['d', 'g']) fire('t:' + k, r, 9); if (d.t[k].car) back(d.t[k]); delete d.t[k]; drop('t:' + k); R.H.sync(); }
export function near(cand, f) {
  if (!d || W.FAR) return; for (const [k, q] of sites) { const p = q.at(-4.6, 4.4), n = dist(p, f); if (n < 2.4) { const M = d.m[k]; if (M?.o === 'me') cand(n - .5, { t: 'Рудник', x: p.x, z: p.z, do: () => { sel = 'm:' + k; ui.open('lines'); } }); else if (!q.men || !q.men.length) cand(n - .5, { t: 'Занять рудник', x: p.x, z: p.z, do: () => take(k) }); } }
  for (const [id, g] of live) { const q = all().find(q => q.id === id); if (g.p && q && !q.L.esc && q.L.b >= 1 && dist(g.p, f) < 2.6) cand(dist(g.p, f) + .4, { t: 'Сопроводить', x: g.p.x, z: g.p.z, do: () => { q.L.esc = 1; say('Идёшь с караваном. Дойди с ним до дома', 'good'); } }); }
}
export const marks = () => { if (!d || W.FAR) return []; const L = Object.entries(D.ORES).filter(([k]) => d.m[k]?.o === 'me' || dist(D.ORES[k], X.hero) < 260).map(([k, O]) => ({ x: O.x, z: O.z, c: d.m[k]?.o === 'me' ? '#84a857' : '#a8522e' })); for (const q of all()) { const w = ways.get(q.id); if (w?.len && q.L.w) { const p = along(w, q.L.at); L.push({ x: p.x, z: p.z, c: q.L.hold ? '#ff3a2a' : '#ffd890' }); } } return L; };
export const roads = () => all().map(q => ({ P: ways.get(q.id)?.P || [], b: q.L.b, r: q.L.r }));
export const lights = L => { if (X.night() < .3) return; for (const w of ways.values()) for (const p of w.posts || []) if (abs(p.x - X.hero.x) < 45 && abs(p.z - X.hero.z) < 45) L.push({ x: p.x, y: p.y + 1.9, z: p.z, power: 22, range: 11, prio: 20 }); for (const [k, q] of sites) if (d.m[k]?.o === 'me') { const m = q.at(.8, 0); L.push({ x: m.x, y: q.L[0].position.y + 2.2, z: m.z, power: 30, range: 11, prio: 30 }); } };
export const state = () => ({ d, live, sites, ways });
export const check = () => Object.values(D.ORES).every(O => D.ITEMS[O.out]) && D.HAUL.every(q => !q.car || q.car.every(k => D.CARS[k]));
