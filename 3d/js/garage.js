// Гараж изнутри: своя комната, подъёмник и машина на нём. Здесь ставят детали, красят и собирают новое; ремонт, бак и багажник остались в карточке машины.
import * as THREE from 'three';
import { part, mat, worldMat, KIT, U } from './gfx.js';
import { Actor } from './anim.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as Car from './car.js';

const { min, max, sin, cos, PI, random, round, hypot } = Math, $ = id => document.getElementById(id), dist = (a, b) => hypot(a.x - b.x, a.z - b.z), clamp = (v, a, b) => max(a, min(b, v));
let X, on_ = null; export const init = ctx => { X = ctx; const el = $('gar'); let p = null; el.addEventListener('pointerdown', e => { if (!e.target.closest('button,aside')) p = [e.clientX, e.clientY]; }); addEventListener('pointerup', () => p = null); el.addEventListener('pointermove', e => { if (!p || !on_) return; on_.yaw -= (e.clientX - p[0]) * .008; on_.pitch = clamp(on_.pitch + (e.clientY - p[1]) * .005, .04, .9); p = [e.clientX, e.clientY]; on_.go = null; }); };
export const on = () => !!on_;

// ---------- где стоит гараж и сколько в нём мест ----------
export const list = () => X.W.buildings.filter(b => /^(garage|carserv)$/.test(b.type) && b.owner === 'me');
const lots = () => X.placed.filter(o => o.p.id === 'parking');
/** Мест для машин: два в гараже и по одному за уровень, два на каждой стоянке */
export const places = () => list().reduce((n, b) => n + 1 + (R.S.b[b.id]?.l || 1), 0) + lots().length * 2;
const nearest = (L, c) => L.map(b => [b, dist(b, c)]).sort((a, b) => a[1] - b[1])[0] || [];
export const reach = c => (nearest(list(), c)[1] ?? 1e9) < 48;
/** Цена: материалы на сборку, поправка на состояние и навешенные детали */
export const price = c => { const M = D.CARS[c.t], v = L => Object.entries(L || {}).reduce((a, [k, n]) => a + (D.ITEMS[k]?.p || 1) * n, 0); return round((v(M.make || { scrap: 45, parts: 14 }) * (.15 + c.hp / 100 * .75) + Object.keys(c.up || {}).reduce((a, k) => a + v(D.MODS[k]?.cost) * .5, 0))); };
export const cars = () => R.S.cars.filter(reach);
/** Свободное место у ворот: сперва размеченная стоянка, потом площадка перед гаражом */
export function berth(b = list()[0]) {
  if (!b) return null; const busy = p => R.S.cars.some(c => c !== Car.car?.s && dist(c, p) < 2.6);
  for (const o of lots()) for (const s of [-1.5, 1.5]) { const p = { x: o.x + cos(o.p.a) * s, z: o.z - sin(o.p.a) * s, a: o.p.a }; if (!busy(p)) return p; }
  const d = b.doors[0].out, f = Math.atan2(d.x - b.x, d.z - b.z); for (let i = 0; i < 60; i++) { const a = f + (i % 2 ? 1 : -1) * i * .06, r = 4 + (i >> 2) * .8, p = { x: d.x + sin(a) * r, z: d.z + cos(a) * r, a }; const q = { ...p }; if (X.W.buildingAt(p.x, p.z, 2.4) || X.W.collide(q, 1.9) || X.W.inLake(p.x, p.z) || busy(p)) continue; return p; } return null;
}

