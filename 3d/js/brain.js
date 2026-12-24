// Навыки как нейронная сеть: из ядра растут шесть ветвей, узлы открываются по порядку, соседние ветви соединяют синапсы. Уровни лежат в S.sk, перки и синапсы — в S.d.perk.
import * as D from './data.js';
import * as R from './game.js';

const { cos, sin, PI, max, round } = Math, ORDER = ['melee', 'guns', 'craft', 'leader', 'survival', 'vitality'], HUE = { melee: '#e0705c', guns: '#e8b25a', craft: '#5fd2c8', leader: '#9db4f0', survival: '#93c46a', vitality: '#e58aa8' };
const W = 1060, H = 660, Z = .76, polar = (a, r) => [W / 2 + cos(a) * r * 1.5, H / 2 + sin(a) * r * .94], ang = k => -PI / 2 + ORDER.indexOf(k) * PI / 3 + PI / 6;
/** Узлы сети: {id, t: вид, k: ветвь, x, y, i: ступень}. Ветви чуть изогнуты, перки растут сбоку от третьей и пятой ступени */
export const NODES = (() => {
  const L = [{ id: 'core', t: 'core', x: W / 2, y: H / 2 }];
  for (const k of ORDER) { const a = ang(k); for (let i = 1; i < 6; i++) { const [x, y] = polar(a + sin(i * .9) * .09, 58 + i * 49); L.push({ id: k + i, t: 'skill', k, i, x, y }); } D.PERKS[k].forEach((T, j) => T.forEach((p, s) => { const [x, y] = polar(a + (s ? 1 : -1) * (j ? .2 : .25), j ? 318 : 232); L.push({ id: p[0], t: 'perk', k, i: [3, 5][j], p, x, y }); })); }
  ORDER.forEach((k, i) => { const n = ORDER[(i + 1) % 6], s = Object.keys(D.SYN).find(q => D.SYN[q].of.includes(k) && D.SYN[q].of.includes(n)), [x, y] = polar(ang(k) + PI / 6, 160); L.push({ id: s, t: 'syn', x, y, of: D.SYN[s].of }); });
  return L;
})();
const at = id => NODES.find(n => n.id === id);
export const lit = n => n.t === 'core' || (n.t === 'skill' ? R.S.sk[n.k] >= n.i : R.perk(n.id));
/** Можно ли открыть узел сейчас: 1 — да, 0 — нет, строка — чего не хватает */
export function why(n) {
  const S = R.S; if (lit(n)) return 'Узел открыт'; if (n.t === 'perk') { const T = D.PERKS[n.k][n.i === 3 ? 0 : 1], o = T.find(p => R.perk(p[0])); return o ? `Уже выбран «${o[1]}»` : S.sk[n.k] >= n.i ? '' : `Нужна ступень ${n.i}: ${D.SKILLS[n.k].n.toLowerCase()}`; }
  if (n.t === 'skill' && S.sk[n.k] < n.i - 1) return 'Сначала предыдущий узел'; if (n.t === 'syn') { const no = n.of.find(k => S.sk[k] < 3); if (no) return `Нужны обе ветви на 3 ступени: ${D.SKILLS[no].n.toLowerCase()}`; } return S.pts ? '' : 'Нет свободных очков';
}
export function grow(id) { const n = at(id); if (!n || n.t === 'core' || why(n)) return false; if (n.t === 'skill') R.learn(n.k); else if (n.t === 'perk') R.takePerk(id); else { R.S.pts--; R.S.d.perk.push(id); R.H.msg(`Синапс: ${D.SYN[id].n}`, 'good'); } fresh = id; return true; }
let fresh = null, view = null; const HOW = { melee: 'Растёт от ударов по врагам', guns: 'Растёт от попаданий', craft: 'Растёт от ремонта, стройки и верстака', leader: 'Растёт от торговли, новых людей и жизни посёлка', survival: 'Растёт от добычи и обыска', vitality: 'Растёт от полученных ран' };
const wire = (a, b, on, col, d = '') => { const mx = (a.x + b.x) / 2 + (a.y - b.y) * .12, my = (a.y + b.y) / 2 + (b.x - a.x) * .12, p = `M${round(a.x)} ${round(a.y)}Q${round(mx)} ${round(my)} ${round(b.x)} ${round(b.y)}`; return `<path class="w ${on ? 'on' : ''} ${d}" style="--h:${col}" d="${p}"/>` + (on ? `<path class="p" style="--h:${col}" d="${p}"/>` : ''); };
const GLYPH = { core: 'M-9-3q0-8 9-8t9 8-4 8q0 5-5 5t-5-5q-4 0-4-8zM0-11v21M-9-3h5M4-3h5', melee: 'M-8 8L6-6M6-6l3-3M-4 2l5 5M-9 5l4 4', guns: 'M-9-3h17v4H-1l-2 7h-5l1-7h-2zM8-3v-3', craft: 'M-8 8l8-8M0 0a5 5 0 107-7l-3 4-3-1-1-3 4-3a5 5 0 00-4 10', leader: 'M-7 9V-9M-7-8h13l-4 4 4 4H-7', survival: 'M0 10V-2M0-10l7 9H-7zM0-3l8 9H-8z', vitality: 'M0 8C-14-2-7-11 0-5 7-11 14-2 0 8z', syn: 'M-8 0a4 4 0 118 0 4 4 0 118 0 4 4 0 11-8 0 4 4 0 11-8 0' };
export function page(sel, btn) {
  const S = R.S, cur = at(sel) || NODES.find(n => n.t !== 'core' && !why(n)) || at('core'), L = []; for (const k of ORDER) { let a = at('core'); for (let i = 1; i < 6; i++) { const b = at(k + i); L.push(wire(a, b, lit(b), HUE[k])); a = b; } }
  for (const n of NODES) if (n.t === 'perk') L.push(wire(at(n.k + n.i), n, lit(n), HUE[n.k], 'thin')); else if (n.t === 'syn') for (const k of n.of) L.push(wire(at(k + 3), n, lit(n), '#d9c6ff', 'thin'));
  const dots = NODES.map(n => { const on = lit(n), can = !on && !why(n), r = { core: 27, skill: 17, perk: 13, syn: 15 }[n.t], col = n.k ? HUE[n.k] : n.t === 'syn' ? '#d9c6ff' : 'var(--amb)'; return `<g class="n ${n.t} ${on ? 'on' : can ? 'can' : ''} ${n === cur ? 'cur' : ''} ${n.id === fresh ? 'new' : ''}" style="--h:${col}" transform="translate(${round(n.x)} ${round(n.y)})" data-a="node:${n.id}" role="button" tabindex="0" aria-label="${title(n)}${on ? ', открыт' : ''}"><circle class="hit" r="29"/><circle class="b" r="${r}"/>${n.t === 'skill' ? `<text y="5">${n.i}</text>` : n.t === 'perk' ? `<circle class="d" r="4.500"/>` : `<path d="${GLYPH[n.t]}"/>`}</g>`; }).join('');
  const names = ORDER.map(k => { const [x, y] = polar(ang(k), 352), c = cos(ang(k)); return `<g class="nm" style="--h:${HUE[k]}" transform="translate(${round(x)} ${round(max(24, Math.min(H - 14, y)))})"><path transform="translate(${c > .3 ? 14 : c < -.3 ? -14 : 0} -22)" d="${GLYPH[k]}"/><text text-anchor="middle">${D.SKILLS[k].n}</text></g>`; }).join(''); fresh = null;
  const w = why(cur), info = cur.t === 'core' ? ['Ядро', 'Навыки растут сами от того, что делаешь. Уровень даёт очко: им можно открыть узел сразу или соединить ветви. Веди ветви от ядра наружу. Когда две соседние ветви дорастут до третьей ступени, их можно соединить синапсом.'] : cur.t === 'skill' ? [`${D.SKILLS[cur.k].n}, ступень ${cur.i}`, D.SKILLS[cur.k].t + ([3, 5].includes(cur.i) ? '. Эта ступень открывает выбор одного из двух перков' : '')] : cur.t === 'perk' ? [cur.p[1], cur.p[2] + '. Выбор из двух, навсегда'] : [D.SYN[cur.id].n, D.SYN[cur.id].t];
  return `<div class="two net"><div class="field"><svg viewBox="0 0 ${W} ${H}" width="${W * Z}" height="${H * Z}">${L.join('')}${dots}${names}</svg></div><div class="side"><p class="pt"><b>${S.pts}</b> ${R.plural(S.pts, 'свободное очко', 'свободных очка', 'свободных очков')}</p><h3>${info[0]}</h3><p>${info[1]}</p>${cur.t === 'skill' && !lit(cur) && S.sk[cur.k] === cur.i - 1 ? `<p class="deed">Практика: ${Math.floor(S.d.deed[cur.k] || 0)} из ${D.DEED[cur.i - 1]}. ${HOW[cur.k]}<i class="bar" style="--c:${HUE[cur.k]}"><u style="width:${Math.min(100, (S.d.deed[cur.k] || 0) / D.DEED[cur.i - 1] * 100)}%"></u></i></p>` : ''}${cur.t === 'core' ? '' : lit(cur) ? '<p class="ok">Узел открыт</p>' : `${w ? `<p class="warn">${w}</p>` : ''}${btn('grow:' + cur.id, cur.t === 'perk' ? 'Выбрать перк' : cur.t === 'syn' ? 'Соединить ветви' : 'Открыть узел', 'pri', !!w)}`}${R.freePerk().length && cur.t !== 'perk' ? `<p>Ждёт выбора перк: ${[...new Set(R.freePerk().map(q => D.SKILLS[q[0]].n.toLowerCase()))].join(', ')}</p>` : ''}</div></div>`;
}
const title = n => n.t === 'core' ? 'Ядро' : n.t === 'skill' ? `${D.SKILLS[n.k].n} ${n.i}` : n.t === 'perk' ? n.p[1] : D.SYN[n.id].n;
/** После отрисовки: поле можно таскать пальцем, положение запоминается */
export function mount(el) {
  const f = el.querySelector('.field'); if (!f) return; if (!view) view = [(W * Z - f.clientWidth) / 2, (H * Z - f.clientHeight) / 2]; [f.scrollLeft, f.scrollTop] = view; f.onscroll = () => view = [f.scrollLeft, f.scrollTop];
  let p = null; f.onpointerdown = e => { if (e.pointerType === 'mouse') p = [e.clientX + f.scrollLeft, e.clientY + f.scrollTop]; }; f.onpointermove = e => { if (p) { f.scrollLeft = p[0] - e.clientX; f.scrollTop = p[1] - e.clientY; } }; f.onpointerup = f.onpointerleave = () => p = null;
}
