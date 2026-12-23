// Машины: все, что есть у игрока, их езда, доработки, багажник, сборка. Состояние в S.cars: {t, x, z, a, hp, fuel, col, up, box}.
import * as THREE from 'three';
import { KIT, part, mat, worldMat } from './gfx.js';
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as deep from './deep.js';
import * as ui from './ui.js';

const { sin, cos, PI, max, min, abs, hypot, random, atan2, sign, round } = Math, clamp = (v, a, b) => max(a, min(b, v)), wrap = a => atan2(sin(a), cos(a)), dist = (a, b) => hypot(a.x - b.x, a.z - b.z);
let X, S; export const rigs = [], still = []; export let car = null;      // car — машина под рукой: та, в которой едут, или ближайшая
export function init(ctx) { X = ctx; }
export const def = s => D.CARS[s.t], has = (s, k) => !!s.up?.[k];
export const stat = s => { const q = def(s), e = has(s, 'engine') ? 1.18 : 1; return { v: q.v * e * (has(s, 'plate') ? .94 : 1), off: q.off * e * (has(s, 'wheels') ? 1.33 : 1), hard: q.hard * (has(s, 'plate') ? .55 : 1), use: q.use, bag: q.bag + (has(s, 'rack') ? 45 : 0), tank: has(s, 'tank') ? 70 : 40, ram: (has(s, 'ram') ? 1.5 : 1) * (s.t === 'truck' || s.t === 'armor' ? 1.4 : 1) }; };
export const boxW = s => Object.entries(s.box || {}).reduce((a, [k, n]) => a + D.ITEMS[k].w * n, 0);

