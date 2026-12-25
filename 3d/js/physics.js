// Физика вещей: бочки катятся, заборы и столбы падают, взрыв раскидывает всё вокруг, тела отлетают, щепки скачут
import * as THREE from 'three';
import * as W from './world.js';

const { hypot, sin, cos, atan2, abs, min, max, random, PI, sign } = Math;
/** Вес в условных килограммах: руками сдвинешь до 90. up — стоячее: не скользит, а падает */
const LOOSE = { barrels: { m: 70 }, bench: { m: 45 }, dumpster: { m: 260 }, hay: { m: 90 }, jersey: { m: 600 }, sign_stop: { m: 30, up: 1 }, sign_road: { m: 80, up: 1 }, lantern: { m: 70, up: 1 }, lamp: { m: 160, up: 1 }, pole: { m: 260, up: 1 }, fence_wood: { m: 25, up: 1 }, fence_net: { m: 40, up: 1 } };
const awake = new Set(), bits = [], N = 160, _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _p = new THREE.Vector3(), _s = new THREE.Vector3(), _c = new THREE.Color(); let X, mesh, bi = 0;
export const loose = e => LOOSE[e?.b?.name];

export function init(ctx) {
  X = ctx; const g = new THREE.TetrahedronGeometry(1, 0); mesh = new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ roughness: .9, flatShading: true }), N); mesh.frustumCulled = false; mesh.castShadow = false; _m.makeScale(0, 0, 0); for (let i = 0; i < N; i++) { mesh.setMatrixAt(i, _m); mesh.setColorAt(i, _c.set('#fff')); } X.scene.add(mesh);
}
/** Осколки: n штук цвета col разлетаются со скоростью v */
export function burst(x, y, z, n, col, v = 3, size = .1) {
  for (let i = 0; i < n; i++) { const a = random() * 6.28, k = v * (.3 + random() * .8), s = size * (.5 + random()); bits[bi] = { x, y, z, vx: sin(a) * k, vz: cos(a) * k, vy: v * (.5 + random() * .8), r: random() * 6, w: 6 + random() * 14, t: 2.4 + random() * 1.6, sx: s * (.4 + random() * .4), sy: s * .35, sz: s * (.8 + random() * 1.1) }; mesh.setColorAt(bi, _c.setRGB(...col).multiplyScalar(.75 + random() * .5)); bi = (bi + 1) % N; } mesh.instanceColor.needsUpdate = true;
}
function wake(e, vx, vz, vy = 0) {
  const L = loose(e); if (!L || e.down) return; const g = e.b.mesh?.boundingSphere; if (g && !e.b.wide) { e.b.wide = 1; g.radius += 14; }
  if (L.up) { const f = vx * sin(e.a) + vz * cos(e.a); e.down = 1; e.fall = { t: .02, v: .5 + min(3, hypot(vx, vz) * .25), s: f < 0 ? -1 : 1 }; if (e.c) W.removeCollider(e.c); e.c = null; for (const l of W.lamps) if (hypot(l.x - e.x, l.z - e.z) < 2.4) l.on = false; const wood = /wood|pole/.test(e.b.name); burst(e.x, e.y + .5, e.z, 6, wood ? [.45, .32, .2] : [.5, .5, .52], 2.5); }
  else { e.v ||= { x: 0, z: 0, y: 0, w: 0 }; e.v.x += vx; e.v.z += vz; e.v.y = max(e.v.y, vy); e.v.w += (random() - .5) * hypot(vx, vz) * .5; } awake.add(e);
}
export const forget = e => { awake.delete(e); e.v = e.fall = null; };
/** Герой или мертвец упёрся: лёгкое сдвигает */
export function nudge(p, dx, dz, v, force = 90) { W.around(p.x, p.z, p.r + .22, c => { const L = loose(c.e); if (!L || L.m > force || L.up && force < 200) return; if ((c.x - p.x) * dx + (c.z - p.z) * dz <= 0) return; const e = c.e, k = v * .9 - ((e.v?.x || 0) * dx + (e.v?.z || 0) * dz); if (k > 0) wake(e, dx * k, dz * k); }); }
/** Машина сносит то, что легче её. Возвращает долю сохранённого хода и удар */
export function ram(x, z, r, dir, v) { let keep = 1, hit = 0; W.around(x, z, r + .1, c => { const L = loose(c.e); if (!L || c.off || L.m > 60 * abs(v)) return; const s = sign(v), q = abs(v) * .9; wake(c.e, sin(dir) * s * q, cos(dir) * s * q, L.up ? 0 : 1 + abs(v) * .16); keep *= 1 - min(.5, L.m / 1400); hit += L.m * .012; }); return { keep, hit }; }
export function blast(x, z, r) { W.around(x, z, r * 1.6, c => { const L = loose(c.e); if (!L) return; const dx = c.x - x, dz = c.z - z, d = max(.6, hypot(dx, dz)), k = min(7, 600 / L.m) * (1.15 - d / (r * 1.7)); if (k > .6) wake(c.e, dx / d * k, dz / d * k, k * .7); }); for (const e of X.corpses) { const d = hypot(e.x - x, e.z - z); if (d < r && e.t > 3) fling(e, atan2(e.x - x, e.z - z), 6); } }
/** Тело отлетает от последнего удара */
export function fling(e, from, v, up = v * .5) { e.fv = { x: sin(from) * v, z: cos(from) * v, y: up, h: 0 }; }
export function body(e, dt) { const f = e.fv; if (!f) return; f.y -= 15 * dt; f.h += f.y * dt; if (f.h <= 0) { f.h = 0; f.y = f.y < -3 ? -f.y * .25 : 0; const k = max(0, 1 - 6 * dt); f.x *= k; f.z *= k; } e.x += f.x * dt; e.z += f.z * dt; W.collide(e, .35); e.A.obj.position.set(e.x, X.floorY(e.x, e.z) + f.h, e.z); if (!f.h && hypot(f.x, f.z) < .15) e.fv = null; }

