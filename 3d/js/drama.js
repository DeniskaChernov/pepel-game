// Драма: чужой среди своих, проверка у ворот, потроха, режиссёр напряжения, последняя ночь, срывы, культ, пёс, прохожие.
// Состояние в S.d.dr. Связи: main.js зовёт step, near и gate, рассвет зовёт dawn, ui.js берёт acts, layout.js берёт advice
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as ui from './ui.js';
import * as Beast from './beast.js';
import * as Daily from './daily.js';

const { hypot, sin, cos, min, max, floor, random } = Math, pick = L => L[random() * L.length | 0], dist = (a, b) => hypot(a.x - b.x, a.z - b.z), clamp = (v, a, b) => max(a, min(b, v));
let X, d; export const init = ctx => { X = ctx; };
const fresh = () => ({ imp: null, impAt: 7, cult: 0, cultAt: 0, dog: null, last: 0, pop: 0, spyAt: 0 });
export function enter() { const S = R.S; d = S.d.dr = { ...fresh(), ...S.d.dr }; Object.assign(T, { t: 0, calm: 0, phase: 'build', hp: S.h.hp }); night = null; X.hero.guts = 0; if (d.dog) callDog(); }
const mood = n => { R.S.morale = clamp(R.S.morale + n, 0, 100); }, here = () => R.S.folk.filter(f => f.job !== 'away' && f.job !== 'mate'), home = () => X.homes()[0];
const gone = f => { const i = R.S.folk.indexOf(f); if (i >= 0) R.S.folk.splice(i, 1); R.H.sync(); }, fem = f => f.m === 'hero_f', g = (f, a, b) => fem(f) ? b : a;

