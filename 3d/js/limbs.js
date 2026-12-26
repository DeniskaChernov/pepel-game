// Расчленение: отрубленная рука, нога или голова вырезается из сетки самого мертвеца, поэтому лицо, одежда и шапка у куска те же. Без ноги мертвец ползёт, без руки бьёт слабее.
import * as THREE from 'three';
import { KIT, part, mat, depthOf, LITE } from './gfx.js';
import * as D from './data.js';
import * as W from './world.js';
import * as ui from './ui.js';
import * as Gore from './gore.js';

const { sin, cos, min, max, random, hypot, abs } = Math, MAX = LITE ? 4 : 14, V = (...a) => new THREE.Vector3(...a), UP = V(0, 1, 0), bits = [], jets = [], _q = new THREE.Quaternion(), _v = V(), _u = V(), _m = new THREE.Matrix4(); let X, told = 0, room = 4, film = 0;
export function init(ctx) { X = ctx; }
/** Где режем: кость куска, кость обрубка, дальний конец, толщина среза */
const CUT = { head: ['head', 'neck_01', null, 1.05], arm_l: ['lowerarm_l', 'upperarm_l', 'hand_l', .8], arm_r: ['lowerarm_r', 'upperarm_r', 'hand_r', .8], leg_l: ['calf_l', 'thigh_l', 'foot_l', 1.1], leg_r: ['calf_r', 'thigh_r', 'foot_r', 1.1] };
export const EDGE = /^(axe|machete|fireaxe|katana|cleaver|sabre|shovel|scythe)$/, HEAVY = /^(sledge|nailbat|club|crowbar|pipe|bat|wrench|flail)$/, pick = L => L[random() * L.length | 0];

/** Треугольники, которые держит кость name и всё, что ниже неё. Центр куска переносится в ноль */
function slice(A, name, posed) {
  const g = A.mesh.geometry, B = A.M.skel.bones, own = new Set(); B.find(b => b.name === name).traverse(b => b.isBone && own.add(B.indexOf(b))); const si = g.attributes.skinIndex, sw = g.attributes.skinWeight, n = si.count, on = new Uint8Array(n);
  for (let i = 0; i < n; i++) { let w = 0; for (let k = 0; k < 4; k++) if (own.has(si.getComponent(i, k))) w += sw.getComponent(i, k); on[i] = w > .5; }
  const map = new Int32Array(n).fill(-1), src = [], idx = [], I = g.index; for (let i = 0; i < I.count; i += 3) { const t = [I.getX(i), I.getX(i + 1), I.getX(i + 2)]; if (t.every(v => on[v])) for (const v of t) { if (map[v] < 0) { map[v] = src.length; src.push(v); } idx.push(map[v]); } } if (!src.length) return null;
  const o = new THREE.BufferGeometry(); for (const k in g.attributes) { const a = g.attributes[k], s = a.itemSize, F = new Float32Array(src.length * s); if (k === 'skinIndex' || k === 'skinWeight') { if (k === 'skinWeight') for (let i = 0; i < src.length; i++) F[i * s] = 1; o.setAttribute(k, k === 'skinIndex' ? new THREE.BufferAttribute(new Uint16Array(F.length), s) : new THREE.BufferAttribute(F, s)); continue; } src.forEach((v, i) => { for (let c = 0; c < s; c++) F[i * s + c] = a.getComponent(v, c); }); o.setAttribute(k, new THREE.BufferAttribute(F, s)); }
  if (posed) { const p = V(), P = o.attributes.position; src.forEach((v, i) => { A.mesh.getVertexPosition(v, p); p.applyMatrix4(A.mesh.matrixWorld); P.setXYZ(i, p.x, p.y, p.z); }); }
  o.setIndex(idx); if (posed) o.computeVertexNormals(); o.computeBoundingBox(); const c = o.boundingBox.getCenter(V()); o.translate(-c.x, -c.y, -c.z); o.computeBoundingSphere(); return { g: o, c };
}
const cap = (p, dir, k) => { const m = part('g_stump', mat('held')); m.matrixAutoUpdate = false; m.matrix.compose(p, _q.setFromUnitVectors(UP, dir), V(k, k, k)); return m; };
const drop = b => { b.o.removeFromParent(); b.g.dispose(); b.sk.dispose(); };

