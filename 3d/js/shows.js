// Большой досуг: армрестлинг, своя группа, театр, кулинарный поединок, наколки, настольная ролевая, страшилки у костра.
// Состояние в S.d.sh = { tat, band, arm, night }. Кнопки у построек и «уже было» живут в fun.js (Fun.extend), тексты в data.js
import * as D from './data.js';
import * as R from './game.js';
import * as ui from './ui.js';
import * as Fun from './fun.js';
import * as Flesh from './flesh.js';

const { hypot, sin, cos, min, max, floor, random, round, ceil } = Math, dist = (a, b) => hypot(a.x - b.x, a.z - b.z), pick = L => L[random() * L.length | 0], mix = L => [...L].sort(() => random() - .5), $ = id => document.getElementById(id);
let X, d; const now = () => R.S.day * 24 + R.S.t, mood = n => { R.S.morale = max(0, min(100, R.S.morale + n)); }, who = () => R.S.folk.length ? pick(R.S.folk) : { n: 'Дед Митяй' };
/** Зрители рассаживаются дугой перед постройкой */
const crowd = (o, r, n = 12, clip = 'Idle', t = 60) => { const L = Fun.mates(90).slice(0, n); L.forEach((m, i) => { const row = i / 6 | 0, a = o.p.a + (i % 6 - 2.5) * .2; m.fest = { x: o.x + sin(a) * (r + row * 1.2), z: o.z + cos(a) * (r + row * 1.2), t, clip }; }); return L; }, home = () => { for (const m of Fun.mates(120)) m.fest = null; };

// ---------- армрестлинг ----------
let arm = null; export const wrestling = () => arm;
function table(o) { const f = who(), k = .8 + random() * .5; ui.dialog('Армрестлинг', `${f.n} кладёт локоть на стол. Стол вздыхает.\n\n«${k > 1.1 ? 'Я этой рукой трактор из болота вытащил' : k > .95 ? 'Только не хнычь потом' : 'Давай быстрее, у меня суп'}». Ставка 10 жетонов. Жми «Дави!» как можно чаще, на рывке соперника не останавливайся.`, [['Давить', () => R.pay({ tokens: 10 }) ? start(o, f, k) : ui.msg('Нужно 10 жетонов', 'bad'), 'pri'], ['У меня локоть']], f.look ? f : undefined); }
export function start(o, f, k) { arm = { o, f, k, p: .5, t: 0, pull: 2, wait: 1 }; const e = $('skill'); e.hidden = false; e.innerHTML = '<p>Локти на стол…</p><div class="mt arm"><i></i><b></b></div><button class="btn pri">Дави!</button>'; e.querySelector('button').onpointerdown = q => { q.preventDefault(); push(); }; }
export function push() { if (!arm || arm.wait > 0) return; arm.p += .034 * (1 + min(8, R.S.sk.melee) * .05 + R.gear('dmg') * .3); X.snd('step', .3); }
function wrestle(dt) {
  const g = arm; if (!g) return; const h = X.hero, e = $('skill'); h.busy = max(h.busy, .2); if (R.S.h.hp <= 0 || X.foes.some(q => q.seen > 0 && dist(q, h) < 5)) { arm = null; e.hidden = true; return ui.msg('Руки понадобились для другого', 'bad'); } if (g.wait > 0) { if ((g.wait -= dt) <= 0) e.querySelector('p').textContent = 'ДАВИ!'; return; }
  g.t += dt; if ((g.pull -= dt) < 0) { g.pull = 2.2 + random() * 1.6; g.hot = .8; e.querySelector('p').textContent = pick([`${g.f.n} рычит!`, 'Рывок! Держись!', 'Стол трещит!']); } if ((g.hot -= dt) < 0 && g.hot > -.1) e.querySelector('p').textContent = g.p > .6 ? 'Пошла, пошла!' : g.p < .35 ? 'Рука уходит…' : 'ДАВИ!'; g.p -= dt * (g.hot > 0 ? .3 : .13) * g.k; e.querySelector('.mt i').style.width = e.querySelector('.mt b').style.left = max(0, min(1, g.p)) * 100 + '%';
  if (g.p >= 1 || g.p <= 0 || g.t > 25) { const win = g.p > .5; arm = null; e.hidden = true; R.train('melee', win ? 14 : 6); d.arm += win; const got = win ? R.purse(20 + g.k * 6) : 0; if (win) { R.xp(20); mood(1); X.snd('good'); } h.A.do(win ? 'Cheer' : 'Sad', { full: true }); ui.dialog(win ? 'Рука легла!' : 'Стол победил', win ? `${g.f.n} разглядывает свою ладонь, как чужую. Выигрыш ${got} жетонов. Всего побед: ${d.arm}.` : `${g.f.n} держит твою руку на столе ещё секунду. Для воспитания.`); }
}