// ---------- чужой среди своих ----------
const SIGN = [['сапоги', 'кроссовки'], ['правша', 'левша'], ['табак', 'лук', 'солярка']];
const CLUE = [['На мокрой земле отпечатки: ', { сапоги: 'тяжёлые сапоги', кроссовки: 'кроссовки, левый стёрт' }], ['Удар нанесён ', { правша: 'правой рукой', левша: 'левой рукой' }], ['На месте остался запах: ', { табак: 'дешёвый табак', лук: 'лук, много лука', солярка: 'солярка' }]];
/** Приметы жителя постоянны: считаются из имени */
export const signs = f => { let h = 7; for (const c of f.n + (f.pro || '')) h = (h * 31 + c.charCodeAt(0)) >>> 0; return SIGN.map((L, i) => L[(h >>> i * 5) % L.length]); };
const CRIME = [['Ночью кто-то открыл клетку с курами. Кур нет. Клетка заперта снаружи.', () => take('can', 4)], ['Колодезная верёвка перерезана, а рядом стоит полное ведро. Вода в нём тёплая.', () => take('water', 4)], ['На складе разорваны мешки. Ничего не взяли, просто рвали. Зубами.', () => take('cloth', 5)], ['Собрание слышало, как двое разговаривают в сарае. В сарае нашли одного человека, и он спал.', () => mood(-3)], ['Аптечку выпотрошили. Все бинты на месте, но кто-то их уже носил.', () => take('bandage', 2)]];
const take = (k, n) => { const S = R.S; S.stock[k] = max(0, (S.stock[k] || 0) - n); };
const imp = () => { const f = d.imp && R.S.folk.find(f => f.n === d.imp.n); if (d.imp && !f) { d.imp = null; d.impAt = R.S.day + 12; } return f; };
function impDawn() {
  const S = R.S, L = here().filter(f => !f.post && f.n !== 'Паша'), f = imp();
  if (!f) { if (S.d.town && S.day >= d.impAt && L.length > 4 && random() < .35) { d.imp = { n: pick(L).n, day: S.day, k: [], clear: [] }; crime(); } return; }
  if (random() < .7) crime(); if (S.day - d.imp.day > 4 && random() < .4) { const v = pick(L.filter(q => q !== f)); if (v) { gone(v); mood(-8); R.H.lost?.(v, 'Пропажа ночью', home()?.x ?? 0, home()?.z ?? 0); ui.dialog('Минус один', `${v.n} не ${g(v, 'вышел', 'вышла')} к завтраку. Постель заправлена. Под подушкой лежит кожа с ладони, снятая целиком, как перчатка.\n\nЧужой всё ещё среди вас. Найди его, пока вас больше, чем его.`, [['К следствию', probe], ['Позже']]); } }
}
function crime() {
  const f = imp(), k = d.imp.k, q = pick(CRIME); if (!f) return; q[1](); const i = [0, 1, 2].filter(i => !k.includes(i))[0]; let t = ''; if (i !== undefined) { k.push(i); t = '\n\nУлика. ' + CLUE[i][0] + CLUE[i][1][signs(f)[i]] + '.'; }
  ui.dialog(k.length < 2 ? 'Среди нас чужой' : 'Опять он', (k.length < 2 ? 'Грибница научилась носить людей. Снаружи сосед, внутри то, что соседа съело и запомнило, как он шутит.\n\n' : '') + q[0] + t, [['К следствию', probe, 'pri'], ['Разберусь потом']]);
}
/** Следствие: все улики, приметы жителей и три способа узнать правду */
export function probe(at = 0) {
  at = +at || 0; const f = imp(), k = f ? d.imp.k : [], L = here().filter(q => !q.post); if (!L.length) return ui.msg('Допрашивать некого', '');
  const fits = q => f && k.length && k.every(i => signs(q)[i] === signs(f)[i]), O = L.sort((a, b) => fits(b) - fits(a)).slice(at, at + 5);
  ui.dialog('Следствие', (f ? `Улик: ${k.length} из 3.\n${k.map(i => '— ' + CLUE[i][0] + CLUE[i][1][signs(f)[i]]).join('\n')}` : 'Явных улик нет, но допросить можно любого. Вдруг кто-то работает на соседей.') + '\n\nКого вызвать?', [...O.map(q => [`${q.n}: ${signs(q).join(', ')}${d.imp?.clear.includes(q.n) ? ' (чист)' : ''}`, () => suspect(q), '']), ...(L.length > at + 5 ? [['Ещё люди', () => probe(at + 5)]] : []), ['Закрыть']]);
}
function suspect(f) {
  const bad = imp() === f, n = f.n, end = t => ui.dialog(n, t, [['Дальше', ui.refresh]], f);
  ui.dialog(n, `Приметы: ${signs(f).join(', ')}. ${bad ? pick(['Улыбается. Моргает по очереди, сначала левым.', 'Отвечает раньше, чем ты договорил вопрос.', 'Руки держит под столом и просит не включать свет.']) : pick(['Потеет, но сейчас все потеют.', 'Требует адвоката. Адвоката съели в прошлом году.', 'Плачет и клянётся. Так же клянутся и виноватые.'])}`, [
    ['Проба крови (аптечка)', () => { if (!R.pay({ medkit: 1 })) return ui.msg('Нужна аптечка', 'bad'); if (bad) return reveal(f, 'Капля крови поползла со стола. Сама. Против уклона.'); d.imp?.clear.push(n); if (f.spy) return spyFound(f); mood(-1); end('Кровь как кровь: красная, липкая, первая отрицательная. Человек. Обиделся, но человек.'); }],
    ['Допросить', () => { R.train('leader', 5); if (f.spy && random() < .45 + R.S.sk.leader * .12) return spyFound(f); if (bad && random() < .3 + R.S.sk.leader * .12) return reveal(f, '«Как звали твою мать?» Лицо замерло, как картинка при плохой связи. Потом оно открылось. Целиком.'); mood(-2); end(bad ? 'Ответы гладкие, как галька. Слишком гладкие. Доказать нечего.' : 'Ничего полезного. Зато узнал, кто на самом деле съел сгущёнку.'); }],
    ['Выгнать за ворота', () => { if (bad) { reveal(f, 'За воротами он перестал притворяться.'); return; } gone(f); mood(-12); end(`${n} ${g(f, 'ушёл', 'ушла')} в лес с одним рюкзаком. Через час со стены услышали крик. ${g(f, 'Он был человеком', 'Она была человеком')}.${imp() ? ' Чужой остался.' : ''}`); }],
    ['Отпустить', () => probe()]], f);
}
function reveal(f, t) {
  const S = R.S, h = home(), near = h && dist(h, X.hero) < 60, p = near ? X.free(X.hero.x, X.hero.z, 8) : null; gone(f); d.imp = null; d.impAt = S.day + 12 + floor(random() * 6); S.d.know += 8; R.xp(120); mood(10); X.snd('scream');
  ui.dialog('Нашли!', `${t}\n\n${p ? 'Оно вырывается наружу. Бей!' : 'Охрана не растерялась: дальше работали лопаты и огонь.'}\n\nЗнания +8, настроение +10.`, [['К оружию!', () => { if (p) { const e = X.spawn(p.x, p.z, 'zombie_m', null, 'double'); e.seen = 30; X.puff(p.x, X.floorY(p.x, p.z) + 1, p.z, { life: 1, size: 1.2, grow: 2, a: .8, col: [.4, .05, .06] }); } }]]);
}
function spyFound(f) {
  const S = R.S, o = f.spy; f.spy = 0; X.snd('good'); ui.dialog('Шпион', `В подкладке у ${f.n} карта посёлка. С подписью, где спишь ты. Работает на соседей, платят плохо, кормят ещё хуже.`, [
    ['Перевербовать (10 жетонов)', () => { if (!R.pay({ tokens: 10 })) { gone(f); return ui.msg('Платить нечем: шпион сбежал', 'bad'); } f.dbl = 1; f.fr = 50; S.raid += 3; S.d.know += 5; ui.msg('Соседи получили карту болота. Набег отложен на 3 дня', 'good'); }],
    ['Обменять', () => { gone(f); R.give([['tokens', 22], ['ammo9', 12]]); S.rel[o] = clamp((S.rel[o] || 0) + 6, -100, 100); }], ['Выгнать', () => { gone(f); mood(2); }]], f);
}