/** Отнять у тела часть. from — куда летит, v — сила; crush — голова не отлетает, а лопается */
export function cut(e, id, from = random() * 6.28, v = 3.5, crush) {
  const A = e.A, [bone, stump, far, k] = CUT[id] || []; if (!bone || !A?.b[bone] || !KIT.g_stump || (e.off ||= {})[id]) return false; e.off[id] = 1; const p0 = A.M.rig.p0, a = p0[bone], dir = a.clone().sub(p0[stump]).normalize(), K = A.M.rig.k * k; A.obj.updateMatrixWorld(true); const at = A.b[bone].getWorldPosition(V());
  const S = !crush && room >= 1 && slice(A, bone); if (S) room--; if (S) {
    const o = new THREE.Group(), b = new THREE.Bone(), m = new THREE.SkinnedMesh(S.g, A.mesh.material), sk = new THREE.Skeleton([b], [new THREE.Matrix4()]); o.add(b, m); m.bind(sk, new THREE.Matrix4()); m.customDepthMaterial = depthOf('skin'); m.castShadow = true; m.frustumCulled = false; { m.onBeforeRender = () => { m.bindMatrix.elements[3] = .5; }; m.onAfterRender = () => { m.bindMatrix.elements[3] = 0; }; }
    o.add(cap(a.clone().sub(S.c), dir.clone().negate(), K)); if (id === 'head') for (const h of [...A.b.head.children]) if (!h.isBone) { h.matrix.premultiply(_m.copy(A.M.rig.b.head.matrixWorld)).premultiply(new THREE.Matrix4().makeTranslation(-S.c.x, -S.c.y, -S.c.z)); o.add(h); }   /* шапка улетает с головой */
    const bw = A.b[bone].getWorldQuaternion(new THREE.Quaternion()).multiply(A.M.rig.q0[bone].clone().invert()), sc = A.obj.scale.x; o.quaternion.copy(bw); o.scale.setScalar(sc); o.position.copy(S.c).sub(a).multiplyScalar(sc).applyQuaternion(bw).add(at); X.scene.add(o); const box = S.g.boundingBox.getSize(V());
    bits.push({ o, g: S.g, sk, x: o.position.x, y: o.position.y, z: o.position.z, vx: sin(from) * v * (.6 + random() * .6) + (random() - .5) * 2, vz: cos(from) * v * (.6 + random() * .6) + (random() - .5) * 2, vy: 2.4 + random() * 2.2, ax: V(random() - .5, random() - .5, random() - .5).normalize(), w: 6 + random() * 9, long: far ? p0[far].clone().sub(a).normalize() : UP.clone(), r: (id === 'head' ? .1 : min(box.x, box.y, box.z) * .45) * sc, t: 26, head: id === 'head' }); if (bits.length > MAX) drop(bits.shift());
  }
  A.b[bone].scale.setScalar(.01); const c = cap(A.M.rig.b[bone].position.clone(), dir, K); c.matrix.premultiply(_m.copy(A.M.rig.b[stump].matrixWorld).invert().multiply(new THREE.Matrix4().setPosition(a)).multiply(new THREE.Matrix4().makeTranslation(-A.M.rig.b[bone].position.x, -A.M.rig.b[bone].position.y, -A.M.rig.b[bone].position.z))); A.b[stump].add(c);
  Gore.hit(at.x, at.y, at.z, crush ? 20 : 13, from, crush); Gore.soak(A, .3, .8); X.snd(crush ? 'crash' : 'chop', .7); jets.push({ c, t: e.hp > 0 ? 2.2 : 1.3, n: 0, a: from }); return true;
}
// ---------- пополам и по кускам ----------
let gut, gutM; const guts = () => {   /* кишки: одна трубка на всех */
  if (!gut) { const P = []; for (let i = 0; i < 9; i++) P.push(V(sin(i * 1.9) * .07, -i * .05, cos(i * 1.4) * .08 + i * .012)); gut = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P), LITE ? 18 : 34, .021, LITE ? 4 : 6); gutM = new THREE.MeshStandardMaterial({ color: '#7a2622', roughness: .22 }); } const g = new THREE.Group(); for (let i = 0; i < 3; i++) { const m = new THREE.Mesh(gut, gutM); m.rotation.set((random() - .5) * .7, i * 2.1 + random(), (random() - .5) * .7); m.scale.setScalar(.75 + random() * .5); m.castShadow = true; g.add(m); } return g; };
