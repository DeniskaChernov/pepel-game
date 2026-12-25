// Бой в движении: перекат и отскоки, прыжок и перелезание, укрытия, выпады мертвецов, отдача от ударов, след оружия.
import * as THREE from 'three';
import * as W from './world.js';

const { sin, cos, PI, max, min, abs, hypot, atan2, random } = Math, wrap = a => atan2(sin(a), cos(a)), dist = (a, b) => hypot(a.x - b.x, a.z - b.z); let X;
/** ctx: hero, foes, men, scene, floorY, puff, float, snd, hurt, chips, view, now — часы игры */
export function init(ctx) { X = ctx; }

// ---------- темп: короткое замедление на сильном ударе и точном уклонении ----------
const pace = { k: 1, t: 0 }; export const slow = (k, t) => { if (t > pace.t) { pace.k = k; pace.t = t; } };
/** Кадр в секундах → игровое время; возвращается к обычному ходу плавно */
export const tempo = dt => { if (pace.t <= 0) return dt; pace.t -= dt; const q = min(1, max(0, pace.t) / .08); return dt * (1 - (1 - pace.k) * q); };

// ---------- препятствие впереди ----------
const tall = c => c.h ?? (c.wall === 1 ? 1.15 : 9), LOW = 1.75;
/** Низкое препятствие по ходу: {x, z — куда приземлиться, h — высота, d — до него}. Высокая стена или нет места за ней — null */
export function ahead(x, z, a, L = 3.9) {
  let d0 = 0, h = 0; const s = sin(a), k = cos(a), b = W.buildingAt(x, z); for (let d = .3; d < L; d += .15) {
    const px = x + s * d, pz = z + k * d; let hit = 0, wall = 0; W.around(px, pz, .28, c => { if (c.gate) return; const q = tall(c); if (q > LOW) wall = 1; else if (q > .3) { hit = 1; h = max(h, q); } });
    if (wall || W.cast(x, z, px, pz) < 1) return null; if (hit) { if (!d0) { d0 = d; if (d > 1.25) return null; } } else if (!d0 && d > 1.25) return null; else if (d0) return W.buildingAt(px, pz) === b && !W.inLake(px, pz) ? { x: px + s * .12, z: pz + k * .12, h, d: d0 } : null;
  } return null;
}
const dust = (n = 7) => { const h = X.hero, y = X.floorY(h.x, h.z); for (let i = 0; i < n; i++) X.puff(h.x, y + .12, h.z, { life: .55, size: .26, grow: .8, vy: .5, spread: 1.7, a: .26, col: [.6, .55, .46] }); };

// ---------- прыжок ----------
const lift = (h, clip, T) => { h.A.do(clip, { full: true, speed: X.dur(clip) / T, fade: .06 }); h.busy = T; h.noise = max(h.noise, 6); X.snd('dash'); };
export function vault(o) { const h = X.hero, L = hypot(o.x - h.x, o.z - h.z), T = .4 + L * .07; h.a = atan2(o.x - h.x, o.z - h.z); h.kx = h.kz = 0; h.hop = { k: 'vault', t: 0, T, x0: h.x, z0: h.z, x: o.x, z: o.z, h: o.h * .62 + .22 }; h.inv = max(h.inv || 0, T * .7); lift(h, 'Vault', T); return true; }
/** a — куда, v — скорость разбега */
export function jump(a, v) { const h = X.hero, o = ahead(h.x, h.z, a); if (o) return vault(o); if (v) h.a = a; h.hop = { k: 'jump', t: 0, T: .64, vx: sin(a) * v, vz: cos(a) * v, h: .95 }; lift(h, 'Jump', .64); dust(4); return true; }
export const air = () => X.hero.hop?.k === 'jump' && X.hero.hop.t < .72;
/** Полёт героя. down — что сделать при приземлении после удара в прыжке */
export function step(dt, down) {
  const h = X.hero, q = h.hop; h.rip = max(0, (h.rip || 0) - dt); arcs(dt); if (!q) return; if (h.car || h.ride) { h.hop = null; h.hy = 0; return; }
  q.t = min(1, q.t + dt / q.T); h.hy = 4 * q.t * (1 - q.t) * q.h; if (q.k === 'vault') { h.x = q.x0 + (q.x - q.x0) * q.t; h.z = q.z0 + (q.z - q.z0) * q.t; } else { h.x += q.vx * dt; h.z += q.vz * dt; W.collide(h, h.r, 'me'); }
  if (q.t >= 1) { h.hop = null; h.hy = 0; h.cx = undefined; W.collide(h, h.r, 'me'); dust(5); X.snd('step'); if (q.slam) down(); }
}

