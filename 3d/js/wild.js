// Дорога и досуг: раны, следы, засады, разговор под прицелом, почтальон, фотоохота, разбор руин, тихая зачистка, колонки, ничейная ярмарка, маскарад, рагу. Состояние S.d.wild
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as ui from './ui.js';
import * as Season from './season.js';
import * as Capers from './capers.js';
import * as Care from './care.js';
import * as Evt from './events.js';
import { STATES } from './lands.js';
import * as States from './states.js';

const { hypot, sin, cos, min, max, round, floor, random, abs } = Math, pick = L => L[random() * L.length | 0], dist = (a, b) => hypot(a.x - b.x, a.z - b.z), clamp = (v, a, b) => max(a, min(b, v)), mix = L => [...L].sort(() => random() - .5);
let X, d = null, mail = null, trap = null, fair = null, still = null, tk = 0, loud = false; export const init = ctx => { X = ctx; };
const say = (t, k) => ui.msg(t, k), day = () => R.S.day, now = () => R.S.day * 24 + R.S.t, mood = n => { R.S.morale = clamp(R.S.morale + n, 0, 100); }, lead = p => random() < p + R.S.sk.leader * .06, st = () => R.S.stock, spare = () => R.S.folk.filter(f => !f.post && f.job !== 'away' && f.job !== 'mate'), afoot = () => !X.hero.car && !X.hero.ride, rel = (k, n) => { R.S.rel[k] = clamp((R.S.rel[k] || 0) + n, -100, 100); };
const face = (n, f, jacket = '#5a5a4a', hair = '#4a3a2a') => ({ n, m: f ? 'hero_f' : 'hero_m', look: { hair: f ? 'hair_long' : 'hair_short', hairColor: hair, jacket, pants: '#3a3a40', skin: '#f0d2b8' } });
export function enter() { d = R.S.d.wild = { leg: 0, arm: 0, cam: 0, pics: [], ruin: {}, quiet: [], fair: 9, last: '', box: {}, ...R.S.d.wild }; mail = trap = still = null; fair = null; loud = false; }

// ---------- раны ----------
/** Сильный удар калечит: нога хромает, рука мажет. Лечит бинт, аптечка или два дня */
export function hit(dmg) { if (!d || R.S.h.hp <= 0 || dmg < 13 || random() > .16) return; const k = random() < .5 ? 'leg' : 'arm'; if (d[k] > now()) return; d[k] = now() + 48; say(k === 'leg' ? 'Нога! Хромаешь, пока не перевяжешь' : 'Рука! Бьёшь слабее, пока не перевяжешь', 'bad'); }
export const hurt = k => !!d && d[k] > now(), limp = () => hurt('leg') ? .8 : 1, weak = () => hurt('arm') ? .8 : 1;
export function treat(id) { if (!d || id !== 'bandage' && id !== 'medkit') return; const k = hurt('leg') ? 'leg' : hurt('arm') ? 'arm' : ''; if (!k) return; d[k] = 0; if (id === 'medkit') d.leg = d.arm = 0; say(k === 'leg' ? 'Шина из доски и бинта. Нога снова твоя' : 'Шов кривой, зато рука держит', 'good'); }

// ---------- почтальон ----------
const LETTERS = [['«Мам, я в безопасности. Тут кормят. Приезжай, адрес на обороте». На обороте координаты склада.', 1], ['«Коля, я всё знаю про Свету. Света мне сама сказала. Мы теперь дружим».', 0], ['Квитанция за свет. Просрочена на девять лет, пеня больше казны всего края.', 0], ['«Клад закопал под третьей берёзой. Если умру, найди. Если не умру, не трогай».', 1]];
function letter() { const f = pick(R.S.folk), L = pick(LETTERS); mail = null; R.xp(30); ui.dialog('Письмо в сумке', f ? `Марка, печать, адрес: «${R.S.d.name || 'Лагерь'}, лично в руки: ${f.n}». Почтальон кивает и идёт дальше по маршруту. Стаж не прерывается даже так.` : 'Конверт без адреса. Почтальон кивает и идёт дальше.', [...(f ? [['Доставить', () => { f.fr = min(100, (f.fr || 0) + 25); mood(4); say(`${f.n} читает и молчит. Потом обнимает. Больно`, 'good'); }]] : []), ['Прочитать самому', () => { if (f) f.fr = max(0, (f.fr || 0) - 8); ui.dialog('Чужое письмо', L[0], [['Сложить обратно', () => L[1] && X.event('stash')]]); }]]); }