/** Перерубить в поясе: верх улетает в той позе, в какой застал удар, ноги падают сами */
export function half(e, from, v = 3) {
  const A = e.A; if (!A?.b.spine_02 || !KIT.g_stump || (e.off ||= {}).half || room < 1) return false; room--; A.obj.updateMatrixWorld(true); const at = A.b.spine_02.getWorldPosition(V()), low = A.b.spine_01.getWorldPosition(V()), dir = low.clone().sub(at).normalize(), S = slice(A, 'spine_02', 1); if (!S) return false; for (const k of ['half', 'head', 'arm_l', 'arm_r']) e.off[k] = 1;
  const o = new THREE.Group(), b = new THREE.Bone(), m = new THREE.SkinnedMesh(S.g, A.mesh.material), sk = new THREE.Skeleton([b], [new THREE.Matrix4()]), K = A.M.rig.k * 2.3 * A.obj.scale.x; o.add(b, m); m.bind(sk, new THREE.Matrix4()); m.customDepthMaterial = depthOf('skin'); m.castShadow = true; m.frustumCulled = false; { m.onBeforeRender = () => { m.bindMatrix.elements[3] = .5; }; m.onAfterRender = () => { m.bindMatrix.elements[3] = 0; }; }
  const own = []; A.b.spine_02.traverse(q => { if (!q.isBone && q.parent.isBone) own.push(q); }); for (const q of own) { q.matrixAutoUpdate = false; q.matrix.copy(q.matrixWorld).premultiply(_m.makeTranslation(-S.c.x, -S.c.y, -S.c.z)); o.add(q); }   /* шапка, рюкзак и оружие остаются на верхней половине */
  o.add(cap(at.clone().sub(S.c), dir, K)); const g = guts(); g.position.copy(at).sub(S.c); g.quaternion.setFromUnitVectors(V(0, -1, 0), dir); o.add(g); o.position.copy(S.c); X.scene.add(o); bits.push({ o, g: S.g, sk, x: S.c.x, y: S.c.y, z: S.c.z, vx: sin(from) * v, vz: cos(from) * v, vy: 1.6 + random(), ax: V(cos(from), 0, -sin(from)), w: 3 + random() * 3, long: dir.clone().negate(), r: .15 * A.obj.scale.x, t: 26, torso: 1 }); if (bits.length > MAX) drop(bits.shift());
  const rb = A.M.rig.b, a = A.M.rig.p0.spine_02, up = a.clone().sub(A.M.rig.p0.spine_01).normalize(), c = cap(a, up, A.M.rig.k * 2.3); c.matrix.premultiply(_m.copy(rb.spine_01.matrixWorld).invert()); A.b.spine_01.add(c); A.b.spine_02.scale.setScalar(.01); const g2 = guts(); g2.position.copy(A.b.spine_02.position); A.b.spine_01.add(g2);
  Gore.hit(at.x, at.y, at.z, 26, from, 1); Gore.soak(A, .6, 1); Gore.drop(e.x, e.z, 2, 2.2); X.snd('crash', .8); X.snd('chop', .8); X.after?.(.5, () => Gore.pool(e.x, e.z, 2.2)); jets.push({ c, t: 1.8, n: 0, a: from }); return true;
}
/** Труп под топором: сначала конечности, потом пополам, потом мокрое место */
const sacred = e => e.boss || e.beast || e.kid || e.folk || e.sg || e.mate || e.guest || /^k_/.test(e.A?.model || 'k_') || e.man && !e.foe;
export function hack(L, x, z, a, reach, arc, edge) {
  let c = null, bd = reach + .4; for (const e of L) { const d = hypot(e.x - x, e.z - z); if (d < bd && !sacred(e) && e.t > 1 && !e.v && (d < .8 || abs(Math.atan2(sin(Math.atan2(e.x - x, e.z - z) - a), cos(Math.atan2(e.x - x, e.z - z) - a))) < arc)) { bd = d; c = e; } } if (!c) return 0;
  c.t = max(c.t, 9); const y = X.floorY(c.x, c.z); Gore.hit(c.x, y + .25, c.z, 10, a); Gore.soak(X.hero.A, .05); X.snd('hit', .8); c.cut = (c.cut || 0) + (edge ? 1 : .5); if (c.cut % 1) return 1; const left = ['leg_l', 'leg_r', 'arm_l', 'arm_r', 'head'].filter(k => !c.off?.[k]);
  if (c.cut >= 3 && !c.off?.half && half(c, a, 1.4)) return 1; if (left.length && c.cut < 6) { cut(c, pick(left), a + random() - .5, 2.4, !edge && random() < .5); return 1; }
  Gore.hit(c.x, y + .3, c.z, 30, a, 1); Gore.pool(c.x, c.z, 2.6); X.burst(c.x, y + .3, c.z, LITE ? 8 : 18, [.3, .03, .03], 3.4, .13); X.snd('crash', .6); c.t = 0; return 1;
}
/** Удар пришёл: решаем, отлетит ли что-нибудь. Главари и сюжетные люди целы, дети тоже */
export function hit(e, kind, dmg, from, crit, id, cutK = 1) {
  if (e.boss || e.beast || e.kid || e.folk || e.sg || e.mate || e.guest || /^k_/.test(e.A?.model || 'k_') || e.man && e.hp > 0) return; const dead = e.hp <= 0, big = dmg / (e.max || 90), any = () => pick(['arm_l', 'arm_r', 'leg_l', 'leg_r', 'head']), edge = kind === 'saw' || kind === 'melee' && EDGE.test(id), v = 2.5 + min(4, dmg / 40);
  if (dead) {
    const show = () => { if (e.off?.head && film <= 0 && !X.hero.car && hypot(e.x - X.hero.x, e.z - X.hero.z) < 4) { film = 9; X.slow(.28, .3); } };   /* замедление только изредка */
    if (!e.crawl && !sacred(e) && random() < (kind === 'saw' ? .6 : edge ? (.2 + (crit ? .15 : 0)) * cutK : kind === 'fire' && dmg > 90 ? .5 : kind === 'car' && dmg > 120 ? .3 : 0) && half(e, from, kind === 'fire' ? 6 : v)) { if (film <= 0 && !X.hero.car && hypot(e.x - X.hero.x, e.z - X.hero.z) < 4) { film = 9; X.slow(.25, .35); } return; }
    if (e.crawl && kind === 'melee') return cut(e, 'head', from, v, !edge), show(); if (kind === 'fire') { if (dmg > 60) for (let i = 0, n = 1 + random() * 3 | 0; i < n; i++) cut(e, any(), from + random() - .5, 7); return; } if (kind === 'car') { if (random() < .45) cut(e, any(), from, 6); return; }
    if (edge && random() < .5 * cutK) return cut(e, pick(['head', 'head', 'arm_l', 'arm_r', 'leg_l']), from, v), show(); if (kind === 'melee' && HEAVY.test(id) && (crit || random() < .22) || kind === 'gun' && (/shotgun|sniper|rifle|pump|junk/.test(id) && random() < .3 || crit && random() < .5)) return cut(e, 'head', from, v, 1); return;
  }
  if (e.V?.act || e.hop || !(edge && random() < (.1 + min(.22, big * .4)) * cutK || kind === 'gun' && /shotgun|pump/.test(id) && random() < .16)) return; const leg = random() < .4 && e.type !== 'zombie_b', s = pick(['l', 'r']); if (!cut(e, (leg ? 'leg_' : 'arm_') + s, from, v)) return;
  if (leg && !e.crawl) crawl(e); else if (!leg) e.k.dmg *= .65; X.float(e.x, X.floorY(e.x, e.z) + (e.crawl ? 1 : 2.3), e.z, pick(leg ? D.SEVER.leg : D.SEVER.arm), '#ff9a8a', 1.2);
}
export function crawl(e) { e.crawl = 1; e.lg = null; e.hy = 0; e.stag = 0; e.k.v = .3; e.k.run = .8; e.k.dmg *= .75; e.A.do('ZFall', { full: true, fade: .1 }); e.A.crawl = 1; if (!told) { told = 1; ui.msg('Без ноги он ползёт. Медленно, но с душой. Добей в голову', ''); } }

