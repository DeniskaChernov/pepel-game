// Персонажи: сборка модели в одну сетку, анимации через обратную кинематику (цели для кистей и стоп), предмет в руке.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { part, mat, grab } from './gfx.js';

const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), Q = () => new THREE.Quaternion(), { sin, cos, PI, max, min, abs } = Math;
const eul = a => new THREE.Quaternion().setFromEuler(new THREE.Euler(a[0] || 0, a[1] || 0, a[2] || 0, 'YXZ')), arc = (a, b) => new THREE.Quaternion().setFromUnitVectors(a.clone().normalize(), b.clone().normalize());
const ease = t => t * t * (3 - 2 * t), lerp = (a, b, t) => a + (b - a) * t, mixA = (a, b, t) => a.map((x, i) => lerp(x, b[i], t));
/** Ключевые позы: [[t, поза], …], поля поз — массивы чисел. */
function keyed(keys, t) { let i = 0; while (i < keys.length - 2 && keys[i + 1][0] <= t) i++; const [a, A] = keys[i], [b, B] = keys[i + 1], k = ease(min(1, max(0, (t - a) / (b - a)))), o = {}; for (const f of new Set([...Object.keys(A), ...Object.keys(B)])) o[f] = mixA(A[f] ?? B[f], B[f] ?? A[f], k); return o; }

// Поза: hip смещение таза, hipR/spine/head — повороты, handR/L — цель кисти от плеча (доли длины руки, в осях груди),
// poleR/L — куда смотрит локоть, fR/tR — направление пальцев и большого пальца, curl — сжатие, footL/R: [x, y, z, наклон]
const REST = { hip: [0, -.015, 0], hipR: [0, 0, 0], spine: [.04, 0, 0], head: [0, 0, 0], handR: [-.09, -.965, .1], handL: [.09, -.965, .1], poleR: [-.25, 0, -1], poleL: [.25, 0, -1], fR: [.05, -1, .15], tR: [.25, .1, 1], fL: [-.05, -1, .15], tL: [-.25, .1, 1], curl: [.45, .45], footL: [.1, 0, .02, 0], footR: [-.1, 0, -.02, 0], };
const HOLD = {     // как руки держат предмет
  none: {}, melee: { handR: [-.12, -.72, .42], fR: [.05, -.35, 1], tR: [.05, 1, .3], curl: [.5, 1.25] },
  pistol: { handR: [-.02, -.62, .55], handL: [-.28, -.6, .55], fR: [.05, -.45, 1], tR: [.1, 1, .4], fL: [-.4, -.4, .8], tL: [-.2, 1, .3], curl: [.9, 1.1] },
  long: { handR: [.12, -.62, .30], handL: [-.18, -.42, .58], poleR: [-1, -.4, -.3], poleL: [1, -.8, 0], fR: [.75, -.1, .7], tR: [.1, 1, .1], fL: [-.6, .5, .6], tL: [.1, .1, 1], curl: [1.0, 1.15] },
  bow: { handR: [.12, -.62, .30], handL: [-.18, -.42, .58], poleR: [-1, -.4, -.3], poleL: [1, -.8, 0], fR: [.75, -.1, .7], tR: [.1, 1, .1], fL: [-.6, .5, .6], tL: [.1, .1, 1], curl: [1.0, 1.15] },
};
const base = (o, m) => ({ ...REST, ...(m ? HOLD[m] : {}), ...o });

