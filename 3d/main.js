// «Пепел 3D» — веха M0: сцена, свет, рельеф, лес, камера от третьего лица, управление.
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';

const $ = id => document.getElementById(id);
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

// ---------- рендер ----------
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
const mobile = matchMedia('(pointer:coarse)').matches;
renderer.setPixelRatio(Math.min(devicePixelRatio, mobile ? 1.5 : 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = .8;
document.body.prepend(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xb9c4c9, 40, 150);
const camera = new THREE.PerspectiveCamera(55, 1, .1, 600);
function resize() { renderer.setSize(innerWidth, innerHeight); camera.aspect = innerWidth / innerHeight; camera.updateProjectionMatrix(); }
addEventListener('resize', resize); resize();

// небо и солнце
const sky = new Sky(); sky.scale.setScalar(4000); scene.add(sky);
const su = sky.material.uniforms; su.turbidity.value = 6; su.rayleigh.value = 1.4; su.mieCoefficient.value = .006; su.mieDirectionalG.value = .85;
const sunDir = new THREE.Vector3().setFromSphericalCoords(1, THREE.MathUtils.degToRad(58), THREE.MathUtils.degToRad(140));
su.sunPosition.value.copy(sunDir);
scene.add(new THREE.HemisphereLight(0xcfe3ff, 0x4a3b28, 1.1));
const sun = new THREE.DirectionalLight(0xfff1d6, 2.6);
sun.castShadow = true; sun.shadow.mapSize.set(mobile ? 1024 : 2048, mobile ? 1024 : 2048);
Object.assign(sun.shadow.camera, { left: -30, right: 30, top: 30, bottom: -30, near: 1, far: 120 });
sun.shadow.bias = -.0005; sun.shadow.normalBias = .04;
scene.add(sun, sun.target);

// ---------- рельеф ----------
const SIZE = 400, SEG = 160;
function hash(x, y) { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; }
function noise(x, y) {
  const i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  const a = hash(i, j), b = hash(i + 1, j), c = hash(i, j + 1), d = hash(i + 1, j + 1);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
const fbm = (x, z) => noise(x / 60, z / 60) * .6 + noise(x / 22, z / 22) * .3 + noise(x / 9, z / 9) * .1;
export const heightAt = (x, z) => { const flat = clamp((Math.hypot(x, z) - 6) / 20, 0, 1); return (fbm(x, z) * 14 - 5) * flat; };

const tg = new THREE.PlaneGeometry(SIZE, SIZE, SEG, SEG); tg.rotateX(-Math.PI / 2);
const pos = tg.attributes.position, cols = new Float32Array(pos.count * 3), col = new THREE.Color();
const grassA = new THREE.Color(0x56763a), grassB = new THREE.Color(0x7d8f45), dirt = new THREE.Color(0x6b5236);
for (let k = 0; k < pos.count; k++) {
  const x = pos.getX(k), z = pos.getZ(k); pos.setY(k, heightAt(x, z));
  col.copy(grassA).lerp(grassB, noise(x / 7, z / 7)).lerp(dirt, clamp((noise(x / 15 + 50, z / 15) - .62) * 4, 0, 1));
  col.toArray(cols, k * 3);
}
tg.setAttribute('color', new THREE.BufferAttribute(cols, 3)); tg.computeVertexNormals();
const ground = new THREE.Mesh(tg, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .95 }));
ground.receiveShadow = true; scene.add(ground);

// ---------- лес (инстансы: тысячи деревьев одним вызовом отрисовки) ----------
function forest() {
  const pts = [];
  for (let n = 0; n < 2600; n++) {
    const x = (hash(n, 1) - .5) * SIZE * .96, z = (hash(n, 2) - .5) * SIZE * .96;
    if (Math.hypot(x, z) < 9 || noise(x / 25 + 9, z / 25) < .38) continue;
    pts.push({ x, z, s: .8 + hash(n, 3) * .7, r: hash(n, 4) * 6.28, kind: hash(n, 5) < .7 ? 0 : 1 });
  }
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), s = new THREE.Vector3(), p = new THREE.Vector3(), up = new THREE.Vector3(0, 1, 0);
  const add = (geo, mat, list, fn) => {
    const im = new THREE.InstancedMesh(geo, mat, list.length); im.castShadow = true; im.receiveShadow = true;
    list.forEach((t, k) => { fn(t, p, s); q.setFromAxisAngle(up, t.r); m.compose(p, q, s); im.setMatrixAt(k, m); });
    scene.add(im);
  };
  const pines = pts.filter(t => !t.kind), birches = pts.filter(t => t.kind);
  const trunk = new THREE.CylinderGeometry(.12, .22, 2.4, 6); trunk.translate(0, 1.2, 0);
  add(trunk, new THREE.MeshStandardMaterial({ color: 0x5a3d24, roughness: 1 }), pines, (t, p, s) => { p.set(t.x, heightAt(t.x, t.z), t.z); s.setScalar(t.s); });
  // крона сосны: три конуса, слитые в одну геометрию
  const g = [[2.2, 3.2, 2.2], [1.7, 2.8, 3.6], [1.1, 2.2, 4.9]].map(([r, h, y]) => { const c = new THREE.ConeGeometry(r, h, 8); c.translate(0, y, 0); return c; });
  const crown = mergeGeos(g);
  add(crown, new THREE.MeshStandardMaterial({ color: 0x2f5a2c, roughness: .9, flatShading: true }), pines, (t, p, s) => { p.set(t.x, heightAt(t.x, t.z), t.z); s.setScalar(t.s); });
  const bt = new THREE.CylinderGeometry(.09, .13, 4, 6); bt.translate(0, 2, 0);
  add(bt, new THREE.MeshStandardMaterial({ color: 0xe6e2d6, roughness: .8 }), birches, (t, p, s) => { p.set(t.x, heightAt(t.x, t.z), t.z); s.setScalar(t.s); });
  const leaf = new THREE.IcosahedronGeometry(1.5, 1); leaf.translate(0, 4.4, 0); leaf.scale(1, 1.25, 1);
  add(leaf, new THREE.MeshStandardMaterial({ color: 0x7ea446, roughness: .85, flatShading: true }), birches, (t, p, s) => { p.set(t.x, heightAt(t.x, t.z), t.z); s.setScalar(t.s); });
  // камни
  const rocks = []; for (let n = 0; n < 500; n++) { const x = (hash(n, 11) - .5) * SIZE * .96, z = (hash(n, 12) - .5) * SIZE * .96; if (Math.hypot(x, z) > 4) rocks.push({ x, z, s: .3 + hash(n, 13) * .9, r: hash(n, 14) * 6.28 }); }
  add(new THREE.DodecahedronGeometry(1, 0), new THREE.MeshStandardMaterial({ color: 0x8a8a84, roughness: 1, flatShading: true }), rocks, (t, p, s) => { p.set(t.x, heightAt(t.x, t.z) + t.s * .2, t.z); s.set(t.s * 1.3, t.s * .8, t.s); });
  return pts;
}
function mergeGeos(list) {
  const geos = list.map(g => g.index ? g.toNonIndexed() : g), total = geos.reduce((n, g) => n + g.attributes.position.count, 0);
  const posA = new Float32Array(total * 3), nrmA = new Float32Array(total * 3); let o = 0;
  for (const g of geos) { posA.set(g.attributes.position.array, o * 3); nrmA.set(g.attributes.normal.array, o * 3); o += g.attributes.position.count; }
  const out = new THREE.BufferGeometry(); out.setAttribute('position', new THREE.BufferAttribute(posA, 3)); out.setAttribute('normal', new THREE.BufferAttribute(nrmA, 3)); return out;
}
const trees = forest();