// ---------- группа ----------
function band(o) {
  const b = d.band; if (!b) { if (R.S.folk.length < 3) return ui.msg('Группа из одного человека это крик о помощи. Нужны трое жителей', 'bad'); const L = mix(R.S.folk).slice(0, 3), N = mix(D.BANDNAMES).slice(0, 3); return ui.dialog('Своя группа', `Нашлись трое: ${L.map((f, i) => `${f.n} (${D.BANDROLE[i]})`).join(', ')}. Играть не умеют, зато громко. Осталось самое сложное: название.`, [...N.map((n, i) => [`«${n}»`, () => { d.band = { n, L: L.map(f => f.n), sk: 0, fame: 0, rep: 0, gig: 0, tour: 0 }; X.snd('tune'); R.xp(30); ui.msg(`Группа «${n}» основана. Поссорятся в среду`, 'good'); }, i ? '' : 'pri']), ['Тишина дороже']]); }
  const lost = b.L.filter(n => !R.S.folk.some(f => f.n === n)); if (lost.length && R.S.folk.length >= 3) { b.L = b.L.map(n => lost.includes(n) ? (R.S.folk.find(f => !b.L.includes(f.n)) || who()).n : n); b.sk = floor(b.sk * .8); ui.msg(`Состав сменился: ${b.L.join(', ')}. Фанаты негодуют`, ''); }
  if (b.sk > 3 && now() > (b.row || 0) && random() < .35) return row(o, b);
  const T = (t, h) => t > now() ? ` (через ${ceil(t - now())} ч)` : '';
  ui.dialog(`«${b.n}»`, `Состав: ${b.L.map((n, i) => `${n}, ${D.BANDROLE[i]}`).join('; ')}.\n\nСыгранность ${b.sk}, слава ${b.fame}.`, [[`Репетиция${T(b.rep)}`, () => b.rep > now() ? ui.msg('Соседи попросили перерыв. С вилами', '') : jam(o, 0), 'pri'], [`Концерт, после 17:00${T(b.gig)}`, () => b.gig > now() ? ui.msg('Голос сел, барабан встал. Завтра', '') : R.S.t < 17 && R.S.t > 3 ? ui.msg('Рок днём запрещён законом жанра. Приходи после пяти', '') : program(o)], [`Гастроли, нужна слава 20${T(b.tour)}`, () => tour(b)], ['Распустить', () => { d.band = null; ui.msg('Группа распалась. Каждый записывает сольник', ''); }, 'bad']]);
}
/** Ссора в группе: выбор меняет сыгранность, славу или состав */
function row(o, b) {
  b.row = now() + 40; const q = pick(D.ROWS), i = random() * 3 | 0, n = b.L[i], m = b.L[(i + 1) % 3], end = (t, sk, fame, mor) => { b.sk = max(0, b.sk + sk); b.fame = max(0, b.fame + fame); mood(mor); ui.dialog(`«${b.n}»`, `${t}

Сыгранность ${b.sk}, слава ${b.fame}.`, [['К группе', () => band(o)]]); };
  ui.dialog('Творческий кризис', q.t.replaceAll('{a}', n).replaceAll('{b}', m), [...q.a.map(([t, r, sk, fame, mor]) => [t, () => end(r.replaceAll('{a}', n).replaceAll('{b}', m), sk, fame, mor), '']), [`Выгнать: ${n}`, () => { const f = R.S.folk.find(f => !b.L.includes(f.n)); if (!f) return end('Заменить некем. Помирились из безысходности.', 1, 0, 0); b.L[i] = f.n; end(`${n} уходит и хлопает дверью. Двери у сцены нет, пришлось изобразить. На замену ${f.n}.`, -4, 3, -2); }, 'bad']]);
}
/** Чего хочет зал, видно по посёлку: в тоске душевного, при угрозе громкого, в хорошие дни матерного */
export const taste2 = () => R.S.morale < 45 ? 0 : (R.S.raid - R.S.day) < 2 ? 1 : 2;
function program(o) { ui.dialog('Что играем?', `${D.CROWD[taste2()]}

Угадаешь с программой, и слава вырастет вдвое.`, [...D.GENRES.map((g, i) => [g, () => jam(o, 1, i), '']), ['Мы ещё не распелись']]); }
function jam(o, gig, set = -1) {
  const b = d.band, h = X.hero; if (gig) { b.gig = now() + 20; crowd(o, 4.6, 14, 'Dance', 45); } else b.rep = now() + 10; const L = D.RIFF.slice(0, gig ? 6 : 4);
  Fun.mini({ n: L.length, speed: 1.1 + gig * .3, w: .2 + min(.16, b.sk * .004), time: 4, btn: 'Аккорд', text: i => L[i], hit: q => { h.noise = 22; X.snd(q ? 'tune' : 'bad', .5); X.float(o.x + random() * 2 - 1, X.floorY(o.x, o.z) + 2.6, o.z, q > .6 ? '♪♫♪' : q ? '♪' : 'БДЫЩ', q ? '#ffd98a' : '#ff8a5a', 1.2); }, end: (sum, ok) => {
    if (!gig) { b.sk += ok + 1; mood(1); return ui.msg(ok > 2 ? `Сыгранность ${b.sk}. Почти музыка` : `Сыгранность ${b.sk}. Кот ушёл из дома`, 'good'); } home(); const good = ok > 3, hit = set === taste2(); if (gig && random() < .3 && R.S.day > 3) for (let i = 0; i < 3; i++) { const p = X.free(o.x, o.z, 24); if (p) X.spawn(p.x, p.z, 'zombie_m').seen = 12; } if (good) { const k = R.purse(6 + b.sk * .6 + sum * 3 + min(40, b.fame * .3)); b.fame += (4 + ok) * (hit ? 2 : 1); mood(5); R.xp(40); X.snd('good'); ui.dialog('Концерт', `Публика требовала ещё. Потом требовала поесть. Собрали ${k} жетонов, слава ${b.fame}.${hit ? ' С программой попали в самое сердце.' : ' Программа, правда, была мимо кассы.'}`); } else { b.fame = max(0, b.fame - 2); mood(-1); R.S.stock.scrap = (R.S.stock.scrap || 0) + 8; ui.dialog('Концерт', 'На сцену летели бутылки, сапог и один зуб. Критики хвалят за честность. На склад сдали 8 лома.'); } } });
}
function tour(b) { if (b.fame < 20) return ui.msg(`Вас знают только здесь. Слава ${b.fame} из 20`, 'bad'); if (b.tour > now()) return ui.msg('Группа ещё не вернулась. Морально', ''); const K = Object.keys(R.S.rel).filter(k => D.FACTIONS[k]); if (!K.length) return; b.tour = now() + 72; const k = pick(K), n = round(20 + min(100, b.fame * .8)); R.S.rel[k] = min(100, R.S.rel[k] + 8); R.S.stock.tokens = (R.S.stock.tokens || 0) + n; mood(2); R.xp(50); ui.dialog('Гастроли', `«${b.n}» съездили к соседям: ${D.FACTIONS[k].n}. Там плакали, подпевали и украли барабан. Потом вернули с запиской.\n\nОтношения +8, на склад ${n} жетонов.`); }

