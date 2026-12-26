// Большая политика: двадцать шесть держав планеты. Сами воюют, мирятся и меняют границы; с тобой торгуют, дружат, сговариваются и ссорятся. Без графики. Состояние S.d.earth, экран в earth.js
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as ui from './ui.js';
import * as States from './states.js';
import { PROV, NEAR } from './earthmap.js';

const { min, max, round, floor, random, abs, sqrt, acos, sin, cos, PI } = Math, pick = L => L[random() * L.length | 0], clamp = (v, a, b) => max(a, min(b, v)), low = s => s[0].toLowerCase() + s.slice(1), cap = s => s[0].toUpperCase() + s.slice(1);
export const KEYS = Object.keys(D.WORLD), n = k => k === 'me' ? R.S.d.name : D.WORLD[k]?.n || 'никто';
const rad = PI / 180, V = PROV.map(([lo, la]) => [cos(la * rad) * cos(lo * rad), sin(la * rad), cos(la * rad) * sin(lo * rad)]);
/** Угол между областями в радианах: полмира — чуть больше трёх */
export const dist = (i, j) => acos(clamp(V[i][0] * V[j][0] + V[i][1] * V[j][1] + V[i][2] * V[j][2], -1, 1));
export const CAP = Object.fromEntries(KEYS.map(k => [k, PROV.findIndex(p => p[2] === k && p[3])])), LINK = PROV.map((_, i) => NEAR.filter(q => q[0] === i + 1 || q[1] === i + 1).map(q => (q[0] === i + 1 ? q[1] : q[0]) - 1));
/** Твоя область на планете: уральская, но не столичная */
export const HOME = PROV.map((p, i) => [i, p]).filter(q => q[1][2] === 'ural' && !q[1][3]).sort((a, b) => dist(a[0], CAP.ural) - dist(b[0], CAP.ural))[0][0];
/** Державы от ближней к дальней: в таком порядке их и слышно */
export const ORDER = [...KEYS].sort((a, b) => dist(CAP[a], HOME) - dist(CAP[b], HOME));
let d = null; const day = () => R.S.day, say = (t, k) => ui.msg(t, k), later = (t, f) => R.H.later ? R.H.later(t, f) : f(), key = (a, b) => a < b ? a + '|' + b : b + '|' + a, take = c => R.haul(c) || (say(`Не хватает: ${R.costText(c)}`, 'bad'), false);
export const fresh = () => ({ o: {}, rel: {}, pw: {}, war: {}, truce: {}, emb: {}, trade: {}, pact: {}, ally: [], inf: {}, cb: {}, spy: [], score: {}, plot: [], road: {}, gov: {}, price: {}, ae: 0, log: [], last: {}, ev: 0, st: 0 });
export function enter() { d = R.S.d.earth = { ...fresh(), ...R.S.d.earth }; for (const k of KEYS) { d.rel[k] ??= round(12 - D.WORLD[k].agg * 40 + (k === 'silk' || k === 'maple' ? 10 : 0)); d.pw[k] ??= 9 + D.WORLD[k].eco * 7 + sqrt(PROV.filter(p => p[2] === k).length) * 4; d.price[k] ??= 1; } }
export const st = () => d;
// ---------- кто где ----------
export const own = i => d.o[i] ?? PROV[i][2], provs = k => PROV.reduce((L, _, i) => (own(i) === k && L.push(i), L), []), alive = k => PROV.some((_, i) => own(i) === k);
const give = (i, k) => { if (PROV[i][2] === k) delete d.o[i]; else d.o[i] = k; delete d.road[i]; if (d.gov[i]) { const f = R.S.folk.find(f => f.n === d.gov[i] && f.wgov === i); if (f) { delete f.wgov; f.job = 'free'; } delete d.gov[i]; } };
export const near = k => [...new Set(provs(k).flatMap(i => LINK[i]).map(own))].filter(q => q !== k), atWar = (a, b) => d.war[key(a, b)] !== undefined, foes = k => Object.keys(d.war).filter(q => q.split('|').includes(k)).map(q => q.split('|').find(x => x !== k));
/** Планета открывается вместе с посёлком: ступень, мачта связи и уровень героя */
export const reach = () => { const S = R.S; if (!S?.d.town) return 0; return min(KEYS.length, [0, 3, 7, 14, 22][C.rank().i] + (R.num('mast') ? 2 : 0) + (C.tech('radio') ? 2 : 0) + floor(S.lvl / 6)); };
export const known = k => ORDER.indexOf(k) < reach() || k === 'ural' && reach() > 0;
export const might = () => States.might() + provs('me').length * 2;
const mine = () => { const L = provs('me'); return L.length ? L : [HOME]; };
/** Насколько армия доходит до чужой столицы: через полмира добирается треть */
export const carry = k => { const q = min(...mine().map(i => dist(i, CAP[k]))); return clamp(1 - q * .34 + (R.num('mast') ? .08 : 0) + d.ally.filter(a => near(a).includes(k)).length * .12, .25, 1); };
export const bump = (k, v) => { d.rel[k] = clamp((d.rel[k] || 0) + v, -100, 100); };
export const log = (t, k = '', id = '') => { d.log.unshift([day(), t, k, id]); d.log.length = min(d.log.length, 60); };
/** Дурная слава: чем больше чужого взял, тем меньше тебе верят */
const shame = v => { d.ae = clamp(d.ae + v, 0, 100); if (v > 0) for (const k of KEYS) bump(k, -v * (d.ally.includes(k) ? .1 : .25)); };

