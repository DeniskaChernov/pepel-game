// Мелкая живность вокруг героя: рыбы, рак, лягушки, бабочки, стрекозы, кузнечики, муравьи, крысы, пауки, мошкара. В сохранение не попадает.
// Модели brook.py → kit44. Всё, кроме точек-частиц, рисуется россыпью: один вызов на вид
import * as THREE from 'three';
import { KIT, FAST, worldMat } from './gfx.js';
import * as W from './world.js';
import * as R from './game.js';
import * as D from './data.js';
import * as ui from './ui.js';
import * as Season from './season.js';
import * as Birds from './birds.js';
import * as Care from './care.js';
import * as Beast from './beast.js';
import * as C from './city.js';

const { sin, cos, PI, hypot, random, min, max, atan2, abs, floor } = Math, dist = (a, b) => hypot(a.x - b.x, a.z - b.z), pick = L => L[random() * L.length | 0], rnd = (a, b) => a + random() * (b - a), wrap = a => atan2(sin(a), cos(a));
let X, slow = 0, T = 0, coat = null; export const init = ctx => { X = ctx; }; const day = () => X.night() < .35, ground = (x, z) => X.floorY(x, z), say = (t, k = '') => ui.msg(t, k);

// ---------- россыпь ----------
const P = {}, m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(0, 0, 0, 'YXZ'), p = new THREE.Vector3(), s = new THREE.Vector3(), MAXN = 24;
function push(n, x, y, z, a, k, rx = 0, rz = 0, sx = 1, sy = 1) { let m = P[n]; if (!m) { m = P[n] = new THREE.InstancedMesh(KIT[n].g, coat ||= worldMat({ see: false }), MAXN); m.frustumCulled = false; m.castShadow = /rat|frog/.test(n); m.n = 0; X.scene.add(m); } if (m.n >= MAXN) return; e.set(rx, a, rz); m4.compose(p.set(x, y, z), q.setFromEuler(e), s.set(k * sx, k * sy, k)); m.setMatrixAt(m.n++, m4); }
const dot = (x, y, z, col, size = .05, life = .25, o = {}) => X.puff(x, y, z, { life, size, grow: 0, vy: 0, spread: 0, a: .95, col, ...o });
const swim = (k, x, y, z, a, sw, big, rx = 0, rz = 0, sy = 1) => { push(`fi_${k}_b`, x, y, z, a, big, rx, rz, 1, sy); const h = KIT[`fi_${k}_t`].hz * big; push(`fi_${k}_t`, x + sin(a) * h * cos(rx), y - sin(rx) * h, z + cos(a) * h * cos(rx), a + sw, big, rx, rz, 1, sy); };

