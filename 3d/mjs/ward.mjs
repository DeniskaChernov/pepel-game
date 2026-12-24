// Районы: указатель в S.put (id ward_<вид>) собирает постройки вокруг себя, староста усиливает район и просит о своём. Старосту помнит житель: f.el = p.wid
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as ui from './ui.js';

const { min, max, hypot, random } = Math;
export const RAD = 26, kindOf = p => p.id.slice(5), list = () => R.S ? R.S.put.filter(p => p.id.startsWith('ward_')) : [], lim = () => 1 + C.rank().i;
export const elder = p => R.S.folk.find(f => f.el === p.wid && !f.post), at = (x, z) => list().find(p => R.here(p) && hypot(p.x - x, p.z - z) < RAD);
const near = (p, id) => D.HOUSES[id] || !D.BUILD[id] ? R.mine().filter(s => s[1] === id && R.regOf(s[0]) === (p.r || 0) && hypot(s[2] - p.x, s[3] - p.z) < RAD).length : R.S.put.filter(o => o.id === id && (o.r || 0) === (p.r || 0) && hypot(o.x - p.x, o.z - p.z) < RAD).length;
/** Очки: дом 2, постройка 1, одинаковых считается не больше трёх */
export const score = p => D.WARDS[kindOf(p)].of.reduce((a, id) => a + min(3, near(p, id)) * (D.BUILD[id] ? 1 : 2), 0);
export const STEPS = [3, 6, 10], level = p => STEPS.filter(n => score(p) >= n).length, order = p => D.ORDERS[p.ord] || D.ORDERS.norm, boost = p => { const e = elder(p); return Math.round((!e ? 1 : (e.pro === D.WARDS[kindOf(p)].pro ? 2 : 1.5) * nature(e).k) * order(p).k * 100) / 100; };
/** Характер постоянен: выводится из имени, в сохранение не пишется */
export const nature = f => D.NATURES[[...f.n].reduce((a, c) => a + c.charCodeAt(0), 0) % D.NATURES.length];
export const setOrder = id => { const p = picked(); if (p && D.ORDERS[id]) { p.ord = id; ui.msg(`«${p.n}»: ${D.ORDERS[id].n.toLowerCase()}`, 'good'); R.H.sync(); } };
/** Сила районов одного вида: уровень на вклад старосты */
export const pow = k => list().reduce((a, p) => a + (kindOf(p) === k ? level(p) * boost(p) : 0), 0);
export function why(q, keep) { const L = list().filter(p => p !== keep); if (L.length >= lim()) return `Районов может быть ${lim()}: больше даст новый ранг`; return L.some(p => R.here(p) && hypot(p.x - q.x, p.z - q.z) < RAD * 1.5) ? 'Слишком близко к другому району' : ''; }

