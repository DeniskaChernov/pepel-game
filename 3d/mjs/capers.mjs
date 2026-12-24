// Дела: поезд-крепость, конвой, ограбление, правила выживания, большая зима, бункеры, слепая тварь, протезы, рынок воспоминаний, яма, кино, ночной охотник, туман.
// Состояние в S.d.cp, числа и тексты в data.js. main.js зовёт enter, step, near и dawn; deep.js — ride; ui.js берёт page и acts
import * as THREE from 'three';
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as ui from './ui.js';
import * as Car from './car.js';
import * as Cine from './cine.js';
import * as Season from './season.js';
import { KIT, part, mat } from './gfx.js';

const { hypot, sin, cos, atan2, min, max, abs, floor, ceil, random, PI } = Math, pick = L => L[random() * L.length | 0], dist = (a, b) => hypot(a.x - b.x, a.z - b.z), clamp = (v, a, b) => max(a, min(b, v));
let X, d; export const init = ctx => { X = ctx; }, ctx = () => X;
const fresh = () => ({ tr: {}, on: [], n: {}, win: null, heat: 'all', bun: [], arm: '', bitAt: 0, sold: [], got: [], reels: ['kung'], film: -9, hunt: 8, fog: 0, pit: 0 }), now = () => R.S.day * 24 + R.S.t, mood = n => { R.S.morale = clamp(R.S.morale + n, 0, 100); }, count = (k, n = 1) => { d.n[k] = (d.n[k] || 0) + n; }, home = () => X.homes()[0], sk = k => R.S.sk[k] || 0;

// ---------- места ----------
const obj = []; const A0 = W.AREAS;
/** Ровное свободное место ближе всего к точке. r — радиус, one и тот же ответ при каждом входе */
export function spot(cx, cz, r, far = 90) {
  for (let q = 0; q <= far; q += 6) for (let i = 0, n = max(1, floor(q)); i < n; i++) { const a = i / n * 6.283 + q, x = cx + sin(a) * q, z = cz + cos(a) * q; if (max(abs(x), abs(z)) > W.HALF - 26 || W.under(z) || W.inLake(x, z) || abs(z - W.RAIL_Z) < r + 6 || !W.isFree(x, z)) continue;
    const y = W.heightAt(x, z); let ok = !W.buildingAt(x, z, r + 1.5) && !obj.some(o => hypot(o.x - x, o.z - z) < o.r + r + 1) && !R.S.put.some(p => (p.r || 0) === W.REG && hypot(p.x - x, p.z - z) < r + 4) && !Car.rigs.some(c => dist(c.s, { x, z }) < r + 3); for (let k = 0; ok && k < 10; k++) { const u = x + sin(k * .628) * r, v = z + cos(k * .628) * r; ok = W.isFree(u, v) && abs(W.heightAt(u, v) - y) < .5 + r * .07 && !W.inLake(u, v) && !W.buildingAt(u, v, 1.5); } if (ok) return { x, z }; }
  return null;
}
export function put(id, cx, cz, r, o = {}) {
  if (!KIT[id]) return null; const p = spot(cx, cz, r); if (!p) return null; const k = KIT[id], a = o.a ?? (floor(p.x * 7 + p.z * 13) % 8) * PI / 4, m = part(id, mat('prop')), q = { id, ...p, a, r, m, cs: [], ...o }; m.position.set(p.x, W.heightAt(p.x, p.z), p.z); m.rotation.y = a; X.scene.add(m); for (const n of W.nodes.values()) if (!n.gone && hypot(n.x - p.x, n.z - p.z) < r) W.hideNode(n);
  if (id === 'arena') for (let i = 1; i < 22; i++) q.cs.push(W.addCollider({ x: p.x + sin(a + i / 22 * 6.283) * 7.1, z: p.z + cos(a + i / 22 * 6.283) * 7.1, r: .75, h: 1.4 })); else if (k.box) q.cs.push(W.addCollider({ ...p, w: k.box[0], d: k.box[1], a, h: k.sz[1] })); else if (k.r) q.cs.push(W.addCollider({ ...p, r: k.r, h: k.sz[1] }));
  obj.push(q); return q;
}
/** Убрать дворовое: сезон сменился, расставим заново */
export function unyard() { for (const o of obj.filter(o => o.yard)) { o.m.removeFromParent(); o.cs.forEach(W.removeCollider); obj.splice(obj.indexOf(o), 1); } }
function clear() { for (const o of obj) { o.m.removeFromParent(); o.cs.forEach(W.removeCollider); } obj.length = 0; }
export const at = id => obj.find(o => o.id === id), places = () => obj;
export function enter() {
  clear(); convoyEnd(); d = R.S.d.cp = { ...fresh(), ...R.S.d.cp }; heist = null; bout = null; fans = []; raider = null; mist = 0; hunt = null; const L = A0.map(a => [a[3], a[4], a[5]]), h = i => L[i % L.length]; if (!L.length) return;
  const T = W.TOWNS[0] ? [(W.TOWNS[0][0] + W.TOWNS[0][1]) / 2, (W.TOWNS[0][2] + W.TOWNS[0][3]) / 2] : h(0), e = (i, a) => { const q = h(i); return [q[0] + sin(a) * q[2] * .8, q[1] + cos(a) * q[2] * .8]; };
  put('arena', ...(W.FAR ? e(0, 2.4) : [150, 100]), 8.4); put('memstall', ...(W.FAR ? e(0, 5) : [-40, 112]), 2.4);
  D.BUNKERS.forEach((b, i) => { if (W.FAR && i > 1) return; const n = W.FAR ? (W.REG * 2 + i) % D.BUNKERS.length : i, p = W.FAR ? e(i + 1, i * 2 + W.REG) : [[-150, -40], [60, 170], [-30, -240], [286, 120], [-250, 150]][i]; put('hatch', ...p, 1.8, { bun: n }); });
  for (const [i, id] of ['kiosk', 'kvass', 'slide', 'kiosk', 'kvass', 'slide', 'kiosk', 'slide'].entries()) put(id, T[0] + sin(i * 2.4) * (24 + i * 9), T[1] + cos(i * 2.4) * (24 + i * 9), id === 'slide' ? 2.6 : 2.4, { dec: 1 });
}