/** Машина целиком: кузов, колёса, навесное. Её же снимают для картинок в интерфейсе */
export function model(s) {
  const n = 'car_' + s.t, k = KIT[n], m = worldMat({ car: 1, lit: 1, see: false, tint: s.col || '#ffffff' }), g = new THREE.Group(), q = { s, k, m, g, v: 0, st: 0, dir: s.a, wheels: [], body: new THREE.Group() }; g.add(q.body); q.body.add(part(n, m)); const big = k.wr > .43 && KIT.wheel_big;
  for (const wz of k.wz) for (const e of k.wx ? [1, -1] : [1]) { const w = part(big ? 'wheel_big' : 'wheel', mat('held')); w.position.set(e * k.wx, k.wr, wz); w.scale.setScalar(k.wr / (big ? .46 : .31)); if (e < 0) w.rotation.z = PI; w.rotation.order = 'YXZ'; g.add(w); q.wheels.push({ w, front: wz > 0, s: e }); }
  const top = k.lo[1] + k.sz[1] - .1, add = (id, x, y, z, ry = 0) => { const p = part(id, mat('held')); p.position.set(x, y, z); p.rotation.y = ry; q.body.add(p); return p; }; if (has(s, 'ram')) add('m_ram', 0, 0, k.L / 2 - .12); if (has(s, 'plate')) { add('m_plate', k.W / 2 - .02, 0, 0); add('m_plate', -k.W / 2 + .02, 0, 0, PI); } if (has(s, 'rack')) add('m_rack', 0, top, -.25); if (has(s, 'gun')) q.gun = add('m_gun', 0, top, -.2);
  return q;
}
function rig(s) { const q = model(s); X.scene.add(q.g); pose(q, 0); return q; }
function drop(q) { q.g.removeFromParent(); q.m.dispose(); rigs.splice(rigs.indexOf(q), 1); }
export function refit(s) { const q = rigs.find(q => q.s === s); if (q) drop(q); rigs.push(rig(s)); pickCar(); }
export function enter() { S = R.S; for (const q of [...rigs]) drop(q); for (const s of S.cars) rigs.push(rig(s)); pickCar(); }
function pickCar() { const h = X.hero; car = h.car ? rigs.find(q => q.s === h.car) : rigs.reduce((a, q) => !a || dist(q.s, h) < dist(a.s, h) ? q : a, null); }
export function pose(q, lean = 0) {
  const c = q.s, L = q.k.L * .3, Q = q.k.W * .42, y = (dz, dx = 0) => X.floorY(c.x + sin(c.a) * dz + cos(c.a) * dx, c.z + cos(c.a) * dz - sin(c.a) * dx), f = y(L), b = y(-L), l = y(0, Q), r = y(0, -Q); q.g.position.set(c.x, (f + b) / 2, c.z); q.g.rotation.set(-atan2(f - b, L * 2), c.a, atan2(l - r, Q * 2) - lean * (q.k.moto ? .5 : 0), 'YXZ');
  q.body.rotation.z = q.k.moto ? 0 : lean * .07; q.m.userData.u.uDamage.value = max(0, .85 - c.hp / 110); for (const w of q.wheels) if (w.front) w.w.rotation.y = q.st * .5;
}
export function hurt(d) { if (!car) return; car.s.hp = max(0, car.s.hp - d * stat(car.s).hard); if (car.s.hp < 5 && X.hero.car) { ui.msg('Двигатель заглох', 'bad'); leave(); } if (def(car.s).open && X.hero.car) X.hurt(d * .6); }
export function sit() { const c = car.s, h = X.hero; if (c.hp < 40 || c.fuel <= 0) return ui.open('car', S.cars.indexOf(c)); h.car = c; car.dir = c.a; car.v = 0; h.A.obj.visible = !!def(c).open; h.A.hold(''); ui.msg(`${def(c).n}: джойстик задаёт газ и направление`); }
export const seat = () => ({ moto: .3, buggy: -.05, tractor: .62 })[car.s.t] ?? 0;
export function leave() { const c = car.s, h = X.hero, q = car.k.W / 2 + .8; h.car = null; h.x = c.x + cos(c.a) * q; h.z = c.z - sin(c.a) * q; h.a = c.a; car.v = 0; h.A.obj.visible = true; W.collide(h, .3, 'me'); X.motor(false); X.hold(); }
export function horn() { X.snd('horn'); X.hero.noise = max(X.hero.noise, 60); for (const e of X.foes) if (dist(e, X.hero) < 60) e.seen = 9; }
/** Герой не проходит сквозь стоящие машины */
export function block(h) { for (const q of [...rigs, ...still]) { const c = q.s; if (c === h.car || abs(h.x - c.x) > 5 || abs(h.z - c.z) > 5) continue; const w = q.k.W / 2 + .3, l = q.k.L / 2 + .25, dx = h.x - c.x, dz = h.z - c.z, lz = dx * sin(c.a) + dz * cos(c.a), lx = dx * cos(c.a) - dz * sin(c.a); if (abs(lx) < w && abs(lz) < l) { const k = w - abs(lx) < l - abs(lz) ? [sign(lx || 1) * w, lz] : [lx, sign(lz || 1) * l]; h.x = c.x + k[0] * cos(c.a) + k[1] * sin(c.a); h.z = c.z - k[0] * sin(c.a) + k[1] * cos(c.a); } } }

