// Автобус: одиннадцать остановок, ремонт, рейсы с заставкой. Стоит у последней остановки; состояние в S.d.bus: {ok, at, seen}
import * as THREE from 'three';
import * as D from './data.js';
import * as W from './world.js';
import * as Car from './car.js';
import * as Cine from './cine.js';
import * as ui from './ui.js';
import * as R from './game.js';
import { BUS, ROADS } from './plan.js';

const { hypot, sin, cos, PI, max, min, round, atan2 } = Math; let X, q = null; const NEED = { scrap: 24, parts: 8, fuel: 4 };
export const init = ctx => { X = ctx; };
const st = () => R.S.d.bus, name = i => BUS[i][0];
/** Полоса у остановки: ось дороги по ходу движения (остановка справа) и место на ней */
export function lane(i) {
  const [, x, z] = BUS[i]; let b = null;
  for (const [w, , P] of ROADS) for (let k = 0; k < P.length - 1; k++) { const [a, c] = [P[k], P[k + 1]], dx = c[0] - a[0], dz = c[1] - a[1], L = hypot(dx, dz), t = max(0, min(1, ((x - a[0]) * dx + (z - a[1]) * dz) / L / L)), px = a[0] + dx * t, pz = a[1] + dz * t, d = hypot(px - x, pz - z); if (!b || d < b.d) b = { d, w, P, k, on: t * L, rev: -dz * (x - px) + dx * (z - pz) < 0 }; }
  const P = b.rev ? [...b.P].reverse() : b.P, k = b.rev ? P.length - 2 - b.k : b.k, A = P[k], C = P[k + 1], s = b.rev ? hypot(C[0] - A[0], C[1] - A[1]) - b.on : b.on; let s0 = s; for (let j = 0; j < k; j++) s0 += hypot(P[j + 1][0] - P[j][0], P[j + 1][1] - P[j][1]);
  return d => { let s = max(0, s0 + d), j = 0, L; while ((L = hypot(P[j + 1][0] - P[j][0], P[j + 1][1] - P[j][1])) < s && j < P.length - 2) { s -= L; j++; } s = min(s, L); const [a, c] = [P[j], P[j + 1]], ux = (c[0] - a[0]) / L, uz = (c[1] - a[1]) / L, o = b.w * .24; return { x: a[0] + ux * s - uz * o, z: a[1] + uz * s + ux * o, a: atan2(ux, uz) }; };
}
/** Поставить автобус в точку полосы; угол доворачивается плавно */
function put(p, dt, v) { const s = q.s; if (dt) { const da = ((p.a - s.a + PI) % (2 * PI) + 2 * PI) % (2 * PI) - PI; s.a += da * min(1, dt * 3); } else s.a = p.a; s.x = p.x; s.z = p.z; Car.pose(q, 0); for (const w of q.wheels) w.w.rotation.x += v * (dt || 0) / q.k.wr; }
export function enter() { if (!BUS.length) return; if (q) { q.g.removeFromParent(); q.m.dispose(); Car.still.length = 0; } const d = st(); q = Car.model({ t: 'bus', hp: d.ok ? 100 : 25, x: 0, z: 0, a: 0 }); X.scene.add(q.g); Car.still.push(q); put(lane(d.at)(0)); }
export function step() { if (!q) return; const h = X.hero, d = st(); if (!Cine.on()) q.g.visible = hypot(q.s.x - X.focus.x, q.s.z - X.focus.z) < 130; BUS.forEach(([n, x, z], i) => { if (!d.seen.includes(i) && hypot(h.x - x, h.z - z) < 14) { d.seen.push(i); if (d.ok) ui.msg(`Новая остановка: ${n}`, 'good'); } }); }
export const here = () => BUS.findIndex(([, x, z]) => hypot(X.hero.x - x, X.hero.z - z) < 9);
export function near(cand, f) { BUS.forEach(([, x, z]) => { const d = hypot(x - f.x, z - f.z); if (d < 3.2) cand(d - 1.6, { t: 'Остановка', x, z, do: () => ui.open('bus') }); }); if (q) { const d = hypot(q.s.x - f.x, q.s.z - f.z); if (d < 4.6) cand(d - 2.4, { t: st().ok ? 'Автобус' : 'Осмотреть автобус', x: q.s.x, z: q.s.z, do: () => ui.open('bus') }); } }
export const fare = i => { const a = here(); return a < 0 ? 1 : 1 + round(hypot(BUS[a][1] - BUS[i][1], BUS[a][2] - BUS[i][2]) / 350); };
export function fix() { const h = X.hero; if (hypot(h.x - q.s.x, h.z - q.s.z) > 12) return ui.msg('Автобус стоит не здесь', 'bad'); if (!R.pay(NEED)) return ui.msg('Нужно: ' + R.costText(NEED), 'bad'); st().ok = 1; R.xp(120); X.snd('good'); enter(); ui.msg('Автобус на ходу! Линия «Рассвет» открыта', 'good'); }
export function ride(i) {
  const a = here(), d = st(), h = X.hero; if (a < 0 || a === i || !d.ok) return; if (X.raiding()) return ui.msg('Сначала отбей набег', 'bad'); if (!R.pay({ fuel: fare(i) })) return ui.msg('Не хватает топлива', 'bad');
  const A = lane(a), B = lane(i), km = hypot(BUS[a][1] - BUS[i][1], BUS[a][2] - BUS[i][2]), at = () => [q.s.x, q.s.z], ya = A(8).a * 180 / PI, yb = B(-6).a * 180 / PI;   // камера летит над дорогой, перед автобусом: там нет стен
  X.snd('horn', .5);
  Cine.play([
    { t: 5.5, lin: 1, a: [0, 0, 17, ya + 38, 17, 1.5], b: [0, 0, 30, ya + 16, 24, 2], at, hour: R.S.t, sub: `Рейс до остановки «${name(i)}»`, cap: d.trips ? 'Двери закрылись, за стеклом поплыла дорога.' : 'Первый автобус за шесть лет. Водитель дал гудок просто так, от радости.', start: () => { h.A.obj.visible = false; q.g.visible = true; put(A(0)); }, step: (dt, t) => { const u = max(0, t - .7); put(A(u * u * 1.2), dt, u * 2.4); } },
    { t: 5, lin: 1, a: [0, 0, 32, yb - 14, 24, 2], b: [0, 0, 17, yb - 36, 17, 1.5], at, hour: (R.S.t + km / 700) % 24, sub: name(i), start: () => { h.x = BUS[i][1]; h.z = BUS[i][2]; W.stream(h.x, h.z, 96, 1); put(B(-24)); }, step: (dt, t) => { const u = max(0, 4.3 - t); put(B(-u * u * 1.3), dt, u * 2.6); } },
  ], () => { const g = BUS[i][3] * PI / 180, p = { x: BUS[i][1] + sin(g) * 1.3, z: BUS[i][2] + cos(g) * 1.3 }; W.collide(p, .4); h.x = p.x; h.z = p.z; h.a = g; h.A.obj.visible = true; d.at = i; d.trips = (d.trips || 0) + 1; put(B(0)); W.stream(h.x, h.z, 96, 1); R.time(km / 700); R.save(); });
}
/** Утро: автобус жжёт топливо со склада, а пассажиры платят */
export function dawn() { const S = R.S, d = st(); d.run = 0; if (!d.ok || !R.hasBase()) return; if ((S.stock.fuel || 0) < 1) return ui.msg('Автобус стоит: на складе нет топлива', 'bad'); S.stock.fuel--; d.run = 1; S.stock.tokens = (S.stock.tokens || 0) + 2 + round(S.folk.length / 3); }
export function page(btn, cost) {
  const d = st(), a = here(), S = R.S; if (!d.ok) return ['Автобус', 'Старый автобус стоит на обочине с тех самых дней', `<div class="two"><div class="list" style="grid-template-columns:1fr"><div class="row np"><div><b>Стоит у остановки «${name(d.at)}»</b><p>Двигатель цел, но сел аккумулятор и пробит бак. На ходу он свяжет ${BUS.length} остановок края.</p></div></div><div class="row np"><div><b>Что даст линия</b><p>Быстрые поездки, настроение +4 и жетоны от пассажиров каждое утро. Расход: 1 топливо в день</p></div></div></div><div class="side"><img alt="" class="pic" src="${X.thumb('car_bus')}">${cost(NEED)}${btn('busfix', 'Починить', 'pri', a !== d.at || !R.has(NEED))}</div></div>`];
  return ['Линия «Рассвет»', a < 0 ? 'Сесть можно на любой остановке' : `Ты на остановке «${name(a)}». Топлива у тебя ${R.avail('fuel')}`, `<div class="list">${d.seen.map(i => { const [n, x, z] = BUS[i]; return `<div class="row np"><div><b>${n}</b><p>${i === a ? 'Ты здесь' : `${round(hypot(x - X.hero.x, z - X.hero.z))} м, топлива: ${fare(i)}`}</p></div>${i !== a ? btn('bus:' + i, 'Ехать', 'pri', a < 0 || !R.has({ fuel: fare(i) })) : ''}</div>`; }).join('')}</div>${d.seen.length < BUS.length ? `<p class="note" style="margin-top:12px">Неизвестных остановок: ${BUS.length - d.seen.length}. Дойди до каждой по дороге, и автобус запомнит путь</p>` : ''}`];
}