// ---------- события дороги ----------
const ahead = (r, k = 0) => { const h = X.hero, a = h.car ? h.car.a : h.a; for (let i = 0; i < 14; i++) { const q = a + k + (random() - .5) * i * .25, p = X.free(clamp(h.x + sin(q) * r, -W.HALF + 30, W.HALF - 30), clamp(h.z + cos(q) * r, -W.HALF + 30, W.HALF - 30), 4); if (p && !W.inLake(p.x, p.z) && !X.zoneAt(p.x, p.z)) return p; } return null; };
export const EVENTS = {
  /** Следы: что прошло, решает не выбор, а то, что было на самом деле */
  tracks() {
    const T = pick(['cart', 'band', 'deer', 'lost', 'herd']), sk = R.S.sk.survival, sure = random() < .4 + sk * .15, G = { cart: ['Колея глубокая: гружёная телега, часа два назад.', 'Кто-то тащил тяжёлое.'], band: ['Пять пар сапог, шли след в след. Так ходят те, кто прячется.', 'Много ног. Старались не шуметь.'], deer: ['Копыта. Крупный, хромает.', 'Зверь. Или Клавдия в новых туфлях.'], lost: ['Маленький ботинок ходил кругами. Плакал: на глине капли.', 'Ходили кругами.'], herd: ['Сотни ног, шаркают. Ни один не обходил лужу.', 'Прошло очень много ног.'] }[T], snow = Season.snow() > .4;
    ui.dialog(snow ? 'Следы на снегу' : 'Следы в грязи', `${G[sure ? 0 : 1]}${sure ? '' : '\n\nТочнее не прочесть: качай «Выживание».'}`, [['Идти по следу', () => { const p = ahead(26); if (!p) return say('След ушёл в воду', ''); R.train('survival', 6); R.S.d.know += 1;
      if (T === 'cart') { R.S.d.acts.push({ k: 'drop', x: p.x, z: p.z, y: 0, g: random() < .3 ? 'band' : 'none', until: now() + 12 }); say('След привёл к брошенной поклаже. Отметка на карте', 'good'); } else if (T === 'band') { X.band(p.x, p.z, 3); for (const m of X.men) if (m.f === 'band' && dist(m, p) < 9) m.cd = 5; say('Привал. Они сидят спиной к тебе', 'bad'); } else if (T === 'deer') { R.give([['meat', 4], ['hide', 2]]); say('Догнал. Хромого жалко, суп вкусный', 'good'); } else if (T === 'lost') { if (R.hasBase()) R.join(R.newcomers(1)); mood(5); say('Нашёл под ёлкой. Дрожит, но держится за палку, как за меч', 'good'); } else { for (let i = 0; i < 9; i++) { const q = X.free(p.x, p.z, 8); if (q) X.spawn(q.x, q.z, i % 2 ? 'zombie_m' : 'zombie_f'); } say('Догнал. Зря', 'bad'); } }], ['Обойти стороной', () => { R.train('survival', 3); say(T === 'herd' || T === 'band' ? 'Верное решение. Вдалеке кто-то кричал не тебе' : 'Следы остались загадкой', ''); }]]);
  },
  postman() { if (mail && X.foes.includes(mail)) return; const p = ahead(18, .6); if (!p) return; mail = X.spawn(p.x, p.z, 'zombie_m', null, 'postman'); if (mail) { mail.mail = 1; mail.hp0 = mail.hp; say('Мертвец в фуражке идёт по маршруту и ни на кого не смотрит. На плече сумка', ''); } },
  aim() {
    if (!afoot()) return EVENTS.tracks(); const n = R.count('tokens'), Q = face('Человек со стволом', random() < .3, '#4a4438'); X.snd('bolt'); ui.dialog('Разговор под прицелом', '«Стоять». «Сам стоять». Оба ствола подняты, обоим неудобно, у обоих чешется нос.', [['Опустить первым', () => { if (lead(.58)) { mood(1); R.give([[pick(['can', 'bandage', 'ammo9']), 4]]); R.train('leader', 8); say('Он тоже опустил. Почесали носы. Поделился чем было', 'good'); } else { const v = floor(n * .5); R.take('tokens', v); say(v ? `Опустил и остался без ${v} жетонов. Он извинился` : 'Опустил. Он обыскал карманы и оставил тебе свою пуговицу', 'bad'); } }], ['«За тобой мой снайпер»', () => { if (lead(.45)) { R.give([['tokens', 14]]); say('Он бросил рюкзак и ушёл спиной вперёд, кланяясь берёзе', 'good'); } else { const p = ahead(9); if (p) X.band(p.x, p.z, 1); say('«Там берёза», — сказал он и выстрелил', 'bad'); } }], ['Выстрелить', () => { const p = ahead(8); if (!p) return; X.band(p.x, p.z, 1); for (const m of X.men) if (m.f === 'band' && dist(m, p) < 6) { m.hp *= .45; m.cd = 2; } say('Успел первым. Но он не один такой упрямый', 'bad'); }], ['Предложить чихнуть на счёт три', () => { mood(3); R.xp(25); say('Чихнули. Рассмеялись. Разошлись. Лучший бой за неделю', 'good'); }]], Q);
  },
  /** Засада: бревно видно издалека, приметы говорят сами */
  roadblock() { if (!X.hero.car) return EVENTS.tracks(); const p = ahead(62); if (!p || trap) return EVENTS.tracks(); const q = Capers.put('barrier', p.x, p.z, 2); if (!q) return; trap = { ...p, m: q, t: now() + 3 }; say(pick(['Впереди завал. Спил свежий, а птицы молчат', 'На дороге завал. Рядом «сломанная» машина с горячим капотом', 'Впереди завал. Кто-то забыл в кустах окурок. Он ещё дымит']), 'bad'); },
  meat() { const g = random() < .5, ask = (t, k) => () => { R.S.stock.meat = (R.S.stock.meat || 0) + 10; if (g) (R.S.d.later ||= []).push({ k: 'meat9', day: day() + 1 }); say(t, k); }; ui.dialog('Мясо со скидкой', 'Прилавок, фартук, улыбка. «Десять кусков за четыре жетона. Свежее! Ещё вчера бегало». Кто бегало, не уточняет.', [['Купить молча', () => { if (!R.pay({ tokens: 4 })) return say('Не хватает жетонов', 'bad'); ask('Мясо на складе. Красивое. Слишком', '')(); }], ['«Кто бегало?»', () => { if (lead(.6)) ui.dialog('Происхождение', g ? 'Он снимает фартук. На фартуке вышито «Добрая Кухня». Под прилавком детский велосипед и очки.' : '«Кабан! Вот уши!» Уши действительно кабаньи.', g ? [['Разнести прилавок', () => { mood(4); R.xp(50); rel('kuh', 0); say('Прилавок горит ровно, с треском. Правильный звук', 'good'); }], ['Уйти и не думать', () => mood(-2)]] : [['Купить (4 жет.)', () => { if (R.pay({ tokens: 4 })) { R.S.stock.meat = (R.S.stock.meat || 0) + 10; say('Кабан как кабан. Уши в подарок', 'good'); } }], ['Не сегодня']]); else say('«Обижаете». Обиделся и уехал вместе с прилавком', ''); }], ['Пройти мимо']], face('Мясник', 0, '#8a3a30')); },
  editor() { if (d.cam) return EVENTS.tracks(); ui.dialog('Редактор журнала', '«Живая природа» выходит до сих пор. Тираж: четыре штуки. Редактор вешает тебе на шею камеру: «Мне нужны редкие. Крупным планом. Живым не обязательно, вам тоже».', [['Взять камеру', () => { d.cam = 1; X.snd('good'); say('Подойди к редкому мертвецу на несколько шагов и нажми «Снять». За каждый новый вид платят', 'good'); }], ['Я не самоубийца', () => { }]], face('Редактор', 1, '#6a5a7a', '#8a7a6a')); },
};
const base = S => S.d.town && S.folk.length > 3;
export const weights = S => ({ tracks: 1.4, postman: S.day > 2 && afoot() && !mail ? 1 : 0, aim: S.day > 2 && afoot() ? .9 : 0, roadblock: S.day > 2 && X.hero.car ? 5 : 0, meat: S.day > 3 && base(S) ? .7 : 0, editor: S.day > 3 && !d?.cam ? .9 : 0 });
Object.assign(Evt.ECHO, {
  meat9() { mood(-9); ui.dialog('Пуговица в супе', 'В общей кастрюле нашли пуговицу. Потом вторую. Потом нагрудный карман с пропуском на имя Анатолия. Обедать сегодня не будут. Завтра тоже.', [['Похоронить кастрюлю', () => { st().meat = 0; mood(4); say('Кастрюлю несли вчетвером. Анатолия помянули', ''); }], ['Сказать, что это кабан Анатолий', () => { if (lead(.35)) { mood(6); say('Поверили. Кабану поставили крест', 'good'); } else { mood(-5); say('Не поверили. И смотрят на тебя, когда ты ешь', 'bad'); } }]]); },
  bus9() { mood(4); ui.dialog('Открытка с маршрута', 'Автобус, который ты им отдал, доехал до моря. На открытке все машут, даже водитель, а ему бы за руль держаться. Внутри конверта сложены подарки.', [['Поставить на полку', () => R.give([['tokens', 25], ['honey', 2], ['parts', 2]])]]); },
});

