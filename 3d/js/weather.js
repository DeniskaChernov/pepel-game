// Погода с последствиями: гроза, радуга, жара. Когда что бывает, решает season.js, здесь то, что видно и слышно
import * as THREE from 'three';
import { part, KIT, mat } from './gfx.js';
import * as W from './world.js';
import * as R from './game.js';
import * as ui from './ui.js';
import * as Season from './season.js';

const { abs, hypot, sin, cos, random, max, min, PI } = Math, dist = (a, b) => hypot(a.x - b.x, a.z - b.z), pick = L => L[random() * L.length | 0], rnd = (a, b) => a + random() * (b - a);
let X, bolt = null, lit = 0, next = 9, bow = null, told = 0, drip = 0, spray = 0; export const init = ctx => { X = ctx; };
/** Самопроверка зовёт удары и радугу сама: случайная гроза портила бы чужие проверки */
const TEST = /[?&]test/.test(location.search), mem = () => R.S.d.sky ||= {};
export function enter() { vents = null; bow?.g.removeFromParent(); bow = null; if (bolt) bolt.visible = false; lit = 0; next = 9; told = 0; }
/** Насколько ярче обычного кадр прямо сейчас. Одна мягкая вспышка без мельтешения: от частых бывает плохо */
export const flash = () => lit;

// ---------- гроза ----------
const boltMat = new THREE.MeshBasicMaterial({ color: '#dfe9ff', transparent: true, depthWrite: false, fog: false, side: THREE.DoubleSide });
/** Ломаная из неба в точку: две скрещённые ленты, чтобы была видна с любой стороны */
function draw(x, y, z) {
  const P = [], I = [], seg = (a, b, w) => { for (const [u, v] of [[w, 0], [0, w]]) { const n = P.length / 3; P.push(a[0] - u, a[1], a[2] - v, a[0] + u, a[1], a[2] + v, b[0] - u * .8, b[1], b[2] - v * .8, b[0] + u * .8, b[1], b[2] + v * .8); I.push(n, n + 1, n + 2, n + 1, n + 3, n + 2); } };
  const run = (p, n, h, w) => { for (let i = 0; i < n; i++) { const q = [p[0] + rnd(-1.1, 1.1), p[1] + h, p[2] + rnd(-1.1, 1.1)]; seg(p, q, w); if (w > .05 && random() < .3) run(p, 3, h * -.35, w * .45); p = q; } };
  run([0, 0, 0], 14, 2.2, .065); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); if (!bolt) { bolt = new THREE.Mesh(g, boltMat); bolt.frustumCulled = false; bolt.renderOrder = 9; X.scene.add(bolt); } else { bolt.geometry.dispose(); bolt.geometry = g; } bolt.position.set(x, y, z); bolt.visible = true; boltMat.opacity = 1;
}
/** Дерево под удар: в кадре, но не на своей земле и не в городе. Камера смотрит с юго-востока, поэтому позади героя видно меньше */
const target = (a, b) => { const L = []; for (const n of W.nodes.values()) if (n.kind === 'tree' && !n.gone && !n.fall && R.S.gone[n.id] == null) { const d = dist(n, X.hero); const u = (n.x - X.hero.x + n.z - X.hero.z) * Math.SQRT1_2, v = (n.x - X.hero.x - n.z + X.hero.z) * Math.SQRT1_2; if (d > a && d < b && u > -8 && abs(v) < 14 && !X.zoneAt(n.x, n.z) && !W.inTown(n.x, n.z)) L.push(n); } return L.length ? pick(L) : null; };
export function strike(n = target(5, 20)) {
  if (!n) return far(); draw(n.x, n.e.y, n.z); lit = 1; const S = R.S, h = X.hero, d = dist(n, h); X.after(d / 340 + .05, () => X.snd('thunder', 1.6)); X.view.shake = max(X.view.shake, .5 * (1 - d / 40)); X.fell(n); X.burn(n.x, n.z); for (let i = 0; i < 10; i++) X.puff(n.x, n.e.y + 1 + random() * 3, n.z, { life: .7, size: .12, vy: 3, spread: 5, g: 9, col: [1, .75, .35] });
  if (d < 3 && !h.car && !h.ride && !X.inside()) { S.h.hp = max(min(S.h.hp, 10), S.h.hp - 30); ui.msg('Молния выбрала дерево рядом с тобой. Волосы дымятся, но ты жив', 'bad'); }
  for (const e of X.foes) if (!e.boss && dist(e, n) < 90) e.go = { x: n.x + rnd(-3, 3), z: n.z + rnd(-3, 3) }; if (!mem().storm) { mem().storm = 1; ui.msg('Молния бьёт в деревья. Держись подальше от леса: мертвецы идут на гром, а сухостой горит', 'bad'); } return n;
}
/** Далёкий разряд: сперва свет, потом звук, как и положено */
function far() { lit = max(lit, .45); X.after(rnd(.8, 3.2), () => X.snd('rumble', rnd(.6, 1.2))); return null; }