// ---------- театр ----------
function theatre(o) { if (R.S.folk.length < 2) return ui.msg('Моноспектакль без зрителей у тебя и так каждый день. Нужны двое жителей', 'bad'); ui.dialog('Большой, но не очень', 'Афиша написана от руки. Гардероб есть, вешалок нет. Что даём?', [...D.PLAYS.map((p, i) => [`«${p.n}»${d.runs[i] ? `, показов: ${d.runs[i]}` : ', премьера'}`, () => casting(o, p, i), i ? '' : 'pri']), ['Закрыть сезон']]); }
/** Главная роль: звезда растёт от показа к показу, а заезженная пьеса приедается */
let lead = null; const lv = n => min(3, floor((d.star[n] || 0) / 3));
function casting(o, p, i) { const L = [...R.S.folk].sort((a, b) => (d.star[b.n] || 0) - (d.star[a.n] || 0)), C = [...L.slice(0, 2), ...mix(L.slice(2)).slice(0, 1)]; ui.dialog('Кто в главной роли?', 'Суфлёр болен. Режиссёр здоров, что ещё хуже.', [...C.map(f => [`${f.n}, ${D.STARS[lv(f.n)]}`, () => { lead = { n: f.n, i }; gather(o, p); }, '']), ['Отменить']]); }
/** Под открытым окном мир стоит, поэтому зал собирается до первой сцены */
function gather(o, p) { Fun.used(o, 22); crowd(o, 4.6, 12, 'Idle', 400); ui.msg('Третий звонок. Зал рассаживается, семечки наготове', ''); X.after(5, () => X.foes.some(e => e.seen > 0 && dist(e, X.hero) < 14) ? (home(), ui.msg('Спектакль отменён: мертвецы пришли без билетов', 'bad')) : act(o, p)); }
export function act(o, p, i = 0, sum = 0) {
  const s = p.S[i];
  if (!s) { home(); let more = ''; if (lead) { const q = lead, l = lv(q.n), old = d.runs[q.i] || 0; lead = null; d.runs[q.i] = old + 1; const was = sum; sum = max(0, sum + l - min(3, floor(old / 2))); d.star[q.n] = (d.star[q.n] || 0) + (was > 2 ? 2 : 1); more = `\n\n${q.n}: ${D.STARS[lv(q.n)]}.${lv(q.n) > l ? ' Просит отдельную гримёрку. Гримёрки нет вообще.' : ''}${old > 1 ? ' Пьесу уже знают наизусть и подсказывают из зала.' : ''}`; } const n = Fun.mates(90).length, k = sum > 1 ? R.purse(sum * 2 + min(20, n * 2)) : 0; mood(sum); R.xp(20 + sum * 6); R.train('leader', sum * 2); X.snd(sum > 3 ? 'good' : 'tune'); return ui.dialog(sum > 4 ? 'Триумф' : sum > 2 ? 'Тёплый приём' : 'Провал', (sum > 4 ? 'Зал стоял. Стульев не хватило, но всё равно приятно.' : sum > 2 ? 'Хлопали. Кто-то проснулся и хлопал громче всех.' : 'Критика разгромная: «Мертвецы хотя бы стараются».') + (sum > 1 ? `\n\nКасса ${k} жетонов, настроение +${sum}.` : '') + more); }
  ui.dialog(`«${p.n}», сцена ${i + 1}`, s[0], s.slice(1).map(([a, r, q]) => [a, () => { X.hero.A.do('Talk'); ui.dialog(q > 1 ? 'Аплодисменты' : q ? 'Шёпот в зале' : 'Кашель', r, [['Дальше', () => act(o, p, i + 1, sum + q)]]); }, '']));
}