// ---------- завал на дороге ----------
function untrap() { if (!trap) return; const o = trap.m; trap = null; Capers.clearOut(o); }
function spring(sur) { const t = trap; if (!t) return; X.band(t.x + 5, t.z + 5, 3 + min(2, floor(day() / 8))); if (sur) for (const m of X.men) if (m.f === 'band' && dist(m, t) < 14) { m.hp *= .55; m.cd = 4; } untrap(); }

// ---------- ничейная ярмарка ----------
const HAG = [['Поменять лом на патроны (12 → 14)', () => R.pay({ scrap: 12 }) ? R.give([['ammo9', 14]]) : say('Мало лома', 'bad')], ['Купить аптечку за 14 жет.', () => R.pay({ tokens: 14 }) ? R.give([['medkit', 1]]) : say('Мало жетонов', 'bad')], ['Сдать десять банок за 28 жет.', () => R.pay({ can: 10 }) ? R.give([['tokens', 28]]) : say('Мало банок', 'bad')], ['Послушать, что говорят', () => { const k = pick(Object.keys(D.FACTIONS)); rel(k, 3); R.S.d.know += 2; say(`«${pick(['Гарнизон спорит с Вольницей, кто первый перестал стрелять', 'У кузнеца новая рука. Не его', 'Кто-то продаёт карту. Не бери. Или бери'])}»`, 'good'); }]];
function pitch() { const h = X.hero, p = Capers.spot(clamp(h.x + (random() - .5) * 120, -W.HALF + 60, W.HALF - 60), clamp(h.z + (random() - .5) * 120, -W.HALF + 60, W.HALF - 60), 5, 60); d.fair = day() + 9; if (!p || X.zoneAt(p.x, p.z)) return; const m = Capers.put('market', p.x, p.z, 4); if (!m) return; for (const n of W.nodes.values()) if (hypot(n.x - m.x - 3, n.z - m.z - 3) < 10) W.hideNode(n); const K = Object.keys(D.FACTIONS).slice(0, 4), L = K.map((k, i) => X.man({ ...face('', i % 2, ['#7a6a3a', '#3f5a74', '#7a3a34', '#4a6a4a'][i]), model: i % 2 ? 'hero_f' : 'hero_m', x: m.x + sin(i * 1.57) * 4.4, z: m.z + cos(i * 1.57) * 4.4, f: 'free', n: C.who(k).n, hp: 160, safe: 1, stay: 1, fair: 1 })); fair = { x: m.x, z: m.z, m, L, until: now() + 16 }; ui.banner(['Ничейная ярмарка', 'Здесь не стреляют', 'Выстрелишь: против тебя будут все сразу', '#ffc233']); }
function fold() { if (!fair) return; for (const m of fair.L) if (X.men.includes(m)) X.drop(m); Capers.clearOut(fair.m); fair = null; }