export function drive(dt, wx, wz, m, auto) {   // auto: автопилот сам решает, когда сдать назад
  const q = car, c = q.s, T = stat(c), G = W.ground(c.x, c.z), road = max(G.road, G.slab * .8, G.dirt * .7) > .35, top = road ? T.v : T.off; let st = 0;
  if (m > .15 && c.fuel > 0) { const want = atan2(wx, wz), df = wrap(want - c.a), back = auto ? auto.rev > 0 : abs(df) > 2.3 && q.v < 3; st = back && !auto ? clamp(-wrap(df + PI), -1, 1) : clamp(df * 1.6, -1, 1); const goal = back ? -4 : top * m * (abs(df) > 1.1 ? auto ? .3 : .55 : 1); q.v += clamp(goal - q.v, -13 * dt, T.v * .43 * dt); c.fuel = max(0, c.fuel - abs(q.v) * dt * .0022 * T.use); if (!c.fuel) ui.msg('Бак пуст', 'bad'); } else q.v *= 1 - min(1, 1.6 * dt);
  q.st += (st - q.st) * min(1, dt * 9); c.a += q.st * dt * clamp(abs(q.v) / 4, 0, 1) * (q.k.L > 5.2 ? 1.5 : 1.95) * sign(q.v || 1);
  // занос: направление хода догоняет нос машины, по земле медленнее
  const grip = road ? 7.5 : 3.8; q.dir += wrap(c.a - q.dir) * min(1, grip * dt); const slip = abs(wrap(c.a - q.dir)); c.x += sin(q.dir) * q.v * dt; c.z += cos(q.dir) * q.v * dt; if (slip > .3 && abs(q.v) > 8) { q.v *= 1 - slip * dt * .7; if ((q.sq = (q.sq || 0) - dt) < 0) { q.sq = .22; X.snd('skid', .5); } for (const e of [1, -1]) X.puff(c.x - sin(c.a) * 1.4 + cos(c.a) * e * .7, X.floorY(c.x, c.z) + .12, c.z - cos(c.a) * 1.4 - sin(c.a) * e * .7, { life: .8, size: .4, grow: 1.1, vy: .5, spread: .5, a: road ? .22 : .32, col: road ? [.7, .7, .7] : [.5, .42, .32] }); }
  let bang = false; const r = q.k.W / 2 + .05; for (const dz of [q.k.L / 2 - r, r - q.k.L / 2]) { const p = { x: c.x + sin(c.a) * dz, z: c.z + cos(c.a) * dz }, ox = p.x, oz = p.z; if (W.collide(p, r, 'me')) { c.x += p.x - ox; c.z += p.z - oz; bang = true; } } for (const o of rigs) if (o !== q) { const d = dist(o.s, c), R0 = (o.k.L + q.k.L) * .36; if (d < R0) { const k = (R0 - d) / (d || 1); c.x += (c.x - o.s.x) * k; c.z += (c.z - o.s.z) * k; bang = true; } }
  if (W.inLake(c.x, c.z)) { c.x -= sin(q.dir) * q.v * dt * 2; c.z -= cos(q.dir) * q.v * dt * 2; q.v *= -.3; } const h = X.hero; if (bang) { if (abs(q.v) > 4.5) { hurt(abs(q.v) * .55 * (has(c, 'ram') ? .4 : 1)); X.view.shake = .3; X.snd('crash', .6); } q.v *= 1 - min(1, 5 * dt); if (abs(q.v) > 4.5) q.v *= .4; }
  if (h.car) { h.x = c.x; h.z = c.z; h.a = c.a; h.noise = max(h.noise, 12 + abs(q.v)); X.motor(true, q.v); if (def(c).open) h.A.move('Sit'); }
  if (abs(q.v) > 3) for (const e of [...X.foes, ...X.men.filter(m => m.band)]) { const dx = e.x - c.x, dz = e.z - c.z, lz = dx * sin(c.a) + dz * cos(c.a), lx = dx * cos(c.a) - dz * sin(c.a); if (abs(lx) < q.k.W / 2 + .35 && abs(lz) < q.k.L / 2 + .35) { X.hitFoe(e, abs(q.v) * 16 * T.ram, c.a, .8, 'car'); q.v *= e.boss ? .4 : .9 + .05 * (T.ram - 1); hurt(e.boss ? 14 : .8 / T.ram); X.snd('hit'); X.view.shake = max(X.view.shake, .1); } }
  for (const w of q.wheels) w.w.rotation.x += q.v * dt / q.k.wr; pose(q, q.st * min(1, abs(q.v) / 9)); if (abs(q.v) > 5 && !road && random() < .5) X.puff(c.x - sin(c.a) * 2, X.floorY(c.x, c.z) + .25, c.z - cos(c.a) * 2, { life: .9, size: .4, grow: 1.2, vy: .4, spread: .8, a: .22, col: [.5, .45, .38] });
  if (c.hp < 40 && random() < .3) X.puff(c.x + sin(c.a) * 1.7, X.floorY(c.x, c.z) + 1.3, c.z + cos(c.a) * 1.7, { life: 1.4, size: .3, grow: 1, vy: 1.2, a: .4, col: [.12, .12, .12] });
}
/** Каждый кадр: ближайшая машина, пулемёт на крыше, видимость дальних */
export function step(dt) {
  pickCar(); for (const q of rigs) { q.g.visible = abs(q.s.x - X.focus.x) + abs(q.s.z - X.focus.z) < 130; const gun = q.gun || def(q.s).gun; if (!gun || !q.g.visible || q.s.hp < 20 || !(q.s === X.hero.car || X.zoneAt(q.s.x, q.s.z) === 'me')) continue; q.cd = (q.cd || 0) - dt; let e = null, d0 = 20; for (const f of [...X.foes, ...X.men.filter(m => m.band)]) { const d = dist(f, q.s); if (d < d0) { d0 = d; e = f; } } if (!e) continue; const a = atan2(e.x - q.s.x, e.z - q.s.z); if (q.gun) q.gun.rotation.y += clamp(wrap(a - q.s.a - q.gun.rotation.y), -6 * dt, 6 * dt); if (q.cd > 0) continue; q.cd = .28; q.n = (q.n || 0) + 1; if (q.n % 3 === 0) { if (q.s.box?.ammo7 > 0) q.s.box.ammo7--; else if (R.count('ammo7')) R.take('ammo7', 1); else { q.cd = 4; if (q.s === X.hero.car && !q.dry) { q.dry = 1; ui.msg('Пулемёту нужны патроны 7,62', 'bad'); } continue; } } q.dry = 0; const y = q.g.position.y + q.k.H + .3; X.tracer(new THREE.Vector3(q.s.x + sin(a) * .9, y, q.s.z + cos(a) * .9), new THREE.Vector3(e.x, X.floorY(e.x, e.z) + 1.1, e.z)); X.snd('shot', .35); e.man ? X.hitMan(e, 15) : X.hitFoe2(e, 22); if (random() < .8) X.hero.noise = max(X.hero.noise, 30); }
}

