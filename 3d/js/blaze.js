// Пожар: дом теряет прочность, греет соседей по ветру, жители носят вёдра, герой помогает. Состояние — S.d.blaze [{id, h жар 0..1, s, mine}]
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as ui from './ui.js';
import { wind } from './deep.js';
import { placed } from './place.js';
import * as Trade from './trade.js';

const { hypot, sin, cos, max, min, round, random, PI } = Math, pick = a => a[random() * a.length | 0], dist = (a, b) => hypot(a.x - b.x, a.z - b.z), clock = () => R.S.day * 24 + R.S.t;
let X, d = [], t = 0, was = 0, bell = 0; export const init = ctx => { X = ctx; };
const CRY = ['Пожар! Вёдра, вёдра!', 'Горим, мать вашу!', 'Кто опять жарил грибы?!', 'Воду! Не самогон, воду!'], DONE = ['Потушили. Шашлыка не вышло', 'Всё. Руки дрожат, брови сгорели', 'Чур, я больше не дежурю'];
export const on = () => d.length, at = id => d.find(f => f.id === id), marks = () => d.map(f => X.building(f.id)).filter(Boolean).map(b => ({ x: b.x, z: b.z, c: '#ff7a2e' }));
export function enter() { d = R.S.d.blaze ||= []; was = clock(); bell = 0; }
const stony = b => /brick|town|police|hall|clinic|factory|barracks|bank|school/.test(b.type), posts = b => placed.some(o => o.p.id === 'firepost' && dist(o, b) < 45);
const say = (m, L) => X.float(m.x, X.floorY(m.x, m.z) + 2.4, m.z, pick(L), '#ffd0a0', 2.4);
/** Поджечь дом. why — от чего */
export function start(id, why = '') {
  const b = X.building(id), s = R.S.b[id]; if (!b || s?.o !== 'me' || s.c < 12 || at(id) || d.length > 4) return false; d.push({ id, h: .22, s: 0 }); Trade.fired();
  ui.msg(`Горит ${b.name}! ${why || 'Нужна вода'}`, 'bad'); X.snd('siren'); R.H.sync(); return true;
}
/** Случайный пожар: печка, проводка, чья-то дурость. Пост рядом с домом чаще всего успевает раньше огня */
export function event() {
  const T = R.town(), L = R.mine().map(s => X.building(s[0])).filter(b => b && R.S.b[b.id].c > 30 && !(posts(b) && random() < .6)); if (!L.length) return false;
  return start(pick(L).id, T.net.load > T.net.cap && !T.net.grid ? 'Проводка не выдержала' : W.ice.on ? 'Печка осталась без присмотра' : pick(['Кто-то сушил носки над свечкой', 'Кто-то коптил рыбу в спальне', 'Окурок. Опять окурок']));
}
/** Насколько часто: перегруз сети и зима добавляют, посты убавляют */
export const weight = () => { const n = R.power(), p = R.num('firepost'); return Trade.calm() * (.7 + (n.load > n.cap && !n.grid ? .9 : 0) + (W.ice.on ? .4 : 0)) / (1 + p); };
function out(f, by) {
  d.splice(d.indexOf(f), 1); const b = X.building(f.id), S = R.S; if (by) { S.morale = min(100, S.morale + 4); R.xp(f.mine ? 60 : 15); ui.msg(f.mine ? 'Пожар потушен. Люди смотрят на тебя как на человека' : 'Жители потушили пожар сами', 'good'); X.snd('good'); const m = X.men.find(m => m.run?.douse === f); if (m) say(m, DONE); }
  if (b) for (let i = 0; i < 26; i++) X.puff(b.x + (random() - .5) * b.m.w, b.y + b.m.h * random(), b.z + (random() - .5) * b.m.d, { life: 2.6, size: .7, grow: 2.2, vy: 1.6, a: .3, col: [.8, .8, .8] }); R.H.sync();
}
function fall(f) { const S = R.S, s = S.b[f.id], b = X.building(f.id); d.splice(d.indexOf(f), 1); s.c = 8; if (s.l > 1) s.l--; if (s.l < 3) delete s.sp; S.morale = max(0, S.morale - 7); Trade.burned(f.id); C.log(`Выгорело: ${b.name.toLowerCase()}`); ui.msg(`${b.name}: крыша рухнула в огонь. Уровень ${s.l}`, 'bad'); X.snd('crash'); R.H.sync(); }
/** Плеснуть водой: k — сколько жара сбито */
function splash(f, k, x, z) { f.h -= k; const b = X.building(f.id), a = Math.atan2(b.x - x, b.z - z), y = X.floorY(x, z) + 1.3; for (let i = 0; i < 16; i++) X.puff(x, y, z, { life: .7, size: .12 + random() * .1, vx: sin(a) * 5, vz: cos(a) * 5, vy: 2.6, spread: 2, g: 7, a: .75, col: [.62, .78, .86] }); X.snd('swing'); if (f.h <= 0 && at(f.id)) out(f, 1); }
const crew = () => R.S.folk.filter(p => !/away|mate/.test(p.job)).length;
/** Сон, вылазка или другой край: решаем исход разом */
function settle(f) { const s = R.S.b[f.id], w = R.S.stock.water || 0; if (crew() > 2 && w >= 6) { R.S.stock.water -= 6; s.c = max(10, s.c - 15); out(f, 1); } else { s.c -= 40; s.c < 9 ? fall(f) : out(f); } }
export function step(dt) {
  if (!d.length) { was = clock(); return; } const S = R.S, now = clock(), skip = now - was > 1; was = now; bell = max(0, bell - dt); const wd = wind(), wet = W.ice.on ? 0 : X.wet(), h = X.hero, e = X.eye();
  for (const f of [...d]) {
    const b = X.building(f.id), s = S.b[f.id]; if (!b || s.o !== 'me') { d.splice(d.indexOf(f), 1); continue; } if (skip) { settle(f); continue; }
    const seen = dist(b, h) < 70; let g = .014 * (stony(b) ? .6 : 1) * (1 + wd.v * .5) - wet * .022 - (W.piped.some(p => dist(p, b) < b.R + 3) ? .016 : 0); if (!seen && (S.stock.water || 0) > 1) { const n = min(5, crew()); g -= n * .0055; S.stock.water -= n * .04 * dt; }
    f.h = min(1, f.h + g * dt); s.c -= f.h * .55 * dt; b.cond = s.c; if (f.h <= 0) { out(f, 1); continue; } if (s.c < 7) { fall(f); continue; }
    if ((f.s += dt) > 5) { f.s = 0; b.refresh?.(); if (f.h > .45) for (const q of R.mine().map(q => X.building(q[0]))) { if (!q || q === b || at(q.id)) continue; const gap = max(0, dist(b, q) - b.R - q.R); if (gap > 15) continue; const to = ((q.x - b.x) * wd.x + (q.z - b.z) * wd.z) / max(1, dist(b, q)); if (random() < .3 * f.h * (1 - gap / 15) * (1 + to) * (stony(q) ? .4 : 1) * (posts(q) ? .4 : 1) * (1 - wet * .8)) { start(q.id, 'Огонь перекинулся от соседей'); break; } } }
    if (W.buildingAt(h.x, h.z) === b && !h.car && f.h > .35 && (f.b = (f.b || 0) + dt) > .8) { f.b = 0; X.hurt(5); }
    if (dist(b, e) > 75) continue; const H = b.m.h + (b.extra || 0) * (b.sh || 0); f.p = (f.p || 0) + dt * (24 + f.h * 60);
    for (; f.p > 1; f.p--) { const wall = random() < .5, a = random() < .5, q = b.toWorld(wall && a ? (random() < .5 ? 1 : -1) * (b.m.w / 2 + .1) : (random() - .5) * b.m.w, wall && !a ? (random() < .5 ? 1 : -1) * (b.m.d / 2 + .1) : (random() - .5) * b.m.d, {}), y = b.y + H * (wall ? .3 + random() * .5 : .92 + random() * .2); X.puff(q.x, y, q.z, { life: .7 + random() * .5, size: 1 + f.h * 2.2 * random(), grow: -.8, vy: 1.6 + f.h * 1.6, vx: wd.x * 1.3, vz: wd.z * 1.3, spread: .5, a: .85, col: [1, .36 + random() * .3, .08] }); }
    if (random() < dt * (4 + f.h * 9)) X.puff(b.x + (random() - .5) * b.m.w * .6, b.y + H + .6, b.z + (random() - .5) * b.m.d * .6, { life: 4.5, size: 1.2 + f.h, grow: 2.2, vy: 2.4, vx: wd.x * 2.2, vz: wd.z * 2.2, a: .3, col: [.09, .085, .08] });
    if (random() < dt * 14 * f.h) X.puff(b.x + (random() - .5) * b.m.w, b.y + H, b.z + (random() - .5) * b.m.d, { life: 2.2, size: .07, vy: 3.4, vx: wd.x * 3, vz: wd.z * 3, spread: 2.4, a: 1, col: [1, .62, .15] });
  }
  if ((t -= dt) < 0) { t = .8; call(); }
}
/** Кто свободен — за вёдра. Рында у поста поднимает вдвое больше людей */
function call() {
  for (const f of d) { const b = X.building(f.id); if (!b) continue; let n = X.men.filter(m => m.run?.douse === f).length; const lim = bell > 0 ? 7 : posts(b) ? 5 : 3; for (const m of X.men) { if (n >= lim) break; if (!m.folk || m.mate || m.gun || m.hid || m.run) continue; if (m.asleep) { if (dist(m.bed, b) > 70) continue; m.asleep = 0; m.phase = 'up'; m.x = m.bed.x; m.z = m.bed.z; m.cx = undefined; } else if (dist(m, b) > 70) continue; m.trip = null; m.run = { douse: f, i: n++, t: 90, ...source(b) }; if (random() < .5) say(m, CRY); } }
}
/** Где набрать: колодец, фонтан, пост или склад поближе к огню */
function source(b) { const o = placed.filter(o => /^(well|fountain|firepost|pumptower|storage)$/.test(o.p.id) && dist(o, b) < 80).sort((p, q) => dist(p, b) - dist(q, b))[0]; return o ? { x: o.x, z: o.z, near: (o.half || .6) + 1.2 } : { x: b.x + b.R + 9, z: b.z + 4, near: 1.2 }; }
/** Шаг ведроноса. false — дело кончилось */
export function carry(m, q, dt) {
  const f = q.douse, b = X.building(f.id), quit = () => { m.run = null; m.phase = 'up'; m.A.hold(null); return false; }; if (!d.includes(f) || !b) return quit(); if (q.w > 0) { q.w -= dt; m.A.move('Idle', 1, .2); return true; }
  if (hypot(q.x - m.x, q.z - m.z) > q.near) { X.walk(m, q.x, q.z, q.full ? 3.2 : 4, dt, 'me'); m.A.move('Run', (q.full ? 3.2 : 4) / 3.4); return true; }
  if (!q.full) { const st = R.S.stock; if ((st.water || 0) < 1) { say(m, ['Воды нет! Совсем!', 'Колодец сухой, как юмор старосты']); return quit(); } st.water--; q.full = 1; q.w = .5; m.A.hold('bucket'); const a = q.i * 1.1 + b.a, w = b.toWorld(sin(a) * (b.m.w / 2 + 2), cos(a) * (b.m.d / 2 + 2), {}); Object.assign(q, { x: w.x, z: w.z, near: 1.3 }); return true; }
  m.a = Math.atan2(b.x - m.x, b.z - m.z); m.A.do('Throw'); q.full = 0; q.w = .8; Object.assign(q, source(b)); splash(f, .05, m.x, m.z); return true;
}
export function near(cand, p) {
  if (!d.length) return; const h = X.hero; for (const f of d) { const b = X.building(f.id); if (b && dist(b, h) < b.R + 3.5) cand(.1, { t: `Тушить (вода ${R.avail('water')})`, x: h.x, z: h.z, do: () => { if (!R.pay({ water: 1 })) return ui.msg('Воды нет. Можно плюнуть, но не поможет', 'bad'); f.mine = 1; X.busy(.7, 'Throw', b.x, b.z); X.after(.35, () => at(f.id) && splash(f, .15, h.x, h.z)); } }); }
  if (bell <= 0) for (const o of placed) if (o.p.id === 'firepost' && dist(o, p) < 2.4) cand(.3, { t: 'Ударить в рынду', x: o.x, z: o.z, do: () => { bell = 45; X.busy(.6, 'Swing', o.x, o.z); X.snd('tram'); ui.msg('Бам-бам-бам! Все с вёдрами наружу', 'good'); call(); } });
}
export const lights = L => { for (const f of d) { const b = X.building(f.id); if (b) L.push({ x: b.x + b.R * .5, y: b.y + b.m.h * .8 + 1, z: b.z + b.R * .5, power: 60 + 130 * f.h, range: 22, color: '#ff9a4a', always: 1, flick: 1, prio: 5e3 }); } };
