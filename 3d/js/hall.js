// Экраны ратуши: обзор, совет, вылазки, связь, технологии, хозяйство, законы. Только разметка и нажатия, правила в city.js и game.js.
import * as Court from './court.js';
import * as Memory from './memory.js';
import * as Ward from './ward.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as Clans from './clans.js';
import * as Care from './care.js';
import * as Trade from './trade.js';

const { round, floor, min, max, abs } = Math, cap = s => s[0].toUpperCase() + s.slice(1);
export const HALL = { hall: 'Обзор', council: 'Совет', wards: 'Районы', trips: 'Вылазки', radio: 'Связь', science: 'Технологии', econ: 'Хозяйство', laws: 'Власть' };
let post = 'premier', mix = [], team = {};
const now = () => R.S.day * 24 + R.S.t, num = v => (v > 0 ? '+' : '') + (abs(v) < 10 && v % 1 ? v.toFixed(1) : round(v));

/** Кольцевой индикатор: доля v (0..1), подпись внутри */
export const ring = (v, t, c = 'var(--cy)') => `<svg class="ring" viewBox="0 0 64 64" aria-hidden="true"><circle cx="32" cy="32" r="27" fill="none" stroke="#ffffff1c" stroke-width="5"/><circle cx="32" cy="32" r="27" fill="none" stroke="${c}" stroke-width="5" stroke-linecap="round" stroke-dasharray="${max(0, min(1, v)) * 169.6} 170" transform="rotate(-90 32 32)"/><text x="32" y="37" text-anchor="middle">${t}</text></svg>`;

