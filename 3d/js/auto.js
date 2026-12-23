// Автодействия: маршрут по карте с обходом зданий и воды, сбор, обыск, еда, перевязка, бой. Настройки в S.d.auto.
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as ui from './ui.js';
import { placed } from './place.js';
import * as Car from './car.js';

const { abs, hypot, floor, max, min, sin, cos, atan2, sign } = Math, STEP = 4, N = W.SIZE / STEP, HALF = W.HALF, idx = (x, z) => floor((x + HALF) / STEP) + floor((z + HALF) / STEP) * N, mid = i => ({ x: (i % N + .5) * STEP - HALF, z: (floor(i / N) + .5) * STEP - HALF });
let X; export const route = { list: null, i: 0, to: null }; export function init(ctx) { X = ctx; }

/** Поиск пути A* по клеткам 4 м. Дороги дешевле, здания, стены и вода закрыты. null — не дойти */
export function path(ax, az, bx, bz, car) {
  const A = idx(ax, az), B = idx(bx, bz), g = new Float32Array(N * N).fill(1e9), from = new Int32Array(N * N).fill(-1), done = new Uint8Array(N * N), wall = new Uint8Array(N * N), T = mid(B); if (A === B) return [{ x: bx, z: bz }];
  for (const b of W.buildings) { const r = b.R + (car ? 1.5 : 0); for (let x = b.x - r; x <= b.x + r; x += STEP / 2) for (let z = b.z - r; z <= b.z + r; z += STEP / 2) if (W.buildingAt(x, z, car ? 1.6 : .9) === b) wall[idx(x, z)] = 1; } for (const o of placed) if (o.cs.length && !o.cs[0].gate && o.half > .8) wall[idx(o.x, o.z)] = 1; for (const q of [A, B]) wall[q] = 0; const wood = car && new Uint8Array(N * N); if (car) for (const n of W.nodes.values()) if (!n.gone && n.e.c) wood[idx(n.x, n.z)] = 1;
  const heap = [[0, A]], push = (f, i) => { let k = heap.push([f, i]) - 1; while (k) { const p = (k - 1) >> 1; if (heap[p][0] <= heap[k][0]) break; [heap[p], heap[k]] = [heap[k], heap[p]]; k = p; } }, pop = () => { const t = heap[0], l = heap.pop(); if (heap.length) { heap[0] = l; let k = 0; for (;;) { let c = 2 * k + 1; if (c >= heap.length) break; if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++; if (heap[k][0] <= heap[c][0]) break; [heap[k], heap[c]] = [heap[c], heap[k]]; k = c; } } return t; };
  g[A] = 0; let n = 0; const off = car ? 2.6 : 1.35; while (heap.length && n++ < 60000) { const i = pop()[1]; if (i === B) break; if (done[i]) continue; done[i] = 1; const cx = i % N, cz = floor(i / N);
    for (let dx = -1; dx < 2; dx++) for (let dz = -1; dz < 2; dz++) { if (!dx && !dz) continue; const x = cx + dx, z = cz + dz; if (x < 3 || z < 3 || x > N - 4 || z > N - 4) continue; const j = x + z * N; if (done[j] || wall[j] || dx && dz && (wall[cx + dx + cz * N] || wall[cx + (cz + dz) * N])) continue; const p = mid(j); if (W.inLake(p.x, p.z) && j !== B) continue; const s = W.ground(p.x, p.z), c = g[i] + (dx && dz ? 1.414 : 1) * (s.road > .35 ? 1 : s.slab > .4 || s.dirt > .4 ? 1.1 : off) + (car && wood[j] ? 7 : 0); if (c < g[j]) { g[j] = c; from[j] = i; push(c + hypot(p.x - T.x, p.z - T.z) / STEP, j); } } }
  if (from[B] < 0) return null; const L = [{ x: bx, z: bz }]; for (let i = from[B]; i !== A && i >= 0; i = from[i]) L.push(mid(i)); return L.reverse();
}
export function to(x, z, name) { const h = X.hero, L = path(h.x, h.z, x, z, !!h.car); if (!L) return ui.msg('Туда не пройти', 'bad'); Object.assign(route, { list: L, i: 0, to: { x, z, n: name }, t: 0, stuck: 0, side: 0, rev: 0, quiet: 0 }); ui.msg(`Маршрут: ${name || 'отметка на карте'}`, 'good'); }
export const stop = t => { if (!route.list) return; route.list = null; if (t) ui.msg(t); };
/** Куда вести героя, если джойстик свободен: [x, z, сила] в мире */
export function steer(dt) {
  if (!route.list) return null; const h = X.hero, L = route.list, car = h.car, near = car ? 4.5 : route.quiet ? .45 : 1.6; let p = L[route.i]; while (p && hypot(p.x - h.x, p.z - h.z) < (route.i === L.length - 1 ? near : near + 1.4)) p = L[++route.i]; if (!p) { if (route.quiet) h.a = atan2(route.to.x - h.x, route.to.z - h.z); stop(route.quiet ? '' : 'Ты на месте'); return null; }
  const k = min(L.length - 1, route.i + (car ? 2 : 1)), q = L[k]; if (k > route.i && W.clear(h.x, h.z, q.x, q.z)) p = { x: (p.x + q.x) / 2, z: (p.z + q.z) / 2 }; const d = hypot(p.x - h.x, p.z - h.z); route.t += dt; if (route.t > .7) { route.t = 0; const m = hypot(h.x - (route.px ?? 1e9), h.z - (route.pz ?? 1e9)); route.stuck = m < (car ? .5 : .35) ? (route.stuck || 0) + 1 : 0; route.px = h.x; route.pz = h.z; if (route.stuck) { route.side = car ? 0 : .7; route.rev = car ? 1.1 : 0; route.sd = route.stuck % 2 ? 1 : -1; } if (route.quiet && route.stuck > 3) { h.skip = route.to.id; stop(); return null; } if (route.stuck > 7) { const { x, z, n } = route.to; route.stuck = 0; if (route.again) { route.again = 0; stop('Путь закрыт, дальше сам'); return null; } to(x, z, n); route.again = 1; } }
  let a = atan2(p.x - h.x, p.z - h.z); if (route.side > 0) { route.side -= dt; a += route.sd * 1.2; } if (route.rev > 0) route.rev -= dt; const left = L.length - route.i, m = car ? (left < 3 ? .4 : left < 6 ? .65 : .95) : 1; return [sin(a), cos(a), m];
}