// ---------- кухня ----------
function kitchen(o) { const F = D.FOODS.filter(k => R.count(k)), n = F.reduce((a, k) => a + R.count(k), 0); if (n < 3) return ui.msg('Нужно хотя бы три продукта с собой: из воздуха готовит только критик', 'bad'); const j = pick(D.JUDGES), f = who(); ui.dialog('Кулинарный поединок', `Судья сегодня ${j.n}. ${j.t}\n\nСоперник ${f.n} уже точит нож. О луковицу. Положи в кастрюлю три продукта.`, [['Готовить', () => choose(o, j, f, []), 'pri'], ['Я на диете']]); }
export function choose(o, j, f, L) { if (L.length > 2) return cook(o, j, f, L); const F = D.FOODS.filter(k => R.count(k) > L.filter(q => q === k).length).slice(0, 9); ui.dialog(`Продукт ${L.length + 1} из 3`, `${j.t}${L.length ? `\n\nВ кастрюле: ${L.map(k => ui.name(k).toLowerCase()).join(', ')}` : ''}`, F.map(k => [`${ui.name(k)}, есть ${R.count(k)}`, () => choose(o, j, f, [...L, k]), ''])); }
export const taste = (j, L) => L.reduce((a, k) => a + (j.like.includes(k) ? 2 : j.hate.includes(k) ? -2 : .5), 0) + (new Set(L).size === 3 ? 1 : 0);
function cook(o, j, f, L) {
  for (const k of L) R.take(k, 1); Fun.used(o, 18); Fun.mini({ n: 3, speed: 1.25, w: .28, btn: 'Мешай', text: i => ['Обжарить, а не сжечь', 'Посолить. Один раз!', 'Снять с огня вовремя'][i], hit: q => { X.snd(q ? 'good' : 'bad', .4); X.puff(o.x + 1, X.floorY(o.x, o.z) + 1.4, o.z, { life: 1.4, size: .4, grow: 1.2, vy: 1, a: .5, col: q ? [.9, .9, .9] : [.15, .14, .13] }); }, end: sum => {
    const me = max(0, taste(j, L) + sum * 1.6), op = 3.5 + random() * 4, win = me > op, got = win ? R.purse(30) : 0; if (win) { mood(3); R.xp(40); R.S.h.hun = min(100, R.S.h.hun + 30); X.snd('good'); } ui.dialog(win ? 'Победа на кухне' : 'Второе место из двух', `${j.n}: «${win ? pick(['Язык проглотил. Верните', 'Это лучше, чем до конца света', 'Добавки. Молча']) : taste(j, L) < 2 ? 'Я просил о другом. Я ведь просил' : 'Съедобно. Больше ни слова'}».\n\nТы ${me.toFixed(1)}, ${f.n} ${op.toFixed(1)}.${win ? ' Приз ' + got + ' жетонов.' : ' Любил судья: ' + j.like.map(k => ui.name(k).toLowerCase()).join(', ') + '.'}`); } });
}

