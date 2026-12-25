// Кровь: брызги, лужи, потёки на стенах, следы ботинок и пятна на одежде. Всё на земле и стенах — одна сетка с экземплярами, старые пятна вытесняются новыми.
import * as THREE from 'three';
import { U, LITE } from './gfx.js';
import * as W from './world.js';

const { sin, cos, PI, random, min, max, hypot, atan2 } = Math, N = LITE ? 70 : 240, POOL = 0, JET = 1, DROPS = 2, DRIP = 3, SHOE = 4;
let X, mesh, info, at = 0; const pools = [], M = new THREE.Matrix4(), bx = new THREE.Vector3(), by = new THREE.Vector3(), bz = new THREE.Vector3(), O = new THREE.Vector3();
/** Пять карт высот в одной текстуре: где светлее, там кровь появляется раньше. Так лужа растекается языками, а не раздувается кругом */
function atlas() {
  const S = 256, c = document.createElement('canvas'); c.width = S * 5; c.height = S; const g = c.getContext('2d'), blob = (x, y, r, a = 1) => { const q = g.createRadialGradient(x, y, 0, x, y, r); q.addColorStop(0, `rgba(255,255,255,${a})`); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(x - r, y - r, r * 2, r * 2); }; let sd = 7; const r = () => (sd = sd * 16807 % 2147483647) / 2147483647;
  g.fillStyle = '#000'; g.fillRect(0, 0, S * 5, S); const tile = (i, f) => { g.save(); g.beginPath(); g.rect(i * S + 2, 2, S - 4, S - 4); g.clip(); g.translate(i * S, 0); f(); g.restore(); };
  tile(POOL, () => { blob(128, 128, 66); for (let i = 0; i < 40; i++) { const a = r() * 6.28, d = 22 + r() ** 1.4 * 72; blob(128 + cos(a) * d, 128 + sin(a) * d * .85, 9 + r() * 25, .5); } for (let i = 0; i < 14; i++) { const a = r() * 6.28, d = 84 + r() * 30; blob(128 + cos(a) * d, 128 + sin(a) * d, 4 + r() * 6, 1); } });
  tile(JET, () => { blob(128, 40, 40, .9); for (let i = 0; i < 80; i++) { const d = r() ** .7, w = (r() - .5) * (30 + d * 150), s = 2.5 + r() * 9 * (1.15 - d); g.save(); g.translate(128 + w, 34 + d * 200); g.rotate(-w / (90 + d * 120)); g.scale(1, 1.6 + d * 2.2); blob(0, 0, s, 1); blob(0, 0, s * .8, 1); g.restore(); } });
  tile(DROPS, () => { for (let i = 0; i < 34; i++) { const a = r() * 6.28, d = r() ** .6 * 108, s = 3 + r() ** 3 * 22; blob(128 + cos(a) * d, 128 + sin(a) * d, s, 1); blob(128 + cos(a) * d, 128 + sin(a) * d, s * .8, 1); } });
  tile(DRIP, () => { for (let i = 0; i < 40; i++) { const a = r() * 6.28, d = r() ** .8 * 74; blob(128 + cos(a) * d, 78 + sin(a) * d * .85, 5 + r() * 17, .9); } for (let i = 0; i < 11; i++) { const x = 72 + r() * 112, y = 70 + r() * 40, l = 40 + r() * 110; for (let k = 0; k < 30; k++) blob(x + sin(k * .5 + i) * 1.2, y + l * k / 30, 5.5 - k * .1, .8 - k * .017); } });
  tile(SHOE, () => { for (let k = 0; k < 9; k++) { blob(128, 60 + k * 11, 30 - abs3(k - 3) * 3, .5); } for (let k = 0; k < 4; k++) blob(128, 188 + k * 7, 24, .5); g.fillStyle = '#000'; for (let y = 34; y < 226; y += 13) g.fillRect(80, y, 96, 4); });
  const t = new THREE.CanvasTexture(c); t.anisotropy = 8; return t;
}
const abs3 = v => Math.abs(v) ** 1.2;
export function init(ctx) {
  X = ctx; const g = new THREE.PlaneGeometry(1, 1).rotateX(-PI / 2); info = new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4); g.setAttribute('aI', info);     // плитка, рождение, сколько секунд растёт, полнота
  const m = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: .3, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -6 }), tx = { value: atlas() };
  m.onBeforeCompile = s => { s.uniforms.uTime = U.uTime; s.uniforms.uB = tx; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 aI; varying vec4 vI; varying vec2 vQ;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvI = aI; vQ = uv;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vI; varying vec2 vQ; uniform sampler2D uB; uniform float uTime;').replace('#include <map_fragment>', `float age = uTime - vI.y, gr = clamp(age / max(vI.z, .01), 0., 1.), h = texture2D(uB, vec2((vI.x + vQ.x) / 5., vQ.y)).r, th = mix(.97, 1. - vI.w, 1. - (1. - gr) * (1. - gr)), dry = smoothstep(25., 160., age);
      float al = smoothstep(th, th + .07, h); if (al < .01) discard; float deep = smoothstep(th, th + .4, h); diffuseColor = vec4(mix(mix(vec3(.13, .004, .003), vec3(.034, .001, .002), deep), vec3(.04, .012, .008), dry), al * mix(.94, .8, dry));`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(.16, .92, dry);'); };
  mesh = new THREE.InstancedMesh(g, m, N); mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage); mesh.count = 0; mesh.frustumCulled = false; mesh.receiveShadow = true; mesh.renderOrder = 1; X.scene.add(mesh);
}
function lay(tile, grow, full, r) { M.makeBasis(bx.multiplyScalar(r), by, bz.multiplyScalar(r)); M.setPosition(O); mesh.setMatrixAt(at, M); info.setXYZW(at, tile, U.uTime.value, grow, full); mesh.instanceMatrix.needsUpdate = info.needsUpdate = true; at = (at + 1) % N; mesh.count = max(mesh.count, at || N); }
/** Пятно на земле: a — куда смотрит, r — размер в метрах */
export function drop(x, z, tile, r, a = random() * 6.28, grow = .15, full = .8) {
  if (!mesh || W.inLake(x, z)) return; const y = X.floorY(x, z), e = .4, f = X.floorY; let nx = f(x - e, z) - f(x + e, z), nz = f(x, z - e) - f(x, z + e); if (Math.abs(nx) > .7 || Math.abs(nz) > .7) nx = nz = 0;       // край крыльца не наклоняет пятно
  by.set(nx, e * 2, nz).normalize(); bz.set(sin(a), 0, cos(a)); bz.addScaledVector(by, -bz.dot(by)).normalize(); bx.crossVectors(by, bz); O.set(x, y, z).addScaledVector(by, .035 + at % 8 * .0015); lay(tile, grow, full, r);
}
export function pool(x, z, r = 1.7) { drop(x, z, POOL, r, undefined, 7, .82); pools.push({ x, z, r: r * .36, t: U.uTime.value }); if (pools.length > 24) pools.shift(); }
/** Стена за спиной: два луча рядом дают и точку, и наклон стены */
function wall(x, y, z, a, k) {
  const far = 1.9, ray = s => { const ox = x + cos(a) * s, oz = z - sin(a) * s; for (let d = .2; d < far; d += .1) if (!W.clear(ox, oz, ox + sin(a) * d, oz + cos(a) * d)) return [ox + sin(a) * (d - .05), oz + cos(a) * (d - .05), d]; }, p = ray(-.12), q = ray(.12); if (!p || !q || Math.abs(p[2] - q[2]) > .5) return false;
  let nx = -(q[1] - p[1]), nz = q[0] - p[0]; const l = hypot(nx, nz) || 1; nx /= l; nz /= l; if (nx * sin(a) + nz * cos(a) > 0) { nx = -nx; nz = -nz; } by.set(nx, 0, nz); bz.set(0, -1, 0); bx.crossVectors(by, bz); O.set((p[0] + q[0]) / 2 + nx * .1, y, (p[1] + q[1]) / 2 + nz * .1); lay(DRIP, 2.5, .7, .8 + k * .7); return true;
}
/** Удар или пуля: n — сила, a — куда летит (без него во все стороны), big — разорвало */
export function hit(x, y, z, n = 9, a, big) {
  const dir = a !== undefined, S = dir ? sin(a) : 0, C = dir ? cos(a) : 0, K = min(26, n * 1.5);
  for (let i = 0; i < K; i++) { const v = dir ? 1 + random() * 4.5 : 0; X.puff(x, y, z, { life: .45 + random() * .4, size: .05 + random() ** 2 * .15, vx: S * v, vz: C * v, vy: 1.9, spread: dir ? 1.7 : 3.4, g: 10, col: [.2 + random() * .08, .012, .012] }); }
  X.puff(x, y, z, { life: .28, size: .28, grow: .75, vy: .3, spread: .5, vx: S * 1.6, vz: C * 1.6, a: .5, col: [.3, .02, .02] });
  if (big) for (let i = 0; i < 9; i++) X.puff(x, y, z, { life: .9, size: .13 + random() * .14, vx: S * 2.4, vz: C * 2.4, vy: 3.6, spread: 3.6, g: 11, col: [.13, .012, .015] });
  if (n < 4 && random() < .5) return; X.after(.22, () => { if (dir && wall(x, y, z, a, min(1, n / 14))) return; const d = dir ? .75 + random() * .5 : 0; drop(x + S * d, z + C * d, dir ? JET : DROPS, (dir ? 1.1 : .9) + min(1.3, n * .06) + (big ? .8 : 0), dir ? a : undefined, .2, .55 + random() * .25); });
}
/** Пятна на одежде: 0..1, рисует шейдер персонажа в anim.js */
export const soak = (A, k, lim = .62) => { if (A) A.blood = max(A.blood || 0, min(lim, (A.blood || 0) + k)); };
/** Герой: следы после лужи, капли от раны, дождь и вода смывают */
let sx = 0, sz = 0, left = 1, soles = 0, drip = 0;
export function step(dt, h, hurt, rain) {
  if (h.car || h.ride) return; const t = U.uTime.value; for (const p of pools) if (t - p.t > 1.5 && t - p.t < 45 && hypot(p.x - h.x, p.z - h.z) < p.r) soles = 12;
  if (hypot(h.x - sx, h.z - sz) > .62) { if (soles > 0) { soles--; left = -left; drop(h.x + cos(h.a) * .12 * left, h.z - sin(h.a) * .12 * left, SHOE, .42, h.a + PI + .12 * left, .01, .25 + soles * .045); } sx = h.x; sz = h.z; }
  if (hurt && (drip -= dt) < 0) { drip = .7 + random() * .9; drop(h.x + (random() - .5) * .3, h.z + (random() - .5) * .3, DROPS, .35 + random() * .3); }
  if (h.A?.blood) h.A.blood = max(0, h.A.blood - dt * (W.inLake(h.x, h.z) ? .35 : rain > .2 ? .03 : .0025));
}
export const count = () => mesh?.count || 0;