// ---------- уклонение ----------
/** Замах, который вот-вот дойдёт: e.sw — когда начат */
const threat = () => X.foes.some(e => X.now() - (e.sw ?? -9) < .5 && dist(e, X.hero) < 3.2);
/** a — куда ведёт стик или null. Рядом враг: вбок и назад — лицом к нему, вперёд — перекат мимо */
export function dodge(a) {
  const h = X.hero; if (a !== null) { const o = ahead(h.x, h.z, a); if (o && o.d < 1.1) return vault(o); }
  let T = null, d0 = 6.5; for (const e of X.targets()) { const d = dist(e, h); if (d < d0) { d0 = d; T = e; } } let clip = 'Roll', v = 13; if (T) { const f = atan2(T.x - h.x, T.z - h.z); a ??= f + PI; const r = wrap(a - f); if (abs(r) > 2.3) { clip = 'HopBack'; v = 11.5; } else if (abs(r) > .75) { clip = r > 0 ? 'SideL' : 'SideR'; v = 12.5; } if (clip !== 'Roll') { h.a = f; h.face = .55; } else h.a = a; } else h.a = a ??= h.a;
  if (threat()) { slow(.3, .42); h.rip = 2; X.S().h.st = min(100, X.S().h.st + 14); X.float(h.x, X.floorY(h.x, h.z) + 2.2, h.z, X.pick(['Хрен тебе!', 'Мимо!', 'Увернулся!', 'Почти, урод!']), '#8fe0ff', 1); }
  h.kx = sin(a) * v; h.kz = cos(a) * v; h.inv = .36; h.busy = 0; h.A.do(clip, { full: true, fade: .06 }); X.snd('dash'); dust(); return clip;
}

// ---------- укрытия ----------
/** Преграда вплотную к t со стороны from: высота или 0 */
export function shield(t, from) { const a = atan2(from.x - t.x, from.z - t.z), D = dist(t, from); let h = 0; for (const d of [.5, .85, 1.2]) if (d < D - .5) W.around(t.x + sin(a) * d, t.z + cos(a) * d, .1, c => { if (!c.gate) h = max(h, min(tall(c), 3)); }); return h >= .55 ? h : 0; }
/** Пуля по цели t: сидящего прикрывает хорошо, просто стоящего у преграды — хуже. 0 — попало в преграду */
export function bullet(t, from, d) { if (!from || !shield(t, from)) return d; if (random() < (t.cov ? .72 : .35)) { const a = atan2(from.x - t.x, from.z - t.z); X.chips(t.x + sin(a) * .7, X.floorY(t.x, t.z) + .9, t.z + cos(a) * .7, [.55, .5, .42]); X.snd('chop', .35); return 0; } return t.cov ? d * .7 : d; }
let covT = 0; const TIP = { t: 0 };
/** Герой у преграды, рядом стрелок: сам пригибается или прижимается спиной. Возвращает имя позы */
export function cover(dt, still) {
  const h = X.hero; if (!still || h.hop || h.busy > 0) { h.cov = null; covT = 0; return null; } if ((covT -= dt) > 0) return h.cov; covT = .16; let T = null, d0 = 24; for (const m of X.men) if (m.gun && X.hostile(m)) { const d = dist(m, h); if (d < d0) { d0 = d; T = m; } } h.cov = null; if (!T) return null;
  const a = atan2(T.x - h.x, T.z - h.z), s = shield(h, T) || (W.cast(h.x, h.z, h.x + sin(a) * 1.15, h.z + cos(a) * 1.15, 1) < 1 ? 3 : 0); if (!s) return null; h.cov = s > 1.9 ? 'Cover_high' : 'Cover_low'; if (!(h.face > 0)) h.a += wrap(a + (s > 1.9 ? PI : 0) - h.a) * .5; if (!TIP.t) { TIP.t = 1; X.msg('Ты в укрытии: пули чаще бьют в преграду, а твой выстрел точнее', 'good'); } return h.cov;
}