// ---------- камера ----------
const rare = e => e.kind && D.DEAD[e.kind] && !d.pics.includes(e.kind) && !e.dead;
function snap(e) { d.pics.push(e.kind); const n = 10 + d.pics.length * 3, all = Object.keys(D.DEAD).length; X.snd('ui'); X.flash(X.hero.x, 2, X.hero.z); e.slow = 2; R.give([['tokens', n]]); R.S.d.know += 2; R.xp(30); say(`«${D.DEAD[e.kind].n}», разворот на две полосы. Снято видов: ${d.pics.length} из ${all}`, 'good'); if (d.pics.length === 6) { mood(5); ui.dialog('Обложка', 'Твой снимок на обложке. Подпись: «Он смотрел на меня, как на еду. Но с уважением». Редактор прислал премию и просит моделей поживее.', [['Повесить на стену', () => R.give([['tokens', 60], ['cell', 2]])]]); } }

// ---------- руины ----------
let derel = [], derelN = 0; const ruins = f => { if (derelN !== W.nodes.size) { derelN = W.nodes.size; derel = [...W.nodes.values()].filter(n => /^derel/.test(n.name)); } let b = null, k = 4.6; for (const n of derel) if (!n.gone && R.S.gone[n.id] != null && !(d.ruin[n.id] > day())) { const q = dist(n, f); if (q < k) { k = q; b = n; } } return b; };
function strip(n) { X.hero.noise = max(X.hero.noise, 14); X.busy(2.2, 'Build', n.x, n.z); X.after(2.1, () => { d.ruin[n.id] = day() + 8; const k = 1 + R.S.sk.craft * .15; R.give([['brick', round((3 + random() * 4) * k)], ['scrap', round((2 + random() * 3) * k)], ...(random() < .3 ? [['metal', 1]] : [])]); for (let i = 0; i < 12; i++) X.puff(n.x + (random() - .5) * 3, 1 + random(), n.z + (random() - .5) * 3, { life: 1.6, size: .6, grow: 1.6, vy: .6, a: .4, col: [.6, .56, .5] }); X.snd('crash', .5); if (random() < .16) { if (random() < .5 && R.hasBase()) ui.dialog('Под завалом', 'Стучат. Ритмично, «Спартак — чемпион». Под плитой человек, консервы и девять лет без новостей.', [['Вытащить', () => { R.join(R.newcomers(1)); mood(3); }], ['Рассказать новости через щель', () => { say('Попросил завалить обратно', ''); }]]); else { for (let i = 0; i < 3; i++) { const p = X.free(n.x, n.z, 5); if (p) X.spawn(p.x, p.z, 'zombie_m').seen = 9; } say('Под плитой кто-то был. И остался недоволен', 'bad'); } } }); }

