// «Подкидной дурак» на 36 карт. Правила — функции над G без интерфейса, их же гоняет самопроверка. Экран — #cards
import * as D from './data.js';
import * as R from './game.js';
import * as ui from './ui.js';

const { min, random, floor } = Math, pick = L => L[random() * L.length | 0], $ = id => document.getElementById(id), SUIT = '♠♥♦♣', RANK = { 6: '6', 7: '7', 8: '8', 9: '9', 10: '10', 11: 'В', 12: 'Д', 13: 'К', 14: 'Т' };
let X, G = null, timer = 0; export const init = ctx => { X = ctx; }; export const game = () => G;
const other = w => w === 'me' ? 'op' : 'me';
export const beats = (b, a, t) => b.s === a.s ? b.r > a.r : b.s === t;
/** Новая партия. Первым ходит тот, у кого младший козырь */
export function deal(name = 'Сосед', stake = 0, cheat = .2) {
  const K = []; for (let s = 0; s < 4; s++) for (let r = 6; r < 15; r++) K.push({ s, r }); for (let i = K.length; i-- > 1;) { const j = floor(random() * (i + 1)); [K[i], K[j]] = [K[j], K[i]]; } const me = K.splice(0, 6), op = K.splice(0, 6), t = K[0].s, low = H => min(99, ...H.filter(c => c.s === t).map(c => c.r));
  return G = { name, stake, cheat, deck: K, trump: K[0], t, me, op, table: [], att: low(op) < low(me) ? 'op' : 'me', take: 0, cap: 6, out: 0, over: '', say: '' };
}
const def = () => other(G.att), open = () => G.table.find(p => !p.b), ranks = () => new Set(G.table.flatMap(p => [p.a.r, p.b?.r]));
export const canAttack = c => G.table.length < G.cap && (!G.table.length || ranks().has(c.r));
function put(w, c) { G[w].splice(G[w].indexOf(c), 1); return c; }
/** Ход картой c за сторону w: подкинуть или отбиться. force — отбой мимо правил (жульничество) */
export function play(w, c, force) {
  if (G.over || !G[w].includes(c)) return false; if (w === G.att) { if (!G.table.length) G.cap = min(6, G[def()].length); if (!canAttack(c) || G.table.length && open() && !G.take) return false; G.table.push({ a: put(w, c) }); return true; }
  const p = open(); if (!p || G.take || !force && !beats(c, p.a, G.t)) return false; p.b = put(w, c); if (force) p.x = 1; return true;
}
function refill(first) { for (const w of [first, other(first)]) while (G[w].length < 6 && G.deck.length) G[w].push(G.deck.pop()); if (!G.deck.length) { const a = !G.me.length, b = !G.op.length; if (a || b) G.over = a && b ? 'draw' : a ? 'me' : 'op'; } }
/** Конец захода: бито или защитник забирает стол */
export function endRound() { if (!G.table.length || open() && !G.take) return false; const a = G.att; if (G.take) G[def()].push(...G.table.flatMap(p => p.b ? [p.a, p.b] : [p.a])); else { G.out += G.table.length * 2; G.att = def(); } G.table = []; G.take = 0; refill(a); return true; }
export function giveUp(w) { if (w !== def() || !open()) return false; G.take = 1; return true; }
/** «Жулик!»: поймал — соперник забирает стол, ошибся — карта из колоды тебе */
export function accuse() { const x = G.table.some(p => p.x); if (x) { G.op.push(...G.table.flatMap(p => p.b ? [p.a, p.b] : [p.a])); G.table = []; G.take = 0; G.att = 'me'; refill('me'); G.say = pick(D.CARDTALK.caught); R.S.d.cards.caught++; return true; } if (G.deck.length) G.me.push(G.deck.pop()); G.say = pick(D.CARDTALK.wrong); return false; }
const cost = c => c.r + (c.s === G.t ? 20 : 0), cheap = L => L.sort((a, b) => cost(a) - cost(b))[0];
/** Один ход соперника. false — ждёт игрока */
export function think(w = 'op') {
  if (G.over) return false; const H = G[w]; if (w === G.att) { const L = H.filter(canAttack); if (!G.table.length) return play(w, cheap(L)); if (open() && !G.take) return false; const c = cheap(L.filter(c => c.s !== G.t || !G.deck.length)); if (c && (!G.take || c.r < 12)) return play(w, c); G.say = pick(G.take ? ['Забирай!', 'Кушай, не обляпайся'] : D.CARDTALK.bita); return endRound(); }
  const p = open(); if (!p || G.take) return false; const c = cheap(H.filter(c => beats(c, p.a, G.t))); if (c && !(cost(c) > 30 && G.deck.length > 14)) return play(w, c); const x = w === 'op' && random() < G.cheat && cheap(H.filter(c => c.s !== G.t && !beats(c, p.a, G.t))); if (x) return play(w, x, 1); G.say = pick(D.CARDTALK.take); return giveUp(w);
}

