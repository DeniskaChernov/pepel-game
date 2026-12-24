// Сюжет: главы с заставками, голос Ники в рации, поручения дальних хозяев и их помощь
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as W from './world.js';
import * as ui from './ui.js';
import * as Cine from './cine.js';
import * as Friend from './friend.js';
import { part, mat } from './gfx.js';
import { WATER_Y } from './plan.js';

const { min, max, hypot } = Math, NIKA = { m: 'hero_f', look: { hair: 'hair_long', hairColor: '#8a8a86', skin: '#c4c8c0', jacket: '#e4e6e2', pants: '#5a6064' }, n: 'Ника' };
export const mute = { on: 0 }; let X, queue = []; export function init(ctx) { X = ctx; }
/** Задание сменилось: done — что выполнено, next — что теперь */
export function turn(done, next) { if (D.NIKA[done]) queue.push(['nika', done]); if (D.CHAPTERS[next]) queue.push(['chapter', next]); }
export function enter() { queue = []; sail = away = 0; }
/** Раз в кадр: сцена ждёт, пока вокруг спокойно */
/** «Надежда» у причала: до рейса стоит всегда, потом заходит через день */
let boat = null, away = 0;
function moor(dt) {
  const [x, z, a] = D.SHIP.at, S = R.S, near = hypot(X.hero.x - x, X.hero.z - z) < 170, on = away || near && (!S.d.ship || S.day > S.d.ship && S.day % 2 === 0); if (!boat) { if (!on) return; X.scene.add(boat = part('ship', mat('lit'))); }
  boat.visible = !!on; if (!on) return; const t = performance.now() / 1000; if (away) away += dt * min(6, 1 + away * .35); boat.position.set(x - away, WATER_Y + Math.sin(t * .9) * .05, z); boat.rotation.set(Math.sin(t * .7) * .012, a * Math.PI / 180, Math.sin(t * .8) * .022);
  if (away && Math.random() < dt * 9) X.puff(x - away + 4.2, WATER_Y + 4.7, z, { life: 3.4, size: .4, grow: 1.9, vy: 1.2, vx: .5, a: .45, col: [.2, .2, .2] });
}
export function step(dt) {
  if (W.FAR) return; moor(dt);
  if (sail) { const p = D.SHIP; if (hypot(X.hero.x - p.x, X.hero.z - p.z) > 110) { sail = 0; for (const k in p.need) R.S.stock[k] = (R.S.stock[k] || 0) + p.need[k]; ui.msg('Дизель заглох: причал остался без защиты. Припасы вернулись на склад', 'bad'); } else if (!X.raiding()) { sail = 0; ship(); } }
  if (!queue.length || mute.on || ui.isOpen() || X.hero.busy > 0 || X.hero.car || X.foes.some(e => hypot(e.x - X.hero.x, e.z - X.hero.z) < 16)) return; const [k, id] = queue.shift(); k === 'nika' ? nika(id) : chapter(id);
}
function nika(id) { const d = R.S.d, [t, ...L] = D.NIKA[id]; X.snd('horn', .1); ui.dialog('Ника, по рации', t, L.map(([b, v, back]) => [b, () => { d.trust += v; ui.dialog('Ника, по рации', back, [['Конец связи']], NIKA); }]), NIKA); }
export function nikaEnd(k) { ui.dialog('Ника', D.NIKA_END[k][R.S.d.trust > 2 ? 0 : 1], [['Прощай, Ника']], NIKA); }
function chapter(id) {
  const [sub, big, cap, L, hour] = D.CHAPTERS[id], h = C.hall(), o = h && W.buildings.find(b => b.id === h[0]) || X.hero, S = L || [[o.x, o.z, 70, 70, 30, 3], [o.x, o.z, 38, 30, 16, 3]];
  Cine.play([{ t: 7, a: S[0], b: S[1], hour, ash: .15, sub, big, cap }]);
}
/** Причал: дизель греется, на шум идёт весь порт */
let sail = 0;
// ---------- праздник в парке: раз в пять дней, топливо крутит колесо и карусель ----------
const FAIR = { x: 385.5, z: 66, need: { fuel: 6 }, every: 5 }; let boomT = 0;
function salute(dt) {
  for (const q of W.spins) if (q.w && Math.abs(q.x - 390) < 30) q.w.rotation[q.n === 'carousel' ? 'y' : 'z'] += dt * (q.n === 'carousel' ? .9 : .35); if ((boomT -= dt) > 0) return; boomT = .32 + Math.random() * .3; const c = [[.94, .3, .25], [.35, .8, .95], [.94, .75, .3], [.5, .9, .4], [.85, .45, .95]][Math.random() * 5 | 0], x = 390 + (Math.random() - .5) * 34, z = 52 + (Math.random() - .5) * 24, y = 13 + Math.random() * 7;
  for (let i = 0; i < 60; i++) { const a = Math.random() * 6.28, h = Math.acos(Math.random() * 2 - 1), v = 5.5 + Math.random(); X.puff(x, y, z, { life: 1.1 + Math.random() * .5, size: .5, grow: -.25, vx: Math.sin(h) * Math.cos(a) * v, vz: Math.sin(h) * Math.sin(a) * v, vy: Math.cos(h) * v, spread: 0, g: 2.2, a: 1, col: c }); } X.snd('shot', .25);
}
function fair(cand, f) {
  const q = hypot(FAIR.x - f.x, FAIR.z - f.z), S = R.S, wait = (S.d.fair ?? -99) + FAIR.every - S.day; if (q > 4 || S.folk.length < 3) return; if (wait > 0) return cand(q, { t: `Праздник через ${wait} дн.`, x: FAIR.x, z: FAIR.z, do: () => ui.msg('Людям надо успеть соскучиться') });
  cand(q - 1, { t: 'Устроить праздник', x: FAIR.x, z: FAIR.z, do: () => { if (X.foes.some(e => hypot(e.x - FAIR.x, e.z - FAIR.z) < 32)) return ui.msg('Сначала очисти парк от мертвецов', 'bad'); if (!R.haul(FAIR.need)) return ui.msg('Нужно: ' + R.costText(FAIR.need), 'bad');
    S.d.fair = S.day; S.morale = min(100, S.morale + 12); for (const k in S.rel) S.rel[k] = min(100, S.rel[k] + 3); for (const m of S.folk) m.fr = min(100, (m.fr || 0) + 4); R.xp(80);
    Cine.play([{ t: 4.5, a: [381, 57, 13, 60, 12, 2.5], b: [381, 57, 11, 130, 10, 2.5], hour: 21, cap: 'Дизель чихнул, и карусель вздрогнула.', step: salute }, { t: 5.5, a: [392, 60, 40, 28, 4, 10], b: [392, 60, 47, 58, 6, 11], hour: 21.3, cap: 'Впервые за полгода в городе смеялись дети.', step: salute }], () => ui.dialog('Праздник в парке', `Старики спорили, чья очередь на колесо. Дети катались до темноты. ${S.folk[0].n} ${S.folk[0].m === 'hero_f' ? 'сказала' : 'сказал'}: «Вот ради этого и стоило уцелеть».\n\nНастроение и дружба выросли, соседи тоже видели салют. Следующий праздник через ${FAIR.every} дней.`, [['Хороший вечер', () => R.save()]])); X.snd('horn', .6); } });
}
export function near(cand, f) { if (W.FAR) return; fair(cand, f); if (D.QUESTS[R.S.q]?.id !== 'convoy' || sail) return; const p = D.SHIP, q = hypot(p.x - f.x, p.z - f.z); if (q < 4) cand(q - 3, { t: 'Завести дизель', x: p.x, z: p.z, do: () => { if (X.raiding()) return ui.msg('Сначала отбей набег', 'bad'); if (!R.haul(p.need)) return ui.msg('Не хватает припасов: ' + R.costText(p.need), 'bad'); X.snd('crash', .8); { const [x, z] = p.at; for (let i = 0; i < 10; i++) X.puff(x + 4.2, WATER_Y + 4.6, z, { life: 2 + i * .2, size: .5, grow: 2, vy: 1.4, vx: .5, a: .5, col: [.15, .15, .15] }); } X.raid(p.n); sail = 1; } }); }
function ship() {
  const p = D.SHIP; ui.dialog('Последний причал', p.ask, p.go.map(([b, rel, t]) => [b, () => {
    for (const k in rel) R.S.rel[k] = min(100, R.S.rel[k] + rel[k]); R.S.d.ship = R.S.day; away = .01; R.S.morale = min(100, R.S.morale + 15); R.S.d.know += 40; R.xp(300);
    Cine.play([{ t: 4, a: [-407, 369, 22, 10, 12, 2], b: [-410, 369, 26, 30, 14, 2], hour: 19.4, cap: 'Швартовы отданы.', step: moor }, { t: 8, lin: 1, a: [-416, 372, 40, 62, 12, 3], b: [-440, 376, 58, 50, 16, 3], hour: 19.6, cap: 'Гудок прошёл над водой, и ему ответили с берега.', step: moor }], () => { away = 0; ui.dialog('«Надежда» ушла', `${t}\n\nКаждый день с «Полярного» приходят лекарства и запчасти.`, [['В город']], 'polar'); }); X.snd('horn', .8); R.check(); R.save();
  }]), 'p3');
}
/** Появление главаря */
export function bossIn(e) { Cine.play([{ t: 3.2, a: [0, 0, 15, 60, 14, 1.2], b: [0, 0, 7.500, 35, 6, 1.400], at: () => [e.x, e.z], hour: R.S.t, big: e.V.n, low: 1, sub: 'Главарь', cap: e.V.t, start: () => { e.a = 35 * Math.PI / 180; e.A.obj.rotation.y = e.a; e.A.do('ZScream', { full: true }); X.snd('scream', 1); }, step: dt => e.A.update(dt) }], () => X.hero.inv = 1.2); }