// ---------- персонажи из Blender (tools/blender/human.py) ----------
const loader = new GLTFLoader();
const load = url => new Promise((ok, fail) => loader.load(url, ok, undefined, fail));
const [heroG, zombG] = await Promise.all([load('models/survivor.glb'), load('models/zombie.glb')]);
class Actor {
  constructor(gltf) {
    this.obj = SkeletonUtils.clone(gltf.scene);
    this.obj.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; o.frustumCulled = false; } });
    this.mix = new THREE.AnimationMixer(this.obj); this.acts = {};
    for (const c of gltf.animations) this.acts[c.name] = this.mix.clipAction(c);
    for (const n of ['Attack', 'Shoot', 'Hit', 'Death']) if (this.acts[n]) { this.acts[n].setLoop(THREE.LoopOnce); this.acts[n].clampWhenFinished = true; }
    this.cur = null; this.lock = 0; this.play('Idle'); scene.add(this.obj);
  }
  play(n, fade = .2) {
    const a = this.acts[n]; if (!a || this.cur === a) return;
    a.reset().play(); if (this.cur) a.crossFadeFrom(this.cur, fade, false); this.cur = a;
    if (a.loop === THREE.LoopOnce) this.lock = a.getClip().duration * .9;
  }
  update(dt) { this.lock -= dt; this.mix.update(dt); }
}
const hero = new Actor(heroG), player = hero.obj;
hero.hp = 100;