/** После любой перемены в мире: имя новому району, рост уровня, выполненные просьбы */
export function sync() {
  const S = R.S; for (const p of list()) {
    const k = kindOf(p), W = D.WARDS[k]; if (!p.wid) { p.wid = S.d.tid++; p.n = W.names.find(n => !list().some(o => o.n === n)) || W.names[0]; ui.msg(`Основан район «${p.n}». Назначь старосту в ратуше`, 'good'); }
    const l = level(p); if (l > (p.best || 0)) { p.best = l; R.xp(25 * l); ui.banner([`Район: уровень ${l}`, p.n, W.fx(l * boost(p)), W.c]); }
    if (p.ask && near(p, p.ask.id) > p.ask.have) { const e = elder(p); S.morale = min(100, S.morale + 6); S.d.know += 3; if (e) e.fr = min(100, (e.fr || 0) + 10); ui.msg(`«${p.n}»: просьба выполнена, люди довольны`, 'good'); p.ask = null; }
  }
}
/** Дело района: спор, свадьба, забастовка. Ответ меняет настроение, склад и дружбу старосты */
export function trouble(p, i = random() * D.WARDEV.length | 0) {
  const S = R.S, e = elder(p), q = D.WARDEV[i]; if (!e) return; const o = list().filter(x => x !== p), v = o.length ? o[random() * o.length | 0].n : 'Хутор Гнилуши', T = s => s.replaceAll('{e}', e.n).replaceAll('{w}', p.n).replaceAll('{v}', v);
  ui.dialog(q.n, T(q.t), q.a.map(([b, t, fx]) => [T(b), () => {
    S.morale = max(0, min(100, S.morale + (fx.mor || 0))); S.d.know += fx.know || 0; e.fr = min(100, (e.fr || 0) + (fx.fr || 0)); const L = []; for (const k in fx.stock || {}) { const was = S.stock[k] || 0; S.stock[k] = max(0, was + fx.stock[k]); const n = Math.round(S.stock[k] - was); if (n) L.push(`${D.ITEMS[k].n} ${n > 0 ? '+' : ''}${n}`); }
    if (fx.mor) L.push(`Настроение ${fx.mor > 0 ? '+' : ''}${fx.mor}`); if (fx.know) L.push(`Знания +${fx.know}`); C.log(`«${p.n}»: ${q.n.toLowerCase()}`); ui.dialog(q.n, T(t) + (L.length ? ' ' + L.join(', ') + '.' : '')); R.H.sync();
  }, '']), e);
}
export function dawn() {
  const S = R.S, E = list().filter(p => elder(p) && level(p)); if (E.length && S.day >= (S.d.wardEv || 0)) { S.d.wardEv = S.day + 3 + (random() * 3 | 0); trouble(E[random() * E.length | 0]); }
  for (const p of list()) {
    const N = elder(p) && nature(elder(p)), mo = order(p).m + (N ? N.m : 0); S.morale = max(0, min(100, S.morale + mo)); if (N?.know) S.d.know += N.know; if (N?.take) S.stock.tokens = max(0, (S.stock.tokens || 0) - N.take);
    const e = elder(p), W = D.WARDS[kindOf(p)]; if (!e) { p.ask = null; continue; }
    if (p.ask && S.day - p.ask.day >= 5) { p.ask = null; S.morale = max(0, S.morale - 4); ui.msg(`«${p.n}»: просьбу так и не выполнили`, 'bad'); }
    if (!p.ask && S.day >= (p.askAt || 0)) { const L = W.of.filter(id => id !== 'plaza' && near(p, id) < 3 && (D.BUILD[id] || D.HOUSES[id]) && !(D.BUILD[id] || D.HOUSES[id]).line && !((D.BUILD[id] || D.HOUSES[id]).tech && !C.tech((D.BUILD[id] || D.HOUSES[id]).tech))).sort((a, b) => near(p, a) - near(p, b)), id = L[random() * min(3, L.length) | 0]; if (id) { p.ask = { id, day: S.day, have: near(p, id) }; p.askAt = S.day + 4; ui.msg(`${e.n}, «${p.n}»: нужно построить: ${C.nameOf(id).toLowerCase()}`, 'good'); } }
    if (p.self && p.ask) { const id = p.ask.id, c = R.buildCost(id); if (Object.entries(c).every(([k, n]) => (S.stock[k] || 0) >= n * 1.5) && R.H.event('build', id, p)) { for (const k in c) S.stock[k] -= c[k]; C.log(`Староста «${p.n}» строит: ${C.nameOf(id).toLowerCase()}`); } }
  }
}
export function appoint(p, i) { const f = R.S.folk[i], old = elder(p); if (old) delete old.el; if (f && f !== old) { f.el = p.wid; ui.msg(`${f.n} теперь староста района «${p.n}»`, 'good'); } R.H.sync(); }