// ---------- вода ----------
const wet = (x, z, deep = .3) => abs(x) < W.HALF && abs(z) < W.HALF && W.heightAt(x, z) < W.WATER_Y - deep && W.inLake(x, z), lakeOf = o => W.LAKES.findIndex(([a, b, r, k]) => hypot((o.x - a) * (k || 1), o.z - b) < r + 14);
const around = (o, r0, r1, ok, n = 14) => { for (let i = 0; i < n; i++) { const a = random() * 6.28, r = rnd(r0, r1), x = o.x + sin(a) * r, z = o.z + cos(a) * r; if (ok(x, z)) return { x, z }; } return null; };
/** Кто водится в озере i: у биокомбината своя рыба */
export const fauna = i => !W.FAR && i === 3 ? { mutant: 6, carp: 2, catfish: 1 } : { carp: 5, perch: 4, bream: 3, pike: 2, catfish: 1 };
const lot = O => { let r = random() * Object.values(O).reduce((a, b) => a + b, 0); for (const k in O) if ((r -= O[k]) < 0) return k; return Object.keys(O)[0]; };
const BIG = { carp: 1.7, perch: 1.7, bream: 1.5, pike: 1.3, catfish: 1.15, mutant: 1.6 };
const fish = [], frogs = [], flits = [], hops = [], rats = []; let crab = null, toss = null, webs = null, lake = null, blooms = [], hills = [], lamps = [];
const rings = (x, z, n = 6, v = 1) => { for (let i = 0; i < n; i++) X.puff(x, W.WATER_Y + .06, z, { life: rnd(.4, .8), size: .09, grow: .12, vy: 1.6, g: 5, spread: v * 1.4, a: .7, col: [.82, .92, .96] }); };
function water(dt) {
  const h = X.hero; for (const f of [...fish]) {
    if (dist(f, h) > 60 || !lake) { fish.splice(fish.indexOf(f), 1); continue; } f.ph += dt * (4 + f.v * 6); const near = dist(f, h) < 6 && !h.car; f.v += ((near ? 2.6 : f.k === 'pike' && sin(T * .4 + f.s) > .93 ? 4.5 : .45) - f.v) * min(1, dt * 3); f.a += (sin(T * .5 + f.s) * .5 + (near ? wrap(atan2(f.x - h.x, f.z - h.z) - f.a) * 2 : 0)) * dt;
    const x = f.x + sin(f.a) * f.v * dt, z = f.z + cos(f.a) * f.v * dt; if (wet(x, z)) { f.x = x; f.z = z; } else f.a += dt * 4;
    if (f.up > 0) { f.up -= dt; const u = 1 - f.up / .8; swim(f.k, f.x, W.WATER_Y + sin(u * PI) * .75, f.z, f.a, sin(f.ph * 3) * .7, BIG[f.k], -cos(u * PI) * .9); if (f.up <= 0) { rings(f.x, f.z, 10, 1.6); X.snd('splash', .9, f); } continue; }
    if ((f.t -= dt) < 0) { f.t = rnd(9, 34); if (random() < .5 && f.k !== 'catfish') { f.up = .8; rings(f.x, f.z, 6); } else rings(f.x, f.z, 3, .2); }
    swim(f.k, f.x, W.WATER_Y + .012, f.z, f.a, sin(f.ph) * .35, BIG[f.k], 0, 0, .22); if (f.k === 'mutant' && X.night() > .4 && random() < dt * 3) dot(f.x, W.WATER_Y + .1, f.z, [.5, 1, .3], .3, .7, { a: .4 });
  }
  for (const f of [...frogs]) { const d = dist(f, h); if (d > 40) { frogs.splice(frogs.indexOf(f), 1); continue; } if (f.up > 0) { f.up -= dt; f.x += sin(f.a) * 2.4 * dt; f.z += cos(f.a) * 2.4 * dt; if (f.up <= 0 && wet(f.x, f.z, .05)) { rings(f.x, f.z, 6); X.snd('splash', .5, f); frogs.splice(frogs.indexOf(f), 1); continue; } } else if (d < 3.4 || (f.t -= dt) < 0) { f.t = rnd(4, 14); f.up = .42; const l = d < 3.4 && around(f, 1, 3, (x, z) => wet(x, z, .05)); f.a = l ? atan2(l.x - f.x, l.z - f.z) : random() * 6.28; } push('fi_frog', f.x, max(ground(f.x, f.z), W.WATER_Y) + (f.up > 0 ? sin((1 - f.up / .42) * PI) * .4 : 0), f.z, f.a, 2.1); }
  if (crab) { const d = dist(crab, h); if (d > 34) crab = null; else { if (d < 3 || sin(T * .3) > .6) { const v = d < 3 ? .9 : .15, x = crab.x - sin(crab.a) * v * dt, z = crab.z - cos(crab.a) * v * dt; if (W.heightAt(x, z) < W.WATER_Y + .5) { crab.x = x; crab.z = z; } else crab.a += PI; if (d < 3) crab.a += wrap(atan2(h.x - crab.x, h.z - crab.z) - crab.a) * dt * 5; } if (W.heightAt(crab.x, crab.z) < W.WATER_Y - .3) crab = null; else push('fi_crab', crab.x, max(ground(crab.x, crab.z), W.WATER_Y - .01), crab.z, crab.a, 2.2); } }
}