// ---------- наколки ----------
export const PRICE = 25;
function salon() {
  const T = d.tat, L = Object.entries(D.TATS).filter(([k]) => !T.includes(k)); const B = [['Подстричься, 10 жетонов', barber, '']]; ui.dialog('Тату-салон «Боль»', `${T.length ? `На тебе: ${T.map(k => `${D.TATS[k].n.toLowerCase()} (${R.ripe(k) ? 'прижилась, ×1,5' : `приживётся через ${R.RIPE - (R.S.kills - d.tk[k])} убитых`})`).join(', ')}. ` : ''}Мастер протирает иглу рукавом. «Больно не будет», говорит он и отводит глаза. Цена ${PRICE} жетонов, места на трёх.`, [...B, ...(T.length < 3 ? L.map(([k, q]) => [`${q.n}: ${q.t}`, () => ink(k), '']) : []), ...T.map(k => [`Свести «${D.TATS[k].n}», 10 жетонов`, () => { if (!R.pay({ tokens: 10 })) return ui.msg('Нужно 10 жетонов', 'bad'); d.tat = d.tat.filter(q => q !== k); d.told = d.told.filter(q => q !== k); X.hurt(6); ui.msg('Свели. Вместе с куском воспоминаний', ''); }, 'bad']), ['Я ещё чистый лист']]);
}
/** Парикмахер на полставки: причёска, цвет и бритьё */
export function cutHair(o) { const S = R.S; if (!R.pay({ tokens: 10 })) return ui.msg('Нужно 10 жетонов', 'bad'), false; Object.assign(S.look, o); Flesh.shave(); X.hero.A.tint = null; X.suit(); X.snd('item'); ui.msg('Готово. Уши на месте, оба', 'good'); return true; }
function barber() {
  const S = R.S, m = S.model === 'hero_f' ? 'hero_f' : 'hero_m', now = S.look.hair; ui.dialog('Стул парикмахера', 'Мастер меняет иглу на ножницы. «Стригу всех одинаково. Кривизна зависит от клиента». Бритьё входит в цену.', [...D.STY[m].filter(q => q[1] !== now).map(([n, h]) => [n, () => cutHair({ hair: h }), '']), ...(m === 'hero_m' ? [[S.look.beard ? 'Сбрить бороду' : 'Отпустить бороду', () => cutHair({ beard: !S.look.beard }), '']] : []), ['Другой цвет', () => ui.dialog('Краска', 'Банка без этикетки. Цвет узнаем вместе.', D.LOOK.hair.map((c, i) => [D.HUES[i], () => cutHair({ hairColor: c }), ''])), ''], ['Передумать']]);
}
export function ink(k) { if (d.tat.length > 2 || d.tat.includes(k)) return false; if (R.S.h.hp < 25) return ui.msg('Сначала подлечись: мастер не работает по полутрупам', 'bad'); if (!R.pay({ tokens: PRICE })) return ui.msg(`Нужно ${PRICE} жетонов`, 'bad'); d.tat.push(k); d.tk[k] = R.S.kills; X.busy(1.5, 'Hit', X.hero.x, X.hero.z); X.after(1.5, () => X.hurt(10)); X.snd('hurt', .5); R.xp(30); ui.dialog(D.TATS[k].n, `«${D.TATS[k].q}».\n\n${D.TATS[k].t}. Навсегда. Ну, пока не сведёшь.`); return true; }