// ---------- проверка у ворот ----------
const FROM = ['Заречье', 'Комбинат', 'Старый Вокзал', 'Просека', 'Озёрный', 'Северск'], TALK = ['«Я тихий. Готовлю плохо, зато быстро».', '«Возьмите, я умею не ныть».', '«Там, откуда я, больше нет „там“».', '«Мне бы угол и чтобы не ели».', '«Если что, зомби мне не родственники. Уже».'];
const FLAW = { bite: { p: .16, t: 'Температура 38,9. Рукав прибит к руке засохшим.', s: 'Под рукавом укус, третий день. Края серые.' }, thief: { p: .12, t: 'Рюкзак чужой: вышито «Любимому Вадику».', s: 'В рюкзаке четыре кошелька и ложка из твоей столовой. Как?!' }, spy: { p: .1, t: 'Штамп свежий, краска пачкает пальцы.', s: 'В каблуке карта твоих стен. Нарисовано, кстати, хорошо.' }, forged: { p: .12, t: 'На фото в пропуске кот.', s: 'Документ нарисован шариковой ручкой. Сам человек чист, просто дурак.' } };
export function gate(L) {
  const S = R.S; if (!S.d.town) return false; const next = i => {
    const f = L[i]; if (!f) return; let r = random(), flaw = ''; for (const k in FLAW) if (!flaw && (r -= FLAW[k].p) < 0) flaw = k; if (f.sec === 'sick') flaw = 'bite'; if (f.sec === 'thief') flaw = 'thief'; const see = flaw && random() < .7, w = 34 + floor(random() * 60);
    const card = (more = '') => `Имя: ${f.n}. Ремесло: ${(D.PROS[f.pro]?.[0] || 'любое').toLowerCase()}.\nОткуда: ${FROM[w % 6]}. Пропуск № ${w * 117}.\n${see ? FLAW[flaw].t : pick(['Температура 36,6. Зубы свои.', 'Документы мятые, но настоящие.', 'Глаза ясные, руки в мозолях.'])}\n\n${TALK[w % 5]}${more}`;
    const yes = () => { f.sec = flaw === 'bite' ? 'sick' : flaw === 'thief' ? 'thief' : f.sec; if (flaw === 'spy') f.spy = pick(['gar', 'zar', 'vok']); R.join([f]); next(i + 1); }, no = () => { if (/bite|thief|spy/.test(flaw)) { R.xp(25); mood(1); ui.msg(`Верно: ${{ bite: 'укушенный', thief: 'вор', spy: 'шпион' }[flaw]} остался за воротами`, 'good'); } else { mood(-2); ui.msg(`${f.n} уходит ни с чем. Люди молчат, но запомнят`, 'bad'); } next(i + 1); };
    const look = () => { R.time(.25); if (!flaw) mood(-1); ui.dialog('Досмотр', card('\n\n' + (flaw ? FLAW[flaw].s : 'Ничего, кроме носков. Носки в списке оружия не значатся, а зря.')), [['Впустить', yes], ['Отказать', no], ...(flaw === 'bite' ? [['Лечить на карантине (аптечка)', () => { if (!R.pay({ medkit: 1 })) { ui.msg('Аптечки нет', 'bad'); return next(i); } f.sec = null; f.fr = 30; flaw = ''; R.join([f]); mood(3); next(i + 1); }]] : [])], f); };
    ui.dialog(`У ворот: ${i + 1} из ${L.length}`, card(), [['Впустить', yes], ['Досмотреть', look], ['Отказать', no]], f);
  }; next(0); return true;
}