// ---------- экран «Районы» ----------
let sel = 0; export const pickWard = id => { sel = +id; }, picked = () => list().find(p => p.wid === sel) || list()[0];
export function page({ btn, img, esc, face }) {
  const L = list(), p = picked(), S = R.S, head = ['Районы', `Основано ${L.length} из ${lim()}. Больше районов даст новый ранг поселения`];
  if (!p) return [...head, `<p class="note">Район собирает вокруг указателя постройки одного дела. Чем их больше и чем они разнообразнее, тем сильнее район помогает всему городу.</p><div class="list">${Object.entries(D.WARDS).map(([k, w]) => `<div class="row">${img('ward_' + k)}<div><b>${w.n}</b><p>${w.fx(1)} за уровень</p></div>${btn('build:ward_' + k, 'Основать', 'pri', !R.has(R.buildCost('ward_' + k)))}</div>`).join('')}</div>`];
  const k = kindOf(p), W = D.WARDS[k], l = level(p), n = score(p), e = elder(p), c = S.folk.map((f, i) => ({ f, i })).filter(q => !q.f.post && !q.f.el && q.f.job !== 'away').sort((a, b) => (b.f.pro === W.pro) - (a.f.pro === W.pro));
  return [...head, `<div class="two"><div class="list one">${L.map(o => { const w = D.WARDS[kindOf(o)], f = elder(o); return `<button class="row pick ${o === p ? 'on' : ''}" data-a="ward:${o.wid}">${img(o.id)}<div><b>${esc(o.n)}</b><p>${w.n}, уровень ${level(o)}. ${f ? 'Староста ' + esc(f.n) : 'Нет старосты'}</p>${o.ask ? `<p class="warn">Просит: ${C.nameOf(o.ask.id).toLowerCase()}</p>` : ''}</div></button>`; }).join('')}${L.length < lim() ? btn('open:build:Районы', 'Основать ещё район') : ''}</div>
    <div class="side"><label class="inp"><span>Название</span><input data-i="wname" maxlength="18" value="${esc(p.n)}" aria-label="Название района"></label><div class="pips">${STEPS.map((_, i) => `<i class="${l > i ? 'f' : ''}"></i>`).join('')}</div><p>${l ? W.fx(l * boost(p)) : 'Пока без пользы'}. ${l < 3 ? `До уровня ${l + 1}: ещё ${STEPS[l] - n} оч.` : 'Высший уровень'}</p>
    <p class="dim">Дом даёт 2 очка, постройка 1. Одинаковых идёт в счёт не больше трёх.</p><div class="chips">${W.of.map(id => { const q = min(3, near(p, id)); return `<span class="chp ${q ? 'on' : ''}">${C.nameOf(id)}${q ? ' ' + q : ''}</span>`; }).join('')}</div>
    ${p.ask ? `<div class="row np due"><div><b>Просьба: ${C.nameOf(p.ask.id).toLowerCase()}</b><p>Осталось дней: ${max(0, 5 - S.day + p.ask.day)}. Построй внутри района</p></div>${btn('build:' + p.ask.id, 'Ставить', 'pri', !R.has(R.buildCost(p.ask.id)))}</div>` : ''}
    <h3>Староста</h3>${e ? `<div class="pers">${face(e)}<div><b>${esc(e.n)}</b><p>${D.PROS[e.pro]?.[0] || 'Житель'}. ${nature(e).n}. ${nature(e).t}. Польза района ×${boost(p)}</p></div></div><div class="chips">${Object.entries(D.ORDERS).map(([k, o]) => `<button class="chp ${order(p) === o ? 'on' : ''}" data-a="word:${k}" aria-pressed="${order(p) === o}">${o.n}</button>`).join('')}</div><p class="dim">${order(p).t}</p><button class="tog ${p.self ? 'on' : ''}" data-a="wself" role="switch" aria-checked="${!!p.self}"><i></i><span><b>Строит сам</b>Когда на складе полуторный запас</span></button>${btn('wapp:-1', 'Снять', 'bad')}` : `<p>Польза района вырастет в полтора раза, а ${D.PROS[W.pro][0].toLowerCase()} удвоит её.</p>`}${c.slice(0, 8).map(({ f, i }) => `<button class="cand" data-a="wapp:${i}">${face(f)}<span><b>${esc(f.n)}</b>${D.PROS[f.pro]?.[0] || 'Житель'}${f.pro === W.pro ? ', подходит' : ''}</span></button>`).join('') || '<p>Нет свободных людей.</p>'}</div></div>`];
}