// ---------- багажники ----------
/** Любую машину у дороги обыскивают раз в двенадцать дней. Почти в половине пусто, в некоторых ещё сидит хозяин */
const CARS = /^(car_|wr_(burnt|crush|flip|bus))/, boxKey = e => `${W.REG}|${round(e.x)},${round(e.z)}`;
function cars(f) { let b = null, k = 1.9; W.entries(f.x, f.z, 3.6, e => { if (e.k === 0 || !CARS.test(e.b.name) || d.box[boxKey(e)] > day()) return; const q = hypot(e.x - f.x, e.z - f.z) - (/bus|truck/.test(e.b.name) ? 1.8 : 1); if (q < k) { k = q; b = e; } }); return b && { e: b, q: k }; }
export function trunk(e) {
  const h = X.hero, K = Object.keys(d.box); if (K.length > 500) for (const q of K) if (d.box[q] <= day()) delete d.box[q]; d.box[boxKey(e)] = day() + 12; X.busy(.9, 'Gather', e.x, e.z);
  X.after(.8, () => {
    X.snd('clank', .5); R.xp(3); R.train('survival', 1); const v = random(); if (v < .08) { const p = X.free(e.x, e.z, 3), z = p && X.spawn(p.x, p.z, 'zombie_m'); if (z) { z.seen = 9; return say('В машине сидел хозяин. Он против обыска', 'bad'); } }
    if (v < .13) { h.noise = max(h.noise, 34); X.snd('horn', .7); return say('Сигнализация! Аккумулятор пережил всех, и теперь об этом знают все', 'bad'); }
    const L = v < .5 ? [] : R.roll(D.LOOT.trunk, 1.3 + R.S.sk.survival * .1); L.length ? R.give(L) : say(pick(D.TRUNK));
  });
}