// ---------- власть на расстоянии ----------
/** Порядок в области: падает с расстоянием, растёт от дорог и наместника */
export const hold = i => i === HOME ? 1 : clamp(1 - dist(i, HOME) * .36 + (d.road[i] || 0) * .13 + (d.gov[i] ? .28 : 0) + (C.rank().i > 3 ? .06 : 0), .08, 1);
export const tax = i => { const k = hold(i), c = PROV[i][3]; return { tokens: round((c ? 7 : 4) * k), can: round((c ? 4 : 3) * k), metal: k > .5 ? 1 : 0 }; }, ROADC = { stone: 24, metal: 6, tokens: 15 };
export function pave(i) { i = +i; if (own(i) !== 'me' || (d.road[i] || 0) > 2 || !take(ROADC)) return; d.road[i] = (d.road[i] || 0) + 1; say(`Дорога построена, порядок ${round(hold(i) * 100)}%`, 'good'); }
const spare = () => R.S.folk.find(f => f.job === 'free' && !f.post && !f.el && !f.amb) || R.S.folk.find(f => !f.post && !f.el && !f.amb && !f.march && !/away|mate|guard/.test(f.job));
export function rule(i) { i = +i; if (own(i) !== 'me') return; if (d.gov[i]) { const f = R.S.folk.find(f => f.wgov === i); if (f) { delete f.wgov; f.job = 'free'; } delete d.gov[i]; R.H.sync(); return say('Наместник едет домой с чемоданом'); } const f = spare(); if (!f) return say('Некого послать', 'bad'); f.job = 'away'; f.wgov = i; d.gov[i] = f.n; R.H.sync(); say(`${f.n} едет наместником. Порядок ${round(hold(i) * 100)}%`, 'good'); }