// ---------- туман, охотник, слепая ----------
let mist = 0; export const fog = () => mist, storm = () => cold() ? mist / .8 : 0, sight = () => 1 - mist * .5;
export const cold = () => d?.win && R.S.day >= d.win.from && R.S.day <= d.win.to;
export function foggy(h = 5) { d.fog = now() + h; ui.banner(['Туман', 'Не видно ни черта', 'Мертвецы видят вдвое хуже. Ты тоже', '#a8b4ba']); X.after(8, () => { const p = X.free(X.hero.x + 30, X.hero.z, 14); if (p && R.S.day > 3 && !X.zoneAt(p.x, p.z) && !X.foes.some(e => e.kind === 'blind')) { X.spawn(p.x, p.z, 'zombie_f', null, 'blind'); ui.msg('В тумане кто-то цокает языком. Иди шагом', 'bad'); X.snd('whisper'); } }); }
/** Свет, которого боится охотник: костры, фары, горящие фонари */
export const lit = (x, z) => X.placed.some(o => /^(fire|lantern|lamp|flame)$/.test(o.p.id) && o.pw !== false && hypot(o.x - x, o.z - z) < 9) || !!X.hero.car && hypot(X.hero.x - x, X.hero.z - z) < 14 || W.lamps.some(l => l.on && hypot(l.x - x, l.z - z) < 7);
let hunt = null, huntT = 20; function nightStep(dt) {
  const h = X.hero, S = R.S, n = X.night(); if (hunt && (!X.foes.includes(hunt) || hunt.hp <= 0)) hunt = null; if (hunt && n < .3) { X.kill(hunt, 1); hunt = null; ui.msg('Светает. Охотник ушёл. До следующей ночи', ''); return; }
  if (hunt || (huntT -= dt) > 0) return; huntT = 20; if (n < .7 || S.day < d.hunt || h.car || h.ride || W.under(h.z) || X.zoneAt(h.x, h.z) === 'me' || random() > .16) return; const a = h.a + PI, p = X.free(h.x + sin(a) * 26, h.z + cos(a) * 26, 8); if (!p) return; prowl(p);
}
export function prowl(p) { hunt = X.spawn(p.x, p.z, 'zombie_m', null, 'hunter'); ui.banner(['Ночной охотник', 'Он уже рядом', 'Не поворачивайся спиной. Ищи свет', '#c07a5a']); X.snd('whisper'); return hunt; }
/** Зовёт dead.js, когда падает особая тварь */
export function slain(kind) { if (kind === 'hunter') { d.hunt = R.S.day + 9; hunt = null; R.give([['tokens', 30], ['hide', 4], ...(R.count('antler') || Object.values(R.S.d.eq).includes('antler') ? [] : [['antler', 1]])]); ui.banner(['Охотник мёртв', 'Кто тут добыча?', 'Рога твои. Носить не стыдно, стыдно не носить', '#84a857']); } if (kind === 'blind') { R.give([['sample', 2], ['tokens', 14]]); ui.msg('Слепая затихла. Теперь можно дышать вслух', 'good'); } }

// ---------- потеря руки ----------
/** Зовётся после укуса. Редко, и только пока обе руки на месте */
export function bitten(sure) {
  if (!d || d.arm || !sure && (R.S.day < 5 || R.S.day < d.bitAt || random() > .012)) return; d.bitAt = R.S.day + 4; X.hero.inv = max(X.hero.inv, 3); X.snd('scream');
  ui.dialog('Укус в руку', 'Зубы вошли до кости. По венам вверх ползёт серое, со скоростью плохой новости. Минуты полторы, не больше.\n\nНож есть. Ремень есть. Водки, как назло, нет.', [['Резать', cut, 'pri'], [`Сыворотка (${R.avail('serum')})`, () => { if (!R.pay({ serum: 1 })) return bitten(1); ui.msg('Серое отступило. Рука ваша, носите', 'good'); }], ['Авось пронесёт', () => X.infect(28)]]);
}
function cut() { d.arm = 'stump'; R.S.d.inf = max(0, R.S.d.inf - 30); R.S.h.hp = max(12, R.S.h.hp - 35); mood(-2); X.dress(); X.blood(X.hero.x, X.floorY(X.hero.x, X.hero.z) + 1, X.hero.z, 14); X.after(.4, () => ui.dialog('Минус рука', 'Орал ты так, что дальние мертвецы зааплодировали. Рука осталась лежать и показала тебе неприличный жест.\n\nЗаражение −30. Протез собирают во вкладке «Дела», раздел «Тело».')); }
export function fit(k) { const q = D.LIMBS[k]; if (!d.arm || !q?.cost || d.arm === k) return; if (q.tech && !C.tech(q.tech)) return ui.msg('Сначала нужна технология «Электросеть»', 'bad'); if (!R.pay(q.cost)) return ui.msg('Нужно: ' + R.costText(q.cost), 'bad'); d.arm = k; X.dress(); X.snd('good'); R.xp(50); ui.msg(`${q.n}: сидит как родной`, 'good'); ui.refresh(); }
const _m = new THREE.Matrix4(), _s = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
/** Протез вместо левой кисти: кость кисти сжата в точку, деталь висит на предплечье */
export function arm(A) {
  A.pros?.removeFromParent(); A.pros = null; const h = A.b.hand_l, f = h?.parent; if (!h) return; h.scale.setScalar(d?.arm ? .001 : 1); const q = D.LIMBS[d?.arm]; if (!q?.img || !KIT[q.img]) return;
  const m = A.pros = part(q.img, mat('held')); f.updateWorldMatrix(true, false); _s.setFromMatrixScale(f.matrixWorld); m.matrixAutoUpdate = false; m.matrix.compose(h.position.clone().multiplyScalar(.9), new THREE.Quaternion().setFromUnitVectors(UP, h.position.clone().normalize()), new THREE.Vector3(1 / _s.x, 1 / _s.y, 1 / _s.z)); f.add(m);
}