export function step(dt, foes) {
  room = min(4, room + dt * 5); film -= dt;   /* взрыв в толпе: режем не больше четырёх кусков разом, иначе кадр встанет */
  for (let i = jets.length; i--;) { const j = jets[i]; j.t -= dt; j.n -= dt; if (j.t <= 0 || !j.c.parent) { jets.splice(i, 1); continue; } if (j.n > 0) continue; j.n = .05; _v.setFromMatrixPosition(j.c.matrixWorld); _u.setFromMatrixColumn(j.c.matrixWorld, 1).normalize(); const p = .5 + .5 * sin(j.t * 14), q = 1.2 + p * 2.4; X.puff(_v.x, _v.y, _v.z, { life: .5, size: .07 + p * .06, vx: _u.x * q, vz: _u.z * q, vy: _u.y * q + .8, spread: .5, g: 9, col: [.24, .012, .012] }); if (random() < .2) Gore.drop(_v.x + _u.x * .5, _v.z + _u.z * .5, 2, .5 + random() * .5); }
  for (const e of foes) if (e.crawl && hypot(e.x - (e.tx ?? 9e3), e.z - (e.tz ?? 9e3)) > .7) { e.tx = e.x; e.tz = e.z; Gore.drop(e.x - sin(e.a) * .5, e.z - cos(e.a) * .5, 1, .75, e.a, .1, .7); }
  const h = X.hero; for (let i = bits.length; i--;) {
    const b = bits[i]; b.t -= dt; if (b.t <= 0) { drop(b); bits.splice(i, 1); continue; } const d = hypot(h.x - b.x, h.z - b.z), kv = h.sp || 0; if (d < .5 && kv > 1.2 && !h.car && !(b.vy > .5)) { b.vx = (b.x - h.x) / (d || 1) * kv * (b.head ? 1.5 : .7); b.vz = (b.z - h.z) / (d || 1) * kv * (b.head ? 1.5 : .7); b.vy = b.head ? 2.2 : .8; b.w = 9; b.rest = 0; }   /* голову можно пнуть */
    if (b.rest) { if (b.t < 1.5) b.o.position.y -= dt * .2; continue; } b.vy -= 14 * dt; const p = { x: b.x + b.vx * dt, z: b.z + b.vz * dt }; if (W.collide(p, .12)) { b.vx *= -.3; b.vz *= -.3; } b.x = p.x; b.z = p.z; b.y += b.vy * dt; const G = X.floorY(b.x, b.z) + b.r, air = b.y > G + .01;
    if (b.y <= G) { b.y = G; if (b.vy < -2) { b.vy *= -.34; Gore.drop(b.x, b.z, 2, .6 + random() * .4); X.snd('step', .5); } else b.vy = 0; } b.o.quaternion.premultiply(_q.setFromAxisAngle(b.ax, b.w * dt)); if (!air) { const f = Math.exp(-dt * (b.head ? 2.2 : 5)); b.vx *= f; b.vz *= f; b.w *= f; const s = hypot(b.vx, b.vz); if (s > .1) b.ax.set(b.vz / s, 0, -b.vx / s), b.w = s / max(.08, b.r); _v.copy(b.long).applyQuaternion(b.o.quaternion); _u.set(_v.x, 0, _v.z); if (_u.lengthSq() > 1e-4 && !b.head) b.o.quaternion.premultiply(new THREE.Quaternion().slerp(_q.setFromUnitVectors(_v, _u.normalize()), min(1, dt * 9))); if (s < .12 && abs(b.vy) < .1 && (b.head || abs(_v.y) < .06)) { b.rest = 1; Gore.drop(b.x, b.z, 0, .8, undefined, 3, .7); } }
    b.o.position.set(b.x, b.y, b.z);
  }
}
export const count = () => bits.length;
