// «Пепел» — логика, интерфейс, ввод, сохранения.
import * as D from './data.js';
import { genWorld, idx, inMap, T, district, inCity } from './world.js';
import * as R from './render.js';
const { N, DAY } = D;
const $ = id => document.getElementById(id);
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const fl = Math.floor;
const esc = s => String(s).replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');

// ---------- экран ----------
const cv = $('cv'), ctx = cv.getContext('2d'), lc = document.createElement('canvas'), lx = lc.getContext('2d');
let W = 0, H = 0, DPR = 1, BZ = 1;
function resize() { DPR = Math.min(2, devicePixelRatio || 1); W = innerWidth; H = innerHeight; cv.width = lc.width = W * DPR | 0; cv.height = lc.height = H * DPR | 0; BZ = clamp(H / 290, .9, 2.2); }
addEventListener('resize', resize); resize();

// ---------- звук ----------
let AC = null;
function sfx(type) {
  try {
    AC = AC || new (window.AudioContext || window.webkitAudioContext)();
    const o = AC.createOscillator(), g = AC.createGain(), t = AC.currentTime;
    const P = { hit: [140, 60, .12, 'square', .07], swing: [500, 200, .07, 'triangle', .05], chop: [320, 180, .08, 'triangle', .09], shot: [900, 80, .15, 'sawtooth', .1], pick: [600, 900, .1, 'sine', .07], groan: [90, 70, .5, 'sawtooth', .025], hurt: [220, 110, .2, 'square', .09], lvl: [400, 1200, .35, 'sine', .09] }[type];
    o.type = P[3]; o.frequency.setValueAtTime(P[0], t); o.frequency.exponentialRampToValueAtTime(P[1], t + P[2]);
    g.gain.setValueAtTime(P[4], t); g.gain.exponentialRampToValueAtTime(.001, t + P[2]);
    o.connect(g).connect(AC.destination); o.start(t); o.stop(t + P[2]);
  } catch (e) { }
}

// ---------- состояние ----------
let META = null, S = null, Wd = null, GF = null, mini = null, fogC = null, fogX = null, explored = null, tintCache = [];
const zombies = [], parts = [], floats = [], shots = [];
let paused = true, task = null, placing = null, panel = null, joy = { x: 0, y: 0 }, keys = {}, cam = { x: 0, y: 0 };
const TRADER = { x: 57.5, y: 59.4 };
const PL = key => ({ x: fl(D.PLACES[key].x) + .5, y: fl(D.PLACES[key].y) + .5 });

const getObj = k => { const m = S.mods[k]; return m !== undefined ? (m || null) : (Wd.objs[k] || null); };
const setObj = (k, o) => { S.mods[k] = o || 0; };
const campObjs = () => Object.entries(S.mods).filter(([, o]) => o && D.BUILD[o.t]).map(([k, o]) => ({ k: +k, o }));
const countBuilt = t => campObjs().filter(e => e.o.t === t).length;
const maxHP = () => 100 + S.skills.vitality * 20;
const W_ = () => D.WEAPONS[S.inv.eq] || D.WEAPONS.fists;

// ---------- мир ----------
function initWorld() {
  Wd = genWorld(S.seed, META); GF = R.groundFrames(Wd.t); tintCache = new Array(N * N);
  mini = R.buildMinimap(Wd.t, getObj);
  fogC = document.createElement('canvas'); fogC.width = N * 2; fogC.height = N; fogX = fogC.getContext('2d');
  fogX.fillStyle = '#0c0f12'; fogX.fillRect(0, 0, N * 2, N);
  explored = new Uint8Array(N * N);
  if (S.fog) { const b = atob(S.fog); for (let k = 0; k < N * N; k++) if (b.charCodeAt(k >> 3) & (1 << (k & 7))) { explored[k] = 1; clearFog(k % N, fl(k / N)); } }
  zombies.length = parts.length = floats.length = 0;
  const c = R.proj(S.p.x, S.p.y); cam.x = c.x; cam.y = c.y;
}
function clearFog(i, j) { fogX.clearRect(i - j + N - 1, fl((i + j) / 2), 2, 1); }
function reveal() {
  const x0 = fl(S.p.x), y0 = fl(S.p.y), r = 9;
  for (let j = y0 - r; j <= y0 + r; j++) for (let i = x0 - r; i <= x0 + r; i++) {
    if (!inMap(i, j) || (i - x0) ** 2 + (j - y0) ** 2 > r * r) continue;
    const k = idx(i, j); if (!explored[k]) { explored[k] = 1; clearFog(i, j); }
  }
}
function packFog() { const b = new Uint8Array(N * N / 8); for (let k = 0; k < N * N; k++) if (explored[k]) b[k >> 3] |= 1 << (k & 7); let s = ''; for (let k = 0; k < b.length; k++) s += String.fromCharCode(b[k]); return btoa(s); }

// ---------- коллизии ----------
function fullSolid(i, j) {
  if (!inMap(i, j)) return true;
  const k = idx(i, j); if (Wd.t[k] === T.WATER) return true;
  const o = getObj(k); return !!o && (o.t === 'b' || !!(D.BUILD[o.t] && D.BUILD[o.t].solid));
}
const CIRC = { tree: .13, rock: .1, car: .17, pump: .08 };
function blocked(x, y, r) {
  if (fullSolid(fl(x - r), fl(y - r)) || fullSolid(fl(x + r), fl(y - r)) || fullSolid(fl(x - r), fl(y + r)) || fullSolid(fl(x + r), fl(y + r))) return true;
  const i0 = fl(x), j0 = fl(y);
  for (let j = j0 - 1; j <= j0 + 1; j++) for (let i = i0 - 1; i <= i0 + 1; i++) {
    if (!inMap(i, j)) continue; const o = getObj(idx(i, j)); const cr = o && CIRC[o.t]; if (!cr) continue;
    const ox = i + .5 + (o.ox || 0), oy = j + .5 + (o.oy || 0); if ((x - ox) ** 2 + (y - oy) ** 2 < (cr + r) ** 2) return true;
  }
  return false;
}
function move(e, dx, dy, r) { let hit = false; if (!blocked(e.x + dx, e.y, r)) e.x += dx; else hit = true; if (!blocked(e.x, e.y + dy, r)) e.y += dy; else hit = true; return hit; }

// ---------- время ----------
const hour = () => ((S.time % DAY) / DAY * 24 + 6) % 24;
const isNight = () => { const h = hour(); return h >= 21 || h < 5; };
function darkness() { const h = hour(); if (h >= 5 && h < 7) return .65 * (1 - (h - 5) / 2); if (h < 19) return h < 5 ? .65 : 0; if (h < 21.5) return .65 * (h - 19) / 2.5; return .65; }

// ---------- эффекты ----------
function burst(x, y, col, n) { for (let k = 0; k < n; k++) parts.push({ x, y, z: 8, vx: (Math.random() - .5) * .8, vy: (Math.random() - .5) * .8, vz: 20 + Math.random() * 30, life: .5 + Math.random() * .4, col }); }
const floatTxt = (x, y, txt, col) => floats.push({ x, y, t: 1.3, txt, col: col || '#fff' });
let toastT = 0;
function toast(m) { $('toast').textContent = m; $('toast').classList.add('on'); toastT = 2.6; }

// ---------- опыт ----------
function gainXP(n, x, y) {
  S.xp += n; if (x !== undefined) floatTxt(x, y, '+' + n + ' опыта', '#8fc3f0');
  while (S.xp >= D.xpFor(S.lvl)) { S.xp -= D.xpFor(S.lvl); S.lvl++; S.sp++; S.p.hp = maxHP(); sfx('lvl'); toast(`Уровень ${S.lvl}! Очко навыка — в «Сумке», вкладка «Навыки»`); }
}
function addRes(o, mult = 1) {
  const got = [];
  for (const [k, v] of Object.entries(o)) { if (!v) continue; const n = Math.round(v * mult); S.res[k] = (S.res[k] || 0) + n; got.push('+' + n + ' ' + (D.RES[k] || k).toLowerCase()); }
  return got.join('  ');
}