export function pages({ btn, img, cost, name, esc, G, face, stat }) {
  const cands = k => R.S.folk.map((f, i) => ({ f, i })).filter(q => !q.f.post && q.f.job !== 'away').sort((a, b) => (b.f.pro === D.OFFICES[k].pro) - (a.f.pro === D.OFFICES[k].pro));
  return {
    hall() {
      const S = R.S, d = S.d, T = R.town(), r = C.rank(), p = C.officer('premier'), next = D.RANKS[r.i + 1];
      return [d.name, `${r.n}. ${D.ERAS[C.era()]}: эпоха ${C.era() + 1} из 5`, `${Court.card(btn)}<button class="vilgo" data-a="village"><b>Улучшения деревни</b><span>Вся деревня на экране: дома, стены, границы, доход</span></button><button class="vilgo" data-a="rv-day"><b>Повтор дня</b><span>Где ходил ты и жители и где была драка</span></button><div class="ov">
        <section class="card hero"><div class="rings">${ring(next ? S.folk.length / next[1] : 1, S.folk.length)}<span>жители</span></div><div class="rings">${ring(S.morale / 100, round(S.morale), S.morale < 35 ? 'var(--red)' : 'var(--grn)')}<span>настроение</span></div><div class="rings">${ring(T.def / 200, T.def, 'var(--amb)')}<span>оборона</span></div><div class="rings">${ring((d.know % 100) / 100, floor(d.know))}<span>знания</span></div>
          <p>${r.next ? `Чтобы вырасти, нужно: ${r.next}.` : 'Выше только легенды.'} Влияние даёт границы: сейчас ${C.influence('hall', S.b[C.hall()?.[0]]?.l || 1)} м вокруг ратуши.</p><label class="inp"><span>Название</span><input data-i="cname" maxlength="18" value="${esc(d.name)}" aria-label="Название поселения"></label></section>
        <section class="card">${p ? `<div class="pers">${face(p)}<div><b>${esc(p.n)}, премьер</b><p>${D.TEMPER[p.tem].n} характер. ${D.TEMPER[p.tem].t}</p></div></div>${btn('advise', 'Что строить и как поднять выработку', 'pri')}<div class="duty">${Object.entries(D.DUTY).map(([k, u]) => `<button class="tog ${d.duty[k] ? 'on' : ''}" data-a="duty:${k}" role="switch" aria-checked="${!!d.duty[k]}"><i></i><span><b>${u[0]}</b>${u[1]}</span></button>`).join('')}</div>` : `<h3>Премьер-министр не назначен</h3><p class="dim">Он сам расставляет людей, чинит здания, торгует лишним и отправляет вылазки. Выбери, что поручить.</p>${btn('post:premier', 'Выбрать премьера', 'pri', !S.folk.length)}`}</section>
        <section class="card"><h3>Записи помощника</h3>${d.log.length ? `<ul class="log">${d.log.map(l => `<li>${esc(l)}</li>`).join('')}</ul>` : '<p class="dim">Здесь появится, что сделано за ночь.</p>'}</section>
        <section class="card"><h3>Из чего складывается настроение</h3><ul class="parts">${R.moodParts(T).filter(q => round(q[1])).map(q => `<li><span>${q[0]}</span><b style="color:${q[1] > 0 ? 'var(--grn)' : '#f0a095'}">${num(q[1])}</b></li>`).join('')}</ul></section></div>
        ${Memory.book(esc)}`];
    },
    council() {
      const S = R.S, n = S.folk.filter(f => f.post).length, L = cands(post), O = D.OFFICES[post], cur = C.officer(post);
      return ['Совет', `Занято ${n} из ${C.seats()} мест. Больше мест даёт стол совета`, `${C.hasSchool() ? `<div class="row np wide"><div><b>Школа: ${S.d.kid ? `выпуск через ${max(0, S.d.kid.at - S.day)} дн.` : 'занятия начнутся утром'}</b><p>Кем станет ученик</p><div class="chips">${Object.entries(D.PROS).map(([k, p]) => `<button class="chp ${S.d.kid?.pro === k ? 'on' : ''}" data-a="kid:${k}" ${S.d.kid ? '' : 'disabled'}>${p[0]}</button>`).join('')}</div></div></div>` : ''}<div class="two"><div class="list one">${Object.entries(D.OFFICES).map(([k, o]) => { const f = C.officer(k); return `<button class="row np pick ${k === post ? 'on' : ''}" data-a="post:${k}"><div class="pers">${f ? face(f) : '<i class="ph">?</i>'}<div><b>${o.n}</b><p>${f ? `${esc(f.n)}${C.off(k) > 1 ? ', мастер своего дела' : ''}` : 'Место свободно'}</p><p>${o.t}. Плата ${o.pay} жет. в день</p></div></div></button>`; }).join('')}</div>
        <div class="side"><h3>${O.n}</h3><p>${O.pro ? `Лучше всего подойдёт ${D.PROS[O.pro][0].toLowerCase()}: пользы в полтора раза больше.` : 'Справится любой.'}</p>${cur ? btn(`app:${post}:-1`, `Снять: ${esc(cur.n)}`, 'bad') : ''}${L.map(({ f, i }) => `<button class="cand" data-a="app:${post}:${i}">${face(f)}<span><b>${esc(f.n)}</b>${D.PROS[f.pro]?.[0] || 'Житель'}${O.pro && O.pro === f.pro ? ', подходит' : ''}</span></button>`).join('') || '<p>Нет свободных людей.</p>'}</div></div>`];
    },
    wards: () => Ward.page({ btn, img, esc, face }),
    trips() {
      const S = R.S, d = S.d, free = S.folk.filter(f => !f.post && f.job !== 'away').length;
      return ['Вылазки', `Групп в пути ${d.trips.length} из ${C.slotsTrip()}. Свободных людей ${free}, еды на складе ${floor(S.stock.can || 0)}`, `${d.trips.length ? `<div class="list">${d.trips.map(t => { const T = D.TRIPS[t.k], k = (now() - t.at) / (t.until - t.at); return `<div class="row np"><div><b>${T.n}</b><p>${S.folk.filter(f => f.trip === t.id).map(f => esc(f.n)).join(', ')}</p><i class="bar" style="margin-top:7px;--c:var(--cy)"><u style="width:${min(100, k * 100)}%"></u></i></div><span class="dim">ещё ${max(1, round(t.until - now()))} ч</span></div>`; }).join('')}</div><h3 class="t">Отправить ещё</h3>` : ''}<div class="list">${Object.entries(D.TRIPS).map(([k, T]) => { const n = team[k] || 1, risk = round(T.risk * (C.tech('ai') ? .5 : 1) * (1 - C.off('scout') * .3) / (1 + (n - 1) * .25) * 100); return `<div class="row np"><div><b>${T.n}</b><p>${T.t}</p><p>${T.h} ч, риск ${risk}%, еды нужно ${n * 2}</p></div><div class="ctl"><div class="step"><button data-a="team:${k}:-1" aria-label="Меньше людей">−</button><b>${n}</b><button data-a="team:${k}:1" aria-label="Больше людей">+</button></div>${btn('trip:' + k, 'Отправить', 'pri', free < n || d.trips.length >= C.slotsTrip())}</div></div>`; }).join('')}</div>`];
    },
    radio() {
      const S = R.S, d = S.d, T = R.town(), slots = `${S.routes.length} из ${T.slots}`, left = Object.keys(D.CONTACTS).length - d.con.length;
      return ['Связь', `Торговых путей ${slots}. ${d.union.length ? `${esc(d.uname)}: участников ${d.union.length}` : 'Союза пока нет'}`, `<div class="row np wide"><div><b>Радиоэфир</b><p>${left ? `Где-то ещё ${left} неизвестных поселений. Слышимость: ${C.reach()} из 3` : 'Все голоса края уже знакомы'}</p></div>${btn('ear', 'Слушать эфир', 'pri', d.heard === S.day || !left)}</div><div class="row np wr wide"><div><b>Своя радиостанция</b><p>${D.AIR[d.air][1]}. ${T.power ? 'Питание от сети' : 'Передатчик берёт 1 топливо в день'}${d.air ? '. Пеленг проверяет слухи: лжи почти не бывает' : ''}</p></div><div class="step">${D.AIR.map((t, i) => btn('air:' + i, t[0], d.air === i ? 'pri' : '')).join('')}</div></div>${btn('open:people', 'Разговоры, торговля и договоры: вкладка «Соседи»', 'wide')}`];
    },
    science() {
      const S = R.S, d = S.d, k = floor(d.know), known = [...Object.keys(D.TECH), ...Object.keys(D.FUSE)].filter(C.tech), hint = C.off('sci') || C.tech('write');
      return ['Технологии', `Знаний ${k}, в день +${C.know().toFixed(1)}. Опыта можно обменять: ${floor(S.xp / 50) * 50}`, `<div class="row np wide"><div><b>Опыт в знания</b><p>Пятьдесят опыта дают 5 знаний, очко навыка: 15</p></div><div class="step">${btn('lx:50', '50 опыта', 'pri', S.xp < 50)}${btn('lx:200', '200 опыта', '', S.xp < 200)}${btn('lp', 'Очко навыка', '', !S.pts)}</div></div>
        <div class="tree">${D.ERAS.map((e, i) => `<section><h3>${e}<small>${D.ERACOST[i]} знаний</small></h3>${Object.entries(D.TECH).filter(t => t[1].e === i).map(([id, t]) => { const has = C.tech(id), op = C.open(id); return `<button class="tech ${has ? 'has' : op ? 'open' : ''}" data-a="${has ? 'mix' : 'tech'}:${id}" ${has || op && k >= D.ERACOST[i] ? '' : 'aria-disabled="true"'}><b>${t.n}</b>${t.t}${op || has ? '' : `<em>Сначала: ${t.need.filter(n => !C.tech(n)).map(n => D.TECH[n].n.toLowerCase()).join(', ')}</em>`}</button>`; }).join('')}</section>`).join('')}</div>
        ${G.fungus()}<h3 class="t">Сплав технологий</h3><p class="note">Соедини две известные технологии, и может родиться третья. Попытка стоит 4 знания. ${hint ? 'Подсказки учёных: ' + Object.entries(D.FUSE).filter(f => !C.tech(f[0])).slice(0, 4).map(f => '«' + f[1].hint + '»').join(', ') : 'Письменность или главный учёный дадут подсказки.'}</p>
        <div class="fuse"><div class="cup">${[0, 1].map(i => mix[i] ? `<button class="tech has" data-a="mix:${mix[i]}"><b>${(D.TECH[mix[i]] || D.FUSE[mix[i]]).n}</b></button>` : '<div class="tech"><b>?</b></div>').join('<span>+</span>')}${btn('fuse', 'Сплавить', 'pri', mix.length < 2 || k < 4)}</div><div class="chips">${known.map(id => `<button class="chp ${mix.includes(id) ? 'on' : ''}" data-a="mix:${id}">${(D.TECH[id] || D.FUSE[id]).n}</button>`).join('') || '<p class="dim">Сначала открой хотя бы две технологии.</p>'}</div></div>
        ${Object.keys(D.FUSE).some(C.tech) ? `<h3 class="t">Найденные сплавы</h3><div class="list">${Object.entries(D.FUSE).filter(f => C.tech(f[0])).map(([, f]) => `<div class="row np"><div><b>${f.n}</b><p>${f.t}</p></div></div>`).join('')}</div>` : ''}`];
    },
    econ() {
      const S = R.S, d = S.d, T = R.town(), W = C.shops(), ks = [...new Set([...Object.keys(S.stock), ...Object.keys(T.day)])].filter(k => D.ITEMS[k] && ((S.stock[k] || 0) >= 1 || abs(T.day[k] || 0) > .05)), firms = R.mine().filter(s => C.choices(s[1]));
      return ['Хозяйство', `Казна ${floor(S.stock.tokens || 0)} жет., ${num(T.day.tokens - T.pay)} в день. Вместимость склада ${T.cap}`, `<div class="nums">${stat(`${T.busy}/${T.pop}`, 'людей при деле')}${stat(num(T.food - T.eat), 'еды в день')}${stat(num(T.day.water - T.drink), 'воды в день')}${stat(round(T.pow * 100) + '%', 'выработка')}${stat(T.power ? 'есть' : 'нет', 'ток в сети')}${stat(round(T.pay), 'зарплаты в день')}</div>
        ${Care.card(stat)}${Trade.card(btn)}<h3 class="t">Налог и зарплата</h3><div class="list"><div class="row np wr"><div><b>Налог</b><p>${D.TAX[d.tax][1] ? `${D.TAX[d.tax][1]} жет. с жителя` : 'Люди ничего не платят'}${D.TAX[d.tax][2] ? `, настроение ${num(D.TAX[d.tax][2])}` : ''}</p></div><div class="step">${D.TAX.map((t, i) => btn('tax:' + i, t[0], d.tax === i ? 'pri' : '')).join('')}</div></div><div class="row np wr"><div><b>Зарплата</b><p>${D.WAGE[d.wage][3]}</p></div><div class="step">${D.WAGE.map((t, i) => btn('wage:' + i, t[0], d.wage === i ? 'pri' : '')).join('')}</div></div></div>
        ${W.length ? `<h3 class="t">Производства. Мастеровых ${T.jobs.craft || 0}, носильщиков ${T.jobs.haul || 0}</h3>${C.porters() < .7 ? '<p class="note">Носильщик держит три цеха. Без него мастеровые сами таскают мешки до склада, и половина смены уходит на ходьбу и мат.</p>' : ''}<div class="list">${W.map(w => `<div class="row">${img(w.id)}<div><b>${name(w.id)}</b><p>${Object.keys(w.inn).length ? R.costText(w.inn) + ' → ' : ''}${R.costText(w.out)}</p><p class="${w.k > 0 ? '' : 'warn'}">${w.why || `Работает на ${round(w.k * 100)}%${w.way.none ? '. Склада нет: таскают на горбу' : `. До склада ${w.way.m} м${w.road ? ' по дороге' : ''}${w.way.k < .85 ? `, на ходьбу уходит ${round(100 - w.way.k * 100)}%` : ''}`}`}</p></div>${btn('shut:' + w.i, w.off ? 'Включить' : 'Остановить', w.off ? 'pri' : '')}</div>`).join('')}</div>` : '<p class="note" style="margin-top:12px">Лесопилка, печь, мельница и другие производства ставятся через «Стройку», раздел «Производство». Каждому нужны мастеровые.</p>'}
        ${firms.length ? `<h3 class="t">Предприятия</h3><div class="list">${firms.map(s => { const m = C.made(s); return `<div class="row np top"><div><b>${esc(s[6] || G.title(s[1]))}</b><p>${m.n}: ${m.inn ? 'берёт ' + Object.keys(m.inn).map(k => D.ITEMS[k].n.toLowerCase()).join(', ') + ', ' : ''}даёт ${Object.keys(m.out).map(k => D.ITEMS[k].n.toLowerCase()).join(', ')}</p><div class="chips">${C.choices(s[1]).map(([p, q]) => `<button class="chp ${q === m ? 'on' : ''}" data-a="prod:${s[0]}:${p}">${q.n}</button>`).join('')}</div></div></div>`; }).join('')}</div>` : ''}`];
    },
    laws() {
      const S = R.S; return ['Власть и законы', 'Кто правит, кто недоволен и что нельзя. Законы действуют сразу', `${Trade.barred() ? `<p class="note warn">${Trade.barred()}</p>` : ''}${Court.card(btn)}${Clans.page({ btn, esc }, ring)}<h3 class="t">Законы</h3><div class="list one">${Object.entries(D.LAWS).map(([k, l]) => `<div class="row np"><div><b>${l.n}</b><p>${l.o[S.d.laws[k]][1]}</p></div><div class="step">${l.o.map((o, i) => btn(`law:${k}:${i}`, o[0], S.d.laws[k] === i ? 'pri' : '')).join('')}</div></div>`).join('')}</div>`];
    },
  };
}
/** Нажатия. Возвращают false, если экран перерисовывать не надо */
export const acts = (open, G) => ({
  gov: () => { Clans.setGov(); return false; },
  post: k => { post = k; open('council'); }, app: (k, i) => C.appoint(k, +i), duty: k => { R.S.d.duty[k] = R.S.d.duty[k] ? 0 : 1; }, team: (k, n) => { team[k] = max(1, min(4, (team[k] || 1) + +n)); }, trip: k => C.send(k, team[k] || 1), ear: () => C.listen(), talk: id => C.talk(id), vol: (id, n) => C.volume(id, +n), ally: id => C.ally(id),
  ward: id => Ward.pickWard(id), wapp: i => Ward.appoint(Ward.picked(), +i), word: k => Ward.setOrder(k), wself: () => { const p = Ward.picked(); p.self = p.self ? 0 : 1; },
  lx: n => C.learnXp(+n), lp: () => C.learnPt(), kid: k => { if (R.S.d.kid && D.PROS[k]) R.S.d.kid.pro = k; }, court: () => { Court.open(); return false; }, tech: id => C.study(id), mix: id => { const i = mix.indexOf(id); i >= 0 ? mix.splice(i, 1) : (mix.length > 1 && mix.shift(), mix.push(id)); }, fuse: () => { if (C.fuse(...mix) !== undefined) mix = []; },
  tax: n => { R.S.d.tax = +n; }, wage: n => { R.S.d.wage = +n; }, air: n => { R.S.d.air = +n; }, prod: (id, p) => C.produce(id, p), shut: i => { const p = R.S.put[+i]; p.off = p.off ? 0 : 1; },
  ord: (k, w) => { const o = R.S.d.ord[k] ||= {}, L = w === 'lo' ? [0, 10, 25, 50, 100] : [0, 40, 80, 150, 300]; o[w] = L[(L.indexOf(o[w] || 0) + 1) % L.length]; },
});
export const typed = { cname: v => { R.S.d.name = v.trim().slice(0, 18) || 'Рассвет'; }, wname: v => { const p = Ward.picked(); if (p && v.trim()) p.n = v.trim().slice(0, 18); } };
export { cap };