// ---------- жители: как живут, что помнят, что любят ----------
const like = f => D.LIKES[[...f.n].reduce((a, c) => a + c.charCodeAt(0), 0) % D.LIKES.length], sex = (f, t) => t.replace(/\{(.*?)\|(.*?)\}/g, (_, m, w) => f.m === 'hero_f' ? w : m);
function closer(f, n) { const was = R.pal(f); f.fr = min(100, (f.fr || 0) + n); if (!was && R.pal(f)) { R.xp(40); R.S.morale = min(100, R.S.morale + 4); ui.msg(`${f.n} теперь твой друг: работает на пятую часть лучше`, 'good'); } }
/** Первая причина для жалобы, по-настоящему верная сейчас; если всё хорошо, случайная добрая фраза дня */
export function mood(f) {
  const S = R.S, T = R.town(), L = D.LIFE, k = S.hungry ? 'food' : S.dry ? 'water' : T.beds < T.pop ? 'beds' : S.d.sick >= 1 ? 'sick' : f.job === 'free' ? 'idle' : T.def < 12 ? 'def' : S.morale < 45 ? 'low' : !T.power ? 'dark' : 'good', A = L[k]; return sex(f, A[(S.day + f.n.length) % A.length]);
}
export function folk(m, lead) {
  const f = m.folk, S = R.S, again = t => ui.dialog(f.n, sex(f, t), [['Понятно', () => folk(m, lead)]], { ...f }); if (f.tk !== S.day) { f.tk = S.day; closer(f, 5); } const fr = f.fr || 0, gift = like(f), n = min(f.st || 0, 2), had = R.avail(gift) > 0;
  ui.dialog(f.n, `${mood(f)}\n\n${D.PROS[f.pro]?.[0] || 'Житель'}, ${fr >= 60 ? 'твой друг' : fr >= 25 ? 'хорошие приятели' : 'пока чужие люди'}`, [lead,
    [(f.st || 0) > 2 ? 'Вспомнить прошлое' : 'Расспросить', () => { if (fr < [0, 25, 50][n]) return again('О таком говорят со своими. Заходи почаще.'); const t = (D.PAST[f.pro] || D.PAST.wood)[(f.st || 0) > 2 ? (f.say = ((f.say || 0) + 1) % 3) : n]; if ((f.st || 0) < 3) { f.st = n + 1; closer(f, 8); } again(t); }],
    [f.gd === S.day ? 'Чем порадовать?' : had ? `Подарить: ${D.ITEMS[gift].n.toLowerCase()}` : 'Чем порадовать?', () => { if (f.gd === S.day) return again('Сегодня уже хватит, а то привыкну.'); if (!had) return again(D.WISH[gift]); R.pay({ [gift]: 1 }); f.gd = S.day; closer(f, 14); X.snd('good'); again(D.THANKS[(f.n.length + S.day) % D.THANKS.length]); }],
    ...(f.n === Friend.NAME && S.d.pal === 2 && stepOf('pal') ? [['Про сестру', () => talk({ ...m, model: f.m, shop: 'pal' }, 1)]] : []), ['Бывай']], { ...f });
}