// ---------- зомби ----------
const DENS = { downtown: 1.25, mid: 1, suburb: .75, industry: 1.1, village: .5, wild: .08 };
function spawnZombie(night) {
  const p = S.p;
  for (let tries = 0; tries < 15; tries++) {
    const a = Math.random() * 6.283, r = 9 + Math.random() * 6, x = p.x + Math.cos(a) * r, y = p.y + Math.sin(a) * r;
    if (!inMap(fl(x), fl(y)) || blocked(x, y, .1)) continue;
    const c = campCenter(); if (c && Math.hypot(x - c.x, y - c.y) < 6) continue;
    const big = S.day >= 2 && Math.random() < .12, fast = !big && Math.random() < (night ? .3 : .15);
    const max = big ? 220 : 90;
    zombies.push({ x, y, hp: max, max, kind: big ? 'big' : fast ? 'fast' : 'walker', sp: big ? .5 : fast ? 1.35 : .72, walk: Math.random() * 6, cd: 0, wt: 0, wx: 0, wy: 0, fx: 1, hurt: 0, raid: night && Math.random() < .4, shirt: ['#4a4f45', '#5b4a3e', '#3e4a5b', '#5b3e45', '#6b6455'][(Math.random() * 5) | 0], skin: fast ? '#a3b58e' : '#7d936a' });
    return;
  }
}
function nearestZombie(e, r) { let b = null, bd = r; for (const z of zombies) { const d = dist(e, z); if (d < bd) { bd = d; b = z; } } return b; }
function hitZombie(z, dmg, from) {
  z.hp -= dmg; z.hurt = .12; burst(z.x, z.y, '#7a1d14', 5); sfx('hit');
  const d = dist(z, from) || 1; move(z, (z.x - from.x) / d * .12, (z.y - from.y) / d * .12, .1);
  if (z.hp <= 0) {
    zombies.splice(zombies.indexOf(z), 1); S.stats.kills++; burst(z.x, z.y, '#5a1610', 12);
    gainXP(z.kind === 'big' ? 35 : z.kind === 'fast' ? 15 : 12, z.x, z.y);
    if (Math.random() < .3) { const k = ['scrap', 'cloth', 'tokens', 'food'][(Math.random() * 4) | 0]; S.res[k]++; floatTxt(z.x, z.y + .3, '+1 ' + D.RES[k].toLowerCase(), '#e8c27a'); }
  }
}
function zombieTick(z, dt) {
  z.walk += dt * z.sp * 8; z.cd -= dt; z.hurt -= dt;
  const night = isNight(), p = S.p, tp = p.inCar ? S.car : p, dp = dist(z, tp);
  let tx = null, ty = null;
  if (dp < (night ? 8 : 5)) { tx = tp.x; ty = tp.y; }
  else {
    let np = null, nd = 4; for (const n of S.npcs) { const d = dist(z, n); if (d < nd) { nd = d; np = n; } }
    const c = campCenter();
    if (np) { tx = np.x; ty = np.y; } else if (c && (z.raid || night) && dist(z, c) < 20) { tx = c.x; ty = c.y; }
  }
  if (tx === null) {
    z.wt -= dt;
    if (z.wt <= 0) { z.wt = 2 + Math.random() * 4; const a = Math.random() * 6.28; z.wx = Math.random() < .4 ? 0 : Math.cos(a) * .25; z.wy = Math.sin(a) * .25 * (z.wx ? 1 : 0); }
    move(z, z.wx * dt, z.wy * dt, .1); if (z.wx) z.fx = R.proj(z.wx, z.wy).x >= 0 ? 1 : -1;
    if (Math.random() < dt * .015 && dp < 7) sfx('groan');
    return;
  }
  const dx = tx - z.x, dy = ty - z.y, d = Math.hypot(dx, dy);
  z.fx = R.proj(dx, dy).x >= 0 ? 1 : -1;
  if (d > .24) {
    let sx = 0, sy = 0;
    for (const o of zombies) if (o !== z) { const ex = z.x - o.x, ey = z.y - o.y, e = ex * ex + ey * ey; if (e < .04 && e > 0) { sx += ex / e * .01; sy += ey / e * .01; } }
    const s = z.sp * dt, hit = move(z, (dx / d + sx) * s, (dy / d + sy) * s, .1);
    if (hit && z.cd <= 0) {
      const ti = fl(z.x + dx / d * .4), tj = fl(z.y + dy / d * .4), k = idx(ti, tj), o = inMap(ti, tj) && getObj(k);
      if (o && D.BUILD[o.t]) { const n = { ...o, hp: o.hp - (z.kind === 'big' ? 30 : 12) }; z.cd = 1.1; burst(ti + .5, tj + .5, '#8a6a35', 4); sfx('hit'); if (n.hp <= 0) { setObj(k, 0); toast(D.BUILD[o.t].name + ': разрушено'); } else setObj(k, n); }
    }
  } else if (z.cd <= 0) {
    z.cd = 1.1;
    if (dp <= .3 && !p.inCar) { p.hp -= z.kind === 'big' ? 16 : 8; sfx('hurt'); burst(p.x, p.y, '#b02a1a', 4); flash = .3; }
    else for (const n of S.npcs) if (dist(z, n) < .3) { n.hp -= 10; if (n.hp <= 0) { n.dead = true; toast(n.name + ' погиб'); } }
  }
}

// ---------- бой ----------
let flash = 0;
const face = (e, dx, dy) => { const d = Math.hypot(dx, dy); if (d > 1e-3) { e.fx = dx / d; e.fy = dy / d; } };
function attack() {
  const p = S.p, w = W_(); if (paused || p.inCar || p.atk > 0) return;
  if (w.gun) {
    if (!(S.res[w.ammo] > 0)) { toast('Нет патронов: ' + D.RES[w.ammo]); p.atk = .3; return; }
    const z = nearestZombie(p, w.reach); if (!z) { toast('Нет цели'); p.atk = .2; return; }
    S.res[w.ammo]--; p.atk = w.rate; sfx('shot'); face(p, z.x - p.x, z.y - p.y);
    const m = 1 + .15 * S.skills.guns; shots.push({ a: { x: p.x, y: p.y }, b: { x: z.x, y: z.y }, t: .07 });
    for (const o of [...zombies]) if (o === z || (w.pellets && dist(o, z) < .5)) hitZombie(o, w.dmg * m * (o === z ? 1 : .6), p);
    return;
  }
  p.atk = w.rate; sfx('swing');
  const m = 1 + .15 * S.skills.melee; let any = false;
  for (const z of [...zombies]) {
    const dx = z.x - p.x, dy = z.y - p.y, d = Math.hypot(dx, dy);
    if (d < w.reach && (d < .2 || (dx * p.fx + dy * p.fy) / d > .25)) { hitZombie(z, w.dmg * m, p); any = true; }
  }
  if (!any) { const z = nearestZombie(p, w.reach + .2); if (z) { face(p, z.x - p.x, z.y - p.y); hitZombie(z, w.dmg * m, p); } }
}

// ---------- машина ----------
function carTick(dt) {
  const c = S.car, p = S.p;
  if (p.inCar) {
    const m = Math.hypot(joy.x, joy.y);
    if (m > .15) {
      const w = R.unproj(joy.x, joy.y), ta = Math.atan2(w.y, w.x);
      let da = ta - c.ang; while (da > Math.PI) da -= 6.283; while (da < -Math.PI) da += 6.283;
      if (Math.abs(da) > 2.4 && c.sp < .8) c.sp = Math.max(-1.8, c.sp - 5 * dt);
      else { c.ang += clamp(da, -2.8 * dt, 2.8 * dt); c.sp = Math.min(7 * m, c.sp + 4.5 * dt); }
    } else c.sp *= Math.pow(.25, dt);
  } else c.sp *= Math.pow(.05, dt);
  if (Math.abs(c.sp) > .02) {
    const hit = move(c, Math.cos(c.ang) * c.sp * dt, Math.sin(c.ang) * c.sp * dt, .16);
    if (hit) { if (Math.abs(c.sp) > 3) { c.hp -= 3; sfx('hit'); } c.sp *= -.3; }
    if (Math.abs(c.sp) > 1.6) for (const z of [...zombies]) if (dist(z, c) < .3) { hitZombie(z, 40 * Math.abs(c.sp), c); c.sp *= .85; }
  }
  if (p.inCar) { p.x = c.x; p.y = c.y; }
}

