// Проверка телефона: прогулка по двенадцати местам и отчёт картинкой. Идёт на отдельном пробном мире (адрес ?bench), сохранение не трогает.
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';

const { round, max, min, sin, cos, hypot } = Math, wait = ms => new Promise(f => setTimeout(f, ms)), $ = id => document.getElementById(id); let P;
const LOOK = { hair: 'hair_short', hairColor: '#5a3a24', jacket: '#4a6a94', pants: '#5a5a60', skin: '#ffffff' };
const go = (x, z, h, t) => { Object.assign(P.hero, { x, z, cx: undefined, car: null, busy: 0, cd: 0 }); P.S.h.x = x; P.S.h.z = z; P.view.want = P.view.h = h; P.S.t = t; P.S.h.hp = 100; P.S.d.ash.at = 1e6; W.stream(x, z, 120, 1); };
const clear = () => { while (P.foes.length) P.foes.pop().A.dispose(); };
/** Посёлок у хижины на n жителей: дома, костёр, цеха */
function town(n) {
  const S = P.S; for (const k in D.ITEMS) S.stock[k] = 300; S.b.hut.o = 'me'; S.d.home = 'hut'; S.d.town = 1; const put = (id, x, z) => { if (S.put.some(p => p.x === x && p.z === z)) return; const p = { id, x, z, a: 0, hp: 100 }; S.put.push(p); P.Pl.addPlaced(p); };
  for (const [id, x, z] of [['fire', -128, -106], ['storage', -134, -100], ['workbench', -116, -104], ['tent', -140, -108], ['farm', -146, -98], ['well', -122, -96], ['tower', -106, -100], ['lumber', -150, -114], ['sawmill', -112, -92], ['mill', -138, -90]]) put(id, x, z);
  if (n > 15) for (const [t, x, z] of [['house', -160, -96], ['izba', -152, -78], ['brickhouse', -134, -72], ['mansard', -114, -76], ['hall', -96, -88]]) { const id = 'my' + t; if (S.b[id]) continue; S.built.push([id, t, x, z, 0, 'me']); S.b[id] = { o: 'me', l: 3, c: 90, k: [] }; P.Pl.addHouse(S.built.at(-1)); }
  if (S.folk.length < n) S.folk.push(...R.newcomers(n - S.folk.length)); S.folk.forEach((f, i) => f.job = ['craft', 'wood', 'farm', 'haul', 'guard', 'craft'][i % 6]); P.sync();
}
export const use = p => { P = p; };
export const SCENES = [
  ['Поляна у хижины', () => go(-121, -108, 20, 11)], ['Густой лес', () => go(-214, -60, 22, 14)], ['Деревня, 10 жителей', () => { town(10); go(-128, -100, 22, 10); }], ['Деревня, 50 жителей', () => { town(50); go(-130, -92, 26, 15); }],
  ['Центр Северска', () => go(100, 24, 24, 13)], ['Новый Северск, ночь', () => go(360, 24, 26, 23)],
  ['Драка, 15 мертвецов', () => { go(60, 24, 16, 12); for (let i = 0; i < 15; i++) P.spawn(P.hero.x + sin(i) * (4 + i * .4), P.hero.z + cos(i) * (4 + i * .4), ['zombie_m', 'zombie_f', 'zombie_b'][i % 3]); }, () => { P.S.h.hp = 100; P.attack(); }],
  ['Дорога на скорости', () => { go(-190, 57, 26, 12); const s = { t: 'uaz', x: -190, z: 57, a: 1.6, hp: 100, fuel: 40, col: '', up: {} }; P.S.cars.push(s); P.Car.refit(s); P.hero.x = s.x; P.hero.z = s.z; P.Car.step(0); P.Car.sit(); }, (t, f) => { P.keys.KeyW = 1; if (f > .97) P.keys.KeyW = 0; }],
  ['Вид «Деревня»', () => { P.keys.KeyW = 0; P.Car.leave?.(); go(-128, -100, 22, 12); P.Village.open(); }, null, () => P.Village.acts['v-x']?.()],
  ['Комната', () => { const b = P.G.building('hut'); go(b.x + .6, b.z + .6, 10, 12); }], ['Пеплопад', () => { go(-100, -40, 22, 13); Object.assign(P.S.d.ash, { at: P.S.day * 24 + P.S.t - .1, len: 6, w: 1 }); }], ['Глобус', () => P.Earth.open?.(), null, () => P.Earth.close?.()],
];
const pct = (L, k) => L[min(L.length - 1, L.length * k | 0)] || 0;
export async function run(p, secs = 4) {
  P = p; Storage.prototype.setItem = () => { }; const r = P.r, gl = r.getContext(), ext = gl.getExtension('EXT_disjoint_timer_query_webgl2'), out = [], box = document.createElement('div'); box.id = 'bench'; document.body.append(box); const say = t => box.textContent = t; say('Готовлю прогулку…');
  await P.G.ready(); P.G.begin({ name: 'Замер', model: 'hero_m', origin: 'hunter', look: LOOK }); P.Cine.stop?.(1); const S = P.S; S.d.tut.off = 1; S.d.evn = S.raid = 1e9; S.d.sg.did = ['pocket', 'parents', 'efim', 'mole', 'night', 'flat', 'meat', 'door', 'trade', 'farewell']; S.notes = Object.keys(D.NOTES); R.H.later = () => { };
  let rec = null; const Q = [], real = r.render.bind(r); P.G.probe = (raw, a, b) => { if (rec) { rec.f.push(raw); rec.s.push(a); rec.d.push(b); rec.calls = max(rec.calls, r.info.render.calls); rec.tris = max(rec.tris, r.info.render.triangles); } };
  if (ext) r.render = (...a) => { if (!rec || gl.getParameter(gl.FRAMEBUFFER_BINDING) || Q.length > 40) return real(...a); const q = gl.createQuery(); gl.beginQuery(ext.TIME_ELAPSED_EXT, q); real(...a); gl.endQuery(ext.TIME_ELAPSED_EXT); Q.push([q, rec]); };
  const drain = () => { for (let i = Q.length; i--;) { const [q, to] = Q[i]; if (!gl.getQueryParameter(q, gl.QUERY_RESULT_AVAILABLE)) continue; if (!gl.getParameter(ext.GPU_DISJOINT_EXT)) to.g.push(gl.getQueryParameter(q, gl.QUERY_RESULT) / 1e6); gl.deleteQuery(q); Q.splice(i, 1); } };
  for (const [i, [n, on, tick, off]] of SCENES.entries()) {
    say(`${i + 1} из ${SCENES.length}: ${n}`); clear(); P.ui.close(); if (!$('dlg').hidden) $('dlg').hidden = true; try { on(); } catch (e) { out.push({ n, err: e.message }); continue; } await wait(1400); $('dlg').hidden = true; const me = rec = { n, f: [], s: [], d: [], g: [], calls: 0, tris: 0 }, t0 = performance.now();
    for (;;) { const t = (performance.now() - t0) / 1000; if (t > secs) break; tick?.(t, t / secs); drain(); await wait(60); } rec = null; await wait(150); drain(); off?.();
    const s = L => [...L].sort((a, b) => a - b), f = s(me.f), sum = f.reduce((a, b) => a + b, 0); out.push({ n, fps: round(f.length / sum * 1000), low: round(1000 / max(1, pct(f, .97))), worst: round(f.at(-1) || 0), step: +pct(s(me.s), .5).toFixed(1), draw: +pct(s(me.d), .5).toFixed(1), gpu: me.g.length ? +pct(s(me.g), .5).toFixed(1) : null, calls: me.calls, tris: round(me.tris / 1000), mem: performance.memory ? round(performance.memory.usedJSHeapSize / 1e6) : null });
  }
  r.render = real; P.G.probe = null; const x = gl.getExtension('WEBGL_debug_renderer_info'), info = { gpu: String(gl.getParameter(x ? x.UNMASKED_RENDERER_WEBGL : gl.RENDERER)).replace(/ANGLE \(|, Direct3D.*|\)$/g, '').slice(0, 44), size: `${innerWidth}×${innerHeight}, точек ${r.domElement.width}×${r.domElement.height}`, q: ['экономная', 'обычная', 'высокая'][P.G.q()], cores: navigator.hardwareConcurrency, ram: navigator.deviceMemory };
  window.BENCH = { info, out }; show(box, info, out); return window.BENCH;
}
/** Что держит кадр: расчёт, видеокарта или ничего */
export const brake = o => o.err ? 'не удалось' : o.fps >= 55 ? 'запас есть' : (o.gpu ?? 0) > (o.step + o.draw) * 1.15 ? 'видеокарта' : o.step > o.draw ? 'расчёт мира' : o.gpu == null && o.step + o.draw < 1000 / o.fps * .55 ? 'видеокарта' : 'подготовка кадра';
function show(box, info, out) {
  const w = 1000, h = 170 + out.length * 42, c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), F = (s, b) => g.font = `${b ? 700 : 400} ${s}px Game, sans-serif`, T = (t, x, y, k = '#f1ebe7', a = 'left') => { g.fillStyle = k; g.textAlign = a; g.fillText(t, x, y); }; g.fillStyle = '#1a1c1e'; g.fillRect(0, 0, w, h);
  const good = out.filter(o => o.fps), bad = good.reduce((a, o) => o.fps < a.fps ? o : a, good[0]), avg = round(good.reduce((a, o) => a + o.fps, 0) / good.length); F(34, 1); T('Мертвоград: проверка телефона', 28, 48); F(20); T(`${info.gpu}, экран ${info.size}, графика ${info.q}`, 28, 80, '#bdb6ae'); F(24, 1); T(`В среднем ${avg} кадров. Тяжелее всего: ${bad.n.toLowerCase()}, ${bad.fps}`, 28, 116, avg >= 40 ? '#9dcb6c' : '#ffb24a');
  if (avg < 32 && info.q !== 'экономная') { F(18); T('Совет: «Меню → Графика», поставь ступень ниже', 972, 48, '#ffb24a', 'right'); }
  out.forEach((o, i) => { const y = 158 + i * 42; F(21); T(o.n, 28, y); if (o.err) return T('не открылось: ' + o.err.slice(0, 40), 300, y, '#ff7a5a'); g.fillStyle = '#34383b'; g.fillRect(290, y - 16, 330, 18); g.fillStyle = o.fps >= 50 ? '#7fae52' : o.fps >= 30 ? '#e0a23a' : '#d8523a'; g.fillRect(290, y - 16, 330 * min(1, o.fps / 60), 18); F(21, 1); T(o.fps, 670, y, '#fff', 'right'); F(17); T(`худшие ${o.low}`, 690, y, '#bdb6ae'); T(brake(o), 972, y, '#bdb6ae', 'right'); });
  const url = c.toDataURL('image/png'), txt = [`${info.gpu}; ${info.size}; графика ${info.q}; ядер ${info.cores}; память ${info.ram ?? '?'} ГБ`, ...out.map(o => o.err ? `${o.n}: ${o.err}` : `${o.n}: ${o.fps} (худшие ${o.low}, рывок ${o.worst} мс), расчёт ${o.step}, кадр ${o.draw}, видео ${o.gpu ?? '?'} мс, вызовов ${o.calls}, граней ${o.tris} тыс., память ${o.mem ?? '?'} МБ`)].join('\n');
  box.className = 'done'; box.innerHTML = '<img alt="Отчёт о скорости"><div><button>Скопировать цифры</button><a class="b" download="mertvograd-telefon.png">Сохранить картинку</a><button>Вернуться в игру</button></div>'; box.querySelector('img').src = box.querySelector('a').href = url; const [a, b] = box.querySelectorAll('button');
  a.onclick = () => navigator.clipboard.writeText(txt).then(() => a.textContent = 'Скопировано', () => { const e = document.createElement('textarea'); e.value = txt; box.append(e); e.select(); }); b.onclick = () => location.replace(location.pathname);
}
