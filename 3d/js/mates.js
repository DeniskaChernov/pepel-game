// Компаньоны: четверо живых, которых можно найти до основания посёлка. У каждого своя беда, помог — и он идёт с тобой
import * as D from './data.js';
import * as R from './game.js';
import * as W from './world.js';
import * as ui from './ui.js';

const { hypot, sin, cos, random } = Math, near = (a, b, r) => hypot(a.x - b.x, a.z - b.z) < r; let X; export function init(ctx) { X = ctx; }
const met = () => R.S.d.met;
/** Кого ещё не нашли: [ключ, описание, место] */
export const left = () => W.FAR || !R.S ? [] : Object.entries(D.MATES).filter(([k]) => !met().includes(k)).map(([k, q]) => [k, q, spot(k)]);
const at = {}; function spot(k) { const [x, z] = D.MATES[k].at; return at[k] ||= X.free(x, z, 5) || { x, z }; }
/** Люди на карте при входе в игру */
export const people = () => left().map(([k, q, p]) => ({ model: q.f ? 'hero_f' : 'hero_m', look: q.look, hat: D.HATS[q.pro], ...p, f: 'free', n: q.n, mt: k, stay: 1, sit: q.sit, a: .8 }));
/** Осада: мертвецы у того, кто сидит взаперти, поднимаются при подходе героя */
let t = 0; export function step(dt) {
  if ((t -= dt) > 0) return; t = .7; for (const [k, q, p] of left()) if (q.siege && !at[k].on && near(p, X.hero, 46)) { at[k].on = 1; for (let i = 0; i < q.siege; i++) { const a = i / q.siege * 6.28 + random(), e = X.spawn(p.x + sin(a) * (4 + random() * 4), p.z + cos(a) * (4 + random() * 4), i % 3 ? 'zombie_m' : 'zombie_f', null, null); e.siege = k; } ui.msg(`Крик совсем рядом: «${q.cry}»`, 'bad'); }
}
export function talk(m) {
  const k = m.mt, q = D.MATES[k], who = { m: m.model, look: m.look, hat: m.hat }, room = R.S.folk.length < R.town().beds;
  if (q.siege && X.foes().some(e => e.siege === k || near(e, m, 13))) return ui.dialog(q.n, q.wait, [['Держись!']], who);
  const go = () => { if (q.need && !R.pay(q.need)) return ui.msg('Нужно: ' + R.costText(q.need), 'bad'); met().push(k); X.dismiss(m); const f = { n: q.n, m: m.model, look: q.look, job: R.S.folk.some(f => f.job === 'mate') ? 'free' : 'mate', pro: q.pro, sec: null, fr: 40, day: R.S.day }; R.xp(60); R.join([f]); ui.dialog(q.n, q.ok, [['Идём']], who); };
  ui.dialog(q.n, q.t + (q.need ? `\n\nНужно: ${R.costText(q.need)}.` : ''), R.mine().length ? room ? [[q.need ? 'Держи. Пойдёшь с нами?' : 'Пойдём с нами', go], ['Позже']] : [['Мест нет, вернусь за тобой'], ['Поставлю палатку']] : [['Сначала найду нам крышу']], who);
}
/** Ближайший из ненайденных: туда ведёт стрелка задания */
export const goal = () => left().map(([, q, p]) => [p.x, p.z, q.n]).sort((a, b) => hypot(a[0] - X.hero.x, a[1] - X.hero.z) - hypot(b[0] - X.hero.x, b[1] - X.hero.z))[0];