// ---------- поезд-крепость ----------
export const wag = k => !!R.S?.d.cp?.tr[k];
export function wagon(k) { if (wag(k)) return; if (!R.pay(D.WAGON[k].cost)) return ui.msg('Нужно: ' + R.costText(D.WAGON[k].cost), 'bad'); d.tr[k] = 1; X.retrain(); X.snd('crash', .4); R.xp(60); ui.msg(`${D.WAGON[k].n}: установлено`, 'good'); ui.refresh(); }
/** Детали обвеса: loco — группа паровоза, side и last — вагоны */
export function trim(g) { const add = (id, z, ry = 0, x = 0, y = 0) => { if (!KIT[id]) return; const m = part(id, mat('prop')); m.position.set(x, y, z); m.rotation.y = ry; g.add(m); }; if (wag('ram')) add('t_ram', 5.4); if (wag('plate')) for (const z of [-14.6, -28]) { add('t_plate', z, 0, 1.55); add('t_plate', z, PI, -1.55); } if (wag('gun')) add('t_gun', -14.6, 0, 0, 3.95); if (wag('home')) add('t_home', -28, 0, 0, 3.9); }
let raider = null; const drop = q => { q.g.removeFromParent(); q.m.dispose(); const i = Car.still.indexOf(q); if (i >= 0) Car.still.splice(i, 1); };
/** Налёт в пути: джип идёт вровень с поездом */
export function ride(dt, dir, v) {
  const h = X.hero, r = h.ride; if (wag('home')) R.S.h.hp = min(R.maxHp(), R.S.h.hp + dt * 4); if (raider && !raider.on) return; if (!r.roll && v > 9) { r.roll = 1; if (R.S.day > 2 && random() < .55) ambush(dir); } const q = raider; if (!q) return;
  q.t += dt; const s = q.car.s, side = q.side * (6.5 + sin(q.t * .7) * 1.2); s.x = h.x - dir * (14 - min(12, q.t * 5)) + sin(q.t) * 1.5; s.z = W.RAIL_Z + side; s.a = dir * PI / 2; Car.pose(q.car, sin(q.t * 3) * .4); for (const w of q.car.wheels) w.w.rotation.x += v * dt / q.car.k.wr; const p = (k, y, z = 0) => new THREE.Vector3(k.x, X.floorY(k.x, k.z) + y, k.z + z); if (random() < dt * 14) X.puff(s.x - dir * 2, X.floorY(s.x, s.z) + .2, s.z, { life: 1, size: .6, grow: 1.4, a: .35, col: [.6, .52, .4] });
  if ((q.cd -= dt) < 0) { q.cd = .8; X.snd('shot', .5); X.tracer(p(s, 1.5), new THREE.Vector3(h.x - dir * (4 + random() * 24), X.floorY(h.x, W.RAIL_Z) + 2.4, W.RAIL_Z)); q.took += wag('plate') ? 1 : 2; } if (wag('gun') && (q.gd = (q.gd || 0) - dt) < 0) { q.gd = .3; q.hp -= 11; X.snd('shot', .6); X.tracer(new THREE.Vector3(h.x - dir * 14.6, X.floorY(h.x, W.RAIL_Z) + 5, W.RAIL_Z), p(s, 1)); if (q.hp <= 0) { X.boom(s.x, s.z, 3, 100, 1); drop(q.car); raider = null; R.give([['scrap', 8], ['fuel', 3], ['tokens', 12 + R.S.day]]); R.xp(70); ui.msg('Джип налётчиков кувыркнулся в канаву. Турель довольна', 'good'); } }
}
export function ambush(dir) { const h = X.hero, side = pick([-1, 1]), car = Car.model({ t: 'uaz', hp: 60, col: '#5a4a3a', x: h.x - dir * 14, z: W.RAIL_Z + side * 6, a: 0 }); X.scene.add(car.g); raider = { on: 1, car, side, t: 0, hp: 130, cd: 1, took: 0 }; X.snd('horn'); ui.banner(['Налёт на поезд', 'Джип справа по борту', wag('gun') ? 'Турель уже повернулась' : 'Отстреливаться нечем: поставь турель', '#e0503c']); }
export function arrived() { const q = raider; if (!q) return; raider = null; drop(q.car); const n = min(q.took, R.count('tokens')); if (n) R.take('tokens', n); ui.msg(n ? `Налётчики отстали. С подножки сняли ${n} жетонов` : 'Налётчики отстали ни с чем', n ? 'bad' : 'good'); }

// ---------- погоня за конвоем ----------
let conv = null; export const convoy = () => conv; export const list = () => conv ? conv.L.filter(q => q.hp > 0) : [];
const along = (P, s) => { let i = 0, L; while ((L = hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1])) < s && i < P.length - 2) { s -= L; i++; } const [a, b] = [P[i], P[i + 1]], k = min(1, s / L); return { x: a[0] + (b[0] - a[0]) * k, z: a[1] + (b[1] - a[1]) * k, a: atan2(b[0] - a[0], b[1] - a[1]) }; }, long = P => { let s = 0; for (let i = 0; i < P.length - 1; i++) s += hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]); return s; };
function convoyEnd() { if (conv) for (const q of conv.L) drop(q.car); conv = null; }
export function convoyGo() {
  if (conv) return ui.msg('Один конвой уже на карте', ''); const h = X.hero, L = W.ROADS.map(q => q[2]).filter(P => long(P) > 130).map(P => { const m = min(...P.map(p => hypot(p[0] - h.x, p[1] - h.z))); return [P, m]; }).filter(q => q[1] < 260).sort((a, b) => a[1] - b[1]); if (!L.length) return ui.msg('Рядом нет длинной дороги: подойди к шоссе', 'bad');
  let P = L[0][0]; const e = P[0], f = P.at(-1); if (hypot(e[0] - h.x, e[1] - h.z) < hypot(f[0] - h.x, f[1] - h.z)) P = [...P].reverse(); const hp = 170 + R.S.day * 5; conv = { P, len: long(P), s: 16, v: 0, hot: 0, L: [] };
  for (const [i, t, col] of [[0, 'uaz', '#4a5648'], [1, 'truck', '#5a5648']]) { const p = along(P, 16 - i * 14), car = Car.model({ t, hp: 100, col, ...p }); X.scene.add(car.g); Car.still.push(car); Car.pose(car, 0); conv.L.push({ i, car, ...p, hp: hp * (i ? 1.5 : 1), max: hp * (i ? 1.5 : 1), r: 1.8, cd: 1 + i, truck: i, hitMe }); }
  ui.close(); ui.banner(['Конвой', 'Грузовик и охрана', 'Отмечен на карте. Догони, расстреляй или протарань', '#ffc233']); X.snd('horn', .5); return conv;
}
function hitMe(dmg, from) { if (this.hp <= 0 || !conv) return; this.hp -= dmg; conv.hot = 12; X.float(this.x, X.floorY(this.x, this.z) + 2.6, this.z, String(floor(dmg)), '#ffb84d'); for (let i = 0; i < 3; i++) X.puff(this.x, X.floorY(this.x, this.z) + 1.2, this.z, { life: .4, size: .2, vy: 2, spread: 2, a: 1, col: [1, .8, .4] }); this.car.s.hp = max(5, 100 * this.hp / this.max); if (this.hp <= 0) wreck(this); }
function wreck(q) {
  X.boom(q.x, q.z, 3, 60, 1); q.smoke = 1; const n = q.truck ? 2 + min(3, floor(R.S.day / 6)) : 2; X.band(q.x, q.z, n, X.hero); if (!q.truck) return ui.msg('Машина охраны горит. Грузовик остался один', 'good');
  conv.done = 40; const F = Object.keys(D.FILMS).filter(k => !d.reels.includes(k)); conv.loot = { x: q.x, z: q.z, L: [['fuel', 6], ['ammo9', 24], ['metal', 5], ['can', 5], ['tokens', 25 + R.S.day * 2], ...R.roll(D.LOOT.arms, 1.4)], reel: F.length && random() < .5 ? pick(F) : '' }; count('convoy'); R.xp(140); ui.banner(['Грузовик встал', 'Добыча твоя', 'Добей охрану и вскрой кузов', '#84a857']);
}
function convoyStep(dt) {
  const c = conv, h = X.hero; if (!c) return; const T = c.L[1]; c.hot -= dt; const goal = T.hp <= 0 ? 0 : c.hot > 0 ? 13.5 : 9; c.v += clamp(goal - c.v, -9 * dt, 3 * dt); c.s += c.v * dt; for (const q of c.L) {
    if (q.hp > 0) { const p = along(c.P, max(0, c.s - q.i * 14)), da = ((p.a - q.a + PI) % (2 * PI) + 2 * PI) % (2 * PI) - PI; q.a += da * min(1, dt * 3); q.x = p.x; q.z = p.z; Object.assign(q.car.s, { x: q.x, z: q.z, a: q.a }); if (dist(q, h) < 130) { Car.pose(q.car, 0); for (const w of q.car.wheels) w.w.rotation.x += c.v * dt / q.car.k.wr; }
      const D0 = dist(q, h); if (D0 < 24 && (q.cd -= dt) < 0 && X.play()) { q.cd = 1.1 + random() * .6; if (W.clear(q.x, q.z, h.x, h.z, -1)) { const y = X.floorY(q.x, q.z) + 1.7, hit = random() < (h.car ? .6 : .4); X.tracer(new THREE.Vector3(q.x, y, q.z), new THREE.Vector3(h.x + (hit ? 0 : random() * 3 - 1.5), y - .4, h.z + (hit ? 0 : 1.6))); X.snd('shot', .6); c.hot = 12; if (hit) h.car ? Car.hurt(4) : X.hurt(8, 'gun'); } }
      if (h.car && D0 < 4.4 && (q.ram = (q.ram || 0) - dt) < 0 && abs(Car.car.v) > 6) { q.ram = .8; const v = abs(Car.car.v); X.snd('crash'); X.view.shake = .4; Car.hurt(5); q.hitMe(v * 5, h.a); if (!conv) return; } }
    else if (q.smoke && dist(q, h) < 70 && random() < dt * 9) X.puff(q.x, X.floorY(q.x, q.z) + 1.4, q.z, { life: 2.4, size: .6, grow: 1.8, vy: 1.8, a: .5, col: [.14, .13, .12] }); q.car.g.visible = dist(q, h) < 130; }
  if (T.hp > 0 && c.s >= c.len) { convoyEnd(); return ui.msg('Конвой ушёл за край карты. Помахали тебе из кузова', 'bad'); } if (c.done && !c.loot && (c.done -= dt) < 0 && dist(T, h) > 40) convoyEnd();
}