// ---------- отношения с тобой ----------
export const slots = () => max(1, C.rank().i) + (R.val('station') > 0) + (R.num('market') > 0), deals = () => Object.keys(d.trade), COST = { emb: 30, inf: 25, cb: 35, help: { can: 15 } };
const T0 = () => !R.S.d.town ? 'Сначала оснуй посёлок' : '', war = k => atWar('me', k), truce = k => (d.truce[k] || 0) > day();
/** Почему нельзя; пусто — можно */
export function why(a, k) {
  const r = d.rel[k], rk = C.rank().i, w = war(k), t = T0() || (!known(k) ? 'Их ещё не слышно' : ''); if (t) return t;
  return { emb: w ? 'Идёт война' : r < -40 ? 'Посла не пустят на порог' : !d.emb[k] && !spare() ? 'Нет свободных людей' : '', trade: w ? 'Идёт война' : d.trade[k] ? '' : r < 5 ? 'Нужны отношения от 5' : deals().length >= slots() ? `Путей ${slots()}: нужна станция, рынок или новая ступень` : '', help: '', inf: w ? 'Идёт война' : !d.emb[k] ? 'Сначала посольство' : (d.inf[k] || 0) >= 100 ? 'Они и так смотрят тебе в рот' : '',
    pact: w ? 'Идёт война' : d.pact[k] > day() ? `Действует ещё ${d.pact[k] - day()} дн.` : r < 0 ? 'Нужны отношения от 0' : '', ally: w ? 'Идёт война' : d.ally.includes(k) ? '' : rk < 2 ? 'Нужна ступень «Городок»' : r < 55 ? 'Нужны отношения от 55' : d.ally.length > 2 ? 'Больше трёх союзников не прокормить' : d.ae > 50 ? 'Дурная слава: тебя боятся в союзниках' : '',
    plot: w ? 'Идёт война' : r < 25 ? 'Нужны отношения от 25' : d.plot.length ? 'Один заговор уже зреет' : !targets(k).length ? 'Им не с кем воевать' : '', unite: rk < 4 ? 'Нужна ступень «Государство»' : r < 80 ? 'Нужны отношения от 80' : (d.inf[k] || 0) < 100 ? `Влияние ${round(d.inf[k] || 0)} из 100` : d.pw[k] > might() * 1.4 ? 'Они сильнее: под такую руку не идут' : '',
    cb: w ? 'Идёт война' : (d.cb[k] || 0) > day() ? 'Повод уже есть' : d.spy.length ? 'Агент уже в пути' : !spare() ? 'Нет свободных людей' : '', war: w ? 'Уже воюете' : rk < 3 ? 'Нужна ступень «Город»' : truce(k) ? `Перемирие ещё ${d.truce[k] - day()} дн.` : d.ally.includes(k) ? 'Сначала разорви союз' : d.pact[k] > day() ? 'Договор о ненападении' : '' }[a] || '';
}
export const targets = k => near(k).concat(foes(k)).filter((q, i, L) => q !== 'me' && D.WORLD[q] && L.indexOf(q) === i && !d.ally.includes(q));
export const acts = {
  emb(k) { if (d.emb[k]) { const f = R.S.folk.find(f => f.wamb === k); if (f) { delete f.wamb; f.job = 'free'; } delete d.emb[k]; R.H.sync(); return say('Посол едет домой. Везёт сувениры и сплетни'); } if (why('emb', k)) return say(why('emb', k), 'bad'); if (!take({ tokens: COST.emb })) return; const f = spare(); f.job = 'away'; f.wamb = k; d.emb[k] = f.n; bump(k, 6); R.H.sync(); say(`${f.n}: посол, страна «${n(k)}»`, 'good'); log(`${n('me')} открывает посольство: ${n(k)}`, 'peace', k); },
  trade(k) { if (d.trade[k]) { delete d.trade[k]; bump(k, -6); return say('Торговый договор закрыт'); } if (why('trade', k)) return say(why('trade', k), 'bad'); d.trade[k] = day(); bump(k, 5); R.xp(30); say(`Договор с «${n(k)}»: грузы пойдут с утра`, 'good'); log(`Торговый путь: ${n('me')} и ${n(k)}`, 'peace', k); },
  help(k) { if (!take(COST.help)) return; bump(k, 9); for (const q of foes(k)) if (q !== 'me') bump(q, -4); say(`Еда ушла. Отношения с «${n(k)}» +9`, 'good'); },
  inf(k) { if (why('inf', k) || !take({ tokens: COST.inf })) return; d.inf[k] = min(100, (d.inf[k] || 0) + 14 + C.off('dip') * 4); say(`Влияние в «${n(k)}»: ${round(d.inf[k])} из 100`, 'good'); },
  pact(k) { if (why('pact', k) || !take({ tokens: 20 })) return; d.pact[k] = day() + 16; bump(k, 5); log(`${n('me')} и ${n(k)}: шестнадцать дней не нападают`, 'peace', k); say('Подписали в двух экземплярах и одной салфетке', 'good'); },
  ally(k) { const i = d.ally.indexOf(k); if (i >= 0) { d.ally.splice(i, 1); bump(k, -30); return say('Союз разорван. Гимн вернули'); } if (why('ally', k)) return; d.ally.push(k); R.xp(100); log(`Военный союз: ${n('me')} и ${n(k)}`, 'peace', k); ui.banner(['Военный союз', n(k), 'Их враги звонят тебе по ночам', D.WORLD[k].col]); for (const q of foes(k)) if (q !== 'me') bump(q, -12); },
  cb(k) { if (why('cb', k) || !take({ tokens: COST.cb })) return; const f = spare(); f.job = 'away'; f.spy = 1; d.spy.push({ k, f: f.n, day: day() + 2 }); R.H.sync(); say(`${f.n} едет искать повод. Два дня`, 'good'); },
  plot(k, t, how) { if (why('plot', k) || !targets(k).includes(t)) return; if (!take({ tokens: how === 'pay' ? 45 : 15 })) return; d.plot.push({ k, t, how, day: day() + 2 }); say(`Сговор с «${n(k)}» против «${n(t)}». Начнут через два дня`, 'good'); },
  unite(k) { if (why('unite', k)) return say(why('unite', k), 'bad'); for (const i of provs(k)) give(i, 'me'); for (const q of foes(k)) delete d.war[key(k, q)]; tidy(k); d.ae = max(0, d.ae - 10); R.xp(400); R.S.morale = min(100, R.S.morale + 12); log(`${n(k)} и ${n('me')} теперь одна страна. Без единого выстрела`, 'me', k); ui.banner(['Объединение', n(k), 'Общий флаг, общий стол, общие долги', '#ffc233']); },
  war(k) { if (why('war', k)) return say(why('war', k), 'bad'); start(k); },
  offer(k, what) { peace(k, what); },
};
/** Страны больше нет или она вошла в другую: хвосты договоров долой */
function tidy(k) { for (const q of [d.trade, d.pact, d.inf, d.cb, d.score, d.truce]) delete q[k]; d.ally = d.ally.filter(q => q !== k); if (d.emb[k]) { const f = R.S.folk.find(f => f.wamb === k); if (f) { delete f.wamb; f.job = 'free'; } delete d.emb[k]; } for (const q of Object.keys(d.war)) if (q.split('|').includes(k)) delete d.war[q]; }
export function start(k, quiet) {
  const just = (d.cb[k] || 0) > day(); d.war[key('me', k)] = day(); d.score[k] = 0; delete d.trade[k]; delete d.pact[k]; delete d.cb[k]; if (d.emb[k]) acts.emb(k); bump(k, -60); shame(just || quiet ? 5 : 22); if (!just && !quiet) R.S.morale = max(0, R.S.morale - 6);
  log(`${n('me')} объявляет войну: ${n(k)}. Повод: ${just ? 'найден и заверен печатью' : 'отсутствует'}`, 'war', k); for (const a of d.ally) if (near(a).includes(k) || random() < .5) { d.war[key(a, k)] ??= day(); log(`${n(a)} вступает в войну на твоей стороне`, 'war', a); } ui.banner(['Война', n(k), just ? 'Повод есть, совесть почти чиста' : 'Повода нет, и все это заметили', '#ff5a48']);
}
/** Что можно потребовать при таком счёте */
export const TERMS = { white: { n: 'Разойтись', need: -20, t: 'Всё как было, десять дней тишины' }, gold: { n: 'Выкуп', need: 25, t: 'Жетоны и металл сразу' }, free: { n: 'Отпустить область', need: 45, t: 'Пограничная область уходит соседу. Слава о тебе добрая' }, land: { n: 'Забрать область', need: 60, t: 'Область твоя, дурная слава тоже' } };
export const ransom = k => ({ tokens: 40 + provs(k).length * 7, metal: 4 + provs(k).length });
export const termWhy = (k, w) => (d.score[k] || 0) < TERMS[w].need ? `Нужен счёт от ${TERMS[w].need}` : w === 'land' && C.rank().i < 4 ? 'Нужна ступень «Государство»' : '';
/** Какую область заберём: ближнюю к своим */
const prize = k => provs(k).sort((a, b) => min(...mine().map(i => dist(i, a))) - min(...mine().map(i => dist(i, b))))[0];
export function peace(k, w) {
  if (!war(k) || termWhy(k, w)) return; const s = d.score[k]; delete d.war[key('me', k)]; delete d.score[k]; d.truce[k] = day() + 14; d.rel[k] = -25; if (w === 'gold') R.give(Object.entries(ransom(k))); if (w === 'free') { const i = prize(k), L = near(k).filter(q => q !== 'me' && D.WORLD[q]); give(i, L.length ? pick(L) : k); shame(-14); for (const q of L) bump(q, 12); } if (w === 'land') { const i = prize(k); give(i, 'me'); shame(PROV[i][3] ? 26 : 14); if (!alive(k)) { log(`${n(k)}: страны больше нет`, 'war', k); tidy(k); } }
  if (s > 20) { R.xp(150); R.S.morale = min(100, R.S.morale + 6); } log(`Мир: ${n('me')} и ${n(k)}. ${TERMS[w].n}`, 'peace', k); say(`${TERMS[w].n}. ${TERMS[w].t}`, 'good'); R.H.sync();
}

