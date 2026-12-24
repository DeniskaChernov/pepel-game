// Кланы внутри посёлка и устройство власти: кто чем доволен, что требуют и чем это кончается. Состояние в S.d.kin и S.d.gov
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as ui from './ui.js';
import * as River from './river.js';

const { min, max, round, floor, random } = Math, K = Object.keys(D.KIN), clamp = (v, a = 0, b = 100) => max(a, min(b, v));
export const fresh = () => ({ s: Object.fromEntries(K.map(k => [k, 55])), fav: {}, due: null, at: 0 });
const st = () => R.S.d.kin;
/** Клан жителя: ремесло, а у остальных срок жизни в посёлке. В сохранение не пишется */
export const of = f => /hunt|guard/.test(f.pro) || f.job === 'guard' ? 'arms' : /mech|wood/.test(f.pro) ? 'work' : R.S.day - (f.day || 0) >= 10 || f.loyal ? 'old' : 'new';
export const crowd = k => R.S.folk.filter(f => of(f) === k);
export const gov = k => (R.S.d.gov || 'chief') === k;
/** Из чего складывается поддержка клана: [причина, сколько] */
export function parts(k, T = R.town()) {
  const S = R.S, d = S.d, L = d.laws, P = [['Привычка', 50]], add = (t, n) => n && P.push([t, n]), food = ((S.stock.can || 0) + (S.stock.bread || 0)) / max(1, T.eat), posts = S.folk.filter(f => f.post && of(f) === k).length;
  if (k === 'old') { add(food >= 5 ? 'Погреб полон' : food < 2 ? 'Погреб пуст' : '', food >= 5 ? 12 : food < 2 ? -15 : 0); add('Тихо по ночам', L.night ? 4 : 0); add(L.sick === 1 ? 'Пускают кого попало' : 'Чужих не пускают', [0, -10, 6][L.sick]); add('Церковь', min(8, R.val('church') / 2)); add('Торгаши у власти', gov('trade') ? -8 : 0); add('Спокойствие', S.morale > 60 ? 7 : S.morale < 35 ? -9 : 0); }
  if (k === 'work') { add(['Работают за еду', 'Платят', 'Платят щедро'][d.wage], [-9, 8, 18][d.wage]); add(L.work === 1 ? 'Усиленный труд' : 'Выходные', [0, -16, 12][L.work]); add(T.power ? 'Ток в цехах' : 'Цеха без тока', T.power ? 6 : -6); add('Своё производство', min(9, C.shops().filter(w => w.k > 0).length * 3)); add('Военное положение', gov('martial') ? -12 : 0); add('Тяжёлый налог', d.tax === 2 ? -9 : 0); }
  if (k === 'arms') { const ok = T.def >= min(140, 12 + S.day * 3); add(ok ? 'Стены держат' : 'Стены смешные', ok ? 12 : -13); add('Граница закрыта', round((d.rim || 0) * 12)); add((S.stock.ammo9 || 0) >= 20 ? 'Патроны есть' : 'Патронов нет', (S.stock.ammo9 || 0) >= 20 ? 6 : -7); add('Комендантский час', L.night ? 6 : 0); add('Военное положение', gov('martial') ? 14 : 0); add('Торгаши у власти', gov('trade') ? -7 : 0); }
  if (k === 'new') { add(T.beds > T.pop ? 'Есть свободные койки' : 'Спят по двое', T.beds > T.pop ? 9 : T.beds < T.pop ? -18 : -4); add(L.sick === 2 ? 'Гонят людей' : 'Двери открыты', [0, 12, -20][L.sick]); add(['Паёк поровну', 'Паёк по труду', 'Впроголодь'][L.food], [6, -6, -16][L.food]); add('Весело', S.morale > 65 ? 8 : S.morale < 35 ? -8 : 0); add('Военное положение', gov('martial') ? -12 : 0); }
  for (const q of K) { const n = River.quarter(q); if (n) add(q === k ? 'Своя улица' : 'Чужая улица', q === k ? min(15, n * 3) : -min(6, n)); }
  add('Свои в совете', min(16, posts * 8)); add('Свежая память', round(st().fav[k] || 0)); return P.filter(p => p[0]);
}
export const goal = (k, T) => clamp(parts(k, T).reduce((a, p) => a + p[1], 0));
/** Что клан делает посёлку: 1 помогает, −1 вредит, 0 молчит. Клан без людей голоса не имеет */
export function fx(k) { const S = R.S; if (!S.d.town || !S.d.kin || crowd(k).length < 2) return 0; const v = st().s[k], m = gov('council') ? 1.5 : 1; return v >= 70 ? m : v <= 30 ? -m : 0; }
export const please = (k, n) => { st().fav[k] = clamp((st().fav[k] || 0) + n, -40, 40); };
/** Требования кланов: что говорят, ответы [кнопка, итог, последствия]. need — обещание с проверкой через четыре дня */
const ASK = {
  old: [['Погреб', 'Зима близко, даже если лето. Старики пересчитали банки и не спят.', [['Отдать 12 консервов в неприкосновенный запас', 'Банки пересчитали ещё раз. Теперь с любовью.', { stock: { can: -12 }, fav: 18 }], ['Обещаю: еды на пять дней', 'Записали на стене. Крупно.', { need: 'food', fav: 4 }], ['Меньше есть надо', 'На стене записали другое.', { fav: -18 }]]], ['Тишина', 'Молодёжь поёт до трёх ночи. Одну и ту же песню. Плохо.', [['Отбой в десять', 'Тихо. Слышно, как недовольны остальные.', { fav: 14, other: { new: -8 } }], ['Пусть поют', 'Поют. Уже с вызовом.', { fav: -10, other: { new: 8 } }]]]],
  work: [['Получка', 'Мастеровые выложили на стол мозоли. Метафорически. Почти.', [['Премия: 25 жетонов', 'Гудок сегодня звучал ласково.', { stock: { tokens: -25 }, fav: 18 }], ['Обещаю зарплату', 'Поверили. Дату запомнили.', { need: 'wage', fav: 4 }], ['Работа сама награда', 'Кто-то уронил кувалду. На твой сапог.', { fav: -18 }]]], ['Выходной', 'Цех требует выходной. Плакат нарисовали в рабочее время.', [['День отдыха', 'Спали до обеда. Настроение выше, сырья меньше.', { stock: { scrap: -10, wood: -10 }, mor: 5, fav: 14 }], ['После набега отдохнёте', 'Все посмотрели на лес с надеждой.', { fav: -11, other: { arms: 4 } }]]]],
  arms: [['Патроны', 'Дружина стоит с пустыми магазинами и очень выразительными лицами.', [['Выдать 20 патронов', 'Лица стали добрее. Немного.', { stock: { ammo9: -20 }, fav: 18 }], ['Обещаю крепкие стены', 'Кивнули. Стену показали, которую именно.', { need: 'def', fav: 4 }], ['Экономьте', 'Сказали, что будут экономить на вежливости.', { fav: -18 }]]], ['Порядок', 'Воевода хочет обыскать бараки. Говорит, для профилактики.', [['Обыскать', 'Нашли самогон, карты и чужие носки.', { stock: { scrap: 6 }, fav: 13, other: { new: -12 } }], ['Никаких обысков', 'Самогон спасён. Дружина обижена и трезва.', { fav: -10, other: { new: 9 } }]]]],
  new: [['Койки', 'Пришлые спят в коридоре и уже дали коридору имя.', [['Одеяла со склада: ткань 10', 'Коридор переименовали в честь тебя.', { stock: { cloth: -10 }, fav: 18 }], ['Обещаю жильё', 'Ждут. Коридор ждёт вместе с ними.', { need: 'beds', fav: 4 }], ['Никто не обещал курорт', 'Ночью кто-то ушёл из коридора насовсем.', { fav: -18 }]]], ['Праздник', 'Новенькие хотят праздник знакомства. Повод придумают на месте.', [['Накрыть стол: 8 консервов', 'Познакомились все. Некоторые дважды.', { stock: { can: -8 }, mor: 6, fav: 13 }], ['Не до праздников', 'Познакомились в очереди за водой. Не то.', { fav: -9, other: { old: 5 } }]]]],
};
const NEED = { food: ['Еды на пять дней', T => ((R.S.stock.can || 0) + (R.S.stock.bread || 0)) >= T.eat * 5], wage: ['Обычная зарплата или выше', () => R.S.d.wage > 0], def: ['Оборона не ниже ' , T => T.def >= st().due.v], beds: ['Свободных коек не меньше двух', T => T.beds >= T.pop + 2] };
export const dueText = () => { const q = st().due; return q && `${NEED[q.need][0]}${q.v || ''}, осталось дней: ${max(0, q.day - R.S.day)}`; };
/** Клан пришёл с просьбой. k и i задаёт самопроверка */
export function ask(k, i = random() * 2 | 0) {
  const S = R.S, L = crowd(k), f = L[random() * L.length | 0]; if (!f) return; const [n, t, A] = ASK[k][i], lack = q => Object.entries(q.stock || {}).some(([id, v]) => (S.stock[id] || 0) + v < 0);
  ui.dialog(`${D.KIN[k].n}: ${n.toLowerCase()}`, `${t}\n\nГоворит ${f.n}.`, A.map(([b, out, q]) => [b + (lack(q) ? ' (не хватает)' : ''), () => {
    if (lack(q)) { please(k, -6); return ui.msg('На складе столько нет. Клан это видел', 'bad'); } for (const id in q.stock || {}) S.stock[id] = (S.stock[id] || 0) + q.stock[id]; please(k, q.fav); for (const o in q.other || {}) please(o, q.other[o]); S.morale = clamp(S.morale + (q.mor || 0));
    if (q.need) st().due = { k, need: q.need, day: S.day + 4, ...(q.need === 'def' ? { v: R.town().def + 10 } : {}) }; C.log(`${D.KIN[k].n}: ${n.toLowerCase()}`); ui.dialog(D.KIN[k].n, out); R.H.sync();
  }]), f);
}
export function dawn() {
  const S = R.S, d = S.d, q = st(); if (!d.town) return; const T = R.town();
  for (const k of K) { q.s[k] = clamp(q.s[k] + (goal(k, T) - q.s[k]) * .22); if (q.fav[k]) q.fav[k] = Math.abs(q.fav[k]) < 1 ? 0 : q.fav[k] * .93; }
  if (q.due && S.day >= q.due.day) { const ok = NEED[q.due.need][1](T), n = D.KIN[q.due.k].n; please(q.due.k, ok ? 18 : -22); ui.msg(ok ? `${n}: слово сдержано` : `${n}: обещание не выполнено`, ok ? 'good' : 'bad'); q.due = null; }
  const poor = crowd('new'); if (fx('new') < 0 && random() < .2) { const f = poor.find(f => !f.post && f.job !== 'away' && f.job !== 'mate'); if (f) { S.folk.splice(S.folk.indexOf(f), 1); ui.msg(`${f.n}: ушёл искать, где уважают`, 'bad'); R.H.sync(); } }
  if (!q.due && S.folk.length >= 6 && S.day >= (q.at || 0)) { q.at = S.day + 5 + (random() * 3 | 0); const L = K.filter(k => crowd(k).length > 1).sort((a, b) => q.s[a] - q.s[b]); if (L.length) R.H.later?.(3, () => ask(random() < .7 ? L[0] : L[random() * L.length | 0])); }
}
/** Сменить устройство власти: раз в десять дней, люди это не любят */
export function setGov() {
  const S = R.S, d = S.d, wait = max(0, (d.govDay ?? -99) + 10 - S.day), r = C.rank().i, shut = g => (g.rank || 0) > r;
  ui.cards('Кто здесь власть?', wait ? `Народ ещё не отошёл от прошлого раза. Сменить можно через ${wait} дн.` : 'Смена власти стоит шести пунктов настроения. Менять можно раз в десять дней.', Object.entries(D.GOV).map(([k, g]) => ({ k, n: g.n, t: g.t, plus: [g.plus], minus: shut(g) ? `Нужна ступень «${D.RANKS[g.rank][0]}»` : g.minus, on: gov(k), face: ui.img({ chief: 'fire', council: 'f_council1', trade: 'market', martial: 'tower', realm: 'hall' }[k]).replace('<img', '<img class="ph"') })), wait ? null : k => {
    if (gov(k)) return; if (shut(D.GOV[k])) return ui.msg(`Нужна ступень «${D.RANKS[D.GOV[k].rank][0]}»`, 'bad'); d.gov = k; d.govDay = S.day; S.morale = max(0, S.morale - 6); ui.banner(['Новая власть', D.GOV[k].n, D.GOV[k].plus, '#ffc233']); C.log(`Власть: ${D.GOV[k].n.toLowerCase()}`); R.H.sync(); ui.refresh(); R.save();
  });
}
/** Блок «Власть» в ратуше */
export function page({ btn, esc }, ring) {
  const S = R.S, g = D.GOV[S.d.gov || 'chief'], T = R.town(), due = st().due;
  return `<div class="row np wide"><div><b>Устройство: ${g.n}</b><p>${g.t} ${g.plus}. ${g.minus}.</p></div>${btn('gov', 'Сменить', 'pri')}</div><h3 class="t">Кланы посёлка</h3><p class="note">Кто доволен на 70 и выше, помогает. Кто недоволен ниже 30, вредит. Место в совете даёт клану +8.</p><div class="list">${K.map(k => { const q = D.KIN[k], n = crowd(k).length, v = round(st().s[k]), to = goal(k, T); return `<div class="row np kin" style="--c:${q.c}"><div class="rings">${ring(v / 100, v, q.c)}<span>${to > v + 2 ? 'растёт' : to < v - 2 ? 'падает' : 'ровно'}</span></div><div><b>${q.n}: ${n} чел.</b><p>${q.t}</p><p class="${v <= 30 ? 'warn' : ''}">${n < 2 ? 'Слишком мало, чтобы шуметь' : v >= 70 ? q.good : v <= 30 ? q.bad : `Ждут ${q.ask}`}</p><p class="why">${parts(k, T).slice(1).map(p => `<span class="${p[1] > 0 ? 'up' : 'dn'}">${esc(p[0])} ${p[1] > 0 ? '+' : ''}${round(p[1])}</span>`).join('')}</p>${due?.k === k ? `<p class="warn">Обещано: ${dueText()}</p>` : ''}${n > 1 ? btn('kn-boss:' + k, 'К лидеру клана') : ''}</div></div>`; }).join('')}</div>`;
}
/** Для самопроверки: все требования и вещи существуют */
export const check = () => K.every(k => ASK[k].length === 2 && ASK[k].every(q => q[2].every(a => Object.keys(a[2].stock || {}).every(i => D.ITEMS[i]) && (!a[2].need || NEED[a[2].need])))) && Object.values(D.SPEC).every(q => Object.values(q).every(s => Object.keys(s[1].fx).every(f => D.FXN[f])));