// ---------- потроха ----------
export const stink = () => X.hero.guts > 0 ? .14 : 1;
function smear(c) { X.busy(1.5, 'Gather', c.x, c.z); X.after(1.4, () => { X.hero.guts = 100; c.t = min(c.t, 2); X.snd('hit'); mood(-1); for (let i = 0; i < 8; i++) X.puff(X.hero.x, X.floorY(X.hero.x, X.hero.z) + .5 + random(), X.hero.z, { life: .8, size: .25, g: 5, spread: 1.2, a: .9, col: [.3, .04, .04] }); ui.msg('Ты пахнешь как они. Не шуми и не попади под дождь', 'good'); }); }
function gutsStep(dt) { const h = X.hero; if (!(h.guts > 0)) return; h.guts -= dt * (1 + X.wet() * 5 + (h.noise > 18 ? 9 : 0)); if (random() < dt * 5) X.puff(h.x, X.floorY(h.x, h.z) + 1 + random(), h.z, { life: 1.2, size: .16, vy: .5, spread: .5, a: .45, col: [.32, .36, .12] }); if (h.guts <= 0) { h.guts = 0; ui.msg('Запах выветрился: мертвецы снова тебя чуют', 'bad'); } }
export function near(cand, f) {
  const h = X.hero; if (!(h.guts > 20)) for (const c of X.corpses) if (!c.man && c.type && !c.beast && c.t > 2) { const q = dist(c, f); if (q < 1.5) cand(q + .3, { t: 'Намазаться потрохами', x: c.x, z: c.z, do: () => smear(c) }); }
  const b = Beast.pet; if (b && dist(b, f) < 1.3 && !X.foes.some(e => dist(e, h) < 10)) cand(dist(b, f) + .5, { t: `Погладить (${d.dog.n})`, x: b.x, z: b.z, do: () => { X.busy(1.1, 'Gather', b.x, b.z); X.snd('bark'); if (d.dog.pat !== R.S.day) { d.dog.pat = R.S.day; mood(3); X.float(b.x, X.floorY(b.x, b.z) + 1.3, b.z, 'Настроение +3', '#ffc233'); } } });
}

// ---------- режиссёр: после драки даёт выдохнуть, в долгой тишине нагнетает ----------
const T = { t: 0, calm: 0, phase: 'build', hp: 100, tick: 0 }; export const mood3 = T;
export const crowd = () => T.phase === 'rest' ? .4 : min(1.45, .85 + T.calm / 400), rest = () => T.phase === 'rest';
function direct(dt) {
  T.tick -= dt; if (T.tick > 0) return; T.tick = .5; const h = X.hero, S = R.S, hot = X.foes.reduce((a, e) => a + (e.seen > 0 && dist(e, h) < 14 ? 1 : 0), 0); T.t = clamp(T.t + hot * .9 + max(0, T.hp - S.h.hp) * .8 - 1.1, 0, 100); T.hp = S.h.hp;
  if (T.phase === 'rest') { if ((T.calm += .5) > 50) { T.phase = 'build'; T.calm = 0; } } else if (T.t > 62) T.phase = 'peak'; else if (T.phase === 'peak' && T.t < 22) { T.phase = 'rest'; T.calm = 0; } else T.calm = hot ? max(0, T.calm - 2) : T.calm + .5;
}

// ---------- последняя ночь: раз в 30 дней ----------
let night = null; const WAVES = 4;
function lastDawn() {
  const S = R.S, left = (30 - S.day % 30) % 30; if (d.last === S.day - 1 && night) { night = null; won(); }
  if (left === 3 || left === 1) ui.dialog('Луна краснеет', `До последней ночи дней: ${left}. Раз в тридцать дней грибница поднимает всех, до кого дотянулась. Они придут четырьмя волнами. Чини стены, вари патроны, целуй кого хотел.`); if (!left) ui.dialog('Сегодня последняя ночь', 'В девять вечера пойдёт первая волна. Мёртвые полезут по мёртвым, стена высотой в три метра их не остановит. Держись у своих. Если доживёшь, будет что рассказать.', [['Доживу']]);
}
function lastStep() {
  const S = R.S; if (night && S.day !== d.last && S.t > 7) night = null; if (!night) { if (S.day % 30 === 0 && S.day && S.t >= 21 && d.last !== S.day && !X.raiding() && !X.hero.ride && !ui.isOpen()) { d.last = S.day; night = { w: 0 }; ui.banner(['Последняя ночь', 'Волна за волной до победы', 'Держи стены и не отходи от людей', '#ef5442']); X.snd('siren'); } return; }
  if (X.raiding() || ui.isOpen()) return; if (night.w >= WAVES) { night = null; return won(); } night.w++; S.raid = max(S.raid, S.day + 3); const b = home(), n = 7 + night.w * 3 + min(8, floor(S.day / 10)); if (b && dist(b, X.hero) < 95) X.raid(b, n, night.w === WAVES); else { X.herd(X.hero, n).forEach(e => { e.seen = 40; }); night.w = b ? WAVES : night.w; if (b) ui.msg(Daily.attacked(R.town(), 20 + S.day * 1.5), 'bad'); } ui.msg(`Волна ${night.w} из ${WAVES}`, 'bad');
}
function won() { const S = R.S; R.xp(400); S.pts++; mood(20); R.give([['tokens', 60], ['parts', 8], ['serum', 1]]); ui.banner(['Последняя ночь пережита', 'Очко навыка, 60 жетонов, сыворотка', `Следующая через 30 дней. Живых: ${S.folk.length + 1}`, '#7bd06a']); }
export const wave = () => night?.w || 0;

