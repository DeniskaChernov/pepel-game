// Трамвай «тринадцатый»: прямая линия через оба города. Починить вагон, срастить провод, столкнуть машины с рельсов — и он ходит сам.
// Состояние в S.d.tram: {ok: вагон цел, wire: сращённые пролёты, clr: убранные машины, on: линия открыта, x, dir, k: сбитые, say}
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { part, mat } from './gfx.js';
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as Car from './car.js';
import * as ui from './ui.js';

const { abs, sign, min, max, sqrt, hypot, sin, random, PI, floor, round } = Math, clamp = (v, a, b) => max(a, min(b, v)), pick = a => a[random() * a.length | 0], T = W.TRAM, HL = 5.9, TOP = 9;
let X, d = null, g = null, wires = null, v = 0, wait = 5, lever = 0, man = 0, slow = 0, bell = 0, talk = 9, q = null; export const init = ctx => { X = ctx; };
const NEED = { scrap: 22, parts: 8, metal: 4 }, SPLICE = { scrap: 5, parts: 2 }, near1 = (x, z, f) => hypot(x - f.x, z - f.z);
/** Брошенные машины, которые мешают вагону */
const jam = () => [...W.nodes.values()].filter(n => n.kind === 'wreck' && !d.clr.includes(n.id) && abs(n.z - T.z) < 2.7 && n.x > T.x0 && n.x < T.x1);
export const left = () => ({ fix: !d.ok, wire: d.wire.filter(w => !w).length, jam: jam().length });
const riding = () => !!X.hero.ride?.tram, stopAt = () => T.stops.findIndex(([x]) => abs(x - d.x) < .6);

/** Провод между столбами: целый чуть провисает, оборванный лежит двумя хвостами */
function hang() {
  if (wires) { wires.removeFromParent(); wires.geometry.dispose(); } const P = W.tramPoles, G = [], tube = L => G.push(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(L.map(p => new THREE.Vector3(...p))), 8, .022, 4)), Y = 4.06;
  for (let i = 0; i < P.length - 1; i++) { const [a, b] = [P[i], P[i + 1]], w = T.wires.findIndex(x => x > a && x <= b), y = x => W.heightAt(x, T.z); if (w < 0 || d.wire[w]) tube([[a, y(a) + Y, T.z], [(a + b) / 2, (y(a) + y(b)) / 2 + Y - .1, T.z], [b, y(b) + Y, T.z]]); else for (const [s, x] of [[1, a], [-1, b]]) tube([[x, y(x) + Y, T.z], [x + s * 1.2, y(x) + 2.2, T.z + .1], [x + s * 2.3, y(x) + .12, T.z + .5], [x + s * 5.5, y(x) + .07, T.z + 1.3 * s]]); }
  if (!G.length) return; wires = new THREE.Mesh(mergeGeometries(G), hang.m ||= new THREE.MeshStandardMaterial({ color: '#1c1f22', roughness: .6, metalness: .5 })); wires.castShadow = true; X.scene.add(wires);
}
function sweep() { for (const id of d.clr) { const n = W.nodes.get(id); if (n && !n.gone) { W.hideNode(n); W.sweep(n.x, n.z, 3.2, /^wheel/); } } }
function pose() { const y = W.heightAt(d.x, T.z) + .05; g.position.set(d.x, y + abs(sin(d.x * .52)) * .012 * min(1, abs(v)), T.z); g.rotation.set(0, PI / 2, sin(d.x * .8) * .004 * min(3, abs(v))); q.s.x = d.x; }
export function enter() {
  d = R.S.d.tram = { ok: 0, wire: T ? T.wires.map(() => 0) : [], clr: [], on: 0, x: T?.stops[0][0], dir: 1, k: 0, seen: 0, ...R.S.d.tram }; v = lever = man = 0; wait = 5; if (X.hero.ride?.tram) X.hero.ride = null; if (g) { g.removeFromParent(); const i = Car.still.indexOf(q); if (i >= 0) Car.still.splice(i, 1); g = null; } if (!T) return;
  g = part('tram', mat(d.on ? 'lit' : 'prop')); X.scene.add(g); q = { s: { x: d.x, z: T.z, a: PI / 2 }, k: { W: 2.5, L: 11.4 } }; Car.still.push(q); hang(); sweep(); pose();
}
function check() { if (d.on) return; const l = left(); if (l.fix || l.wire || l.jam) return ui.msg(`Трамваю мешает: ${[l.wire && `обрывов провода ${l.wire}`, l.jam && `машин на рельсах ${l.jam}`].filter(Boolean).join(', ')}`, ''); d.on = 1; g.material = mat('lit'); R.xp(220); X.snd('good'); ding(); ui.banner(['Линия №13', 'Трамвай пошёл', 'Город вспомнил, что он город', 'good']); R.save(); }
const ding = () => { X.snd('tram', .5); X.hero.noise = max(X.hero.noise, riding() ? 40 : 0); };

