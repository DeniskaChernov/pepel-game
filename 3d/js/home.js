// Дом: где сердце посёлка и что бывает при переезде. Главный дом один (S.d.home), от него считают работу, сон, дозор, возрождение и место Паши. Остальные файлы спрашивают дом только здесь.
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as W from './world.js';
import * as Pl from './place.js';
import * as ui from './ui.js';
import * as Friend from './friend.js';
import * as Rooms from './rooms.js';
import { KIT } from './gfx.js';

const { hypot, sin, cos, min, max, round, floor, random } = Math, dist = (a, b) => hypot(a.x - b.x, a.z - b.z); let X; export const init = ctx => { X = ctx; };
/** Докуда тянется двор главного дома */
export const REACH = 125;
const door = b => b.doors[0].out, byId = id => W.buildings.find(b => b.id === id), owned = id => id && R.S.b[id]?.o === 'me' && R.near().some(s => s[0] === id);
/** Главный дом: ратуша, выбранный дом, последний занятый, флаг или палатка. null — крыши нет */
export function heart() {
  const S = R.S; if (!S) return null; const hall = C.hall(); if (hall && owned(hall[0])) return byId(hall[0]); if (owned(S.d.home)) return byId(S.d.home);
  const L = R.near().filter(s => byId(s[0])); if (L.length) return byId(L.at(-1)[0]); const p = S.put.filter(p => R.here(p) && (p.id === 'flag' || p.id === 'tent')).sort((a, b) => (a.id === 'tent') - (b.id === 'tent'))[0]; return p ? { x: p.x, z: p.z, tent: 1, doors: [{ out: { x: p.x + 2.2, z: p.z + 2.2 } }] } : null;
}
/** Своё ли это место: во дворе главного дома или на другой своей земле */
export const ours = o => { const h = heart(); return !h || dist(o, h) < REACH || X.zoneAt(o.x, o.z) === 'me'; };
/** Пороги своих домов, ближние к главному первыми. Дальние заимки в распорядок не входят, пока есть двор */
export function homes() {
  const h = heart(); if (!h) return []; const L = [...R.near().map(s => byId(s[0])).filter(Boolean).map(door), ...R.S.put.filter(p => R.here(p) && (p.id === 'tent' || p.id === 'flag')).map(p => ({ x: p.x + 2.2, z: p.z + 2.2 }))].map(o => [dist(o, h), o]).sort((a, b) => a[0] - b[0]), near = L.filter(q => q[0] < REACH); return (near.length ? near : L).map(q => q[1]);
}
// ---------- Паша ----------
const PORCH = { x: -124.8, z: -114.9, a: .5 };
/** Где сидит Паша, пока не вписался в жильцы: у порога главного дома, а без дома у хижины лесника */
export function porch() { const h = heart(); if (!h || h.id === 'hut' || W.FAR) return PORCH; const o = door(h), a = Math.atan2(o.x - h.x, o.z - h.z); for (const s of [1.7, -1.7, 2.6, -2.6, 3.6]) { const p = { x: o.x + cos(a) * s + sin(a) * .4, z: o.z - sin(a) * s + cos(a) * .4, a }; if (W.isFree(p.x, p.z, .4) && !W.buildingAt(p.x, p.z, .3)) return p; } return { ...o, a }; }
let palT = 0; function palFollow(dt) {
  if ((palT -= dt) > 0 || W.FAR || R.S.d.pal !== 1) return; palT = 1; const m = X.men.find(m => m.f === 'pal' && !m.sg && !m.folk); if (!m || m.trek) return; const p = porch(); if (dist(m, p) < 3) return; if (dist(m, X.hero) > 60 || dist(m, p) > 90) { Object.assign(m, { x: p.x, z: p.z, a: p.a, home: { x: p.x, z: p.z }, cx: undefined }); return; } m.trek = p; m.sit = 0; m.seat?.removeFromParent();
}
/** Идёт к новому порогу. true — занят дорогой */
export function trek(m, dt) { const p = m.trek; if (!p) return false; if (X.walk(m, p.x, p.z, 1.5, dt, 'me') < 1.1 || dist(m, p) < 1.1 || dist(m, X.hero) > 70) { Object.assign(m, { x: p.x, z: p.z, a: p.a ?? m.a, trek: null, cx: undefined, home: { x: p.x, z: p.z } }); if (m.seat) { m.A.obj.add(m.seat); m.sit = 1; } m.A.move('Idle'); return true; } m.A.move('Walk', 1); return true; }

// ---------- обыск перед заселением ----------
/** Нычки дома по этажам: [найдено, всего]. Выше третьего этажа новосёлу лезть не обязательно */
export function searched(b) { const k = R.S.b[b.id]?.k || [], n = b.m.loot.length, up = KIT[b.type + '_fl'], f = b.sh > 2 && up?.loot ? min(b.nat, 3) - 1 : 0, off = Rooms.dress(b)?.lost || [], L = [...Array(n).keys()].filter(i => !off.includes(i)); for (let i = 1; i <= f; i++) { const no = Rooms.dress(b, i)?.lost || []; up.loot.forEach((_, j) => no.includes(j) || L.push(i * 50 + j)); } return [L.filter(i => k.includes(i)).length, L.length]; }
/** Почему сюда ещё нельзя вселиться; пусто, если можно */
export const why = b => { const [a, n] = searched(b); return a < n ? `Сначала обыщи весь дом: осмотрено ${a} из ${n}` : ''; };