function gait(t, m, { len, lift, sway, lean, bob, arm, duty, bend = 0 }) {   // t 0..1; стопа: опора едет назад, перенос дугой
  const foot = p => { p = ((p % 1) + 1) % 1; if (p < duty) { const k = p / duty; return [len * (.5 - k), 0, k > .75 ? (k - .75) * 2.2 : k < .12 ? -(.12 - k) * 2.5 : 0]; } const k = (p - duty) / (1 - duty), e = ease(k); return [len * (-.5 + e), sin(PI * k) * lift, lerp(.55, -.3, k) * (lift > .1 ? 1.5 : 1)]; };
  const a = foot(t), b = foot(t + .5), w = t * 2 * PI, o = base({}, m);
  o.footL = [.085, a[1], a[0], a[2]]; o.footR = [-.085, b[1], b[0], b[2]]; o.hip = [sin(w) * sway, -bob * 1.3 - bend + bob * cos(2 * w + (duty < .5 ? PI : .5)), 0]; o.hipR = [lean * .3, sin(w + 1.57) * -.1 * (arm > .3 ? 1.6 : 1), sin(w) * .03]; o.spine = [lean, sin(w + 1.57) * .16 * (arm > .3 ? 1.5 : 1), -sin(w) * .03]; o.head = [-lean * .8, sin(w + 1.57) * -.06, 0];
  const s = cos(w); if (m === 'none' || !m || m === 'melee') { const run = arm > .3; o.handL = run ? [.02, -.52 + .1 * -s, .34 - s * .42] : [.09, -.95 + .05 * abs(s), .08 - s * arm]; o.fL = run ? [-.3, .2 - s * .4, 1] : [-.05, -1, .2 - s * .3]; o.tL = run ? [-.2, 1, 0] : [-.2, .1, 1]; if (m !== 'melee') { o.handR = run ? [-.02, -.52 + .1 * s, .34 + s * .42] : [-.09, -.95 + .05 * abs(s), .08 + s * arm]; o.fR = run ? [.3, .2 + s * .4, 1] : [.05, -1, .2 + s * .3]; o.tR = run ? [.2, 1, 0] : [.2, .1, 1]; if (run) o.curl = [1, 1]; } else o.handR = [-.12, -.7 + .03 * s, (run ? .3 : .4) + s * .12]; }
  else { o.handR = [o.handR[0], o.handR[1] + .02 * sin(2 * w), o.handR[2]]; o.handL = [o.handL[0], o.handL[1] + .02 * sin(2 * w), o.handL[2]]; }
  return o;
}
const loop = (dur, f, n = 16) => ({ dur, f, n, loop: true }), once = (dur, keys, n = 18, hold) => ({ dur, f: t => { const p = keyed(keys, t); return p; }, n, loop: false, hold });
const SW = { tR: [.1, .5, -1], fR: [.1, 1, .4] };
const CLIPS = {
  Hit: once(.42, [[0, base({})], [.25, base({ spine: [-.3, .25, .1], head: [-.3, .2, 0], hip: [0, -.04, -.06], handR: [-.35, -.6, .35], handL: [.4, -.55, .4] })], [1, base({})]]),
  Death: once(1.15, [[0, base({})], [.22, base({ spine: [-.35, .2, .1], head: [-.4, .1, .1], hip: [0, -.12, -.08], handR: [-.5, -.5, .3], handL: [.5, -.5, .3] })], [.55, base({ hipR: [-.7, .1, 0], hip: [0, -.55, -.3], spine: [-.1, 0, 0], head: [.3, 0, 0], handR: [-.7, -.4, .2], handL: [.7, -.3, .1], footL: [.16, .02, .35, -.4], footR: [-.14, .02, .2, -.4] })], [.8, base({ hipR: [-1.5, .1, .05], hip: [0, -.84, -.42], spine: [.02, .1, 0], head: [.15, .3, 0], handR: [-.85, -.25, -.05], handL: [.8, -.45, -.02], footL: [.2, .06, .52, -1.4], footR: [-.16, .06, .45, -1.4] })], [1, base({ hipR: [-1.54, .1, .05], hip: [0, -.86, -.42], spine: [0, .1, 0], head: [.05, .4, 0], handR: [-.9, -.25, -.08], handL: [.85, -.45, -.06], footL: [.2, .05, .5, -1.5], footR: [-.16, .05, .44, -1.5] })]], 22, true),
  Swing: once(.62, [[0, base({}, 'melee')], [.28, base({ handR: [-.42, .28, -.18], poleR: [-1, .2, -.4], ...SW, spine: [-.08, -.55, 0], handL: [.1, -.5, .5], hipR: [0, -.25, 0], hip: [0, -.03, -.04], curl: [.6, 1.25] }, 'melee')], [.5, base({ handR: [.28, -.32, .82], poleR: [-1, -.2, 0], fR: [.4, -.6, .8], tR: [.7, .5, .6], spine: [.25, .5, 0], handL: [.3, -.55, -.1], hipR: [.05, .25, 0], hip: [0, -.07, .08], curl: [.6, 1.25] }, 'melee')], [.68, base({ handR: [.42, -.62, .45], fR: [.8, -.5, .3], tR: [.6, -.2, .8], spine: [.3, .6, 0], hipR: [.05, .25, 0], hip: [0, -.07, .07], curl: [.6, 1.25] }, 'melee')], [1, base({}, 'melee')]], 22),
  Stab: once(.5, [[0, base({}, 'melee')], [.3, base({ handR: [-.2, -.42, .05], fR: [.1, 0, 1], tR: [.05, .3, 1], spine: [0, -.45, 0], hip: [0, -.04, -.05], curl: [.6, 1.25] }, 'melee')], [.52, base({ handR: [.12, -.12, .95], fR: [.2, .05, 1], tR: [.0, .15, 1], spine: [.2, .4, 0], hip: [0, -.07, .12], footR: [-.1, 0, .02, 0], curl: [.6, 1.25] }, 'melee')], [1, base({}, 'melee')]], 18),
  Punch: once(.42, [[0, base({ handR: [.0, -.3, .4], handL: [0, -.3, .4], curl: [1.3, 1.3] })], [.3, base({ handR: [-.15, -.3, .15], handL: [0, -.2, .5], fR: [0, .3, 1], tR: [.6, 1, 0], spine: [0, -.4, 0], curl: [1.3, 1.3] })], [.55, base({ handR: [.15, .02, .98], handL: [.05, -.25, .35], fR: [.1, 0, 1], tR: [1, .6, 0], spine: [.15, .5, 0], hip: [0, -.05, .08], curl: [1.3, 1.3] })], [1, base({ handR: [.0, -.3, .4], handL: [0, -.3, .4], curl: [1.3, 1.3] })]], 16),
  Throw: once(.55, [[0, base({})], [.35, base({ handR: [-.35, .35, -.35], poleR: [-1, .2, -.4], fR: [.1, 1, -.4], tR: [.2, .4, -1], handL: [.1, -.25, .8], spine: [-.15, -.6, 0], hip: [0, -.05, -.06], curl: [.6, 1.1], footL: [.12, 0, .22, 0], footR: [-.12, 0, -.2, .2] })], [.6, base({ handR: [.15, .05, .95], fR: [.1, .1, 1], tR: [.2, 1, 0], handL: [.3, -.6, -.1], spine: [.35, .5, 0], hip: [0, -.09, .12], curl: [.5, .3], footL: [.12, 0, .28, 0], footR: [-.12, 0, -.26, .5] })], [1, base({})]], 18),
  Dash: once(.36, [[0, base({ spine: [.3, 0, 0], hip: [0, -.12, 0] })], [.3, base({ spine: [.75, .25, 0], hip: [0, -.36, .12], hipR: [.25, 0, 0], head: [-.5, 0, 0], handR: [-.3, -.5, -.6], handL: [.35, -.45, -.55], fR: [-.2, -.5, -1], fL: [.2, -.5, -1], footL: [.12, .02, .46, -.1], footR: [-.13, .08, -.5, .8], curl: [1, 1] })], [.7, base({ spine: [.6, -.1, 0], hip: [0, -.3, .06], hipR: [.2, 0, 0], head: [-.4, 0, 0], handR: [-.3, -.6, -.3], handL: [.3, -.6, -.3], footL: [.12, 0, .3, 0], footR: [-.13, .03, -.36, .6], curl: [1, 1] })], [1, base({})]], 14),
  Chop: once(.8, [[0, base({}, 'melee')], [.38, base({ handR: [-.15, .5, -.05], handL: [.25, .5, .15], poleR: [-1, 0, .2], poleL: [1, 0, .2], ...SW, fL: [-.2, 1, .2], tL: [.1, .4, -1], spine: [-.25, -.2, 0], hip: [0, 0, -.04], curl: [1.25, 1.25] })], [.6, base({ handR: [.15, -.55, .78], handL: [-.05, -.45, .8], fR: [.1, -.8, .7], tR: [.1, .3, 1], fL: [-.1, -.8, .7], tL: [-.1, .3, 1], spine: [.55, .1, 0], hip: [0, -.12, .05], curl: [1.25, 1.25] })], [.75, base({ handR: [.15, -.6, .72], handL: [-.05, -.5, .74], fR: [.1, -.8, .7], tR: [.1, .3, 1], fL: [-.1, -.8, .7], tL: [-.1, .3, 1], spine: [.55, .1, 0], hip: [0, -.12, .05], curl: [1.25, 1.25] })], [1, base({}, 'melee')]], 22),
  Gather: once(1., [[0, base({})], [.3, base({ spine: [.75, .1, 0], hip: [0, -.42, -.05], hipR: [.35, 0, 0], head: [-.3, 0, 0], handR: [.1, -.75, .55], handL: [-.05, -.75, .5], fR: [0, -.9, .5], fL: [0, -.9, .5], footL: [.13, 0, .16, 0], footR: [-.13, 0, -.16, .5] })], [.6, base({ spine: [.8, -.1, 0], hip: [0, -.44, -.05], hipR: [.35, 0, 0], head: [-.3, 0, 0], handR: [.0, -.7, .7], handL: [-.1, -.7, .45], fR: [0, -.8, .7], fL: [0, -.9, .5], footL: [.13, 0, .16, 0], footR: [-.13, 0, -.16, .5] })], [1, base({})]], 18),
  Build: once(.7, [[0, base({ spine: [.3, 0, 0], hip: [0, -.1, 0], handR: [.0, -.3, .6], handL: [-.05, -.5, .7] }, 'melee')], [.4, base({ spine: [.2, -.2, 0], hip: [0, -.1, 0], handR: [-.2, .15, .25], ...SW, handL: [-.05, -.5, .7], curl: [.7, 1.25] })], [.65, base({ spine: [.4, .1, 0], hip: [0, -.12, 0], handR: [.0, -.45, .75], fR: [0, -.4, 1], tR: [0, .6, .8], handL: [-.05, -.5, .7], curl: [.7, 1.25] })], [1, base({ spine: [.3, 0, 0], hip: [0, -.1, 0], handR: [.0, -.3, .6], handL: [-.05, -.5, .7] }, 'melee')]], 16),
  Eat: once(1.5, [[0, base({})], [.2, base({ handR: [.28, -.02, .42], poleR: [-1, -.6, 0], fR: [.7, .6, -.2], tR: [.3, .5, 1], head: [.1, 0, 0], curl: [.4, .9] })], [.35, base({ handR: [.28, .04, .38], poleR: [-1, -.6, 0], fR: [.7, .6, -.2], tR: [.3, .5, 1], head: [-.12, 0, 0], curl: [.4, .9] })], [.5, base({ handR: [.28, -.05, .42], poleR: [-1, -.6, 0], fR: [.7, .6, -.2], tR: [.3, .5, 1], head: [.08, 0, 0], curl: [.4, .9] })], [.65, base({ handR: [.28, .04, .38], poleR: [-1, -.6, 0], fR: [.7, .6, -.2], tR: [.3, .5, 1], head: [-.12, 0, 0], curl: [.4, .9] })], [.8, base({ handR: [.28, -.05, .42], poleR: [-1, -.6, 0], fR: [.7, .6, -.2], tR: [.3, .5, 1], head: [.05, 0, 0], curl: [.4, .9] })], [1, base({})]], 26),
  Shoot_pistol: once(.34, [[0, base({ handR: [.24, -.02, .9], handL: [-.32, -.05, .86], fR: [.06, 0, 1], tR: [0, 1, 0], fL: [-.3, .1, 1], tL: [.1, 1, 0], spine: [.05, 0, 0], hip: [0, -.04, 0], curl: [1.1, 1.1] })], [.2, base({ handR: [.24, .1, .8], handL: [-.32, .07, .76], fR: [.06, .35, 1], tR: [0, 1, -.35], fL: [-.3, .3, 1], tL: [.1, 1, -.3], spine: [-.05, 0, 0], hip: [0, -.04, -.02], curl: [1.1, 1.1] })], [1, base({ handR: [.24, -.02, .9], handL: [-.32, -.05, .86], fR: [.06, 0, 1], tR: [0, 1, 0], fL: [-.3, .1, 1], tL: [.1, 1, 0], spine: [.05, 0, 0], hip: [0, -.04, 0], curl: [1.1, 1.1] })]], 10),
  Shoot_long: once(.42, [[0, base({ handR: [.2, -.1, .42], handL: [-.1, -.08, .86], poleR: [-1, -.5, -.2], poleL: [.5, -1, 0], fR: [.12, 0, 1], tR: [0, 1, 0], fL: [-.5, .6, .6], tL: [.1, .1, 1], spine: [.05, -.35, 0], head: [.05, .3, 0], hip: [0, -.05, 0], curl: [1, 1.15] })], [.18, base({ handR: [.2, -.06, .32], handL: [-.1, .02, .76], poleR: [-1, -.5, -.2], poleL: [.5, -1, 0], fR: [.12, .12, 1], tR: [0, 1, -.12], fL: [-.5, .6, .6], tL: [.1, .1, 1], spine: [-.08, -.4, 0], head: [.05, .3, 0], hip: [0, -.05, -.04], curl: [1, 1.15] })], [1, base({ handR: [.2, -.1, .42], handL: [-.1, -.08, .86], poleR: [-1, -.5, -.2], poleL: [.5, -1, 0], fR: [.12, 0, 1], tR: [0, 1, 0], fL: [-.5, .6, .6], tL: [.1, .1, 1], spine: [.05, -.35, 0], head: [.05, .3, 0], hip: [0, -.05, 0], curl: [1, 1.15] })]], 10),
  Sit: loop(3, t => base({ hip: [0, -.42, -.05], hipR: [-.15, 0, 0], spine: [.1, 0, 0], handR: [.05, -.35, .72], handL: [-.05, -.35, .72], fR: [.2, .2, 1], tR: [.3, 1, 0], fL: [-.2, .2, 1], tL: [-.3, 1, 0], curl: [1, 1], footL: [.12, .22, .52, -.3], footR: [-.12, .22, .52, -.3], head: [0, .05 * sin(t * 6.28), 0] }), 6),
  Work: loop(1.6, t => base({ spine: [.35 + .06 * sin(t * 12.56), .1 * sin(t * 6.28), 0], hip: [0, -.1, 0], head: [.1, 0, 0], handR: [.05, -.45 + .08 * sin(t * 12.56), .62 + .1 * cos(t * 12.56)], handL: [-.05, -.45 - .08 * sin(t * 12.56), .62], fR: [0, -.3, 1], fL: [0, -.3, 1] }), 14),
  Talk: once(2.2, [[0, base({})], [.18, base({ handR: [.02, -.42, .55], handL: [.06, -.8, .25], fR: [.4, .2, 1], tR: [.3, 1, 0], head: [.05, .12, .04], curl: [.4, .5] })], [.4, base({ handR: [-.2, -.35, .62], handL: [.12, -.5, .5], fR: [.1, .3, 1], tR: [.6, 1, 0], fL: [-.3, .2, 1], tL: [-.4, 1, 0], head: [-.06, -.1, 0], spine: [.06, .08, 0], curl: [.3, .3] })], [.65, base({ handR: [.05, -.45, .5], handL: [-.02, -.42, .55], fR: [.4, 0, 1], fL: [-.4, .1, 1], tR: [.3, 1, 0], tL: [-.3, 1, 0], head: [.08, .06, -.05], curl: [.5, .4] })], [1, base({})]], 26),
  Wave: once(1.7, [[0, base({})], ...[.2, .35, .5, .65, .8].map((t, i) => [t, base({ handR: [i % 2 ? -.02 : -.34, .62, .22], poleR: [-1, -.3, 0], fR: [i % 2 ? .3 : -.4, 1, .1], tR: [.2, 0, 1], head: [-.08, 0, .06], curl: [.45, .1] })]), [1, base({})]], 24),
  Cheer: once(1.4, [[0, base({})], ...[.25, .5, .75].map((t, i) => [t, base({ handR: [-.2, .8 - i % 2 * .3, .1], handL: [.2, .8 - i % 2 * .3, .1], poleR: [-1, 0, 0], poleL: [1, 0, 0], fR: [0, 1, .1], fL: [0, 1, .1], head: [-.2, 0, 0], hip: [0, i % 2 ? -.08 : .03, 0], curl: [1.2, 1.2] })]), [1, base({})]], 20),
  Guard: loop(5, t => { const s = sin(t * 6.283); return base({ spine: [.02, .22 * s, 0], head: [0, .5 * sin(t * 6.283 + .5), 0], hip: [.01 * s, -.02, 0], footL: [.14, 0, .04, 0], footR: [-.14, 0, -.04, 0] }, 'long'); }, 14),
  Aim_wait: loop(2, t => base({ handR: [.2, -.1 + .01 * sin(t * 6.283), .42], handL: [-.1, -.08, .86], poleR: [-1, -.5, -.2], poleL: [.5, -1, 0], fR: [.12, 0, 1], tR: [0, 1, 0], fL: [-.5, .6, .6], tL: [.1, .1, 1], spine: [.05, -.35, 0], head: [.05, .3, 0], hip: [0, -.06, 0], curl: [1, 1.15], footL: [.13, 0, .16, 0], footR: [-.13, 0, -.14, 0] }), 6),
  // --- мертвецы
  ZScream: once(1.5, [[0, base({ spine: [.3, 0, .1] })], [.25, base({ spine: [.55, 0, 0], head: [.4, 0, 0], handR: [-.1, -.7, .3], handL: [.1, -.7, .3], hip: [0, -.12, 0] })], [.45, base({ spine: [-.35, 0, 0], head: [-.6, 0, 0], handR: [-.75, -.3, -.1], handL: [.75, -.3, -.1], fR: [-.5, -.3, .8], fL: [.5, -.3, .8], hip: [0, -.02, -.05], curl: [.2, .2] })], [.6, base({ spine: [-.32, .1, 0], head: [-.6, .15, 0], handR: [-.7, -.35, 0], handL: [.75, -.3, -.1], fR: [-.5, -.3, .8], fL: [.5, -.3, .8], curl: [.2, .2] })], [.8, base({ spine: [-.35, -.1, 0], head: [-.6, -.15, 0], handR: [-.75, -.3, -.1], handL: [.7, -.35, 0], fR: [-.5, -.3, .8], fL: [.5, -.3, .8], curl: [.2, .2] })], [1, base({ spine: [.3, 0, .1] })]], 26),
  ZIdle: loop(4, t => { const s = sin(t * 6.283), c = cos(t * 6.283); return base({ hip: [.02 * s, -.06, 0], hipR: [.08, .05 * s, .04 * c], spine: [.32 + .03 * c, .08 * s, .08 * s], head: [.05 + .05 * s, .25 * c, .28], handR: [-.12, -.8, .3 + .04 * s], handL: [.2, -.88, .12], fR: [0, -.8, .5], curl: [.5, .7], footL: [.13, 0, .1, 0], footR: [-.12, 0, -.12, 0] }); }, 12),
  ZWalk: loop(1.7, t => { const o = gait(t, null, { len: .5, lift: .05, sway: .045, lean: .3, bob: .02, arm: .1, duty: .64, bend: .05 }), s = sin(t * 6.283); o.footR = [-.12, o.footR[1] * .35, o.footR[2] * .8, o.footR[3] * .4]; o.spine = [.36, .14 * s, .12 + .08 * s]; o.head = [.05, -.12 * s, .22]; o.handR = [-.02, -.38 + .05 * s, .72]; o.handL = [.12, -.72 - .04 * s, .48]; o.fR = [.1, -.35, 1]; o.tR = [1, .4, 0]; o.fL = [-.1, -.8, .6]; o.tL = [-1, .2, .2]; o.curl = [.6, .35]; return o; }, 20),
  ZRun: loop(.8, t => { const o = gait(t, null, { len: 1.15, lift: .16, sway: .03, lean: .5, bob: .035, arm: .2, duty: .42, bend: .06 }), s = sin(t * 6.283); o.head = [-.3, .1 * s, .15]; o.handR = [.02, -.12 + .1 * s, .82]; o.handL = [-.02, -.16 - .1 * s, .82]; o.fR = [.1, 0, 1]; o.tR = [1, .3, 0]; o.fL = [-.1, 0, 1]; o.tL = [-1, .3, 0]; o.curl = [.5, .5]; return o; }, 16),
  ZAttack: once(.9, [[0, base({ spine: [.3, 0, .1], handR: [0, -.3, .7], handL: [0, -.4, .6], tR: [1, .3, 0], tL: [-1, .3, 0], fR: [0, 0, 1], fL: [0, 0, 1] })], [.32, base({ spine: [-.1, -.3, .1], head: [-.3, 0, .1], handR: [-.25, .35, .4], handL: [.25, .2, .45], tR: [1, 0, .3], tL: [-1, 0, .3], fR: [0, .8, .6], fL: [0, .8, .6], hip: [0, -.03, -.05] })], [.55, base({ spine: [.6, .25, 0], head: [-.3, 0, 0], handR: [.15, -.35, .85], handL: [-.1, -.3, .85], tR: [1, .3, 0], tL: [-1, .3, 0], fR: [0, -.5, 1], fL: [0, -.5, 1], hip: [0, -.1, .14], curl: [.8, .8] })], [1, base({ spine: [.3, 0, .1], handR: [0, -.3, .7], handL: [0, -.4, .6], tR: [1, .3, 0], tL: [-1, .3, 0], fR: [0, 0, 1], fL: [0, 0, 1] })]], 22),
};
CLIPS.Lie = loop(4, () => CLIPS.Death.f(1)); CLIPS.Rise = { ...once(3, [[0, base({})], [1, base({})]]), f: t => CLIPS.Death.f(1 - min(1, t * 1.05) ** 1.4) };   // лежит; медленно поднимается
for (const m of Object.keys(HOLD)) {
  CLIPS['Idle_' + m] = loop(3.6, t => { const s = sin(t * 6.283), o = base({}, m); o.hip = [.012 * sin(t * 6.283), -.015 - .004 * s, 0]; o.spine = [.04 + .018 * s, .02 * sin(t * 6.283 + 1), 0]; o.head = [-.02 * s, .06 * sin(t * 6.283), 0]; o.handR = [o.handR[0], o.handR[1] + .008 * s, o.handR[2]]; o.handL = [o.handL[0], o.handL[1] + .008 * s, o.handL[2]]; return o; }, 10);
  CLIPS['Walk_' + m] = loop(1.05, t => gait(t, m, { len: .72, lift: .09, sway: .022, lean: .06, bob: .018, arm: .2, duty: .6 }), 20);
  CLIPS['Run_' + m] = loop(.68, t => gait(t, m, { len: 1.35, lift: .3, sway: .014, lean: .22, bob: .04, arm: .45, duty: .38, bend: .05 }), 18);
}
export const STRIDE = { Walk: .72 / .6 / 1.05, Run: 1.35 / .38 / .68, ZWalk: .5 / .64 / 1.7, ZRun: 1.15 / .42 / .8 };   // м/с при скорости клипа 1

