// Навыки: шесть ветвей по пять ступеней. Ступень даёт прибавку и свой приём, на третьей и пятой выбирают один перк из двух, соседние ветви соединяют синапсы. Уровни лежат в S.sk, перки и синапсы — в S.d.perk.
import * as D from './data.js';
import * as R from './game.js';

const { max, min, floor } = Math, ORDER = ['melee', 'guns', 'craft', 'leader', 'survival', 'vitality'], HUE = { melee: '#e0705c', guns: '#e8b25a', craft: '#5fd2c8', leader: '#9db4f0', survival: '#93c46a', vitality: '#e58aa8' };
/** Всё, что можно открыть: {id, t: вид, k: ветвь, i: ступень} */
export const NODES = [...ORDER.flatMap(k => [...[1, 2, 3, 4, 5].map(i => ({ id: k + i, t: 'skill', k, i })), ...D.PERKS[k].flatMap((T, j) => T.map(p => ({ id: p[0], t: 'perk', k, i: [3, 5][j], p })))]), ...Object.keys(D.SYN).map(id => ({ id, t: 'syn', of: D.SYN[id].of }))];
const at = id => NODES.find(n => n.id === id);
export const lit = n => n.t === 'skill' ? R.S.sk[n.k] >= n.i : R.perk(n.id);
/** Можно ли открыть сейчас: 1 — да, 0 — нет, строка — чего не хватает */
export function why(n) {
  const S = R.S; if (lit(n)) return 'Уже открыто'; if (n.t === 'perk') { const T = D.PERKS[n.k][n.i === 3 ? 0 : 1], o = T.find(p => R.perk(p[0])); return o ? `Уже выбран «${o[1]}»` : S.sk[n.k] >= n.i ? '' : `Нужна ступень ${n.i}: ${D.SKILLS[n.k].n.toLowerCase()}`; }
  if (n.t === 'skill' && S.sk[n.k] < n.i - 1) return 'Сначала предыдущая ступень'; if (n.t === 'syn') { const no = n.of.find(k => S.sk[k] < 3); if (no) return `Нужны обе ветви на 3 ступени: ${D.SKILLS[no].n.toLowerCase()}`; } return S.pts ? '' : 'Нет свободных очков';
}
export function grow(id) { const n = at(id); if (!n || why(n)) return false; if (n.t === 'skill') R.learn(n.k); else if (n.t === 'perk') R.takePerk(id); else { R.S.pts--; R.S.d.perk.push(id); R.H.msg(`Синапс: ${D.SYN[id].n}`, 'good'); } fresh = id; return true; }
let fresh = null, cur = 'melee'; const HOW = { melee: 'Растёт, когда бьёшь врагов', guns: 'Растёт, когда попадаешь', craft: 'Растёт от ремонта, стройки и верстака', leader: 'Растёт от торговли, новых людей и жизни посёлка', survival: 'Растёт от добычи и обыска', vitality: 'Растёт, когда тебя ранят' };
const GLYPH = { melee: 'M-8 8L6-6M6-6l3-3M-4 2l5 5M-9 5l4 4', guns: 'M-9-3h17v4H-1l-2 7h-5l1-7h-2zM8-3v-3', craft: 'M-8 8l8-8M0 0a5 5 0 107-7l-3 4-3-1-1-3 4-3a5 5 0 00-4 10', leader: 'M-7 9V-9M-7-8h13l-4 4 4 4H-7', survival: 'M0 10V-2M0-10l7 9H-7zM0-3l8 9H-8z', vitality: 'M0 8C-14-2-7-11 0-5 7-11 14-2 0 8z' };
const icon = k => `<svg class="gl" viewBox="-12 -12 24 24" style="--h:${HUE[k]}" aria-hidden="true"><path d="${GLYPH[k]}"/></svg>`, pips = k => `<i class="pp5" style="--h:${HUE[k]}">${[1, 2, 3, 4, 5].map(i => `<u class="${R.S.sk[k] >= i ? 'on' : ''}"></u>`).join('')}</i>`, done = k => min(1, (R.S.d.deed[k] || 0) / D.DEED[R.S.sk[k]]);
/** Страница: слева ветви, справа дорога выбранной ветви, развилки перков и синапсы с соседями */
export function page(sel, btn) {
  const S = R.S, wait = new Set(R.freePerk().map(q => q[0])); if (ORDER.includes(sel)) cur = sel; const k = cur, lv = S.sk[k], K = D.SKILLS[k];
  const step = i => { const [n, t] = D.STEPS[k][i - 1], on = lv >= i, next = lv === i - 1; return `<li class="${on ? 'on' : next ? 'next' : ''} ${fresh === k + i ? 'new' : ''}"><i class="dot">${i}</i><b>${n}</b><p>${t}</p>${next && S.pts ? btn(`grow:${k}${i}`, 'Открыть', 'pri') : ''}</li>`; };
  const perk = (p, i) => { const n = at(p[0]), on = lit(n), T = D.PERKS[k][i === 3 ? 0 : 1], shut = !on && T.some(q => R.perk(q[0])), can = !why(n); return `<div class="prk ${on ? 'on' : shut ? 'shut' : ''} ${fresh === p[0] ? 'new' : ''}"><b>${p[1]}</b><p>${p[2]}</p>${on ? '<em class="ok">Выбран</em>' : can ? btn('grow:' + p[0], 'Выбрать', 'pri') : ''}</div>`; };
  const syn = id => { const n = at(id), Q = D.SYN[id], w = why(n), on = lit(n), o = Q.of.find(q => q !== k); return `<div class="prk sy ${on ? 'on' : ''} ${fresh === id ? 'new' : ''}"><b>${Q.n}</b><p>${Q.t}</p><p class="of">${icon(k)}${icon(o)} ${Q.of.map(q => `${D.SKILLS[q].n.toLowerCase()} ${min(3, S.sk[q])} из 3`).join(', ')}</p>${on ? '<em class="ok">Соединены</em>' : w ? '' : btn('grow:' + id, 'Соединить', 'pri')}</div>`; };
  const html = `<div class="skl"><div class="cats">${ORDER.map(q => `<button class="${q === k ? 'on' : ''}" data-a="node:${q}">${icon(q)}<span>${D.SKILLS[q].n}${pips(q)}</span>${wait.has(q) ? '<mark>перк</mark>' : ''}</button>`).join('')}</div>
    <div class="skm" style="--h:${HUE[k]}"><div class="skh"><div><h3>${K.n}</h3><p>Каждая ступень: ${K.t[0].toLowerCase() + K.t.slice(1)}</p></div><p class="pt"><b>${S.pts}</b> ${R.plural(S.pts, 'свободное очко', 'свободных очка', 'свободных очков')}</p></div>
    ${lv < 5 ? `<p class="deed">${HOW[k]}: ${floor(S.d.deed[k] || 0)} из ${D.DEED[lv]} до ступени ${lv + 1}<i class="bar"><u style="width:${done(k) * 100}%"></u></i></p>` : '<p class="deed">Выше ступеней нет: дальше тебе учиться не у кого</p>'}
    <ol class="road5" style="--n:${max(0, lv - 1) / 4}">${[1, 2, 3, 4, 5].map(step).join('')}</ol>
    ${[3, 5].map((i, j) => `<section><h4>Перк ступени ${i}: один из двух, навсегда</h4><div class="fk">${D.PERKS[k][j].map(p => perk(p, i)).join('')}</div></section>`).join('')}
    <section><h4>Синапсы с соседними ветвями: стоят одно очко</h4><div class="fk">${Object.keys(D.SYN).filter(id => D.SYN[id].of.includes(k)).map(syn).join('')}</div></section></div></div>`; fresh = null; return html;
}