// зомби бродят по лесу вокруг поляны
const zombies = [];
for (let n = 0; n < 8; n++) {
  const z = new Actor(zombG), a = n / 8 * 6.28 + hash(n, 40), r = 18 + hash(n, 41) * 25;
  z.obj.position.set(Math.cos(a) * r, 0, Math.sin(a) * r); z.hp = 60; z.cd = 0; z.speed = .9 + hash(n, 42) * .5;
  z.acts.Walk && (z.acts.Walk.timeScale = z.speed); zombies.push(z);
}
function strike() {
  if (hero.lock > 0 || hero.hp <= 0) return;
  hero.play('Attack', .08);
  setTimeout(() => {   // удар приходится на середину замаха
    const f = new THREE.Vector3(Math.sin(player.rotation.y), 0, Math.cos(player.rotation.y));
    for (const z of zombies) {
      if (z.hp <= 0) continue;
      const d = z.obj.position.clone().sub(player.position); d.y = 0; const L = d.length();
      if (L < 1.9 && d.normalize().dot(f) > .3) { z.hp -= 25; z.lock = 0; z.play(z.hp > 0 ? 'Hit' : 'Death', .05); if (z.hp <= 0) z.dead = 0; }
    }
  }, 280);
}
$('atk').addEventListener('pointerdown', e => { e.stopPropagation(); strike(); });
addEventListener('keydown', e => { if (e.code === 'Space') strike(); });

// ---------- управление ----------
const joy = { x: 0, y: 0 }, keys = {}; let yaw = Math.PI * .75, pitch = .3, dist = 4.6;
const knob = $('knob'); let jid = null, jo = null, lid = null, lo = null;
$('joy').addEventListener('pointerdown', e => { jid = e.pointerId; jo = { x: e.clientX, y: e.clientY }; e.target.setPointerCapture(jid); knob.style.display = 'block'; knob.style.left = jo.x + 'px'; knob.style.top = jo.y + 'px'; });
$('joy').addEventListener('pointermove', e => { if (e.pointerId !== jid) return; let dx = e.clientX - jo.x, dy = e.clientY - jo.y; const d = Math.hypot(dx, dy); if (d > 55) { dx *= 55 / d; dy *= 55 / d; } joy.x = dx / 55; joy.y = dy / 55; knob.style.left = jo.x + dx + 'px'; knob.style.top = jo.y + dy + 'px'; });
const jend = e => { if (e.pointerId === jid) { jid = null; joy.x = joy.y = 0; knob.style.display = 'none'; } };
$('joy').addEventListener('pointerup', jend); $('joy').addEventListener('pointercancel', jend);
$('look').addEventListener('pointerdown', e => { lid = e.pointerId; lo = { x: e.clientX, y: e.clientY }; e.target.setPointerCapture(lid); });
$('look').addEventListener('pointermove', e => { if (e.pointerId !== lid) return; yaw -= (e.clientX - lo.x) * .006; pitch = clamp(pitch + (e.clientY - lo.y) * .004, .12, 1.2); lo = { x: e.clientX, y: e.clientY }; });
$('look').addEventListener('pointerup', e => { if (e.pointerId === lid) lid = null; });
addEventListener('keydown', e => keys[e.code] = true); addEventListener('keyup', e => keys[e.code] = false);
addEventListener('wheel', e => { dist = clamp(dist + e.deltaY * .005, 3, 14); });

