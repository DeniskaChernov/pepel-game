// Дерби на выживание и гонки по дорогам. Соперники ездят на простой модели, герой на своей машине через car.js
import * as THREE from 'three';
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as Car from './car.js';
import * as ui from './ui.js';
import { part, mat } from './gfx.js';

const { hypot, sin, cos, min, max, abs, floor, round, random, PI, atan2, sign } = Math, clamp = (v, a, b) => max(a, min(b, v)), wrap = a => atan2(sin(a), cos(a)), dist = (a, b) => hypot(a.x - b.x, a.z - b.z), pick = L => L[random() * L.length | 0], $ = id => document.getElementById(id);
let X, g = null; export const init = ctx => { X = ctx; }; export const game = () => g;
const RING = 17, rec = () => R.S.d.wh ||= { won: 0, race: 0, best: {} };

// ---------- подготовка ----------
const mine = o => Car.rigs.filter(q => dist(q.s, o) < 16 && q.s.hp >= 40 && q.s.fuel > 3).sort((a, b) => dist(a.s, o) - dist(b.s, o))[0];
function ask(o, k) {
  const S = D.STAKE[k], t = k === 'derby' ? ['Дерби на выживание', `Правила простые: правил нет. Четыре машины в круге из покрышек, выигрывает та, что ещё едет. Машину потом подлатают, гордость нет.\n\nВзнос ${S} жетонов, победителю ${S * 4}.`] : ['Уличная гонка', `Дорога та же, что и до конца света, только пробок меньше. Трое соперников, один финиш.\n\nВзнос ${S} жетонов. Первому ${S * 4}, второму ${S * 2}.`];
  ui.dialog(...t, [['Участвую', () => go(o, k)], ['Не сегодня']]);
}
export function go(o, k) {
  const c = mine(o); if (!c) return ui.msg('Подгони свою машину: целую на 40% и с топливом', 'bad'); const plan = k === 'derby' ? ring(o) : track(o); if (typeof plan === 'string') return ui.msg(plan, 'bad'); if (!R.pay({ tokens: D.STAKE[k] })) return ui.msg(`Взнос ${D.STAKE[k]} жетонов, в долг не катают`, 'bad');
  g = { k, o, t: -3, say: 0, me: c, hp0: c.s.hp, cs: o.cs.splice(0), L: [], props: [], done: 0, ...plan }; if (k === 'derby') c.s.hp = 100; const R0 = [...D.RACERS].sort(() => random() - .5).slice(0, 3), T = ['sedan', 'pickup', 'muscle', 'niva', 'wagon', 'van', 'buggy'].filter(t => D.CARS[t]).sort(() => random() - .5);
  g.grid.forEach(([x, z, a], i) => { if (!i) return Object.assign(c.s, { x, z, a }); const s = { t: T[i], x, z, a, hp: 100, fuel: 40, col: D.PAINT[1 + (i * 3 + floor(random() * 3)) % 9], up: {} }, q = Car.model(s); X.scene.add(q.g); Object.assign(q, { r: R0[i - 1], i: 0, i0: i, kx: 0, kz: 0, bad: 0, rev: 0 }); g.L.push(q); Car.pose(q); });
  Object.assign(X.hero, { x: c.s.x, z: c.s.z }); Car.step(0); Car.sit(); c.v = 0; c.kx = c.kz = 0; const e = $('skill'); e.hidden = false; e.innerHTML = `<p></p>${k === 'derby' ? [c, ...g.L].map((q, i) => `<div class="hpb${i ? '' : ' my'}"><i></i><span>${i ? q.r.n : 'Ты'}</span></div>`).join('') : '<div class="way"><b>➤</b><span></span></div>'}`; X.snd('horn', .5); draw();
}
const prop = (n, x, z, a = 0) => { const m = part(n, mat('lit')); m.position.set(x, W.heightAt(x, z), z); m.rotation.y = a; X.scene.add(m); g?.props.push(m); return m; };
export const centre = o => ({ x: o.x - sin(o.p.a) * (RING + 2.5), z: o.z - cos(o.p.a) * (RING + 2.5) });
function ring(o) {
  const c = centre(o); if (W.buildings.some(b => dist(b, c) < RING + b.R - 1)) return 'За вывеской стоит здание: арене нужен круг в 17 метров'; for (let i = 0; i < 12; i++) if (W.inLake(c.x + sin(i * .52) * RING, c.z + cos(i * .52) * RING)) return 'В круг попадает вода'; for (const n of W.nodes.values()) if (!n.gone && dist(n, c) < RING + 1) { W.hideNode(n); R.S.gone[n.id] = 1e6; }
  const P = []; for (let i = 0; i < 40; i++) { const a = i / 40 * 2 * PI; const m = part('tirestack', mat('prop')); m.position.set(c.x + sin(a) * RING, W.heightAt(c.x + sin(a) * RING, c.z + cos(a) * RING) - .05, c.z + cos(a) * RING); m.rotation.y = a * 3; X.scene.add(m); P.push(m); }
  return { c, props: P, grid: [0, 1, 2, 3].map(i => { const a = o.p.a + i * PI / 2; return [c.x + sin(a) * 11, c.z + cos(a) * 11, a + PI]; }) };
}
/** Трасса: от ближайшей дороги в сторону, где её больше, с переходом на соседние дороги */
export function track(o) {
  let b = null, q = 26; W.roads.forEach((r, j) => r.p.forEach((p, i) => { const d = hypot(p[0] - o.x, p[1] - o.z); if (d < q) { q = d; b = [j, i]; } })); if (!b) return 'Рядом нет дороги: старт ставят у асфальта'; const len = L => { let n = 0; for (let i = 1; i < L.length; i++) n += hypot(L[i][0] - L[i - 1][0], L[i][1] - L[i - 1][1]); return n; };
  const p = W.roads[b[0]].p, grow = L => { const used = new Set([b[0]]); while (len(L) < 420) { const e = L.at(-1); let n = null; W.roads.forEach((r, j) => { if (used.has(j) || n) return; const A = r.p, d0 = hypot(A[0][0] - e[0], A[0][1] - e[1]), d1 = hypot(A.at(-1)[0] - e[0], A.at(-1)[1] - e[1]); if (min(d0, d1) < 5) { used.add(j); n = d0 < d1 ? A : [...A].reverse(); } }); if (!n) break; L = [...L, ...n.slice(1)]; } return L; };
  let L = [grow(p.slice(b[1])), grow(p.slice(0, b[1] + 1).reverse())].sort((a, b) => len(b) - len(a))[0]; if (len(L) < 160) return 'Дорога слишком короткая для гонки'; while (len(L) > 440) L = L.slice(0, -4); const pts = L.map(p => ({ x: p[0], z: p[1] })), a = atan2(pts[2].x - pts[0].x, pts[2].z - pts[0].z), s = sin(a), k = cos(a);
  return { pts, len: round(len(L)), key: `${round(pts[0].x / 40)}:${round(pts[0].z / 40)}`, grid: [[0, 0], [-1, 0], [0, -1], [-1, -1]].map(([u, v]) => { const lx = (u + .5) * 3, lz = v * 6.5 + 2; return [pts[0].x + lx * k + lz * s, pts[0].z - lx * s + lz * k, a]; }) };
}

