// Премьер говорит вслух: что строить и чем поднять выработку. Сам ничего не строит: кнопка ведёт туда, где это делают.
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as ui from './ui.js';
import * as Layout from './layout.js';
import * as Daily from './daily.js';

const { round, ceil, floor, min } = Math, $ = i => document.getElementById(i), low = id => ui.name(id).toLowerCase(), many = (n, a, b, c) => n % 10 === 1 && n % 100 !== 11 ? a : n % 10 > 1 && n % 10 < 5 && (n % 100 < 10 || n % 100 > 20) ? b : c;
let X, t = 40, show = 0, seen = {};
export const init = ctx => { X = ctx; t = 40; show = 0; seen = {}; const e = $('prem'); if (e) e.hidden = true; };
const OPEN = { saver: 'Посчитал всё дважды.', kind: 'Ты только не сердись.', hard: 'Докладываю коротко.', sly: 'Между нами говоря.' };
const WHY = {
  well: T => `Пьём ${ceil(T.drink)} воды в день, а набираем ${round(T.day.water || 0)}. Нужен колодец, иначе перейдём на лужи.`, farm: T => `Едим ${ceil(T.eat)} в день, растим ${round(T.food)}. Нужен огород: котёл уже гремит пустотой.`, tent: T => `Коек ${T.beds}, а людей ${T.pop}. Ставь палатку, пока не спят валетом.`,
  tower: T => `Оборона ${T.def}, а мёртвые считать умеют. Нужна вышка.`, storage: () => 'Склад забит, лишнее гниёт под дождём. Нужен ещё один.', clinic: () => 'Лечим подорожником и матом. Пора ставить больницу.', generator: () => 'Генератор не тянет все дома. Нужен второй.', firepost: () => 'Первый же пожар оставит нас с ведром и воспоминаниями. Нужен пожарный пост.', lantern: () => 'По вечерам темно, люди ходят на ощупь и друг по другу. Поставь фонарь.', flowers: () => 'Настроение так себе. Клумба дешевле психиатра.', medtent: () => 'Лечим подорожником и матом. Поставь медпалатку, пока подорожник не кончился.', chapel: () => 'Людям некуда пойти со своим горем, и они идут ко мне. Поставь часовню.', library: () => 'Книги лежат в мешке, мышей уже можно звать магистрами. Нужна библиотека.', pigsty: () => 'Зерно есть, мяса нет. Хлев решит это, хоть свиньи и против.', smokehse: () => 'Мясо тухнет быстрее, чем мы жуём. Нужна коптильня.', joinery: () => 'Доски лежат без дела. Столярная превратит их в жетоны.', brewhse: () => 'Посёлок трезв и зол. Пивоварня исправит оба пункта.', bench: () => 'Людям негде посидеть. Скамейка, две доски, а уважения вагон.',
};
/** Советы по важности: [ключ, речь, действие, подпись кнопки, «выработка» или «стройка»] */
export function tips() {
  const S = R.S, L = []; if (!S.d.town || !S.folk.length) return L; const T = R.town(), shops = C.shops(), add = (k, s, a, b, kind = 'make') => L.push([k, s, a, b, kind]);
  if (!C.officer('premier')) return C.hall() && S.folk.length > 1 ? [['post', 'За делами никто не следит. Назначь премьера: он расставит людей и скажет, что строить.', 'post:premier', 'Выбрать', 'build']] : L;
  const id = C.wants(); if (id) {
    const c = R.buildCost(id), lack = Object.entries(c).filter(([k, n]) => R.avail(k) < n).map(([k, n]) => `${low(k)} ${ceil(n - R.avail(k))}`), house = !!D.HOUSES[id], why = WHY[id]?.(T) || (house ? T.beds <= T.pop ? `Коек ${T.beds}, а людей ${T.pop}. Нужен дом: ${low(id)}.` : `Пора строить: ${low(id)}.` : `Посёлок дорос. Нужна постройка: ${low(id)}. ${D.BUILD[id].t.split('. ')[0]}.`);
    add('b:' + id, lack.length ? `${why} Не хватает: ${lack.join(', ')}.` : why + ' Материалы есть.', 'build:' + id, `Ставить: ${low(id)}`, 'build');
  }
  if (S.d.rim < .97 && S.day > 2) add('wall', `Стена закрывает ${round((S.d.rim || 0) * 100)}% границы, остальное держится на честном слове. Замкнём кольцо, и оборона вырастет до ${round(T.def * 1.3 / (1 + .3 * (S.d.rim || 0)))}.`, 'village:Оборона', 'К стене', 'build');
  if (T.jobs.free) add('jobs', `${T.jobs.free} ${many(T.jobs.free, 'человек', 'человека', 'человек')} без дела. Раздай работу, выработка поднимется сегодня же.`, 'jobs', 'Раздать');
  if (!T.power) add('light', `Без тока работаем вполсилы. ${T.net.why}. Со светом всё пойдёт на четверть быстрее.`, T.net.why.includes('топлива') ? 'open:town:Склад' : 'village:Хозяйство', T.net.why.includes('топлива') ? 'Склад' : 'Ставить');
  const stop = shops.filter(w => !w.off && !(w.k > 0)), raw = stop.find(w => w.why.startsWith('Нет сырья')), men = stop.find(w => w.why === 'Нет мастеровых');
  if (raw) add('raw', `${ui.name(raw.id)} стоит: ${raw.why.toLowerCase()}. Привези или закажи, и цех оживёт.`, 'open:town:Склад', 'Склад');
  if (men) add('men', `${ui.name(men.id)} стоит: нет мастеровых. Переведи туда людей, а то станок один скучает.`, 'open:town:Люди', 'Люди');
  if (shops.length > 1 && C.porters() < .7) add('haul', `Носильщики успевают обойти ${round(C.porters() * 100)}% цехов. Добавь одного: сейчас мастер сам таскает мешки.`, 'open:town:Люди', 'Люди');
  if (S.d.plan < .75) { const q = Layout.lacks()[0]; add('plan', `Планировка ${round(S.d.plan * 100)}%, из-за неё теряем ${round((1 - (.85 + .3 * S.d.plan) / 1.15) * 100)}% выработки.${q ? ` Больше всего домов ${Layout.RULE[q[0]].no}: ${q[1].length}.` : ''}`, 'village:Удобства', 'Показать'); }
  const up = R.mine().filter(s => Daily.fits(s[0]) && Daily.inLine(s[0]) < 0 && R.has(R.upgCost(S.b[s[0]].l))).sort((a, b) => S.b[a[0]].l - S.b[b[0]].l)[0]; if (up && S.d.dl.works.length < Daily.crews()) add('up', `Бригада свободна, материалы есть. ${X.building(up[0])?.name || ui.name(up[1])}: пора поднять до уровня ${S.b[up[0]].l + 1}.`, 'village:' + up[0], 'К дому');
  if (S.morale < 50) add('mood', `Настроение ${round(S.morale)}. Работают без огонька, тут и до сотни далеко. Досуг, еда, зарплата: выбирай.`, 'village:Досуг', 'Досуг');
  return L;
}
/** Разговор с премьером: три главных дела, каждое с кнопкой */
export function talk(more) {
  const p = C.officer('premier'), L = tips(); if (!p) return; const a = L.filter(q => q[4] === 'build').slice(0, 2), b = L.filter(q => q[4] === 'make'), best = [...a, ...b].slice(0, 3);
  ui.dialog(`${p.n}, премьер`, best.length ? `${OPEN[p.tem] || ''}\n\n${best.map((q, i) => `${i + 1}. ${q[1]}`).join('\n\n')}` : 'Всё построено, все при деле. Я сам в шоке. Отдохни, начальник.', [...best.map((q, i) => [`${i + 1}. ${q[3]}`, () => ui.act(q[2])]), ...(more ? [['О личном', more]] : []), ['Понятно']], { ...p });
}
const quiet = () => { const h = X.hero; return X.play() && !ui.isOpen() && !X.busy() && R.S.h.hp > 0 && !h.car && !h.ride && X.zoneAt(h.x, h.z) === 'me' && !X.raid() && !X.foes.some(e => e.hp > 0 && Math.hypot(e.x - h.x, e.z - h.z) < 30); };
/** Одна фраза раз в четыре минуты; то же дело повторяет не раньше чем через день */
export function step(dt) {
  const e = $('prem'); if (!e) return; if (show > 0) { show -= dt; if (show <= 0 || !quiet()) { show = 0; e.hidden = true; } return; }
  if ((t -= dt) > 0) return; t = 5; if (!R.S.d.town || !quiet() || $('zone')?.classList.contains('go')) return; const q = tips().find(q => !(R.S.day - seen[q[0]] < 1)); if (!q) { t = 60; return; } say(q);
}
export function say(q) {
  const p = C.officer('premier') || R.S.folk[0]; seen[q[0]] = R.S.day; t = 240; show = 16; const e = $('prem'); e.innerHTML = `${ui.face(p, 1)}<p><b>${ui.esc(p.n)}${p.post === 'premier' ? ', премьер' : ''}</b>${ui.esc(q[1])}</p><button data-a="prem:${q[2]}">${q[3]}</button><button class="x" data-a="prem" aria-label="Потом">×</button>`; e.hidden = false; X.voice(q[1], p);
}
export const acts = { prem: (...a) => { show = 0; $('prem').hidden = true; if (a[0]) ui.act(a.filter(q => q != null).join(':')); }, advise: () => talk() };