// ---------- цикл ----------
const clock = new THREE.Clock(); let fpsT = 0, frames = 0;
function treeBlock(x, z) { for (const t of trees) { const dx = x - t.x, dz = z - t.z; if (dx * dx + dz * dz < (.35 * t.s + .3) ** 2) return true; } return false; }
const turn = (o, target, k) => { let d = target - o.rotation.y; d = Math.atan2(Math.sin(d), Math.cos(d)); o.rotation.y += d * Math.min(1, k); };
function tick(_, fixed) {
  const dt = fixed || Math.min(.05, clock.getDelta());
  let ix = joy.x + ((keys.KeyD ? 1 : 0) - (keys.KeyA ? 1 : 0)), iz = joy.y + ((keys.KeyS ? 1 : 0) - (keys.KeyW ? 1 : 0));
  const m = hero.hp > 0 ? Math.min(1, Math.hypot(ix, iz)) : 0;
  if (m > .1) {
    // вход джойстика относительно камеры
    const fx = -Math.sin(yaw), fz = -Math.cos(yaw), k = 1 / Math.max(1, Math.hypot(ix, iz));
    const dx = (-fz * ix - fx * iz) * k, dz = (fx * ix - fz * iz) * k;   // вправо * ix + вперёд * (-iz)
    const run = m > .75 || keys.ShiftLeft, slow = hero.lock > 0 ? .35 : 1;
    const sp = (run ? 5.5 : 2.2) * m * dt * slow, nx = player.position.x + dx * sp, nz = player.position.z + dz * sp;
    if (!treeBlock(nx, player.position.z)) player.position.x = nx;
    if (!treeBlock(player.position.x, nz)) player.position.z = nz;
    turn(player, Math.atan2(dx, dz), dt * 12);
    if (hero.lock <= 0) { hero.play(run ? 'Run' : 'Walk'); hero.cur.timeScale = run ? 1 : .6 + m * .6; }
  } else if (hero.lock <= 0 && hero.hp > 0) hero.play('Idle', .3);
  player.position.x = clamp(player.position.x, -SIZE / 2 + 2, SIZE / 2 - 2); player.position.z = clamp(player.position.z, -SIZE / 2 + 2, SIZE / 2 - 2);
  player.position.y = heightAt(player.position.x, player.position.z);
  hero.update(dt);
  // зомби: бродят, замечают, идут, бьют
  for (const z of zombies) {
    const o = z.obj, d = player.position.clone().sub(o.position); d.y = 0; const L = d.length();
    z.cd -= dt; z.update(dt);
    if (z.hp <= 0) { z.dead += dt; if (z.dead > 6) o.position.y -= dt * .3; continue; }
    if (z.lock > 0) { o.position.y = heightAt(o.position.x, o.position.z); continue; }
    if (L < 16 && hero.hp > 0) {
      turn(o, Math.atan2(d.x, d.z), dt * 4);
      if (L > 1.1) { const s = .8 * z.speed * dt / L; const nx = o.position.x + d.x * s, nz = o.position.z + d.z * s; if (!treeBlock(nx, o.position.z)) o.position.x = nx; if (!treeBlock(o.position.x, nz)) o.position.z = nz; z.play('Walk'); }
      else if (z.cd <= 0) { z.cd = 1.6; z.play('Attack', .1); setTimeout(() => { if (z.hp > 0 && player.position.distanceTo(o.position) < 1.5 && hero.hp > 0) { hero.hp -= 12; hero.play(hero.hp > 0 ? 'Hit' : 'Death', .05); $('hpF').style.transform = `scaleX(${Math.max(0, hero.hp) / 100})`; } }, 450); }
      else z.play('Idle');
    } else z.play('Idle', .5);
    o.position.y = heightAt(o.position.x, o.position.z);
  }
  // камера сзади-сверху, плавно
  const p = player.position, want = new THREE.Vector3(p.x + Math.sin(yaw) * Math.cos(pitch) * dist, p.y + 1.4 + Math.sin(pitch) * dist, p.z + Math.cos(yaw) * Math.cos(pitch) * dist);
  want.y = Math.max(want.y, heightAt(want.x, want.z) + .5);
  camera.position.lerp(want, Math.min(1, dt * 10)); camera.lookAt(p.x, p.y + 1.6, p.z);
  // тень следует за игроком
  sun.position.copy(p).addScaledVector(sunDir, 60); sun.target.position.copy(p);
  renderer.render(scene, camera);
  frames++; fpsT += dt; if (fpsT > .5) { $('fps').textContent = Math.round(frames / fpsT) + ' FPS'; frames = 0; fpsT = 0; }
}
camera.position.set(6, 6, 6);
renderer.setAnimationLoop(tick);
$('load').remove();
window.__p3d = { scene, player, hero, zombies, strike, renderer, step: (n = 30) => { for (let k = 0; k < n; k++) tick(0, 1 / 30); } };   // для автотестов в фоновой вкладке