/** Мертвецы лезут через стену по спинам тех, кто застрял первым */
export function climb(e, p) {
  if (e.hop || e.boss || !/wall|fence|gate|barricade|wire/.test(p.p.id)) return false; let n = 0; for (const o of X.foes) if (o !== e && dist(o, e) < 2) n++; for (const c of X.corpses) if (dist(c, p) < 2.6) n++; if (n < 4) return false;
  const a = Math.atan2(p.x - e.x, p.z - e.z), x = e.x + sin(a) * 3, z = e.z + cos(a) * 3; if (!W.isFree(x, z, .3) || W.buildingAt(x, z)) return false; e.hop = { t: 0, x0: e.x, z0: e.z, x, z }; e.stuck = 0; if (!T.told) { T.told = 1; ui.msg('Они лезут по телам! Убирай тела и бей тех, кто под стеной', 'bad'); } return true;
}
export function hop(e, dt) { const q = e.hop, t = q.t = min(1, q.t + dt * .95); e.x = q.x0 + (q.x - q.x0) * t; e.z = q.z0 + (q.z - q.z0) * t; e.hy = sin(t * Math.PI) * (q.h || 2.3); e.a = Math.atan2(q.x - q.x0, q.z - q.z0); e.A.move('ZWalk', 1.6); if (t >= 1) { e.hop = null; e.hy = 0; e.cx = undefined; e.seen = 6; } }

// ---------- срывы ----------
const BREAK = {
  drunk: { n: 'Запой', t: f => `${f.n} ${g(f, 'нашёл', 'нашла')} канистру и теперь поёт на крыше. Поёт хорошо. Мертвецам нравится.`, bad: () => { X.hero.noise = 40; take('fuel', 3); mood(-3); } },
  rage: { n: 'Драка', t: f => `${f.n} крушит столовую табуреткой. Табуретка, к слову, твоя любимая.`, bad: () => { take('planks', 4); take('wood', 6); mood(-5); } },
  hoard: { n: 'Тайник', t: f => `Под полом у ${f.n} нашли двенадцать банок и записку: «Когда они все умрут».`, bad: () => { take('can', 6); mood(-4); } },
  freeze: { n: 'Ступор', t: f => `${f.n} второй день сидит лицом к стене и считает кирпичи. Стена деревянная.`, bad: f => { f.job = 'free'; mood(-3); } },
  run: { n: 'Побег', t: f => `${f.n} стоит у ворот с чемоданом: «Я домой». Дома нет уже ${3 + R.S.day % 5} лет.`, bad: f => { gone(f); mood(-6); ui.msg(`${f.n} уходит и не оборачивается`, 'bad'); } },
};
function strain() {
  const S = R.S, L = here(), lost = max(0, (d.pop || 0) - S.folk.length); d.pop = S.folk.length; for (const f of L) f.str = clamp((f.str || 0) + (52 - S.morale) / 5 + lost * 7 - (f.fr || 0) / 25 - 2 - (d.dog ? 1 : 0), 0, 100);
  const f = L.filter(f => f.str > 62).sort((a, b) => b.str - a.str)[0]; if (f && random() < .5) crack(f);
}
export function crack(f, k = pick(Object.keys(BREAK))) {
  const q = BREAK[k], ease = (n, t, k2 = 'good') => { f.str = max(0, (f.str || 0) - n); ui.msg(t, k2); R.H.sync(); }; if (random() < .12) { f.str = 0; f.fr = min(100, (f.fr || 0) + 30); mood(8); R.xp(40); return ui.dialog('Второе дыхание', `${f.n} всю ночь ${g(f, 'чинил', 'чинила')} забор, ${g(f, 'нарисовал', 'нарисовала')} на нём солнце и утром ${g(f, 'сварил', 'сварила')} всем кашу. Иногда люди ломаются в хорошую сторону.\n\nНастроение +8.`, [['Спасибо']], f); }
  ui.dialog(`${q.n}: ${f.n}`, q.t(f), [['Поговорить по душам', () => { R.train('leader', 10); if (random() < .5 + S0('leader') * .1 + (f.fr || 0) / 250) { f.fr = min(100, (f.fr || 0) + 12); mood(2); ease(60, `${f.n}: отпустило. Помолчали, покурили, поржали`); } else { q.bad(f); ease(25, 'Разговор не удался', 'bad'); } }], ['Дать выходной и рагу', () => { if (!R.pay({ can: 2 })) return ui.msg('Нужны 2 банки тушёнки', 'bad'); ease(70, `${f.n} спит сутки подряд. Лучшее лекарство`); }], ['Запереть, пока не остынет', () => { mood(-4); f.fr = max(0, (f.fr || 0) - 25); ease(50, 'Тихо. Только стучит изнутри', ''); }], ['Не лезть', () => { q.bad(f); ease(20, 'Рассосалось. Но осадок остался', 'bad'); }]], f);
}
const S0 = k => R.S.sk[k] || 0;