// ---------- утро планеты ----------
export function dawn(rnd = random) {
  if (!d) return; const S = R.S, big = []; tick(rnd, big); if (!S.d.town) return; d.ae = max(0, d.ae - .8);
  const got = {}; for (const k of deals()) { const W = D.WORLD[k], m = d.price[k]; if (!alive(k) || d.rel[k] < -15) { delete d.trade[k]; say(`«${n(k)}» закрывают торговлю`, 'bad'); continue; } if (Object.entries(W.want).some(([i, v]) => (S.stock[i] || 0) < v)) { bump(k, -2); d.last['t' + k] = 'пусто на складе'; continue; } d.last['t' + k] = ''; for (const [i, v] of Object.entries(W.want)) S.stock[i] -= v; for (const [i, v] of Object.entries(W.give)) { const q = max(1, round(v * m)); S.stock[i] = (S.stock[i] || 0) + q; got[i] = (got[i] || 0) + q; } bump(k, .6); }
  for (const i of provs('me')) { if (i === HOME) continue; for (const [r, v] of Object.entries(tax(i))) if (v) S.stock[r] = (S.stock[r] || 0) + v; if (hold(i) < .32 && rnd() < .09) { const k = PROV[i][2] === 'me' ? 'ural' : PROV[i][2]; give(i, k); log(`Восстание: область ушла обратно, ${n(k)}`, 'lost', k); later(5, () => ui.dialog('Далеко и недовольны', `До области неделя пути, а до твоего закона ещё дальше. Люди подняли старый флаг: ${n(k)}. Наместник и дорога удержали бы их.`, [['Запомню']])); } }
  for (const k in d.emb) { bump(k, .8 + C.off('dip') * .4); d.inf[k] = min(100, (d.inf[k] || 0) + 1.5); } for (const k of KEYS) { if (d.ae > 30 && !d.ally.includes(k)) bump(k, -(d.ae - 30) * .02); if (d.rel[k] < -10 && !war(k)) bump(k, .25); }
  for (const k of [...d.ally]) if (!alive(k) || d.rel[k] < 20) { d.ally = d.ally.filter(q => q !== k); say(`«${n(k)}» выходят из союза`, 'bad'); }
  for (const o of d.spy.filter(o => o.day <= day())) agent(o, rnd); for (const p of d.plot.filter(p => p.day <= day())) conspire(p, rnd); for (const k of foes('me')) front(k, rnd);
  coalition(rnd); if (big.length && reach() && rnd() < .5) say('Планета: ' + pick(big), ''); if (reach() > 1 && day() >= d.ev && day() > 6) { d.ev = day() + 4 + floor(rnd() * 4); later(7, () => event()); }
}
function agent(o, rnd) { d.spy.splice(d.spy.indexOf(o), 1); const f = R.S.folk.find(f => f.spy && f.n === o.f); if (f) { delete f.spy; f.job = 'free'; } if (rnd() < .68 + C.off('scout') * .12) { d.cb[o.k] = day() + 20; say(`${o.f}: повод для войны найден. ${n(o.k)} сами виноваты, по бумагам`, 'good'); } else { bump(o.k, -20); say(`${o.f}: подделку заметили. ${n(o.k)}: отношения −20`, 'bad'); } R.H.sync(); }
function conspire(p, rnd) {
  d.plot.splice(d.plot.indexOf(p), 1); if (!alive(p.k) || !alive(p.t)) return; if (d.rel[p.k] < 10) return say(`«${n(p.k)}» передумали. Задаток тоже не вернут`, 'bad'); d.war[key(p.k, p.t)] ??= day(); log(`${n(p.k)} нападают: ${n(p.t)}. Говорят, с чьей-то подачи`, 'war', p.t); d.pw[p.k] += 5;
  if (p.how === 'join' && !war(p.t)) { bump(p.k, 12); start(p.t, 1); } else if (rnd() < .35) { bump(p.t, -35); later(3, () => ui.dialog('Письмо перехвачено', `${n(p.t)} знают, кто заплатил за эту войну. Отношения −35. ${cap(D.WORLD[p.t].boss)} просит передать: «Мы запомнили почерк».`, [['Упс']])); } else say(`«${n(p.k)}» пошли на «${n(p.t)}». Про тебя никто не знает`, 'good');
}
/** День войны с державой: счёт от −100 до 100, патроны и люди тратятся */
export function front(k, rnd = random) {
  const S = R.S, me = might() * carry(k) + d.ally.filter(a => atWar(a, k)).reduce((a, q) => a + d.pw[q] * .5, 0), he = d.pw[k] * (foes(k).length > 1 ? .7 : 1), v = (me - he) / (me + he + 1) * 22 + (rnd() - .5) * 12; d.score[k] = clamp((d.score[k] || 0) + v, -100, 100); S.stock.ammo9 = max(0, (S.stock.ammo9 || 0) - 6); S.stock.can = max(0, (S.stock.can || 0) - 4); d.pw[k] = max(3, d.pw[k] - max(0, v) * .05); d.last['w' + k] = v > 6 ? 'наступаем' : v < -6 ? 'отступаем' : 'стоим';
  if (v < -4 && rnd() < .3) { S.raid = min(S.raid, day() + 2); say(`«${n(k)}» высадили десант. Набег через два дня`, 'bad'); } if (d.score[k] <= -70) { const c = 40 + min(80, day()); d.score[k] = 0; delete d.war[key('me', k)]; d.truce[k] = day() + 14; S.stock.tokens = max(0, (S.stock.tokens || 0) - c); S.morale = max(0, S.morale - 12); const i = provs('me').filter(i => i !== HOME)[0]; if (i !== undefined) give(i, k); log(`${n('me')} проигрывает войну: ${n(k)}`, 'lost', k); later(4, () => ui.dialog('Проиграли', `${n(k)} диктуют мир. Склад отдал ${c} жетонов${i !== undefined ? ' и область за морем' : ''}. Десять дней все говорят шёпотом.`, [['Запомним']])); }
}
/** Слишком много взял: соседи собираются против тебя */
function coalition(rnd) { if (d.ae < 60 || rnd() > .12) return; const L = KEYS.filter(k => alive(k) && known(k) && !d.ally.includes(k) && !truce(k) && !war(k) && d.rel[k] < 0).sort((a, b) => d.rel[a] - d.rel[b]).slice(0, 3); if (L.length < 2) return; for (const k of L) { d.war[key('me', k)] = day(); d.score[k] = 0; delete d.trade[k]; } d.ae -= 25; log(`Коалиция против тебя: ${L.map(n).join(', ')}`, 'war'); later(5, () => ui.dialog('Коалиция', `${L.map(n).join(', ')} подписали одну бумагу на всех. В ней твоё имя и слово «хватит».`, [['Ну попробуйте']])); }
/** Жизнь держав без тебя */
export function tick(rnd = random, big = []) {
  const rich = {}; for (const k of KEYS) { const L = provs(k), W = D.WORLD[k]; if (!L.length) continue; d.price[k] = clamp(d.price[k] + (rnd() - .5) * .16 + (1 - d.price[k]) * .08 + (foes(k).length ? .03 : 0), .6, 1.7); d.pw[k] = min(8 + W.eco * 10 + L.length * 1.7, d.pw[k] + .25 + sqrt(L.length) * W.eco * .22); rich[k] = L; }
  for (const k of KEYS) {
    const W = D.WORLD[k], L = rich[k]; if (!L || !alive(k)) continue; const F = foes(k).filter(q => q !== 'me');
    for (const q of F) { if (rnd() > .5) continue; const E = provs(k).flatMap(i => LINK[i].filter(j => own(j) === q)); if (!E.length) continue; const j = pick(E), a = d.pw[k] * (.6 + rnd() * .8), b = d.pw[q] * (PROV[j][3] ? 1.5 : 1.05); d.pw[k] *= .96; if (a * a / (a * a + b * b) < rnd()) continue; d.pw[q] *= .92; give(j, k); log(`${n(k)} берут область: ${n(q)}`, 'war', k); if (!alive(q)) { const t = `${n(q)}: последнюю область заняли ${n(k)}`; log(t, 'war', k); big.push(t); d.pw[k] += 3; tidy(q); } }
    if (F.length < 1 && rnd() < W.agg * .05 && L.length < 60) { const N = near(k).filter(q => D.WORLD[q] && !(d.ally.includes(k) && d.ally.includes(q))), q = N.sort((a, b) => d.pw[a] - d.pw[b])[floor(rnd() * min(2, N.length))]; if (q && d.pw[k] > d.pw[q] * .75) { d.war[key(k, q)] = day(); const t = `${n(k)} объявляют войну: ${n(q)}. Причина: ${pick(D.WCAUSE)}`; log(t, 'war', k); big.push(t); if (d.ally.includes(q)) later(6, () => call(q, k)); } }
  }
  for (const [q, t] of Object.entries(d.war)) { const [a, b] = q.split('|'); if (a === 'me' || b === 'me') continue; if (!alive(a) || !alive(b)) { delete d.war[q]; continue; } if (day() - t > 5 && rnd() < .08 + (day() - t) * .006) { delete d.war[q]; log(`${n(a)} и ${n(b)} мирятся`, 'peace', a); } }
  for (const k of KEYS) if (!alive(k) && rnd() < .05) { give(CAP[k], k); d.pw[k] = 10; const t = `Старая столица подняла флаг: ${n(k)} снова на карте`; log(t, 'peace', k); big.push(t); }
}
function call(a, k) { if (!atWar(a, k) || war(k)) return; ui.dialog('Союзник зовёт', `«${n(k)}» напали на «${n(a)}». ${cap(D.WORLD[a].boss)} читает вслух договор, особенно пункт про тебя.`, [['Вступить в войну', () => { bump(a, 20); start(k, 1); }], ['Послать патроны (20)', () => { if ((R.S.stock.ammo9 || 0) < 20) { bump(a, -10); return say('Патронов нет. Неловко', 'bad'); } R.S.stock.ammo9 -= 20; d.pw[a] += 5; bump(a, 8); }], ['Сломалось радио', () => { bump(a, -35); }]]); }