// ---------- действия ----------
function actTarget() {
  const p = S.p;
  if (p.inCar) return { k: 'exit' };
  if (dist(p, S.car) < .5) return { k: 'car' };
  if (dist(p, TRADER) < .7) return { k: 'trade' };
  let best = null, bd = .62;
  for (let j = fl(p.y) - 1; j <= fl(p.y) + 1; j++) for (let i = fl(p.x) - 1; i <= fl(p.x) + 1; i++) {
    if (!inMap(i, j)) continue; const k = idx(i, j), o = getObj(k); if (!o) continue;
    let kind = null;
    if (o.t === 'tree') kind = 'chop'; else if (o.t === 'rock') kind = 'mine'; else if (o.t === 'bush' && o.berries) kind = 'pick';
    else if ((o.t === 'b' || o.t === 'car') && !o.done) kind = 'search'; else if (o.t === 'fire') kind = 'rest';
    if (!kind) continue;
    let d;
    if (o.t === 'b') d = Math.hypot(Math.max(i - p.x, 0, p.x - i - 1), Math.max(j - p.y, 0, p.y - j - 1)) + .2;
    else d = Math.hypot(i + .5 + (o.ox || 0) - p.x, j + .5 + (o.oy || 0) - p.y);
    if (d < bd) { bd = d; best = { k: kind, i, j, key: k, o }; }
  }
  return best;
}
const ACT_LABEL = { exit: 'Выйти', car: 'Сесть', trade: 'Торг', chop: 'Рубить', mine: 'Камень', pick: 'Ягоды', search: 'Обыскать', rest: 'Отдых' };
function action() {
  if (paused || task) return;
  const t = actTarget(), p = S.p; if (!t) { toast('Рядом ничего нет'); return; }
  if (t.k === 'exit') { p.inCar = false; for (const [a, b] of [[0, .4], [.4, 0], [0, -.4], [-.4, 0]]) if (!blocked(S.car.x + a, S.car.y + b, .1)) { p.x = S.car.x + a; p.y = S.car.y + b; break; } return; }
  if (t.k === 'car') { if (S.car.hp <= 0) { toast('Машина разбита'); return; } p.inCar = true; sfx('pick'); if (!S.flags.drove) { S.flags.drove = 1; toast('Полицейский «бобик». Ключи в замке.'); } return; }
  if (t.k === 'trade') { S.flags.trader = 1; openPanel('shop', 'buy'); return; }
  if (t.k === 'rest') {
    if (S.res.food > 0) { S.res.food--; p.food = Math.min(100, p.food + 30); p.hp = Math.min(maxHP(), p.hp + 25 * heal()); toast('Поел у огня: +сытость, +здоровье'); } else toast('Нечего приготовить');
    return;
  }
  face(p, t.i + .5 - p.x, t.j + .5 - p.y);
  const sv = 1 + .15 * S.skills.survival, w = W_();
  const time = { chop: 2.4 / (w.chop || 1), mine: 2, pick: .7, search: t.o.t === 'car' ? 1.4 : 2.2 }[t.k] / sv;
  task = { t, time, el: 0, x: p.x, y: p.y };
}
const heal = () => S.char.origin === 'medic' ? 1.5 : 1;
function finishTask() {
  const { t } = task; task = null; const x = t.i + .5, y = t.j + .5, mult = 1 + .2 * S.skills.survival;
  if (t.k === 'chop') { setObj(t.key, 0); const n = Math.round((2 + Math.random() * 2) * mult); S.res.wood += n; S.stats.wood += n; floatTxt(x, y, '+' + n + ' дерево', '#c9a06a'); burst(x, y, '#5a8a3a', 10); sfx('chop'); gainXP(3); }
  if (t.k === 'mine') { setObj(t.key, 0); const n = Math.round((2 + Math.random()) * mult); S.res.stone += n; S.stats.stone += n; floatTxt(x, y, '+' + n + ' камень', '#bbb'); burst(x, y, '#999', 8); sfx('hit'); gainXP(3); }
  if (t.k === 'pick') { setObj(t.key, { ...t.o, berries: false }); S.res.food += 1; floatTxt(x, y, '+1 еда', '#e8c27a'); sfx('pick'); gainXP(1); }
  if (t.k === 'search') {
    setObj(t.key, { ...t.o, done: 1 });
    const got = addRes(t.o.loot || {}, mult);
    floatTxt(x, y, got || 'пусто', '#e8c27a'); sfx('pick'); gainXP(t.o.lm ? 40 : 6, x, y - .4);
    if (t.o.lm && D.NOTES[t.o.lm]) { S.notes[t.o.lm] = 1; const n = D.NOTES[t.o.lm]; dialog(n.title, n.text, [['Убрать в журнал', () => { }]]); }
    else if (t.o.t === 'b' && Math.random() < .3) { for (let n = 0; n < 2; n++) spawnZombie(false); toast('Шум привлёк мертвецов'); }
  }
}

// ---------- лагерь и выжившие ----------
let campCache = null, campT = 0;
function campCenter() { return campCache; }
function updateCamp() { const f = campObjs().find(e => e.o.t === 'fire') || campObjs()[0]; campCache = f ? { x: f.k % N + .5, y: fl(f.k / N) + .5 } : null; }
const beds = () => campObjs().reduce((s, e) => s + (D.BUILD[e.o.t].beds || 0), 0);
function mkNpc(x, y, guest) {
  const free = D.NAMES_P.filter(n => !S.npcs.some(p => p.name === n));
  const L = D.LOOK, r = a => a[(Math.random() * a.length) | 0];
  return { x, y, name: r(free.length ? free : ['Незнакомец']), hp: 60, walk: 0, fx: 1, guest, look: { skin: r(L.skin), hair: r(L.hair), hairStyle: (Math.random() * 5) | 0, shirt: r(L.jacket), pants: r(L.pants), fem: Math.random() < .5 }, tx: x, ty: y, wt: 0, cd: 0 };
}
function spawnGroup() {
  const c = campCenter(); if (!c) return;
  const name = D.GROUPS[(Math.random() * D.GROUPS.length) | 0], n = 2 + (Math.random() * 3 | 0), a = Math.random() * 6.28;
  let sx = c.x + Math.cos(a) * 14, sy = c.y + Math.sin(a) * 14;
  for (let k = 0; k < 30 && blocked(sx, sy, .2); k++) { const b = Math.random() * 6.28; sx = c.x + Math.cos(b) * 12; sy = c.y + Math.sin(b) * 12; }
  for (let k = 0; k < n; k++) S.npcs.push(mkNpc(sx + k * .2, sy + k * .15, { name }));
  toast('К лагерю идёт группа выживших');
}
function npcTick(p, dt) {
  const home = campCenter() || S.p;
  if (p.guest) {
    if (p.guest.leaving) { p.tx = p.x + 3; p.ty = p.y + 3; p.lt = (p.lt || 0) + dt; if (p.lt > 8) p.dead = true; }
    else {
      p.tx = S.p.x; p.ty = S.p.y;
      if (dist(p, S.p) < 1.4 && !p.guest.asked && !S.p.inCar && !paused) {
        const members = S.npcs.filter(o => o.guest && o.guest.name === p.guest.name); members.forEach(o => o.guest.asked = true);
        dialog('Группа «' + p.guest.name + '»', `Нас ${members.length}. Шли от трассы, ночевали в машинах. Умеем рубить лес и растить еду. Примете в лагерь? Мест: ${beds()}, жителей: ${S.npcs.filter(o => !o.guest).length}.`, [
          ['Принять', () => { members.forEach(o => { o.guest = null; }); toast(`«${p.guest?.name || 'Группа'}» теперь с вами`); gainXP(20); }],
          ['Отказать', () => { members.forEach(o => { o.guest.leaving = true; }); }],
        ]);
      }
    }
  } else {
    p.wt -= dt;
    if (p.wt <= 0) { p.wt = 2 + Math.random() * 4; const r = isNight() ? 1 : 2.5; p.tx = home.x + (Math.random() - .5) * r * 2; p.ty = home.y + (Math.random() - .5) * r * 2; }
  }
  p.cd -= dt;
  const z = nearestZombie(p, .35); if (z && p.cd <= 0 && !p.guest) { hitZombie(z, 14, p); p.cd = 1; }
  const dx = p.tx - p.x, dy = p.ty - p.y, d = Math.hypot(dx, dy);
  if (d > .15) { const s = (p.guest ? 1 : .7) * dt; move(p, dx / d * s, dy / d * s, .1); p.walk += dt * 9; p.fx = R.proj(dx, dy).x >= 0 ? 1 : -1; }
}
let econT = 0;
function economy(dt) {
  econT += dt; if (econT < 15) return; econT = 0;
  const crew = S.npcs.filter(p => !p.guest), farms = countBuilt('farm'), ws = countBuilt('workshop');
  crew.forEach((p, n) => { const k = n < farms * 2 ? 'food' : n < farms * 2 + ws ? 'scrap' : n % 2 ? 'stone' : 'wood'; S.res[k]++; });
}
function dawn() {
  S.day++;
  const crew = S.npcs.filter(p => !p.guest), eat = crew.length;
  if (!eat) { toast(`День ${S.day}`); return; }
  if (S.res.food >= eat) { S.res.food -= eat; toast(`День ${S.day}. Лагерь съел ${eat} еды`); }
  else { S.res.food = 0; const g = crew[(Math.random() * crew.length) | 0]; S.npcs.splice(S.npcs.indexOf(g), 1); toast(`День ${S.day}. Голод: ${g.name} ушёл`); }
}

