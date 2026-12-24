// Надстройка этажей и подвалы под своими домами. Этажи: S.b[id].up, подвал: S.b[id].cel = { k: чем занят }, текущий спуск: S.d.dig.
// Комната одна на всех, стоит за южным краем карты (W.cell), наполняется под дом, в который спустились
import * as THREE from 'three';
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as ui from './ui.js';
import * as Fun from './fun.js';
import { part, mat } from './gfx.js';

const { hypot, sin, cos, min, max, random, PI } = Math, dist = (a, b) => hypot(a.x - b.x, a.z - b.z), pick = L => L[random() * L.length | 0];
let X, d, room = null, id = null, box = []; const doors = {}; export const init = ctx => { X = ctx; };
const now = () => R.S.day * 24 + R.S.t;

// ---------- этажи ----------
export const canFloor = b => b.sh > 2, floors = b => R.S.b[b.id].up || 0;
/** Почему нельзя надстроить. Пустая строка — можно */
export function whyFloor(b) { const s = R.S.b[b.id], n = s.up || 0; return n >= 3 ? 'Выше только совесть' : s.c < 60 ? 'Сначала почини здание' : n === 2 && !Fun.near('towercrane', b.x, b.z, 45) ? 'Третий этаж без крана не поднять: поставь кран в 45 метрах' : ''; }
export const floorCost = b => D.FLOORS[floors(b)];
export function addFloor(b) { const e = whyFloor(b), s = R.S.b[b.id]; if (e) return ui.msg(e, 'bad'); if (!R.pay(floorCost(b))) return ui.msg('Не хватает материалов', 'bad'); s.up = (s.up || 0) + 1; R.xp(50); R.train('craft', 6); X.sync(); X.snd('good'); ui.msg(pick(['Этаж готов. Соседи снизу уже стучат по батарее', 'Этаж готов. Лифта нет и не будет', 'Этаж готов. Перила завтра, честно']), 'good'); R.check(); return true; }