// ---------- радуга ----------
const bowMat = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { uA: { value: 0 } }, vertexShader: 'varying vec2 vU; void main() { vU = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
  fragmentShader: 'uniform float uA; varying vec2 vU; void main() { float h = .78 * (1. - vU.x); vec3 c = clamp(abs(fract(h + vec3(0., .667, .333)) * 6. - 3.) - 1., 0., 1.); gl_FragColor = vec4(c, uA * smoothstep(0., .25, vU.x) * smoothstep(1., .75, vU.x) * smoothstep(0., .12, vU.y) * smoothstep(1., .88, vU.y)); }' });
function arc(r, w) { const P = [], T = [], I = []; for (let i = 0; i <= 40; i++) { const a = i / 40 * PI; for (const j of [0, 1]) { P.push(cos(a) * (r + j * w), sin(a) * (r + j * w), 0); T.push(j, i / 40); } if (i < 40) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(T, 2)); g.setIndex(I); return g; }
/** Встаёт за героем со стороны, куда смотрит камера. Горшок у того конца, где свободная земля */
export function rainbow() {
  if (bow) return bow; const h = X.hero, c = { x: h.x - 3.4, z: h.z - 3.4 }, r = 10.5, k = Math.SQRT1_2, ends = [1, -1].map(s => ({ x: c.x + s * k * r, z: c.z - s * k * r })), ok = p => W.isFree(p.x, p.z, .3) && W.heightAt(p.x, p.z) > W.WATER_Y + .3 && !W.buildingAt(p.x, p.z, 1);
  const g = new THREE.Group(), m = new THREE.Mesh(arc(r - .9, 1.8), bowMat); m.rotation.y = PI / 4; m.scale.y = .46;   /* приплюснута нарочно: круглая вся ушла бы за верх кадра */ m.position.set(c.x, W.heightAt(c.x, c.z) - .5, c.z); m.renderOrder = 8; g.add(m); X.scene.add(g); bow = { g, a: 0, pot: null }; const e = mem().pot !== R.S.day && ends.find(ok);
  if (e && KIT.o_pot?.ok) { const p = part('o_pot', mat('prop')); p.position.set(e.x, W.heightAt(e.x, e.z), e.z); p.scale.setScalar(1.6); g.add(p); bow.pot = { ...e, m: p }; }
  if (R.S.folk.length) { R.S.morale = min(100, R.S.morale + 3); ui.msg('Радуга. Жители загадали желания, настроение +3. Половина загадала тушёнку', 'good'); } const pal = X.men.find(m => m.f === 'pal'); if (pal && dist(pal, h) < 25) X.float(pal.x, X.floorY(pal.x, pal.z) + 2.3, pal.z, 'Под радугой горшок! Дед врать не станет!', '#ffe0a0', 3); return bow;
}
export function cand(c) { const p = bow?.pot; if (p) c(2, { t: 'Горшок под радугой', x: p.x, z: p.z, do: () => { X.busy(1.2, 'Gather', p.x, p.z); X.after(1.1, () => { if (!bow?.pot) return; p.m.removeFromParent(); bow.pot = null; mem().pot = R.S.day; R.give([['can', 3], ['tokens', 7]]); ui.msg('В горшке тушёнка и жетоны. Золото, видимо, забрали до тебя', 'good'); }); } }); }

