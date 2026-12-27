// Графика: набор моделей (kit), материал с лентой текстур, прозрачность заслонов, свет, время суток.
import * as THREE from 'three';
import * as Rooms from './rooms.js';
import { SIZE, mood, REG } from './plan.js';

export const LAYERS = ['plain', 'brick', 'plaster', 'planks', 'siding', 'corrug', 'shingle', 'tar', 'concrete', 'tiles', 'rust', 'bark', 'asphalt', 'slabs', 'grass', 'forest', 'gravel', 'fabric', 'paint', 'birch'];
export const U = {                                    // общие юниформы всех материалов мира
  uCol: { value: null }, uNrm: { value: null }, uLeaf: { value: null }, uTime: { value: 0 }, uNight: { value: 0 },
  uHero: { value: new THREE.Vector3() },              // xy — экран (px), z — глубина героя
  uHeroPos: { value: new THREE.Vector3() }, uFoot: { value: new THREE.Vector4() }, uWind: { value: new THREE.Vector4() }, uHole: { value: 0 }, uCamDir: { value: new THREE.Vector2(0, 1) }, uWet: { value: 0 }, uAsh: { value: 0 }, uSeason: { value: new THREE.Vector2() }, uIce: { value: 0 }, uSky: { value: new THREE.Color() }, uGnd: { value: new THREE.Color() }, uSunD: { value: new THREE.Vector3(0, 1, 0) }, uSunC: { value: new THREE.Color() }, uBuild: { value: new THREE.Vector4() }, uOwn: { value: Array.from({ length: 16 }, () => new THREE.Vector4(0, 0, -1e4, 0)) }, uBox: { value: new THREE.Vector4() }, uBoxR: { value: new THREE.Vector2(0, 1) },
};

export const image = url => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('Не загрузилось: ' + url)); i.src = ver(url); });
/** Адрес с отпечатком файла из index.html (пишет tools/release.py) */
const ver = u => window.FV?.[u] ? u + '?v=' + window.FV[u] : u;
function arrayTex(img, size, srgb) {
  const n = img.height / size, c = document.createElement('canvas'); c.width = size; c.height = img.height;
  const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(img, 0, 0);
  const t = new THREE.DataArrayTexture(new Uint8Array(g.getImageData(0, 0, size, img.height).data.buffer), size, size, n);
  t.format = THREE.RGBAFormat; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = ANISO;
  if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; t.onUpdate = () => { t.image.data = null; };   /* картинка уже в видеопамяти: 26 МБ копии телефону ни к чему */ return t;
}
export async function loadTextures() {
  const [c, n, l] = await Promise.all(['tex/world_col.webp', 'tex/world_nrm.webp', 'tex/leaves.webp'].map(image));
  U.uCol.value = arrayTex(c, 512, true); U.uNrm.value = arrayTex(n, 256, false);
  const t = new THREE.Texture(l); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.needsUpdate = true; U.uLeaf.value = t;
}