// ---------- тихая зачистка ----------
/** Обыскан последний тайник дома: если за всё время не нашумел, хозяева отдадут главное */
export function searched(b) { if (!d || !still || still.b !== b.id || still.loud || b.owner || d.quiet.includes(b.id) || !b.spots.length || !b.spots.every(s => R.S.b[b.id].k.includes(s.i))) return; d.quiet.push(b.id); if (d.quiet.length > 60) d.quiet.shift(); R.xp(45); R.train('survival', 8); R.give([pick([['medkit', 1], ['tokens', 22], ['parts', 3], ['ammo9', 16]])]); say('Тихая зачистка: ни одна половица не скрипнула. В тайнике было кое-что ещё', 'good'); }

// ---------- музыка в машине ----------
/** Колонки: вторая половина гудка. Толпа идёт за машиной, набег тоже */
export function tune() { const c = X.hero.car; if (!c?.up?.loud) return false; loud = !loud; say(loud ? 'Колонки орут. Все мёртвые в округе узнали припев' : 'Тишина. Мёртвые разочарованы', loud ? 'good' : ''); return true; }

export function near(c, f) {
  if (!d || !afoot()) return; const h = X.hero; if (mail && !mail.dead && X.foes.includes(mail) && dist(mail, f) < 2) c(-3, { t: 'Взять письмо', x: mail.x, z: mail.z, do: () => { mail.mail = 2; X.busy(.6, 'Gather', mail.x, mail.z); letter(); } });
  const car = cars(f); if (car) c(max(.05, car.q) + .1, { t: 'Обыскать машину', x: car.e.x, z: car.e.z, do: () => trunk(car.e) });
  if (d.cam) for (const e of X.foes) { const q = dist(e, h); if (q < 9 && q > 2.5 && rare(e) && W.clear(h.x, h.z, e.x, e.z)) c(1.2, { t: 'Снять', x: e.x, z: e.z, do: () => snap(e) }); }
  if (trap && dist(trap, f) < 22 && dist(trap, f) > 2) c(1.4, { t: 'Обойти засаду', x: trap.x, z: trap.z, do: () => { R.xp(40); spring(true); say('Зашёл со спины. Они как раз спорили, кто сидит в кустах', 'good'); } });
  if (fair && dist(fair, f) < 4.4) c(-4, { t: 'Прилавок', x: fair.x, z: fair.z, do: () => ui.dialog('Ничейная ярмарка', 'Четыре клана торгуют с одного стола и делают вид, что не узнают друг друга. На столбе табличка: «СТРЕЛЯТЬ НЕЛЬЗЯ. КУСАТЬСЯ ТОЖЕ».', [...HAG.map(q => [q[0], q[1], '']), ['Отойти']]) });
  const n = ruins(f); if (n) c(1.1, { t: 'Разобрать руины', x: n.x, z: n.z, do: () => strip(n) });
}
export const marks = () => !d ? [] : [...(trap ? [{ x: trap.x, z: trap.z, c: '#e0503c' }] : []), ...(fair ? [{ x: fair.x, z: fair.z, c: '#ffc233' }] : [])];
export function step(dt) {
  if (!d) return; const h = X.hero, c = h.car; if (mail) { if (!X.foes.includes(mail) || mail.dead) { if (mail.mail === 1) say('Письмо намокло. Прочесть можно только «Дорогая» и «никогда»', 'bad'); mail = null; } else if (mail.hp >= mail.hp0) { mail.seen = 0; mail.cd = 1; } }
  if (trap) { const q = dist(trap, h); if (now() > trap.t || q > 170) untrap(); else if (c ? q < 9 : q < 5) { if (c) { c.hp = max(5, c.hp - 18); X.snd('crash', .6); } say(c ? 'Шипы! Засада!' : 'Засада!', 'bad'); spring(false); } }
  if (fair) { if (h.noise > 18 && dist(fair, h) < 26 && !X.foes.some(e => dist(e, h) < 16)) { for (const k in D.FACTIONS) rel(k, -14); X.band(fair.x + 5, fair.z + 5, 4); say('Ты выстрелил на ничейной земле. Теперь против тебя все сразу', 'bad'); fold(); } else if (now() > fair.until && dist(fair, h) > 45) fold(); }
  if (!c) loud = false; if (loud && (tk -= dt) < 0) { tk = 1.1; X.snd('horn', .16); X.puff(c.x, 2.2, c.z, { life: .8, size: .3, grow: .8, vy: 1.2, a: .5, col: [1, .8, .3] }); for (const e of X.foes) if (!e.boss && dist(e, h) < 85) { e.seen = max(e.seen || 0, 4); e.go = { x: h.x, z: h.z }; } }
  const b = afoot() && W.buildingAt(h.x, h.z); if (!b) still = null; else if (still?.b !== b.id) still = { b: b.id, loud: false }; else if (h.noise > 8.5) still.loud = true;
}
export function dawn() { if (!d) return; if (day() >= d.fair && day() > 4 && !W.FAR && !fair) pitch(); for (const k in d.ruin) if (d.ruin[k] <= day()) delete d.ruin[k]; }