// ---------- решатель ----------
class Rig {
  constructor(bones) {
    this.b = {}; this.p0 = {}; this.q0 = {}; this.par = {}; this.order = [];
    for (const b of bones) { this.b[b.name] = b; const p = V(), q = Q(), s = V(); b.matrixWorld.decompose(p, q, s); this.p0[b.name] = p; this.q0[b.name] = q; this.par[b.name] = b.parent?.isBone ? b.parent.name : null; this.order.push(b.name); }
    this.rootInv = bones[0].parent.matrixWorld.clone().invert(); const p = this.p0; this.k = p.head.y / 1.633; this.sc = V().setFromMatrixScale(this.rootInv).x;
    this.arm = p.upperarm_r.distanceTo(p.lowerarm_r) + p.lowerarm_r.distanceTo(p.hand_r); this.hb = {};
    for (const s of 'lr') { const F = p['middle_02_' + s].clone().sub(p['hand_' + s]).normalize(), T = p['index_01_' + s].clone().sub(p['pinky_01_' + s]); T.addScaledVector(F, -T.dot(F)).normalize(); this.hb[s] = { F, T, q: this.basis(F, T) }; }
  }
  basis(F, T) { const z = F.clone().normalize(), y = T.clone().addScaledVector(z, -T.dot(z)).normalize(); return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(V().crossVectors(y, z), y, z)); }
  solve(o) {
    const { p0, k } = this, D = {}, P = {}, v = a => V(...a); let hipP = p0.pelvis.clone().add(v(o.hip).multiplyScalar(k)); D.pelvis = eul(o.hipR); P.pelvis = hipP;
    const fk = (b, q) => { const a = this.par[b]; P[b] = p0[b].clone().sub(p0[a]).applyQuaternion(D[a]).add(P[a]); D[b] = q ? D[a].clone().multiply(q) : D[a].clone(); };
    const sp = eul(o.spine.map(x => x / 3)); fk('spine_01', sp); fk('spine_02', sp); fk('spine_03', sp); fk('neck_01', eul(o.head.map(x => x * .4))); fk('head', eul(o.head.map(x => x * .6)));
    const chest = D.spine_03, two = (a, b, c, S, H, pole, Dp) => {
      const l1 = p0[a].distanceTo(p0[b]), l2 = p0[b].distanceTo(p0[c]), d = H.clone().sub(S); let L = d.length(); const M = (l1 + l2) * .998; if (L > M) { d.multiplyScalar(M / L); H = S.clone().add(d); L = M; } const u = d.normalize(), x = (l1 * l1 - l2 * l2 + L * L) / (2 * L), h = Math.sqrt(max(0, l1 * l1 - x * x)), n = pole.clone().addScaledVector(u, -pole.dot(u)).normalize(), E = S.clone().addScaledVector(u, x).addScaledVector(n, h);
      const r1 = p0[b].clone().sub(p0[a]).applyQuaternion(Dp); D[a] = arc(r1, E.clone().sub(S)).multiply(Dp); const r2 = p0[c].clone().sub(p0[b]).applyQuaternion(D[a]); D[b] = arc(r2, H.clone().sub(E)).multiply(D[a]); P[a] = S; P[b] = E; P[c] = H; };
    for (const s of 'lr') {
      const S = s.toUpperCase(), sg = s === 'l' ? 1 : -1; fk('clavicle_' + s); const ua = 'upperarm_' + s; fk(ua); const H = v(o['hand' + S]).multiplyScalar(this.arm).applyQuaternion(chest).add(P[ua]); two(ua, 'lowerarm_' + s, 'hand_' + s, P[ua], H, v(o['pole' + S]).applyQuaternion(chest), chest);
      const hb = this.hb[s]; D['hand_' + s] = chest.clone().multiply(this.basis(v(o['f' + S]), v(o['t' + S]))).multiply(hb.q.clone().invert());
      const c = o.curl[s === 'l' ? 0 : 1], ax = hb.T.clone().multiplyScalar(-sg); for (const f of ['index', 'middle', 'ring', 'pinky']) for (let i = 1; i < 4; i++) { const n = `${f}_0${i}_${s}`, a = this.par[n]; D[n] = D[a].clone().multiply(new THREE.Quaternion().setFromAxisAngle(ax, c * (i === 1 ? .8 : 1.05))); }
      const th = this.p0['thumb_03_' + s].clone().sub(this.p0['thumb_01_' + s]).normalize(), ta = V().crossVectors(th, hb.F).normalize(); for (let i = 1; i < 4; i++) { const n = `thumb_0${i}_${s}`; D[n] = D[this.par[n]].clone().multiply(new THREE.Quaternion().setFromAxisAngle(ta, c * .28)); }
      const t = 'thigh_' + s; fk(t); const f = o['foot' + S], A = V(f[0] * k, p0['foot_' + s].y + f[1] * k + max(0, sin(f[3])) * .12 * k, f[2] * k + p0['foot_' + s].z); two(t, 'calf_' + s, 'foot_' + s, P[t], A, V(sg * .22, 0, 1).applyQuaternion(D.pelvis), D.pelvis); D['foot_' + s] = eul([f[3], sg * .12, 0]); D['ball_' + s] = eul([min(0, -f[3] * .7) * (f[1] < .02 ? 1 : 0) + f[3], sg * .12, 0]);
    }
    const out = {}; for (const b of this.order) { const a = this.par[b]; if (b === 'Root') continue; const Da = a && a !== 'Root' ? D[a] : Q(), Db = D[b] || (D[b] = Da.clone()); out[b] = this.q0[a || b].clone().invert().multiply(Da.clone().invert()).multiply(Db).multiply(this.q0[b]); }
    const rp = this.b.Root.matrixWorld.clone().invert(); out.pos = hipP.clone().applyMatrix4(rp); return out;
  }
  clip(name) {
    const c = CLIPS[name], N = c.n, times = [], qs = {}, ps = []; for (let i = 0; i <= N; i++) { const t = i / N, o = this.solve(c.f(c.loop && i === N ? 0 : t)); times.push(t * c.dur); ps.push(...o.pos.toArray()); for (const b in o) if (b !== 'pos') (qs[b] ||= []).push(...o[b].toArray()); }
    const lo = [new THREE.VectorKeyframeTrack('pelvis.position', times, ps)], up = []; for (const b in qs) { const a = qs[b], st = a.every((x, i) => i < 4 || abs(x - a[i % 4]) < 1e-4), tr = new THREE.QuaternionKeyframeTrack(b + '.quaternion', st ? [0] : times, st ? a.slice(0, 4) : a); (/pelvis|thigh|calf|foot|ball/.test(b) ? lo : up).push(tr); }
    return { lo: new THREE.AnimationClip(name + '_lo', c.dur, lo), up: new THREE.AnimationClip(name + '_up', c.dur, up), loop: c.loop, hold: c.hold, dur: c.dur };
  }
}