// ---------- разделы ----------
const TABS = { nose: ['Бампер', ['ram', 'bull', 'winch', 'flame', 'skull', 'spoil']], side: ['Борта', ['plate', 'heavy', 'step', 'saw', 'cage', 'grid']], roof: ['Крыша', ['rack', 'gun', 'auto', 'mini', 'rocket', 'lights', 'loud', 'solar', 'tent']], heart: ['Мотор', ['engine', 'super', 'nitro', 'scoop', 'exh', 'snork', 'tank']], feet: ['Колёса', ['wheels', 'lift', 'chain', 'blade', 'spike', 'spare']], paint: ['Краска', []], make: ['Собрать', []] };
/** Откуда смотреть на раздел: поворот, наклон, расстояние, высота, подъём машины */
const EYE = { nose: [.45, .16, 5.2, .8, 0], side: [1.25, .16, 5.6, .9, 0], roof: [.7, .55, 5.6, 1.5, 0], heart: [.5, .42, 4.4, 1.05, .1], feet: [.95, .06, 5, 1.1, 1.05], paint: [.8, .2, 6.6, .9, 0], make: [.7, .3, 7, .8, 0] };
export const fits = (c, k) => !!D.MODS[k] && (!D.CARS[c.t].foot || k === 'x') && (!/^(moto|quad)$/.test(c.t) || /tank|engine|wheels/.test(k)) && (c.t !== 'dozer' || /tank|engine|cage|lights/.test(k)) && (KIT['car_' + c.t]?.mt || !NEW.test(k));
/** Новым деталям нужны мерки кузова (mt), у багги и трактора их нет */
const NEW = /^(winch|step|nitro|super|solar|tent|saw|chain|skull|lift)$/;