// ---------- поручения ----------
export const side = k => R.S.d.side[k] ||= { s: 0 }, stepOf = k => D.SIDE[k]?.steps[side(k).s], finished = k => !!D.SIDE[k] && side(k).s >= D.SIDE[k].steps.length;
export const ready = k => { const q = stepOf(k), o = side(k); if (!q || !o.on) return false; return q.need ? R.has(q.need) : q.kill ? R.S.kills - o.from >= q.kill : q.boss ? !!R.S.d.bosses[q.boss] && R.S.d.bosses[q.boss] >= o.day : !!o.been; };
export const goal = k => { const q = stepOf(k), o = side(k); return !q ? '' : q.need ? `Принести: ${R.costText(q.need)}` : q.kill ? `Уложить мертвецов: ${min(q.kill, R.S.kills - o.from)} из ${q.kill}` : q.boss ? `Победить главаря: ${D.BOSSES[q.boss].n}` : `Побывать: ${W.PLACES[q.visit]?.[2] || 'место в Северском крае'}${o.been ? ', сделано' : ''}`; };
export function talk(m, on) {
  const S = R.S, k = m.shop, pal = k === 'pal', [n, phrase] = D.HOSTS[k], q = stepOf(k), o = side(k), who = { m: m.model, look: m.look, hat: m.hat }, shop = pal ? ['Что делать дальше?', () => ui.dialog(n, Friend.tip(), [['Понятно']], who)] : ['Торговать', () => ui.open('shop', k)];
  if (pal && !on && S.d.pal === 1 && (!q || o.s > 0 && !o.on && R.hasBase())) return ui.dialog(n, R.hasBase() ? 'Нога зажила, руки чешутся. Возьмёшь к себе? Я чинить умею всё, что тарахтит.' : 'Заведём свою землю, и я первый жилец. А пока посторожу порог.', [...(R.hasBase() ? [['Живи с нами', () => Friend.join(m)]] : []), ...(q ? [['Что тебя гложет?', () => talk(m, 1)]] : []), shop, ['Бывай']], who);
  if (!q) return ui.dialog(n, `${phrase}\n\n${D.SIDE[k].done}.`, [k === 'air' ? ['Лететь', () => ui.open('fly')] : shop, ...(k === 'air' ? [shop] : []), ['Бывай']], who);
  if (!o.on) return ui.dialog(n, `${o.s ? '' : phrase + '\n\n'}${q.q}`, [['Возьмусь', () => { Object.assign(o, { on: 1, from: R.S.kills, day: R.S.day, been: 0 }); ui.msg(goal(k), 'good'); if (ready(k)) talk(m); }], shop, ['Не сейчас']], who);
  if (!ready(k)) return ui.dialog(n, `${q.q}\n\n${goal(k)}.`, [shop, ['Помню']], who);
  if (q.need) R.pay(q.need); R.give(Object.entries(q.give)); o.s++; o.on = 0; R.xp(60 + o.s * 30); R.S.d.know += 15; const more = stepOf(k); if (!more) R.S.morale = min(100, R.S.morale + 6); X.snd('good'); R.H.sync();
  ui.dialog(n, `${q.ok}\n\nНаграда: ${R.costText(q.give)}.${more ? '' : ` ${D.SIDE[k].done}.`}`, more ? [['Что ещё нужно?', () => talk(m)], ['Мне пора']] : [['Спасибо']], who);
}
/** Утро: помощь друзей приходит на склад */
export function dawn() { const S = R.S, got = {}; if (!R.hasBase()) return; if (S.d.ship) for (const [i, n] of Object.entries(D.SHIP.day)) { got[i] = n; S.stock[i] = (S.stock[i] || 0) + n; } for (const k in S.d.side) if (finished(k)) for (const [i, n] of Object.entries(D.SIDE[k].ally || {})) { got[i] = (got[i] || 0) + n; S.stock[i] = (S.stock[i] || 0) + n; } if (Object.keys(got).length) ui.msg(`Друзья прислали: ${R.costText(got)}`, 'good'); }
/** Отметки «побывать» и «победить» для карты; заодно засчитывает посещение */
export function marks() { const L = [], h = X.hero; if (W.FAR) return L; for (const k in R.S.d.side) { const o = R.S.d.side[k], q = stepOf(k); if (!o.on || !q) continue; if (q.visit) { const p = W.PLACES[q.visit]; if (!o.been) { L.push({ x: p[0], z: p[1], t: D.SIDE[k].n, c: '#ffc233' }); if (hypot(p[0] - h.x, p[1] - h.z) < 24) { o.been = 1; ui.msg(`${D.SIDE[k].n}: место осмотрено, возвращайся`, 'good'); } } } if (q.boss) { const b = D.BOSSES[q.boss]; if (!ready(k)) L.push({ x: b.x, z: b.z, t: b.n, c: '#e0503c' }); } } return L; }
/** Перелёт с лётного поля: 3 топлива */
export function fly(id) { const p = W.PLACES[id], a = W.PLACES.airfield, h = X.hero; if (hypot(h.x - a[0], h.z - a[1]) > 60) return ui.msg('Самолёт ждёт на лётном поле', 'bad'); if (!R.pay({ fuel: 3 })) return ui.msg('Нужно 3 топлива', 'bad'); X.snd('heli', .8); const y = Math.atan2(p[0] - a[0], p[1] - a[1]) * 180 / Math.PI; Cine.play([{ t: 5, lin: 1, a: [a[0], a[1], 90, y + 180, 34, 10], b: [a[0] + (p[0] - a[0]) * .25, a[1] + (p[1] - a[1]) * .25, 90, y + 180, 30, 14], hour: R.S.t, sub: 'Рейс Риты', cap: `Курс: ${p[2]}` }], () => { const q = { x: p[0] + 3, z: p[1] + 6 }; W.collide(q, .4); h.x = q.x; h.z = q.z; W.stream(h.x, h.z, 96, 1); R.time(.5); }); }