// ---------- рыбалка: что клюнуло и как ведёт себя на крючке ----------
export function hooked(f) { return lot(fauna(lakeOf(f))); }
/** Рыба бьётся у поплавка, пока клюёт, и летит к рыбаку, когда вытащили */
export function thrash(f, dt) { f.th = (f.th || 0) + dt; if (KIT.fi_carp_b?.ok && f.sp) swim(f.sp, f.x + sin(f.th * 9) * .1, W.WATER_Y + .03 + abs(sin(f.th * 11)) * .12, f.z, f.th * 3, sin(f.th * 26) * .8, BIG[f.sp], sin(f.th * 14) * .5, sin(f.th * 8) * .6); }
/** true — рыба ушла или борьба продолжается, выдавать нечего */
export function pull(f) {
  const h = X.hero, q = D.FISH[f.sp]; if (f.sp === 'catfish' && (f.tug = (f.tug || 0) + 1) < 4) { f.bite = 1.15; const a = atan2(f.x - h.x, f.z - h.z); if (W.heightAt(h.x + sin(a) * .5, h.z + cos(a) * .5) > W.WATER_Y - .1) { h.x += sin(a) * .22; h.z += cos(a) * .22; } f.hx = h.x; f.hz = h.z; X.snd('splash', .9, f); X.float(h.x, ground(h.x, h.z) + 2.4, h.z, ['ТЯНИ!', 'ЕЩЁ!', 'НЕ ОТДАВАЙ!'][f.tug - 1], '#ffd98a', 1); return true; }
  if (f.sp === 'pike' && random() < .28) { say(q.lost, 'bad'); return true; } const g = Birds.flocks.find(b => b.k === 'gull' && dist(b.L[0], h) < 34); if (g && random() < .22) { X.snd('gullcry', 2, h); Birds.scare(g, h.x, h.z); say('Чайка выхватила рыбу прямо из рук и хохочет на всю воду', 'bad'); return true; }
  toss = { k: f.sp, x: f.x, z: f.z, hx: h.x, hz: h.z, t: 0 }; X.after(.75, () => { R.give(q.get); say(q.t, 'good'); }); return false;
}