// ---------- подвал ----------
const at = { x: -300, z: 900 }, BOX = { store: [[-1.4, -2.65, 4.4, .7], [-3.45, .4, .7, 1.9], [-2.35, 1.7, 1.7, .7], [2.55, 1.9, 1.5, 1]], mush: [[-1.3, -2.5, 4.2, .8], [-3.3, .1, .8, 2], [-1.1, .9, 2, .8]], still: [[-1.3, -1.9, 2.4, 1.1], [-3.2, .4, .7, 2.3], [.9, .8, 1.4, .8]], bunk: [[-2.9, -1.95, 1, 2], [-.6, -1.95, 1, 2], [-1.6, .9, 1.3, .8]] };
/** Где люк: у задней стены, створками от дома */
const hatch = b => b.toWorld(-b.m.w / 2 + 1.4, -b.m.d / 2 - 1.05, {}), out = b => { const q = b.toWorld(-b.m.w / 2 + 1.4, -b.m.d / 2 - 2.6, {}); return W.isFree(q.x, q.z, .4) && !W.inLake(q.x, q.z) ? q : b.doors[0].out; };
export const inside = () => id;
export function sync() {
  for (const k in doors) if (!R.S.b[k]?.cel || !X.building(k)) { doors[k].removeFromParent(); delete doors[k]; }
  for (const b of W.buildings) { if (!R.S.b[b.id]?.cel || R.S.b[b.id].o !== 'me') continue; const q = hatch(b), m = doors[b.id] ||= part('cel_door', mat('prop')); if (!m.parent) X.scene.add(m); m.position.set(q.x, W.heightAt(q.x, q.z), q.z); m.rotation.y = b.a + PI; }
}
export function dig(b) {
  const s = R.S.b[b.id]; if (s.cel) return; if (!R.pay(D.DIG)) return ui.msg('Не хватает материалов', 'bad'); s.cel = { k: '' }; X.snd('crash', .5); R.xp(40); R.train('craft', 5); const F = pick(D.FINDS); if (F[3]) s.cel.rats = 1; R.give(Object.entries(F[2])); X.sync(); R.check();
  ui.dialog(F[0], F[1] + (F[3] ? '\n\nСпускайся с оружием.' : '\n\nЛюк у задней стены дома. Внизу голые стены: реши, чем их занять.'), [['Спуститься', () => down(b)], ['Потом', null]]); return true;
}
export function down(b) {
  const s = R.S.b[b.id]; if (!s?.cel || X.hero.car || X.hero.ride) return; if (X.foes.some(e => e.seen > 0 && dist(e, X.hero) < 8)) return ui.msg('Сначала разберись с теми, кто за спиной', 'bad'); ui.close(); id = b.id; const o = out(b); d.at = { x: o.x, z: o.z }; Object.assign(W.cell, { ...at, on: 1, w: 3.6, d: 2.85 }); fill(s.cel.k); X.hop(at.x + 2.1, at.z - .3, 'Подвал'); X.hero.a = -2.2;
  if (s.cel.rats) { delete s.cel.rats; for (const x of [-2.6, -1.2]) { const e = X.spawn(at.x + x, at.z + 1.4, x < -2 ? 'zombie_m' : 'zombie_f', null, null); if (e) e.seen = 9; } X.float(at.x - 2, 2.2, at.z + 1.4, 'Ы-ы-ы?', '#ff8a7a', 2); }
}
function fill(k) { empty(); room = new THREE.Group(); room.add(part('cellar', mat('lit'))); if (k) room.add(part('cel_' + k, mat('lit'))); room.position.set(at.x, 0, at.z); X.scene.add(room); box = [[3, -1.95, 1.3, 1.7], ...(BOX[k] || [])].map(([x, z, w, dp]) => W.addCollider({ x: at.x + x, z: at.z + z, w, d: dp, a: 0 })); }
function empty() { room?.removeFromParent(); room = null; box.forEach(W.removeCollider); box = []; }
function leave() { W.cell.on = 0; id = null; d.at = null; empty(); }
export function up() { const q = d.at; for (const e of [...X.foes]) if (W.under(e.z)) X.drop(e); leave(); X.hop(q.x, q.z, 'Свежий воздух. Относительно'); }
export function fit(k) { const c = R.S.b[id]?.cel, F = D.CELLAR[k]; if (!c || c.k === k) return; if (!R.pay(F.cost)) return ui.msg('Не хватает материалов', 'bad'); c.k = k; fill(k); X.hop(at.x + 2.1, at.z - .3); X.snd('chop'); R.xp(25); X.sync(); ui.msg(`${F.n}: обустроено`, 'good'); }
const menu = () => ui.dialog('Чем занять подвал?', 'Сырость бесплатно, остальное за материалы. Передумать можно, но старое пойдёт в печку.', [...Object.entries(D.CELLAR).filter(([k]) => k !== R.S.b[id].cel.k).map(([k, F]) => [`${F.n}: ${F.t}. Цена: ${R.costText(F.cost)}`, () => fit(k), '']), ['Оставить как есть']]);
const USE = {
  store() { let n = 0; for (const k of ['wood', 'stone', 'scrap', 'cloth', 'planks', 'brick', 'metal', 'parts']) { const c = R.count(k); if (c) { R.take(k, c); R.S.stock[k] = (R.S.stock[k] || 0) + c; n += c; } } ui.msg(n ? `Сложено на склад: ${n}` : 'Складывать нечего', n ? 'good' : ''); },
  mush(c) { if ((c.w || 0) > now()) return ui.msg('Грибы ещё думают', ''); c.w = now() + 20; X.busy(1, 'Gather', at.x - 2, at.z); R.give([['mushroom', 5]]); if (random() < .15) { R.S.h.hp = min(R.maxHp(), R.S.h.hp + 10); ui.msg('Один гриб подмигнул. Ты его съел. Стало легче', 'good'); } },
  still(c) { if ((c.w || 0) > now()) return ui.msg('Аппарат осуждающе булькает. Хватит на сегодня', ''); c.w = now() + 12; X.busy(1.4, 'Gather', at.x - 1.9, at.z - 1.9); const S = R.S; S.h.hp = min(R.maxHp(), S.h.hp + 25); S.h.thi = max(5, S.h.thi - 12); S.morale = min(100, S.morale + 1); ui.msg(pick(['Пошло мягко, как совесть у министра', 'Зрение вернулось. Проба удачная', 'Горло обожгло, душу отпустило']), 'good'); }, bunk() { X.sleep(); },
};
export function cand(c, f) {
  if (!d) return; const h = X.hero; if (W.cell.on && !id) return; if (W.cell.on) { const k = R.S.b[id]?.cel?.k; if (hypot(f.x - at.x - 2.9, f.z - at.z + .8) < 1.5) return c(-3, { t: 'Наверх', x: at.x + 3, z: at.z - 1, do: up }); if (hypot(f.x - at.x + 1, f.z - at.z + .7) < 1.5 && k) c(1, { t: D.CELLAR[k].act, x: at.x - 1, z: at.z - .7, do: () => USE[k](R.S.b[id].cel) }); else c(2, { t: k ? 'Переделать подвал' : 'Обустроить подвал', x: h.x, z: h.z, do: menu }); return; }
  for (const k in doors) { const m = doors[k].position; if (hypot(m.x - f.x, m.z - f.z) < 1.9) c(.3, { t: 'В подвал', x: m.x, z: m.z, do: () => down(X.building(k)) }); }
}
export function step() { if (W.cell.on && id && !W.under(X.hero.z)) leave(); }
export const lights = () => W.cell.on && id ? [[-1.6, -2.3], [1.3, -2.3]].map(([x, z]) => ({ x: at.x + x, y: 1.7, z: at.z + z, power: 26, range: 9, always: 1, prio: 1e4 })) : [];
/** До расстановки мира: сохранились в подвале — просыпаемся у люка */
export function fix() { d = R.S.d.dig = { at: null, ...R.S.d.dig }; W.cell.on = 0; id = null; if (room) empty(); if (d.at) { Object.assign(X.hero, d.at); Object.assign(R.S.h, d.at); d.at = null; } }
/** Кнопки в окне здания */
export function panel(b, { btn, cost }) {
  const s = R.S.b[b.id], e = canFloor(b) && whyFloor(b); return (canFloor(b) ? `<h3>Этажи: надстроено ${s.up || 0} из 3</h3><p>Каждый этаж даёт +${Math.round(D.FLOOR_UP * 100)}% к пользе здания. По лестнице внутри можно подняться</p>${(s.up || 0) < 3 ? cost(floorCost(b)) + btn('k-floor', e || 'Надстроить этаж', '', !!e || !R.has(floorCost(b))) : ''}` : '')
    + `<h3>Подвал${s.cel ? `: ${s.cel.k ? D.CELLAR[s.cel.k].n.toLowerCase() : 'пустой'}` : ''}</h3>${s.cel ? `<p>${s.cel.k ? D.CELLAR[s.cel.k].t : 'Голые стены ждут решения'}</p>${btn('k-cel', 'Спуститься')}` : `<p>Кладовая, грибы, самогон или убежище. При копке что-нибудь найдётся</p>${cost(D.DIG)}${btn('k-dig', 'Копать подвал', '', !R.has(D.DIG))}`}`;
}