// ---------- стройка ----------
const bcost = b => Object.fromEntries(Object.entries(b.cost).map(([k, v]) => [k, S.char.origin === 'builder' ? Math.ceil(v * .75) : v]));
const canPay = c => Object.entries(c).every(([k, v]) => (S.res[k] || 0) >= v);
const pay = c => { for (const [k, v] of Object.entries(c)) S.res[k] -= v; };
const costTxt = c => Object.entries(c).map(([k, v]) => v + ' ' + (D.RES[k] || k).toLowerCase()).join(', ');
function openBuild() {
  if (paused || S.p.inCar) return;
  const bar = $('buildbar'); if (!bar.hidden) { bar.hidden = true; return; }
  bar.innerHTML = Object.entries(D.BUILD).map(([k, b]) => `<button data-k="${k}" ${canPay(bcost(b)) ? '' : 'disabled'}>${b.name}<small>${costTxt(bcost(b))}</small></button>`).join('');
  bar.hidden = false;
}
$('buildbar').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || b.disabled) return; $('buildbar').hidden = true; placing = { k: b.dataset.k, dir: 0 }; $('place').hidden = false; $('btns').hidden = true; });
const AROUND = [[1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1], [0, -1], [1, -1]];
function placeTile() {
  const p = S.p, base = Math.round(Math.atan2(p.fy, p.fx) / (Math.PI / 4)) & 7, [dx, dy] = AROUND[(base + placing.dir) & 7];
  const i = fl(p.x) + dx, j = fl(p.y) + dy, k = idx(i, j), g = inMap(i, j) ? Wd.t[k] : T.WATER;
  return { i, j, ok: inMap(i, j) && g !== T.WATER && g !== T.ROAD && g !== T.LROAD && !getObj(k) };
}
$('bRot').onclick = () => { placing.dir++; };
$('bNo').onclick = () => { placing = null; $('place').hidden = true; $('btns').hidden = false; };
$('bOk').onclick = () => {
  const t = placeTile(), B = D.BUILD[placing.k], c = bcost(B);
  if (!t.ok) { toast('Сюда нельзя'); return; } if (!canPay(c)) { toast('Не хватает ресурсов'); return; }
  pay(c); setObj(idx(t.i, t.j), { t: placing.k, hp: B.hp }); burst(t.i + .5, t.j + .5, '#c9a06a', 10); sfx('chop'); toast(B.name + ': построено'); gainXP(8);
  updateCamp(); if (placing.k !== 'barricade' || !canPay(c)) $('bNo').onclick(); else placing.dir++;
  save();
};

// ---------- задания ----------
const QCHECK = [
  () => S.stats.wood >= 6 && S.stats.stone >= 3, () => S.inv.weapons.includes('axe'), () => S.notes.hut, () => countBuilt('fire') > 0,
  () => dist(S.p, PL('gas')) < 4, () => S.notes.medpoint, () => inCity(fl(S.p.x), fl(S.p.y)), () => S.notes.hospital, () => S.notes.police, () => S.notes.lab, () => false,
];
function questTick() {
  if (!QCHECK[S.q] || !QCHECK[S.q]()) return;
  toast('Задание выполнено: ' + D.QUESTS[S.q].title); gainXP(60); S.q++; save();
  if (S.q === 10) dialog('Правда о «Пепле»', 'Эпидемию устроили не случайно: комбинат знал о риске и продолжал распыление. Вакцина, если она есть, — на объекте «Полярный». Это конец первой главы. Мир остаётся открытым: строй лагерь, принимай людей, прокачивайся.', [['Дальше', () => { }]]);
}

// ---------- диалог и панели ----------
function dialog(title, text, btns) {
  paused = true; $('dT').textContent = title; $('dX').textContent = text;
  const box = $('dB'); box.innerHTML = '';
  btns.forEach(([l, fn]) => { const b = document.createElement('button'); b.textContent = l; b.onclick = () => { $('dialog').hidden = true; paused = !!panel; fn(); }; box.append(b); });
  $('dialog').hidden = false;
}
const TABS = { bag: [['items', 'Вещи'], ['craft', 'Крафт'], ['skills', 'Навыки'], ['journal', 'Журнал']], shop: [['buy', 'Купить'], ['sell', 'Продать']], map: [['map', 'Карта мира']] };
function openPanel(kind, tab) { if (S.p.inCar && kind !== 'map') return; panel = { kind, tab }; paused = true; $('panel').hidden = false; $('buildbar').hidden = true; drawPanel(); }
function closePanel() { panel = null; $('panel').hidden = true; paused = false; save(); }
$('pClose').onclick = closePanel;
$('ptabs').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { panel.tab = b.dataset.t; drawPanel(); } });
function resRow(keys) { return '<div class="res">' + keys.filter(k => S.res[k] || ['wood', 'stone', 'scrap', 'cloth', 'food', 'tokens'].includes(k)).map(k => `<span><em>${D.RES[k]}</em>${S.res[k] || 0}</span>`).join('') + '</div>'; }
function drawPanel() {
  $('ptabs').innerHTML = TABS[panel.kind].map(([t, l]) => `<button data-t="${t}" aria-selected="${panel.tab === t}">${l}</button>`).join('');
  const b = $('pbody'), tab = panel.tab;
  if (tab === 'items') {
    const w = Object.entries(D.WEAPONS).filter(([k]) => S.inv.weapons.includes(k));
    b.innerHTML = resRow(Object.keys(D.RES)) +
      `<div class="grid">${[['bandage', 'Бинт', '+25 здоровья'], ['medkit', 'Аптечка', '+60 здоровья'], ['food', 'Поесть', '+30 сытости']].map(([k, n, x]) => `<div class="it"><b>${n}</b><small>${x} · есть ${S.res[k] || 0}</small><button data-use="${k}" ${S.res[k] ? '' : 'disabled'}>Использовать</button></div>`).join('')}</div>
      <h2 style="margin-top:12px">Оружие</h2><div class="grid">${w.map(([k, x]) => `<div class="it ${S.inv.eq === k ? 'on' : ''}"><b>${x.name}</b><small>Урон ${x.dmg} · ${x.gun ? 'дальность ' + x.reach + ' · ' + D.RES[x.ammo].toLowerCase() + ': ' + (S.res[x.ammo] || 0) : 'скорость ' + (1 / x.rate).toFixed(1) + '/с'}</small><button data-eq="${k}" ${S.inv.eq === k ? 'disabled' : ''}>${S.inv.eq === k ? 'В руках' : 'Взять'}</button></div>`).join('')}</div>`;
  } else if (tab === 'craft') {
    const ws = countBuilt('workshop') > 0;
    b.innerHTML = resRow(['wood', 'stone', 'scrap', 'cloth', 'food']) + `<div class="grid">${D.RECIPES.map(r => {
      const name = r.give.weapon ? D.WEAPONS[r.give.weapon].name : Object.entries(r.give).map(([k, v]) => v + ' ' + D.RES[k].toLowerCase()).join(''), lock = S.skills.craft < r.lvl ? `Ремесло ${r.lvl}` : r.ws && !ws ? 'Нужна мастерская' : '', own = r.give.weapon && S.inv.weapons.includes(r.give.weapon);
      return `<div class="it"><b>${name}</b><small>${r.text}<br>${costTxt(r.cost)}</small><button data-craft="${r.id}" ${lock || own || !canPay(r.cost) ? 'disabled' : ''}>${own ? 'Есть' : lock || 'Сделать'}</button></div>`;
    }).join('')}</div>`;
  } else if (tab === 'skills') {
    b.innerHTML = `<p>Уровень <b>${S.lvl}</b> · опыт ${S.xp}/${D.xpFor(S.lvl)} · свободных очков: <b>${S.sp}</b></p><div class="grid">${Object.entries(D.SKILLS).map(([k, s]) => `<div class="it"><b>${s.name} ${'●'.repeat(S.skills[k])}${'○'.repeat(5 - S.skills[k])}</b><small>${s.text}</small><button data-skill="${k}" ${S.sp > 0 && S.skills[k] < 5 ? '' : 'disabled'}>Улучшить</button></div>`).join('')}</div>`;
  } else if (tab === 'journal') {
    const keys = ['hut', 'gas', 'medpoint', 'hospital', 'police', 'lab'];
    b.innerHTML = `<p class="muted">${esc(S.char.name)}, ${D.ORIGINS[S.char.origin].name.toLowerCase()}. День ${S.day}. Убито мертвецов: ${S.stats.kills}.</p>` + keys.map(k => S.notes[k] ? `<div class="note"><b>${D.NOTES[k].title}</b>${D.NOTES[k].text}</div>` : `<div class="note muted"><b>Не найдено</b>${D.PLACES[k].name}</div>`).join('');
  } else if (tab === 'buy') {
    b.innerHTML = `<p>Сорока: «Жетоны вперёд, вопросы потом». У тебя <b>${S.res.tokens}</b> жетонов.</p><div class="grid">${D.SHOP.buy.map(s => {
      const w = s.weapon && D.WEAPONS[s.weapon], own = w && S.inv.weapons.includes(s.weapon);
      return `<div class="it"><b>${w ? w.name : s.name}</b><small>${w ? 'Урон ' + w.dmg + (w.gun ? ', огнестрел' : '') : ''} · ${s.price} жетонов</small><button data-buy="${s.id}" ${own || S.res.tokens < s.price ? 'disabled' : ''}>${own ? 'Есть' : 'Купить'}</button></div>`;
    }).join('')}</div>`;
  } else if (tab === 'sell') {
    b.innerHTML = `<p>У тебя <b>${S.res.tokens}</b> жетонов.</p><div class="grid">${Object.entries(D.SHOP.sell).map(([k, pr]) => `<div class="it"><b>${D.RES[k]}: ${S.res[k] || 0}</b><small>${pr} жет. за штуку</small><div class="row" style="margin:0;justify-content:flex-start"><button data-sell="${k}" data-n="1" ${S.res[k] ? '' : 'disabled'}>Продать 1</button><button data-sell="${k}" data-n="all" ${S.res[k] ? '' : 'disabled'}>Всё</button></div></div>`).join('')}</div>`;
  } else if (tab === 'map') { b.innerHTML = '<canvas id="bigmap"></canvas>'; drawBigMap(); }
}
$('pbody').addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b || b.disabled) return; const d = b.dataset;
  if (d.use) {
    if (d.use === 'food') { S.res.food--; S.p.food = Math.min(100, S.p.food + 30); }
    else { S.res[d.use]--; S.p.hp = Math.min(maxHP(), S.p.hp + (d.use === 'medkit' ? 60 : 25) * heal()); }
    sfx('pick');
  }
  if (d.eq) { S.inv.eq = d.eq; sfx('pick'); }
  if (d.craft) { const r = D.RECIPES.find(x => x.id === d.craft); pay(r.cost); if (r.give.weapon) { S.inv.weapons.push(r.give.weapon); S.inv.eq = r.give.weapon; } else addRes(r.give); gainXP(5); sfx('chop'); toast('Сделано'); }
  if (d.skill) { S.sp--; S.skills[d.skill]++; if (d.skill === 'vitality') S.p.hp += 20; sfx('lvl'); }
  if (d.buy) { const s = D.SHOP.buy.find(x => x.id === d.buy); S.res.tokens -= s.price; if (s.weapon) { S.inv.weapons.push(s.weapon); S.inv.eq = s.weapon; } else addRes(s.give); sfx('pick'); }
  if (d.sell) { const n = d.n === 'all' ? S.res[d.sell] : 1; S.res[d.sell] -= n; S.res.tokens += n * D.SHOP.sell[d.sell]; sfx('pick'); }
  drawPanel();
});
function drawBigMap() {
  const c = $('bigmap'), r = c.getBoundingClientRect(); c.width = r.width * DPR; c.height = r.height * DPR;
  const g = c.getContext('2d'), s = Math.min(c.width / (N * 2), c.height / N);
  g.translate((c.width - N * 2 * s) / 2, (c.height - N * s) / 2); g.scale(s, s); g.imageSmoothingEnabled = false;
  g.drawImage(mini, 0, 0); g.drawImage(fogC, 0, 0);
  const dot = (x, y, col, r2, label) => { const px = x - y + N, py = (x + y) / 2; g.fillStyle = col; g.beginPath(); g.arc(px, py, r2 / s * DPR, 0, 7); g.fill(); if (label) { g.font = `${11 * DPR / s}px sans-serif`; g.fillStyle = '#fff'; g.textAlign = 'center'; g.fillText(label, px, py - 8 * DPR / s); } };
  for (const [k, pl] of Object.entries(D.PLACES)) if (explored[idx(fl(pl.x), fl(pl.y))] && k !== 'wake') dot(pl.x, pl.y, S.notes[k] ? '#8fc3f0' : '#e8c27a', 4, pl.name);
  const q = D.QUESTS[S.q]; if (q && q.target) dot(PL(q.target).x, PL(q.target).y, '#e2553b', 6, '★');
  const c2 = campCenter(); if (c2) dot(c2.x, c2.y, '#8fd16a', 5, 'Лагерь');
  dot(S.p.x, S.p.y, '#fff', 5);
}