// ---------- вход и выход ----------
export function open(car, tab = 'nose') {
  if (!list().length) return X.ui.msg('Нужен свой гараж: займи готовый или построй в посёлке', 'bad'); if (X.hero.car) { if (reach(X.hero.car)) car = Car.towing() || X.hero.car; Car.leave(); } X.ui.close();
  const L = cars(), g = on_ = { sc: scene(), i: max(0, L.indexOf(car)), tab: L.length ? tab : 'make', yaw: .7, pitch: .25, d: 7.4, y: .9, lift: 0, up: 0, t: 0, go: null, rig: null, fx: [], cam: new THREE.PerspectiveCamera(40, 1, .1, 60) };
  const f = R.S.folk.find(f => f.job === 'craft' && f.pro === 'mech') || R.S.folk.find(f => f.job === 'craft'); if (f) try { g.man = new Actor(f.model || f.m || 'hero_m', f.look || {}); g.man.obj.position.set(-2.6, 0, -3.4); g.man.obj.rotation.y = PI; g.man.move('Gather', .7); g.sc.add(g.man.obj); g.name = f.n; } catch { g.man = null; }
  seat(); eye(true); draw(); $('gar').hidden = false; X.snd('swing');
}
export function close() { const g = on_; if (!g) return; g.rig?.m.dispose(); g.man?.dispose(); on_ = null; $('gar').hidden = true; }
let room = null; function scene() {
  if (room) { for (const o of [...room.children]) if (o.userData.tmp) o.removeFromParent(); return room; } const s = room = new THREE.Scene(); s.background = new THREE.Color('#0b0e10'); const put = (n, m) => { const o = part(n, m); s.add(o); return o; }; put('gar_room', worldMat({ see: false, lit: 1 })); s.post = [-1, 0, 1].map(k => { const o = part('gar_lift', mat('held')), G = o.geometry.clone(), I = G.index, P = G.attributes.position, L = []; for (let i = 0; i < I.count; i += 3) { const x = P.getX(I.getX(i)); if ((x < -1.2 ? -1 : x > 1.2 ? 1 : 0) === k) L.push(I.getX(i), I.getX(i + 1), I.getX(i + 2)); } G.setIndex(L); o.geometry = G; o.position.z = -.1; s.add(o); return o; }); s.arm = put('gar_arm', mat('held'));
  s.add(new THREE.HemisphereLight('#cfdbe6', '#4a4036', 1.25)); const l = new THREE.DirectionalLight('#ffe6c2', 2.6); l.position.set(3.2, 7, 4.5); l.castShadow = true; Object.assign(l.shadow.camera, { left: -7, right: 7, top: 7, bottom: -7, near: 1, far: 18 }); l.shadow.mapSize.set(1024, 1024); l.shadow.bias = -.0006; l.shadow.normalBias = .03; s.add(l, l.target); const p = new THREE.PointLight('#ff9440', 14, 9, 1.8); p.position.set(-.2, 3.4, -3.9); s.add(p); return s;
}
/** Машина въезжает на подъёмник */
function seat() { const g = on_, c = cars()[g.i]; if (g.rig) { g.rig.g.removeFromParent(); g.rig.m.dispose(); } g.rig = null; g.car = c || null; if (!c) return; const q = g.rig = Car.model(c); q.m.userData.u.uDamage.value = max(0, .85 - c.hp / 110); q.g.userData.tmp = 1; q.g.rotation.set(0, 0, 0); g.sc.add(q.g); Car.fine(q, true); Car.fetchFine(c.t).then(() => { if (on_ === g && g.rig === q) Car.fine(q, true); }); }
function eye(now) { const g = on_, e = EYE[g.tab], k = g.rig ? clamp(g.rig.k.L / 4.4, .62, 1.35) : 1; g.go = [e[0], e[1], e[2] * k + .6, e[3], 0]; g.lift = g.rig && !D.CARS[g.car.t].foot ? e[4] : 0; if (now) { [g.yaw, g.pitch, g.d, g.y] = g.go; g.yaw += .8; g.d += 1.6; } }
const PIC = { spare: 'spare', wheels: 'wheel', engine: 'parts', tank: 'fuel' };
function draw() {
  const g = on_, { btn, cost, img, esc } = X.ui, L = cars(), c = g.car, T = c && Car.stat(c), M = c && D.CARS[c.t], T2 = c && g.sel && fits(c, g.sel) && Car.lvl(c, g.sel) < 3 ? Car.stat({ ...c, up: { ...c.up, [g.sel]: Car.lvl(c, g.sel) + 1 } }) : null, bar = (n, v, k, v2, k2) => `<div class="meter"><span>${n}<b>${T2 && v2 !== v ? `${v.replace(/ .*/, '')} <s>→ ${v2}</s>` : v}</b></span><i class="bar">${T2 ? `<s style="transform:scaleX(${min(1, max(k, k2))})" class="${k2 < k ? 'b' : ''}"></s>` : ''}<u style="transform:scaleX(${min(1, T2 ? min(k, k2) : k)})"></u></i></div>`;
  /** Карточка детали: вид следующей ступени, что даст, цена */
  const fx = (k, l) => Object.entries(D.FX[k] || {}).map(([f, x]) => { const v = f === 'bag' || f === 'tank' ? round(x * Car.EFF[l]) : round(((1 + x) ** Car.EFF[l] - 1) * 100), good = f === 'hard' || f === 'use' ? v < 0 : v > 0; return `<i class="${good ? 'g' : 'b'}">${D.MODN[f]} ${v > 0 ? '+' : '−'}${Math.abs(v)}${f === 'bag' ? ' кг' : f === 'tank' ? ' л' : '%'}</i>`; }).join('');
  const pic = (k, l) => { const n = k === 'engine' ? 'u_mot' + max(1, l) : k === 'wheels' ? 'hd_wheel_mud' + (l > 1 ? l : '') : 'u_' + k + (l > 1 ? l : ''); return KIT[n] ? img(n) : KIT['m_' + k] ? img('m_' + k) : img(PIC[k] || 'parts'); };
  const row = k => { const m = D.MODS[k], l = Car.lvl(c, k), own = [3, 2, 1].find(q => R.S.d.kit?.[Car.kitKey(k, q)] > 0), lock = m.tech && !C.tech(m.tech), sel = g.sel === k, next = l && l < 3, why = next && Car.upWhy(c, k), uc = next && Car.upCost(k, l);
    return `<div class="row mod ${l ? 'on' : ''} ${sel ? 'sel' : ''}" data-a="g-sel:${k}">${pic(k, sel && next ? l + 1 : l || own || 1)}<div><b>${m.n}</b><span class="pips">${[1, 2, 3].map(q => `<u class="${q <= l ? 'f' : ''}"></u>`).join('')}<em>${l ? 'ступень ' + l : own ? `на складе, ступень ${own}` : 'не стоит'}</em></span><p class="fx">${fx(k, l || own || 1) || m.t}</p>${sel ? `<p>${m.t}</p>${next ? `<p class="fx nx">Ступень ${l + 1}: ${fx(k, l + 1) || 'сильнее и страшнее на вид'}</p>${cost(uc)}` : l ? '' : own ? '' : cost(m.cost)}` : ''}</div>
      ${sel ? `<div class="mb">${lock && !l ? `<em class="lock">${D.TECH[m.tech].n}</em>` : l ? btn('g-mod:' + k, 'Снять') : btn('g-mod:' + k, 'Поставить', 'pri', !own && !R.has(m.cost))}${next ? why ? `<em class="lock">${why}</em>` : btn('g-up:' + k, `Улучшить до ${l + 1}`, 'pri', !R.has(uc)) : ''}</div>` : ''}</div>`; };
  const body = g.tab === 'make' ? `<p class="note">Занято мест: ${L.length} из ${places()}. Ещё места дают стоянка и уровень гаража.</p><div class="list one">${Object.entries(D.CARS).filter(([, m]) => m.make).map(([k, m]) => `<div class="row">${img('car_' + k)}<div><b>${m.n}</b><p>${m.t}</p>${cost(m.make)}</div>${m.tech && !C.tech(m.tech) ? `<em class="lock">${D.TECH[m.tech].n}</em>` : btn('g-make:' + k, 'Собрать', 'pri', !R.has(m.make))}</div>`).join('')}</div>`
    : g.tab === 'paint' ? `<div class="sws">${D.PAINT.map((p, n) => `<button class="sw ${(c.col || '') === p ? 'on' : ''}" style="background:${p || 'linear-gradient(135deg,#ddd 45%,#777 55%)'}" data-a="g-col:${n}" aria-label="Цвет ${n + 1}"></button>`).join('')}</div>`
      : `<div class="list one">${TABS[g.tab][1].filter(k => fits(c, k)).map(row).join('') || '<p class="note">Сюда ничего не прикрутить. Это велосипед, а не крейсер.</p>'}</div>`;
  $('gar').querySelector('aside').innerHTML = `<header><button data-a="g-go:-1" aria-label="Предыдущая машина" ${L.length < 2 ? 'disabled' : ''}>‹</button><div><b>${c ? esc(M.n) : 'Подъёмник свободен'}</b><span>${c ? `${g.i + 1} из ${L.length}. Мест в машине: ${M.seats || 5}` : 'Подгони машину к воротам или собери новую'}</span></div><button data-a="g-go:1" aria-label="Следующая машина" ${L.length < 2 ? 'disabled' : ''}>›</button></header>
    ${c ? `<div class="meters">${[['Скорость', t => round(t.v * 3.6) + ' км/ч', t => t.v / 34], ['Бездорожье', t => round(t.off * 3.6) + ' км/ч', t => t.off / 30], ['Прочность', t => round(100 - t.hard * 50) + '%', t => 1 - t.hard / 2], ['Груз', t => t.bag + ' кг', t => t.bag / 320], ['Удар', t => '×' + t.ram.toFixed(1).replace('.', ','), t => t.ram / 4], ['Бак', t => t.tank + ' л', t => t.tank / 150]].map(([n, v, k]) => bar(n, v(T), k(T), T2 && v(T2), T2 && k(T2))).join('')}</div>` : ''}<div class="up">${body}</div>${c && c.t !== 'uaz' ? `<div class="more">${btn('g-share', c.sh ? 'Забрать у посёлка' : 'Отдать посёлку')}${btn('g-sell', `Продать соседям, от ${price(c)} жет.`)}</div>` : ''}`;
  $('gar').querySelector('.tags').innerHTML = Object.entries(TABS).filter(([k]) => c || k === 'make').map(([k, [n]]) => `<button data-a="g-tab:${k}" class="${k === g.tab ? 'on' : ''}">${n}</button>`).join('');
}
/** Искры из-под инструмента */
function sparks(x, y, z, n = 26) { const g = on_, P = new Float32Array(n * 3), V = []; for (let i = 0; i < n; i++) { P.set([x, y, z], i * 3); V.push([(random() - .5) * 4, 1 + random() * 3, (random() - .5) * 4]); } const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.BufferAttribute(P, 3)); const m = new THREE.Points(b, sparks.m ||= new THREE.PointsMaterial({ color: '#ffc060', size: .045 })); m.userData.tmp = 1; m.frustumCulled = false; g.sc.add(m); g.fx.push({ m, V, t: 0 }); }
export const acts = {
  garage: i => open(R.S.cars[+i]), 'g-x': close, 'g-tab': t => { on_.tab = t; on_.sel = null; eye(); draw(); }, 'g-sel': k => { const g = on_; g.sel = g.sel === k ? null : k; draw(); }, 'g-go': d => { const g = on_, n = cars().length; g.i = (g.i + +d + n) % n; seat(); eye(); draw(); },
  'g-up': k => acts['g-mod'](k, 1), 'g-mod': (k, up) => { const g = on_, had = up ? 0 : g.car.up?.[k], was = Car.lvl(g.car, k); up ? Car.raise(R.S.cars.indexOf(g.car), k) : Car.mod(R.S.cars.indexOf(g.car), k); if (Car.lvl(g.car, k) === was) return; const y = g.up; seat(); g.up = y; const N = []; if (!had) g.rig.g.traverse(o => { if (o.name === 'm_' + k || k === 'wheels' && /^wheel/.test(o.name)) N.push([o, o.position.clone()]); }); g.pop = { L: N, t: 0 }; const p = N[0]?.[0].getWorldPosition(new THREE.Vector3()) || new THREE.Vector3(0, 1, g.rig.k.L / 2 - .6); sparks(p.x, p.y + y + .2, p.z); draw(); },
  'g-col': n => { const g = on_, y = g.up; Car.paint(R.S.cars.indexOf(g.car), +n); seat(); g.up = y; X.snd('flame', .25); draw(); },
  'g-make': k => { const c = Car.make(k); if (!c) return; const g = on_; g.i = max(0, cars().indexOf(c)); g.tab = 'paint'; seat(); eye(); sparks(0, 1, 0, 60); draw(); },
  'g-sell': () => { const c = on_.car, p = price(c), L = Object.keys(D.FACTIONS).filter(k => R.S.rel[k] > -10); close(); if (!L.length) return X.ui.msg('Со всеми поругался. Продавать некому', 'bad'); X.ui.dialog(D.CARS[c.t].n, `Состояние ${round(c.hp)}%. Битую возьмут на запчасти, целую сами будут водить. Друзьям положена скидка, зато они её запомнят.`, [...L.map(k => { const v = round(p * (1 + (k.length % 3) * .06)); return [`${C.who(k).n}: ${v} жет.`, () => { if (!R.S.cars.includes(c)) return; R.S.cars.splice(R.S.cars.indexOf(c), 1); for (const [q, n] of Object.entries(c.box || {})) R.add(q, n); Car.enter(); R.S.stock.tokens = (R.S.stock.tokens || 0) + v; R.S.rel[k] = min(100, R.S.rel[k] + (c.hp > 60 ? 6 : 2)); X.snd('good'); X.ui.msg(`Продано. На склад легло ${v} жетонов`, 'good'); R.H.sync(); }]; }), ['Оставить себе']]); },
  'g-share': () => { const c = on_.car; c.sh = c.sh ? 0 : 1; X.ui.msg(c.sh ? `${D.CARS[c.t].n}: теперь машина общая, люди возят на ней грузы` : 'Машина снова только твоя', 'good'); draw(); },
};
/** Кадр гаража вместо кадра мира */
export function frame(r, dt) {
  const g = on_; g.t += dt; const w = innerWidth, h = innerHeight, up = h > w, side = $('gar').querySelector('aside').getBoundingClientRect(); if (g.go) { const k = 1 - Math.exp(-dt * 3.4); ['yaw', 'pitch', 'd', 'y'].forEach((n, i) => g[n] += (g.go[i] - g[n]) * k); }
  g.up += (g.lift - g.up) * (1 - Math.exp(-dt * 2.6)); g.sc.arm.position.y = .06 + g.up; g.sc.arm.visible = !!g.rig && !D.CARS[g.car.t].foot && !g.rig.k.moto; if (g.rig) { g.rig.g.position.y = g.up + .008; for (const q of g.rig.wheels) q.w.rotation.x = g.up > .2 ? g.t * .3 : 0; }
  if (g.rig) { const q = g.rig, open = g.tab === 'heart' && q.hd && q.lid ? /van|bus|ambul|ice/.test(q.s.t) ? .9 : 1.05 : 0; g.lid = (g.lid || 0) + (open - (g.lid || 0)) * (1 - Math.exp(-dt * 4)); q.hood.rotation.x = -g.lid; if (q.eng) q.eng.visible = g.lid > .15; }
  if (g.pop) { const k = min(1, (g.pop.t += dt) / .5), e = 1 - (1 - k) ** 3; for (const [o, p] of g.pop.L) o.position.set(p.x + sign(p.x) * (1 - e) * .9, p.y + (1 - e) * .7, p.z + (1 - e) * .3); if (k >= 1) { g.pop = null; X.snd('chop'); } }
  for (const f of [...g.fx]) { f.t += dt; const P = f.m.geometry.attributes.position; for (let i = 0; i < f.V.length; i++) { f.V[i][1] -= 9 * dt; P.setXYZ(i, P.getX(i) + f.V[i][0] * dt, max(.02, P.getY(i) + f.V[i][1] * dt), P.getZ(i) + f.V[i][2] * dt); } P.needsUpdate = true; if (f.t > .8) { f.m.removeFromParent(); f.m.geometry.dispose(); g.fx.splice(g.fx.indexOf(f), 1); } } g.man?.update(dt);
  g.yaw = clamp(g.yaw, -2.2, 2.2); { const [l, m, p] = g.sc.post, a = sin(g.yaw); l.visible = a > -.3; p.visible = a < .3; m.visible = l.visible && p.visible; } const y = g.y + g.up * .6, c = g.cam; c.position.set(clamp(sin(g.yaw) * cos(g.pitch) * g.d, -4.7, 4.7), max(.25, y + sin(g.pitch) * g.d), cos(g.yaw) * cos(g.pitch) * g.d); c.lookAt(0, y, 0); c.fov = up ? 58 : 40; c.aspect = w / h; c.setViewOffset(w, h, up ? 0 : side.width / 2, up ? side.height / 2 : 0, w, h); c.updateProjectionMatrix(); c.updateMatrixWorld(); g.sc.updateMatrixWorld();
  const was = [U.uNight.value, U.uWet.value, U.uAsh.value, U.uSeason.value.x, U.uSeason.value.y, U.uBuild.value.w, U.uHole.value]; U.uNight.value = .55; U.uWet.value = U.uAsh.value = U.uBuild.value.w = U.uHole.value = 0; U.uSeason.value.set(0, 0); const e = r.toneMappingExposure, m = r.shadowMap; r.toneMappingExposure = 1.05; if (m.autoUpdate === false) m.needsUpdate = true; r.render(g.sc, c); r.toneMappingExposure = e;[U.uNight.value, U.uWet.value, U.uAsh.value] = was; U.uSeason.value.set(was[3], was[4]); U.uBuild.value.w = was[5]; U.uHole.value = was[6];
}
const sign = v => v < -.05 ? -1 : v > .05 ? 1 : 0;
export function near(cand, f) { for (const b of list()) { const d = dist(b.doors[0].out, f); if (d < 2.6) cand(d + .2, { t: 'В гараж', x: b.doors[0].out.x, z: b.doors[0].out.z, do: () => open(Car.rigs.map(q => q.s).filter(reach).sort((a, c) => dist(a, X.hero) - dist(c, X.hero))[0]) }); } }
/** За рулём у ворот: загнать машину внутрь */
export const gate = c => list().some(b => dist(b.doors[0].out, c) < 8);
