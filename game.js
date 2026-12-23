'use strict';
// «Пепел» — прототип ядра. Мир в тайловых координатах (x,y), экран — изометрия 2:1.
{
const TW = 132, HW = 66, HH = 33, N = 56, DAY = 240, SAVE = 'pepel-save-v1';
const $ = id => document.getElementById(id);
const cv = $('cv'), ctx = cv.getContext('2d');
const lc = document.createElement('canvas'), lx = lc.getContext('2d');
let W = 0, H = 0, DPR = 1, Z = 1;
function resize() {
  DPR = Math.min(2, devicePixelRatio || 1); W = innerWidth; H = innerHeight;
  cv.width = lc.width = W * DPR | 0; cv.height = lc.height = H * DPR | 0;
  Z = Math.max(.5, Math.min(1.2, H / 480));
}
addEventListener('resize', resize); resize();

const proj = (x, y) => ({ x: (x - y) * HW, y: (x + y) * HH });
const unproj = (sx, sy) => ({ x: (sx / HW + sy / HH) / 2, y: (sy / HH - sx / HW) / 2 });
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const dist = (a, b) => Math.hypot(a.x - b.x, a.y - b.y);
const idx = (i, j) => j * N + i;
const inMap = (i, j) => i >= 0 && j >= 0 && i < N && j < N;

// ---------- ассеты ----------
const GROUND = ['grass', 'dirt', 'water', 'asphalt', 'sand'];
const RUINS = 14, DIRS = ['E', 'SE', 'S', 'SW', 'W', 'NW', 'N', 'NE'];
const names = [...GROUND, 'shelter', 'workshop', 'farm', ...Array.from({ length: RUINS }, (_, i) => 'ruin' + i), ...DIRS.map(d => 'car_' + d)];
const IMG = {};
const loadAll = () => Promise.all(names.map(n => new Promise(r => { const i = new Image(); i.onload = i.onerror = r; i.src = 'assets/' + n + '.png'; IMG[n] = i; })));
function tint(img, col) { // руины темнее и грязнее живых построек
  const c = document.createElement('canvas'); c.width = img.width; c.height = img.height;
  const g = c.getContext('2d'); g.drawImage(img, 0, 0); g.globalCompositeOperation = 'source-atop';
  g.fillStyle = col; g.fillRect(0, 0, c.width, c.height); return c;
}

// ---------- звук (синтез, без файлов) ----------
let AC = null;
function sfx(type) {
  try {
    AC = AC || new (window.AudioContext || window.webkitAudioContext)();
    const o = AC.createOscillator(), g = AC.createGain(), t = AC.currentTime;
    const P = { hit: [140, 60, .12, 'square', .08], chop: [320, 180, .08, 'triangle', .1], shot: [900, 80, .15, 'sawtooth', .12], pick: [600, 900, .1, 'sine', .08], groan: [90, 70, .5, 'sawtooth', .03], hurt: [220, 110, .2, 'square', .1] }[type];
    o.type = P[3]; o.frequency.setValueAtTime(P[0], t); o.frequency.exponentialRampToValueAtTime(P[1], t + P[2]);
    g.gain.setValueAtTime(P[4], t); g.gain.exponentialRampToValueAtTime(.001, t + P[2]);
    o.connect(g).connect(AC.destination); o.start(t); o.stop(t + P[2]);
  } catch (e) { }
}

// ---------- мир ----------
function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function hash(i, j, s) { let h = (i * 374761393 + j * 668265263 + s * 982451653) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; }
function noise(x, y, s) {
  const i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j, u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
  const a = hash(i, j, s), b = hash(i + 1, j, s), c = hash(i, j + 1, s), d = hash(i + 1, j + 1, s);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
const TOWN = [20, 20, 42, 42], CAMP = { x: 9.5, y: 9.5 };
const inTown = (i, j) => i >= TOWN[0] && j >= TOWN[1] && i < TOWN[2] && j < TOWN[3];
const isRoad = (i, j) => i % 6 === 2 || i % 6 === 3 || j % 6 === 2 || j % 6 === 3; // улицы в две полосы
function genTiles(seed) {
  const t = new Uint8Array(N * N);
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
    const n = noise(i / 7, j / 7, seed) * .7 + noise(i / 3, j / 3, seed + 1) * .3;
    let g = 0;
    if (inTown(i, j)) { const h = hash(i, j, seed + 2); g = isRoad(i, j) ? 3 : h < .3 ? 0 : h < .65 ? 1 : 3; }
    else if (Math.hypot(i - CAMP.x, j - CAMP.y) < 5) g = 0;
    else if (n < .27) g = 2; else if (n < .31) g = 4; else if (n > .74) g = 1;
    if (i === 0 || j === 0 || i === N - 1 || j === N - 1) g = 2;
    t[idx(i, j)] = g;
  }
  return t;
}
function genObjects(seed, tiles) {
  const o = {}, r = rng(seed + 7);
  for (let j = 1; j < N - 1; j++) for (let i = 1; i < N - 1; i++) {
    const k = idx(i, j), g = tiles[k];
    if (inTown(i, j)) {
      if (!isRoad(i, j) && r() < .6)
        o[k] = { t: 'ruin', v: (r() * RUINS) | 0, loot: { scrap: 1 + (r() * 4 | 0), food: r() < .6 ? 1 + (r() * 3 | 0) : 0, ammo: r() < .3 ? 2 + (r() * 4 | 0) : 0 } };
    } else if (g === 0 && Math.hypot(i - CAMP.x, j - CAMP.y) > 3.2 && r() < .2) o[k] = { t: 'tree', s: .8 + r() * .5 };
    else if (g === 1 && r() < .05) o[k] = { t: 'tree', s: .7 + r() * .3 };
  }
  return o;
}

// ---------- постройки ----------
const BUILD = {
  barricade: { name: 'Баррикада', cost: { wood: 3 }, hp: 140, solid: 1 },
  fire: { name: 'Костёр', cost: { wood: 4 }, hp: 60 },
  shelter: { name: 'Укрытие', cost: { wood: 10, scrap: 4 }, hp: 320, solid: 1, beds: 3 },
  farm: { name: 'Огород', cost: { wood: 6, scrap: 2 }, hp: 90 },
  workshop: { name: 'Мастерская', cost: { wood: 8, scrap: 8 }, hp: 260, solid: 1 },
  gun: { name: 'Пистолет', cost: { scrap: 6 }, craft: 1, need: 'workshop' },
};
const RES = [['wood', 'Дерево'], ['scrap', 'Лом'], ['food', 'Еда'], ['ammo', 'Патроны']];
const NAMES_P = ['Аня', 'Глеб', 'Марат', 'Вера', 'Тимур', 'Лиза', 'Семён', 'Ольга', 'Костя', 'Дина', 'Рустам', 'Нина', 'Егор', 'Зоя'];
const SHIRTS = ['#3f6fb0', '#b0603f', '#5f8f4a', '#8a4fa0', '#c2a23a', '#3a8f8f', '#a03a4f'];
const GROUPS = ['Ржавые', 'Дети моста', 'Последний рейс', 'Северный приход', 'Депо'];

// ---------- состояние ----------
let S = null, tiles = null, paused = true;
const zombies = [], parts = [], floats = [];
let task = null, placing = null, joy = { x: 0, y: 0 }, keys = {};

function newGame() {
  const seed = (Math.random() * 1e9) | 0;
  tiles = genTiles(seed);
  S = {
    seed, objs: genObjects(seed, tiles), time: DAY * .02, day: 1,
    p: { x: CAMP.x, y: CAMP.y + 1, hp: 100, fx: 1, fy: 0, walk: 0, atk: 0, inCar: false },
    car: { x: 33, y: 29, ang: 0, sp: 0, hp: 100 },
    res: { wood: 0, scrap: 0, food: 4, ammo: 0 },
    npcs: [], q: 0, flags: {}, stats: { wood: 0, scrap: 0, kills: 0 }, nextEvent: DAY * 2.2,
  };
  zombies.length = 0;
  for (let n = 0; n < 26; n++) spawnZombie(true);
  save();
}
function save() {
  if (!S) return;
  try { localStorage.setItem(SAVE, JSON.stringify(S)); } catch (e) { }
}
function load() {
  try {
    const d = JSON.parse(localStorage.getItem(SAVE)); if (!d || !d.seed) return false;
    S = d; tiles = genTiles(S.seed); zombies.length = 0;
    for (let n = 0; n < 22; n++) spawnZombie(true);
    return true;
  } catch (e) { return false; }
}
const has = t => Object.values(S.objs).some(o => o.t === t);
const count = t => Object.values(S.objs).filter(o => o.t === t).length;
const beds = () => count('shelter') * BUILD.shelter.beds;

// ---------- коллизии ----------
function solidAt(i, j) {
  if (!inMap(i, j)) return true;
  if (tiles[idx(i, j)] === 2) return true;
  const o = S.objs[idx(i, j)];
  return !!o && (o.t === 'ruin' || o.t === 'tree' || (BUILD[o.t] && BUILD[o.t].solid));
}
function blocked(x, y, r) {
  return solidAt(Math.floor(x - r), Math.floor(y - r)) || solidAt(Math.floor(x + r), Math.floor(y - r)) ||
    solidAt(Math.floor(x - r), Math.floor(y + r)) || solidAt(Math.floor(x + r), Math.floor(y + r));
}
function move(e, dx, dy, r) {
  let hit = false;
  if (!blocked(e.x + dx, e.y, r)) e.x += dx; else hit = true;
  if (!blocked(e.x, e.y + dy, r)) e.y += dy; else hit = true;
  return hit;
}

// ---------- время ----------
const hour = () => ((S.time % DAY) / DAY * 24 + 6) % 24;
const isNight = () => { const h = hour(); return h >= 20.5 || h < 5; };
function darkness() {
  const h = hour();
  if (h >= 5 && h < 7) return .62 * (1 - (h - 5) / 2);
  if (h >= 7 && h < 18.5) return 0;
  if (h >= 18.5 && h < 21) return .62 * (h - 18.5) / 2.5;
  return .62;
}

// ---------- зомби ----------
function spawnZombie(initial, raid) {
  for (let tries = 0; tries < 40; tries++) {
    const i = 1 + Math.random() * (N - 2), j = 1 + Math.random() * (N - 2);
    if (blocked(i, j, .3)) continue;
    if (Math.hypot(i - CAMP.x, j - CAMP.y) < 9) continue;
    if (!initial && Math.hypot(i - S.p.x, j - S.p.y) < 11) continue;
    if (initial && !inTown(i | 0, j | 0) && Math.random() < .6) continue;
    const kind = S.day >= 3 && Math.random() < .15 ? 'big' : Math.random() < .2 ? 'fast' : 'walker';
    zombies.push({
      x: i, y: j, hp: kind === 'big' ? 240 : 100, max: kind === 'big' ? 240 : 100, kind,
      sp: kind === 'fast' ? 2.2 : kind === 'big' ? .9 : 1.25, walk: Math.random() * 6, cd: 0, raid: !!raid,
      wx: 0, wy: 0, wt: 0, shirt: ['#4a4f45', '#5b4a3e', '#3e4a5b', '#5b3e45'][(Math.random() * 4) | 0], fx: 1, hurt: 0,
    });
    return;
  }
}

// ---------- эффекты ----------
function burst(x, y, col, n) { for (let k = 0; k < n; k++) parts.push({ x, y, z: 20, vx: (Math.random() - .5) * 2, vy: (Math.random() - .5) * 2, vz: 40 + Math.random() * 60, life: .6 + Math.random() * .4, col }); }
function floatTxt(x, y, txt, col) { floats.push({ x, y, t: 1.2, txt, col: col || '#fff' }); }
let toastT = 0;
function toast(msg) { const t = $('toast'); t.textContent = msg; t.classList.add('on'); toastT = 2.4; }

// ---------- задания (сюжет ядра) ----------
const QUESTS = [
  ['Дерево', 'Наруби 8 дерева: подойди к дереву и нажми «Действие».', () => S.stats.wood >= 8],
  ['Лом', 'Обыщи руины в городе на юго-востоке и найди 4 лома.', () => S.stats.scrap >= 4],
  ['Огонь', 'Вернись к лагерю и построй костёр: кнопка «Строить».', () => has('fire')],
  ['Крыша', 'Построй укрытие рядом с костром.', () => has('shelter')],
  ['Первая ночь', 'Переживи ночь. Мертвецы идут на свет — держись у огня.', () => S.flags.night],
  ['Колёса', 'На улицах города брошена полицейская машина. Найди её и сядь за руль.', () => S.flags.drove],
  ['Люди', 'К лагерю идут выжившие. Встреть их у костра.', () => S.flags.met],
  ['Еда', 'Людей надо кормить. Построй огород.', () => has('farm')],
  ['Оборона', 'Поставь 5 баррикад вокруг лагеря.', () => count('barricade') >= 5],
  ['Оружие', 'Построй мастерскую и сделай в ней пистолет.', () => S.flags.gun],
  ['Свободная игра', 'Расширяй лагерь, принимай людей, торгуй и переживай ночи. Это конец прототипа ядра.', () => false],
];
function questTick() {
  const q = QUESTS[S.q]; if (!q) return;
  if (q[2]()) {
    toast('Задание выполнено: ' + q[0]); sfx('pick'); S.q++;
    if (S.q === 6) spawnGroup('refugee');
    save();
  }
}

// ---------- выжившие и группы ----------
function mkNpc(x, y, guest) {
  const free = NAMES_P.filter(n => !S.npcs.some(p => p.name === n));
  return { x, y, name: free[(Math.random() * free.length) | 0] || 'Незнакомец', hp: 60, walk: 0, fx: 1, guest, shirt: SHIRTS[(Math.random() * SHIRTS.length) | 0], tx: x, ty: y, wt: 0, cd: 0 };
}
function spawnGroup(kind) {
  const n = kind === 'trader' ? 1 : 2 + (Math.random() * 3 | 0);
  const name = kind === 'trader' ? 'Сорока' : GROUPS[(Math.random() * GROUPS.length) | 0];
  let sx = 4, sy = 20;
  for (let k = 0; k < 60; k++) { const x = 2 + Math.random() * 8, y = 16 + Math.random() * 10; if (!blocked(x, y, .4)) { sx = x; sy = y; break; } }
  for (let k = 0; k < n; k++) { const p = mkNpc(sx + k * .4, sy + k * .3, { kind, name, n }); S.npcs.push(p); }
  toast(kind === 'trader' ? 'В лагерь идёт торговец' : 'К лагерю идёт группа выживших');
}
function guestDialog(g) {
  const members = S.npcs.filter(p => p.guest && p.guest.name === g.name);
  const leave = () => { members.forEach(p => { p.guest.leaving = true; }); S.flags.met = true; };
  if (g.kind === 'trader') {
    const trade = (give, get) => () => {
      if (Object.entries(give).some(([k, v]) => S.res[k] < v)) { toast('Не хватает ресурсов'); return false; }
      for (const [k, v] of Object.entries(give)) S.res[k] -= v;
      for (const [k, v] of Object.entries(get)) S.res[k] += v;
      sfx('pick'); toast('Сделка'); return false;
    };
    dialog('Торговец «' + g.name + '»', 'Хожу между лагерями с тележкой. Меняю честно — почти.', [
      ['5 лома → 6 еды', trade({ scrap: 5 }, { food: 6 })],
      ['4 еды → 6 патронов', trade({ food: 4 }, { ammo: 6 })],
      ['6 дерева → 3 лома', trade({ wood: 6 }, { scrap: 3 })],
      ['Уйти', leave],
    ]);
    return;
  }
  const people = members.length;
  dialog('Группа «' + g.name + '»', `Нас ${people}. Мы шли от самой трассы, ночевали в машинах. Умеем рубить лес и растить еду. Примете нас в лагерь? Кроватей сейчас: ${beds()}, людей: ${S.npcs.filter(p => !p.guest).length}.`, [
    ['Принять', () => { members.forEach(p => { p.guest = null; }); S.flags.met = true; toast(`«${g.name}» теперь с вами: +${people}`); sfx('pick'); }],
    ['Отказать', leave],
  ]);
}
function npcTick(p, dt) {
  const home = campCenter();
  if (p.guest) {
    if (p.guest.leaving) { p.tx = 1; p.ty = 20; p.lt = (p.lt || 0) + dt; if (p.lt > 9) p.dead = true; }
    else {
      p.tx = S.p.x; p.ty = S.p.y;
      if (dist(p, S.p) < 2.6 && !p.guest.asked && !S.p.inCar) { S.npcs.filter(o => o.guest && o.guest.name === p.guest.name).forEach(o => o.guest.asked = true); guestDialog(p.guest); }
    }
  } else {
    p.wt -= dt;
    if (p.wt <= 0) { p.wt = 2 + Math.random() * 4; const r = isNight() ? 1.6 : 3.5; p.tx = home.x + (Math.random() - .5) * r * 2; p.ty = home.y + (Math.random() - .5) * r * 2; }
  }
  // защита: бьют ближайшего зомби
  p.cd -= dt;
  const z = nearestZombie(p, 1);
  if (z && p.cd <= 0 && !p.guest) { hitZombie(z, 15, p); p.cd = 1; }
  const dx = p.tx - p.x, dy = p.ty - p.y, d = Math.hypot(dx, dy);
  if (d > .3) { const s = (p.guest ? 1.6 : 1.1) * dt; move(p, dx / d * s, dy / d * s, .22); p.walk += dt * 9; p.fx = proj(dx, dy).x >= 0 ? 1 : -1; }
}
let camp = CAMP;
const campCenter = () => camp;
function findCamp() {
  let best = null;
  for (const [k, o] of Object.entries(S.objs)) if (o.t === 'fire' || o.t === 'shelter') { const k2 = +k; best = { x: (k2 % N) + .5, y: Math.floor(k2 / N) + .5 }; if (o.t === 'fire') break; }
  camp = best || CAMP;
}
let econT = 0;
function economy(dt) {
  econT += dt; if (econT < 12) return; econT = 0;
  const crew = S.npcs.filter(p => !p.guest);
  if (!crew.length) return;
  const farms = count('farm'), shops = count('workshop');
  crew.forEach((p, n) => {
    if (n < farms * 2) S.res.food += 1;
    else if (n < farms * 2 + shops) S.res.scrap += 1;
    else S.res.wood += 1;
  });
}
function dawn() {
  S.day++; S.flags.night = true;
  const crew = S.npcs.filter(p => !p.guest), eat = crew.length + 1;
  if (S.res.food >= eat) { S.res.food -= eat; toast(`День ${S.day}. Съедено еды: ${eat}`); }
  else {
    S.res.food = 0;
    if (crew.length) { const gone = crew[(Math.random() * crew.length) | 0]; S.npcs.splice(S.npcs.indexOf(gone), 1); toast(`День ${S.day}. Голод: ${gone.name} ушёл из лагеря`); }
    else { S.p.hp = Math.max(10, S.p.hp - 20); toast(`День ${S.day}. Ты голоден`); }
  }
  save();
}

// ---------- бой ----------
function nearestZombie(e, r) { let best = null, bd = r; for (const z of zombies) { const d = dist(e, z); if (d < bd) { bd = d; best = z; } } return best; }
function hitZombie(z, dmg, from) {
  z.hp -= dmg; z.hurt = .15; burst(z.x, z.y, '#7a1d14', 6); sfx('hit');
  const d = dist(z, from) || 1; move(z, (z.x - from.x) / d * .3, (z.y - from.y) / d * .3, .25);
  if (z.hp <= 0) {
    zombies.splice(zombies.indexOf(z), 1); S.stats.kills++; burst(z.x, z.y, '#5a1610', 14);
    if (Math.random() < .25) { const k = Math.random() < .5 ? 'scrap' : 'food'; S.res[k]++; floatTxt(z.x, z.y, '+1 ' + (k === 'scrap' ? 'лом' : 'еда'), '#e8c27a'); }
  }
}
function attack() {
  const p = S.p; if (S.p.inCar || p.atk > 0 || paused) return;
  if (S.flags.gun && S.res.ammo > 0) {
    const z = nearestZombie(p, 6.5);
    if (z) { S.res.ammo--; p.atk = .35; sfx('shot'); shots.push({ a: { x: p.x, y: p.y }, b: { x: z.x, y: z.y }, t: .08 }); hitZombie(z, 55, p); face(p, z.x - p.x, z.y - p.y); return; }
  }
  p.atk = .42; sfx('chop');
  let any = false;
  for (const z of [...zombies]) {
    const dx = z.x - p.x, dy = z.y - p.y, d = Math.hypot(dx, dy);
    if (d < 1.15 && (d < .6 || (dx * p.fx + dy * p.fy) / d > .2)) { hitZombie(z, 36, p); any = true; }
  }
  if (!any) { const z = nearestZombie(p, 1.4); if (z) { face(p, z.x - p.x, z.y - p.y); hitZombie(z, 36, p); } }
}
const shots = [];
function face(e, dx, dy) { const d = Math.hypot(dx, dy); if (d > 0.001) { e.fx = dx / d; e.fy = dy / d; } }

function zombieTick(z, dt) {
  z.walk += dt * z.sp * 5; z.cd -= dt; z.hurt -= dt;
  const night = isNight(), p = S.p, tgtP = p.inCar ? S.car : p;
  let tx = null, ty = null, sense = night ? 10 : 6.5;
  const dp = dist(z, tgtP);
  if (dp < sense) { tx = tgtP.x; ty = tgtP.y; }
  else {
    let np = null, nd = 5; for (const n of S.npcs) { const d = dist(z, n); if (d < nd) { nd = d; np = n; } }
    if (np) { tx = np.x; ty = np.y; }
    else if (z.raid || (night && dist(z, campCenter()) < 22)) { const c = campCenter(); tx = c.x; ty = c.y; }
  }
  if (tx === null) {
    z.wt -= dt;
    if (z.wt <= 0) { z.wt = 2 + Math.random() * 4; const a = Math.random() * 6.28; z.wx = Math.cos(a) * .35; z.wy = Math.sin(a) * .35; if (Math.random() < .4) { z.wx = z.wy = 0; } }
    move(z, z.wx * dt, z.wy * dt, .25);
    if (z.wx) z.fx = proj(z.wx, z.wy).x >= 0 ? 1 : -1;
    if (Math.random() < dt * .02 && dp < 9) sfx('groan');
    return;
  }
  const dx = tx - z.x, dy = ty - z.y, d = Math.hypot(dx, dy);
  z.fx = proj(dx, dy).x >= 0 ? 1 : -1;
  if (d > .55) {
    // мягкое расталкивание соседей
    let sx = 0, sy = 0;
    for (const o of zombies) if (o !== z) { const ex = z.x - o.x, ey = z.y - o.y, e = ex * ex + ey * ey; if (e < .25 && e > 0) { sx += ex / e * .05; sy += ey / e * .05; } }
    const s = z.sp * dt, hit = move(z, (dx / d + sx) * s, (dy / d + sy) * s, .25);
    if (hit && z.cd <= 0) { // ломает постройку на пути
      const ti = Math.floor(z.x + dx / d * .6), tj = Math.floor(z.y + dy / d * .6), o = S.objs[idx(ti, tj)];
      if (o && BUILD[o.t]) { o.hp -= z.kind === 'big' ? 30 : 12; z.cd = 1.1; burst(ti + .5, tj + .5, '#8a6a35', 5); sfx('hit'); if (o.hp <= 0) { delete S.objs[idx(ti, tj)]; toast(BUILD[o.t].name + ' разрушена'); } }
    }
  } else if (z.cd <= 0) {
    z.cd = 1.1;
    if (dp <= .7 && !p.inCar) { p.hp -= z.kind === 'big' ? 18 : 9; sfx('hurt'); burst(p.x, p.y, '#b02a1a', 5); flash = .3; }
    else for (const n of S.npcs) if (dist(z, n) < .7) { n.hp -= 10; if (n.hp <= 0) { n.dead = true; toast(n.name + ' погиб'); } }
  }
}

// ---------- машина ----------
function carTick(dt) {
  const c = S.car, p = S.p;
  if (p.inCar) {
    const m = Math.hypot(joy.x, joy.y);
    if (m > .15) {
      const w = unproj(joy.x, joy.y), ta = Math.atan2(w.y, w.x);
      let da = ta - c.ang; while (da > Math.PI) da -= 6.283; while (da < -Math.PI) da += 6.283;
      const back = Math.abs(da) > 2.4 && c.sp < 1;
      if (back) c.sp = Math.max(-2, c.sp - 6 * dt);
      else { c.ang += clamp(da, -2.6 * dt, 2.6 * dt); c.sp = Math.min(7.5 * m, c.sp + 5 * dt); }
    } else c.sp *= Math.pow(.25, dt);
  } else c.sp *= Math.pow(.05, dt);
  if (Math.abs(c.sp) > .02) {
    const hit = move(c, Math.cos(c.ang) * c.sp * dt, Math.sin(c.ang) * c.sp * dt, .3);
    if (hit) { if (Math.abs(c.sp) > 3) { c.hp -= 4; sfx('hit'); } c.sp *= -.3; }
    if (Math.abs(c.sp) > 1.8) for (const z of [...zombies]) if (dist(z, c) < .7) { hitZombie(z, 45 * Math.abs(c.sp), c); c.sp *= .85; }
  }
  if (p.inCar) { p.x = c.x; p.y = c.y; }
}

// ---------- действия ----------
function actionTarget() {
  const p = S.p;
  if (p.inCar) return { kind: 'exit' };
  if (dist(p, S.car) < 1.3) return { kind: 'car' };
  let best = null, bd = 1.45;
  const i0 = Math.floor(p.x), j0 = Math.floor(p.y);
  for (let j = j0 - 2; j <= j0 + 2; j++) for (let i = i0 - 2; i <= i0 + 2; i++) {
    const o = inMap(i, j) && S.objs[idx(i, j)]; if (!o) continue;
    if (o.t !== 'tree' && !(o.t === 'ruin' && !o.done) && o.t !== 'fire') continue;
    const d = Math.hypot(i + .5 - p.x, j + .5 - p.y); if (d < bd) { bd = d; best = { kind: o.t, i, j, o }; }
  }
  return best;
}
function action() {
  if (paused || task) return;
  const t = actionTarget(); if (!t) { toast('Рядом ничего нет'); return; }
  const p = S.p;
  if (t.kind === 'exit') { p.inCar = false; const c = S.car; for (const [ox, oy] of [[0, .8], [.8, 0], [0, -.8], [-.8, 0]]) if (!blocked(c.x + ox, c.y + oy, .25)) { p.x = c.x + ox; p.y = c.y + oy; break; } return; }
  if (t.kind === 'car') { if (S.car.hp <= 0) { toast('Машина разбита'); return; } p.inCar = true; S.flags.drove = true; sfx('pick'); return; }
  if (t.kind === 'fire') { if (S.res.food > 0 && p.hp < 100) { S.res.food--; p.hp = Math.min(100, p.hp + 30); toast('Поел у костра: +30 здоровья'); } else toast(p.hp >= 100 ? 'Ты сыт и здоров' : 'Нет еды'); return; }
  face(p, t.i + .5 - p.x, t.j + .5 - p.y);
  task = { t, time: t.kind === 'tree' ? 1.1 : 1.8, el: 0, x: p.x, y: p.y };
}
function finishTask() {
  const { t } = task; task = null;
  if (t.kind === 'tree') { delete S.objs[idx(t.i, t.j)]; const w = 2 + (Math.random() * 2 | 0); S.res.wood += w; S.stats.wood += w; floatTxt(t.i + .5, t.j + .5, '+' + w + ' дерево', '#c9a06a'); burst(t.i + .5, t.j + .5, '#6b8f3a', 10); sfx('chop'); }
  if (t.kind === 'ruin') {
    t.o.done = true; const L = t.o.loot, got = [];
    if (L.scrap) { S.res.scrap += L.scrap; S.stats.scrap += L.scrap; got.push('+' + L.scrap + ' лом'); }
    if (L.food) { S.res.food += L.food; got.push('+' + L.food + ' еда'); }
    if (L.ammo) { S.res.ammo += L.ammo; got.push('+' + L.ammo + ' патроны'); }
    floatTxt(t.i + .5, t.j + .5, got.join('  ') || 'пусто', '#e8c27a'); sfx('pick');
    if (Math.random() < .35) { spawnNear(t.i + .5, t.j + .5); toast('Шум привлёк мертвецов'); }
  }
}
function spawnNear(x, y) { for (let n = 0; n < 2; n++) { const before = zombies.length; spawnZombie(true); if (zombies.length > before) { const z = zombies[zombies.length - 1]; for (let k = 0; k < 20; k++) { const a = Math.random() * 6.28, nx = x + Math.cos(a) * 4, ny = y + Math.sin(a) * 4; if (!blocked(nx, ny, .3)) { z.x = nx; z.y = ny; break; } } } } }

// ---------- стройка ----------
function canPay(c) { return Object.entries(c).every(([k, v]) => S.res[k] >= v); }
function costTxt(c) { return Object.entries(c).map(([k, v]) => v + ' ' + RES.find(r => r[0] === k)[1].toLowerCase()).join(', '); }
function openBuild() {
  if (paused || S.p.inCar) return;
  const bar = $('buildbar');
  if (!bar.hidden) { bar.hidden = true; return; }
  bar.innerHTML = Object.entries(BUILD).filter(([k]) => !(k === 'gun' && S.flags.gun)).map(([k, b]) =>
    `<button data-k="${k}" ${canPay(b.cost) && (!b.need || has(b.need)) ? '' : 'disabled'}>${b.name}<small>${costTxt(b.cost)}${b.need && !has(b.need) ? ' · нужна мастерская' : ''}</small></button>`).join('');
  bar.hidden = false;
}
$('buildbar').addEventListener('click', e => {
  const b = e.target.closest('button'); if (!b || b.disabled) return;
  const k = b.dataset.k, B = BUILD[k]; $('buildbar').hidden = true;
  if (B.craft) { for (const [r, v] of Object.entries(B.cost)) S.res[r] -= v; S.flags.gun = true; S.res.ammo += 6; toast('Пистолет готов: +6 патронов. Удар стреляет, пока есть патроны'); sfx('pick'); save(); return; }
  placing = { k, dir: 0 }; $('place').hidden = false; $('btns').hidden = true;
});
const AROUND = [[1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1], [0, -1], [1, -1]];
function placeTile() {
  const p = S.p, a = Math.atan2(p.fy, p.fx), base = Math.round(a / (Math.PI / 4)) & 7;
  const [dx, dy] = AROUND[(base + placing.dir) & 7];
  const i = Math.floor(p.x) + dx, j = Math.floor(p.y) + dy;
  const ok = inMap(i, j) && tiles[idx(i, j)] !== 2 && !S.objs[idx(i, j)] && dist({ x: i + .5, y: j + .5 }, S.car) > 1;
  return { i, j, ok };
}
$('bRot').onclick = () => { placing.dir++; };
$('bNo').onclick = () => { placing = null; $('place').hidden = true; $('btns').hidden = false; };
$('bOk').onclick = () => {
  const t = placeTile(), B = BUILD[placing.k];
  if (!t.ok) { toast('Сюда нельзя'); return; }
  if (!canPay(B.cost)) { toast('Не хватает ресурсов'); return; }
  for (const [r, v] of Object.entries(B.cost)) S.res[r] -= v;
  S.objs[idx(t.i, t.j)] = { t: placing.k, hp: B.hp };
  burst(t.i + .5, t.j + .5, '#c9a06a', 10); sfx('chop'); toast(B.name + ' построена');
  if (!canPay(B.cost) || !B.solid || placing.k !== 'barricade') $('bNo').onclick(); else placing.dir++;
  save();
};

// ---------- диалоги ----------
function dialog(title, text, btns) {
  paused = true; $('dTitle').textContent = title; $('dText').textContent = text;
  const box = $('dBtns'); box.innerHTML = '';
  btns.forEach(([label, fn]) => { const b = document.createElement('button'); b.textContent = label; b.onclick = () => { if (fn() !== false) close(); }; box.append(b); });
  $('dialog').hidden = false;
  function close() { $('dialog').hidden = true; paused = false; }
}
$('bMenu').onclick = () => dialog('Пауза', `День ${S.day}. Убито мертвецов: ${S.stats.kills}. Людей в лагере: ${S.npcs.filter(p => !p.guest).length}. Игра сохраняется сама.`, [
  ['Продолжить', () => { }],
  ['Новая игра', () => { dialog('Начать заново?', 'Текущий лагерь будет потерян.', [['Да, заново', () => { newGame(); paused = false; }], ['Нет', () => { }]]); return false; }],
]);

// ---------- ввод ----------
const joyEl = $('joy'), knob = $('knob');
let jid = null, jo = null;
joyEl.addEventListener('pointerdown', e => { jid = e.pointerId; jo = { x: e.clientX, y: e.clientY }; joyEl.setPointerCapture(jid); knob.style.display = 'block'; knob.style.left = jo.x + 'px'; knob.style.top = jo.y + 'px'; knob.style.setProperty('--bx', '0px'); knob.style.setProperty('--by', '0px'); });
joyEl.addEventListener('pointermove', e => {
  if (e.pointerId !== jid) return;
  let dx = e.clientX - jo.x, dy = e.clientY - jo.y; const d = Math.hypot(dx, dy), R = 55;
  if (d > R) { dx = dx / d * R; dy = dy / d * R; }
  joy.x = dx / R; joy.y = dy / R;
  knob.style.left = jo.x + dx + 'px'; knob.style.top = jo.y + dy + 'px'; knob.style.setProperty('--bx', -dx + 'px'); knob.style.setProperty('--by', -dy + 'px');
});
const joyEnd = e => { if (e.pointerId !== jid) return; jid = null; joy.x = joy.y = 0; knob.style.display = 'none'; };
joyEl.addEventListener('pointerup', joyEnd); joyEl.addEventListener('pointercancel', joyEnd);
const tap = (id, fn) => $(id).addEventListener('pointerdown', e => { e.preventDefault(); fn(); });
tap('bAtk', attack); tap('bAct', action); tap('bBuild', openBuild);
addEventListener('keydown', e => {
  keys[e.code] = true;
  if (e.code === 'Space') { e.preventDefault(); attack(); }
  if (e.code === 'KeyE') action();
  if (e.code === 'KeyB') openBuild();
  if (e.code === 'Enter' && placing) $('bOk').onclick();
  if (e.code === 'KeyR' && placing) placing.dir++;
  if (e.code === 'Escape' && placing) $('bNo').onclick();
});
addEventListener('keyup', e => { keys[e.code] = false; });
function keyJoy() {
  const kx = (keys.KeyD || keys.ArrowRight ? 1 : 0) - (keys.KeyA || keys.ArrowLeft ? 1 : 0);
  const ky = (keys.KeyS || keys.ArrowDown ? 1 : 0) - (keys.KeyW || keys.ArrowUp ? 1 : 0);
  if (kx || ky) { const d = Math.hypot(kx, ky); joy.x = kx / d; joy.y = ky / d; }
  else if (jid === null) joy.x = joy.y = 0;
}

// ---------- обновление ----------
let flash = 0, saveT = 0, wasNight = false, raidDone = -1;
function update(dt) {
  keyJoy(); findCamp();
  const p = S.p;
  S.time += dt;
  const h = hour();
  if (h >= 6 && h < 6.2 && S.lastDawn !== Math.floor(S.time / DAY)) { S.lastDawn = Math.floor(S.time / DAY); if (S.time > DAY * .5) dawn(); }
  const night = isNight();
  if (night && !wasNight) { toast('Ночь. Мертвецы идут на свет'); }
  wasNight = night;
  // население мертвецов
  const want = night ? 34 + S.day * 3 : 22 + S.day * 2;
  if (zombies.length < want && Math.random() < dt * (night ? 1.2 : .3)) spawnZombie(false, night && has('fire') && Math.random() < .5);
  // игрок
  p.atk = Math.max(0, p.atk - dt);
  if (!p.inCar) {
    const m = Math.hypot(joy.x, joy.y);
    if (m > .12) {
      const sp = 190 * Math.min(1, m) * dt, w = unproj(joy.x * sp, joy.y * sp);
      move(p, w.x, w.y, .22); p.walk += dt * 10 * m; face(p, w.x, w.y);
      if (task && Math.hypot(p.x - task.x, p.y - task.y) > .2) task = null;
    }
    if (dist(p, camp) < 2.5 && has('fire')) p.hp = Math.min(100, p.hp + dt * 1.5);
  }
  carTick(dt);
  if (task) { task.el += dt; if (task.el >= task.time) finishTask(); }
  for (const z of [...zombies]) zombieTick(z, dt);
  for (const n of S.npcs) npcTick(n, dt);
  for (let k = S.npcs.length - 1; k >= 0; k--) if (S.npcs[k].dead) S.npcs.splice(k, 1);
  // гости и торговцы
  if (S.time > S.nextEvent && S.q >= 7) { S.nextEvent = S.time + DAY * (1.2 + Math.random()); spawnGroup(Math.random() < .5 ? 'trader' : 'refugee'); }
  economy(dt);
  for (let k = parts.length - 1; k >= 0; k--) { const q = parts[k]; q.life -= dt; q.x += q.vx * dt; q.y += q.vy * dt; q.vz -= 260 * dt; q.z = Math.max(0, q.z + q.vz * dt); if (q.life <= 0) parts.splice(k, 1); }
  for (let k = floats.length - 1; k >= 0; k--) { floats[k].t -= dt; if (floats[k].t <= 0) floats.splice(k, 1); }
  for (let k = shots.length - 1; k >= 0; k--) { shots[k].t -= dt; if (shots[k].t <= 0) shots.splice(k, 1); }
  flash = Math.max(0, flash - dt);
  if (p.hp <= 0) die();
  questTick();
  saveT += dt; if (saveT > 15) { saveT = 0; save(); }
}
function die() {
  paused = true; S.p.hp = 100; S.p.inCar = false; S.p.x = campCenter().x + .8; S.p.y = campCenter().y + .8;
  const lost = Math.floor(S.res.scrap / 2), lostF = Math.floor(S.res.food / 2); S.res.scrap -= lost; S.res.food -= lostF;
  zombies.splice(0, zombies.length, ...zombies.filter(z => dist(z, S.p) > 8));
  dialog('Ты потерял сознание', `Люди дотащили тебя до лагеря. Пока ты лежал, пропало ${lost} лома и ${lostF} еды.`, [['Встать', () => { }]]);
}

// ---------- отрисовка ----------
function drawImgTile(img, i, j, lift) {
  if (!img || !img.width) return;
  const c = proj(i + .5, j + .5);
  const bottom = img.width < 120 ? c.y + 30 : c.y + HH + 33;
  ctx.drawImage(img, c.x - img.width / 2, bottom - img.height - (lift || 0));
}
function drawTree(i, j, o, t) {
  const c = proj(i + .5, j + .5), s = o.s, sway = Math.sin(t * 1.3 + i * 7 + j * 3) * 1.5;
  ctx.fillStyle = 'rgba(0,0,0,.22)'; ctx.beginPath(); ctx.ellipse(c.x, c.y + 2, 26 * s, 12 * s, 0, 0, 7); ctx.fill();
  ctx.fillStyle = '#6b4a2b'; ctx.fillRect(c.x - 4 * s, c.y - 22 * s, 8 * s, 24 * s);
  const tiers = [[0, 30, '#3f6b2e', '#557f38'], [20, 24, '#4a7a33', '#64923f'], [38, 17, '#558a3a', '#74a548']];
  for (const [y0, r, d, l] of tiers) {
    const top = c.y - (22 + y0 + 34) * s, base = c.y - (14 + y0) * s, x = c.x + sway * (y0 / 30);
    ctx.fillStyle = d; ctx.beginPath(); ctx.moveTo(x, top); ctx.lineTo(x - r * s, base); ctx.lineTo(x, base + 8 * s); ctx.closePath(); ctx.fill();
    ctx.fillStyle = l; ctx.beginPath(); ctx.moveTo(x, top); ctx.lineTo(x + r * s, base); ctx.lineTo(x, base + 8 * s); ctx.closePath(); ctx.fill();
  }
}
function drawBarricade(i, j, o) {
  const c = proj(i + .5, j + .5);
  const dmg = o.hp / BUILD.barricade.hp;
  for (let k = -2; k <= 2; k++) {
    const x = c.x + k * 12, y = c.y + Math.abs(k) * -2 + 6, h = 30 + (k & 1) * 6;
    ctx.fillStyle = dmg < .4 ? '#5a4128' : '#8a6238'; ctx.fillRect(x - 4, y - h, 8, h);
    ctx.fillStyle = '#6b4a2b'; ctx.beginPath(); ctx.moveTo(x - 4, y - h); ctx.lineTo(x, y - h - 8); ctx.lineTo(x + 4, y - h); ctx.fill();
  }
  ctx.fillStyle = '#9e7444'; ctx.save(); ctx.translate(c.x, c.y - 12); ctx.rotate(-.12); ctx.fillRect(-32, -4, 64, 7); ctx.rotate(.24); ctx.fillRect(-32, -16, 64, 7); ctx.restore();
}
function drawFire(i, j, t) {
  const c = proj(i + .5, j + .5);
  ctx.fillStyle = '#555'; for (let k = 0; k < 7; k++) { const a = k / 7 * 6.28; ctx.beginPath(); ctx.ellipse(c.x + Math.cos(a) * 22, c.y + Math.sin(a) * 11, 6, 4, 0, 0, 7); ctx.fill(); }
  ctx.fillStyle = '#5a3a1e'; ctx.save(); ctx.translate(c.x, c.y); ctx.rotate(.5); ctx.fillRect(-16, -3, 32, 6); ctx.rotate(-1); ctx.fillRect(-16, -3, 32, 6); ctx.restore();
  for (let k = 0; k < 3; k++) {
    const f = Math.sin(t * 12 + k * 2) * 3, hgt = 26 - k * 6 + f;
    ctx.fillStyle = ['#e2553b', '#f59a2c', '#ffe08a'][k];
    ctx.beginPath(); ctx.moveTo(c.x - (12 - k * 3), c.y); ctx.quadraticCurveTo(c.x, c.y - hgt * 1.6, c.x + (12 - k * 3), c.y); ctx.fill();
  }
}
function drawHuman(x, y, o) {
  const c = proj(x, y), sx = c.x, sy = c.y, w = Math.sin(o.walk), f = o.fx || 1, big = o.big ? 1.3 : 1;
  ctx.fillStyle = 'rgba(0,0,0,.3)'; ctx.beginPath(); ctx.ellipse(sx, sy, 11 * big, 5 * big, 0, 0, 7); ctx.fill();
  ctx.save(); ctx.translate(sx, sy); ctx.scale(f * big, big);
  ctx.lineCap = 'round';
  // ноги
  ctx.strokeStyle = o.pants; ctx.lineWidth = 5;
  ctx.beginPath(); ctx.moveTo(-3, -16); ctx.lineTo(-3 + w * 5, -1); ctx.moveTo(3, -16); ctx.lineTo(3 - w * 5, -1); ctx.stroke();
  // тело
  ctx.fillStyle = o.hurt > 0 ? '#fff' : o.shirt; ctx.beginPath(); ctx.roundRect(-8, -36, 16, 22, 5); ctx.fill();
  // руки
  ctx.strokeStyle = o.skin; ctx.lineWidth = 4;
  if (o.zombie) { ctx.beginPath(); ctx.moveTo(4, -31); ctx.lineTo(16, -29 + w * 2); ctx.moveTo(-3, -31); ctx.lineTo(11, -27 - w * 2); ctx.stroke(); }
  else {
    const swing = o.atk > 0 ? (1 - o.atk / .42) * 2.6 - 1.3 : w * .5;
    ctx.beginPath(); ctx.moveTo(-5, -31); ctx.lineTo(-7 - w * 3, -18); ctx.stroke();
    ctx.save(); ctx.translate(5, -31); ctx.rotate(swing);
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(3, 12); ctx.stroke();
    if (o.weapon === 'gun') { ctx.fillStyle = '#222'; ctx.fillRect(1, 10, 9, 4); }
    else if (o.weapon) { ctx.strokeStyle = '#7a5a3a'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(3, 12); ctx.lineTo(4, 26); ctx.stroke(); }
    ctx.restore();
  }
  // голова
  ctx.fillStyle = o.skin; ctx.beginPath(); ctx.arc(0, -43, 7, 0, 7); ctx.fill();
  ctx.fillStyle = o.hair; ctx.beginPath(); ctx.arc(0, -45, 7, Math.PI * 1.05, Math.PI * 2.1); ctx.fill();
  ctx.fillStyle = o.zombie ? '#e33' : '#222'; ctx.fillRect(3, -45, 2, 2);
  ctx.restore();
  if (o.hpBar !== undefined && o.hpBar < 1) { ctx.fillStyle = '#000a'; ctx.fillRect(sx - 14, sy - 60 * big, 28, 4); ctx.fillStyle = '#d33'; ctx.fillRect(sx - 14, sy - 60 * big, 28 * o.hpBar, 4); }
  if (o.label) { ctx.font = 'bold 11px sans-serif'; ctx.textAlign = 'center'; ctx.fillStyle = '#000a'; ctx.fillText(o.label, sx + 1, sy - 55); ctx.fillStyle = o.labelCol || '#efe4d0'; ctx.fillText(o.label, sx, sy - 56); }
}
function drawCar(c) {
  const v = proj(Math.cos(c.ang), Math.sin(c.ang)), a = Math.atan2(v.y, v.x);
  const d = DIRS[((Math.round(a / (Math.PI / 4)) % 8) + 8) % 8], img = IMG['car_' + d], p = proj(c.x, c.y), k = 2.3;
  ctx.fillStyle = 'rgba(0,0,0,.3)'; ctx.beginPath(); ctx.ellipse(p.x, p.y + 4, 34, 15, 0, 0, 7); ctx.fill();
  if (img && img.width) ctx.drawImage(img, p.x - img.width * k / 2, p.y - img.height * k + 14, img.width * k, img.height * k);
  if (c.hp <= 0) { ctx.fillStyle = '#0008'; ctx.beginPath(); ctx.arc(p.x, p.y - 20, 18, 0, 7); ctx.fill(); }
}

let ruinImgs = [];
function render(t) {
  const p = S.p, cam = proj(p.x, p.y);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = '#2b4a5c'; ctx.fillRect(0, 0, cv.width, cv.height);
  const k = DPR * Z, ox = cv.width / 2 - cam.x * k, oy = cv.height / 2 - (cam.y - 20) * k;
  ctx.setTransform(k, 0, 0, k, ox, oy);
  // видимая область
  const hw = W / 2 / Z + TW, hh = H / 2 / Z + TW;
  const cs = [unproj(cam.x - hw, cam.y - hh), unproj(cam.x + hw, cam.y - hh), unproj(cam.x - hw, cam.y + hh), unproj(cam.x + hw, cam.y + hh)];
  const i0 = clamp(Math.floor(Math.min(...cs.map(c => c.x))), 0, N - 1), i1 = clamp(Math.ceil(Math.max(...cs.map(c => c.x))), 0, N - 1);
  const j0 = clamp(Math.floor(Math.min(...cs.map(c => c.y))), 0, N - 1), j1 = clamp(Math.ceil(Math.max(...cs.map(c => c.y))), 0, N - 1);
  const vis = (i, j) => { const c = proj(i + .5, j + .5); return Math.abs(c.x - cam.x) < hw && Math.abs(c.y - cam.y) < hh; };
  for (let s = i0 + j0; s <= i1 + j1; s++) for (let i = i0; i <= i1; i++) {
    const j = s - i; if (j < j0 || j > j1 || !vis(i, j)) continue;
    drawImgTile(IMG[GROUND[tiles[idx(i, j)]]], i, j);
  }
  // объекты и существа, сортировка по глубине
  const list = [];
  for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const o = S.objs[idx(i, j)]; if (o && vis(i, j)) list.push({ d: i + j + 1, o, i, j }); }
  if (placing) { const g = placeTile(); list.push({ d: g.i + g.j + 1.01, ghost: g }); }
  for (const z of zombies) if (Math.abs(proj(z.x, z.y).x - cam.x) < hw) list.push({ d: z.x + z.y, z });
  for (const n of S.npcs) list.push({ d: n.x + n.y, n });
  list.push({ d: S.car.x + S.car.y, car: 1 });
  if (!p.inCar) list.push({ d: p.x + p.y, pl: 1 });
  list.sort((a, b) => a.d - b.d);
  for (const e of list) {
    if (e.o) {
      const o = e.o;
      if (o.t === 'tree') drawTree(e.i, e.j, o, t);
      else if (o.t === 'ruin') { ctx.globalAlpha = o.done ? .85 : 1; drawImgTile(ruinImgs[o.v], e.i, e.j); ctx.globalAlpha = 1; }
      else if (o.t === 'barricade') drawBarricade(e.i, e.j, o);
      else if (o.t === 'fire') drawFire(e.i, e.j, t);
      else drawImgTile(IMG[o.t], e.i, e.j);
    } else if (e.ghost) {
      ctx.globalAlpha = .55 + Math.sin(t * 6) * .15;
      const g = e.ghost, c = proj(g.i + .5, g.j + .5);
      ctx.fillStyle = g.ok ? '#7fd36a' : '#e2553b'; ctx.beginPath(); ctx.moveTo(c.x, c.y - HH); ctx.lineTo(c.x + HW, c.y); ctx.lineTo(c.x, c.y + HH); ctx.lineTo(c.x - HW, c.y); ctx.fill();
      const k2 = placing.k; if (k2 === 'barricade') drawBarricade(g.i, g.j, { hp: 999 }); else if (k2 === 'fire') drawFire(g.i, g.j, t); else drawImgTile(IMG[k2], g.i, g.j);
      ctx.globalAlpha = 1;
    } else if (e.z) {
      const z = e.z; drawHuman(z.x, z.y, { walk: z.walk, fx: z.fx, zombie: 1, skin: z.kind === 'fast' ? '#9fb58a' : '#7d936a', shirt: z.shirt, pants: '#2e2a26', hair: '#3a3a2a', hurt: z.hurt, big: z.kind === 'big', hpBar: z.hp / z.max });
    } else if (e.n) {
      const n = e.n; drawHuman(n.x, n.y, { walk: n.walk, fx: n.fx, skin: '#e0b48c', shirt: n.shirt, pants: '#3b3f4a', hair: '#4a3020', weapon: 'stick', label: n.guest ? '«' + n.guest.name + '»' : n.name, labelCol: n.guest ? '#e8c27a' : '#efe4d0', hpBar: n.hp / 60 });
    } else if (e.car) drawCar(S.car);
    else if (e.pl) drawHuman(p.x, p.y, { walk: p.walk, fx: proj(p.fx, p.fy).x >= 0 ? 1 : -1, skin: '#e8be96', shirt: '#c25a2a', pants: '#2f3b52', hair: '#2a1a10', atk: p.atk, weapon: S.flags.gun && S.res.ammo > 0 ? 'gun' : 'bat' });
  }
  for (const q of parts) { const c = proj(q.x, q.y); ctx.globalAlpha = Math.min(1, q.life * 2); ctx.fillStyle = q.col; ctx.fillRect(c.x - 2, c.y - q.z - 2, 4, 4); }
  ctx.globalAlpha = 1;
  ctx.strokeStyle = '#ffe9a8'; ctx.lineWidth = 2;
  for (const s of shots) { const a = proj(s.a.x, s.a.y), b = proj(s.b.x, s.b.y); ctx.beginPath(); ctx.moveTo(a.x + 10, a.y - 26); ctx.lineTo(b.x, b.y - 26); ctx.stroke(); }
  ctx.font = 'bold 13px sans-serif'; ctx.textAlign = 'center';
  for (const f of floats) { const c = proj(f.x, f.y); ctx.globalAlpha = Math.min(1, f.t * 2); ctx.fillStyle = '#000'; ctx.fillText(f.txt, c.x + 1, c.y - 70 - (1.2 - f.t) * 30 + 1); ctx.fillStyle = f.col; ctx.fillText(f.txt, c.x, c.y - 70 - (1.2 - f.t) * 30); }
  ctx.globalAlpha = 1;
  // свет и ночь
  const dk = darkness();
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const hr = hour();
  if (hr > 17 && hr < 20.5) { ctx.fillStyle = `rgba(255,110,40,${.1 * Math.sin((hr - 17) / 3.5 * Math.PI)})`; ctx.fillRect(0, 0, cv.width, cv.height); }
  if (dk > 0) {
    lx.setTransform(1, 0, 0, 1, 0, 0); lx.globalCompositeOperation = 'source-over';
    lx.clearRect(0, 0, lc.width, lc.height); lx.fillStyle = `rgba(6,8,26,${dk + .25})`; lx.fillRect(0, 0, lc.width, lc.height);
    lx.globalCompositeOperation = 'destination-out';
    const light = (wx, wy, r, a) => { const c = proj(wx, wy), x = c.x * k + ox, y = (c.y - 20) * k + oy, R = r * k; const g = lx.createRadialGradient(x, y, 0, x, y, R); g.addColorStop(0, `rgba(0,0,0,${a})`); g.addColorStop(1, 'rgba(0,0,0,0)'); lx.fillStyle = g; lx.fillRect(x - R, y - R, R * 2, R * 2); };
    light(p.x, p.y, 230, .85);
    for (const [kk, o] of Object.entries(S.objs)) if (o.t === 'fire') light((kk % N) + .5, Math.floor(kk / N) + .5, 330 + Math.sin(t * 9) * 10, 1);
    if (p.inCar) { const c = S.car; light(c.x + Math.cos(c.ang) * 2.2, c.y + Math.sin(c.ang) * 2.2, 220, .9); }
    ctx.drawImage(lc, 0, 0);
  }
  if (flash > 0) { ctx.fillStyle = `rgba(180,0,0,${flash})`; ctx.fillRect(0, 0, cv.width, cv.height); }
  if (p.hp < 35) { const g = ctx.createRadialGradient(cv.width / 2, cv.height / 2, cv.height * .3, cv.width / 2, cv.height / 2, cv.width * .7); g.addColorStop(0, 'rgba(120,0,0,0)'); g.addColorStop(1, `rgba(120,0,0,${.5 - p.hp / 100})`); ctx.fillStyle = g; ctx.fillRect(0, 0, cv.width, cv.height); }
}