export function step(dt) {
  for (const e of [...awake]) {
    if (e.fall) { const f = e.fall; f.v += 9 * sin(min(PI / 2, f.t + .06)) * dt; f.t += f.v * dt; if (f.t > 1.5) { f.t = 1.5; if (f.v > 1.4) { f.v *= -.22; X.puff(e.x + sin(e.a) * f.s, e.y + .15, e.z + cos(e.a) * f.s, { life: .8, size: .5, grow: 1.1, vy: .5, spread: 1.4, a: .3, col: [.55, .48, .38] }); X.thud(e.x, e.z); } else { awake.delete(e); e.fall = null; } } e.tilt = f.t * f.s; W.transformNode({ e }, 1); continue; }
    const v = e.v, c = e.c, r = min(.9, c?.r || .7), G = W.heightAt(e.x, e.z); v.y -= 14 * dt; e.y += v.y * dt; const air = e.y > G + .02; if (e.y <= G) { if (v.y < -2.5) { v.y *= -.32; X.thud(e.x, e.z); } else v.y = 0; e.y = G; } const k = max(0, 1 - (air ? .4 : 4.6) * dt); v.x *= k; v.z *= k; v.w *= k;
    if (c) W.removeCollider(c); const p = { x: e.x + v.x * dt, z: e.z + v.z * dt }, ox = p.x, oz = p.z; if (W.collide(p, r)) { const nx = p.x - ox, nz = p.z - oz, n = hypot(nx, nz) || 1, q = (v.x * nx + v.z * nz) / n; if (q < 0) { v.x -= 1.35 * q * nx / n; v.z -= 1.35 * q * nz / n; } W.around(ox, oz, r + .05, o => { if (o.e && o.e !== e && loose(o.e) && !loose(o.e).up && hypot(v.x, v.z) > 1) wake(o.e, v.x * .5, v.z * .5); }); }
    e.x = p.x; e.z = p.z; e.a += v.w * dt; e.tilt = air ? (e.tilt || 0) + hypot(v.x, v.z) * .35 * dt : (e.tilt || 0) * max(0, 1 - 9 * dt); if (e.node) { e.node.x = e.x; e.node.z = e.z; } if (c) { c.x = e.x; c.z = e.z; c.a = e.a; W.addCollider(c); } W.transformNode({ e }, 1);
    if (!air && hypot(v.x, v.z) < .08) { e.v = null; e.tilt = 0; W.transformNode({ e }, 1); awake.delete(e); }
  }
  let any = false; for (let i = 0; i < N; i++) { const b = bits[i]; if (!b) continue; any = true; b.t -= dt; b.vy -= 13 * dt; b.x += b.vx * dt; b.y += b.vy * dt; b.z += b.vz * dt; const G = X.floorY(b.x, b.z) + .03; if (b.y < G) { b.y = G; b.vy = b.vy < -1.5 ? -b.vy * .38 : 0; b.vx *= .55; b.vz *= .55; b.w *= .45; } b.r += b.w * dt; const s = b.t < .4 ? max(0, b.t / .4) : 1; mesh.setMatrixAt(i, _m.compose(_p.set(b.x, b.y, b.z), _q.setFromEuler(_e.set(b.r, b.r * .7, b.r * .4)), _s.set(b.sx * s, b.sy * s, b.sz * s))); if (b.t <= 0) bits[i] = null; } if (any) mesh.instanceMatrix.needsUpdate = true;
}
