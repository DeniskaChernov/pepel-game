// Звери: косули и зайцы пугаются, кабан защищается, волки ночью ходят стаей и боятся огня. Живут только вокруг героя и в сохранение не попадают
import * as Gore from './gore.js';
import * as THREE from 'three';
import { KIT, part, worldMat } from './gfx.js';
import * as W from './world.js';
import * as R from './game.js';

const { sin, cos, PI, abs, hypot, random, min, max, atan2 } = Math, dist = (a, b) => hypot(a.x - b.x, a.z - b.z), wrap = a => ((a + PI) % (2 * PI) + 2 * PI) % (2 * PI) - PI;
const KIND = {
  deer: { n: 'Косуля', hp: 42, v: 9, shy: 15, r: .4, leg: 1, pack: [1, 3], loot: { meat: 3, hide: 2 }, xp: 16 },
  hare: { n: 'Заяц', hp: 8, v: 8, shy: 8, r: .2, leg: 1.5, pack: [1, 1], loot: { meat: 1, hide: 1 }, xp: 8 },
  boar: { n: 'Кабан', hp: 95, v: 7, shy: 0, r: .45, leg: 1.4, pack: [1, 2], bite: 15, loot: { meat: 4, hide: 1 }, xp: 26 },
  wolf: { n: 'Волк', hp: 48, v: 7.4, shy: 0, r: .4, leg: 1.2, pack: [2, 3], bite: 10, loot: { meat: 1, hide: 2 }, xp: 22 },
};
KIND.dog = { ...KIND.wolf, n: 'Пёс', hp: 1e9, leg: 1.35, v: 8.4 }; KIND.tame = { ...KIND.dog, kit: 'wolf', n: 'Волк' }; KIND.stray = { ...KIND.dog, kit: 'dog', n: 'Бродячий пёс', hp: 40, v: 7, shy: 5, bite: 0, pack: [1, 1], loot: { meat: 1 } };
KIND.fox = { n: 'Лиса', hp: 26, v: 9, shy: 12, r: .25, leg: 1.5, pack: [1, 2], loot: { meat: 1, hide: 2 }, xp: 14 }; KIND.bear = { n: 'Медведь', hp: 330, v: 6.6, shy: 0, r: .7, leg: .9, pack: [1, 1], bite: 27, loot: { meat: 8, hide: 5 }, xp: 90 };
Object.assign(KIND, { cat: { n: 'Кот', hp: 1e9, v: 3.4, r: .15, leg: 2.6 }, goat: { n: 'Коза', hp: 1e9, v: 2.6, r: .3, leg: 1.5 }, hen: { n: 'Курица', hp: 1e9, v: 1.8, r: .14, leg: 4 } });
let X, fur, coat, wait = 4; export const list = []; export const init = ctx => { X = ctx; }; export const count = k => list.filter(b => b.hp > 0 && (!k || b.k === k)).length;
/** Дикие звери держатся леса: ни домов, ни воды, ни чужих участков */
const wild = (x, z) => abs(x) < W.HALF - 12 && abs(z) < W.HALF - 12 && !W.inTown(x, z) && !W.inLake(x, z) && !W.buildings.some(b => hypot(b.x - x, b.z - z) < b.R + 7) && !X.zoneAt(x, z);
/** Нога из двух частей: треугольники делим по колену, полоса у сустава остаётся в обеих, поэтому при сгибе нет щели */
const joints = {}; function shin(id, m) {
  const J = joints[id] ||= (() => { const g = KIT[id].g, p = g.attributes.position, I = g.index.array; let lo = 0; for (let i = 0; i < p.count; i++) lo = min(lo, p.getY(i)); const y = lo * (id.endsWith('_f') ? .5 : .47), pad = -lo * .035, up = [], dn = []; let z = 0, n = 0;
    for (let i = 0; i < p.count; i++) if (abs(p.getY(i) - y) < pad * 1.5) { z += p.getZ(i); n++; } for (let i = 0; i < I.length; i += 3) { const a = I[i], b = I[i + 1], c = I[i + 2], A = p.getY(a), B = p.getY(b), C = p.getY(c); if (max(A, B, C) > y - pad) up.push(a, b, c); if (min(A, B, C) < y + pad) dn.push(a, b, c); }
    const cut = L => { const q = g.clone(); q.setIndex(L); return q; }; return { y, z: n ? z / n : 0, up: cut(up), dn: cut(dn) }; })();
  const l = part(id, m), k = new THREE.Group(), d = l.clone(); l.geometry = J.up; d.geometry = J.dn; d.position.set(0, -J.y, -J.z); d.rotation.set(0, 0, 0); k.position.set(0, J.y, J.z); k.add(d); l.add(k); l.knee = k; return l;
}
export function add(k, x, z) {
  const K = KIND[k], j = KIT[(K.kit || k) + '_b'].j, m = K.kit && K.kit !== 'dog' ? coat ||= worldMat({ see: false, studio: 1 }) : fur ||= worldMat({ see: false, studio: 1 }), o = new THREE.Group(), body = new THREE.Group(), b = { beast: 1, k, K, x, z, a: random() * 7, hp: K.hp, max: K.hp, r: K.r, v: 0, ph: random() * 6, st: 'idle', t: random() * 3, cd: 0, act: 0, legs: [], o, body, sz: .92 + random() * .16 };
  if (K.kit) { k = K.kit; if (k === 'wolf') { m.color.set('#cfd8e4'); b.sz = 1; } } body.add(part(k + '_b', m)); b.head = part(k + '_h', m); b.head.position.set(...j[0]); body.add(b.head); for (const [i, s, f] of [[1, 1, 'f'], [1, -1, 'f'], [2, 1, 'r'], [2, -1, 'r']]) { const l = k === 'hen' ? part(`${k}_${f}`, m) : shin(`${k}_${f}`, m); l.position.set(j[i][0] * s, j[i][1], j[i][2]); body.add(l); b.legs.push(l); } o.add(body); o.scale.setScalar(b.sz); X.scene.add(o); list.push(b); return b;
}
const drop = b => { b.o.removeFromParent(); list.splice(list.indexOf(b), 1); };
export function enter() { pet = null; for (const b of [...list]) drop(b); wait = 3; }
function spawn() {
  const h = X.hero, S = R.S, night = X.night() > .6; if (X.ash() || list.filter(b => !b.farm && !b.pet).length > 8) return; const a = random() * 2 * PI, d = 38 + random() * 18, x = h.x + sin(a) * d, z = h.z + cos(a) * d; if (!X.dog() && !count('stray') && random() < .12 && W.inTown(x, z) && W.isFree(x, z, 1) && !X.zoneAt(x, z)) return void add('stray', x, z); if (!wild(x, z)) return;
  const k = S.day > 4 && random() < .05 ? 'bear' : night ? S.day > 1 && random() < .55 ? 'wolf' : random() < .5 ? 'fox' : 'hare' : ['deer', 'deer', 'hare', 'hare', 'boar', 'fox', 'fox'][random() * 7 | 0]; if (count(k)) return; const [p, q] = KIND[k].pack, n = p + (random() * (q - p + 1) | 0); for (let i = 0; i < n; i++) { const X2 = x + (random() - .5) * 5, Z2 = z + (random() - .5) * 5; if (wild(X2, Z2)) add(k, X2, Z2); }
}
const near = (b, r) => list.filter(q => q.k === b.k && q.hp > 0 && dist(q, b) < r);
function scare(b, x, z, t = 4) { for (const q of near(b, 14)) { q.st = 'run'; q.t = t + random() * 2; q.to = atan2(q.x - x, q.z - z) + (random() - .5) * .9; } }
/** Попали: косуля бежит, кабан и волк бросаются всей стаей */
export function hit(b, dmg, from) {
  if (b.pet || b.hp <= 0) return; const calm = b.st !== 'run' && b.st !== 'hunt'; if (calm) dmg *= 2; b.hp -= dmg; const y = X.floorY(b.x, b.z); X.blood(b.x, y + .7, b.z, 9, from); if (b.hp <= 0) X.after(.8, () => Gore.pool(b.x, b.z, 1.4)); X.float(b.x, y + 1.5, b.z, Math.round(dmg), calm ? '#ffb84d' : '#fff'); if (b.hp > 0) { if (b.K.bite && !(b.k === 'wolf' && b.hp < b.max * .3)) for (const q of near(b, 16)) { q.st = 'hunt'; q.t = 14; } else scare(b, X.hero.x, X.hero.z, 6); return; }
  b.st = 'dead'; b.t = 90; b.v = 0; b.fall = 0; b.x += sin(from) * .2; b.z += cos(from) * .2; R.xp(b.K.xp); R.S.d.hunted++; if (b.k !== 'wolf') scare(b, X.hero.x, X.hero.z);
}
/** Добыча: разделать тушу */
export function take(cand, f) { for (const b of list) if (b.hp <= 0 && !b.gone) { const d = dist(b, f); if (d < 1.9) cand(d - .4, { t: 'Разделать', x: b.x, z: b.z, do: () => { X.busy(1.3, 'Gather', b.x, b.z); X.after(1.2, () => { if (!list.includes(b)) return; drop(b); const k = 1 + (R.S.sk.survival >= 3); R.give(Object.entries(b.K.loot).map(([i, n]) => [i, i === 'meat' ? n + k - 1 : n])); }); } }); } }
/** Ручной пёс: ходит рядом, бросается на мертвецов, не умирает */
export let pet = null; export function adopt(x, z, k = 'dog') { if (pet && list.includes(pet)) drop(pet); pet = add(k === 'wolf' ? 'tame' : 'dog', x, z); pet.pet = 1; return pet; }
export const remove = b => { if (list.includes(b)) drop(b); }, lose = () => { pet = null; }, lie = () => { if (!pet) return; pet.pet = 0; pet.st = 'dead'; pet.t = 60; pet.fall = 0; pet.hp = 0; pet.gone = 1; pet = null; };
function heel(b, d, dt) {
  const h = X.hero; b.o.visible = b.stay || b.down || !h.car && !h.ride && !X.inside(); if (b.down) { b.act = 0; return 0; } if (b.stay) { const r = hypot(b.stay.x - b.x, b.stay.z - b.z); if (r > 1.4) { turn(b, atan2(b.stay.x - b.x, b.stay.z - b.z), dt, 5); return r > 6 ? 5 : 1.4; } return 0; } if (d > 26 || !b.o.visible) { b.x = h.x - sin(h.a) * 1.6; b.z = h.z - cos(h.a) * 1.6; W.collide(b, b.r); return 0; }
  let e = null, q = 11; for (const f of [...X.foes, ...X.men.filter(X.hostile), ...list.filter(w => w.st === 'hunt')]) { const r = dist(f, h); if (r < q && f.hp > 0 && W.clear(b.x, b.z, f.x, f.z)) { q = r; e = f; } }
  if (e) { b.act = 0; turn(b, atan2(e.x - b.x, e.z - b.z), dt, 9); const r = dist(e, b); if (r < 1.5 && b.cd <= 0) { b.cd = 1; b.lunge = 1; const n = X.bite(), was = e.hp; X.hitFoe(e, n, b.a, .15, 'dog'); e.slow = 1; X.gain(e.hp <= 0 ? 3 : was > e.hp ? .4 : 0); } return r < 1.2 ? 0 : b.K.v; }
  if (d > 2.6) { b.act = 0; turn(b, atan2(h.x - b.x, h.z - b.z), dt, 7); return d > 6 ? b.K.v : d > 3.4 ? 4.2 : 1.6; } if (b.t < 0) { b.act = random() < .4 ? 1 : 0; b.t = 2 + random() * 4; } return 0;
}
/** Живность из уголка: бродит у дома, не дерётся и не умирает */
export function keep(k, x, z, tame) { const b = add(k, x, z); b.pet = b.farm = 1; b.hx = x; b.hz = z; b.data = tame; b.sz = 1; b.o.scale.setScalar(1); return b; }
export const release = b => { if (list.includes(b)) drop(b); };
function ramble(b, dt) { if (b.t < 0) { b.act = random() < .55 ? 1 : 0; b.t = 2 + random() * 5; const a = random() * 7, r = random() * 1.8; b.to = atan2(b.hx + sin(a) * r - b.x, b.hz + cos(a) * r - b.z); } if (hypot(b.x - b.hx, b.z - b.hz) > (b.data?.own ? 5 : 2.1)) { b.to = atan2(b.hx - b.x, b.hz - b.z); b.act = 0; } if (b.act) return 0; turn(b, b.to || 0, dt, 4); return b.t > 1 ? b.k === 'hen' ? .5 : .8 : 0; }
export const angry = () => list.some(b => b.st === 'hunt' && b.hp > 0 && dist(b, X.hero) < 24);
const turn = (b, a, dt, k = 6) => { b.a += wrap(a - b.a) * min(1, dt * k); };
export function step(dt) {
  const h = X.hero; wait -= dt; if (wait <= 0) { wait = 5 + random() * 6; spawn(); }
  for (const b of [...list]) {
    const d = dist(b, h); if (!b.pet && d > 90 || (b.st === 'dead' && (b.t -= dt) < 0)) { drop(b); continue; } const y = X.floorY(b.x, b.z);
    if (b.st === 'dead') { b.fall = min(1, b.fall + dt * 2.6); b.o.position.set(b.x, y + (b.k === 'hare' || b.k === 'fox' ? .06 : b.k === 'bear' ? .3 : .16) * b.fall, b.z); b.o.rotation.set(0, b.a, 0); b.body.rotation.z = b.fall * 1.5; b.legs.forEach((l, i) => { l.rotation.x = (i < 2 ? -.5 : .5) * b.fall; if (l.knee) l.knee.rotation.x = (i < 2 ? .7 : -.6) * b.fall; }); b.head.rotation.x = .3 * b.fall; continue; }
    b.t -= dt; b.cd -= dt; if (b.calm > 0) b.calm -= dt; let want = 0; const own = X.zoneAt(h.x, h.z) === 'me', safe = own || h.car || h.ride || X.inside();
    if (b.K.shy && !(b.calm > 0) && !(b.k === 'stray' && h.quiet > 0) && b.st !== 'run' && d < max(b.K.shy * (h.quiet > 0 ? .45 : 1), min(34, h.noise || 0))) scare(b, h.x, h.z);
    if (b.k === 'wolf' && !(b.calm > 0) && b.st !== 'run' && b.st !== 'hunt' && d < 24 && !safe && X.night() > .5) for (const q of near(b, 16)) { q.st = 'hunt'; q.t = 20; }
    if ((b.k === 'boar' && d < 3.6 || b.k === 'bear' && d < 8) && b.st === 'idle' && !safe) { b.st = 'hunt'; b.t = 9; }
    if (b.farm) want = ramble(b, dt); else if (b.pet) want = heel(b, d, dt); else if (b.st === 'run') { want = b.K.v; turn(b, b.to, dt); if (b.t < 0) { b.st = 'idle'; b.t = 2; b.act = 0; } }
    else if (b.st === 'hunt') {
      if (b.t < 0 || safe || X.fires.some(q => hypot(q.x - b.x, q.z - b.z) < 9)) { scare(b, h.x, h.z, 5); continue; } const i = near(b, 30).indexOf(b), side = (i % 2 ? 1 : -1) * (i > 0 ? .7 : 0) * min(1, d / 9); turn(b, atan2(h.x - b.x, h.z - b.z) + side, dt, 7); want = d < 1.5 ? 0 : b.K.v * (d > 9 ? .82 : 1);
      if (d < 1.75 && b.cd <= 0) { b.cd = 1.35; b.lunge = 1; X.after(.18, () => { if (b.hp > 0 && dist(b, h) < 2.2 && W.clear(b.x, b.z, h.x, h.z, 1)) X.hurt(b.K.bite); }); } }
    else { if (b.t < 0) { b.act = random() < .6 ? 1 : 0; b.t = 3 + random() * 5; if (!b.act) b.to = b.a + (random() - .5) * 2.4; } if (!b.act && b.t > 1.5) { want = 1.1; turn(b, b.to ?? b.a, dt, 2); } }
    b.v += (want - b.v) * min(1, dt * 5); if (b.v > .05) { const ox = b.x, oz = b.z; b.x += sin(b.a) * b.v * dt; b.z += cos(b.a) * b.v * dt; W.collide(b, b.r); if (W.inLake(b.x, b.z)) { b.x = ox; b.z = oz; b.to = b.a = b.a + 2; } else if (hypot(b.x - ox, b.z - oz) < b.v * dt * .4) b.to = b.a + 1.3; }
    // походка: рысью ноги идут накрест, вскачь передние и задние парами
    b.ph += dt * (b.v < 2 ? b.v * 5 : 7 + b.v * .95) * b.K.leg; const fast = b.v > 4, A = min(.85, b.v * .13 + (b.v > .1 ? .12 : 0)), s = sin(b.ph); b.legs.forEach((l, i) => { const q = fast ? b.ph + (i < 2 ? 0 : 2.3) + (i % 2) * .5 : i === 0 || i === 3 ? b.ph : b.ph + PI; l.rotation.x = sin(q) * A; if (l.knee) l.knee.rotation.x = max(0, -cos(q)) * A * (i < 2 ? 1.7 : -1.25); });   /* колено гнётся, пока лапа идёт вперёд: передняя назад, задняя вперёд */
    b.lunge = max(0, (b.lunge || 0) - dt * 3.4); const eat = b.st === 'idle' && b.act && b.v < .2 ? 1 : 0; b.hd = (b.hd || 0) + (eat - (b.hd || 0)) * min(1, dt * 3); b.head.rotation.x = b.hd * (b.k === 'deer' ? 1.75 : b.k === 'hare' ? .3 : .75) + (fast ? .32 : 0) + s * A * .12 + sin(b.ph * .3 + b.t * 5) * .05 * b.hd - b.lunge * .5; b.head.rotation.y = b.hd < .3 && b.v < .2 ? sin(b.t * 1.7) * .5 : 0;
    if (b.down || b.dl) { b.dl = max(0, min(1, (b.dl || 0) + (b.down ? dt * 3 : -dt * 3))); b.body.rotation.z = b.dl * 1.35; } b.body.position.y = b.dl ? .12 * b.dl : fast ? abs(sin(b.ph + .6)) * (b.k === 'hare' ? .22 : .13) : 0; b.body.rotation.x = fast ? sin(b.ph + 1) * .1 : 0; b.body.position.z = b.lunge * .45; const q = .35, fy = X.floorY(b.x + sin(b.a) * q, b.z + cos(b.a) * q), by = X.floorY(b.x - sin(b.a) * q, b.z - cos(b.a) * q); b.o.position.set(b.x, y, b.z); b.o.rotation.set(-atan2(fy - by, q * 2), b.a, 0, 'YXZ');
  }
}