// ---------- вечера в посёлке ----------
const HINT = [['левша', 'Бокал держит в левой', 'Бокал держит в правой'], ['не местный', 'Спрашивает, где тут баня', 'Ругает баню со знанием дела'], ['голодный', 'Ест третью порцию', 'Ковыряет салат']];
Object.assign(Care.STORY, {
  masks: [() => base(R.S) && spare().length > 3 && random() < .4, () => {
    const L = mix(spare()).slice(0, 3), g = floor(random() * 4), H = mix(HINT).slice(0, 2), M = mix(['Заяц', 'Доктор', 'Самовар', 'Генерал']), T = i => i === g ? H.map(q => q[1]) : i === (g + 1) % 4 ? [H[0][1], H[1][2]] : i === (g + 2) % 4 ? [H[0][2], H[1][1]] : H.map(q => q[2]);
    ui.dialog('Карнавал масок', `Все в масках. Гостей на одного больше, чем приглашали. Известно: чужой ${H[0][0]} и ${H[1][0]}. До полуночи одна попытка.\n\n${M.map((m, i) => `${m}: ${T(i).join('. ').toLowerCase()}.`).join('\n')}`, M.map((m, i) => [`Маску долой: ${m}`, () => { if (i === g) { R.xp(90); mood(8); R.give([['tokens', 30]]); say('Под маской лазутчик. Под второй маской тоже он. Аплодисменты', 'good'); } else { const v = min(30, floor((st().tokens || 0) * .2)); st().tokens = max(0, (st().tokens || 0) - v); mood(-3); say(`Под маской ${L[i % 3].n}. Чужой ушёл через кухню и прихватил ${v} жет.`, 'bad'); } }, '']));
  }],
  ragu: [() => base(R.S) && (R.num('kettle') || R.num('cookoff')) > 0, () => {
    const Q = [['Хрустит, пахнет лесом, смотрит на тебя', 'Грибы', ['Редька', 'Пуговицы']], ['Мягкое, сладкое, когда-то было гордым', 'Репа', ['Гриб', 'Подмётка']], ['Жуётся долго. Повар отводит глаза', 'Ремень', ['Говядина', 'Ремень повара']], ['Солёное. Слеза или рыба', 'Рыба', ['Слеза повара', 'Сапог']]], S = mix(Q).slice(0, 3); let i = 0, k = 0; const f = spare()[0];
    const go = () => { if (i >= 3) { const ok = k >= 2; if (ok) { mood(5); R.xp(60); R.S.h.hun = 100; } else mood(2); return ui.dialog('Правда о рагу', ok ? `Угадано ${k} из 3. Проигравший узнаёт полный состав и выходит подышать. Надолго.` : `Угадано ${k} из 3. Повар наклоняется и шепчет тебе состав. Ты больше не прежний.`, [['Добавки', () => { }], ['Воды']]); } const q = S[i], A = mix([q[1], ...q[2]]); ui.dialog(`Что в рагу, ложка ${i + 1}`, `Глаза завязаны, соперник ${f ? f.n : 'Клавдия'} сопит рядом. ${q[0]}.`, A.map(a => [a, () => { i++; if (a === q[1]) k++; go(); }, ''])); }; go();
  }],
  truce: [() => base(R.S) && (R.S.day - 1) % 7 < 2 && R.S.day > 7, () => {
    const g = pick(Object.keys(D.FACTIONS)), n = C.who(g).n; ui.dialog('Перемирие на праздник', `Смена времени года. За одним столом сидят те, кто вчера стрелял. Оружие сдали в бочку на входе. Почти всё. ${n} садятся как-то очень прямо, будто в штанине что-то есть.`, [['Шепнуть: «Ваш хлеб торчит»', () => { rel(g, 8); mood(6); say('Покраснели, сдали обрез в бочку. Стол смеялся, но тихо', 'good'); }], ['Накрыть богато (20 банок)', () => { if (!R.haul({ can: 20 })) return say('На богато не хватает', 'bad'); for (const k in D.FACTIONS) rel(k, 7); mood(8); say('Ели, пели, никто никого не застрелил. Рекорд края', 'good'); }], ['Обыскать всех на входе', () => { for (const k in D.FACTIONS) rel(k, -3); R.give([['ammo9', 20], ['machete', 1]]); say('В бочке теперь три обреза, шашка и вилка с зазубринами', ''); }], ['Поставить свою бочку с вином', () => { if (random() < .7) { for (const k in D.FACTIONS) rel(k, 5); mood(5); say('Утром никто не помнил, из-за чего воевали', 'good'); } else { mood(-4); say('Утром все вспомнили. И добавили новое', 'bad'); } }]]);
  }],
  puga: [() => base(R.S) && R.num('scarecrow') > 0 && Season.now() === 1, () => ui.dialog('Конкурс чучел', 'Осень, урожай, соседи прислали жюри. Чучело соперников похоже на тебя. Сильно.', [['Страшное: из бронежилета и зубов', () => { R.S.raid = max(R.S.raid, day() + 2); mood(4); say('Первое место. Вороны переехали в соседний район, мертвецы второй день обходят поле', 'good'); }], ['Смешное: копия судьи', () => { if (random() < .5) { mood(9); say('Судья смеялся. Потом понял. Потом опять смеялся', 'good'); } else { mood(3); say('Судья не смеялся. Приз зрительских симпатий, шёпотом', ''); } }], ['Настоящее: встать самому', () => { R.time(3); if (random() < .6) { R.give([['tokens', 25]]); mood(5); say('Три часа не моргал. «Как живое», — сказало жюри', 'good'); } else { R.S.h.hp = max(10, R.S.h.hp - 6); say('Ворона села на голову. Ты держался. Она не держалась', 'bad'); } }]])],
  hostage: [() => base(R.S) && spare().length > 2 && Object.keys(STATES).some(k => States.war(k)), () => {
    const id = pick(Object.keys(STATES).filter(k => States.war(k))) || Object.keys(STATES)[0], T = STATES[id], f = pick(spare()), pr = 25 + R.S.folk.length, J = Care.state().d.jail, gone = t => { const i = R.S.folk.indexOf(f); if (i >= 0) R.S.folk.splice(i, 1); R.H.lost(f, 'Плен'); mood(-8); R.H.sync(); say(t, 'bad'); }, back = t => { f.fr = min(100, (f.fr || 0) + 40); mood(5); R.H.sync(); say(t, 'good'); }; if (!f) return;
    ui.dialog('Заложник', `${T.n} взяли в плен: ${f.n}. На записке отпечаток большого пальца и список продуктов. «Меняем на ${pr} жетонов или на равноценного».`, [[`Заплатить ${pr}`, () => { if (!R.haul({ tokens: pr })) return say('Столько нет. Ждут до вечера', 'bad'), gone(`${f.n}: обмена не вышло`); back(`${f.n} дома. Поправляется на глазах: там плохо кормили`); }], ...(J?.length ? [[`Обменять на бандита из клетки: ${J[0].n}`, () => { J.shift(); back(`Обмен на мосту, как в кино. ${f.n} дома. Бандит просился остаться`); }]] : []), ['Вытащить силой', () => { if (random() < .4 + min(.35, States.might() * .01)) { R.xp(110); back(`Ночь, верёвка, чужие штаны на заборе. ${f.n} дома`); } else gone(`Не вышло. ${f.n} остаётся в их книге памяти, а не в нашей`); }], ['Поторговаться', () => { if (lead(.5) && R.haul({ tokens: round(pr / 2) })) back('Сошлись на половине и мешке картошки'); else gone('Доторговались'); }]], f);
  }],
});
export const state = () => ({ d, mail, trap, fair, still, loud }), acts9 = { letter, pitch, spring, snap }, check = () => !!D.DEAD.postman && !!D.MODS.loud;