// ---------- культ грибницы ----------
const CULT = [
  [20, 'Шёпот в бане', f => `${f.n} собирает по вечерам кружок. Садятся в круг, дышат вместе, говорят «мы» вместо «я». Кормят печеньем. Печенье серое.`],
  [48, 'Проповедь', f => `${f.n} стоит на ящике: «Они не мертвы! Они просто больше не ссорятся!» Половина посёлка слушает. Половина этой половины улыбается одинаково.`],
  [78, 'Ночь открытых ворот', f => `Сегодня они откроют ворота «для братьев». ${f.n} уже ${g(f, 'надел', 'надела')} белое. Решать надо сейчас.`]];
function cultDawn() {
  const S = R.S, L = here(); if (S.day < 8 || L.length < 6) return; d.cult = clamp(d.cult + (S.morale < 45 ? 7 : S.morale < 65 ? 3 : -1) + S.d.inf / 25, 0, 100); const i = d.cultAt; if (i > 2 || d.cult < CULT[i][0]) return; const f = S.folk.find(f => f.n === d.pr) || pick(L); d.pr = f.n; d.cultAt++; sect(i, f);
}
export function sect(i, f) {
  const S = R.S, q = CULT[i], down = (n, t) => { d.cult = max(0, d.cult - n); if (d.cult < 20) d.cultAt = 0; ui.msg(t, 'good'); }; ui.dialog(q[1], q[2](f), [
    ['Запретить', () => { mood(-5); if (i < 2 || random() < .5) down(40, 'Кружок разогнан. Печенье сожжено, горело зелёным'); else { d.cultAt = 0; d.cult = 10; const b = home(); if (b) X.raid(b, 9 + min(8, S.day / 4 | 0), 1); gone(f); ui.msg(`${f.n} успевает поднять засов!`, 'bad'); } }],
    ['Переспорить при всех', () => { if (random() < .35 + S0('leader') * .13) { mood(6); R.xp(60); down(60, `${f.n} слезает с ящика. Ящик пустили на дрова`); } else { d.cult = min(100, d.cult + 14); mood(-4); ui.msg('Тебя освистали. Дружно, в одной тональности', 'bad'); } }],
    ['Вступить самому', () => { S.d.inf = clamp(S.d.inf + 12, 0, 95); S.d.know += 14; X.hero.guts = 60; d.cultAt = min(d.cultAt, 2); d.cult = max(0, d.cult - 15); ui.msg('Знания +14, заражение +12. Они говорят, ты «почти дома»', ''); }],
    ['Махнуть рукой', () => { d.cult = min(100, d.cult + 8); if (i === 2) { d.cultAt = 0; d.cult = 30; const b = home(); if (b) X.raid(b, 12, 1); mood(-10); } }]], f);
}