// ---------- мертвецы: выпад, оглушение, отдача ----------
export function stagger(e, t = .8) { if (e.boss || e.beast || e.crawl || e.hp <= 0 || e.hop) return; e.cd = max(e.cd || 0, t); e.sw = -9; if (e.man) return void e.A.do('Hit'); e.lg = null; e.hy = 0; e.stag = t; e.A.do('Stagger', { full: true, speed: .85 / t }); }
export const push = (e, a, d) => { e.kx = (e.kx || 0) + sin(a) * d * 9; e.kz = (e.kz || 0) + cos(a) * d * 9; };
/** Отдача: тот же путь, что раньше одним скачком, но за четверть секунды */
export function knock(e, dt) { if (!e.kx && !e.kz) return; const k = Math.exp(-dt * 9), q = (1 - k) / 9; e.x += e.kx * q; e.z += e.kz * q; e.kx *= k; e.kz *= k; if (hypot(e.kx, e.kz) < .12) e.kx = e.kz = 0; W.collide(e, e.r || .3); }
/** true — мертвец занят: оглушён или летит на героя */
export function foe(e, dt, d) {
  if (e.stag > 0) { e.stag -= dt; return true; } const h = X.hero, q = e.lg; if (!q) { if (e.crawl || e.type === 'zombie_b' || e.boss || e.V || !(e.seen > 0) || h.car || h.ride || h.hop || e.cd > 0 || d < 2 || d > 3.7 || e.A.lock > 0 || random() > dt * .9 || !W.clear(e.x, e.z, h.x, h.z, 1)) return false; e.lg = { t: 0 }; e.a = atan2(h.x - e.x, h.z - e.z); e.cd = 2.2; e.A.do('ZLunge', { full: true }); if (d < 25) X.snd('groan', .6); return true; }
  const t = q.t; q.t += dt; if (t < .36) { e.a += wrap(atan2(h.x - e.x, h.z - e.z) - e.a) * min(1, dt * 5); if (q.t >= .3 && !q.go) { q.go = 1; e.sw = X.now(); } }
  else if (t < .7) { e.x += sin(e.a) * 9 * dt; e.z += cos(e.a) * 9 * dt; e.hy = sin((t - .36) / .34 * PI) * .32; if (W.collide(e, e.r)) q.hit ||= 0; if (!q.hit && dist(e, h) < .95 && !(h.hy > .45)) { q.hit = 1; if (!(h.inv > 0)) { X.hurt(e.k.dmg * 1.1); h.kx = sin(e.a) * 5; h.kz = cos(e.a) * 5; } } }
  else { e.hy = 0; if (t > .95) { e.lg = null; if (!q.hit) stagger(e, .7); } } return true;
}
/** Стрелок уходит перекатом, когда в него целятся. true — ушёл, пуля мимо */
export function duck(m) { if (!m.man || !m.gun || m.sur || (m.rc || 0) > X.now() || random() > .3) return false; m.rc = X.now() + 3.5 + random() * 3; const a = atan2(X.hero.x - m.x, X.hero.z - m.z) + (random() < .5 ? 1 : -1) * PI / 2, L = 2; if (W.cast(m.x, m.z, m.x + sin(a) * L, m.z + cos(a) * L, 1) < 1) return false; m.a = a; push(m, a, L); m.cd = max(m.cd, .5); m.A.do('Roll', { full: true }); return true; }

// ---------- след оружия ----------
const pool = []; function mk() {
  const N = 20, P = [], I = []; for (let i = 0; i <= N; i++) { P.push(i / N, 0, 0, i / N, 1, 0); if (i < N) { const k = i * 2; I.push(k, k + 1, k + 2, k + 1, k + 3, k + 2); } } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { t: { value: 0 }, c: { value: new THREE.Color() }, w: { value: 1 }, r: { value: 1 }, k: { value: 0 }, d: { value: 1 } },
    vertexShader: 'uniform float w, r, k, d; varying vec2 q; void main() { q = position.xy; float a = mix(-w, w, position.x) * d, R = r * mix(.5, 1., position.y); gl_Position = projectionMatrix * modelViewMatrix * vec4(sin(a) * R, k * sin(a) * R + (1. - abs(k)) * 0., cos(a) * R, 1.); }',
    fragmentShader: 'uniform float t; uniform vec3 c; varying vec2 q; void main() { float p = t * 1.5, a = smoothstep(p - .7, p, q.x) * step(q.x, p) * q.y * q.y * smoothstep(1., .92, q.y) * (1. - smoothstep(.55, 1., t)); gl_FragColor = vec4(c * a * .8, 1.); }' })); m.frustumCulled = false; m.visible = false; m.renderOrder = 7; X.scene.add(m); pool.push(m); return m;
}
/** Дуга перед героем: r — длина, w — полуугол, tilt — наклон, dir — куда машет */
export function swipe(r, w, tilt, dir, col = '#ffe9c8') { const m = pool.find(q => !q.visible) || (pool.length < 3 ? mk() : pool[0]), u = m.material.uniforms; u.t.value = 0; u.c.value.set(col); u.w.value = w; u.r.value = r; u.k.value = tilt; u.d.value = dir; m.visible = true; m.userData.y = 1.15; arcs(0); }
function arcs(dt) { for (const m of pool) if (m.visible) { const h = X.hero; m.position.set(h.x, X.floorY(h.x, h.z) + m.userData.y + (h.hy || 0), h.z); m.rotation.y = h.a; if ((m.material.uniforms.t.value += dt / .24) >= 1) m.visible = false; } }