// ---------- ввод ----------
const joyEl = $('joy'), knob = $('knob'); let jid = null, jo = null;
joyEl.addEventListener('pointerdown', e => { jid = e.pointerId; jo = { x: e.clientX, y: e.clientY }; joyEl.setPointerCapture(jid); knob.style.display = 'block'; knob.style.left = jo.x + 'px'; knob.style.top = jo.y + 'px'; knob.style.setProperty('--bx', '0px'); knob.style.setProperty('--by', '0px'); });
joyEl.addEventListener('pointermove', e => {
  if (e.pointerId !== jid) return; let dx = e.clientX - jo.x, dy = e.clientY - jo.y; const d = Math.hypot(dx, dy), Rr = 52;
  if (d > Rr) { dx = dx / d * Rr; dy = dy / d * Rr; } joy.x = dx / Rr; joy.y = dy / Rr;
  knob.style.left = jo.x + dx + 'px'; knob.style.top = jo.y + dy + 'px'; knob.style.setProperty('--bx', -dx + 'px'); knob.style.setProperty('--by', -dy + 'px');
});
const joyEnd = e => { if (e.pointerId !== jid) return; jid = null; joy.x = joy.y = 0; knob.style.display = 'none'; };
joyEl.addEventListener('pointerup', joyEnd); joyEl.addEventListener('pointercancel', joyEnd);
const tap = (id, fn) => $(id).addEventListener('pointerdown', e => { e.preventDefault(); fn(); });
tap('bAtk', attack); tap('bAct', action); tap('bBuild', openBuild);
tap('bBag', () => !paused && openPanel('bag', 'items')); tap('bMap', () => !paused && openPanel('map', 'map'));
tap('zIn', () => { S.zoom = clamp(S.zoom * 1.2, .55, 1.9); }); tap('zOut', () => { S.zoom = clamp(S.zoom / 1.2, .55, 1.9); });
tap('bMenu', () => !paused && dialog('Пауза', `${S.char.name}, уровень ${S.lvl}. День ${S.day}. Игра сохраняется сама.`, [['Продолжить', () => { }], ['Главное меню', () => { save(); $('hud').hidden = true; $('title').hidden = false; $('bContinue').hidden = false; paused = true; }]]));
addEventListener('keydown', e => {
  if (e.target.tagName === 'INPUT') return;
  keys[e.code] = true;
  if (e.code === 'Space') { e.preventDefault(); attack(); }
  if (e.code === 'KeyE') action(); if (e.code === 'KeyB') openBuild();
  if (e.code === 'KeyI' || e.code === 'Tab') { e.preventDefault(); panel ? closePanel() : !paused && openPanel('bag', 'items'); }
  if (e.code === 'KeyM') panel ? closePanel() : !paused && openPanel('map', 'map');
  if (e.code === 'Escape' && panel) closePanel();
  if (e.code === 'Enter' && placing) $('bOk').onclick(); if (e.code === 'KeyR' && placing) placing.dir++;
});
addEventListener('keyup', e => { keys[e.code] = false; });
function keyJoy() {
  const kx = (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0), ky = (keys.KeyS || keys.ArrowDown ? 1 : 0) - (keys.KeyW || keys.ArrowUp ? 1 : 0);
  if (kx || ky) { const d = Math.hypot(kx, ky); joy.x = kx / d; joy.y = ky / d; } else if (jid === null) joy.x = joy.y = 0;
}

