// Птицы: стаи клюют на земле, взлетают от шума и шагов, садятся в другом месте. По одному набору на вид, рисуются тремя вызовами
import * as THREE from 'three';
import { KIT, worldMat, depthOf } from './gfx.js';
import * as W from './world.js';
import * as R from './game.js';

const { sin, cos, PI, hypot, random, min, max, atan2, floor, abs } = Math, N = 26, KINDS = ['crow', 'pigeon', 'gull'];
let X, wait = 2; export const flocks = []; const sets = {}, m4 = new THREE.Matrix4(), w4 = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(0, 0, 0, 'YXZ'), p = new THREE.Vector3(), s = new THREE.Vector3(1, 1, 1), flip = new THREE.Matrix4().makeScale(-1, 1, 1);
export const init = ctx => { X = ctx; }; const dist = (a, b) => hypot(a.x - b.x, a.z - b.z);
const set = k => sets[k] ||= ['b', 'w', 'w'].map((t, i) => { const m = new THREE.InstancedMesh(i === 2 ? mirror(KIT[k + '_w'].g) : KIT[k + '_' + t].g, worldMat({ see: false }), N); m.frustumCulled = false; m.castShadow = i === 0; m.customDepthMaterial = depthOf('bird'); m.count = 0; X.scene.add(m); return m; });
/** Левое крыло: та же сетка, развёрнутая по X вместе с обходом граней */
function mirror(g) { const h = g.clone().applyMatrix4(flip), I = h.index.array; for (let i = 0; i < I.length; i += 3) { const t = I[i]; I[i] = I[i + 2]; I[i + 2] = t; } h.index.needsUpdate = true; return h; }
/** Стая: сколько птиц, где села. own — свои, живут у посёлка и человека не боятся */
export function land(k, x, z, n, own) { const f = { k, x, z, own, fly: 0, t: 8 + random() * 20, L: [] }; for (let i = 0; i < n; i++) { const a = random() * 6.28, r = .4 + random() * 2.6; f.L.push({ x: x + sin(a) * r, z: z + cos(a) * r, y: 0, a: random() * 6.28, t: random() * 3, ph: random() * 6, hop: 0, peck: 0, v: 7 + random() * 2.5, k: .9 + random() * .2 }); } flocks.push(f); return f; }
export function scare(f, x, z) { if (f.fly) return; f.fly = 1; f.t = 9 + random() * 4; f.to = atan2(f.x - x, f.z - z) + (random() - .5); if (dist(f, X.hero) < 26) X.snd(f.k === 'crow' ? 'caw' : 'flap', .5); }
const good = (x, z) => abs(x) < W.HALF - 14 && abs(z) < W.HALF - 14 && W.isFree(x, z, .6) && !W.buildingAt(x, z, 1) && !W.inLake(x, z) && W.heightAt(x, z) > W.WATER_Y + .15;
function spot(r0, r1) { const h = X.hero; for (let i = 0; i < 14; i++) { const a = random() * 6.28, r = r0 + random() * (r1 - r0), x = h.x + sin(a) * r, z = h.z + cos(a) * r; if (good(x, z)) return { x, z }; } return null; }
function populate() {
  const own = flocks.filter(f => f.own).length, want = min(3, floor((R.S.d.pets?.birds || 0) / 3)), h = X.hero; if (X.night() > .7 || X.ash()) return; const home = X.homes()[0]; if (own < want && home && dist(home, h) < 60) { const a = random() * 6.28, r = 4 + random() * 7, x = home.x + sin(a) * r, z = home.z + cos(a) * r; if (good(x, z)) return void land(own % 2 ? 'gull' : 'pigeon', x, z, 4 + floor(random() * 3), 1); }
  if (flocks.length - own > 3) return; const c = X.corpses.find(c => dist(c, h) > 12 && dist(c, h) < 45), at = c && random() < .5 && good(c.x, c.z) ? { x: c.x, z: c.z } : spot(20, 44); if (at) land(W.inTown(at.x, at.z) ? random() < .6 ? 'pigeon' : 'crow' : W.heightAt(at.x, at.z) < W.WATER_Y + 1.2 ? 'gull' : 'crow', at.x, at.z, 3 + floor(random() * 5));
}
export function step(dt) {
  if (!KIT.crow_b) return; if ((wait -= dt) < 0) { wait = 3 + random() * 4; populate(); } const h = X.hero, count = {}; for (const k in sets) count[k] = 0;
  for (const f of [...flocks]) {
    const d = dist(f, h); f.t -= dt; if (d > 85 || f.fly && f.t < 0 && !f.own) { if (!f.fly || d > 45 || f.t < -6) { flocks.splice(flocks.indexOf(f), 1); continue; } }
    if (!f.fly) { const r = f.own ? 2.2 : h.car ? 16 : h.quiet > 0 ? 4 : 7.5; if (d < r || !f.own && d < min(30, h.noise || 0) || X.foes.some(z => dist(z, f) < 3)) scare(f, h.x, h.z); else if (f.t < 0) { f.t = 20; if (!f.own && random() < .4) scare(f, f.x + 1, f.z); } }
    else if (f.own && f.t < 0) { const home = X.homes()[0]; if (home) { f.x = home.x + (random() - .5) * 14; f.z = home.z + (random() - .5) * 14; } f.fly = 0; f.t = 30; for (const b of f.L) { b.x = f.x + (random() - .5) * 4; b.z = f.z + (random() - .5) * 4; } }
    const M = set(f.k); count[f.k] ||= 0;
    for (const b of f.L) {
      if (count[f.k] >= N) break; b.t -= dt; let flap = 0, tilt = 0, gy = X.floorY(b.x, b.z);
      if (f.fly) { b.air = (b.air || 0) + dt; b.a += atan2(sin(f.to + sin(b.ph + b.air * .7) * .5 - b.a), cos(f.to + sin(b.ph + b.air * .7) * .5 - b.a)) * min(1, dt * 3); const v = b.v * min(1, b.air * 2); b.x += sin(b.a) * v * dt; b.z += cos(b.a) * v * dt; b.y += (max(0, 9 + b.k * 4) - b.y) * dt * .55; flap = sin(b.ph + b.air * (b.air % 3.2 < 2 ? 21 : 5)) * (b.air % 3.2 < 2 ? .95 : .25); tilt = -.25; }
      else { b.air = 0; b.y = max(0, b.y - dt * 6); if (b.t < 0) { b.t = .8 + random() * 2.6; b.peck = random() < .6 ? 1 : 0; if (!b.peck) { b.a += (random() - .5) * 2.4; b.hop = .32; } } if (b.hop > 0) { b.hop -= dt; b.x += sin(b.a) * dt * 1.1; b.z += cos(b.a) * dt * 1.1; } tilt = b.peck ? max(0, sin(b.t * 9)) * .7 : 0; flap = 9; }
      e.set(tilt, b.a, 0); q.setFromEuler(e); s.setScalar(b.k * 1.12); p.set(b.x, gy + b.y + (b.hop > 0 ? sin(b.hop * 9.8) * .1 : 0), b.z); m4.compose(p, q, s); const i = count[f.k]++; M[0].setMatrixAt(i, m4);
      for (const sd of [1, -1]) { if (flap === 9) e.set(0, sd * 1.45, sd * -.5); else e.set(0, 0, sd * flap); q.setFromEuler(e); w4.compose(p.set(sd * .035, .19, .03), q, s.setScalar(flap === 9 ? .72 : 1)); w4.premultiply(m4); M[sd > 0 ? 1 : 2].setMatrixAt(i, w4); }
    }
  }
  for (const k in sets) for (const m of sets[k]) { m.count = count[k] || 0; if (m.count) m.instanceMatrix.needsUpdate = true; }
}
export function enter() { flocks.length = 0; wait = 1; }