// ---------- пёс ----------
const DOGS = ['Шарик', 'Борщ', 'Полковник', 'Пельмень', 'Гроза', 'Налог'];
export function meetDog() { if (d.dog) return false; const n = pick(DOGS); ui.dialog('Хвост в кустах', 'Под опрокинутой тележкой сидит пёс. Рёбра наружу, одно ухо торчит, второе передумало. Рычит, но хвост выдаёт.', [['Поделиться тушёнкой', () => { if (!R.pay({ can: 1 }) && !R.pay({ meat: 1 })) return ui.msg('Поделиться нечем. Пёс понимает. Это хуже всего', 'bad'); d.dog = { n, lv: 1, day: R.S.day }; callDog(); mood(8); R.xp(40); X.snd('bark'); ui.dialog(n, `Пёс съел банку вместе с этикеткой и решил, что теперь ты его. Зовут ${n}: так написано на ошейнике.\n\nОн чует мертвецов заранее, грызёт их и находит вещи. И он не умрёт. Это единственное, что здесь гарантировано.`, [['Пошли, брат']]); }], ['Пройти мимо', () => mood(-3)]]); return true; }
function callDog() { const h = X.hero; Beast.adopt(h.x - 1.5, h.z + 1); }
let sniff = 60, growl = 0; function dogStep(dt) {
  const b = Beast.pet; if (!b || !d.dog) return; const h = X.hero; growl -= dt; sniff -= dt; if (growl <= 0) { const e = X.foes.find(e => dist(e, h) < 24 && dist(e, h) > 9 && !(e.seen > 0)); if (e) { growl = 14; X.snd('bark'); X.float(b.x, X.floorY(b.x, b.z) + 1.2, b.z, 'Р-р-р! Рядом мёртвые', '#ffc233', 1.8); } }
  if (sniff <= 0) { sniff = 110 + random() * 90; if (!h.car && !X.zoneAt(h.x, h.z) && b.v > .5) { const L = [pick([['cloth', 2], ['ammo9', 3], ['tokens', 4], ['scrap', 3], ['can', 1], ['bandage', 1]])]; R.give(L); X.float(b.x, X.floorY(b.x, b.z) + 1.2, b.z, `${d.dog.n} что-то откопал`, '#7bd06a', 1.8); d.dog.f = (d.dog.f || 0) + 1; d.dog.lv = min(5, 1 + floor(d.dog.f / 6)); } }
}
export const bite = () => 9 + (d.dog?.lv || 1) * 4;

// ---------- прохожие ----------
const WHO = [
  { n: 'Челнок', bag: 1, t: ['«Меняю всё на всё. Кроме почки. Почку уже поменял».', '«Батарейки, носки, зубы. Зубы почти не ношены».'], a: m => [['Поменять 4 лома на еду', () => { if (R.pay({ scrap: 4 })) { R.give([['can', 1], ['water', 1]]); } else ui.msg('Нужно 4 лома', 'bad'); }]] },
  { n: 'Почтальон', hat: 'cap', t: ['«Письма ношу. Адресатов нет, а привычка осталась».', '«Распишитесь. Крестиком. Кровью не надо, замучаюсь отмывать».'], a: m => [['Спросить новости', () => { R.S.d.know += 1; ui.msg('Знания +1. И три сплетни, одна даже правда', 'good'); }]] },
  { n: 'Паломник', t: ['«Иду к морю. Море ещё не знает».', '«Грешен? Садись, список общий».'], a: m => [['Помолиться вместе', () => { mood(2); }]] },
  { n: 'Охотник', gun: 'rifle', hat: 'beanie', t: ['«Тихо. Видишь куст? Вот и он тебя видит».', '«Двадцать лет охочусь. Последние девять наоборот»'], a: m => [['Спросить, где зверь', () => { X.hero.quiet = max(X.hero.quiet || 0, 60); ui.msg('Научил ходить тихо: минуту тебя хуже замечают', 'good'); }]] },
  { n: 'Семья', w: 2, t: ['«Мы не потерялись. Мы гуляем. Девятый месяц».', '«Дети, поздоровайтесь с дядей. Не кусайте дядю».'], a: m => [['Дать еды (2 банки)', () => { if (!R.pay({ can: 2 })) return ui.msg('Нужны 2 банки', 'bad'); mood(6); R.xp(25); ui.msg('Настроение +6. Ребёнок подарил тебе гайку. Лучшую', 'good'); }]] },
  { n: 'Музыкант', t: ['«Струн осталось две. Репертуар стал честнее».', '«Сыграть „Мурку“? Мёртвые её любят»'], a: m => [['Послушать', () => { mood(4); X.hero.noise = 26; m.A.do('Dance', { full: true }); }]] },
  { n: 'Работяга', hat: 'hard', t: ['«Работы ищу. Могу копать, могу не копать».', '«Был прорабом. Теперь в прошлом: и прораб, и проект»'], a: m => [['Позвать к себе', () => { if (!R.S.d.town) return ui.msg('Сначала оснуй посёлок', 'bad'); if (m.asked) return; m.asked = 1; X.drop(m); gate(R.newcomers(1)); }]] }];
