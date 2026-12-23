// Сюжет: главы с заставками, голос Ники в рации, поручения дальних хозяев и их помощь
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as W from './world.js';
import * as ui from './ui.js';
import * as Cine from './cine.js';

const { min, max, hypot } = Math, NIKA = { m: 'hero_f', look: { hair: 'hair_long', hairColor: '#8a8a86', skin: '#c4c8c0', jacket: '#e4e6e2', pants: '#5a6064' }, n: 'Ника' };
export const mute = { on: 0 }; let X, queue = []; export function init(ctx) { X = ctx; }
/** Задание сменилось: done — что выполнено, next — что теперь */
export function turn(done, next) { if (D.NIKA[done]) queue.push(['nika', done]); if (D.CHAPTERS[next]) queue.push(['chapter', next]); }
export function enter() { queue = []; sail = 0; }
/** Раз в кадр: сцена ждёт, пока вокруг спокойно */
export function step() {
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
export function near(cand, f) { if (D.QUESTS[R.S.q]?.id !== 'convoy' || sail) return; const p = D.SHIP, q = hypot(p.x - f.x, p.z - f.z); if (q < 4) cand(q - 3, { t: 'Завести дизель', x: p.x, z: p.z, do: () => { if (X.raiding()) return ui.msg('Сначала отбей набег', 'bad'); if (!R.haul(p.need)) return ui.msg('Не хватает припасов: ' + R.costText(p.need), 'bad'); X.snd('crash', .8); X.raid(p.n); sail = 1; } }); }
function ship() {
  const p = D.SHIP; ui.dialog('Последний причал', p.ask, p.go.map(([b, rel, t]) => [b, () => {
    for (const k in rel) R.S.rel[k] = min(100, R.S.rel[k] + rel[k]); R.S.d.ship = 1; R.S.morale = min(100, R.S.morale + 15); R.S.d.know += 40; R.xp(300);
    Cine.play([{ t: 7, lin: 1, a: [-396, 372, 46, 70, 14, 3], b: [-410, 376, 70, 40, 20, 5], hour: 20.2, cap: 'Гудок прошёл над водой, и ему ответили с берега.' }], () => ui.dialog('«Надежда» ушла', `${t}\n\nКаждый день с «Полярного» приходят лекарства и запчасти.`, [['В город']], 'polar')); X.snd('horn', .8); R.check(); R.save();
  }]), 'p3');
}
/** Появление главаря */
export function bossIn(e) { Cine.play([{ t: 3.2, a: [0, 0, 15, 60, 14, 1.2], b: [0, 0, 7.500, 35, 6, 1.400], at: () => [e.x, e.z], hour: R.S.t, big: e.V.n, low: 1, sub: 'Главарь', cap: e.V.t, start: () => { e.a = 35 * Math.PI / 180; e.A.obj.rotation.y = e.a; e.A.do('ZScream', { full: true }); X.snd('scream', 1); }, step: dt => e.A.update(dt) }], () => X.hero.inv = 1.2); }

// ---------- поручения ----------
export const side = k => R.S.d.side[k] ||= { s: 0 }, stepOf = k => D.SIDE[k]?.steps[side(k).s], finished = k => !!D.SIDE[k] && side(k).s >= D.SIDE[k].steps.length;
export const ready = k => { const q = stepOf(k), o = side(k); if (!q || !o.on) return false; return q.need ? R.has(q.need) : q.kill ? R.S.kills - o.from >= q.kill : q.boss ? !!R.S.d.bosses[q.boss] && R.S.d.bosses[q.boss] >= o.day : !!o.been; };
export const goal = k => { const q = stepOf(k), o = side(k); return !q ? '' : q.need ? `Принести: ${R.costText(q.need)}` : q.kill ? `Уложить мертвецов: ${min(q.kill, R.S.kills - o.from)} из ${q.kill}` : q.boss ? `Победить главаря: ${D.BOSSES[q.boss].n}` : `Побывать: ${W.PLACES[q.visit][2]}${o.been ? ', сделано' : ''}`; };
export function talk(m) {
  const k = m.shop, [n, phrase] = D.HOSTS[k], q = stepOf(k), o = side(k), who = { m: m.model, look: m.look, hat: m.hat }, shop = ['Торговать', () => ui.open('shop', k)];
  if (!q) return ui.dialog(n, `${phrase}\n\n${D.SIDE[k].done}.`, [k === 'air' ? ['Лететь', () => ui.open('fly')] : shop, ...(k === 'air' ? [shop] : []), ['Бывай']], who);
  if (!o.on) return ui.dialog(n, `${o.s ? '' : phrase + '\n\n'}${q.q}`, [['Возьмусь', () => { Object.assign(o, { on: 1, from: R.S.kills, day: R.S.day, been: 0 }); ui.msg(goal(k), 'good'); if (ready(k)) talk(m); }], shop, ['Не сейчас']], who);
  if (!ready(k)) return ui.dialog(n, `${q.q}\n\n${goal(k)}.`, [shop, ['Помню']], who);
  if (q.need) R.pay(q.need); R.give(Object.entries(q.give)); o.s++; o.on = 0; R.xp(60 + o.s * 30); R.S.d.know += 15; const more = stepOf(k); if (!more) R.S.morale = min(100, R.S.morale + 6); X.snd('good'); R.H.sync();
  ui.dialog(n, `${q.ok}\n\nНаграда: ${R.costText(q.give)}.${more ? '' : ` ${D.SIDE[k].done}.`}`, more ? [['Что ещё нужно?', () => talk(m)], ['Мне пора']] : [['Спасибо']], who);
}
/** Утро: помощь друзей приходит на склад */
export function dawn() { const S = R.S, got = {}; if (!R.hasBase()) return; if (S.d.ship) for (const [i, n] of Object.entries(D.SHIP.day)) { got[i] = n; S.stock[i] = (S.stock[i] || 0) + n; } for (const k in S.d.side) if (finished(k)) for (const [i, n] of Object.entries(D.SIDE[k].ally || {})) { got[i] = (got[i] || 0) + n; S.stock[i] = (S.stock[i] || 0) + n; } if (Object.keys(got).length) ui.msg(`Друзья прислали: ${R.costText(got)}`, 'good'); }
/** Отметки «побывать» и «победить» для карты; заодно засчитывает посещение */
export function marks() { const L = [], h = X.hero; for (const k in R.S.d.side) { const o = R.S.d.side[k], q = stepOf(k); if (!o.on || !q) continue; if (q.visit) { const p = W.PLACES[q.visit]; if (!o.been) { L.push({ x: p[0], z: p[1], t: D.SIDE[k].n, c: '#e3a54d' }); if (hypot(p[0] - h.x, p[1] - h.z) < 24) { o.been = 1; ui.msg(`${D.SIDE[k].n}: место осмотрено, возвращайся`, 'good'); } } } if (q.boss) { const b = D.BOSSES[q.boss]; if (!ready(k)) L.push({ x: b.x, z: b.z, t: b.n, c: '#e0503c' }); } } return L; }
/** Перелёт с лётного поля: 3 топлива */
export function fly(id) { const p = W.PLACES[id], a = W.PLACES.airfield, h = X.hero; if (hypot(h.x - a[0], h.z - a[1]) > 60) return ui.msg('Самолёт ждёт на лётном поле', 'bad'); if (!R.pay({ fuel: 3 })) return ui.msg('Нужно 3 топлива', 'bad'); X.snd('heli', .8); const y = Math.atan2(p[0] - a[0], p[1] - a[1]) * 180 / Math.PI; Cine.play([{ t: 5, lin: 1, a: [a[0], a[1], 90, y + 180, 34, 10], b: [a[0] + (p[0] - a[0]) * .25, a[1] + (p[1] - a[1]) * .25, 90, y + 180, 30, 14], hour: R.S.t, sub: 'Рейс Риты', cap: `Курс: ${p[2]}` }], () => { const q = { x: p[0] + 3, z: p[1] + 6 }; W.collide(q, .4); h.x = q.x; h.z = q.z; W.stream(h.x, h.z, 96, 1); R.time(.5); }); }