// ---------- HUD ----------
const cache = {};
function setTxt(id, v) { if (cache[id] !== v) { cache[id] = v; $(id).innerHTML = v; } }
function hud(dt) {
  const p = S.p;
  $('hpfill').style.transform = `scaleX(${clamp(p.hp / 100, 0, 1)})`; setTxt('hptxt', Math.ceil(clamp(p.hp, 0, 100)) + '');
  const crew = S.npcs.filter(n => !n.guest).length;
  setTxt('res', RES.filter(([k]) => k !== 'ammo' || S.flags.gun).map(([k, l]) => `<span><em>${l}</em>${S.res[k]}</span>`).join('') + `<span><em>Люди</em>${crew + 1}/${beds() + 1}</span>`);
  const h = hour(), hh = Math.floor(h), mm = Math.floor((h - hh) * 6) * 10;
  setTxt('clock', `День ${S.day} · ${String(hh).padStart(2, '0')}:${String(mm).padStart(2, '0')}${isNight() ? ' · ночь' : ''}`);
  const q = QUESTS[S.q] || QUESTS[QUESTS.length - 1];
  setTxt('qtitle', q[0]); setTxt('qtext', q[1]);
  const at = actionTarget(), lbl = !at ? 'Действие' : { exit: 'Выйти', car: 'Сесть', tree: 'Рубить', ruin: 'Обыскать', fire: 'Есть' }[at.kind];
  setTxt('bAct', lbl); $('bAct').classList.toggle('hot', !!at);
  setTxt('bAtk', p.inCar ? '—' : S.flags.gun && S.res.ammo > 0 ? 'Огонь' : 'Удар');
  $('prog').hidden = !task; if (task) $('progfill').style.transform = `scaleX(${task.el / task.time})`;
  if (toastT > 0) { toastT -= dt; if (toastT <= 0) $('toast').classList.remove('on'); }
}