// ---------- ограбление ----------
const GOAL = { shop: 'Касса и подсобка', clinic: 'Аптечный сейф', warehouse: 'Контейнер под пломбой', garage: 'Сейф автосервиса', gas: 'Касса заправки', church: 'Ящик для пожертвований', lab: 'Хранилище образцов' }, PLAN = {
  quiet: { n: 'Тихо', cost: { parts: 2 }, t: 'Три щелчка отмычкой. Долго, зато почти без шума', ph: 3, noise: 6, k: 1 }, loud: { n: 'Со взрывом', cost: { grenade: 1 }, t: 'Один заход. Услышит весь район, часть добычи сгорит', ph: 1, noise: 70, k: .75 }, face: { n: 'С наглой рожей', cost: {}, t: 'Халат, планшет и «я из проверки». Если поверят, охраны не будет', ph: 2, noise: 12, k: 1 } };
let heist = null; export const job = () => heist; export const jobs = () => { const h = X.hero, L = W.buildings.filter(b => GOAL[b.type] && !b.owner && !W.under(b.z)).sort((a, b) => dist(a, h) - dist(b, h)), w = floor(R.S.day / 3), n = min(12, L.length); return n < 1 ? [] : [...new Set([0, 1, 2].map(i => L[(w * 5 + i * 4) % n]))]; };
export function plan(id) { const b = X.building(id); if (!b || heist) return; if ((d.jobAt || 0) > R.S.day) return ui.msg(`Город ещё ищет вас. Следующее дело: день ${d.jobAt}`, 'bad'); ui.dialog(GOAL[b.type], `${b.name}. Паша нарисовал план на салфетке. Салфетка с пельменем, поэтому один выход лишний.\n\nКак идём?`, [...Object.entries(PLAN).map(([k, p]) => [`${p.n}: ${p.t}${R.costText(p.cost) ? ` (${R.costText(p.cost)})` : ''}`, () => { if (!R.pay(p.cost)) return ui.msg('Нужно: ' + R.costText(p.cost), 'bad'); start(b, k); }, '']), ['Передумал']]); }
export function start(b, k) { heist = { b, k, ph: 0, st: 'go' }; ui.close(); ui.msg(`Дело началось: ${b.name}. Место на карте`, 'good'); X.to?.(b.doors[0].out.x, b.doors[0].out.z, b.name); return heist; }
const heistOff = () => { if (heist?.m) heist.m.removeFromParent(); heist = null; };
function heistStep(dt) {
  const q = heist, h = X.hero; if (!q) return; const b = q.b, D0 = dist(b, h), p = PLAN[q.k]; if (q.st === 'go' && D0 < 42) { q.st = 'in'; q.p = safeAt(b); q.m = part('safe', mat('prop')); q.m.position.set(q.p.x, b.y, q.p.z); q.m.rotation.y = b.a; X.scene.add(q.m); const ok = q.k === 'face' && random() < .45 + sk('leader') * .1; if (ok) ui.msg('Охрана кивает: «Проверка? Проходите. Бахилы наденьте»', 'good'); else { const s = b.doors[0].out; X.band(s.x, s.z, 2 + min(3, floor(R.S.day / 6))); ui.msg(q.k === 'face' ? '«Какая ещё проверка?» Наглость не сработала' : 'У дверей охрана', 'bad'); } }
  if (q.st === 'run') { q.t += dt; if (D0 > 62) { const n = 26 + R.S.day * 2, L = [['tokens', floor(n * p.k)], ...R.roll(D.LOOT[{ clinic: 'med', gas: 'food', lab: 'med' }[b.type] || 'arms'], 1.6 * p.k), ...R.roll(D.LOOT.crate, 1.6 * p.k)], F = Object.keys(D.FILMS).filter(k => !d.reels.includes(k)), f = F.length && random() < .6 ? pick(F) : ''; if (f) d.reels.push(f); R.give(L); count('heist'); R.xp(130); d.jobAt = R.S.day + 2; heistOff(); ui.banner(['Ушли!', 'Дело сделано', f ? `В мешке ещё и плёнка: «${D.FILMS[f].n}»` : 'Салфетку с планом съели', '#84a857']); } }
}
const safeAt = b => { let best = null; for (const [u, v] of [[-.32, -.3], [.32, -.3], [0, -.3], [-.3, 0], [.3, 0], [0, 0]]) { const q = b.toWorld(b.m.w * u, b.m.d * v, {}), t = { ...q }; W.collide(t, .6); const k = dist(q, t); if (!best || k < best.k) best = { ...q, k }; if (k < .05) break; } return best; };
export function crack() {
  const q = heist, p = PLAN[q.k], h = X.hero; X.busy(p.ph === 1 ? 1.2 : 2.6, 'Gather', q.p.x, q.p.z); X.after(p.ph === 1 ? 1.1 : 2.4, () => { if (heist !== q || q.st !== 'in') return; q.ph++; h.noise = max(h.noise, p.noise); X.snd(p.ph === 1 ? 'crash' : 'ui'); if (p.ph === 1) { X.puff(q.p.x, q.b.y + .8, q.p.z, { life: .8, size: 1.4, grow: 2, a: .8, col: [.9, .8, .6] }); X.view.shake = .4; } else if (random() < .22 - sk('craft') * .03) { h.noise = 34; ui.msg('Отмычка звякнула. На весь квартал', 'bad'); }
    if (q.ph < p.ph) return ui.msg(`Щёлк. ${q.ph} из ${p.ph}`, 'good'); q.st = 'run'; q.t = 0; q.m.removeFromParent(); X.snd('siren'); ui.banner(['Мешок у тебя', 'Теперь бегом', 'Уйди от здания на 60 метров', '#e0503c']); const o = X.free(q.b.x + 26, q.b.z + 10, 14); if (o) X.band(o.x, o.z, 2 + min(3, floor(R.S.day / 7)), h); for (let i = 0; i < 4; i++) { const z = X.free(q.b.x, q.b.z, 26); if (z) X.spawn(z.x, z.z, 'zombie_m').seen = 9; } });
}