// ---------- переезд ----------
/** Вещи, которые остались без хозяина: стоят здесь, но ни у главного дома, ни на своей земле */
export const strays = () => R.S.put.filter(p => R.here(p) && !p.cp && !ours(p)); const LINEAR = /wall|fence|gate|path|road|plaza|slab|street|bridge|pier|moat|rail|pipe|spikes/;
const refund = L => { const got = {}; for (const p of L) for (const [k, n] of Object.entries(D.BUILD[p.id]?.cost || {})) got[k] = (got[k] || 0) + n * .7; for (const k in got) if (!(got[k] = floor(got[k]))) delete got[k]; return got; };
const drop = p => { const o = Pl.placed.find(o => o.p === p); if (o) Pl.removePlaced(o); else { const i = R.S.put.indexOf(p); if (i >= 0) R.S.put.splice(i, 1); } };
/** Свободное место во дворе нового дома, по спирали от порога */
function room(h, r) { const o = door(h); for (let i = 0; i < 260; i++) { const a = i * 2.4, d = 4 + r + i * .13, x = o.x + sin(a) * d, z = o.z + cos(a) * d; if (d > 44) break; if (W.buildingAt(x, z, r + .6) || W.ground(x, z).road > .15 || W.inLake(x, z) || !W.isFree(x, z, r) || Pl.placed.some(q => hypot(q.x - x, q.z - z) < r + (q.half || .7) + .4)) continue; return { x, z }; } }
export function haul(L) {
  const h = heart(); let n = 0; const left = []; for (const p of L) { const o = Pl.placed.find(o => o.p === p), s = !LINEAR.test(p.id) && o && room(h, max(.7, o.half || .7)); if (!s) { left.push(p); continue; } Pl.removePlaced(o); p.x = +s.x.toFixed(2); p.z = +s.z.toFixed(2); R.S.put.push(p); Pl.addPlaced(p); n++; }
  const got = refund(left); left.forEach(drop); pay(got); return [n, left.length, got];
}
const pay = got => { for (const k in got) R.S.stock[k] = (R.S.stock[k] || 0) + got[k]; };
/** Что делать с пожитками старого двора */
export function pack() {
  const L = strays(); if (!L.length) return; const h = heart(); if (!h) return; const n = L.length, got = refund(L);
  ui.dialog('Пожитки на старом месте', `У старого дома осталось построек: ${n}. Костёр, верстак и склад там больше не работают: двор теперь у нового порога.`, [
    ['Перевезти, 4 часа', () => { const [a, b, g] = haul(L); R.time(4); X.sync(); ui.msg(`Перевезли: ${a}${b ? `. Разобрали на материалы: ${b}` : ''}`, 'good'); if (Object.keys(g).length) ui.msg('На склад: ' + R.costText(g), 'good'); R.save(); }, 'pri'],
    [`Разобрать: ${R.costText(got) || 'ничего ценного'}`, () => { L.forEach(drop); pay(got); R.time(2); X.sync(); ui.msg('Двор разобран, материалы на складе', 'good'); R.save(); }], ['Оставить соседям', () => { L.forEach(drop); X.sync(); ui.msg('Через час там не осталось даже гвоздей. Соседи!', ''); R.save(); }]]);
}
/** Сменить главный дом: люди, Паша, собака и дозор переходят к новому порогу */
export function settle(id, quiet) {
  const S = R.S, was = S.d.home, old = was !== id && S.b[was]; if (S.b[id]?.o !== 'me') return; S.d.home = id; const yard = old && old.o !== 'me' && old.est || 0; if (yard) { old.est = 0; if (R.kind(byId(id)?.type) === 'home') S.b[id].est = max(S.b[id].est || 0, yard); else pay({ wood: yard * 12, planks: yard * 4 }); } const b = byId(id); if (!b) return; for (const m of [...X.men]) if (m.folk && !m.mate && dist(m, b) > REACH) X.dismiss(m); X.sync(); if (quiet || was === id) return;
  const n = S.folk.filter(f => f.job !== 'mate').length; ui.msg(`Главный дом: ${b.name}`, 'good'); if (yard) ui.msg(S.b[id].est ? 'Огород, сарай и куры переехали за новый дом' : 'Огород разобран: у этого здания нет заднего двора', 'good'); if (n) ui.msg(`Жителей перебралось: ${n}`); if (S.d.pal === 1 && !W.FAR) ui.msg(`${Friend.NAME} хромает следом: ждёт у нового порога`); S.d.pack = 1;
}
/** Здание занято: первый дом становится главным сам */
export function claimed(id) { const S = R.S, first = !owned(S.d.home) || S.d.home === id; if (first) settle(id, !S.d.moved && !strays().length); S.d.moved = 1; }
/** От здания отказались. Если это был главный дом, двор переходит к следующему */
export function left(id) { const S = R.S; if (S.d.home !== id) { if (heart()?.id && strays().length) S.d.pack = 1; return; } S.d.home = null; const h = heart(); if (h?.id) settle(h.id); }
export function step(dt) { palFollow(dt); if (R.S.d.pack && !W.FAR && !ui.isOpen() && document.getElementById('dlg').hidden && !X.hero.car && !X.foes.some(e => dist(e, X.hero) < 16)) { R.S.d.pack = 0; pack(); } }
/** Старое сохранение: переезд уже был, а вещи остались у прежнего дома */
export function enter() { const S = R.S; if (S.d.home && S.b[S.d.home]?.o !== 'me') S.d.home = null; if (!S.d.home) { const h = heart(); if (h?.id) { S.d.home = h.id; S.d.moved = 1; if (!S.d.town && strays().length) S.d.pack = 1; } } }