/** Трещины дышат по очереди: тридцать секунд тишины, четыре секунды пара */
let steam = 0, vents = null; const hiss = dt => { if ((steam -= dt) > 0) return; steam = .1; const t = performance.now() / 1000; for (const e of vents ||= [...W.batch.values()].filter(b => b.name === 'fumarole').flatMap(b => b.L)) if (abs(e.x - X.hero.x) < 45 && abs(e.z - X.hero.z) < 45) { const on = (t + e.x * 3) % 34 < 4; if (on || random() < .12) for (let i = on ? 3 : 1; i--;) X.puff(e.x + rnd(-.3, .3), e.y + .2, e.z + rnd(-.3, .3), { life: on ? 2.4 : 1.6, size: .4, grow: 1.8, vy: on ? 3.4 : .9, spread: .5, a: on ? .4 : .2, col: [.86, .84, .76] }); } };
export function step(dt) { hiss(dt);
  lit = max(0, lit - dt * 2.6); if (bolt?.visible && (boltMat.opacity -= dt * 3.2) <= 0) bolt.visible = false; if (TEST) return; const S = R.S, out = !W.cell.on && !X.hero.ride;
  if (Season.storm() && X.wet() > .4 && out) { if ((next -= dt) < 0) { next = rnd(11, 32); random() < .4 && !X.inside() ? strike() : far(); } }
  const w = X.wet(), h = X.hero; if (w > .45 && Season.snow() < .3 && !W.cell.on) {
    // капель с карнизов: ближние дома, по капле со случайной точки края
    if ((drip -= dt) < 0) { drip = .03; for (const b of W.buildings) if (!b.at && abs(b.x - h.x) < 24 && abs(b.z - h.z) < 24 ) for (let k = hypot(b.x - h.x, b.z - h.z) < 13 ? 3 : 1; k--;) { const s = random() < .5 ? 1 : -1, side = random() < .5, a = b.m.w / 2 + .5, c = b.m.d / 2 + .5, p = b.toWorld(side ? s * a : rnd(-a, a), side ? rnd(-c, c) : s * c, {}); X.puff(p.x, b.y + b.m.h - .1, p.z, { life: .7, size: .12, vy: -.5, spread: .1, g: 9, a: .95, col: [.72, .82, .92] }); } }
    // брызги из-под сапог и колёс
    const v = h.car ? abs(h.car.v ?? h.noise - 12) : h.v || 0; if (v > (h.car ? 4 : 3) && !h.ride && (spray -= dt) < 0 && X.floorAt(h.x, h.z) === 'wet') { spray = h.car ? .04 : .2; const y = X.footY(h.x, h.z) + .08; for (let i = 0; i < (h.car ? 4 : 5); i++) { const q = h.car ? (random() < .5 ? 1 : -1) * 1 : 0; X.puff(h.x + cos(h.a) * q - sin(h.a) * (h.car ? 1.2 : 0), y, h.z - sin(h.a) * q - cos(h.a) * (h.car ? 1.2 : 0), { life: .45, size: h.car ? .14 : .06, vy: h.car ? 2.6 : 1.5, spread: h.car ? 3 : 1.8, g: 8, a: .6, col: [.7, .78, .86] }); } }
  }
  const on = Season.rainbow() && out; if (on && !bow && !X.inside()) rainbow(); if (bow) { bow.a = max(0, min(1, bow.a + (on ? dt : -dt) * .3)); bowMat.uniforms.uA.value = bow.a * .5; if (!on && !bow.a) { bow.g.removeFromParent(); bow = null; } }
  if (Season.heat() > .5 && told !== S.day) { told = S.day; if (mem().heat !== S.day) { mem().heat = S.day; ui.msg('Жара. Пить хочется в полтора раза быстрее. Мертвецам тоже тяжело: они протухают и еле ползут', ''); } }
}
export const state = () => ({ bow, bolt, next });