// ---------- набор моделей ----------
export const KIT = {};
/** Наборы качаются разом, а раскладываются по порядку: одноимённые детали поздних заменяют ранние */
/** Качает файл и считает байты для полосы загрузки. Обрыв связи: ещё две попытки */
let got = 0; export async function grab(url, n = 0, L = []) {
  let here = L.reduce((a, q) => a + q.length, 0); try {   // после обрыва просим только остаток
    const r = await fetch(ver(url), here ? { headers: { Range: `bytes=${here}-` } } : undefined); if (!r.ok) throw new Error(r.status); if (here && r.status !== 206) { got -= here; here = L.length = 0; } const rd = r.body.getReader(); for (;;) { const { done, value } = await rd.read(); if (done) break; L.push(value); here += value.length; got += value.length; window.BOOT?.beat(); const b = document.getElementById('loadBar'); if (b) b.style.width = Math.min(78, 3 + got / window.TOTAL * 75) + '%'; }
    return await new Response(new Blob(L).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  } catch (e) { if (n > 3) throw new Error('не скачался файл ' + url); await new Promise(f => setTimeout(f, 800 * (n + 1))); return grab(url, n + 1, e.name === 'TypeError' ? L : []); }
}
const json = (u, n = 0) => fetch(ver(u)).then(r => r.json()).catch(e => { if (n > 1) throw e; return new Promise(f => setTimeout(f, 800 * (n + 1))).then(() => json(u, n + 1)); });
/** Сперва описания (по ним строится мир и карта), следом сами модели: они встают в те же сетки. first — сколько первых наборов ждать, all — обещание, что пришло всё */
export async function loadKit(dirs = ['kit', 'kit47', 'kit48', 'kit49', 'kit2', 'kit3', 'kit4', 'kit5', 'kit6', 'kit9', 'kit10', 'kit15', 'kit16', 'kit17', 'kit51', 'kit18', 'kit32', 'kit34', 'kit36', 'kit38', 'kit41', 'kit42', 'kit43', 'kit45', ...(REG ? ['kit8', 'kit50', 'kit7'] : [])], first = dirs.length) {
  const M = await Promise.all(dirs.map(d => json(d + '/kit.json'))), own = M.map(declare); let turn = Promise.resolve(); const one = i => { const b = grab(dirs[i] + '/kit.bin.gz'); return turn = turn.then(async () => { fill(M[i], await b, own[i]); await new Promise(f => setTimeout(f)); }); };
  let all; for (let i = 0; i < first; i++) all = one(i); await all; for (let i = first; i < dirs.length; i++) all = one(i); all.catch(() => { }); return { all };
}
/** Обратно к tools/pack.py: байтовые слои и разности → вершины по 20 байт и индексы */
function unzip(buf, vb) {
  const src = new Uint8Array(buf), out = new Uint16Array(buf.byteLength / 2), n = vb / 2, rows = n / 10, m = out.length - n;
  for (let c = 0; c < 10; c++) { let a = 0; for (let i = 0, k = c * rows; i < rows; i++, k++) { const z = src[k] | src[n + k] << 8; a += z >> 1 ^ -(z & 1); out[i * 10 + c] = a; } }
  let a = 0; for (let i = 0, k = vb; i < m; i++, k++) { const z = src[k] | src[m + k] << 8; a += z >> 1 ^ -(z & 1); out[n + i] = a; } return out.buffer;
}
const redone = new Set();   // детали «redo_имя» встают на место старых, в каком бы порядке ни пришли наборы
/** Пока сетка едет, у детали пустая точка: без нормалей three.js собирает под неё другой шейдер, и он не собирается */
const VOID = new THREE.BufferAttribute(new Float32Array(3), 3);
function declare(meta) {
  const own = {}; for (const [name, m] of Object.entries(meta.parts)) {
    const g = new THREE.BufferGeometry(), re = name.startsWith('redo_') && name.slice(5); g.setAttribute('position', VOID); g.setAttribute('normal', VOID); g.boundingBox = new THREE.Box3(new THREE.Vector3(...m.lo), new THREE.Vector3(...m.lo).add(new THREE.Vector3(...m.sz))); g.boundingSphere = g.boundingBox.getBoundingSphere(new THREE.Sphere());
    if (re) redone.add(re); if (re || !redone.has(name)) own[name] = KIT[re || name] = { g, ok: 0, ...m };
  } return own;
}
/** Деталь разворачивается, когда её впервые рисуют или меряют: из полутора тысяч за вечер видно сотню-другую, а памяти телефону жалко.
    Пока никто не спросил вершины, у сетки вместо них ловушка; готовый набор лежит одним куском, сетки смотрят прямо в него */
function fill(meta, buf, own) {
  buf = unzip(buf, meta.vbytes); for (const name in own) {
    const q = own[name], g = q.g, m = meta.parts[name]; if (KIT[name.replace(/^redo_/, '')] !== q) continue;   // тёзка из позднего набора уже на этом месте
    fold(g, { m, buf, vb: meta.vbytes }); q.ok = 1;
  }
}
let clock = 0; const OPEN = new Map();   /* развёрнутые детали и когда их видели в последний раз */
function fold(g, q) {
  const trap = k => Object.defineProperty(g, k, { configurable: true, enumerable: true, get() { open(); return g[k]; }, set(v) { open(); g[k] = v; } }), open = () => { for (const k of ['attributes', 'index']) Object.defineProperty(g, k, { configurable: true, enumerable: true, writable: true, value: k === 'index' ? null : {} }); unfold(g, q.m, q.buf, q.vb); q.t = clock; OPEN.set(g, q); }; trap('attributes'); trap('index');
}
/** Свернуть детали, которых полторы минуты нет ни в одной видимой сетке. Понадобятся — развернутся сами */
export function tidy(scenes, t, ttl = 90) {   // t — секунды игры
  clock = t; for (const s of scenes) s?.traverseVisible(o => { const q = o.geometry && OPEN.get(o.geometry); if (q && (!o.isInstancedMesh || o.count)) q.t = t; });
  for (const [g, q] of OPEN) if (t - q.t > ttl) { OPEN.delete(g); rough.delete(g); g.dispose(); fold(g, q); }
}
function unfold(g, m, buf, vb) {
  const S = 20, n = m.v, A = new Uint16Array(buf, m.vo, n * 10), B = new Int16Array(buf, m.vo, n * 10), P = new Float32Array(n * 3), uv = new Float32Array(n * 2), layer = new Uint8Array(n);
  for (let i = 0; i < n; i++) { const o = i * 10; for (let k = 0; k < 3; k++) P[i * 3 + k] = m.lo[k] + A[o + k] / 65535 * m.sz[k]; layer[i] = A[o + 3]; uv[i * 2] = B[o + 6] / 32767 * m.us; uv[i * 2 + 1] = B[o + 7] / 32767 * m.us; }
  const ib = new THREE.InterleavedBuffer(new Int8Array(buf, m.vo, n * S), S), ub = new THREE.InterleavedBuffer(new Uint8Array(buf, m.vo, n * S), S), io = vb + m.io;
  g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.InterleavedBufferAttribute(ib, 3, 8, true)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
  g.setAttribute('aCol', new THREE.InterleavedBufferAttribute(ub, 4, 16, true)); g.setAttribute('aLayer', new THREE.BufferAttribute(layer, 1)); g.setIndex(new THREE.BufferAttribute(m.i32 ? new Uint32Array(buf, io, m.i) : new Uint16Array(buf, io, m.i), 1));
}

// ---------- материал мира ----------
/** Слабая графика: без отражений и мелкого износа. Меняется после перезагрузки */
/** Уровень графики: q — 0, 1, 2; qa — выбирает игра, а не человек; qx — сколько раз игра его понижала; boot — сколько запусков подряд оборвалось.
    Понижаем только после двух обрывов подряд: закрытая на загрузке вкладка раньше навсегда оставляла экономную графику */
export const mem = (k, v) => v === undefined ? localStorage.getItem('pepel3d-' + k) : localStorage.setItem('pepel3d-' + k, v);
if (mem('qv') !== '2') { const own = mem('q') === '2'; mem('qv', 2); mem('qa', own ? 0 : 1); if (!own) mem('q', 1); }
if (+mem('boot') > 1) { mem('q', Math.max(0, mem('q') - 1)); mem('qa', 1); mem('qx', +mem('qx') + 1); mem('boot', 0); }
mem('boot', +mem('boot') + 1);
export const LITE = mem('q') === '0';
/** Телефонный путь (уровни 0 и 1): рассеянный свет без блестящей части, земля в шесть выборок, циклы по владениям в вершинах. Полный расчёт только на уровне 2 */
export const FAST = mem('q') !== '2', Std = FAST ? class extends THREE.MeshLambertMaterial { constructor({ roughness, metalness, ...o } = {}) { super(o); } } : THREE.MeshStandardMaterial;
/** Чёткость поверхностей, лежащих под углом: дорога и трава не мылятся вдаль */
export const ANISO = FAST ? 2 : 4;   // камера смотрит под 41°, больше двух почти не видно
// Погашенные и далёкие лампы стоили столько же, сколько горящие: пять полных расчётов на каждый пиксель
THREE.ShaderChunk.lights_fragment_begin = THREE.ShaderChunk.lights_fragment_begin.replace('RE_Direct( directLight', 'if ( directLight.visible ) RE_Direct( directLight');
/** Плавный шум берётся из готовой картинки: одна выборка вместо четырёх хешей с перемешиванием */
{ const N = 256, a = new Uint8Array(N * N); let s = 7; for (let i = 0; i < a.length; i++) { s = s + 0x6D2B79F5 | 0; let q = Math.imul(s ^ s >>> 15, 1 | s); q = q + Math.imul(q ^ q >>> 7, 61 | q) ^ q; a[i] = q >>> 24; } const t = new THREE.DataTexture(a, N, N, THREE.RedFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; U.uNz = { value: t }; }
if (FAST) {   // тень: постоянные выборки с аппаратным сглаживанием вместо пяти поворотов с синусами; заодно уходит рябь
  const c = THREE.ShaderChunk, a = c.shadowmap_pars_fragment, i = a.indexOf('float phi = interleaved'), j = a.indexOf('* 0.2;', i); if (i < 0 || j < 0) throw new Error('three: изменился расчёт теней');
  const q = (x, y) => `texture( shadowMap, vec3( shadowCoord.xy + vec2( ${x}, ${y} ) * texelSize, shadowCoord.z ) )`; c.shadowmap_pars_fragment = a.slice(0, i) + `shadow = ( ${LITE ? q('-.5', '-.35') + ' + ' + q('.5', '.35') : [q('-.9', '-.4'), q('.4', '-.9'), q('.9', '.4'), q('-.4', '.9')].join(' + ')} ) * ${LITE ? '.5' : '.25'};` + a.slice(j + 6);
}
export const NOISE = 'uniform highp sampler2D uNz; float vn(vec2 p) { vec2 i = floor(p), f = p - i; return textureLod(uNz, (i + f * f * (3. - 2. * f) + .5) / 256., 0.).r; }';
/** Отражение неба без карты окружения: цвет неба и земли, рваные облака, блик солнца. r — направление в мире, p — точка */
export const ENV = `uniform vec3 uSky, uGnd, uSunD, uSunC;
  vec3 env(vec3 r, vec3 p) { float cl = vn(r.xz / (abs(r.y) + .35) * 2.2 + p.xz * .09), t = smoothstep(-.12, .22, r.y); vec3 s = uSky * mix(.55, 1.45, smoothstep(.35, .7, cl)); return mix(uGnd * .5, s, t) + uSunC * pow(max(dot(r, uSunD), 0.), 90.) * 1.6; }`;
const HOLE = `
  float cov = 1.;
  #ifdef SEE_THROUGH
  if (uHole > .01 && vWorld.y > uHeroPos.y + .5) {
    float dd = distance(gl_FragCoord.xy, uHero.xy) / uHole / (vWorld.y > uHeroPos.y + 6.5 ? 3.4 : 1.), nearer = uHero.z - vDepth;
    if (nearer > 1.2 && dd < 1.) { float q = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))));
    #ifdef A2C
      cov = clamp(mix(.24, 1., smoothstep(.55, 1., dd)) + (q - .5) * .1, 0., 1.);
    #else
      if (q > dd * dd * dd * 1.15 - .02) discard;
    #endif
    }
  }
  #endif
  #ifdef CUT_WALLS
  if (vWorld.y > uTop) discard;
  if (uCut > 1.5) {                                         // осмотр: ближние к камере стены срезаны по линии фасада
    vec2 p = vWorld.xz - uBox.xy, l = vec2(p.x * uBoxR.y - p.y * uBoxR.x, p.x * uBoxR.x + p.y * uBoxR.y), c = vec2(uCamDir.x * uBoxR.y - uCamDir.y * uBoxR.x, uCamDir.x * uBoxR.x + uCamDir.y * uBoxR.y);
    if (vWorld.y > uHeroPos.y + .42 && (l.x * sign(c.x) > uBox.z || l.y * sign(c.y) > uBox.w)) discard;
  } else if (uCut > .5 && vWorld.y > uHeroPos.y + .13) {     // внутри: наружная стена у камеры исчезает целиком, перегородки перед героем по пояс
    vec2 p = vWorld.xz - uBox.xy, l = vec2(p.x * uBoxR.y - p.y * uBoxR.x, p.x * uBoxR.x + p.y * uBoxR.y), c = vec2(uCamDir.x * uBoxR.y - uCamDir.y * uBoxR.x, uCamDir.x * uBoxR.x + uCamDir.y * uBoxR.y);
    float near = dot(vWorld.xz - uHeroPos.xz, uCamDir); if ((uCut > 1.2 ? near > .25 : vWorld.y > uHeroPos.y + .7 && near > .55) ||   /* в сцене (1.3) перед людьми не остаётся ни одной стены */
      c.x * c.x > .06 && l.x * sign(c.x) > uBox.z - .5 || c.y * c.y > .06 && l.y * sign(c.y) > uBox.w - .5) discard;
  }
  #endif`;
/** Цвет места: в мрачных углах краски гаснут и холодеют, в светлых теплеют. Поле настроения из plan.js, одна маленькая текстура */
{ const N = 160, a = new Uint8Array(N * N); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) a[j * N + i] = Math.round(127.5 + 127.5 * mood(((i + .5) / N - .5) * SIZE, ((j + .5) / N - .5) * SIZE)); const t = new THREE.DataTexture(a, N, N, THREE.RedFormat); t.minFilter = t.magFilter = THREE.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true; U.uMood = { value: t }; }
/** Расстояние до своей земли для дымки стройки: на телефоне считается в вершинах */
export const OWNV = p => `vOd = 1e3; if (uBuild.w > .01) for (int i = 0; i < 16; i++) vOd = min(vOd, length(${p}.xz - uOwn[i].xy) - uOwn[i].z);`;
export const GRADE = (p, u = '') => `#include <opaque_fragment>
  { ${u} float md = texture2D(uMood, ${p}.xz / ${SIZE}. + .5).r * 2. - 1., gl = max(0., -md), sn = max(0., md), lu = dot(gl_FragColor.rgb, vec3(.3, .58, .12)); vec3 cc = gl_FragColor.rgb; cc = mix(cc, lu * vec3(.86, .97, 1.04), gl * .26) * (1. - .06 * gl); cc *= mix(vec3(.93, .99, 1.1), vec3(1.045, 1.01, .94), smoothstep(.03, .5, lu)); cc = mix(vec3(lu), cc, 1. + .08 * sn) * mix(vec3(1.), vec3(1.035, 1.01, .97), sn); cc = max(cc, 0.);
    if (uBuild.w > .01) { ${FAST ? 'float od = vOd;' : `float od = 1e3; for (int i = 0; i < 16; i++) od = min(od, length(${p}.xz - uOwn[i].xy) - uOwn[i].z);`} float bd = smoothstep(-1., 13., od + 2.5 * sin(${p}.x * .23) * cos(${p}.z * .19)) * uBuild.w; float bl = dot(cc, vec3(.3, .58, .12)); cc = mix(cc, vec3(bl) * vec3(.74, .95, 1.2), ((1. - smoothstep(.0, .22, cc.r - cc.b)) * .55 + .16) * (1. - smoothstep(.12, .3, abs(cc.g - cc.r))) * uBuild.w * uNight); float fg = .5 + .25 * sin(${p}.x * .09 + uTime * .11 + 1.7 * sin(${p}.z * .06)) + .25 * sin(${p}.z * .13 - uTime * .08 + 1.4 * sin(${p}.x * .05)); cc = mix(cc, mix(vec3(.05, .078, .108), vec3(.125, .165, .205), fg) * mix(3., 1., uNight) + bl * vec3(.2, .26, .3), bd * mix(.95, .72, smoothstep(2., 11., ${p}.y - uHeroPos.y))); }
    gl_FragColor.rgb = cc; }`;
/** Есть ли у экрана сглаживание MSAA: от него зависит, как тают деревья */
const AA = { on: false }; { const g = document.createElement('canvas').getContext('webgl2', { antialias: true }); if (g) { AA.on = g.getParameter(g.SAMPLES) > 1; g.getExtension('WEBGL_lose_context')?.loseContext(); } }
export function worldMat(o = {}) {
  const m = new Std({ roughness: 1, metalness: 0, side: o.leaf ? THREE.DoubleSide : THREE.FrontSide, ...o.std });
  m.userData.u = { uTint: { value: new THREE.Color(o.tint ?? '#ffffff') }, uLit: { value: o.lit ?? 0 }, uCut: { value: 0 }, uDamage: { value: 0 }, uClean: { value: 0 }, uGhost: { value: 0 }, uTop: { value: 1e3 }, ...(o.cut && !LITE ? Rooms.uniforms() : {}) };
  m.defines = { ...(o.leaf ? { LEAFY: 1 } : {}), ...(o.pre ? { PRE: 1 } : {}), ...(o.see !== false ? { SEE_THROUGH: 1 } : {}), ...(o.cut ? { CUT_WALLS: 1, ...(LITE ? {} : { ROOMS: 1 }) } : {}), ...(o.wind ? { WINDY: 1 } : {}), ...(o.car ? { CARPAINT: 1 } : {}), ...(o.studio ? { STUDIO: 1 } : {}), ...(LITE ? { LITE: 1 } : {}) };
  if (AA.on && !o.studio && !m.transparent && (o.leaf || o.car || o.see !== false)) { m.alphaToCoverage = true; m.defines.A2C = 1; }   // плавные края листвы и таяние вместо сетки; без MSAA остаётся шум
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, m.userData.u);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
      attribute vec4 aCol; attribute float aLayer; varying vec4 vCol; varying vec3 vIC; varying vec2 vUv2; varying float vLay; varying vec3 vWorld; varying float vDepth; uniform float uTime; uniform vec4 uFoot, uWind;${FAST ? 'varying float vOd; uniform vec4 uBuild, uOwn[16];' : ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
      vCol = aCol; vUv2 = uv; vLay = aLayer; vIC = vec3(1.);
      #ifdef USE_INSTANCING_COLOR
        vIC = instanceColor.rgb;
      #endif
      #ifdef WINDY
        vec3 wp = position;
        #ifdef USE_INSTANCING
          wp = (instanceMatrix * vec4(position, 1.)).xyz;
        #endif
        float sw = aLayer > 109. ? 1. : .15; float am = clamp(position.y * .02, 0., .22) + (aLayer > 112.5 ? position.y * .22 : 0.); vec4 w0 = modelMatrix * vec4(wp, 1.);
        transformed.xz += sw * am * vec2(sin(uTime * 1.3 + w0.x * .35 + w0.z * .2) + .4 * sin(uTime * 3.7 + w0.x * 1.7), cos(uTime * 1.1 + w0.z * .4) * .7);
        #ifdef USE_INSTANCING   /* порыв бежит по полю волной и кладёт траву по ветру */
          float gu = smoothstep(.1, 1., sin(dot(w0.xz, uWind.xy) * .2 - uWind.w + sin(w0.x * .07 + w0.z * .05) * 1.4)) * uWind.z * am * sw * 2.1; mat3 wm = mat3(instanceMatrix); transformed += (vec3(uWind.x, 0., uWind.y) * wm) / max(dot(wm[1], wm[1]), .0001) * gu;
        #endif
        #ifndef LITE
          #ifdef USE_INSTANCING   /* мягкое ложится от ног героя и колёс, кора стоит */
            vec2 pd = w0.xz - uFoot.xz; float pl = length(pd), pk = (1. - smoothstep(.22, 1., pl / uFoot.w)) * smoothstep(.04, .4, position.y) * step(abs(w0.y - uFoot.y), 2.) * (abs(aLayer - 11.) < .5 || abs(aLayer - 19.) < .5 ? 0. : 1.);
            if (pk > .001) { vec3 pv = vec3(pd.x, -pl * .9, pd.y) / max(pl, .05) * .42 * pk; mat3 pm = mat3(instanceMatrix); transformed += (pv * pm) / max(dot(pm[1], pm[1]), .0001); }
          #endif
        #endif
      #endif`)
      .replace('#include <project_vertex>', `#include <project_vertex>
      { vec4 w1 = vec4(transformed, 1.);
      #ifdef USE_INSTANCING
        w1 = instanceMatrix * w1;
      #endif
      vWorld = (modelMatrix * w1).xyz; vDepth = -mvPosition.z; ${FAST ? OWNV('vWorld') : ''} }`)
      .replace('#include <color_vertex>', '');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
      precision highp sampler2DArray; uniform sampler2DArray uCol, uNrm; uniform sampler2D uLeaf; uniform sampler2D uMood; uniform float uTime, uNight, uHole, uWet, uAsh, uLit, uCut, uDamage, uClean, uGhost, uTop; uniform vec3 uHero, uHeroPos, uTint; uniform vec2 uCamDir, uBoxR, uSeason; uniform vec4 uBox, uBuild, uOwn[16];
      varying vec4 vCol; varying vec3 vIC; varying vec2 vUv2; varying float vLay; varying vec3 vWorld; varying float vDepth; ${FAST ? 'varying float vOd;' : ''} float mir = 0.;
      float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
      ${NOISE}
      ${ENV}
      #ifdef ROOMS
      ${Rooms.GLSL_U}
      #endif`)
      .replace('#include <map_fragment>', `${HOLE}
      float lay = floor(vLay + .5); vec3 vc = vCol.rgb * vCol.rgb; float ao = vCol.a; bool glow = false; vec3 emi = vec3(0.); float rgh = .92, met = 0.; vec3 tN = vec3(0., 0., 1.);
      if (lay < 99.) {
        vec3 tc = texture(uCol, vec3(vUv2, lay)${FAST ? ', -.4' : ''}).rgb; if (uClean > .01) tc = mix(tc, textureLod(uCol, vec3(vUv2, lay), 8.).rgb * 1.08, uClean);   /* ремонт: облезлый рисунок уходит, рельеф остаётся */
        tN = texture(uNrm, vec3(vUv2, lay)).xyz * 2. - 1.;
        diffuseColor.rgb = tc * vc * 1.25;
        #ifdef CARPAINT
          if (lay == 18.) { diffuseColor.rgb = tc * vc * uTint * vIC * 1.2; rgh = .38; met = .15; mir = .3; }
        #else
          diffuseColor.rgb *= uTint * vIC; if (lay == 18.) rgh = .6; if (lay == 9.) rgh = .5; if (lay == 5. || lay == 10.) { rgh = .62; met = .25; mir = .07; }
        #endif
        if (uDamage > .01) { float d = vn(vWorld.xz * .9 + vWorld.y * 1.1) * .45 + vn(vWorld.xz * 3.1 - vWorld.y * 2.7) * .3 + vn(vWorld.xz * 11. + vWorld.y * 9.) * .25; diffuseColor.rgb = mix(diffuseColor.rgb, diffuseColor.rgb * vec3(.46, .42, .38), (1. - smoothstep(uDamage * .75 - .22, uDamage * .75 + .16, d)) * .85);   /* грязь и копоть с мягким краем, а не пятна камуфляжа */ }
        #if !defined(LEAFY) && !defined(STUDIO)
        if (lay != 14. && lay != 15. && lay != 17. && lay != 11. && lay != 19.) {   // износ: потёки по стенам, мох и лужицы сверху, выбеленные места
          vec3 wn = inverseTransformDirection(normalize(vNormal), viewMatrix); float wl = 1. - smoothstep(.2, .5, abs(wn.y)), tp = smoothstep(.6, .9, wn.y), hz = dot(vWorld.xz, vec2(-wn.z, wn.x)), old = 1. - .8 * uClean;
          float st = vn(vec2(hz * 5.5, vWorld.y * .32 + vWorld.x * .02))${LITE ? '' : ' * .65 + vn(vec2(hz * 15., vWorld.y * .8)) * .35'}; diffuseColor.rgb *= mix(1., mix(.62, 1.13, smoothstep(.22, .72, st)), wl * .62 * old);
          float ms = smoothstep(.58, .76, vn(vWorld.xz * .55 + 3.) * .62 + vn(vWorld.xz * 2.7) * .26 + vn(vWorld.zx * 8.1) * .12 + (dot(tc, vec3(.33)) - .3) * .35) * tp * old; if (lay == 6. || lay == 7. || lay == 8. || lay == 3. || lay == 9.) diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.075, .1, .034) * (.7 + .7 * vn(vWorld.xz * 9.)), ms * .72 * (1. - uSeason.y)); diffuseColor.rgb *= mix(1., .86 + .28 * vn(vWorld.xz * 1.1 + vWorld.y), tp * old);
        }
        #endif
        #ifdef ROOMS
        ${Rooms.GLSL}
        #endif
        #ifndef LEAFY
          float up = max(normalize(vNormal).y, 0.); rgh = mix(rgh, rgh * .45, uWet); mir += uWet * up * .16;
        #endif
      } else if (lay < 100.5) {                                  // окно
        float on = step(1. - uLit, vCol.r) ; vec3 warm = mix(vec3(1., .56, .2), vec3(1., .72, .38), fract(vCol.r * 7.)); diffuseColor.rgb = vec3(.035, .05, .06); rgh = .12; met = .1; mir = .75; float cur = .7 + .3 * sin(vUv2.x * 40.) * step(.5, fract(vCol.r * 13.)); emi = warm * on * uNight * 1.5 * cur * (.75 + .25 * vUv2.y); diffuseColor.rgb += on * (1. - uNight) * .05; ao = 1.;
      } else if (lay < 101.5) { diffuseColor.rgb = vc * .9; emi = vc * (lay > 0. ? mix(.12, 3.2, uNight) * step(.01, uLit) : 0.); ao = 1.; }
      else if (lay < 102.5) { diffuseColor.rgb = vc * .5; emi = vc * mix(.05, 1.2, uNight) * step(.01, uLit); rgh = .4; ao = 1.; }
      else if (lay < 103.5) { diffuseColor.rgb = vc * .22; rgh = .06; met = .2; mir = .8;      // стекло кабины: насквозь виден салон
        #ifdef A2C
          cov *= .46;
        #else
          if (fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715)))) > .5) discard;
        #endif
      }
      else if (lay < 104.5) { diffuseColor.rgb = vc * .4; rgh = .08; met = .35; mir = .95; }
      else if (lay < 106.5) {                                    // хром и крашеная сталь: пыль, у битых машин ржавчина
        float sat = step(105.5, lay), d = vn(vWorld.xz * 5. + vWorld.y * 7.) * .6 + vn(vWorld.xy * 17.) * .4, ru = smoothstep(.72 - uDamage * .42, .98 - uDamage * .42, d * .7 + vn(vWorld.xy * 41. + vWorld.z * 37.) * .3) * step(.15, uDamage); diffuseColor.rgb = mix(vc * mix(.42, .8, sat) * (.82 + .3 * d), mix(vec3(.2, .095, .04), vec3(.075, .035, .02), vn(vWorld.xz * 23. + vWorld.y * 19.)) * (.6 + d), ru); rgh = mix(mix(.14, .5, sat), .9, ru); met = mix(mix(.85, .4, sat), 0., ru); mir = mix(.8, .14, sat) * (1. - ru); }
      else {                                                     // листва
        float c = lay - 110.; vec2 q = (vec2(mod(c, 2.), floor(c / 2.)) + vec2(vUv2.x, 1. - vUv2.y)) * .5; vec4 t = texture2D(uLeaf, q, c > 2.5 ? -1.5 : 0.); 
        #ifdef A2C
          float la = (t.a - .42) / max(fwidth(t.a), .02) + .5; if (la < .1) discard; cov *= min(1., la);
        #else
          if (t.a < .42) discard;
        #endif
        if (c > 2.5) { float bi = floor(vUv2.x * 9.), tall = (.5 + .5 * h21(vec2(bi, 3.))) * (1. - .5 * abs(bi - 4.) / 4.); if (abs(fract(vUv2.x * 9.) - .5 + (vUv2.y * (bi - 4.) * -.06)) > .5 * (1. - vUv2.y / tall)) discard; } diffuseColor.rgb = t.rgb * vc * uTint * vIC * 1.5; rgh = .95;
        #ifndef STUDIO
        if (c > .5 && uSeason.x > .01) {                         // осень красит листву, зима её прореживает
          float L = dot(diffuseColor.rgb, vec3(.3, .6, .1)), tw = h21(floor(vWorld.xz * .16)); vec3 g = c < 1.5 ? mix(vec3(2.3, 1.45, .25), vec3(2.2, .95, .2), tw) : c < 2.5 ? mix(vec3(2.3, .7, .22), vec3(2., 1.1, .3), tw) : vec3(1.6, 1.22, .62);
          diffuseColor.rgb = mix(diffuseColor.rgb, L * g, uSeason.x * .92); if (c < 2.5 && h21(floor(vUv2 * 11.) + floor(vWorld.xy * 2.)) < uSeason.y * .62) discard;
        }
        #endif
      }
      #ifdef PRE
        #ifdef A2C
          gl_FragColor = vec4(0., 0., 0., cov);
        #else
          gl_FragColor = vec4(0.);
        #endif
        return;
      #endif
      if (uAsh > .01 && lay < 99. || lay > 109. && uAsh > .01) { float wy = (vec4(normalize(vNormal), 0.) * viewMatrix).y; diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.19, .182, .176), uAsh * .72 * smoothstep(.35, .9, wy)); }
      #ifndef STUDIO
      #ifdef WINDY   /* травы без рисунка листа: осенью жухнут, зимой стоят соломой. Цветки и грибы своего цвета не меняют */
        if (lay < .5) { float gd = smoothstep(.0, .035, diffuseColor.g - max(diffuseColor.r, diffuseColor.b)), lu = dot(diffuseColor.rgb, vec3(.3, .6, .1)); diffuseColor.rgb = mix(diffuseColor.rgb, lu * vec3(1.75, 1.3, .66), gd * max(uSeason.x * .72, uSeason.y * .95)); }
      #endif
      if (uSeason.y > .01 && (lay < 99. || lay > 109.)) {        // снег ложится сверху, но не внутри открытого дома
        vec2 p = vWorld.xz - uBox.xy; float in1 = step(abs(p.x * uBoxR.y - p.y * uBoxR.x), uBox.z) * step(abs(p.x * uBoxR.x + p.y * uBoxR.y), uBox.w), wy = (vec4(normalize(vNormal), 0.) * viewMatrix).y;
        float k = lay > 112.5 ? .75 * smoothstep(.25, .9, vUv2.y) : smoothstep(.38, .72, wy + (vn(vWorld.xz * 1.7) - .5) * .4); diffuseColor.rgb = mix(diffuseColor.rgb, vec3(.34, .385, .46) * (.86 + .28 * vn(vWorld.xz * 5.)), k * uSeason.y * (lay > 109. ? .34 + .5 * vn(vWorld.xz * 2.3 + vWorld.y) : .93) * (1. - in1)); ao = mix(ao, 1., k * uSeason.y * .4);
      }
      #endif
      diffuseColor.rgb *= mix(.42, 1., ao);
      #ifdef CUT_WALLS
        if ((uCut > .5 || uTop < 900.) && !gl_FrontFacing) { diffuseColor.rgb = vec3(.018, .017, .016); emi = vec3(0.); }
      #endif
      if (uGhost > .01) { float gl = dot(diffuseColor.rgb, vec3(.33)); diffuseColor.rgb = mix(diffuseColor.rgb, uTint, .75); diffuseColor.rgb *= .3 + 1.6 * gl; emi += uTint * (.03 + .55 * gl + .03 * sin(uTime * 4.)); }`)
      .replace('#include <color_fragment>', '').replace('#include <roughnessmap_fragment>', 'float roughnessFactor = rgh;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor = met;')
      .replace('#include <normal_fragment_maps>', `
      if (lay < 99.) { vec3 q0 = dFdx(-vViewPosition), q1 = dFdy(-vViewPosition); vec2 s0 = dFdx(vUv2), s1 = dFdy(vUv2); vec3 q1p = cross(q1, normal), q0p = cross(normal, q0); vec3 T = q1p * s0.x + q0p * s1.x, Bt = q1p * s0.y + q0p * s1.y; float dt = max(dot(T, T), dot(Bt, Bt)); float sc = dt == 0. ? 0. : inversesqrt(dt); normal = normalize(T * tN.x * sc + Bt * tN.y * sc + normal * max(tN.z, .25)); }
      #ifdef LEAFY
        if (lay > 105.) normal = normalize(vNormal);
      #endif`)
      .replace('#include <emissivemap_fragment>', `totalEmissiveRadiance += emi;
      #if !defined(STUDIO) || !defined(LITE)
      if (mir > ${LITE ? '.2' : '.01'}) { vec3 vw = normalize(vViewPosition); float fr = pow(1. - clamp(dot(normal, vw), 0., 1.), 3.); totalEmissiveRadiance += env(inverseTransformDirection(reflect(-vw, normal), viewMatrix), vWorld) * mir * (.22 + .78 * fr) * mix(.4, 1., ao); }
      #endif
      #ifdef A2C
        diffuseColor.a = cov;
      #endif`)
      .replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse *= mix(.35, 1., ao);').replace('#include <opaque_fragment>', o.studio ? '#include <opaque_fragment>' : GRADE('vWorld'));
  };
  m.customProgramCacheKey = () => 'w' + JSON.stringify(m.defines);
  return m;
}
// тень от листвы — с вырезом по альфе
export function leafDepth() {
  const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide });
  m.onBeforeCompile = s => {
    s.uniforms.uLeaf = U.uLeaf; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aLayer; varying float vLay; varying vec2 vU;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvLay = aLayer; vU = uv;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D uLeaf; varying float vLay; varying vec2 vU;').replace('#include <map_fragment>', 'float c = floor(vLay + .5) - 110.; if (c > -.5) { vec2 q = (vec2(mod(c, 2.), floor(c / 2.)) + vec2(vU.x, 1. - vU.y)) * .5; if (texture2D(uLeaf, q).a < .42) discard; }');
  };
  return m;
}