// ---------- настольная ролевая ----------
function dnd(o) { ui.dialog('Стол настольщиков', 'За ширмой сидит Мастер. У него борода, кубик и власть. «Вы стоите перед…» «Мы сидим», поправляет кто-то. Партия на четыре комнаты, у героя три сердца.', [...D.ADV.map((a, i) => [a.n, () => { Fun.used(o, 20); room(a, 0, 3, 0); }, i ? '' : 'pri']), ['Я уже живу в такой']]); }
export function room(a, i, hp, win) {
  const r = a.R[i], b = min(4, floor(R.S.sk.leader / 2)); if (!r || hp <= 0) { const k = hp > 0 ? R.purse(8 + win * 5) : 0; R.xp(25 + win * 12); mood(hp > 0 ? 4 : 1); X.snd(hp > 0 ? 'good' : 'bad'); return ui.dialog(hp > 0 ? 'Партия пройдена' : 'Герой пал', hp > 0 ? `Мастер молчит. Потом хлопает. Приз ${k} жетонов из фонда на чипсы.` : 'Мастер торжественно рвёт листок персонажа. «Следующий будет бардом», говорит он с угрозой.'); }
  ui.dialog(`${a.n}, комната ${i + 1}`, `${r[0]}\n\nСердец: ${hp}.${b ? ` Бонус за лидерство +${b}.` : ''}`, r.slice(1).map(([t, dc, ok, no]) => [`${t} (нужно ${dc})`, () => { const q = 1 + floor(random() * 20), w = q === 20 || q > 1 && q + b >= dc; X.snd(w ? 'good' : 'bad', .5); ui.dialog(q === 20 ? 'Двадцать!!!' : q === 1 ? 'Единица. Ну конечно' : `Выпало ${q}${b ? ` + ${b}` : ''}`, w ? ok : no + ' Минус сердце.', [['Дальше', () => room(a, i + 1, hp - !w, win + w)]]); }, '']));
}

// ---------- страшилки ----------
function campfire() {
  const h = X.hero, S = R.S; if (S.t < 21 && S.t > 3 || d.night === S.day || (h.idle || 0) < 5 || h.busy > 0 || h.car || h.ride || h.hy > 1 || X.foes.some(e => dist(e, h) < 16) || !X.placed.some(o => o.p.id === 'fire' && dist(o, h) < 6)) return; const m = X.men.find(m => m.folk && dist(m, h) < 16); if (!m) return; d.night = S.day; if (random() < .4) return;
  ui.dialog('У костра', `${m.folk.n} подсаживается ближе и смотрит в огонь. «Хочешь историю? Не бойся, она короткая. Как у всех».`, [['Рассказывай', () => tale(pick(D.TALESF), m.folk), 'pri'], ['Я и так плохо сплю']], m.folk);
}
export function tale([n, P, end], f, i = 0) {
  if (P[i]) return ui.dialog(n, P[i], [[i < P.length - 1 ? '…' : 'Хватит', () => tale([n, P, end], f, i + 1)]], f?.look ? f : undefined); mood(2); R.train('leader', 4); if (f) f.fr = min(100, (f.fr || 0) + 5);
  if (end === 2) return R.give([['parts', 2], ['tokens', 5]]); if (end === 1) { const h = X.hero, p = X.free(h.x, h.z, 17); X.snd('scream', .35); if (p) { const e = X.spawn(p.x, p.z, 'zombie_f'); e.seen = 0; e.st = 'idle'; e.t = 12; e.a = Math.atan2(h.x - p.x, h.z - p.z); ui.msg('Костёр треснул. За деревьями кто-то стоит. И не дышит', 'bad'); } } else ui.msg('Все молчат. Кто-то подбросил дров и сел поближе', '');
}

let slow = 0; export function step(dt) { if (!d) return; wrestle(dt); if ((slow -= dt) < 0) { slow = 2; campfire(); for (const k of d.tat) if (R.ripe(k) && !d.told.includes(k)) { d.told.push(k); X.snd('good'); ui.msg(`«${D.TATS[k].n}» прижилась: действует в полтора раза сильнее`, 'good'); } } }
export function enter() { d = R.S.d.sh = { tat: [], band: null, arm: 0, night: 0, tk: {}, told: [], star: {}, runs: {}, ...R.S.d.sh }; for (const k of d.tat) d.tk[k] ??= R.S.kills; arm = null; }
export function init(ctx) { X = ctx; Fun.extend({ armtable: ['Армрестлинг', table], drums: ['Группа', band], theatre: ['Дать спектакль', theatre], cookoff: ['Готовить на спор', kitchen], tattoo: ['Набить тату', salon], dndtable: ['Сыграть партию', dnd] }); }