const MODELS = {}, loader = new GLTFLoader();
export async function loadModel(name) {
  const g = await loader.parseAsync(await grab(`models/${name}.glb.gz`), ''); g.scene.updateMatrixWorld(true); const M = MODELS[name] = { parts: {}, clips: {} };
  g.scene.traverse(o => { if (o.isSkinnedMesh) { M.parts[o.material.name] = o; M.skel ||= o.skeleton; M.map ||= o.material.map; M.nrm ||= o.material.normalMap; } });
  M.rootBone = M.skel.bones.find(b => !b.parent?.isBone); const bones = []; M.rootBone.traverse(b => b.isBone && bones.push(b)); M.rig = new Rig(bones); M.arma = M.rootBone.parent; const p = M.rig.p0; M.h = p.head.y * 1.09;
  const m4 = new THREE.Matrix4(), hr = M.rig.hb.r, N = V().crossVectors(hr.T, hr.F); m4.compose(p.hand_r.clone().addScaledVector(hr.F, .082 * M.rig.k).addScaledVector(N, .03), hr.q, V(1, 1, 1)); M.grip = M.rig.b.hand_r.matrixWorld.clone().invert().multiply(m4);
  m4.compose(V(0, p.spine_03.y + .16 * M.rig.k, p.spine_03.z - .17), Q(), V(1, 1, 1)); M.back = M.rig.b.spine_03.matrixWorld.clone().invert().multiply(m4);
  const at = (b, x, y, z, s) => M.rig.b[b].matrixWorld.clone().invert().multiply(m4.compose(V(x, y, z), Q(), V(s, s, s))); M.wear = { head: at('head', 0, p.head.y + .075 * M.rig.k, p.head.z + .025, M.rig.k * 1.02), spine_03: at('spine_03', 0, p.spine_03.y + .05 * M.rig.k, p.spine_03.z + .02, M.rig.k) }; return M;
}
const matCache = {};
function skinMat(name, M) { return matCache[name] ||= new THREE.MeshStandardMaterial({ map: M.map, normalMap: M.nrm, vertexColors: true, roughness: .82, metalness: 0 }); }