const shared = {};
/** Листва в два захода: «вид#ip» пишет только глубину дешёвым шейдером, «вид#id» красит уже видимое. Без этого каждый пиксель кроны считался по пять раз */
/** «вид#i» — для россыпи копий, «вид#c» — для россыпи с цветом. Один материал на всех заставлял three заново искать программу при каждой смене предмета */
export function mat(kind) {
  if (shared[kind]) return shared[kind];
  const o = { prop: {}, low: { see: false }, leaf: { leaf: 1, wind: 1 }, grass: { leaf: 1, wind: 1, see: false, tint: '#a9a998' }, lit: { lit: 1 }, held: { see: false, studio: 1 }, }[kind.split('#')[0]], two = kind.split('#')[1]?.[1]; if (two === 'p') { o.pre = 1; o.std = { colorWrite: false }; } else if (two === 'd') o.std = { depthWrite: false };
  return shared[kind] = worldMat(o);
}
/** Лёгкая сетка той же вещи (kit43), если она есть: издалека и на телефоне разницы не видно */
export const light = n => (KIT[n + '_lo']?.ok ? KIT[n + '_lo'] : KIT[n])?.g;
export const depthOf = k => shared['тень' + k] ||= /leaf|grass/.test(k) ? leafDepth() : new THREE.MeshDepthMaterial();
/** Тень рисуется по огрублённой сетке: вершины ближе 5 см слиты. В карте теней точка крупнее, разницы не видно, а треугольников в разы меньше */
const rough = new WeakMap(); function coarse(g) {
  const I = g.index, P = g.attributes.position, n = P.count, cell = 1 / .05, at = new Map(), to = new Uint32Array(n), out = []; for (let i = 0; i < n; i++) { const k = (Math.round(P.getX(i) * cell) * 73856093 ^ Math.round(P.getY(i) * cell) * 19349663) * 4194304 + (Math.round(P.getZ(i) * cell) & 4194303); let v = at.get(k); if (v === undefined) at.set(k, v = i); to[i] = v; }
  for (let i = 0; i < I.count; i += 3) { const a = to[I.getX(i)], b = to[I.getX(i + 1)], c = to[I.getX(i + 2)]; if (a !== b && b !== c && a !== c) out.push(a, b, c); } return new THREE.BufferAttribute(n > 65535 ? new Uint32Array(out) : new Uint16Array(out), 1);
}
THREE.Object3D.prototype.onBeforeShadow = function (r, o, cam, sc, g) { const I = g.index; if (!I || I.count < 900 || g.groups.length || o.material.defines?.LEAFY !== undefined || g.drawRange.count !== Infinity) return; let c = rough.get(g); if (!c || c.of !== I) { c = { of: I, i: coarse(g) }; rough.set(g, c); } g.index = c.i; };
THREE.Object3D.prototype.onAfterShadow = function (r, o, cam, sc, g) { const c = rough.get(g); if (c && g.index === c.i) g.index = c.of; };