// ---------- бойцовская яма ----------
const PIT = [['Разминка', 10, ['', '', '']], ['Бегуны', 25, ['runner', 'runner', 'runner', '']], ['Ряженые', 45, ['armor', 'runner', 'runner', '']], ['Тяжёлый вес', 80, ['armor', 'armor', 'zombie_b']], ['Финал сезона', 140, ['armor', 'scream', 'zombie_b', 'zombie_b', 'runner']]];
let bout = null, fans = []; export const fight = () => bout;
export function pit() { const i = min(d.pit, PIT.length - 1), [n, bet] = PIT[i]; ui.dialog('Бойцовская яма', `«Дамы, господа и те, кто ещё не определился!» Ведущий в малиновом пиджаке тычет в тебя микрофоном. Микрофон не подключён.\n\nБой «${n}»: ставка ${bet} жетонов, выигрыш ${bet * 2 + 15}. Добивать до смерти не дадут, зрители заплатили за сезон.`, [[`Выйти на бой (${bet})`, () => { if (!R.pay({ tokens: bet })) return ui.msg('Не хватает жетонов', 'bad'); ring(i); }, 'pri'], ['Пойду посмотрю']]); }
export function ring(i) { const o = at('arena'), h = X.hero; h.x = o.x; h.z = o.z; h.cx = undefined; bout = { i, L: [], t: 0 }; PIT[i][2].forEach((k, j) => { const a = j / PIT[i][2].length * 6.283, big = k === 'zombie_b', e = X.spawn(o.x + sin(a) * 4.6, o.z + cos(a) * 4.6, big ? k : j % 2 ? 'zombie_f' : 'zombie_m', null, big ? null : k || null); e.seen = 99; e.pit = 1; bout.L.push(e); }); X.snd('horn'); ui.banner([PIT[i][0], 'Бой!', 'Из ямы выходит один. Ну, или выносят', '#ffc233']); }
function pitStep(dt) {
  const o = at('arena'), h = X.hero; if (!o) return; const D0 = dist(o, h); fans = fans.filter(m => X.men.includes(m)); if (D0 < 42 && !fans.length && X.night() < .95) for (let i = 0; i < 7; i++) { const a = o.a + .7 + i * .78, f = i % 2; const m = X.man({ model: f ? 'hero_f' : 'hero_m', look: { hair: f ? 'hair_bob' : 'hair_short', hairColor: pick(['#2a2019', '#5a3a24', '#a8482c', '#8a7a6a']), jacket: pick(['#7a4a3a', '#3f5a74', '#a8803a', '#8a3f4a']), pants: '#3a3a44' }, x: o.x + sin(a) * 9, z: o.z + cos(a) * 9, f: 'free', n: 'Зритель', stay: 1, safe: 1, fan: 1 }); m.a = a + PI; fans.push(m); } if (D0 > 60 && fans.length) { for (const m of fans) X.drop(m); fans = []; }
  const b = bout; if (!b) return; b.t += dt; for (const e of [h, ...b.L]) { const q = dist(o, e); if (q > 5.9) { e.x = o.x + (e.x - o.x) / q * 5.9; e.z = o.z + (e.z - o.z) / q * 5.9; } if (e !== h) e.seen = 9; } if (random() < dt * 1.2 && fans.length) { const m = pick(fans); if (m.A.lock <= 0) m.A.do('Cheer', { full: true }); if (random() < .4) X.float(m.x, X.floorY(m.x, m.z) + 2, m.z, pick(['Давай!', 'Левой его!', 'Моя бабка бьёт сильнее!', 'Кусай!', 'Верни ставку!']), '#ffd9a0'); }
  if (R.S.h.hp < 18) { for (const e of [...b.L]) if (X.foes.includes(e)) X.kill(e, 1); bout = null; R.S.h.hp = 30; h.x = o.x + sin(o.a) * 10; h.z = o.z + cos(o.a) * 10; mood(-1); return ui.dialog('Полотенце', 'Судья бросил полотенце. Попал в лицо. Ставка сгорела, зубы на месте, почти все.'); }
  if (b.L.every(e => e.hp <= 0 || !X.foes.includes(e))) { bout = null; const [n, bet] = PIT[b.i]; if (b.i === d.pit) d.pit++; R.give([['tokens', bet * 2 + 15]]); R.xp(40 + b.i * 45); X.snd('good'); for (const m of fans) m.A.do('Cheer', { full: true }); ui.banner(['Победа', n, d.pit >= PIT.length ? 'Чемпион ямы. Пояс сделан из ремня безопасности' : 'Следующий соперник уже злится', '#84a857']); if (d.pit === PIT.length && !d.champ) { d.champ = 1; R.give([['medkit', 3], ['metal', 12]]); mood(8); } }
}