// ---------- стол на экране ----------
export function invite(name, who) { const L = [10, 30].map(n => [`Ставка ${n} жетонов`, () => start(name, n), n === 10 ? 'pri' : '']); ui.dialog('Подкидной дурак', `${name} тасует колоду так, будто она что-то ему должна.\n\n«Сыграем? Только я предупреждаю: я честный». Если карта побита не по правилам, жми «Жулик!».`, [...L, ['На интерес', () => start(name, 0), ''], ['Не сейчас']], who); }
export function start(name, stake) { if (stake && !R.pay({ tokens: stake })) return ui.msg('Не хватает жетонов на ставку', 'bad'); R.S.d.cards = { won: 0, lost: 0, caught: 0, ...R.S.d.cards }; deal(name, stake); $('cards').hidden = false; draw(); wait(); }
const wait = (ms = 900) => { clearTimeout(timer); const g = G; timer = setTimeout(() => { if (G !== g || !G) return; if (think()) { X.snd('item', .4); draw(); wait(); } else draw(); }, ms); };
const face = (c, i, off) => `<button class="cd s${c.s}${c.s === G.t ? ' trump' : ''}" ${i === undefined ? 'tabindex="-1"' : `data-c="${i}"`} ${off ? 'disabled' : ''} aria-label="${RANK[c.r]} ${SUIT[c.s]}"><b>${RANK[c.r]}</b><i>${SUIT[c.s]}</i></button>`;
function draw() {
  const e = $('cards'), mine = G.att === 'me', o = open(), can = c => mine ? (!G.table.length || !o || G.take) && canAttack(c) : !!o && !G.take && beats(c, o.a, G.t), H = [...G.me].sort((a, b) => cost(a) - cost(b)); if (G.over) return over();
  const tip = mine ? !G.table.length ? 'Твой ход: положи карту' : G.take ? 'Он берёт. Можно подкинуть ещё' : o ? 'Думает…' : 'Подкинь или бито' : o && !G.take ? 'Отбивайся или бери' : 'Соперник ходит';
  e.innerHTML = `<header><b>${ui.esc(G.name)}</b><span>карт: ${G.op.length}</span><em>${ui.esc(G.say)}</em><span>${G.stake ? `На кону ${G.stake * 2}` : 'На интерес'}</span><button class="x" data-k="quit" aria-label="Сдаться">×</button></header>
    <div class="tb"><div class="dk"><div class="cd back"><b>${G.deck.length}</b></div>${face(G.trump)}</div><div class="pl">${G.table.map(p => `<div>${face(p.a)}${p.b ? face(p.b) : ''}</div>`).join('') || '<p>Стол пуст</p>'}</div></div>
    <div class="bt"><p>${tip}</p>${mine && G.table.length && (!o || G.take) ? `<button class="btn pri" data-k="end">${G.take ? 'Пусть берёт' : 'Бито'}</button>` : ''}${!mine && o && !G.take ? '<button class="btn" data-k="take">Беру</button>' : ''}${G.table.some(p => p.b) && mine ? '<button class="btn bad" data-k="liar">Жулик!</button>' : ''}</div><div class="hd">${H.map(c => face(c, G.me.indexOf(c), !can(c))).join('')}</div>`;
  e.onclick = q => { const b = q.target.closest('[data-c],[data-k]'); if (!b || !G) return; const k = b.dataset.k; G.say = ''; if (k === 'quit') { G.over = 'op'; return over(); } if (k === 'end') endRound(); else if (k === 'take') giveUp('me'); else if (k === 'liar') { X.snd(accuse() ? 'good' : 'bad'); } else if (!play('me', G.me[+b.dataset.c])) return; else X.snd('item', .6); draw(); if (G && !G.over) wait(); };
}
function over() {
  const g = G, w = g.over, d = R.S.d.cards; clearTimeout(timer); G = null; $('cards').hidden = true; if (w === 'draw') { if (g.stake) R.add('tokens', g.stake); return ui.dialog('Ничья', 'Оба умные. Обидно до слёз. Ставка вернулась.', [['Разойтись']]); } const win = w === 'me'; win ? d.won++ : d.lost++; if (win) { if (g.stake) R.add('tokens', g.stake * 2); R.xp(15); R.S.morale = min(100, R.S.morale + 1); X.snd('good'); }
  ui.dialog(win ? 'Ты не дурак' : 'Ты дурак', `«${pick(win ? D.CARDTALK.win : D.CARDTALK.lose)}», ${g.name}.\n\n${g.stake ? win ? `Выигрыш: ${g.stake} жетонов. ` : `Минус ${g.stake} жетонов. ` : ''}Счёт: побед ${d.won}, поражений ${d.lost}.`, [['Ещё партию', () => invite(g.name)], ['Хватит']]);
}
export function quit() { clearTimeout(timer); G = null; $('cards').hidden = true; }
export function cand(c, f) { const h = X.hero; if (h.car || h.ride) return; for (const o of X.placed) if (o.p.id === 'cardtable' && Math.hypot(o.x - f.x, o.z - f.z) < 2.1) c(.6, { t: 'Сыграть в дурака', x: o.x, z: o.z, do: () => { const S = R.S.folk, p = S.length ? pick(S) : null; invite(p ? p.n : 'Дед Митяй'); } }); }