/** Отдельная деталь набора. */
export function part(name, material = mat('prop'), { cast = true, receive = true } = {}) {
  const k = KIT[name]; if (!k) throw new Error('Нет детали ' + name);
  const m = new THREE.Mesh(k.g, material); m.castShadow = cast; m.receiveShadow = receive; m.name = name; return m;
}

// ---------- свет и время суток ----------
const KEY = [   // час, солнце, небо, земля, туман, яркость солнца, яркость неба, ночь
  [0, '#a6bbea', '#6a7ea8', '#2f3444', '#101828', 1.25, 2.3, 1], [4.6, '#a6bbea', '#6a7ea8', '#2f3444', '#141d30', 1.2, 2.3, 1], [5.5, '#c8b4d8', '#7c88b0', '#3e4048', '#3a4258', 1.5, 2.35, .85], [6.4, '#ff9c78', '#b4a4cc', '#665650', '#9a8590', 3.4, 2.2, .4],
  [8.2, '#ffe0b4', '#b0c8e6', '#6a6454', '#a9bac2', 5.2, 1.95, 0], [13, '#fff0d4', '#b4cae6', '#74674f', '#b0bfc4', 5.2, 1.8, 0], [17.2, '#ffd29a', '#aebcdc', '#6a6250', '#b4ab9e', 5.1, 1.85, 0], [18.7, '#ff9a58', '#a898c0', '#645450', '#a07c70', 4., 2.0, .2], [19.7, '#ff7a52', '#9488ba', '#544c56', '#6e5464', 2.7, 2.5, .6], [21, '#a6bbea', '#7f92ba', '#454a5a', '#182034', 1.7, 3.1, 1], [24, '#a6bbea', '#7a8db6', '#404556', '#121a2a', 1.75, 3.1, 1],
].map(k => [k[0], ...k.slice(1, 5).map(c => new THREE.Color(c)), ...k.slice(5)]);
export class Sky {
  constructor(scene, shadow = 2048) {
    this.sun = new THREE.DirectionalLight('#fff', 3); const s = this.sun.shadow; this.sun.castShadow = true; s.mapSize.set(shadow, shadow); s.bias = -.0004; s.normalBias = .05; s.radius = 1.7; s.camera.near = 1; s.camera.far = 140; this.hemi = new THREE.HemisphereLight('#fff', '#444', 1);
    this.fog = scene.fog = new THREE.Fog('#999', 60, 130); scene.background = new THREE.Color('#999'); this.scene = scene; scene.add(this.sun, this.sun.target, this.hemi); this.pool = [];
    for (let i = 0; i < (LITE ? 3 : 5); i++) { const l = new THREE.PointLight('#ffb066', 0, 13, 1.6); scene.add(l); this.pool.push(l); }
  }
  /** hour 0..24, c — центр кадра, span — полуширина кадра */
  update(hour, c, span, rain = 0) {
    let i = 0; while (KEY[i + 1][0] < hour) i++; const a = KEY[i], b = KEY[i + 1], t = (hour - a[0]) / (b[0] - a[0]), f = k => a[k] + (b[k] - a[k]) * t;
    this.sun.color.lerpColors(a[1], b[1], t); this.hemi.color.lerpColors(a[2], b[2], t); this.hemi.groundColor.lerpColors(a[3], b[3], t); this.fog.color.lerpColors(a[4], b[4], t); this.scene.background.copy(this.fog.color); this.sun.intensity = f(5) * (1 - rain * .5); this.hemi.intensity = f(6) * (FAST ? 1.42 : 1.25); U.uNight.value = this.night = f(7); { const m = this.mood || 0, g = max(0, -m), s = max(0, m), w = this.night; this.sun.intensity *= 1.1 - g * .16 + s * .06; this.hemi.intensity *= .88 - g * .1 + s * .14; this.sun.color.lerp(_g.set(m < 0 ? '#c4d4dc' : '#ffdf9e'), m < 0 ? g * .55 * (1 - w) : s * .3 * (1 - w)); this.fog.color.lerp(_g.set(m < 0 ? '#3d4a4e' : '#d6cba6'), m < 0 ? g * .6 * (1 - w * .7) : s * .3 * (1 - w)); this.scene.background.copy(this.fog.color); }
    const day = this.night < .8, ang = day ? (hour - 13) / 12 * Math.PI : -.5, d = _v.set(Math.sin(ang) * .85 - .25, Math.max(.42, Math.cos(ang) * .95), .28).normalize();
    const cam = this.sun.shadow.camera, r = Math.min(this.wide ? 100 : 46, span * 1.12 + 5); if (cam.right !== r) { cam.far = this.wide ? 330 : 140; cam.left = cam.bottom = -r; cam.right = cam.top = r; cam.updateProjectionMatrix(); }
    const g = r * 2 / this.sun.shadow.mapSize.x * 4; this.sun.target.position.set(Math.round(c.x / g) * g, c.y, Math.round(c.z / g) * g); this.sun.position.copy(this.sun.target.position).addScaledVector(d, this.wide ? 170 : 70); U.uSunD.value.copy(d); U.uSky.value.copy(this.hemi.color).multiplyScalar(this.hemi.intensity * .3 * (1 - this.night * .55)); U.uGnd.value.copy(this.hemi.groundColor).multiplyScalar(this.hemi.intensity * .3); U.uSunC.value.copy(this.sun.color).multiplyScalar(this.sun.intensity * .5); this.sun.target.updateMatrixWorld();
  }
  /** Ближайшие источники получают настоящие лампы. list: [{x,y,z,color,power,flick}] */
  lamps(list, c, time) {
    const L = list.map(l => [l, (l.x - c.x) ** 2 + (l.z - c.z) ** 2 - (l.prio || 0)]).filter(q => q[1] < 1100).sort((a, b) => a[1] - b[1]);
    this.pool.forEach((p, i) => { const q = L[i]; if (!q) { p.intensity = 0; return; } const l = q[0]; p.position.set(l.x, l.y, l.z); p.color.set(l.color || '#ffb066'); p.distance = l.range || 13; p.intensity = (l.power || 26) * (l.always ? Math.max(.35, this.night) : this.night) * (l.flick ? .8 + .2 * Math.sin(time * 11 + l.x) * Math.sin(time * 7.3 + l.z) : 1); });
  }
}
const _v = new THREE.Vector3(), _g = new THREE.Color(), { max } = Math;