// ---------- трава ----------
const BLOOM = /^bloom\d|^rose|^flower/; function scan() {
  const h = X.hero, se = Season.now(), inn = X.inside(), home = R.S.t; blooms = []; hills = []; if (!inn && !h.ride) W.entries(h.x, h.z, 24, t => { if ((t.k ?? 1) <= 0) return; if (BLOOM.test(t.b.name) && blooms.length < 40) blooms.push(t); else if (t.b.name === 'anthill' && hills.length < 2 && dist(t, h) < 16) hills.push(t); });
  lamps = X.night() > .5 && se !== 2 ? W.lamps.filter(l => l.on && dist(l, h) < 24).slice(0, 3) : []; lake = se === 2 || W.ice.on || inn || W.cell.on ? null : around(h, 5, 36, (x, z) => wet(x, z)); const dry = X.wet() < .3 && !X.ash() && !h.car;
  if (lake) { if (fish.length < (FAST ? 6 : 9)) { const k = lot(fauna(lakeOf(lake))), n = k === 'catfish' || k === 'pike' ? 1 : 3; for (let i = 0; i < n; i++) { const x = lake.x + rnd(-1.4, 1.4), z = lake.z + rnd(-1.4, 1.4); if (wet(x, z)) fish.push({ k, x, z, a: random() * 6.28, v: .4, ph: random() * 6, s: random() * 40, t: rnd(2, 20) }); } }
    const edge = (x, z) => { const y = W.heightAt(x, z) - W.WATER_Y; return y > -.08 && y < .35 && around({ x, z }, 1, 5, (a, b) => W.inLake(a, b), 6); }; if (frogs.length < 5 && se !== 1) { const g = around(h, 5, 26, edge, 20); if (g) frogs.push({ ...g, a: random() * 6.28, t: rnd(2, 9), up: 0 }); } if (!crab && random() < .2) { const g = around(h, 5, 22, edge); if (g) crab = { ...g, a: random() * 6.28 }; }
    if (dry && day() && se !== 1 && flits.filter(f => f.drag).length < 3) flits.push({ drag: 1, x: lake.x, z: lake.z, y: .8, a: random() * 6.28, t: 0, hx: lake.x, hz: lake.z, ph: 0 });
    if (home > 18.5 && home < 23.5 && se !== 1 && dry) { if (random() < .5) X.snd('frog', 1.6, frogs.length ? pick(frogs) : lake); if (random() < .16 && dist(lake, h) < 14 && !fire(h, 7)) { X.snd('gnat', .5); const m = X.men.find(m => dist(m, h) < 9); if (m) X.float(m.x, ground(m.x, m.z) + 2.2, m.z, pick(['Хлоп!', 'Кровопийцы', 'Жрут, гады']), '#e8dcb8', 1.6); } } }
  if (dry && day() && se !== 2 && se !== 1 && blooms.length && flits.filter(f => !f.drag).length < (FAST ? 4 : 7)) { const b = pick(blooms); flits.push({ c: 1 + (random() * 4 | 0), x: b.x, z: b.z, y: .5, a: random() * 6.28, t: 0, to: b, sit: 0, ph: random() * 6 }); }
  if (dry && day() && se !== 2 && home > 9 && random() < .1) X.snd('cricket', .35, { x: h.x + rnd(-7, 7), z: h.z + rnd(-7, 7) });
  const dirt = Care.state().d?.rat || 0, st = dirt > 22 && (X.night() > .4 || dirt > 60) && X.placed.find(o => o.p.id === 'storage' && dist(o, h) < 32); if (st && rats.length < min(5, dirt / 16)) rats.push({ o: st, u: random() * 4, v: 0, t: rnd(1, 3), dir: random() < .5 ? 1 : -1, k: rnd(.9, 1.15) }); if (!st) rats.length = 0;
}
const fire = (o, r) => X.placed.some(f => f.p.id === 'fire' && dist(f, o) < r);
function meadow(dt) {
  const h = X.hero, rainy = X.wet() > .4; for (const f of [...flits]) {
    if (dist(f, h) > 34 || rainy && !f.sit || X.night() > .6) { flits.splice(flits.indexOf(f), 1); continue; } f.ph += dt * (f.drag ? 60 : 17); f.t -= dt; const shy = dist(f, h) < 1.8;
    if (f.drag) { if (f.t < 0) { f.t = rnd(.5, 2.2); f.hold = random() < .55; f.a = random() * 6.28; if (hypot(f.x - f.hx, f.z - f.hz) > 9) f.a = atan2(f.hx - f.x, f.hz - f.z); } if (!f.hold) { f.x += sin(f.a) * 5 * dt; f.z += cos(f.a) * 5 * dt; } push('bug_dragon', f.x, W.WATER_Y + f.y + sin(T * 3 + f.hx) * .08, f.z, f.a, 2.6, 0, sin(f.ph) * .14); if (random() < dt * .8) dot(f.x, W.WATER_Y + f.y + .1, f.z, [.8, 1, 1], .12, .15); continue; }
    if (f.sit > 0 && !shy) { f.sit -= dt; const w = 1.15 + sin(T * 2 + f.x) * .28; wings(f, f.y, w); continue; } const to = f.to, tx = to ? to.x : f.x + sin(f.a), tz = to ? to.z : f.z + cos(f.a); if (shy) { f.to = null; f.t = 2; f.a = atan2(f.x - h.x, f.z - h.z); f.sit = 0; } else if (to && hypot(tx - f.x, tz - f.z) < .15) { f.sit = rnd(2, 7); f.y = KIT[to.b.name].sz[1] * to.s * .9; f.to = null; f.t = 0; continue; } else if (f.t < 0 && !to) { f.to = blooms.length ? pick(blooms) : null; f.t = 6; }
    f.a += (wrap(atan2(tx - f.x, tz - f.z) - f.a) * 2.5 + sin(T * 5 + f.ph * .1) * 2) * dt; f.x += sin(f.a) * 1.25 * dt; f.z += cos(f.a) * 1.25 * dt; const g = to && hypot(tx - f.x, tz - f.z) < 1 ? KIT[to.b.name].sz[1] * to.s * .9 : .9; f.y += (g - f.y) * dt * 2 + sin(T * 7 + f.x) * dt * .5; wings(f, f.y, sin(f.ph) * .95 + .25);
  }
  // кузнечики из-под ног
  const v = hypot(h.x - (h.fx ?? h.x), h.z - (h.fz ?? h.z)); h.fx = h.x; h.fz = h.z; if (v > dt * 2 && !h.car && !h.ride && !X.inside() && Season.now() !== 2 && day() && !rainy && random() < dt * .45 && hops.length < 4 && W.isFree(h.x, h.z) && !W.inLake(h.x, h.z)) { const a = atan2(h.x - 0, 1) + random() * 6.28; hops.push({ x: h.x + sin(a) * .8, z: h.z + cos(a) * .8, a, n: 2 + (random() * 2 | 0), t: 0 }); }
  for (const o of [...hops]) { o.t += dt; const u = o.t / .5; if (u < 1) { o.x += sin(o.a) * 3.2 * dt; o.z += cos(o.a) * 3.2 * dt; } else if (o.t > 1.2) { o.t = 0; o.a += rnd(-.6, .6); if (--o.n <= 0) { hops.splice(hops.indexOf(o), 1); continue; } } push('bug_hop', o.x, ground(o.x, o.z) + (u < 1 ? sin(u * PI) * .8 : 0), o.z, o.a, 2.6, u < 1 ? -cos(u * PI) * .6 : 0); }
  // муравьи: тропа от кучи к крошкам и обратно, каждый третий с ношей
  for (const g of hills) for (let i = 0; i < 9; i++) { const u = (T * .06 + i / 9) % 1, back = u > .5, k = back ? 2 - u * 2 : u * 2, a = g.a + 1 + sin(k * 5 + g.x) * .25, r = .5 + k * 3.2, x = g.x + sin(a) * r, z = g.z + cos(a) * r; push('bug_body', x, ground(x, z) + .02, z, a + (back ? PI : 0), .9); if (back && i % 3 === 0) push('bug_fly3', x, ground(x, z) + .05, z, a, .45, .4); }
}
const wings = (f, y, w) => { const Y = ground(f.x, f.z) + y, n = 'bug_fly' + f.c; push('bug_body', f.x, Y, f.z, f.a, 3.3); push(n, f.x, Y, f.z, f.a, 3.3, 0, w); push(n, f.x, Y, f.z, f.a, 3.3, 0, -w, -1); };