// ---------- телеграммы ----------
const has = (i, v) => (R.S.stock[i] || 0) >= v, pay = (i, v) => { R.S.stock[i] = max(0, (R.S.stock[i] || 0) - v); }, plus = (i, v) => { R.S.stock[i] = (R.S.stock[i] || 0) + v; };
export const EVENTS = {
  hunger: k => [`${n(k)}: неурожай`, `${cap(D.WORLD[k].boss)} просит еды и делает вид, что не просит.`, [['Послать 20 консервов', () => { if (!has('can', 20)) return 'На складе столько нет. Ограничились сочувствием.'; pay('can', 20); bump(k, 18); return 'Дошло всё, кроме двух банок. Капитан клянётся, что это были чайки.'; }], ['Продать втридорога', () => { if (!has('can', 20)) return 'Продавать нечего. Гордость цела.'; pay('can', 20); plus('tokens', 30); bump(k, -6); return 'Тридцать жетонов. Спасибо сказали таким тоном, что лучше бы промолчали.'; }], ['Нам самим мало', () => { bump(k, -5); return 'Поняли. Записали.'; }]]],
  ship: k => ['Корабль без людей', `К берегу прибило судно под флагом «${n(k)}». Команда в трюме и не вполне живая. Груз цел.`, [['Вернуть груз', () => { bump(k, 16); return 'Груз вернули с описью. На том берегу плакали и пересчитывали.'; }], ['Забрать себе', () => { plus('metal', 8); plus('cloth', 10); if (random() < .5) { bump(k, -18); return 'Металл +8, ткань +10. На третий день пришёл запрос с фотографией твоего склада.'; } return 'Металл +8, ткань +10. Никто не спросил.'; }]]],
  spywas: k => ['Чужой турист', `Стража поймала гостя с фотоаппаратом и усами на клею. Документы: «${n(k)}».`, [['Отпустить с сувениром', () => { bump(k, 8); return 'Подарили магнит. Усы оставил на память.'; }], ['Обменять', () => { if (random() < .6) { plus('parts', 5); return 'Обменяли на ящик запчастей. Он обиделся на цену.'; } bump(k, -12); return 'Там сказали, что такого не знают. Он плакал. Остался у нас дворником.'; }], ['Устроить суд', () => { d.cb[k] = day() + 15; bump(k, -15); return 'Дали три года. Заодно появился законный повод для войны.'; }]]],
  dance: k => ['Гастроли', `«${n(k)}» предлагают обмен: их ансамбль едет к нам, наш к ним. Ансамбля у нас нет.`, [['Собрать за ночь (10 жет.)', () => { pay('tokens', 10); bump(k, 14); R.S.morale = min(100, R.S.morale + 6); return 'Играли на вёдрах. Газеты пишут «смело». Мораль +6.'; }], ['Отказаться', () => { bump(k, -3); return 'Их ансамбль всё равно приехал. Едят.'; }]]],
  virus: k => ['Срочно из лаборатории', `«${n(k)}» вывели сыворотку, от которой мертвецы чихают. Просят испытать у нас.`, [['Согласиться', () => { bump(k, 12); if (random() < .5) { R.S.raid = max(R.S.raid, day() + 5); return 'Мертвецы пять дней чихали и врезались в деревья. Набег отложен.'; } R.S.morale = max(0, R.S.morale - 5); return 'Зачихали мы. Мертвецы сказали «будь здоров».'; }], ['Нет', () => { bump(k, -4); return 'Испытали на себе. Связь пока не восстановлена.'; }]]],
  border: k => { const t = pick(near(k).filter(q => D.WORLD[q])); return t && ['Рассуди нас', `«${n(k)}» и «${n(t)}» спорят, чей вулкан. Обе стороны выбрали судьёй тебя: ты далеко и ни разу его не видел.`, [[`Вулкан у «${n(k)}»`, () => { bump(k, 15); bump(t, -15); return 'Одни празднуют на краю кратера. Другие ждут извержения.'; }], [`Вулкан у «${n(t)}»`, () => { bump(t, 15); bump(k, -15); return 'Решение приняли. Чай с послом больше не пьём.'; }], ['Вулкан ничей', () => { bump(k, 5); bump(t, 5); return 'Мудро. Вулкан, кажется, тоже согласен.'; }]]]; },
  gift: k => ['Посылка', `От «${n(k)}» пришёл ящик. Внутри тикает.`, [['Открыть', () => { if (d.rel[k] < -20 && random() < .6) { R.S.morale = max(0, R.S.morale - 8); return 'Взорвалась краска. Посёлок синий, сторож особенно.'; } plus('tokens', 15); bump(k, 6); return 'Часы с кукушкой и пятнадцать жетонов. Кукушка ругается.'; }], ['Утопить', () => { bump(k, -8); return 'На дне ещё сутки играла музыка.'; }]]],
  exile: k => ['Беглый министр', `${cap(D.WORLD[k].k)} прогнала министра. Он стоит у ворот «${n('me')}» в халате и предлагает государственные тайны за суп.`, [['Суп и допрос', () => { pay('can', 2); R.S.d.know += 14; bump(k, -8); return 'Знания +14. Половина тайн про то, кто с кем спит.'; }], ['Вернуть министра', () => { bump(k, 12); return 'Вернули. Халат оставил.'; }], ['Назначить поваром', () => { const f = R.newcomers(1)[0]; R.join([f]); bump(k, -4); return `${f.n}, бывший министр. Суп варит плохо, зато с видом на перспективу.`; }]]],
};
export function event(q, k) {
  const L = KEYS.filter(x => known(x) && alive(x) && !war(x)); k ||= pick(L); q ||= pick(Object.keys(EVENTS).filter(x => x !== d.last.ev)); if (!k) return; const e = EVENTS[q](k); if (!e) return; d.last.ev = q; ui.dialog(e[0], e[1], e[2].map(([b, f]) => [b, () => { const t = f(); R.H.sync(); if (t) ui.dialog(e[0], t); }]));
}
/** Самопроверка чисел и связей */
export const check = () => KEYS.every(k => CAP[k] >= 0 && Object.keys({ ...D.WORLD[k].want, ...D.WORLD[k].give }).every(i => D.ITEMS[i])) && PROV.every(p => D.WORLD[p[2]]) && LINK.every(L => L.length);