// ---------- обновление ----------
let saveT = 0, spawnT = 0, revealT = 0, eventT = 0, wasNight = false;
function update(dt) {
  keyJoy(); const p = S.p;
  S.time += dt;
  const d = fl(S.time / DAY); if (d > S.lastDawn) { S.lastDawn = d; dawn(); }   // time 0 = 06:00
  const night = isNight(); if (night && !wasNight) toast('Ночь. Мертвецы идут на свет'); wasNight = night;
  // голод
  p.food = Math.max(0, p.food - dt * 100 / (DAY * 1.3)); if (p.food <= 0) p.hp -= dt * .6;
  // игрок
  p.atk = Math.max(0, p.atk - dt);
  if (!p.inCar) {
    const m = Math.hypot(joy.x, joy.y);
    if (m > .12) {
      const sp = 125 * Math.min(1, m) * dt, w = R.unproj(joy.x * sp, joy.y * sp);
      move(p, w.x, w.y, .1); p.walk += dt * 11 * m; face(p, w.x, w.y);
      if (task && Math.hypot(p.x - task.x, p.y - task.y) > .1) task = null;
    }
    const c = campCenter(); if (c && dist(p, c) < 1.5) p.hp = Math.min(maxHP(), p.hp + dt * .8);
  }
  carTick(dt);
  if (task) { task.el += dt; if (task.el >= task.time) finishTask(); }
  // мертвецы рядом с игроком
  spawnT -= dt;
  const want = Math.round(DENS[district(fl(p.x), fl(p.y))] * 30 * (night ? 1.5 : 1) + (night && campCenter() ? 4 : 0));
  if (spawnT <= 0) { spawnT = .4; if (zombies.length < want) spawnZombie(night); }
  for (let k = zombies.length - 1; k >= 0; k--) if (dist(zombies[k], p) > 24) zombies.splice(k, 1);
  for (const z of [...zombies]) zombieTick(z, dt);
  for (const n of S.npcs) npcTick(n, dt);
  for (let k = S.npcs.length - 1; k >= 0; k--) if (S.npcs[k].dead) S.npcs.splice(k, 1);
  eventT += dt; if (eventT > DAY * 1.2 && campCenter() && S.q >= 4) { eventT = 0; spawnGroup(); }
  economy(dt);
  for (let k = parts.length - 1; k >= 0; k--) { const q = parts[k]; q.life -= dt; q.x += q.vx * dt; q.y += q.vy * dt; q.vz -= 120 * dt; q.z = Math.max(0, q.z + q.vz * dt); if (q.life <= 0) parts.splice(k, 1); }
  for (let k = floats.length - 1; k >= 0; k--) { floats[k].t -= dt; if (floats[k].t <= 0) floats.splice(k, 1); }
  for (let k = shots.length - 1; k >= 0; k--) { shots[k].t -= dt; if (shots[k].t <= 0) shots.splice(k, 1); }
  flash = Math.max(0, flash - dt);
  revealT -= dt; if (revealT <= 0) { revealT = .4; reveal(); }
  if (p.hp <= 0) die();
  questTick();
  saveT += dt; if (saveT > 15) { saveT = 0; save(); }
}
function die() {
  const p = S.p, c = campCenter() || PL('wake'); p.hp = maxHP() * .6; p.food = Math.max(p.food, 40); p.inCar = false; p.x = c.x + .6; p.y = c.y + .6;
  const lost = fl(S.res.tokens / 2); S.res.tokens -= lost; zombies.length = 0;
  dialog('Ты потерял сознание', `Очнулся в лагере. Кто-то обчистил карманы: пропало ${lost} жетонов.`, [['Встать', () => { }]]);
}