// ---------- езда соперников ----------
function drive(q, dt, tx, tz, top) {
  const c = q.s; let goal = 0, st = 0; if (q.rev > 0) { q.rev -= dt; goal = -6; st = q.rs || 1; } else { const df = wrap(atan2(tx - c.x, tz - c.z) - c.a); st = clamp(df * 1.7, -1, 1); goal = top * (abs(df) > 1.2 ? .45 : abs(df) > .5 ? .75 : 1); }
  q.v += clamp(goal - q.v, -14 * dt, 8 * dt); q.st += (st - q.st) * min(1, dt * 8); c.a += q.st * dt * clamp(abs(q.v) / 4, 0, 1) * 2 * sign(q.v || 1); q.dir = c.a; const ox = c.x, oz = c.z; c.x += (sin(c.a) * q.v + q.kx) * dt; c.z += (cos(c.a) * q.v + q.kz) * dt; const f = Math.exp(-dt * 4); q.kx *= f; q.kz *= f;
  const r = q.k.W / 2 + .05; for (const dz of [q.k.L / 2 - r, r - q.k.L / 2]) { const p = { x: c.x + sin(c.a) * dz, z: c.z + cos(c.a) * dz }, px = p.x, pz = p.z; if (W.collide(p, r)) { c.x += p.x - px; c.z += p.z - pz; q.v *= 1 - min(1, 3 * dt); } } if (W.inLake(c.x, c.z) && !W.ice.on) { c.x = ox; c.z = oz; q.v = 0; }
  if (hypot(c.x - ox, c.z - oz) < abs(goal) * dt * .25) { if ((q.bad += dt) > .8 && !(q.rev > 0)) { q.rev = .9; q.rs = random() < .5 ? 1 : -1; q.ln = -q.ln; q.bad = 0; } } else q.bad = 0;
  for (const w of q.wheels) w.w.rotation.x += q.v * dt / q.k.wr; Car.pose(q, q.st * min(1, abs(q.v) / 9)); if (abs(q.v) > 6 && random() < .3) X.puff(c.x - sin(c.a) * 2, X.floorY(c.x, c.z) + .25, c.z - cos(c.a) * 2, { life: .8, size: .4, grow: 1.1, vy: .4, spread: .7, a: .2, col: [.5, .45, .38] });
  if (abs(q.v) > 4) for (const e of X.foes) if (dist(e, c) < 1.6) X.hitFoe(e, abs(q.v) * 14, c.a, .7, 'car');
}
/** Удар двух машин: кто бьёт носом, теряет меньше. Возвращает силу */
function crash(A, B, hurt) {
  const a = A.s, b = B.s, dx = b.x - a.x, dz = b.z - a.z, d = hypot(dx, dz) || .01, R0 = (A.k.L + B.k.L) * .3; if (d >= R0) return 0; const n = atan2(dx, dz), nx = dx / d, nz = dz / d, push = (R0 - d) / 2; a.x -= nx * push; a.z -= nz * push; b.x += nx * push; b.z += nz * push;
  const va = A.v * cos(wrap(A.dir - n)), vb = B.v * cos(wrap(B.dir - n)), k = va - vb; if (k < 2.5) return 0; if (hurt) { const e = k * 1.05; for (const [q, w] of [[A, n], [B, n + PI]]) { const m = e * (cos(q.s.a - w) > .6 ? .45 : 1.25); q === g.me ? Car.hurt(m) : q.s.hp -= A === g.me || B === g.me ? m : m * .4;   /* друг друга соперники мнут слабее, победу надо заработать */ } }
  A.v -= k * .55 * (cos(wrap(A.dir - n)) >= 0 ? 1 : -1); for (const [q, s] of [[A, -1], [B, 1]]) { q.kx += nx * s * k * .4; q.kz += nz * s * k * .4; } if (A.r && random() < (hurt ? .5 : .08)) { A.rev = .7 + random() * .5; A.rs = random() < .5 ? 1 : -1; }
  X.snd('crash', min(.8, k * .06)); for (let i = 0; i < 8; i++) X.puff((a.x + b.x) / 2, X.floorY(a.x, a.z) + .7, (a.z + b.z) / 2, { life: .5, size: .1, vy: 2, spread: 4, g: 7, a: 1, col: [1, .75, .3] }); if (A === g.me || B === g.me) { X.view.shake = max(X.view.shake, min(.3, k * .02)); const o = A === g.me ? B : A; if (o.r && random() < .35) X.float(o.s.x, X.floorY(o.s.x, o.s.z) + 2.4, o.s.z, pick(D.BUMPED), '#ffd98a', 1.6); } return k;
}
export function step(dt) {
  if (!g) return; const me = g.me, h = X.hero; if (!h.car || R.S.h.hp <= 0) return finish(0); g.t += dt; if (g.t < 0) { me.v = 0; const n = Math.ceil(-g.t); if (n !== g.say) { g.say = n; X.snd('horn', .2); } return draw(); }
  me.s.x += me.kx * dt; me.s.z += me.kz * dt; { const f = Math.exp(-dt * 4); me.kx *= f; me.kz *= f; } const all = [me, ...g.L.filter(q => !q.out)]; for (const a of all) for (const b of all) if (a !== b) crash(a, b, g.k === 'derby'); if (!g) return;
  g.k === 'derby' ? derby(dt, all) : race(dt); if (g) draw();
}
function derby(dt, all) {
  for (const q of all) { const d = dist(q.s, g.c), R0 = RING - q.k.L * .4; if (d > R0) { const k = R0 / d; q.s.x = g.c.x + (q.s.x - g.c.x) * k; q.s.z = g.c.z + (q.s.z - g.c.z) * k; if (abs(q.v) > 6) X.snd('crash', .2); q.v *= 1 - min(1, 5 * dt); if (q.r && !(q.rev > 0) && abs(q.v) < 2) { q.rev = .7; q.rs = random() < .5 ? 1 : -1; } } }
  for (const q of g.L) { if (q.out) { if (random() < .2) X.puff(q.s.x, X.floorY(q.s.x, q.s.z) + 1.2, q.s.z, { life: 2, size: .5, grow: 1.4, vy: 1.4, a: .45, col: [.1, .1, .1] }); continue; }
    if (q.s.hp <= 0) { q.out = 1; q.s.hp = 0; Car.pose(q); X.snd('boom', .4); for (let i = 0; i < 16; i++) X.puff(q.s.x, X.floorY(q.s.x, q.s.z) + .8, q.s.z, { life: .7, size: .5, grow: 1.6, vy: 2, spread: 3, a: .8, col: [1, .5 + random() * .3, .15] }); ui.msg(`${q.r.n} больше не едет`, 'good'); continue; }
    if ((q.think = (q.think || 0) - dt) < 0) { q.think = 1.5 + random() * 2; q.aim = pick(all.filter(o => o !== q)); } const o = q.aim && !q.aim.out ? q.aim : g.me; drive(q, dt, o.s.x + sin(o.dir) * o.v * .3, o.s.z + cos(o.dir) * o.v * .3, 11.5 * q.r.k); }
  if (g.L.every(q => q.out)) finish(1); else if (g.t > 150) finish(g.L.every(q => q.out || q.s.hp <= g.me.s.hp) ? 1 : 0);
}
/** Полоса: сдвиг от середины дороги. Впереди машина — перестраивается на другую сторону */
function lane(q, p, all) {
  const c = q.s; q.ln ??= q.i0 % 2 ? -1.7 : 1.7; q.lt = (q.lt || 0) - 1; if (q.lt < 0) for (const o of all) { if (o === q) continue; const dx = o.s.x - c.x, dz = o.s.z - c.z, f = dx * sin(c.a) + dz * cos(c.a), s = dx * cos(c.a) - dz * sin(c.a); if (f > 1 && f < 10 && abs(s) < 2 && o.v < q.v + 2) { q.ln = s > 0 ? -2.6 : 2.6; q.lt = 45; break; } } const a = atan2(p.x - c.x, p.z - c.z); return [cos(a) * q.ln, -sin(a) * q.ln];
}
/** Застрял на пять секунд: переставляем на трассу чуть впереди, как будто сам выбрался */
function unstick(q, dt) { if (q.li !== q.i) { q.li = q.i; q.lt5 = 0; } else if ((q.lt5 = (q.lt5 || 0) + dt) > 5) { const n = min(g.pts.length - 2, q.i + 2), a = g.pts[n], b = g.pts[n + 1]; if ([g.me, ...g.L].some(o => o !== q && dist(o.s, a) < 5)) return; q.lt5 = 3; Object.assign(q.s, { x: a.x, z: a.z, a: atan2(b.x - a.x, b.z - a.z) }); q.v = 5; q.rev = 0; q.kx = q.kz = 0; } }
const ahead = (q, r) => { while (q.i < g.pts.length - 1 && dist(g.pts[q.i], q.s) < r) q.i++; return q.i >= g.pts.length - 1 && dist(g.pts.at(-1), q.s) < r + 2; };
function race(dt) {
  const me = g.me; if (!g.flags) { g.flags = 1; for (let i = 16; i < g.pts.length - 8; i += 16) { const a = g.pts[i], b = g.pts[i + 1]; prop('checkpoint', a.x, a.z, atan2(b.x - a.x, b.z - a.z)); } const a = g.pts.at(-1), b = g.pts.at(-3); prop('startline', a.x, a.z, atan2(b.x - a.x, b.z - a.z)); me.i = 0; }
  for (const q of g.L) { if (q.out) { q.v *= 1 - min(1, 2 * dt); continue; } const T = Car.stat(q.s), G = W.ground(q.s.x, q.s.z), k = q.i > me.i + 14 ? .82 : q.i < me.i - 12 ? 1.12 : 1, p = g.pts[min(g.pts.length - 1, q.i + 2)], u = lane(q, p, [me, ...g.L]); drive(q, dt, p.x + u[0], p.z + u[1], min(17, (G.road > .3 ? T.v : T.off * 1.2)) * q.r.k * k); unstick(q, dt); if (ahead(q, 8)) { q.out = 1; g.done++; ui.msg(`${q.r.n}: финиш ${g.done}-м`, 'bad'); } }
  if (ahead(me, 13)) return finish(g.done + 1); if (g.t > 240) finish(0);
}
/** place: 0 — выбыл, 1 — победа, дальше место в гонке */
export function finish(place) {
  const q = g, S = D.STAKE[q.k], r = rec(); restore(q); g = null; $('skill').hidden = true; for (const c of q.L) { c.g.removeFromParent(); c.m.dispose(); } for (const m of q.props) m.removeFromParent(); const c = q.me; if (q.k === 'derby') { c.s.hp = max(15, q.hp0 - (100 - c.s.hp) * .25); if (R.S.cars.includes(c.s)) Car.pose(c); } if (R.S.h.hp <= 0) return;
  const win = place === 1, prize = win ? S * 4 : q.k === 'race' && place === 2 ? S * 2 : 0; if (prize) R.add('tokens', prize); if (win) { r[q.k === 'race' ? 'race' : 'won']++; R.xp(60); R.S.morale = min(100, R.S.morale + 3); X.snd('good'); } let best = ''; if (q.k === 'race' && place) { const t = +q.t.toFixed(1), b = r.best[q.key]; if (!b || t < b) { r.best[q.key] = t; best = b ? ` Рекорд трассы побит: было ${b} с.` : ' Первый рекорд этой трассы.'; } }
  ui.dialog(win ? 'Победа!' : place ? `Место: ${place}` : q.k === 'derby' ? 'Машина встала' : 'Сошёл с трассы', q.k === 'derby' ? win ? `Трое дымятся, один едет. Приз ${prize} жетонов и право сигналить в посёлке без повода.` : 'Тебя вытащили через окно. Зрители довольны, механик нет. Он обещал подлатать.' : place ? `${q.len} метров за ${q.t.toFixed(1)} с.${best}${prize ? ` Приз: ${prize} жетонов.` : ' Приза нет, зато есть опыт.'}` : 'Соперники помахали тебе рукой. Не всей рукой, одним пальцем.', [[win ? 'Круг почёта' : 'Ладно']]); R.check();
}
function draw() {
  const e = $('skill'), p = e.querySelector('p'); if (g.t < 0) { p.textContent = `Старт через ${Math.ceil(-g.t)}`; } else if (g.k === 'derby') p.textContent = `На ходу: ${1 + g.L.filter(q => !q.out).length} из 4`; if (g.k === 'derby') return void e.querySelectorAll('.hpb i').forEach((b, i) => { b.style.width = max(0, i ? g.L[i - 1].s.hp : g.me.s.hp) + '%'; });
  const me = g.me, n = 1 + g.L.filter(q => q.out || q.i > (me.i || 0)).length, t = g.pts[min(g.pts.length - 1, (me.i || 0) + 5)], dx = t.x - me.s.x, dz = t.z - me.s.z; if (g.t >= 0) p.textContent = `Место ${n} из 4, ${g.t.toFixed(0)} с`; e.querySelector('.way b').style.transform = `rotate(${atan2(dx + dz, dx - dz)}rad)`; e.querySelector('.way span').textContent = `${round((g.pts.length - 1 - (me.i || 0)) / (g.pts.length - 1) * g.len)} м до финиша`;
}
/** Столбы вывески на время заезда не мешают */
const restore = q => { for (const c of q.cs) if (X.placed.includes(q.o)) { W.addCollider(c); q.o.cs.push(c); } };
export const quit = () => { if (!g) return; restore(g); for (const c of g.L) { c.g.removeFromParent(); c.m.dispose(); } for (const m of g.props) m.removeFromParent(); g = null; $('skill').hidden = true; };
export function cand(c, f) { if (g || X.hero.car) return; for (const o of X.placed) { const k = { derby: 'derby', startline: 'race' }[o.p.id]; if (k && dist(o, f) < 4.6) c(1.2, { t: k === 'derby' ? 'Дерби' : 'Гонка', x: o.x, z: o.z, do: () => ask(o, k) }); } }