// ---------- привычные дела ----------
let tk = 0; const on = k => R.S.d.auto[k];
const FOOD = () => R.S.inv.filter(s => D.ITEMS[s.id].eat && s.id !== 'honey').sort((a, b) => D.ITEMS[a.id].p - D.ITEMS[b.id].p);
export function step(dt, idle) {
  if ((tk -= dt) > 0) return; tk = .25; const S = R.S, h = X.hero, foe = X.foes.some(e => hypot(e.x - h.x, e.z - h.z) < 9 && e.seen > 0);
  if (on('heal') && S.h.hp < R.maxHp() * .45 && (h.heal || 0) < performance.now()) { const id = ['bandage', 'medkit'].find(k => R.count(k)); if (id) { h.heal = performance.now() + 2500; R.use(id); } }
  if (on('eat') && !foe && (h.eatT || 0) < performance.now()) { const L = FOOD(), q = S.h.hun < 35 && L.find(s => D.ITEMS[s.id].eat.hun > 5) || S.h.thi < 35 && L.filter(s => D.ITEMS[s.id].eat.thi > 0).sort((a, b) => D.ITEMS[b.id].eat.thi - D.ITEMS[a.id].eat.thi)[0]; if (q) { h.eatT = performance.now() + 1500; R.use(q.id); } }
  if (h.car || h.ride || h.busy > 0) return; if (on('fight')) { const w = X.weapon(), r = w.gun ? min(w.reach, 9) : w.reach + .55; if ((!w.gun || R.count(w.gun)) && X.aim(r)) return X.attack(); } if (foe) return;
  const n = X.near(); if (on('loot') && n?.spot) return n.do(); if (!on('gather') || !idle || route.list) return; if (R.weight() > R.maxW()) { if (!h.full) { h.full = 1; ui.msg('Сумка полная: сбор остановлен', 'bad'); } return; } h.full = 0; if (n?.n) return n.do();
  let b = null, d0 = 11; for (const q of W.nodes.values()) { if (q.gone || q.id === h.skip || S.gone[q.id] != null || abs(q.x - h.x) > d0 || abs(q.z - h.z) > d0) continue; const d = hypot(q.x - h.x, q.z - h.z); if (d < d0) { d0 = d; b = q; } } if (b && h.idle > .8) { const L = path(h.x, h.z, b.x, b.z); if (L && L.length < 9) { const a = atan2(h.x - b.x, h.z - b.z); L[L.length - 1] = { x: b.x + sin(a) * (b.r + .5), z: b.z + cos(a) * (b.r + .5) }; Object.assign(route, { list: L, i: 0, to: { x: b.x, z: b.z, id: b.id }, t: 0, stuck: 0, side: 0, quiet: 1 }); } }
}