/** Мёд зависит от цветов в пятнадцати метрах от пасек. Считается раз в игровой день */
let sweet = { day: -1, k: 1 }; export function honey() {
  if (sweet.day === R.S.day || !X) return sweet.k; const A = X.placed.filter(o => o.p.id === 'apiary'); if (!A.length) return 1; let n = 0; for (const o of A) { let c = 0; W.entries(o.x, o.z, 15, t => { if (BLOOM.test(t.b.name) && (t.k ?? 1) > 0) c++; }); n += min(1, .5 + c * .1); } return (sweet = { day: R.S.day, k: n / A.length }).k;
}
/** Утро: раки со склада уходят в бар */
export function dawn() { const st = R.S.stock; if ((st.crab || 0) > 0 && R.mine().some(s => s[1] === 'bar')) { const n = min(3, st.crab); st.crab -= n; R.S.morale = min(100, R.S.morale + n); C.log(`В баре подали раков: ${n}. Пиво кончилось раньше раков, раки раньше разговоров`); } }

// ---------- крысы, пауки, мошкара ----------
function vermin(dt) {
  const h = X.hero; for (const r of [...rats]) { const o = r.o, H = o.half + .3, scared = hypot(o.x - h.x, o.z - h.z) < 5.5 || Beast.list.some(b => b.k === 'cat' && dist(b, o) < 7) || X.placed.some(l => l.p.id === 'lantern' && l.pw !== false && dist(l, o) < 5); r.t -= dt; if (r.t < 0) { r.t = r.v ? rnd(.5, 2.4) : rnd(.6, 1.8); r.v = r.v ? 0 : 1; if (random() < .25) r.dir *= -1; if (random() < .12 && !scared) X.snd('squeak', .5, o); } if (scared) { r.v = 2.2; r.hide = (r.hide || 0) + dt; if (r.hide > 1.1) { rats.splice(rats.indexOf(r), 1); continue; } } else r.hide = 0;
    r.u = (r.u + r.dir * r.v * dt * 1.5 / H + 4) % 4; const i = floor(r.u), k = (r.u - i) * 2 - 1, [lx, lz, da] = [[k * H, -H, PI / 2], [H, k * H, 0], [-k * H, H, -PI / 2], [-H, -k * H, PI]][i], c = cos(o.p.a || 0), n = sin(o.p.a || 0), x = o.x + lx * c + lz * n, z = o.z - lx * n + lz * c; push('fi_rat', x, ground(x, z) + (r.v ? abs(sin(T * 22 + r.k * 9)) * .02 : 0), z, da + (o.p.a || 0) + (r.dir < 0 ? PI : 0), 1.5 * r.k * (r.hide > .7 ? 1 - (r.hide - .7) * 2 : 1)); }
  const b = X.inside(); if (b && !b.owner && b !== webs?.b) { webs = { b, L: [] }; if (!R.S.d.fauna.web?.includes(b.id)) for (const [i, j] of [[-1, -1], [1, -1], [-1, 1]]) { const w = b.toWorld(i * (b.m.w / 2 - .32), j * (b.m.d / 2 - .32), {}), m = b.toWorld(0, 0, {}); webs.L.push({ ...w, y: b.y + b.m.h * .93, a: atan2(m.x - w.x, m.z - w.z) - PI / 2, t: -1 }); } }
  if (webs) { if (!b) webs = null; else for (const w of webs.L) { if (w.t < 0) { push('bug_web', w.x, w.y, w.z, w.a, 1.25, 0, 0, 1, -1); push('bug_spider', w.x + cos(w.a) * .34, w.y - .5 + sin(T * .8 + w.x) * .18, w.z - sin(w.a) * .34, w.a, 1.5, PI / 2); if (hypot(w.x - h.x, w.z - h.z) < 1.35) { w.t = 0; const L = R.S.d.fauna.web ||= []; if (!L.includes(b.id)) L.push(b.id); if (L.length > 80) L.shift(); X.snd('item', .3); for (let i = 0; i < 8; i++) X.puff(w.x, w.y - .4, w.z, { life: .8, size: .06, vy: -.4, spread: .8, a: .7, col: [.85, .85, .82] }); X.float(h.x, ground(h.x, h.z) + 2.2, h.z, pick(D.WEB), '#e8e4d8', 1.8); } } else if ((w.t += dt) < 1.6) { const k = w.t * 1.7; push('bug_spider', w.x - sin(w.a) * k * .4, max(b.y + .04, w.y - .5 - w.t * 2.6), w.z - cos(w.a) * k * .4, w.a + sin(T * 20) * .2, 1.5); } } }
}
let puffs = 0; function motes(dt) {
  if ((puffs -= dt) > 0) return; puffs = FAST ? .16 : .09; const h = X.hero, se = Season.now(); if (h.car || X.wet() > .4) return; if (se !== 2) for (const c of X.corpses) if (dist(c, h) < 13) { const a = random() * 6.28, up = h.cd > .1 && dist(c, h) < 3 ? 2.4 : 1;   /* взмах разгоняет рой */ dot(c.x + sin(a) * .5 * up, ground(c.x, c.z) + .25 + random() * .6 * up, c.z + cos(a) * .5 * up, [.05, .05, .04], .05, .35, { vx: rnd(-1.5, 1.5), vz: rnd(-1.5, 1.5), vy: rnd(-.4, .6) }); }
  if (X.night() > .55 && (se === 0 || se === 3) && !X.inside() && (lake || blooms.length > 3) && !fire(h, 9)) { const a = random() * 6.28, r = rnd(3, 14), x = h.x + sin(a) * r, z = h.z + cos(a) * r; if (!W.buildingAt(x, z, .5)) dot(x, ground(x, z) + rnd(.3, 1.6), z, [.75, 1, .3], .1, rnd(.5, 1.3), { vx: rnd(-.4, .4), vz: rnd(-.4, .4), vy: .1 }); }
  for (const l of lamps) for (let i = 0; i < 2; i++) { const t = T * (2.2 + i * .7) + l.x + i * 3, x = l.x + sin(t) * (.35 + .25 * sin(t * 1.7)), z = l.z + cos(t * 1.1) * .45; dot(x, l.y - .35 + sin(t * 2.3) * .3, z, [.95, .9, .75], .09, .14); if (random() < .004) X.snd('knock', .06, l); }
  if (day() && se !== 2) for (const o of X.placed) if (o.p.id === 'apiary' && dist(o, h) < 22) { const t = T * 1.4 + random() * .2, b = blooms.length && random() < .5 ? pick(blooms) : null, k = random(), x = b ? o.x + (b.x - o.x) * k : o.x + sin(t * 3) * .7, z = b ? o.z + (b.z - o.z) * k : o.z + cos(t * 2.3) * .7; dot(x, ground(x, z) + (b ? .5 + sin(k * PI) * .9 : .9 + sin(t * 4) * .3), z, [1, .75, .15], .06, .3, { vx: rnd(-1, 1), vz: rnd(-1, 1) }); if (random() < .012) X.snd('bees', .4, o); }
}
export function cand(c, f) {
  const h = X.hero; if (h.car) return; if (crab && dist(crab, f) < 1.5) c(-.5, { t: 'Поймать рака', x: crab.x, z: crab.z, do: () => { crab = null; X.busy(.5, 'Gather', h.x, h.z); if (random() < .3) { R.S.h.hp = max(1, R.S.h.hp - 3); return say('Рак поймал тебя первым. Палец на месте, гордость уплыла', 'bad'); } R.give([['crab', 1]]); say('Рак. Пятился до последнего', 'good'); } });
  const o = Season.now() !== 2 && X.placed.find(o => o.p.id === 'apiary' && dist(o, f) < o.half + 1.2); if (o && !(o.mad > T)) c(1.2, { t: 'Пнуть улей', x: o.x, z: o.z, do: () => { o.mad = T + 60; h.A.do('Kick', { full: true }); X.after(.5, () => { X.snd('bees', 1.6); for (let i = 0; i < 40; i++) dot(h.x + rnd(-.6, .6), ground(h.x, h.z) + rnd(.6, 2), h.z + rnd(-.6, .6), [1, .75, .15], .07, rnd(.6, 2), { vx: rnd(-1.6, 1.6), vz: rnd(-1.6, 1.6) }); R.S.h.hp = max(1, R.S.h.hp - 9); say(pick(['Девять укусов и один урок', 'Пчёлы провели голосование. Единогласно', 'Зачем?.. Вот и пчёлы спросили']), 'bad'); }); } });
}
export function step(dt) {
  if (!KIT.nest_kid?.ok || !R.S?.d.fauna) return; T += dt; if ((slow -= dt) < 0) { slow = 1.1; scan(); } for (const n in P) P[n].n = 0;
  if (!W.cell.on) { water(dt); meadow(dt); } vermin(dt); motes(dt); if (toss) { toss.t += dt / .75; const o = toss, u = min(1, o.t); swim(o.k, o.x + (o.hx - o.x) * u, W.WATER_Y + sin(u * PI) * 1.8 + u * (ground(o.hx, o.hz) + .9 - W.WATER_Y), o.z + (o.hz - o.z) * u, atan2(o.hx - o.x, o.hz - o.z), sin(T * 34) * .8, BIG[o.k], sin(T * 12) * .5, T * 5); if (o.t >= 1) toss = null; }
}
/** Зовётся после всех, кто мог положить свою рыбу в россыпь */
export function flush() { for (const n in P) { const m = P[n]; m.count = m.n; m.visible = m.n > 0; if (m.n) m.instanceMatrix.needsUpdate = true; } }
export function enter() { sweet.day = -1; for (const L of [fish, frogs, flits, hops, rats]) L.length = 0; crab = toss = webs = null; slow = 0; }
export const state = () => ({ fish, frogs, flits, hops, rats, crab, webs, P, blooms, hills });