// ---------- кино ----------
export function cinema(o) { ui.dialog('Летний кинотеатр', `Плёнок: ${d.reels.length} из ${Object.keys(D.FILMS).length}. Сеанс вечером, с семи. Проектор пьёт одно топливо и орёт на весь лес.`, [...d.reels.map(k => [`«${D.FILMS[k].n}»`, () => show(o, k), '']), ['Потом']]); }
export function show(o, k) {
  const S = R.S, f = D.FILMS[k]; if (S.t < 19 && S.t > 5) return ui.msg('Днём на экране видно только простыню. Приходи после семи', ''); if (d.film === S.day) return ui.msg('Второй сеанс за ночь? Людям завтра работать', ''); if (!R.haul({ fuel: 1 })) return ui.msg('Проектору нужно топливо', 'bad'); d.film = S.day;
  const a = o.p.a, z = [sin(a), cos(a)], cast = [-2, -1, 0, 1, 2].map(i => ({ i, x: o.x + z[0] * 6.5 + z[1] * i * 1.3, z: o.z + z[1] * 6.5 - z[0] * i * 1.3 })), look = i => ({ hair: i % 2 ? 'hair_bob' : 'hair_short', hairColor: ['#2a2019', '#5a3a24', '#8a7a6a'][abs(i) % 3], jacket: ['#7a4a3a', '#3f5a74', '#6a7a4a'][abs(i) % 3], pants: '#3a3a44' });
  const at = () => [o.x, o.z], deg = a * 180 / PI, beam = () => { for (let i = 0; i < 7; i++) { const u = random(); X.puff(o.x + z[0] * (1 + u * 9), W.heightAt(o.x, o.z) + 3.2 - u * 1.6, o.z + z[1] * (1 + u * 9), { life: .35, size: .7 - u * .5, vy: 0, a: .1, col: [.8, .9, 1] }); } }, L = cast.map(c => ({ m: c.i % 2 ? 'hero_f' : 'hero_m', look: look(c.i), x: c.x, z: c.z, a: a + PI, mv: 'SitBed' }));
  Object.assign(X.hero, { x: o.x + z[0] * 8.2 + z[1] * 4.6, z: o.z + z[1] * 8.2 - z[0] * 4.6, a: a + PI });
  Cine.play([{ t: 5, a: [0, 0, 17, deg + 24, 15, 2], b: [0, 0, 13, deg + 8, 12, 2.4], at, hour: 21, sub: `«${f.n}»`, cap: 'Погас последний фонарь. Кто-то шуршит. Кто-то на него шипит.', cast: L, step: beam, start: () => X.snd('horn', .15) }, { t: 6, a: [0, 0, 16, deg - 24, 12, 2], b: [0, 0, 13.5, deg - 12, 11, 2.4], at, hour: 21, cap: f.t, cast: L, step: beam }], () => {
    mood(f.mor); if (f.know) S.d.know += f.know; if (f.sk) R.train(f.sk, 14); R.time(1.8); X.hero.noise = 30; const b = home(); ui.msg(`Настроение +${f.mor}${f.know ? `, знания +${f.know}` : ''}${f.sk ? ', навык вырос' : ''}`, 'good'); if (b && random() < .22) { X.raid(b, 5 + min(7, floor(S.day / 4))); ui.msg('На звук пришли зрители без билетов', 'bad'); } });
}

// ---------- бункеры ----------
export function bunker(o) { const b = D.BUNKERS[o.bun], key = W.REG + ':' + o.bun; if (d.bun.includes(key)) return ui.msg('Бункер пуст: всё живое и полезное уже наверху', ''); X.busy(1, 'Gather', o.x, o.z); X.after(.9, () => room(b, 0, key)); }
export function room(b, i, key) { const q = b.s[i]; if (!q) { d.bun.push(key); count('bun'); R.xp(80); return ui.dialog(b.n, 'Наверху тот же ветер и то же небо. Люк закрывается сам, мягко, как дверь холодильника.', [['Идти дальше']]); } X.snd('box'); ui.dialog(b.n, q[0], q.slice(1).map(([t, r, f]) => [t, () => { gain(f); ui.dialog(b.n, r + gainText(f), [['Дальше', () => room(b, i + 1, key)]]); }, ''])); }
function gain(f) { if (f.give) R.give(f.give); if (f.mor) mood(f.mor); if (f.know) R.S.d.know += f.know; if (f.xp) R.xp(f.xp); if (f.inf) X.infect(f.inf); if (f.reel && !d.reels.includes(f.reel)) d.reels.push(f.reel); for (let i = 0; i < (f.foes || 0); i++) { const p = X.free(X.hero.x, X.hero.z, 9); if (p && dist(p, X.hero) > 3) X.spawn(p.x, p.z, i % 2 ? 'zombie_f' : 'zombie_m').seen = 9; } }
const gainText = f => { const L = [f.mor && `настроение ${f.mor > 0 ? '+' : ''}${f.mor}`, f.know && `знания +${f.know}`, f.inf && `заражение +${f.inf}`, f.reel && `плёнка «${D.FILMS[f.reel].n}»`, f.foes && 'наверху уже ждут'].filter(Boolean).join(', '); return L ? `\n\n${L[0].toUpperCase() + L.slice(1)}.` : ''; };

// ---------- память ----------
export function sell(k) { const m = D.MEMS[k]; if (!m || d.sold.includes(k)) return; ui.dialog(`Продать: ${m.n}?`, `Старуха за прилавком уже держит банку. Вернуть будет нельзя, да ты и не вспомнишь, что возвращать.\n\nВзамен ${m.pay} жетонов. ${m.lose}.`, [['Продать', () => { d.sold.push(k); R.give([['tokens', m.pay]]); if (k !== 'shame') mood(-3); X.snd('whisper'); ui.dialog('Готово', 'В банке что-то светится и плачет. А ты стоишь и думаешь: зачем я сюда пришёл?', [['Ладно', ui.refresh]]); }], ['Оставить себе', ui.refresh]]); }
export function buy(k) { const m = D.MEMBUY[k]; if (!m || d.got.includes(k)) return; if (!near('memstall')) return ui.msg('Лавка памяти отмечена на карте', ''); if (!R.pay({ tokens: m.cost })) return ui.msg('Не хватает жетонов', 'bad'); d.got.push(k); X.infect(2); X.snd('good'); ui.msg(`${m.n}: теперь твоя. ${m.get}`, 'good'); ui.refresh(); }
const near = (id, r = 7) => { const o = at(id); return !!o && dist(o, X.hero) < r; };

// ---------- большая зима ----------
export const need = () => ceil(R.S.folk.length * (C.tech('heat') ? .8 : 1.5) * ({ kids: .5, burn: .4 }[d.heat] ?? 1));
function winterDawn() {
  const S = R.S, i = (S.day - 1) % (Season.LEN || 7); if (!S.d.town || W.FAR) return; if (Season.winter() && i === 0) { d.win = { from: S.day + 3, to: S.day + 5 }; return ui.dialog('Большая зима', `Старики смотрят на небо и молчат. Плохой знак: раньше они молчали только на похоронах.\n\nЧерез 3 дня придёт буран и продержится трое суток. На каждую ночь нужно дров: ${need()}. Сейчас на складе: ${floor(S.stock.wood || 0)}.`, [['Готовиться'], ['Порядок отопления', () => ui.open('capers', 'Дела')]]); }
  if (!d.win) return; if (S.day === d.win.from) { ui.banner(['Большая зима', 'Буран', 'Трое суток. Держим печи', '#a8c4e0']); X.snd('siren'); } if (cold()) { const n = need(), ok = (S.stock.wood || 0) >= n; S.stock.wood = max(0, (S.stock.wood || 0) - n); if (d.heat === 'burn') { S.stock.planks = max(0, (S.stock.planks || 0) - 4); mood(-3); } if (d.heat === 'kids') mood(-5); if (ok) { ui.msg(`Печи горят. Дров ушло: ${n}`, 'good'); return; } mood(-12); d.froze = 1; const L = S.folk.filter(f => !f.post && !/away|mate/.test(f.job) && f.n !== 'Паша'); if (L.length > 3 && random() < .4) { const f = pick(L); S.folk.splice(S.folk.indexOf(f), 1); R.H.lost?.(f, 'Замёрз', home()?.x ?? 0, home()?.z ?? 0); R.H.sync(); ui.dialog('Холодное утро', `${f.n} не проснётся. На окне изнутри иней, а на инее пальцем: «Не будите».`); } else ui.msg('Дрова кончились. Ночь прожили в обнимку, матерясь', 'bad'); }
  else if (S.day > d.win.to) { const bad = d.froze; d.win = null; d.froze = 0; count('winter'); mood(bad ? 4 : 14); S.d.know += 10; R.xp(150); ui.dialog('Буран стих', bad ? 'Мы вышли откапывать двери. Кого-то не досчитались. Весна, говорят, будет ранняя. Говорят каждый год.' : 'Мы вышли откапывать двери. Все. До единого. Кто-то заплакал, кто-то слепил снежного мертвеца и дал ему по морде.\n\nНастроение +14, знания +10.'); }
}

