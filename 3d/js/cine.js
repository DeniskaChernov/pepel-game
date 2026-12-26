// Заставки: камера летит по точкам, сверху и снизу чёрные полосы, внизу подпись. Нажатие — следующий кадр.
import { LITE } from './gfx.js';
import * as D from './data.js';
import { Actor } from './anim.js';
import * as Gore from './gore.js';
import * as W from './world.js';

const { sin, cos, PI, random, min, max } = Math, $ = id => document.getElementById(id), mix = (a, b, k) => a + (b - a) * k, ease = k => k * k * (3 - 2 * k);
let X, run = null; export function init(ctx) { X = ctx; $('cine').onclick = e => { const b = e.target.closest('button'); if (!b) return run?.s.ask && !run.said ? 0 : next(); if (b.dataset.q === undefined) return stop(); run.said = 1; $('cineQ').innerHTML = ''; say(run.s.ask[b.dataset.q][1]); run.s = { ...run.s, t: run.t + 7, k: run.k }; }; }
const say = t => { const p = $('cine').querySelector('p'); p.textContent = t; p.style.animation = 'none'; void p.offsetWidth; p.style.animation = ''; };
export const on = () => !!run;
const JACK = ['#4a6a94', '#8a4a3a', '#5f7048', '#6a6a70', '#b09060', '#3a3f4a'], look = i => ({ hair: i % 2 ? 'hair_long' : 'hair_short', hairColor: ['#3a2a20', '#6a4a2a', '#1c1a1a'][i % 3], jacket: JACK[i % 6], pants: ['#3c4450', '#5a5a50', '#2c2f36'][i % 3], skin: '#ffffff' });
/** Кадр: t секунд; a и b — начало и конец [x, z, даль, поворот°, наклон°, высота]; hour, ash, cap — подпись, big — заголовок, sub; cast — [модель, x, z, угол, движение, скорость]; fx — дым, огонь */
/** Живой фон меню: кадры по кругу, без полос и подписей */
export function back(shots) { stop(1); run = { shots, i: -1, loop: 1, cast: [] }; document.body.classList.add('film'); next(); }
export function play(shots, done) { stop(1); run = { shots, i: -1, done, cast: [] }; $('cine').hidden = false; document.body.classList.add('film'); next(); }
function clear() { for (const c of run.cast) c.A ? c.A.dispose() : c.m.removeFromParent(); run.cast = []; }
function next() {
  if (!run) return; clear(); if (run.loop && run.i + 1 >= run.shots.length) run.i = -1; const s = run.shots[++run.i]; if (!s) return stop(); run.t = 0; run.s = s; run.off = run.shot = 0; run.side = null; s.start?.();
  for (const q of (s.cast || []).filter(q => q.m)) { const A = new Actor(q.m, q.gear?.some(g => /^platok/.test(g)) ? { ...q.look, veil: 1 } : q.look); if (!LITE) A.fine(true); if (q.gear) A.outfit(q.gear); if (q.hat) A.wear(q.hat); if (q.gun) A.hold(q.gun); if (q.blood) A.blood = q.blood; for (const b of q.gone || []) A.b[b]?.scale.setScalar(.01); A.move(q.mv, 1, 0); if (q.act && !q.late) A.do(q.act, { full: true, fade: .01 }); A.update(.01); A.obj.rotation.y = q.a || 0; if (q.k) A.obj.scale.setScalar(q.k); X.scene.add(A.obj); run.cast.push({ ...q, A, v: 0, x0: q.x, z0: q.z, a0: q.a }); }
  for (const [n, x, z, a, y] of s.props || []) { const m = X.part(n); m.position.set(x, X.floorY(x, z) + y, z); m.rotation.y = a; X.scene.add(m); m.updateMatrixWorld(true); run.cast.push({ m }); }
  run.ev = [...(s.ev || [])]; for (const [x, z, tile, r, a] of s.gore || []) { const k = [x, z, tile].join(); if (!(run.gore ||= new Set()).has(k)) { run.gore.add(k); Gore.drop(x, z, tile, r, a, .01, .82); } }
  run.said = 0; $('cineQ').innerHTML = (s.ask || []).map((q, i) => `<button data-q="${i}">${q[0]}</button>`).join('');
  for (const [i, [m, x, z, a, mv, v]] of (s.cast || []).filter(q => !q.m).entries()) { const A = new Actor(m, look(i)); A.obj.rotation.y = a; A.move(mv || 'Idle', v ? .6 + v * .3 : 1); A.update(random() * 2); X.scene.add(A.obj); run.cast.push({ A, x, z, a, v: v || 0 }); }
  const c = $('cine'); c.classList.toggle('big', !!s.big); c.classList.toggle('low', !!s.low); c.querySelector('h2').textContent = s.big || ''; c.querySelector('i').textContent = s.sub || ''; c.querySelector('p').textContent = s.cap || ''; for (const e of c.querySelectorAll('h2,i,p')) { e.style.animation = 'none'; void e.offsetWidth; e.style.animation = ''; } const f = $('cineF'); f.className = s.black ? 'black' : s.lids ? 'lids' : s.mem ? 'mem' : ''; f.style.animation = 'none'; void f.offsetWidth; f.style.animation = '';
}
/** Сцена с подвижной точкой (at) бывает где угодно: ищем сторону, откуда стена не закрывает вид, иначе подъезжаем вплотную */
function aside(s, at) {
  const free = (v, turn) => { const p = v[4] * PI / 180, y = (v[3] + turn) * PI / 180, d = min(v[2] * Math.cos(p), max(0, 3.4 - (v[5] || 0)) / Math.tan(max(.05, p))), x = v[0] + at[0], z = v[1] + at[1]; return W.cast(x, z, x + sin(y) * d, z + cos(y) * d); };
  let best = [0, 0]; for (const t of [0, 35, -35, 70, -70, 110, -110, 150, 180]) { const k = min(free(s.a, t), free(s.b || s.a, t)); if (k > best[1] + .02) best = [t, k]; if (k === 1) break; } return best;
}
/** Насилие в кадре по часам: ev: [[секунда, сцена => …]]. Номера — места в cast */
const stage = {
  hit(j, n = 14, die = 1, a) { const c = run.cast[j], y = X.floorY(c.x, c.z), low = c.mv === 'Kneel'; Gore.hit(c.x, y + (low || run.L?.[run.i]?.room ? .8 : 1.25), c.z, n, a ?? c.a + PI); Gore.soak(c.A, .3); X.snd?.('hit'); if (!die) return c.A.do('Hit'); c.v = 0; c.A.do('Death', { full: true, fade: .12 }); if (low) for (const p of ['up', 'lo']) c.A.cur[p].time = c.A.cur[p].userDur * .5; Gore.pool(c.x, c.z, 1.9); },
  shot(i, j, die = 1) { const p = run.cast[i], q = run.cast[j], a = Math.atan2(q.x - p.x, q.z - p.z), y = X.floorY(p.x, p.z) + 1.4; X.puff(p.x + sin(a) * .95, y, p.z + cos(a) * .95, { life: .09, size: .5, grow: 1, vy: 0, spread: 0, a: .95, col: [1, .85, .5] }); X.puff(p.x + sin(a), y, p.z + cos(a), { life: .8, size: .3, grow: 1, vy: .4, spread: .3, a: .3, col: [.6, .6, .6] }); X.snd?.('shot'); stage.hit(j, 18, die, a); },
  snd: k => X.snd?.(k),
};
export function stop(quiet) { if (!run) return; const d = run.done; clear(); run = null; $('cine').hidden = true; $('cineF').className = ''; document.body.classList.remove('film'); if (!quiet) d?.(); }
/** Состояние камеры в этот миг или null */
export function step(dt) {
  if (!run) return null; const s = run.s; run.t += dt; if (run.t > s.t) { next(); return run ? step(0) : null; } if (s.snap && run.t > s.t - 2.4) { if (!run.shot) { run.shot = 1; const f = $('cineF'); f.className = 'mem snap'; f.style.animation = 'none'; void f.offsetWidth; f.style.animation = ''; $('cine').querySelector('p').textContent = ''; $('cine').querySelector('i').textContent = s.snap; X.snd?.('ui'); } dt = 0; } const k = s.lin ? run.t / s.t : ease(min(1, run.t / s.t)), at = s.at?.() || [0, 0], v = s.a.map((q, i) => mix(q, (s.b || s.a)[i], k));
  while (run.ev[0] && run.t >= run.ev[0][0]) run.ev.shift()[1](stage); for (const c of run.cast) if (c.A) { if (c.still) { c.A.obj.position.set(c.x, X.floorY(c.x, c.z) + (c.y || 0), c.z); continue; } if (c.late && run.t > c.late) { c.late = 0; c.A.do(c.act, { full: true, fade: .2 }); } if (c.to) { const q = ease(min(1, max(0, (run.t - 1.6) / 1.7))); c.a = mix(c.a0, c.turn, q); c.x = mix(c.x0, c.to[0], q); c.z = mix(c.z0, c.to[1], q); } if (c.y !== undefined) { c.A.obj.position.set(c.x, X.floorY(c.x, c.z) + c.y, c.z); c.A.obj.rotation.y = c.a; c.A.update(dt); continue; } c.x += sin(c.a) * c.v * dt; c.z += cos(c.a) * c.v * dt; c.A.obj.position.set(c.x, X.floorY(c.x, c.z), c.z); c.A.update(dt); }
  for (const [kind, x, z, y] of s.fx || []) { const g = X.floorY(x, z) + (y || 0); if (kind === 'fire') X.fire(x, g, z, dt * 2); if (kind === 'ember' && random() < dt * 5) X.puff(x + random() * 2 - 1, g, z + random() * 2 - 1, { life: 3.5, size: .03, grow: 0, vy: .12, spread: .2, a: .5, col: [.95, .75, .45] }); if (kind === 'smoke' && random() < dt * 9) X.puff(x + random() * 3 - 1.5, g, z + random() * 3 - 1.5, { life: 7, size: 2.2, grow: 1.5, vy: 2.4, spread: .9, a: .34, col: [.2, .19, .19] }); }
  s.step?.(dt, run.t); const [turn, near] = s.at && !s.room ? run.side ||= aside(s, at) : [0, 1]; return { x: v[0] + at[0], z: v[1] + at[1], dist: near < 1 ? max(3.2, v[2] * near * .92) : v[2], yaw: (v[3] + turn) * PI / 180, pitch: v[4] * PI / 180, up: v[5] || 0, hour: s.hour ?? null, ash: s.ash || 0, wet: s.wet || 0, room: s.room, n: s };
}
export const MENU = [
  { t: 16, lin: 1, a: [10, 20, 34, 85, 9, 2], b: [28, 20, 26, 87, 7, 1.800], hour: 19, ash: .3 }, { t: 16, lin: 1, a: [-120, -116, 19, 86, 12, 1.800], b: [-120, -116, 16, 66, 11, 1.900], hour: 18.7, ash: .1 },
  { t: 16, lin: 1, a: [120, 16, 22, 30, 9, 2.400], b: [120, 13, 17, -14, 8, 2.200], hour: 22.8 }, { t: 16, lin: 1, a: [100, 30, 80, 50, 18, 6], b: [106, 22, 64, 68, 16, 5], hour: 19.4, ash: .4 },
];
const Z = (m, x, z, a, v = .55) => [m, x, z, a, 'ZWalk', v];
export const INTRO = () => [
  { t: 8, a: [96, 40, 95, 35, 24, 6], b: [104, 20, 62, 62, 17, 5], hour: 19.2, ash: .5, sub: 'Северск, шесть лет назад', cap: 'То лето было самым жарким за сто лет. Тайга горела месяц, и пепел падал на город, как серый снег.' },
  { t: 8, a: [188, -200, 52, 30, 16, 5], b: [187, -202, 34, 4, 10, 4], hour: 20.2, ash: .3, cap: 'Биокомбинат обещал вернуть лес за один сезон. Препарат назвали «Пепел-7». Бочки сгорели, и споры ушли в дым.', fx: [['smoke', 188, -205, 7], ['smoke', 194, -206, 7], ['smoke', 180, -196, 1], ['fire', 184, -198], ['fire', 186.200, -197.500], ['fire', 192, -198]], cast: [['hero_m', 178, -190, -.5, 'Run', 4], ['hero_f', 181, -191, -.3, 'Run', 4]] },
  { t: 8, a: [120, 14, 24, 25, 11, 2], b: [120, 18, 14, -8, 7, 1.700], hour: 22.6, cap: 'Через неделю в больнице начали подниматься мёртвые.', cast: [Z('zombie_m', 118, 17, .2), Z('zombie_f', 121.500, 15.500, -.1, .5), Z('zombie_b', 123.500, 18, -.3, .4), Z('zombie_f', 115.500, 14.500, .4, .6), Z('zombie_m', 120, 12.800, .1, .5)] },
  { t: 8, a: [62, -139, 40, 150, 16, 3], b: [60, -139, 24, 196, 9, 2.200], hour: 18.6, ash: .6, cap: 'Живым велели ждать поезд. Поезд не пришёл.', cast: [['hero_m', 55, -139.500, 3.300, 'Idle'], ['hero_f', 56, -139.800, 3, 'Idle'], ['hero_m', 58.600, -140, 3.200, 'Idle'], ['hero_f', 59.500, -139.200, 2.900, 'Idle'], ['trader', 62, -139.800, 3.100, 'Idle'], ['hero_f', 63.200, -140.200, 3.300, 'Idle'], ['hero_m', 65, -139.300, 3, 'Idle'], ['hero_f', 61, -137.800, 3.100, 'Idle']] },
];