/** Кто стоит перед вагоном по ходу s: люди и машины. Мертвецы не в счёт */
function ahead(s) {
  const f = d.x + s * HL, far = 2.5 + v * v / 7, on = (o, w) => abs(o.z - T.z) < w && (o.x - f) * s > -1 && (o.x - f) * s < far; if (!riding() && !X.hero.car && on(X.hero, 1.8)) return X.hero;
  return X.men.find(m => !m.band && on(m, 1.7)) || Car.rigs.map(r => r.s).find(c => on(c, 2.6));
}
export function step(dt) {
  if (!g) return; const h = X.hero, dx = abs(d.x - X.focus.x); g.visible = dx < 150; if (wires) wires.visible = abs(X.focus.z - T.z) < 130; if ((slow -= dt) < 0) { slow = .5; sweep(); if (!d.seen && near1(d.x, T.z, h) < 13) { d.seen = 1; ui.msg('На рельсах спит трамвай. Табличка: «Маршрут 13. Скоро буду»', 'good'); } }
  if (!d.on) return; let want = 0; man = max(0, man - dt);
  if (man > 0) { want = lever * 12; if (lever) d.dir = sign(lever); wait = 0; if (d.x + sign(want) * v * v / 9 > T.x1 - 7 && want > 0 || d.x + sign(want) * v * v / 9 < T.x0 + 7 && want < 0) want = 0; }
  else if ((wait -= dt) > 0) want = 0;
  else { const n = T.stops.map(s => (s[0] - d.x) * d.dir).filter(l => l > .5), L = n.length ? min(...n) : 0; if (!n.length) { d.dir *= -1; wait = 6; } else want = d.dir * min(TOP, sqrt(L * 3) + .15); if (abs(v) < 2.4 && stopAt() >= 0 && L > 5 && d.last !== stopAt()) { d.last = stopAt(); wait = 7; want = 0; if (dx < 60) ding(); if (riding()) ui.msg(`Остановка «${T.stops[d.last][1]}»`, ''); if (d.last === 0 || d.last === T.stops.length - 1) d.dir *= -1; } }
  if (d.last >= 0 && abs(T.stops[d.last][0] - d.x) > 4) d.last = -1;
  const s = sign(v) || sign(want), who = s && ahead(s); if (who) { if (sign(want) === s) want = 0; if (X.men.includes(who)) { who.z += (who.z < T.z ? -1.5 : 1.5) * dt; if (abs(who.z - T.z) < 1.4 && abs(v) > 3) v *= .9; } if ((bell -= dt) < 0 && dx < 70) { bell = 2.4; ding(); if (dx < 45) X.float(d.x + s * 5, 3.4, T.z, pick(D.TRAM.honk), '#ffd98a', 1.6); } }
  v += clamp(want - v, -(abs(want) < abs(v) || sign(want) !== sign(v) ? 6 : 1.8) * dt, (abs(want) < abs(v) || sign(want) !== sign(v) ? 6 : 1.8) * dt); d.x = clamp(d.x + v * dt, T.x0 + HL, T.x1 - HL); if (dx > 160 && !riding()) return pose();
  if (abs(v) > 1.6) for (const e of [...X.foes]) if (abs(e.z - T.z) < 1.65 && abs(e.x - d.x) < HL + .5) { X.hitFoe(e, 45 * abs(v), v > 0 ? PI / 2 : -PI / 2, 1, 'car'); v *= e.boss ? .3 : .96; if (e.hp <= 0) { d.k++; X.float(e.x, 2.4, T.z, pick(D.TRAM.hit), '#ffb0a0', 1.6); } }
  if (dx < 60 && abs(v) > 2 && random() < dt * 1.1) for (let i = 0; i < 5; i++) X.puff(d.x + .5, 4.1, T.z, { life: .35, size: .07, vy: -1.5, spread: 1.6, g: 6, a: 1, col: [.65, .85, 1] });
  if (riding()) { h.x = d.x; h.z = T.z; h.a = d.dir * PI / 2; h.noise = max(h.noise, 6 + abs(v)); X.motor(true, abs(v) * .6); if ((talk -= dt) < 0) { talk = 13 + random() * 9; X.float(d.x, 3.6, T.z, pick(D.TRAM.talk), '#ffe6c0', 3.2); } } pose();
}
/** Рычаг: джойстик вдоль рельсов. Отпустил — вагон снова едет по расписанию */
export function drive(x, m) { if (m > .2 && abs(x) > .15) { lever = clamp(x, -1, 1); man = 1.2; } else if (man > .4) { lever = 0; } }
export function board() { const h = X.hero; if (!d.on || h.ride || h.car) return; h.ride = { tram: 1 }; h.A.obj.visible = false; talk = 5; wait = min(wait, 1.5); X.snd('step'); if (!d.rode) { d.rode = 1; ui.msg('Джойстик вдоль рельсов: рычаг. Отпустишь, и вагон поедет по расписанию', ''); } }
export function out() { const h = X.hero; h.ride = null; h.x = d.x; h.z = T.z + (abs(v) > 5 ? 3 : 2.1); W.collide(h, h.r, 'me'); h.A.obj.visible = true; X.motor(false); lever = man = 0; if (abs(v) > 5) { X.hurt(6); ui.msg('На ходу не выходят. Тебе говорили ещё в школе', 'bad'); } Object.assign(R.S.h, { x: h.x, z: h.z }); }
export const door = () => ({ t: 'Выйти', do: out });
export function near(c, f) {
  if (!g || X.hero.ride || X.hero.car) return; const a = abs(d.x - f.x); if (a < 7 && abs(f.z - T.z) < 3.2) { if (!d.on) c(.4, { t: d.ok ? 'Трамвай' : 'Осмотреть трамвай', x: d.x, z: T.z, do: () => ui.open('tram') }); else if (abs(v) < 3) c(.2, { t: 'Сесть в трамвай', x: d.x, z: T.z, do: board }); }
  for (const [x, z] of W.tramStops) { const l = near1(x, z, f); if (l < 3) c(l - 1.2, { t: 'Остановка', x, z, do: () => ui.open('tram') }); } if (!d.ok || d.on) return;
  T.wires.forEach((x, i) => { const l = near1(x, T.z, f); if (!d.wire[i] && l < 4.5) c(l - 3.4, { t: 'Срастить провод', x, z: T.z, do: () => splice(i) }); });
  for (const n of jam()) { const l = near1(n.x, n.z, f); if (l < 4) c(l - (R.S.gone[n.id] != null ? 4 : 1.2), { t: 'Столкнуть с рельсов', x: n.x, z: n.z, do: () => shove(n) }); }
}
function splice(i) { if (!R.pay(SPLICE)) return ui.msg('Нужно: ' + R.costText(SPLICE), 'bad'); X.busy(2.2, 'Build', T.wires[i], T.z); X.after(2.1, () => { d.wire[i] = 1; hang(); X.snd('zap', .5); for (let k = 0; k < 14; k++) X.puff(T.wires[i], 3.9, T.z, { life: .6, size: .09, vy: 0, spread: 3.4, g: 7, a: 1, col: [.7, .88, 1] }); if (random() < .3) { X.hurt(8); X.float(X.hero.x, 2.4, X.hero.z, 'ТОК ЕСТЬ! ТОК ТОЧНО ЕСТЬ!', '#bfe4ff', 2); } R.xp(40); check(); }); }
function shove(n) { X.busy(2.4, 'Build', n.x, n.z); X.snd('crash', .4); X.after(2.3, () => { d.clr.push(n.id); sweep(); R.give([['scrap', 4]]); R.xp(20); X.hero.noise = 34; for (let k = 0; k < 8; k++) X.puff(n.x, .4, n.z, { life: 1.1, size: .5, grow: 1.4, vy: .6, spread: 1.6, a: .4, col: [.5, .46, .4] }); X.float(n.x, 2, n.z, pick(D.TRAM.shove), '#ffd98a', 2); check(); }); }
export function fix() { if (near1(d.x, T.z, X.hero) > 12) return ui.msg('Вагон стоит не здесь', 'bad'); if (!R.pay(NEED)) return ui.msg('Нужно: ' + R.costText(NEED), 'bad'); d.ok = 1; R.xp(90); X.snd('good'); ui.close(); check(); }
export function call(i) { if (!d.on) return; d.dir = sign(T.stops[i][0] - d.x) || 1; wait = 0; d.last = -1; ding(); ui.close(); ui.msg('Трамвай услышал. Если не врёт, едет к тебе', 'good'); }
/** Утро: выручка за билеты */
export function dawn() { if (!d?.on || !T || !R.hasBase()) return; const n = 3 + round(R.S.folk.length / 4); R.S.stock.tokens = (R.S.stock.tokens || 0) + n; ui.msg(`Трамвай привёз выручку: жетонов ${n}, пуговиц ${2 + floor(random() * 7)}`, 'good'); }
export const lights = () => g?.visible && d.on ? [{ x: d.x + d.dir * 9, y: 1.7, z: T.z, power: 46, range: 15, prio: 300, color: '#ffe2b0' }] : [];
export const glows = () => g?.visible && d.on ? [{ x: d.x + d.dir * 8.5, y: 0, z: T.z, r: 6.5, h: 1.1, k: .8, col: '#ffe2b0' }, { x: d.x, y: 0, z: T.z, r: 5.5, h: -1, k: .35, col: '#ffcf90' }] : [];
export const marks = () => !g || !d.seen ? [] : [{ x: d.x, z: T.z, c: '#ff8a5a' }, ...(d.ok && !d.on ? [...T.wires.filter((_, i) => !d.wire[i]).map(x => ({ x, z: T.z, c: '#8ad4ff' })), ...jam().map(n => ({ x: n.x, z: n.z, c: '#ffc233' }))] : [])];
export function page(btn, cost) {
  const l = left(), row = (t, p, b = '') => `<div class="row np"><div><b>${t}</b><p>${p}</p></div>${b}</div>`, h = X.hero, i = T.stops.findIndex(([x]) => abs(x - h.x) < 14 && abs(h.z - T.z) < 12);
  if (!d.on) return ['Трамвай №13', d.ok ? 'Вагон цел. Осталось расчистить линию' : 'Стоит с открытыми дверями и делает вид, что ждёт пассажиров', `<div class="two"><div class="list" style="grid-template-columns:1fr">${row(d.ok ? 'Вагон починен' : 'Вагон сломан', d.ok ? 'Внутри даже подмели' : 'Мотор цел, проводку съели. Возможно, крысы. Возможно, соседи')}${row(l.wire ? `Обрывов провода: ${l.wire}` : 'Провод цел', l.wire ? `Срастить каждый: ${R.costText(SPLICE)}. Места видны на карте после ремонта вагона` : 'Гудит, как до катастрофы')}${row(l.jam ? `Машин на рельсах: ${l.jam}` : 'Путь свободен', l.jam ? 'Сначала разбери на детали, потом сталкивай' : 'Парковаться здесь больше не будут')}</div><div class="side"><img alt="" class="pic" src="${X.thumb('tram')}">${d.ok ? '' : cost(NEED) + btn('tramfix', 'Починить вагон', 'pri', near1(d.x, T.z, h) > 12 || !R.has(NEED))}<p class="note">Ходит сам через оба города, возит бесплатно, давит мертвецов и каждое утро привозит жетоны</p></div></div>`];
  return ['Трамвай №13', `Сбито безбилетников: ${d.k}. Выручка приходит каждое утро`, `<div class="list">${T.stops.map(([x, n], k) => row(n, abs(x - d.x) < 5 ? 'Трамвай стоит здесь' : `До трамвая ${round(abs(x - d.x))} м`, k === i && abs(x - d.x) > 8 ? btn('tramcall:' + k, 'Позвать', 'pri') : k === i ? '<span class="tag">Ты здесь</span>' : '')).join('')}</div>`];
}
export const dbg = { get v() { return v; }, get g() { return g; }, get wires() { return wires; }, jam, splice, shove, set(x, V = 0) { d.x = x; v = V; wait = 0; } };
