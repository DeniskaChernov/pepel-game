// Главный экран и поиск: значки разделов с живыми цифрами, поиск по вещам, рецептам, постройкам, людям и местам. Своих действий здесь нет, всё ведёт в разделы.
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as Guide from './guide.js';
import { PLACES } from './world.js';

const { round, hypot, floor } = Math; let U, X; export const init = (u, x) => { U = u; X = x; };
/** Значки 24×24, одна линия */
export const ICO = { hub: 'M4 4h7v7H4zM13 4h7v7h-7zM4 13h7v7H4zM13 13h7v7h-7z', find: 'M10.500 4a6.500 6.500 0 110 13 6.500 6.500 0 010-13zM15.500 15.500L21 21', daily: 'M4 6h16v14H4zM4 10h16M8 3v5M16 3v5M9 15l2 2 4-4', capers: 'M12 3l2.600 5.600 6 .7-4.500 4.100 1.200 6L12 16.400 6.700 19.400l1.200-6L3.400 9.300l6-.7z', diary: 'M6 3h12v18H6zM9 3v18M12 8h4M12 12h4', album: 'M3 5h18v14H3zM3 16l5-5 4 4 3-3 6 5M16 8.500a1 1 0 110 .1', bag: 'M6 9h12v11H6zM9 9V6a3 3 0 016 0v3M6 14h12M11 13v3h2v-3', craft: 'M4 20l9-9M11 7l6 6 3-3-6-6zM5 4l4 4M4 8l4-4', smith: 'M3 10h11l3-3h4v5h-7l-2 4H7l1-3H3z', skills: 'M12 4a3 3 0 110 .1M5 15a3 3 0 110 .1M19 15a3 3 0 110 .1M12 10v4l-5 2M12 14l5 2', build: 'M4 20V9l8-5 8 5v11zM10 20v-6h4v6', town: 'M3 20V10h6v10M9 20V4h7v16M16 20v-8h5v8M12 8h1M12 12h1M12 16h1', people: 'M8 5a3 3 0 110 6 3 3 0 010-6zM3 20q0-6 5-6t5 6M16 7a2.500 2.500 0 110 5 2.500 2.500 0 010-5zM15 14q6-.5 6 5', map: 'M3 6l6-2 6 2 6-2v14l-6 2-6-2-6 2zM9 4v14M15 6v14', world: 'M12 3a9 9 0 110 18 9 9 0 010-18zM3 12h18M12 3q5 4.500 0 18M12 3q-5 4.500 0 18', guide: 'M12 3a9 9 0 110 18 9 9 0 010-18zM9.500 9.500a2.500 2.500 0 113.500 2.300q-1 .5-1 2M12 17v.5', menu: 'M12 9a3 3 0 110 6 3 3 0 010-6zM12 3v3M12 18v3M3 12h3M18 12h3M5.600 5.600l2.100 2.100M16.300 16.300l2.100 2.100M5.600 18.400l2.100-2.100M16.300 7.700l2.100-2.100', car: 'M3 15v-3l2-1 2-4h9l3 4 2 1v3zM7 15a1.800 1.800 0 110 .1M17 15a1.800 1.800 0 110 .1M7 11h11' };
export const ico = k => `<svg class="ic" viewBox="0 0 24 24" aria-hidden="true"><path d="${ICO[k] || ICO.hub}"/></svg>`;
const plural = (n, a, b, c) => n % 10 === 1 && n % 100 !== 11 ? a : n % 10 > 1 && n % 10 < 5 && (n % 100 < 10 || n % 100 > 20) ? b : c;
/** Сколько рецептов хватает прямо сейчас */
const ready = () => { const at = X.at(); return D.RECIPES.filter(r => (!r.tech || C.tech(r.tech)) && (r.lvl || 0) <= R.S.sk.craft && (r.res || 0) <= R.S.d.res && (!r.at || at[r.at]) && R.has(r.cost)).length; };
/** Живая строка под разделом и число на значке: [строка, метка] */
export const LIVE = {
  daily: () => { const m = document.querySelector('#today mark'), n = m && !m.hidden ? +m.textContent || 1 : 0; return [n ? `ждёт ${n} ${plural(n, 'награда', 'награды', 'наград')}` : 'всё забрано', n]; }, capers: () => ['истории и дела края', 0], diary: () => [D.QUESTS[R.S.q]?.n || 'задания выполнены', 0], album: () => ['снимки семьи', 0],
  bag: () => { const w = R.weight(), W = R.maxW(); return [`${round(w)} из ${W} кг`, w > W ? '!' : 0]; }, craft: () => { const n = ready(); return [n ? `можно сделать: ${n}` : 'материалов не хватает', n]; }, smith: () => { const w = R.weapon(); return [w && w.id !== 'fists' ? `в руках ${D.ITEMS[w.id]?.n.toLowerCase()}, ${round(w.d ?? 100)}%` : 'руки пусты', w?.d < 25 ? '!' : 0]; }, skills: () => [`уровень ${R.S.lvl}, очков ${R.S.pts}`, R.S.pts],
  build: () => ['новое здание или дорога', 0], town: () => { const n = R.S.folk.length; return R.mine().length ? [`${n} ${plural(n, 'житель', 'жителя', 'жителей')}, настроение ${round(R.S.mood ?? R.S.d.mood ?? 60)}%`, R.S.hungry ? '!' : 0] : ['займи первый дом', 0]; }, people: () => { const L = Object.values(R.S.rel).filter(v => v < -30).length; return [L ? `враждуют с тобой: ${L}` : 'войны нет', 0]; },
  map: () => [`открыто мест: ${R.S.seen.length}`, 0], world: () => ['соседние земли и поездки', 0], guide: () => ['где что лежит', 0], menu: () => ['графика, звук, управление', 0], car: () => { const n = R.S.cars.length; return [n ? `${n} ${plural(n, 'машина', 'машины', 'машин')}` : 'своей пока нет', 0]; },
};
const safe = k => { try { return LIVE[k]?.() || ['', 0]; } catch { return ['', 0]; } };
export const badge = k => { const n = /^(daily|bag|craft|skills|smith|town)$/.test(k) ? safe(k)[1] : 0; return n ? `<mark>${n > 99 ? 99 : n}</mark>` : ''; };
const GROUPS = [['Герой', ['bag', 'craft', 'smith', 'skills']], ['Посёлок', ['town', 'build', 'people', 'car']], ['Дорога', ['map', 'world', 'daily', 'capers']], ['Память', ['diary', 'album', 'guide', 'menu']]];
let last = '';
export const PAGES = {
  hub: names => () => ['Мертвоград', `День ${R.S.day}. Нажми раздел или найди что угодно`, `${field('Что ищем? Топор, гвозди, Галя, гараж…')}<div class="hub">${GROUPS.map(([h, L]) => `<section><h4>${h}</h4>${L.map(k => { const [t, n] = safe(k); return `<button data-a="open:${k}">${ico(k)}<b>${names[k] || 'Машины'}</b><span>${U.esc(t)}</span>${n ? `<mark>${n}</mark>` : ''}</button>`; }).join('')}</section>`).join('')}</div>`],
  find: names => () => ['Поиск', 'Вещи, рецепты, постройки, люди и места', `${field('Что ищем?')}<div id="hits">${hits(last, names)}</div>`],
};
const field = p => `<label class="seek">${ico('find')}<input id="seek" type="search" enterkeyhint="search" autocomplete="off" maxlength="30" placeholder="${p}" value="${U.esc(last)}"></label>`;
/** Всё, что можно найти: [слово, откуда, картинка, действие, подпись] */
function all(names) {
  const L = [], S = R.S, img = U.img; for (const [k, n] of Object.entries(names)) if (k !== 'find') L.push([n, 'Раздел', ico(k), 'open:' + k, safe(k)[0]]); L.push(['Машины', 'Раздел', ico('car'), 'open:car', safe('car')[0]]);
  for (const r of D.RECIPES) L.push([D.ITEMS[r.id].n, 'Сделать', img(r.id), 'open:craft:' + U.craftKind(r.id), Object.entries(r.cost).map(([k, n]) => `${U.name(k).toLowerCase()} ${R.avail(k)}/${n}`).join(', ')]);
  for (const k in Guide.FIND) L.push([U.name(k), 'Где найти', img(k), 'open:guide:Где найти~' + k, `есть ${R.avail(k)}. ${Guide.FIND[k].t}`]); for (const s of S.inv) L.push([U.name(s.id), 'В сумке', img(s.id), 'pickup:' + s.id, s.n ? `${s.n} шт.` : `прочность ${round(s.d)}%`]);
  for (const [k, b] of Object.entries(D.BUILD)) if (b.cost) L.push([U.name(k), 'Построить', img(k), 'build:' + k, Object.entries(b.cost).map(([i, n]) => `${U.name(i).toLowerCase()} ${R.avail(i)}/${n}`).join(', ')]); S.folk.forEach(f => L.push([f.n, 'Житель', U.face(f), 'open:town:Люди', D.JOBS[f.job] || ''])); for (const [k, p] of Object.entries(PLACES)) if (S.seen.includes(k)) L.push([p[2], 'Место', ico('map'), 'goto:' + k, `${round(hypot(p[0] - X.hero().x, p[1] - X.hero().z))} м, герой дойдёт сам`]);
  S.cars.forEach((c, i) => L.push([D.CARS[c.t].n, 'Машина', img('car_' + c.t), 'open:car', `состояние ${round(c.hp)}%, топливо ${round(c.fuel)} л`])); return L;
}
const plain = s => String(s).toLowerCase().replaceAll('ё', 'е');
export function hits(q, names) {
  const w = plain(q).trim(); if (!w) return '<p class="note">Начни печатать: покажу, где вещь лежит, из чего её делают и кто за неё отвечает.</p>'; const L = all(names).map(h => { const n = plain(h[0]); return [n === w ? 0 : n.startsWith(w) ? 1 : n.split(/[\s«-]+/).some(p => p.startsWith(w)) ? 2 : n.includes(w) ? 3 : 9, h]; }).filter(h => h[0] < 9).sort((a, b) => a[0] - b[0] || a[1][0].length - b[1][0].length).slice(0, 24);
  return L.length ? `<div class="list hitl">${L.map(([, [n, from, pic, a, t]]) => `<button class="row" data-a="${U.esc(a)}">${pic}<div><b>${U.esc(n)}</b><p>${U.esc(t)}</p></div><em>${from}</em></button>`).join('')}</div>` : `<p class="note">«${U.esc(q)}» не нашлось. Проверь слово или загляни в «Памятку».</p>`;
}
/** Печать в поле: на главном экране первая буква открывает поиск */
export function typing(v, page, names, open) { last = v.slice(0, 30); if (page === 'hub' && last.trim()) { open('find'); const e = document.getElementById('seek'); e.focus(); e.setSelectionRange(99, 99); return; } const h = document.getElementById('hits'); if (h) h.innerHTML = hits(last, names); }
export const reset = () => { last = ''; };
/** Отбор вещей в сумке */
export const SORTS = { all: ['Всё', () => 1], arms: ['Оружие', id => D.ITEMS[id].wpn || /ammo|shells|arrow|bolts|rocket|grenade|molotov|flask/.test(id)], food: ['Еда', id => D.ITEMS[id].eat], med: ['Лечение', id => D.ITEMS[id].med || /bandage|serum|filter|mask|herb/.test(id)], gear: ['Одежда', id => D.ITEMS[id].gear], raw: ['Материалы', id => !D.ITEMS[id].wpn && !D.ITEMS[id].eat && !D.ITEMS[id].med && !D.ITEMS[id].gear && !/ammo|shells|arrow|bolts|rocket/.test(id)] };
let sort = 'all'; export const setSort = k => { sort = SORTS[k] ? k : 'all'; };
export const chips = L => { const T = Object.entries(SORTS).map(([k, [n, f]]) => [k, n, L.filter(s => f(s.id)).length]).filter(q => q[2] || q[0] === 'all'); if (!T.some(q => q[0] === sort)) sort = 'all'; return `<div class="chips">${T.map(([k, n, c]) => `<button class="${k === sort ? 'on' : ''}" data-a="bagf:${k}">${n} <small>${c}</small></button>`).join('')}</div>`; };
/** Тяжёлое вперёд: сразу видно, что выкинуть */
export const sorted = L => L.filter(s => SORTS[sort][1](s.id)).sort((a, b) => (D.ITEMS[b.id].wpn ? 1 : 0) - (D.ITEMS[a.id].wpn ? 1 : 0) || D.ITEMS[b.id].w * (b.n || 1) - D.ITEMS[a.id].w * (a.n || 1));
export const check = names => { let e = ''; for (const k in LIVE) { try { const [t] = LIVE[k](); if (/undefined|NaN|\[object/.test(t)) e += ' ' + k; } catch (x) { e += ` ${k}: ${x.message}`; } } for (const w of ['топор', 'дерево', 'га', 'карта']) if (!hits(w, names).includes('data-a')) e += ` нет «${w}»`; return e; };