// ---------- отрисовка кадра ----------
let lastT = 0;
function render(t, dt) {
  const p = S.p, pc = R.proj(p.x, p.y), Z = BZ * S.zoom;
  const f = Math.min(1, dt * 7); cam.x += (pc.x - cam.x) * f; cam.y += (pc.y - cam.y) * f;   // плавная камера
  const k = DPR * Z, ox = cv.width / 2 - cam.x * k, oy = cv.height / 2 - (cam.y - 10) * k;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#24394a'; ctx.fillRect(0, 0, cv.width, cv.height);
  ctx.setTransform(k, 0, 0, k, ox, oy); ctx.imageSmoothingEnabled = true; ctx.imageSmoothingQuality = 'high';
  const hw = W / 2 / Z + 140, hh = H / 2 / Z + 100, tall = 320;
  const cs = [R.unproj(cam.x - hw, cam.y - hh), R.unproj(cam.x + hw, cam.y - hh), R.unproj(cam.x - hw, cam.y + hh + tall), R.unproj(cam.x + hw, cam.y + hh + tall)];
  const i0 = clamp(fl(Math.min(...cs.map(c => c.x))), 0, N - 1), i1 = clamp(Math.ceil(Math.max(...cs.map(c => c.x))), 0, N - 1);
  const j0 = clamp(fl(Math.min(...cs.map(c => c.y))), 0, N - 1), j1 = clamp(Math.ceil(Math.max(...cs.map(c => c.y))), 0, N - 1);
  const vis = (c, extra = 0) => Math.abs(c.x - cam.x) < hw && c.y > cam.y - hh && c.y < cam.y + hh + extra;
  // земля
  for (let s = i0 + j0; s <= i1 + j1; s++) for (let i = Math.max(i0, s - j1); i <= Math.min(i1, s - j0); i++) {
    const j = s - i, c = R.proj(i + .5, j + .5); if (!vis(c)) continue;
    const kk = idx(i, j); R.drawFrame(ctx, GF[kk], c.x, c.y + R.HH + 33);
    if (Wd.t[kk] === T.GRASS) {
      ctx.fillStyle = tintCache[kk] || (tintCache[kk] = R.grassTint(i, j, S.seed));
      ctx.beginPath(); ctx.moveTo(c.x, c.y - R.HH); ctx.lineTo(c.x + R.HW, c.y); ctx.lineTo(c.x, c.y + R.HH); ctx.lineTo(c.x - R.HW, c.y); ctx.fill();
    }
  }
  // объекты и существа
  const list = [];
  for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
    const kk = idx(i, j), o = getObj(kk); if (!o) continue;
    const c = R.proj(i + .5 + (o.ox || 0), j + .5 + (o.oy || 0)); if (!vis(c, tall)) continue;
    list.push({ d: o.t === 'b' || D.BUILD[o.t] ? i + j + 1 : i + j + 1 + (o.ox || 0) + (o.oy || 0), o, c, kk });
  }
  if (placing) { const g = placeTile(); list.push({ d: g.i + g.j + 1.01, ghost: g, c: R.proj(g.i + .5, g.j + .5) }); }
  for (const z of zombies) list.push({ d: z.x + z.y, z });
  for (const n of S.npcs) list.push({ d: n.x + n.y, n });
  list.push({ d: TRADER.x + TRADER.y, tr: 1 }, { d: S.car.x + S.car.y, car: 1 });
  if (!p.inCar) list.push({ d: p.x + p.y, pl: 1 });
  list.sort((a, b) => a.d - b.d);
  const pd = p.x + p.y, ch = S.char, w = W_();
  for (const e of list) {
    if (e.o) {
      const o = e.o, c = e.c;
      if (o.t === 'b') {
        const top = c.y + R.HH + 33 - 127 - 32 * o.floors.length - (o.roof >= 0 ? 20 : 0);
        const cover = e.d > pd + .5 && Math.abs(pc.x - c.x) < 62 && pc.y < c.y + 40 && pc.y > top;
        if (cover) ctx.globalAlpha = .35;
        R.drawBuilding(ctx, c, o); ctx.globalAlpha = 1;
        if (o.lm && !o.done) marker(c.x, top - 6, t);
      }
      else if (o.t === 'tree') R.drawTree(ctx, c, o, t, e.kk);
      else if (o.t === 'rock') R.drawRock(ctx, c, o);
      else if (o.t === 'bush') R.drawBush(ctx, c, o);
      else if (o.t === 'car') R.drawWreck(ctx, c, o);
      else if (o.t === 'pump') R.drawPump(ctx, c);
      else R.drawCamp(ctx, c, o, t);
    } else if (e.ghost) {
      const g = e.ghost, c = e.c; ctx.globalAlpha = .5 + Math.sin(t * 6) * .15;
      ctx.fillStyle = g.ok ? '#7fd36a' : '#e2553b'; ctx.beginPath(); ctx.moveTo(c.x, c.y - R.HH); ctx.lineTo(c.x + R.HW, c.y); ctx.lineTo(c.x, c.y + R.HH); ctx.lineTo(c.x - R.HW, c.y); ctx.fill();
      R.drawCamp(ctx, c, { t: placing.k, hp: 999 }, t); ctx.globalAlpha = 1;
    } else if (e.z) {
      const z = e.z; R.drawHuman(ctx, z.x, z.y, { walk: z.walk, fx: z.fx, zombie: 1, skin: z.skin, shirt: z.shirt, pants: '#2e2a26', hair: '#3a3a2a', hairStyle: 3, hurt: z.hurt, big: z.kind === 'big', bar: z.hp / z.max });
    } else if (e.n) {
      const n = e.n; R.drawHuman(ctx, n.x, n.y, { ...n.look, walk: n.walk, fx: n.fx, weapon: 'club', label: n.guest ? '«' + n.guest.name + '»' : n.name, labelCol: n.guest ? '#e8c27a' : '#efe4d0', bar: n.hp / 60 });
    } else if (e.tr) R.drawHuman(ctx, TRADER.x, TRADER.y, { skin: '#d9a982', shirt: '#5b6b47', pants: '#3a3a30', hair: '#9a9a9a', hairStyle: 0, walk: 0, fx: -1, weapon: 'shotgun', label: 'Сорока · торговец', labelCol: '#e8c27a' });
    else if (e.car) R.drawCar(ctx, S.car);
    else if (e.pl) R.drawHuman(ctx, p.x, p.y, { skin: D.LOOK.skin[ch.skin], hair: D.LOOK.hair[ch.hair], hairStyle: ch.style, shirt: D.LOOK.jacket[ch.jacket], pants: D.LOOK.pants[ch.pants], fem: ch.fem, walk: p.walk, fx: R.proj(p.fx, p.fy).x >= 0 ? 1 : -1, atk: p.atk, rate: w.rate, weapon: S.inv.eq });
  }
  for (const q of parts) { const c = R.proj(q.x, q.y); ctx.globalAlpha = Math.min(1, q.life * 2); ctx.fillStyle = q.col; ctx.fillRect(c.x - 1.2, c.y - q.z - 1.2, 2.4, 2.4); }
  ctx.globalAlpha = 1; ctx.strokeStyle = '#ffe9a8'; ctx.lineWidth = 1.2;
  for (const s of shots) { const a = R.proj(s.a.x, s.a.y), b = R.proj(s.b.x, s.b.y); ctx.beginPath(); ctx.moveTo(a.x + 4, a.y - 12); ctx.lineTo(b.x, b.y - 12); ctx.stroke(); }
  ctx.font = 'bold 9px sans-serif'; ctx.textAlign = 'center';
  for (const f2 of floats) { const c = R.proj(f2.x, f2.y), y = c.y - 30 - (1.3 - f2.t) * 18; ctx.globalAlpha = Math.min(1, f2.t * 2); ctx.fillStyle = '#000'; ctx.fillText(f2.txt, c.x + .7, y + .7); ctx.fillStyle = f2.col; ctx.fillText(f2.txt, c.x, y); }
  ctx.globalAlpha = 1;
  // свет
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const hr = hour(), dk = darkness();
  if (hr > 17 && hr < 21) { ctx.fillStyle = `rgba(255,110,40,${.1 * Math.sin((hr - 17) / 4 * Math.PI)})`; ctx.fillRect(0, 0, cv.width, cv.height); }
  if (dk > 0) {
    lx.globalCompositeOperation = 'source-over'; lx.clearRect(0, 0, lc.width, lc.height); lx.fillStyle = `rgba(6,8,26,${dk + .1})`; lx.fillRect(0, 0, lc.width, lc.height);
    lx.globalCompositeOperation = 'destination-out';
    const light = (x, y, r, a) => { const c = R.proj(x, y), sx = c.x * k + ox, sy = (c.y - 10) * k + oy, rr = r * k; const g = lx.createRadialGradient(sx, sy, 0, sx, sy, rr); g.addColorStop(0, `rgba(0,0,0,${a})`); g.addColorStop(1, 'rgba(0,0,0,0)'); lx.fillStyle = g; lx.fillRect(sx - rr, sy - rr, rr * 2, rr * 2); };
    light(p.x, p.y, 120, .85);
    for (const e of campObjs()) if (e.o.t === 'fire') light(e.k % N + .5, fl(e.k / N) + .5, 210 + Math.sin(t * 9) * 8, 1);
    if (p.inCar) light(S.car.x + Math.cos(S.car.ang) * 1.4, S.car.y + Math.sin(S.car.ang) * 1.4, 150, .9);
    ctx.drawImage(lc, 0, 0);
  }
  questArrow(k, ox, oy);
  if (flash > 0) { ctx.fillStyle = `rgba(180,0,0,${flash})`; ctx.fillRect(0, 0, cv.width, cv.height); }
  if (p.hp < maxHP() * .35) { const g = ctx.createRadialGradient(cv.width / 2, cv.height / 2, cv.height * .3, cv.width / 2, cv.height / 2, cv.width * .7); g.addColorStop(0, 'rgba(120,0,0,0)'); g.addColorStop(1, `rgba(120,0,0,${.45 - p.hp / maxHP()})`); ctx.fillStyle = g; ctx.fillRect(0, 0, cv.width, cv.height); }
  drawMini();
}
function marker(x, y, t) { const b = Math.sin(t * 4) * 2; ctx.fillStyle = '#e8c27a'; ctx.beginPath(); ctx.moveTo(x - 5, y - 12 + b); ctx.lineTo(x + 5, y - 12 + b); ctx.lineTo(x, y - 4 + b); ctx.fill(); }
function questArrow(k, ox, oy) {
  const q = D.QUESTS[S.q]; if (!q || !q.target) return;
  const tg = PL(q.target), c = R.proj(tg.x, tg.y), sx = c.x * k + ox, sy = (c.y - 30) * k + oy, m = 60 * DPR;
  const inside = sx > m && sx < cv.width - m && sy > m && sy < cv.height - m;
  const d = Math.round(dist(S.p, tg) * 10);
  ctx.font = `bold ${12 * DPR}px sans-serif`; ctx.textAlign = 'center';
  if (inside) return;
  const cx = cv.width / 2, cy = cv.height / 2, a = Math.atan2(sy - cy, sx - cx);
  const ex = clamp(cx + Math.cos(a) * cv.width, m, cv.width - m), ey = clamp(cy + Math.sin(a) * cv.height, m * 1.6, cv.height - m);
  ctx.save(); ctx.translate(ex, ey); ctx.rotate(a); ctx.fillStyle = '#e8c27a'; ctx.strokeStyle = '#000a'; ctx.lineWidth = 2 * DPR;
  ctx.beginPath(); ctx.moveTo(16 * DPR, 0); ctx.lineTo(-8 * DPR, -10 * DPR); ctx.lineTo(-8 * DPR, 10 * DPR); ctx.closePath(); ctx.stroke(); ctx.fill(); ctx.restore();
  ctx.fillStyle = '#000'; ctx.fillText(d + ' м', ex + 1, ey + 26 * DPR + 1); ctx.fillStyle = '#e8c27a'; ctx.fillText(d + ' м', ex, ey + 26 * DPR);
}
const mc = $('mini'), mx = mc.getContext('2d');
function drawMini() {
  const s = 3, p = S.p, px = p.x - p.y + N, py = (p.x + p.y) / 2;
  mx.setTransform(1, 0, 0, 1, 0, 0); mx.clearRect(0, 0, 120, 120); mx.save(); mx.beginPath(); mx.arc(60, 60, 60, 0, 7); mx.clip();
  mx.fillStyle = '#1d2a33'; mx.fillRect(0, 0, 120, 120); mx.imageSmoothingEnabled = false;
  mx.setTransform(s, 0, 0, s, 60 - px * s, 60 - py * s); mx.drawImage(mini, 0, 0); mx.drawImage(fogC, 0, 0);
  const q = D.QUESTS[S.q]; if (q && q.target) { const tg = PL(q.target); mx.fillStyle = '#e2553b'; mx.beginPath(); mx.arc(tg.x - tg.y + N, (tg.x + tg.y) / 2, 2, 0, 7); mx.fill(); }
  mx.restore(); mx.fillStyle = '#fff'; mx.beginPath(); mx.arc(60, 60, 3.5, 0, 7); mx.fill();
}