/** Пятна света на земле и ореолы у фонарей: настоящих ламп всего пять, а светиться должна вся улица. Пятно умножает цвет земли, а не красит её. */
export class Glow {
  constructor(scene, n = 64) {
    const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, 0, -1, 1, 0, -1, 1, 0, 1, -1, 0, 1], 3)); g.setIndex([0, 2, 1, 0, 3, 2]); this.n = n;
    this.a = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); this.c = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); g.setAttribute('aP', this.a); g.setAttribute('aC', this.c); this.g = g;
    const mk = halo => { const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: halo ? THREE.OneFactor : THREE.DstColorFactor, blendDst: THREE.OneFactor, uniforms: { uNight: U.uNight },
      vertexShader: `attribute vec4 aP, aC; varying vec2 q; varying vec4 c; uniform float uNight; void main() { q = position.xz; c = vec4(aC.rgb, 1.) * uNight; ${halo ? 'vec4 v = viewMatrix * vec4(aP.x, aP.y + aC.a, aP.z, 1.); v.xy += position.xz * vec2(1., -1.) * 1.1 * step(0., aC.a); v.z += .6; gl_Position = projectionMatrix * v;' : 'gl_Position = projectionMatrix * viewMatrix * vec4(aP.x + position.x * aP.w, aP.y + .1, aP.z + position.z * aP.w, 1.);'} }`,
      fragmentShader: `varying vec2 q; varying vec4 c; void main() { float d = 1. - min(1., length(q)); gl_FragColor = vec4(c.rgb * ${halo ? '(d * d * d * .55 + smoothstep(.86, 1., d) * .6)' : 'd * d * (3. - 2. * d)'}, 1.); }` })); m.frustumCulled = false; m.renderOrder = halo ? 6 : 1; scene.add(m); return m; }; this.m = [mk(0), mk(1)];
  }
  /** list: [{x, y — земля, z, r — радиус пятна, h — высота лампы (меньше нуля: без огонька), col, k — яркость}] */
  set(list) { const k = Math.min(this.n, list.length); for (let i = 0; i < k; i++) { const l = list[i], c = _c.set(l.col || '#ffb868').convertLinearToSRGB(); this.a.setXYZW(i, l.x, l.y, l.z, l.r); this.c.setXYZW(i, c.r * l.k, c.g * l.k, c.b * l.k, l.h); } this.a.needsUpdate = this.c.needsUpdate = true; this.g.instanceCount = k; for (const m of this.m) m.visible = k > 0 && U.uNight.value > .05; }
}
const _c = new THREE.Color();