// ---------- гараж: ремонт, доработка, багажник, сборка ----------
export const reach = s => dist(s, X.hero) < 6 || X.zoneAt(s.x, s.z) === 'me' && X.zoneAt(X.hero.x, X.hero.z) === 'me';
const far = s => reach(s) ? false : (ui.msg('Подойди к машине', 'bad'), true);
export function fix(i) { const s = S.cars[i]; if (far(s) || s.hp >= 100) return; if (!R.pay({ parts: 1, scrap: 1 })) return ui.msg('Нужны запчасть и лом', 'bad'); s.hp = min(100, s.hp + (R.perk('engineer') ? 40 : 20) + S.sk.craft * 4 + (S.origin === 'mech' ? 10 : 0)); X.snd('chop'); pose(rigs.find(q => q.s === s)); R.check(); }
export function fuel(i) { const s = S.cars[i], T = stat(s).tank; if (far(s)) return; if (!R.avail('fuel')) return ui.msg('Нет топлива', 'bad'); while (R.avail('fuel') && s.fuel < T - 3) { R.pay({ fuel: 1 }); s.fuel += 4; } R.check(); }
export function mod(i, k) { const s = S.cars[i], M = D.MODS[k]; if (far(s)) return; s.up ||= {}; if (s.up[k]) { delete s.up[k]; for (const c in M.cost) R.add(c, Math.ceil(M.cost[c] / 2)); ui.msg(`${M.n}: снято, половина материалов вернулась`); return refit(s); } if (M.tech && !C.tech(M.tech)) return ui.msg(`Нужна технология: ${D.TECH[M.tech].n}`, 'bad'); if (M.roof && Object.keys(s.up).some(q => D.MODS[q].roof)) return ui.msg('Крыша занята: сначала сними то, что стоит', 'bad'); if (!R.pay(M.cost)) return ui.msg('Не хватает материалов', 'bad'); s.up[k] = 1; X.snd('chop'); ui.msg(`${M.n}: установлено`, 'good'); R.xp(12); refit(s); }
export function paint(i, n) { const s = S.cars[i]; if (far(s)) return; s.col = D.PAINT[n]; refit(s); }
/** Всё, кроме оружия, еды и лекарств, — в багажник; обратно в сумку; на своей земле — на склад */
export function load(i) { const s = S.cars[i]; if (far(s)) return; s.box ||= {}; let free = stat(s).bag - boxW(s), n = 0; for (const q of [...S.inv]) { const I = D.ITEMS[q.id]; if (I.wpn || I.eat || I.med || I.use || I.cure || /ammo|shells|bolts|arrow|tokens|mask|filter/.test(q.id)) continue; const k = min(q.n, Math.floor(free / I.w)); if (k < 1) continue; const c = q.n; free -= I.w * k; R.take(q.id, k); s.box[q.id] = (s.box[q.id] || 0) + k; n += min(c, k); } ui.msg(n ? `В багажник: ${n} шт.` : 'Нечего грузить или нет места', n ? 'good' : 'bad'); }
export function unload(i, home) { const s = S.cars[i]; if (far(s)) return; if (home && X.zoneAt(s.x, s.z) !== 'me') return ui.msg('Разгружать на склад можно на своей земле', 'bad'); for (const [k, n] of Object.entries(s.box || {})) if (home) S.stock[k] = (S.stock[k] || 0) + n; else R.add(k, n); s.box = {}; ui.msg(home ? 'Груз на складе посёлка' : 'Груз в сумке', 'good'); }
export function make(t) { const M = D.CARS[t], h = X.hero; if (!M.make) return; if (X.zoneAt(h.x, h.z) !== 'me') return ui.msg('Собирать машины можно на своей земле', 'bad'); if (M.tech && !C.tech(M.tech)) return; if (S.cars.length > 13) return ui.msg('Больше машин не поместится', 'bad'); for (let i = 0; i < 40; i++) { const a = random() * 6.28, d = 4 + i * .25, x = h.x + sin(a) * d, z = h.z + cos(a) * d, p = { x, z }; if (W.buildingAt(x, z, 2.6) || W.collide(p, 2.2) || W.inLake(x, z) || rigs.some(q => dist(q.s, p) < 5)) continue; if (!R.pay(M.make)) return ui.msg('Не хватает материалов', 'bad'); const s = { t, x, z, a: PI / 4, hp: 100, fuel: 6, col: t === 'tractor' ? '#b8382c' : '' }; S.cars.push(s); rigs.push(rig(s)); for (let j = 0; j < 14; j++) X.puff(x, X.floorY(x, z) + .5, z, { life: 1, size: .5, grow: 1, vy: .8, spread: 4, a: .3, col: [.6, .55, .46] }); X.snd('chop'); R.xp(70); ui.msg(`${M.n}: собрано и заправлено на первые километры`, 'good'); return true; } ui.msg('Рядом нет ровного места для машины', 'bad'); }
export function scrap(i) { const s = S.cars[i]; if (far(s) || s === X.hero.car || s.t === 'uaz' && S.cars.filter(c => c.t === 'uaz').length < 2) return; S.cars.splice(i, 1); drop(rigs.find(q => q.s === s)); for (const [k, n] of Object.entries(s.box || {})) R.add(k, n); R.give([['scrap', 12], ['parts', 4]]); pickCar(); }