// ---------- HUD ----------
const cache = {};
const setH = (id, v) => { if (cache[id] !== v) { cache[id] = v; $(id).innerHTML = v; } };
function hud(dt) {
  const p = S.p, mh = maxHP();
  $('hpF').style.transform = `scaleX(${clamp(p.hp / mh, 0, 1)})`; setH('hpT', `Здоровье ${Math.ceil(clamp(p.hp, 0, mh))}/${mh}`);
  $('fdF').style.transform = `scaleX(${p.food / 100})`; setH('fdT', `Сытость ${Math.ceil(p.food)}`);
  $('xpF').style.transform = `scaleX(${S.xp / D.xpFor(S.lvl)})`; setH('xpT', `Ур. ${S.lvl}${S.sp ? ' · есть очко навыка' : ''}`);
  const h = hour(), hh = fl(h), mm = fl((h - hh) * 6) * 10;
  setH('clock', `День ${S.day} · ${String(hh).padStart(2, '0')}:${String(mm).padStart(2, '0')}`);
  setH('tokens', `Жетоны ${S.res.tokens}`);
  const q = D.QUESTS[S.q] || D.QUESTS[D.QUESTS.length - 1]; setH('qT', q.title); setH('qX', q.text);
  const at = actTarget(); setH('bAct', at ? ACT_LABEL[at.k] : 'Действие'); $('bAct').classList.toggle('hot', !!at);
  const w = W_(); setH('bAtk', p.inCar ? '—' : w.gun ? `${w.name.split(' ')[0]}<br><small>${S.res[w.ammo] || 0}</small>` : 'Удар');
  $('prog').hidden = !task; if (task) $('progF').style.transform = `scaleX(${task.el / task.time})`;
  if (toastT > 0) { toastT -= dt; if (toastT <= 0) $('toast').classList.remove('on'); }
}

// ---------- сохранение ----------
function save() { if (!S) return; try { S.fog = packFog(); localStorage.setItem(D.SAVE_KEY, JSON.stringify(S)); } catch (e) { } }
function load() { try { const d = JSON.parse(localStorage.getItem(D.SAVE_KEY)); if (d && d.v === 2) { S = d; return true; } } catch (e) { } return false; }
addEventListener('visibilitychange', () => { if (document.hidden) save(); });

// ---------- создание персонажа ----------
const ch = { name: 'Алексей', fem: false, skin: 1, hair: 1, style: 0, jacket: 0, pants: 0, origin: 'hunter' };
function seg(id, items, key, onPick) {
  const el = $(id); el.innerHTML = items.map((v, n) => `<button type="button" data-n="${n}" aria-pressed="${ch[key] === n}">${v}</button>`).join('');
  el.onclick = e => { const b = e.target.closest('button'); if (!b) return; ch[key] = +b.dataset.n; onPick && onPick(); buildCreate(); };
}
function swatch(id, cols, key) {
  const el = $(id); el.innerHTML = cols.map((c, n) => `<button type="button" data-n="${n}" aria-pressed="${ch[key] === n}" style="background:${c}" aria-label="Цвет ${n + 1}"></button>`).join('');
  el.onclick = e => { const b = e.target.closest('button'); if (!b) return; ch[key] = +b.dataset.n; buildCreate(); };
}
function buildCreate() {
  const sex = $('cSex'); sex.innerHTML = ['Мужчина', 'Женщина'].map((v, n) => `<button type="button" data-n="${n}" aria-pressed="${+ch.fem === n}">${v}</button>`).join('');
  sex.onclick = e => { const b = e.target.closest('button'); if (!b) return; ch.fem = b.dataset.n === '1'; if (ch.fem && ch.style === 0) ch.style = 1; if (ch.fem && ch.name === 'Алексей') ch.name = $('cName').value = 'Алёна'; if (!ch.fem && ch.name === 'Алёна') ch.name = $('cName').value = 'Алексей'; buildCreate(); };
  swatch('cSkin', D.LOOK.skin, 'skin'); seg('cStyle', D.LOOK.styles, 'style'); swatch('cHair', D.LOOK.hair, 'hair'); swatch('cJacket', D.LOOK.jacket, 'jacket'); swatch('cPants', D.LOOK.pants, 'pants');
  $('cOrigin').innerHTML = Object.entries(D.ORIGINS).map(([k, o]) => `<button type="button" data-o="${k}" aria-pressed="${ch.origin === k}">${o.name}<small>${o.text}</small></button>`).join('');
}
$('cOrigin').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { ch.origin = b.dataset.o; buildCreate(); } });
$('cName').addEventListener('input', e => { ch.name = e.target.value; });
const pv = $('pv'), px2 = pv.getContext('2d');
function drawPreview(t) {
  px2.setTransform(1, 0, 0, 1, 0, 0); px2.clearRect(0, 0, pv.width, pv.height);
  const s = 3.6 / R.HUMAN; px2.setTransform(s, 0, 0, s, pv.width / 2, pv.height * .92);
  R.drawHuman(px2, 0, 0, { skin: D.LOOK.skin[ch.skin], hair: D.LOOK.hair[ch.hair], hairStyle: ch.style, shirt: D.LOOK.jacket[ch.jacket], pants: D.LOOK.pants[ch.pants], fem: ch.fem, walk: Math.sin(t * 2) * .3, fx: 1, weapon: D.ORIGINS[ch.origin].weapon || 'fists' });
  $('pvName').textContent = (ch.name || 'Без имени') + ' · ' + D.ORIGINS[ch.origin].name;
}
$('cform').addEventListener('submit', e => {
  e.preventDefault(); ch.name = ($('cName').value || 'Выживший').trim().slice(0, 16);
  const o = D.ORIGINS[ch.origin], seed = (Math.random() * 1e9) | 0;
  S = {
    v: 2, seed, char: { ...ch }, zoom: 1, time: DAY * .04, day: 1, lastDawn: 0, q: 0, lvl: 1, xp: 0, sp: 0,
    p: { x: D.PLACES.wake.x, y: D.PLACES.wake.y, hp: 100, food: 70, fx: 1, fy: 0, walk: 0, atk: 0, inCar: false },
    skills: { melee: 0, guns: 0, survival: 0, craft: 0, vitality: 0, ...o.skills },
    res: Object.fromEntries(Object.keys(D.RES).map(k => [k, o.start[k] || 0])),
    inv: { weapons: ['fists'].concat(o.weapon ? [o.weapon] : []), eq: o.weapon || 'fists' },
    car: { x: 59.5, y: 57.3, ang: 2.3, sp: 0, hp: 100 }, flags: {}, notes: {}, stats: { wood: 0, stone: 0, kills: 0 }, mods: {}, npcs: [],
  };
  S.p.hp = maxHP();
  $('create').hidden = true; start(true);
});

// ---------- запуск ----------
function start(fresh) {
  initWorld(); updateCamp(); reveal();
  $('title').hidden = true; $('hud').hidden = false; paused = false;
  try { if (matchMedia('(pointer:coarse)').matches) document.documentElement.requestFullscreen?.().then(() => screen.orientation?.lock?.('landscape')).catch(() => { }); } catch (e) { }
  if (fresh) dialog('Поляна', `${S.char.name} очнулся среди сосен. Голова гудит, во рту привкус гари. Вокруг ни души — только ветер и далёкий вой. Надо добыть дерево и камень, сделать инструмент и найти, где переночевать.`, [['Встать', () => { }]]);
  save();
}
let proN = 0;
function showPro() { $('proText').textContent = D.PROLOGUE[proN]; $('proNext').textContent = proN < D.PROLOGUE.length - 1 ? 'Далее' : 'Создать персонажа'; }
$('proNext').onclick = () => { if (++proN >= D.PROLOGUE.length) toCreate(); else showPro(); };
$('proSkip').onclick = () => toCreate();
function toCreate() { $('pro').hidden = true; $('create').hidden = false; buildCreate(); }
$('bNew').onclick = () => {
  const go = () => { $('title').hidden = true; proN = 0; showPro(); $('pro').hidden = false; };
  if (localStorage.getItem(D.SAVE_KEY)) dialog('Новая игра?', 'Текущее сохранение будет потеряно.', [['Да', go], ['Нет', () => { }]]); else go();
};
$('bContinue').onclick = () => { if (S || load()) start(false); };

function frame(ts) {
  const t = ts / 1000, dt = Math.min(.05, t - lastT || 0); lastT = t;
  if (S && !$('hud').hidden) { if (!paused) update(dt); render(t, dt); hud(dt); }
  if (!$('create').hidden) drawPreview(t);
  requestAnimationFrame(frame);
}
window.__pepel = { get S() { return S; }, zombies, action, attack, step: (sec, dt = 1 / 30) => { for (let n = 0; n < sec / dt; n++) if (!paused) update(dt); render(lastT, dt); hud(dt); }, get W() { return Wd; }, getObj, D }; // для отладки и автотестов

R.loadAtlas().then(a => {
  META = a.meta; $('loadMsg').textContent = 'Играть лучше горизонтально. На компьютере: WASD, пробел, E, B, I — сумка, M — карта.';
  try { if (localStorage.getItem(D.SAVE_KEY)) $('bContinue').hidden = false; } catch (e) { }
  requestAnimationFrame(frame);
}).catch(e => { $('loadMsg').textContent = 'Ошибка загрузки: ' + e.message; });