const JK = ['#7a4a3a', '#3f5a74', '#6a7a4a', '#a8803a', '#4a4a50', '#8a3f4a', '#5a7a7a', '#b8a888'], HR = ['#2a2019', '#5a3a24', '#8a7a6a', '#a8482c', '#cfc8ba', '#d8b060'];
export const passers = () => X.men.filter(m => m.pass); let pt = 2;
function passStep(dt) {
  for (const m of passers()) { if (dist(m, X.hero) > 82) X.drop(m); else if (!m.trip && m.t < 1 && m.st !== 'chat') stroll(m); }
  if ((pt -= dt) > 0) return; pt = 5; const h = X.hero; if (h.ride || X.night() > .5 || R.S.d.ash?.now || passers().length >= [4, 7, 10][X.q()] || W.under?.(h.z)) return; const town = W.inTown(h.x, h.z); if (!town && random() < .5) return;
  for (let i = 0; i < 8; i++) { const a = random() * 6.28, r = 36 + random() * 22, p = X.free(h.x + sin(a) * r, h.z + cos(a) * r, 5); if (!p || X.zoneAt(p.x, p.z) && random() < .6) continue; group(p); return; }
}
export function group(p, q = pick(WHO)) { const n = q.w ? 2 + floor(random() * 2) : random() < .25 ? 2 : 1, a = random() * 6.28, L = []; for (let i = 0; i < n; i++) { const f = random() < .45; L.push(X.man({ model: f ? 'hero_f' : 'hero_m', look: { hair: f ? pick(['hair_long', 'hair_bob', 'hair_short']) : pick(['hair_short', 'hair_crop', 'hair_long']), hairColor: pick(HR), jacket: pick(JK), pants: pick(['#3a3a40', '#4a4030', '#2f3a48', '#5a5a50']), skin: pick(['#ffffff', '#f0d2b8', '#d2a583', '#a87b5c']) }, hat: q.hat, gun: i ? null : q.gun, x: p.x + i * .9, z: p.z + i * .5, f: 'free', n: q.n, hp: 150, safe: 1, pass: q, dir: a })); } for (const m of L) stroll(m); return L; }
function stroll(m) { for (let i = 0; i < 6; i++) { const a = m.dir + (random() - .5) * (1 + i), r = 14 + random() * 16, x = m.x + sin(a) * r, z = m.z + cos(a) * r; if (Math.abs(x) > W.HALF - 20 || Math.abs(z) > W.HALF - 20 || !W.isFree(x, z, .4) || W.buildingAt(x, z, 1) || W.inLake(x, z)) continue; m.dir = a; m.trip = { x, z, q: { x, z }, p: 'road', n: 0 }; return; } m.dir += 2; m.t = 3; }
export function meet(m) { const q = m.pass; ui.dialog(m.n, X.hero.guts > 0 ? '«Мужик, от тебя несёт моргом. Держись с подветренной стороны, ладно?»' : pick(q.t), m.done ? [['Бывай']] : [...q.a(m).map(([t, f]) => [t, () => { m.done = 1; f(); }]), ['Бывай', 0, '']], { m: m.model, look: m.look, n: m.n }); }

// ---------- общее ----------
export function dawn() { if (!d) return; lastDawn(); if (!R.S.d.town) return; impDawn(); strain(); cultDawn(); const L = R.S.folk.filter(f => f.spy); if (L.length && random() < .35) { R.S.raid = max(R.S.day + 1, R.S.raid - 1); ui.msg('Кто-то жёг ночью фонарь со стены. Соседи знают, где у нас дыры', 'bad'); d.spyAt = R.S.day; } }
export function step(dt) { if (!d) return; direct(dt); gutsStep(dt); dogStep(dt); passStep(dt); lastStep(); }
export const acts = { probe: a => probe(a) };
export const advice = () => d && (imp() ? ['Среди нас чужой', `Улик: ${d.imp.k.length} из 3. С каждой ночью он наглеет`, 'probe', 'Следствие'] : d.spyAt && R.S.day - d.spyAt < 4 && R.S.folk.some(f => f.spy) ? ['Кто-то сигналит соседям', 'Допроси людей, пока не пришёл набег', 'probe', 'Следствие'] : null);