/** Одна сетка из частей модели. look: {имяЧасти: цвет}, части с false пропускаются. */
function body(name, look) {
  const M = MODELS[name], G = []; for (const [n, o] of Object.entries(M.parts)) {
    const c0 = look[n] ?? (n.startsWith('hair') ? (look.hair === n ? look.hairColor : false) : '#ffffff'); if (c0 === false) continue; const s = o.geometry, g = new THREE.BufferGeometry(); for (const a of ['position', 'normal', 'uv', 'skinIndex', 'skinWeight']) g.setAttribute(a, s.attributes[a]); g.setIndex(s.index); const c = new THREE.Color(c0), k = c0.boost || 1, A = new Float32Array(s.attributes.position.count * 3); for (let i = 0; i < A.length; i += 3) { A[i] = c.r * k; A[i + 1] = c.g * k; A[i + 2] = c.b * k; } g.setAttribute('color', new THREE.BufferAttribute(A, 3)); G.push(g);
  }
  return mergeGeometries(G);
}
const geoCache = {};
export class Actor {
  /** model — имя модели, look — цвета частей и причёска */
  constructor(model, look = {}, key) {
    this.M = MODELS[model]; this.model = model; const M = this.M; this.obj = new THREE.Group(); const arma = this.arma = M.arma.clone(false); arma.add(M.rootBone.clone(true)); M.arma.updateWorldMatrix(true, false); M.arma.matrixWorld.decompose(arma.position, arma.quaternion, arma.scale); this.obj.add(arma);
    this.b = {}; arma.traverse(b => { if (b.isBone) this.b[b.name] = b; }); this.skel = new THREE.Skeleton(M.skel.bones.map(b => this.b[b.name]), M.skel.boneInverses); const g = key ? geoCache[model + key] ||= body(model, look) : body(model, look);
    this.mesh = new THREE.SkinnedMesh(g, skinMat(model, M)); this.mesh.castShadow = this.mesh.receiveShadow = true; this.mesh.frustumCulled = false; this.obj.add(this.mesh); this.mesh.bind(this.skel, new THREE.Matrix4()); this.mix = new THREE.AnimationMixer(arma); this.act = {}; this.cur = { lo: null, up: null }; this.lock = 0;
    this.hand = new THREE.Group(); this.hand.matrixAutoUpdate = false; this.hand.matrix.copy(M.grip); this.b.hand_r.add(this.hand); this.bk = new THREE.Group(); this.bk.matrixAutoUpdate = false; this.bk.matrix.copy(M.back); this.b.spine_03.add(this.bk); this.mode = 'none';
  }
  setLook(look) { this.mesh.geometry.dispose(); this.mesh.geometry = body(this.model, look); }
  action(name, part) { const k = name + part; if (this.act[k]) return this.act[k]; const c = this.M.clips[name] ||= this.M.rig.clip(name), a = this.mix.clipAction(c[part]); a.setLoop(c.loop ? THREE.LoopRepeat : THREE.LoopOnce); a.clampWhenFinished = true; a.userDur = c.dur; return this.act[k] = a; }
  _set(part, name, fade, speed) { const a = this.action(name, part), c = this.cur[part]; a.timeScale = speed; if (c === a) return a; a.reset(); a.timeScale = speed; a.play(); if (c) a.crossFadeFrom(c, fade, false); this.cur[part] = a; return a; }
  /** Движение: фоновая анимация ног и рук */
  move(name, speed = 1, fade = .18) { if (this.dead) return; const full = CLIPS[name + '_' + this.mode] ? name + '_' + this.mode : name; if (this.lock <= 0) { this._set('up', full, fade, speed); this._set('lo', full, fade, speed); } else if (!this.fullLock) this._set('lo', full, fade, speed); }
  /** Разовое действие. full — и ноги тоже */
  do(name, { speed = 1, full = false, fade = .08 } = {}) { if (this.dead) return 0; const c = CLIPS[name]; for (const p of full ? ['up', 'lo'] : ['up']) { const a = this._set(p, name, fade, speed); a.time = 0; a.paused = false; a.enabled = true; } this.lock = c.dur / speed; this.fullLock = full; if (c.hold) this.dead = true; return this.lock; }
  update(dt) { this.lock = max(0, this.lock - dt); this.mix.update(dt); }
  hold(id) { this.hand.clear(); if (id) this.hand.add(part('w_' + id, mat('held'))); }
  backpack(on) { this.bk.clear(); if (on) this.bk.add(part('w_backpack', mat('held'))); }
  /** Примета: шлем, каска, баллоны — z_<имя> на голове или груди */
  wear(id) { const bone = /vest|tank/.test(id) ? 'spine_03' : 'head', m = part('z_' + id, mat('held')); m.matrixAutoUpdate = false; m.matrix.copy(this.M.wear[bone]); this.b[bone].add(m); return m; }
  dispose() { this.obj.removeFromParent(); this.skel.dispose(); this.mix.stopAllAction(); }
}
export const clipDur = n => CLIPS[n].dur;