// ---------- правила ----------
const slots = () => R.S.lvl >= 14 ? 4 : R.S.lvl >= 7 ? 3 : 2, prog = r => r.c === 'day' ? R.S.day : r.c === 'kill' ? R.S.kills : floor(d.n[r.c] || 0), knows = k => prog(D.RULES[k]) >= D.RULES[k].need;
export function rule(k) { if (!D.RULES[k] || !knows(k)) return; const i = d.on.indexOf(k); if (i >= 0) d.on.splice(i, 1); else { if (d.on.length >= slots()) return ui.msg(`Больше ${slots()} правил в голове не держится`, 'bad'); d.on.push(k); } ui.refresh(); }

// ---------- общее ----------
export const EVENTS = { fog: () => foggy(4 + random() * 3), convoy: () => { if (!W.FAR || W.ROADS.length) convoyGo(); } };
export const weights = S => ({ fog: S.day > 2 && mist < .1 ? 1 : 0, convoy: S.day > 2 && !conv && !X.hero.car ? .8 : S.day > 2 && !conv ? 1.6 : 0 });
let px = 0, pz = 0, hp0 = 100, slow = 0;
export function step(dt) {
  if (!d) return; const h = X.hero, S = R.S, m = hypot(h.x - px, h.z - pz); px = h.x; pz = h.z; if (m < 2 && !h.car && !h.ride) count(h.noise > 8 ? 'run' : 'sneak', m); if (S.h.hp < hp0) count('pain', hp0 - S.h.hp); hp0 = S.h.hp;
  mist += clamp((W.under(h.z) ? 0 : cold() ? .8 : now() < d.fog ? 1 : 0) - mist, -dt * .12, dt * .12); if (cold() && !W.buildingAt(h.x, h.z)) { const y = X.floorY(h.x, h.z), at = R => { const a = random() * 6.28, r = 2 + random() * R; return [h.x - 7 + sin(a) * r, y + .5 + random() * 6, h.z - 2 + cos(a) * r]; }; for (let i = 0, n = min(6, floor(dt * 110 + random())); i < n; i++) X.puff(...at(17), { life: 1.3, size: .13 + random() * .12, vx: 12, vz: 4, vy: -1.4, a: .95, col: [1, 1, 1] }); if (random() < dt * 7) X.puff(...at(12), { life: 1.8, size: 2.2, grow: 1.6, vx: 10, vz: 3, vy: -.2, a: .22, col: [.93, .96, 1] }); }
  convoyStep(dt); heistStep(dt); pitStep(dt); nightStep(dt); if ((slow -= dt) > 0) return; slow = .5; for (const o of obj) o.m.visible = dist(o, h) < 95; if (heist && S.h.hp <= 0) heistOff();
}
export function cand(c, f) {
  const h = X.hero; for (const o of obj) { if (o.dec && o.id !== 'kvass' || abs(o.x - f.x) > 12) continue; const q = dist(o, f); if (o.id === 'hatch' && q < 2.2) c(q - .8, { t: d.bun.includes(W.REG + ':' + o.bun) ? 'Пустой бункер' : 'Спуститься в бункер', x: o.x, z: o.z, do: () => bunker(o) }); if (o.id === 'arena' && !bout && q < 11) c(3, { t: 'Бойцовская яма', x: o.x, z: o.z, do: pit }); if (o.id === 'memstall' && q < 3.2) c(q - 2, { t: 'Лавка памяти', x: o.x, z: o.z, do: () => ui.open('capers', 'Память') });
    if (o.id === 'kvass' && q < 3 && (o.day || 0) !== R.S.day) c(q - 1.2, { t: 'Налить квасу', x: o.x, z: o.z, do: () => { o.day = R.S.day; X.busy(.9, 'Gather', o.x, o.z); R.S.h.thi = min(100, R.S.h.thi + 35); ui.msg(pick(['Квас девятилетней выдержки. Пить можно, вспоминать нельзя', 'Тёплый, кислый, шевелится. Жажда −35']), 'good'); } }); }
  for (const o of X.placed) if (o.p.id === 'screen' && dist(o, f) < 5.5) c(2, { t: 'Кино', x: o.x, z: o.z, do: () => cinema(o) }); const q = heist; if (q?.st === 'in' && dist(q.p, f) < 1.9) c(-.5, { t: `Вскрыть сейф (${q.ph + 1}/${PLAN[q.k].ph})`, x: q.p.x, z: q.p.z, do: crack }); if (conv?.loot && dist(conv.loot, h) < 4.5) c(.3, { t: 'Вскрыть кузов', x: conv.loot.x, z: conv.loot.z, do: () => { const l = conv.loot; X.busy(1.2, 'Gather', l.x, l.z); conv.loot = null; X.after(1, () => { R.give(l.L); if (l.reel) { d.reels.push(l.reel); ui.msg(`Плёнка: «${D.FILMS[l.reel].n}»`, 'good'); } }); } });
}
export function dawn() { if (!d) return; winterDawn(); if (R.S.day > 3 && !cold() && random() < .14) d.fog = now() + 4; }
/** Прожекторы над ямой */
export const lights = () => { const o = at('arena'); return !o || dist(o, X.hero) > 40 ? [] : [2.6, 5.7].map(a => ({ x: o.x + sin(a) * 4, y: W.heightAt(o.x, o.z) + 4.5, z: o.z + cos(a) * 4, power: 60, range: 14, prio: 200 })); };
export const marks = () => !d ? [] : [...obj.filter(o => !o.dec && !(o.id === 'hatch' && (d.bun.includes(W.REG + ':' + o.bun) || dist(o, X.hero) > 90))).map(o => ({ x: o.x, z: o.z, c: { arena: '#e08a3c', memstall: '#c9b6ff', hatch: '#9ab0b8' }[o.id] })), ...list().map(q => ({ x: q.x, z: q.z, c: '#ff5a3c' })), ...(heist ? [{ x: heist.b.x, z: heist.b.z, c: '#ffc233' }] : []), ...(hunt ? [{ x: hunt.x, z: hunt.z, c: '#8a3a2a' }] : [])];
export const acts = { 'cp-rule': rule, 'cp-arm': fit, 'cp-sell': sell, 'cp-buy': buy, 'cp-wag': wagon, 'cp-plan': plan, 'cp-drop': () => { heistOff(); ui.refresh(); }, 'cp-conv': convoyGo, 'cp-heat': k => { d.heat = k; ui.refresh(); }, 'cp-go': id => { const o = at(id); if (o) { ui.close(); X.to(o.x + sin(o.a) * (o.r + 2), o.z + cos(o.a) * (o.r + 2), id === 'arena' ? 'Бойцовская яма' : 'Лавка памяти'); } }, 'cp-nap': () => { ui.close(); X.sleep(); } };
/** Строки обвеса для страницы поезда */
export const wagons = (btn, cost) => Object.entries(D.WAGON).map(([k, w]) => `<div class="row np ${wag(k) ? 'on' : ''}"><div><b>${w.n}</b><p>${w.t}</p>${wag(k) ? '' : cost(w.cost)}</div>${wag(k) ? k === 'home' ? btn('cp-nap', 'Спать', 'pri') : '<em>стоит</em>' : btn('cp-wag:' + k, 'Поставить', '', !R.has(w.cost))}</div>`).join('');
export function page(arg, { btn, img, cost }) {
  const T = ['Дела', 'Правила', 'Тело', 'Память'], g = T.includes(arg) ? arg : 'Дела', seg = `<div class="seg2" role="tablist">${T.map(n => `<button role="tab" class="${n === g ? 'on' : ''}" data-a="open:capers:${n}">${n}</button>`).join('')}</div>`, row = (b, p, e = '', on) => `<div class="row np ${on ? 'on' : ''}"><div><b>${b}</b><p>${p}</p></div>${e}</div>`, S = R.S;
  if (g === 'Правила') return ['Правила выживания', `Каждое выучено на своей шкуре. В голове держится ${d.on.length} из ${slots()}`, seg + `<div class="list">${Object.entries(D.RULES).map(([k, r]) => { const ok = knows(k), on = d.on.includes(k); return row(r.n, ok ? r.t : `${r.t}. Осталось: ${r.need - min(r.need, prog(r))} (${r.u})`, ok ? btn('cp-rule:' + k, on ? 'Забыть' : 'Запомнить', on ? '' : 'pri') : '', on); }).join('')}</div>`];
  if (g === 'Тело') return ['Тело', d.arm ? D.LIMBS[d.arm].t : 'Обе руки на месте. Цени', seg + `<div class="list">${Object.entries(D.LIMBS).filter(([, q]) => q.cost).map(([k, q]) => `<div class="row np ${d.arm === k ? 'on' : ''}">${img(q.img)}<div><b>${q.n}</b><p>${q.t}</p>${d.arm === k ? '' : cost(q.cost)}</div>${d.arm === k ? '<em>надет</em>' : btn('cp-arm:' + k, 'Собрать', 'pri', !d.arm || !R.has(q.cost))}</div>`).join('')}</div>${d.arm ? '' : '<p class="note" style="margin-top:10px">Протез понадобится, если укус придётся в руку. Не торопи события.</p>'}`];
  if (g === 'Память') { const n = near('memstall'); return ['Рынок воспоминаний', n ? 'Старуха протирает банки. В каждой чей-то лучший день' : 'Лавка отмечена на карте лиловым', seg + `<div class="list">${Object.entries(D.MEMS).map(([k, m]) => { const s = d.sold.includes(k); return row(s ? '???' : m.n, s ? 'Ты что-то здесь продал. Кажется' : `Дают ${m.pay} жетонов. ${m.lose}`, s ? '' : btn('cp-sell:' + k, 'Продать', '', !n)); }).join('')}${Object.entries(D.MEMBUY).map(([k, m]) => { const s = d.got.includes(k); return row(m.n, `${m.get}${s ? '' : `. Цена ${m.cost}, заражение +2`}`, s ? '<em>твоя</em>' : btn('cp-buy:' + k, 'Купить', 'pri', !n || !R.has({ tokens: m.cost })), s); }).join('')}</div>${n ? '' : `<p style="margin-top:10px">${btn('cp-go:memstall', 'Идти в лавку', 'pri', !at('memstall'))}</p>`}`]; }
  const L = []; if (d.win || cold()) L.push(row('Большая зима', `${cold() ? 'Буран идёт' : `Буран придёт в день ${d.win.from}`}. Дров на ночь: ${need()}, на складе ${floor(S.stock.wood || 0)}</p><p style="margin-top:7px;display:flex;flex-wrap:wrap;gap:6px">${[['all', 'Греть всех'], ['kids', 'Общий барак'], ['burn', 'Жечь мебель']].map(([k, n]) => btn('cp-heat:' + k, n, d.heat === k ? 'pri' : '')).join('')}`));
  L.push(heist ? row(`Ограбление: ${heist.b.name}`, { go: 'Доберись до места', in: 'Найди сейф внутри здания', run: 'Уйди от здания на 60 метров' }[heist.st], btn('cp-drop', 'Бросить')) : (d.jobAt || 0) > S.day ? row('Ограбление', `Город ещё ищет вас. Следующее дело: день ${d.jobAt}`) : jobs().map(b => row(`Ограбить: ${GOAL[b.type].toLowerCase()}`, `${b.name}, ${floor(dist(b, X.hero))} м`, btn('cp-plan:' + b.id, 'План', 'pri'))).join(''));
  L.push(row('Погоня за конвоем', conv ? 'Конвой на карте, красные метки' : 'Дозорный знает, когда пойдёт грузовик. Нужна машина и патроны', conv ? '' : btn('cp-conv', 'Ждать у дороги', 'pri'))); if (at('arena')) L.push(row('Бойцовская яма', d.pit >= PIT.length ? 'Ты чемпион. Можно драться за деньги' : `Следующий бой: «${PIT[d.pit][0]}», ставка ${PIT[d.pit][1]}`, btn('cp-go:arena', 'Идти')));
  L.push(row('Бункеры', `Вскрыто: ${d.bun.length}. Люк видно на карте, когда подойдёшь ближе девяноста метров`)); L.push(row('Кино', `Плёнок: ${d.reels.length} из ${Object.keys(D.FILMS).length}. Экран ставят в стройке, раздел «Красота»`)); L.push(row('Поезд-крепость', W.FAR ? 'Поезд остался в родном крае' : `Обвес: ${Object.keys(d.tr).length} из 4. Ставится у поезда`)); L.push(row('Ночной охотник', S.day < d.hunt ? `Не вернётся раньше дня ${d.hunt}` : 'Ходит по ночам за границами посёлка. Боится света'));
  return ['Дела', 'Сомнительные, но прибыльные', seg + `<div class="list">${L.join('')}</div>`];
}
