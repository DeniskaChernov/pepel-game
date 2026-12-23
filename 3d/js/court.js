// Суд: раз в несколько дней двое жителей приходят со спором. Решения складываются в обычай посёлка. Состояние в S.d.court и S.d.cust
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as ui from './ui.js';

const { min, max, random } = Math, clamp = (v, a, b) => max(a, min(b, v));
const who = t => { const c = R.S.d.court; return t.replaceAll('{a}', c.a).replaceAll('{b}', c.b); };
export function dawn() {
  const S = R.S, d = S.d, c = d.court;
  if (c) { if (!S.folk.some(f => f.n === c.a) || !S.folk.some(f => f.n === c.b)) d.court = null; else if (S.day - c.day >= 3) { const p = C.officer('premier'); if (p) settle(p.tem === 'hard' ? 1 : p.tem === 'kind' ? 0 : 2, 1); else { S.morale = max(0, S.morale - 5); d.court = null; ui.msg(`${c.a} и ${c.b} не дождались суда. Люди недовольны`, 'bad'); } } return; }
  if (!C.hall() || S.day < (d.courtAt || 0)) return; const L = S.folk.filter(f => f.job !== 'away' && f.job !== 'mate'); if (L.length < 4) return;
  const i = random() * L.length | 0, j = (i + 1 + (random() * (L.length - 1) | 0)) % L.length, left = D.COURT.map((_, k) => k).filter(k => !(d.courtSeen || []).includes(k)), k = left.length ? left[random() * left.length | 0] : random() * D.COURT.length | 0;
  d.courtSeen = left.length > 1 ? [...(d.courtSeen || []), k] : []; d.court = { k, a: L[i].n, b: L[j].n, day: S.day }; d.courtAt = S.day + 4; ui.msg(`${L[i].n} и ${L[j].n} просят суда. Загляни в ратушу`, 'good');
}
/** Решение: милость, порядок или договор */
export function settle(i, byPremier) {
  const S = R.S, d = S.d, c = d.court; if (!c) return; const q = D.COURT[c.k], [, text, e] = q.o[i], was = C.custom(), kind = ['mercy', 'order', 'deal'][i], f = n => S.folk.find(p => p.n === n), t = who(text);
  S.morale = clamp(S.morale + (e.mood || 0), 0, 100); d.know += e.know || 0; for (const [k, n] of Object.entries(e.st || {})) S.stock[k] = max(0, (S.stock[k] || 0) + n); for (const [k, n] of [['a', e.a], ['b', e.b]]) { const p = f(c[k]); if (p && n) p.fr = clamp((p.fr || 0) + n, 0, 100); }
  if (e.go && S.folk.length > 4) { const p = f(c[e.go]); if (p && !p.post) S.folk.splice(S.folk.indexOf(p), 1); }
  d.cust[kind]++; d.court = null; if (!byPremier) R.xp(25); const now = C.custom(), fresh = now !== was && now ? `\n\nТак решали уже не раз, и это стало обычаем. ${D.CUSTOM[now].n}: ${D.CUSTOM[now].t}` : '';
  if (byPremier) { C.log(`Суд: ${q.n.toLowerCase()}. ${t}`); ui.msg('Премьер решает спор без тебя', ''); } else ui.dialog(q.n, t + fresh, [['Быть по сему', ui.refresh]]); R.H.sync();
}
export function open() { const c = R.S.d.court; if (!c) return; const q = D.COURT[c.k]; ui.dialog(q.n, who(q.t), [...q.o.map((o, i) => [who(o[0]), () => settle(i), i ? '' : 'pri']), ['Подумать']]); }
export function card(btn) { const c = R.S.d.court, k = C.custom(), n = k && D.CUSTOM[k]; return (c ? `<div class="row np wide due"><div><b>Суд ждёт: ${D.COURT[c.k].n.toLowerCase()}</b><p>${c.a} и ${c.b}. Осталось дней: ${max(0, 3 - R.S.day + c.day)}</p></div>${btn('court', 'Рассудить', 'pri')}</div>` : '') + (n ? `<div class="row np wide"><div><b>Обычай: ${n.n.toLowerCase()}</b><p>${n.t}</p></div></div>` : ''); }