// ---------- цикл ----------
let last = 0;
function frame(ts) {
  const t = ts / 1000, dt = Math.min(.05, t - last || 0); last = t;
  if (S && !paused) update(dt);
  if (S) { render(t); hud(dt); }
  requestAnimationFrame(frame);
}
function start(fresh) {
  if (fresh || !load()) newGame();
  $('title').hidden = true; $('hud').hidden = false; paused = false;
  try { if (matchMedia('(pointer:coarse)').matches) document.documentElement.requestFullscreen?.().then(() => screen.orientation?.lock?.('landscape')).catch(() => { }); } catch (e) { }
  sfx('pick');
  if (fresh || S.time < DAY * .05) dialog('День 1', 'Ты очнулся в лесу к северо-западу от города. Рюкзак пуст, у тебя только бита. До темноты надо развести огонь и найти крышу над головой.', [['Начать', () => { }]]);
}
$('bNew').onclick = () => {
  if (localStorage.getItem(SAVE)) dialog('Новая игра?', 'Сохранённый лагерь будет потерян.', [['Да', () => { $('dialog').hidden = true; start(true); return false; }], ['Нет', () => { $('title').hidden = false; }]]);
  else start(true);
};
$('bContinue').onclick = () => start(false);
addEventListener('visibilitychange', () => { if (document.hidden) save(); });
window.__pepel = { get S() { return S; }, zombies, tiles: () => tiles, action, attack, BUILD }; // для отладки и автотестов

loadAll().then(() => {
  ruinImgs = Array.from({ length: RUINS }, (_, i) => tint(IMG['ruin' + i], 'rgba(40,32,26,.42)'));
  try { if (localStorage.getItem(SAVE)) $('bContinue').hidden = false; } catch (e) { }
  requestAnimationFrame(frame);
});
}
