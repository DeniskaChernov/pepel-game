// Деревня целиком на весь экран: выбрать дом и улучшить, поставить новое, закрыть границу. Всё, что делают с постройками, делают здесь.
// Камеру двигает main.js по focus(), ставит и переносит place.js, правила в city.js и game.js, внутренности дома в look.js.
import * as Home from './home.js';
import * as Facade from './facade.js';
import * as D from './data.js';
import * as R from './game.js';
import * as Estate from './estate.js';
import * as C from './city.js';
import * as W from './world.js';
import * as ui from './ui.js';
import * as Pl from './place.js';
import * as Daily from './daily.js';
import * as Layout from './layout.js';
import * as Ward from './ward.js';
import * as Blaze from './blaze.js';
import { KIT } from './gfx.js';

const { min, max, round, floor, abs, hypot, sin, cos, atan2, PI } = Math, $ = i => document.getElementById(i), dist = (a, b) => hypot(a.x - b.x, a.z - b.z), H2 = Math.SQRT1_2, S41 = sin(41 * PI / 180), clamp = (v, a, b) => max(a, min(b, v));
const LAYERS = ['Здания', 'Удобства', 'Оборона', 'Границы', 'Дела', 'Доход'], WALLS = /^(fence_|[ms]?wall$|m?gate$|wire|barricade|spikes|sandbags|moat|facade)/, N = 72;
let X, layer = 'Здания', cat = null, sel = null, box = null, sec = 0, tags = [], fold = innerHeight < 330;
export const on = () => Pl.vil.on;

// ---------- граница: кольцо стен вокруг домов ----------
/** Клочки своей земли, связанные между собой. Первый — где ратуша, потом по размеру */
function plots() {
  const L = W.lands.filter(q => q.id === 'me'), out = []; for (const q of L) { const near = out.filter(g => g.some(o => dist(o, q) < o.r + q.r + 14)), g = [q, ...near.flat()]; for (const n of near) out.splice(out.indexOf(n), 1); out.push(g); }
  const h = C.hall(), b = h && X.building(h[0]), has = g => b && g.some(q => abs(q.x - b.x) + abs(q.z - b.z) < 1); return out.sort((a, b) => has(b) - has(a) || b.length - a.length);
}
/** Закрытость границы: доля направлений от середины посёлка, где стоят стена, ворота или вода */
export function rim(g = plots()[0]) {
  if (!g) return { v: 0, L: [], c: { x: 0, z: 0 }, gap: 0 }; const n = g.reduce((a, q) => a + q.r, 0), c = { x: g.reduce((a, q) => a + q.x * q.r, 0) / n, z: g.reduce((a, q) => a + q.z * q.r, 0) / n }, L = Array(N).fill(0), step = 2 * PI / N;
  for (const o of Pl.placed) { if (!WALLS.test(o.p.id)) continue; const d = dist(o, c); if (d < 7) continue; const a = atan2(o.x - c.x, o.z - c.z), w = atan2(1.9, d), k = D.BUILD[o.p.id].def >= 2 ? 2 : 1; for (let i = Math.ceil((a - w) / step); i <= (a + w) / step; i++) { const j = (i + N * 2) % N; L[j] = max(L[j], k); } }
  const E = L.map((_, i) => { const a = i * step; let r = 0; for (let q = 4; q < 160; q += 2) if (g.some(o => hypot(c.x + sin(a) * q - o.x, c.z + cos(a) * q - o.z) < o.r)) r = q; if (!L[i] && [.6, .8, 1].some(k => W.inLake(c.x + sin(a) * r * k, c.z + cos(a) * r * k))) L[i] = 3; return r; });
  let gap = 0, best = -1; for (let i = 0; i < N; i++) { let s = 0; for (let k = -6; k <= 6; k++) s += !L[(i + k + N) % N]; if (s > best) { best = s; gap = i * step; } } return { v: L.filter(Boolean).length / N, L, E, c, gap };
}
const SIDE = a => ['юг', 'юго-восток', 'восток', 'северо-восток', 'север', 'северо-запад', 'запад', 'юго-запад'][round(a / (PI / 4)) % 8];
/** Пересчитать после стройки: от этого зависят оборона и сторона набега */
export function sync() { const S = R.S; if (!S?.d.town || !X || R.baseReg() !== W.REG) return; const q = rim(); S.d.rim = round(q.v * 100) / 100; S.d.gap = q.gap; if (on()) draw(); }

// ---------- открыть и закрыть ----------
export function init(ctx) {
  X = ctx; const el = $('vil'), P = new Map(); let from = null, moved = 0, pin = 0; Pl.vil.sync = () => { el.classList.remove('put'); if (sel?.o && !alive(sel)) sel = null; draw(); };
  el.addEventListener('pointerdown', e => { const tag = e.target.closest('.tags button'); if (!tag && e.target.closest('button,aside,.pal,header')) return; P.set(e.pointerId, e); if (!tag) el.setPointerCapture(e.pointerId); from = tag ? null : e; moved = 0; pin = 0; if (Pl.ghost.id && P.size === 1) Pl.touch(X.toGround(e.clientX, e.clientY), 0); });
  el.addEventListener('pointermove', e => {
    if (!P.has(e.pointerId)) return; const was = P.get(e.pointerId); P.set(e.pointerId, e); if (P.size > 1) { const [a, b] = [...P.values()], d = hypot(a.clientX - b.clientX, a.clientY - b.clientY); if (pin) zoom(pin / d); pin = d; moved = 99; return slide((e.clientX - was.clientX) / 2, (e.clientY - was.clientY) / 2); }
    if (Pl.ghost.id) return Pl.touch(X.toGround(e.clientX, e.clientY), 1); moved += abs(e.clientX - was.clientX) + abs(e.clientY - was.clientY); if (moved > 7) slide(e.clientX - was.clientX, e.clientY - was.clientY);
  });
  const up = e => { if (!P.delete(e.pointerId)) return; pin = 0; if (Pl.ghost.id) Pl.touch(null, 2); if (e.type === 'pointerup' && moved < 8 && !Pl.ghost.id && from) tap(e.clientX, e.clientY); if (!P.size) from = null; }; el.addEventListener('pointerup', up); el.addEventListener('pointercancel', up);
  el.addEventListener('click', e => { if (moved > 7 && e.target.closest('.tags')) e.stopPropagation(); moved = 0; }, true);   // тянули за метку, а не нажимали
}
export function why() {
  const h = X.hero; if (!X.play() || R.S.h.hp <= 0) return 'Не сейчас'; if (X.raid() || X.foes.some(e => e.hp > 0 && (e.raid || e.seen > 0) && dist(e, h) < 26)) return 'Сначала отбейся, архитектор'; if (h.car || h.ride) return 'Выйди из машины';
  if (!plots().length) return 'Здесь нет твоей земли'; if (X.zoneAt(h.x, h.z) !== 'me' && !X.remote()) return 'Вернись на свою землю или позвони домой'; return '';
}
let plot = 0;
/** c — раздел стройки, вкладка, id здания или сама постройка */
export function open(c) {
  const no = why(); if (no) { ui.msg(no, 'bad'); return false; } ui.close(); X.away(); if (!on()) { if (Pl.mode()) Pl.stop(); plot = 0; Pl.vil.on = 1; $('vil').hidden = false; document.body.classList.add('vil'); frame(); if (!R.S.d.seenVil) { R.S.d.seenVil = 1; ui.msg('Нажми на дом, чтобы улучшить. Тяни землю, чтобы осмотреться'); } }
  sel = null; cat = c || R.S.d.town ? null : 'Нужное'; if (c?.p) { pick(c); Pl.vil.x += (c.x - Pl.vil.x) * .6; Pl.vil.z += (c.z - Pl.vil.z) * .6; } else if (LAYERS.includes(c)) layer = c; else if (cats().includes(c)) cat = c; else if (c && X.building(c)) { pick(X.building(c)); if (layer !== 'Здания') layer = 'Здания'; const b = sel.o; Pl.vil.x += (b.x - Pl.vil.x) * .6; Pl.vil.z += (b.z - Pl.vil.z) * .6; } draw(); return true;
}
export function close() { if (!on()) return; Pl.choose(null); Pl.vil.on = 0; tint(1); Pl.stop(); sel = null; $('vil').hidden = true; document.body.classList.remove('vil'); }
/** Свободный от панелей прямоугольник экрана, в точках окна */
function free() { const z = W.uiZoom.v, w = innerWidth, h = innerHeight; if (h > w) return { x: 0, y: 92 * z, w, h: h * .5 - 92 * z }; const r = fold && !sel ? 40 : min(246, w / z * .33) + 12; return { x: 96 * z, y: 46 * z, w: w - (96 + r) * z, h: h - (46 + (cat ? 132 : 44)) * z }; }
/** Вся земля клочка в кадр */
function frame() {
  const g = plots()[plot] || plots()[0]; if (!g) return; let u0 = 1e9, u1 = -1e9, v0 = 1e9, v1 = -1e9; for (const q of g) { const u = (q.x - q.z) * H2, v = (q.x + q.z) * H2; u0 = min(u0, u - q.r); u1 = max(u1, u + q.r); v0 = min(v0, v - q.r); v1 = max(v1, v + q.r); }
  const u = (u0 + u1) / 2, v = (v0 + v1) / 2, f = free(); box = { u0, u1, v0, v1 }; Pl.vil.x = (u + v) * H2; Pl.vil.z = (v - u) * H2; X.view.bh = clamp(max((u1 - u0) * .94 / f.w, (v1 - v0) * S41 * .94 / f.h) * innerHeight, 30, innerHeight > innerWidth ? 230 : 125);
}
export function zoom(k) { X.view.bh = clamp(X.view.bh * k, 16, innerHeight > innerWidth ? 240 : 135); }
/** Сдвинуть землю под пальцем на dx, dy точек */
export function slide(dx, dy) { if (!box) return; const k = X.view.h / innerHeight; let u = (Pl.vil.x - Pl.vil.z) * H2 - dx * k, v = (Pl.vil.x + Pl.vil.z) * H2 - dy * k / S41; u = clamp(u, box.u0 - 20, box.u1 + 20); v = clamp(v, box.v0 - 20, box.v1 + 20); Pl.vil.x = (u + v) * H2; Pl.vil.z = (v - u) * H2; }
/** Куда смотреть камере, чтобы середина вида оказалась между панелями */
export function focus() { const f = free(), k = X.view.h / innerHeight, a = (f.x + f.w / 2 - innerWidth / 2) * k, b = (f.y + f.h / 2 - innerHeight / 2) * k / S41; return { x: Pl.vil.x - (a + b) * H2, z: Pl.vil.z - (b - a) * H2 }; }

// ---------- выбор ----------
const alive = q => q.o.obj ? R.S.b[q.o.id]?.o === 'me' && W.buildings.includes(q.o) : Pl.placed.includes(q.o);
function pick(o) { sel = o ? { o } : null; Pl.choose(o || null); if (o) cat = null; }
const px = () => innerHeight / X.view.h, scr = b => X.toScreen(b.x, b.y + b.m.h * .5, b.z);
function tap(x, y) {
  let b = null, d = 1e9; for (const s of R.mine()) { const q = X.building(s[0]); if (!q) continue; const p = scr(q), k = hypot(p[0] - x, (p[1] - y) * .9); if (k < q.R * .8 * px() && k < d) { d = k; b = q; } } b ||= Pl.at(X.toGround(x, y)); if (!b && (sel || cat)) { cat = null; } pick(b); if (b) X.snd('item'); draw();
}

// ---------- панели ----------
const cats = () => ['Нужное', ...Object.keys(D.GROUPS), 'Здания', 'Чертежи'], has = c => Object.keys(c).every(k => R.avail(k) >= c[k]), short = s => s.replace(/ .*/, '');
const lvBar = l => `<i class="pip" aria-hidden="true">${[1, 2, 3, 4, 5].map(i => `<u class="${i <= l ? 'on' : ''}"></u>`).join('')}</i>`;
const groupOf = id => D.HOUSES[id] ? 'Здания' : Object.keys(D.GROUPS).find(g => D.GROUPS[g].includes(id)) || null, reveal = () => $('vil').querySelector('.it.on')?.scrollIntoView({ block: 'nearest', inline: 'center' }), count = id => D.HOUSES[id] ? R.mine().filter(s => s[1] === id).length : Pl.isLine(id) ? 0 : R.num(id);
function card(id, n) { const no = C.locked(id) || (id === 'flag' && !R.S.d.town && !R.canFound() ? 'Сначала собери людей' : ''), c = R.buildCost(id), ok = has(c); const h = count(id); return `<button class="it ${no ? 'shut' : ok ? '' : 'poor'} ${Pl.ghost.id === id ? 'on' : ''}" data-a="v-put:${id}" ${no ? 'disabled' : ''}>${ui.img(id)}<b>${n}${h ? `<u>${h}</u>` : ''}</b><span>${no || Object.entries(c).map(([k, v]) => `<${R.avail(k) >= v ? 'i' : 's'}>${ui.name(k)} ${v}</${R.avail(k) >= v ? 'i' : 's'}>`).join(' ')}</span></button>`; }
function goods() {
  const free = k => { const t = (D.BUILD[k] || D.HOUSES[k]).tech; return !t || C.tech(t); }, nm = k => D.BUILD[k]?.n || KIT[k]?.title || k, L = cat === 'Здания' ? Object.keys(D.HOUSES) : cat === 'Нужное' ? R.S.d.town ? [...new Set([...Layout.advice().filter(q => q[2].startsWith('build:')).map(q => q[2].slice(6)), 'path', 'fence_wood', 'lantern', 'well', 'tower'])] : ['fire', 'flag', 'workbench', 'storage', 'tent', 'fence_wood'] : D.GROUPS[cat];
  const tool = (a, i, n, t) => `<button class="it tool" data-a="${a}">${ui.img(i)}<b>${n}</b><span>${t}</span></button>`; return (cat === 'Дороги' ? tool('v-roads', 'path', 'Соединить дома', 'Сеть дорожек сама') + (dirt().length ? tool('v-pave', 'plaza', 'Замостить тропы', `Плитка: ${dirt().length} шт., камень ${dirt().length}`) : '') : cat === 'Здания' ? tool('v-street', 'izba', 'Улица', 'Дома по обе стороны') + tool('v-clear', 'wood', 'Расчистить', 'Лес в середине кадра') : '') + L.filter(free).sort((a, b) => !!C.locked(a) - !!C.locked(b) || has(R.buildCost(b)) - has(R.buildCost(a))).map(k => card(k, nm(k))).join('');
}
const dirt = () => R.S.put.filter(p => p.id === 'path' && !(p.l > 1) && R.here(p));
const pl = (n, a, b, c) => n % 10 === 1 && n % 100 !== 11 ? a : n % 10 > 1 && n % 10 < 5 && (n % 100 < 10 || n % 100 > 20) ? b : c, row = (a, b) => `<p class="kv"><span>${a}</span><b>${b}</b></p>`, num = v => `${v > 0 ? '+' : ''}${abs(v) < 10 && v % 1 ? v.toFixed(1) : round(v)}`;
const SIDEP = {
  Здания() {
    const S = R.S, L = R.mine(), w = S.d.dl.works, can = L.filter(s => Daily.fits(s[0]) && Daily.inLine(s[0]) < 0), fire = L.filter(s => Blaze.at(s[0])), line = S.d.dl.queue, bad = L.filter(s => S.b[s[0]].c < 60);
    return `${fire.length ? `<p class="warn"><b>Горит: ${fire.map(s => ui.esc(X.building(s[0]).name)).join(', ')}.</b> Жители носят вёдра, вода на складе ${floor(S.stock.water || 0)}.</p>` : ''}<h3>Стройка</h3>${row('Бригады заняты', `${w.length} из ${Daily.crews()}`)}${w.map(q => `<div class="wk"><span>${ui.esc(X.building(q.id)?.name || '')}</span><b data-w="${q.id}"></b></div>`).join('')}${line.length ? `<h3>Очередь ${line.length} из ${Daily.LINE}</h3>${line.map((id, i) => `<div class="wk q"><span><b>${i + 1}. ${ui.esc(X.building(id)?.name || '')}</b>${Daily.waits(id)}</span>${i ? `<button class="chp" data-a="v-first:${id}" aria-label="Поставить первым">Первым</button>` : ''}<button class="chp" data-a="v-drop:${id}" aria-label="Убрать из очереди">×</button></div>`).join('')}` : ''}${row('Можно улучшить', can.length)}${can.length > 1 ? ui.btn('v-line', 'Поставить в очередь все') : ''}${bad.length ? `<p class="warn">Просят ремонта: ${bad.length}. Ниже 25% дом может рухнуть.</p>${ui.btn('fixall', 'Починить всё')}` : ''}${S.d.town ? `<h3>Не хватает</h3>${Layout.advice().filter(q => !/^(fixall|open)/.test(q[2])).slice(0, 3).map(([t, y, a, l]) => `<button class="tip" data-a="${a}"><b>${ui.esc(t)}</b><span>${ui.esc(y)}</span></button>`).join('') || '<p>Всё есть. Строй для души.</p>'}` : '<p>Дом есть. Когда соберёшь людей, поставь флаг, и он станет посёлком.</p>'}`;
  },
  Удобства() { const S = R.S, L = Layout.lacks(); return `<h3>Планировка ${round(S.d.plan * 100)}%</h3><p>Чем больше под рукой, тем веселее люди. Производство сейчас ×${(.85 + .3 * S.d.plan).toFixed(2)}.</p>${L.map(([k, B]) => { const q = Layout.RULE[k]; return `<div class="wk"><span>${q.n}: нет у ${B.length}</span>${q.fix ? `<button class="chp" data-a="v-put:${q.fix}" ${C.locked(q.fix) ? 'disabled' : ''}>Ставить</button>` : ''}</div>`; }).join('') || '<p>Всё под рукой, хоть открытки печатай.</p>'}`; },
  Оборона() {
    const S = R.S, T = R.town(), q = rim(), n = id => Pl.placed.filter(o => o.p.id === id).length; return `${wallCard()}<h3>Оборона ${T.def}</h3>${row('Стена вокруг', round(q.v * 100) + '%')}${row('Слабое место', q.v > .97 ? 'нет' : SIDE(q.gap))}${row('Вышек и турелей', n('tower') + n('turret'))}${row('Стража', T.jobs.guard || 0)}${row('Набег ждут к дню', S.raid)}<p>Полное кольцо даёт обороне +30%. ${q.v > .97 ? 'Кольцо замкнуто: пусть теперь стучат.' : 'Мертвецы идут туда, где дыра. Красное на границе и есть дыра.'}</p>`;
  },
  Границы() {
    const S = R.S, n = S.d.land, no = C.landWhy(), c = D.LAND[n] && R.less(D.LAND[n]), L = claims(); return `<h3>Межевание ${n} из ${D.LAND.length}</h3><p>Каждый шаг отодвигает границу на ${D.LANDSTEP} м. Земли больше, но и стену тянуть дальше.</p>${no ? `<p class="warn">${no}</p>` : `${ui.cost(c)}${ui.btn('v-land', 'Отодвинуть границу', 'pri', !R.has(c))}`}${row('Влияние ратуши', C.hall() ? C.influence('hall', S.b[C.hall()[0]].l) + ' м' : 'нет ратуши')}${row('Районов', `${Ward.list().length} из ${Ward.lim()}`)}<div class="two2">${ui.btn('v-put:flag', 'Ещё флаг', '', !!C.locked('flag'))}${ui.btn('v-cat:Районы', 'Район')}</div>${L.length ? `<h3>Можно занять</h3>${L.slice(0, 4).map(b => `<div class="wk"><span>${ui.esc(b.name)}</span><button class="chp" data-a="claim:${b.id}">Занять</button></div>`).join('')}` : ''}`;
  },
  Дела() {
    const c = Estate.crops(), y = Estate.yards(), n = R.num('farm'), out = o => Object.entries(o).filter(q => q[1] > .05).map(([k, v]) => `${ui.name(k).toLowerCase()} +${num(v).replace('+', '')}`).join(', ');
    return `<h3>Общие дела</h3><p>Три ступени у каждого. Следующая открывается вместе со ступенью посёлка.</p>${Object.entries(D.PROJ).map(([k, q]) => { const l = Estate.proj(k), no = l < 3 && C.rank().i < l + 1 ? `Нужна ступень «${D.RANKS[l + 1][0]}»` : ''; return `<div class="pj"><p class="kv"><span><b>${q.n}</b> ${l ? q.fx(l) : q.t.toLowerCase()}</span>${l}/3</p>${l > 2 ? `<p class="dim">${q.st[2]}</p>` : `<p class="dim">${q.st[l]}. ${q.fx(l + 1)}</p>${no ? `<p class="dim">${no}</p>` : `${ui.cost(Estate.projCost(k))}${ui.btn('v-proj:' + k, 'Сделать', '', !R.has(Estate.projCost(k)))}`}`}</div>`; }).join('')}<h3>Земля кормит</h3>${row('Огородов', n)}${n && out(c.out) ? `<p>С грядок в день: ${out(c.out)}</p>` : ''}${row('Усадеб', `${y.n} из ${R.mine().filter(s => R.kind(s[1]) === 'home').length}`)}${y.n ? `<p>С усадеб в день: ${out(y.day)}. Настроение +${y.mood.toFixed(1)}</p>` : '<p>Нажми на жилой дом и заведи при нём двор.</p>'}`;
  },
  Доход() { const S = R.S, T = R.town(), P = R.mine().map(s => Daily.pile(s[0])).filter(p => p?.n), sum = {}; for (const p of P) sum[p.k] = (sum[p.k] || 0) + p.n; const shops = C.shops(), stop = shops.filter(w => !(w.k > 0)); return `<h3>Накопили здания</h3>${Object.entries(sum).map(([k, n]) => row(ui.name(k), n)).join('') || '<p>Пока пусто.</p>'}${ui.btn('dl-all', 'Собрать всё', 'pri', !P.length)}${row('Казна в день', num(T.day.tokens - T.pay))}${row('Производств стоит', `${stop.length} из ${shops.length}`)}${shops.length ? row('Носильщики успевают', round(C.porters() * 100) + '%') : ''}${stop.slice(0, 3).map(w => `<p class="warn">${ui.name(w.id)}: ${(w.why || 'остановлено').toLowerCase()}</p>`).join('')}`; },
};
/** Стена вокруг деревни: автоматом по границе или вручную */
let plan = null, planT = 0, planK = ''; const ringId = () => { const m = R.S.d.ringm; return m && usable(m) ? m : 'wall'; }, usable = id => { const t = (D.BUILD[id] || D.HOUSES[id]).tech; return !C.locked(id) && (!t || C.tech(t)); }, plotNow = () => { const P = plots(); return P[plot] || P[0]; };
function ring() { const g = plotNow(); if (!g) return []; const k = ringId() + R.S.put.length + '|' + g.map(o => o.r | 0) + plot; if (!plan || k !== planK || Date.now() - planT > 9000) { plan = Pl.ringPlan(g, rim(g), ringId()); planK = k; planT = Date.now(); } return plan; }
function wallCard() {
  const L = ring().filter(q => !q.have), id = ringId(), gates = L.filter(q => q.gate).length, sum = {}; let can = 0; for (const q of L) { let ok = 1; const c = R.buildCost(q.id); for (const k in c) { sum[k] = (sum[k] || 0) + c[k]; if (R.avail(k) < sum[k]) ok = 0; } if (ok && can >= 0) can++; else can = -abs(can) - 1e-9; } can = floor(abs(can) + 1e-6);
  return `<h3>Стена по границе</h3>${!L.length ? '<p>Замкнута, дыр нет.</p>' : `<div class="ord">${Pl.FENCES.filter(usable).map(k => `<button class="chp ${k === id ? 'on' : ''}" data-a="v-ringm:${k}">${ui.name(k)}</button>`).join('')}</div>${row('Осталось', `${L.length} ${pl(L.length, 'секция', 'секции', 'секций')}${gates ? `, ворот ${gates}` : ''}`)}${ui.cost(sum)}${ui.btn('v-ring', can >= L.length ? 'Автоматом по периметру' : can ? `Автоматом: ${can} из ${L.length}` : 'Автоматом: нет материалов', 'pri', !can)}`}${ui.btn('v-cat:Оборона', 'Вручную, пальцем')}<button class="tog ${R.S.d.ringday ? 'on' : ''}" data-a="v-ringday" role="switch" aria-checked="${!!R.S.d.ringday}"><i></i><span><b>Достраивать каждое утро</b>До ${DAILY} секций со склада, последнюю треть запаса не трогают</span></button>`;
}
const DAILY = 8;
/** Утро: бригада тянет стену дальше, если игрок велел */
export function dawn() { const S = R.S; if (!S.d.ringday || !S.d.town || R.baseReg() !== W.REG || !S.folk.length) return; const was = plot; plot = 0; const n = Pl.ringBuild(ring(), DAILY); plot = was; if (n) C.log(`Стена: поставлено секций ${n}`); }
/** Ничьи дома у самой границы: их занимают прямо отсюда */
const claims = () => { const L = W.lands.filter(q => q.id === 'me'); return W.buildings.filter(b => R.S.b[b.id] && !R.S.b[b.id].o && L.some(q => dist(q, b) < q.r + b.R + 6)); };
function house(b) {
  const S = R.S, s = S.b[b.id], kind = R.kind(b.type), k = D.KINDS[kind], w = Daily.work(b.id), SP = D.SPEC[kind], bf = D.LVL[kind] || D.LVL.home, cost = s.l < 5 && R.upgCost(s.l), q = Daily.inLine(b.id), now = Daily.fits(b.id) && S.d.dl.works.length < Daily.crews(), fr = Blaze.at(b.id), nx = bf[s.l - 1], sp = R.spec(b.id), wd = Ward.at(b.x, b.z);
  const val = l => round(k.v[l - 1] * (sp?.v || 1) * 10) / 10, fx = q => Object.entries(q.fx).map(([f, n]) => `${D.FXN[f]} ${n > 0 ? '+' : ''}${n}`).join(', '), gain = q => [q.v !== 1 && `${k.f.toLowerCase()} ${q.v > 1 ? '+' : '−'}${round(abs(q.v - 1) * 100)}%`, fx(q)].filter(Boolean).join(', ');
  return `<div class="top"><div><h3>${ui.esc(b.name)}</h3><p>Уровень ${s.l} из 5${sp ? '. ' + D.SPEC[kind][s.sp][0] : ''}</p></div>${lvBar(s.l)}</div>${row(k.f, `${val(s.l)} ${k.t}`)}${row('Состояние', `<em class="${s.c < 25 ? 'dn' : s.c < 60 ? 'md' : ''}">${s.c < 25 ? 'аварийное, ' : ''}${round(s.c)}%</em>`)}${s.c < 100 ? `${ui.cost(R.repairCost(s))}${ui.btn('v-fix', 'Починить', s.c < 60 ? 'pri' : '', !R.has(R.repairCost(s)))}` : ''}
    ${fr ? `<p class="warn"><b>Дом горит.</b> Прочность уходит. Беги тушить: ведро берётся из запасов.</p>` : ''}${w ? `<h3>Строится уровень ${s.l + 1}</h3><div class="wk"><span>Осталось</span><b data-w="${b.id}"></b></div>${ui.btn('v-hurry', `Закончить за ${Daily.hurryCost(w)} жетонов`, 'pri', R.avail('tokens') < Daily.hurryCost(w))}${s.l < 4 ? ui.btn('v-up', q < 0 ? 'Потом ещё уровень' : 'Убрать из очереди') : ''}` : s.l < 5 ? `<h3>Уровень ${s.l + 1}</h3><p>${k.f}: ${val(s.l)} → <b>${val(s.l + 1)}</b> ${k.t}.${nx ? ` ${nx[2]}: ${D.FXN[nx[0]]} +${nx[1]}.` : ''} Снаружи: ${D.LOOKS[s.l]}.</p>${ui.cost(cost)}${q >= 0 ? `<p>В очереди ${q + 1}-й: ${Daily.waits(b.id)}.</p>` : ''}${ui.btn('v-up', q >= 0 ? 'Убрать из очереди' : now ? `Улучшить, ${Daily.clock(Daily.time(s.l))}` : 'Поставить в очередь', q >= 0 ? '' : 'pri')}` : '<p>Высший уровень: лучше в крае не найти.</p>'}
    ${SP ? s.l < 3 ? '<p class="dim">С третьего уровня зданию выбирают профиль.</p>' : `<h3>Профиль</h3>${s.sp ? '' : `<p>Один из двух. Сменить можно, но снова за материалы.</p>`}${ui.cost(D.SPECCOST)}${Object.entries(SP).map(([q, [n, e, t]]) => `<button class="tip ${s.sp === q ? 'on' : ''}" data-a="v-spec:${q}" ${s.sp === q ? 'disabled' : ''}><b>${n}</b><span>${t}. ${gain(e)}</span></button>`).join('')}` : ''}
    ${homestead(b)}${Home.heart() === b ? '<p class="note">Это главный дом: здесь спят, отсюда ходят на работу и сюда ты вернёшься, если упадёшь.</p>' : C.hall() ? '' : ui.btn('v-home', 'Сделать главным домом')}<div class="two2">${ui.btn('v-in', 'Внутрь', 'pri')}${ui.btn('p-move', 'Перенести', '', !Pl.canMove(b))}</div>${paints(s.tint, wd)}<div class="two2">${Pl.canMove(b) ? ui.btn('v-del', 'Снести', 'bad') : R.held().some(q => q[0] === b.id) ? ui.btn('leave:' + b.id, 'Отказаться', 'bad') : ''}</div>`;
}
const paints = (t, wd) => `<div class="sws">${Pl.COLORS.map((c, i) => `<button class="sw ${(t || '#ffffff') === c ? 'on' : ''}" style="background:${c}" data-a="v-tint:${i}" aria-label="Цвет ${i + 1}"></button>`).join('')}</div>${wd ? ui.btn('v-style', `Весь район «${ui.esc(wd.n)}» в этот цвет`) : ''}`;
/** Усадьба при жилом доме: двор, сарай, сад */
function homestead(b) { if (!Estate.isHome(b)) return ''; const l = Estate.est(b.id), q = D.EST[l]; return `<h3>Усадьба ${l} из ${D.EST.length}</h3>${q ? `<p>${q.n}: ${q.t.toLowerCase()}. В день ${Object.entries(q.day).map(([k, n]) => `${ui.name(k).toLowerCase()} +${n}`).join(', ')}, настроение +${q.mood}.</p>${ui.cost(Estate.estCost(l))}${ui.btn('v-est', l ? 'Расширить' : 'Завести двор', '', !R.has(Estate.estCost(l)))}` : '<p>Куры, яблони и самовар. Дальше только дворянский титул.</p>'}`; }
const twin = o => { const n = /wall$|gate$|^fence_|^tower|^turret|^spikes|^sandbags/.test(o.p.id) ? Estate.twins(o).length : 0; if (n < 2) return ''; const c = Object.fromEntries(Object.entries(Estate.liftCost(o.p)).map(([k, v]) => [k, v * n])); return `<p>Таких же: ${n}. На все нужно:</p>${ui.cost(c)}${ui.btn('v-liftall', 'Улучшить все', '', !R.has(Estate.liftCost(o.p)))}`; };
/** Уровень постройки, посевы огорода, оружие вышки */
function extras(o, w) {
  const p = o.p, l = Estate.lv(p), nx = l < 3 && Estate.canLift(p.id), c = nx && Estate.liftCost(p); let h = '';
  for (const [a, b] of w?.near || []) h += row(a, b); if (p.id === 'orchard') h += row('Возраст сада', ['', 'саженцы', 'цветёт', 'плодоносит'][Estate.stage(p)]);
  if (nx) h += `<h3>Уровень ${l + 1}: ${D.PUP[p.id][l - 1].toLowerCase()}</h3><p>Крепче, а пользы ${l === 1 ? 'в полтора раза' : 'вдвое'} больше, чем у простой постройки.</p>${ui.cost(c)}${ui.btn('v-lift', 'Улучшить', 'pri', !R.has(c))}${twin(o)}`;
  if (p.id === 'farm') h += `<h3>Что сажаем</h3>${Object.entries(D.CROPS).map(([k, q]) => `<button class="tip ${(p.c || 'veg') === k ? 'on' : ''}" data-a="v-crop:${k}"><b>${q.n}</b><span>${q.t}</span></button>`).join('')}`;
  if (p.id === 'tower') h += `<h3>Оружие вышки</h3>${Object.entries(D.TOWERW).map(([k, q]) => { const on = (p.w || 'bow') === k, cost = Estate.armCost(k), no = q.tech && !C.tech(q.tech) ? `Нужна технология: ${D.TECH[q.tech].n}` : ''; return `<button class="tip ${on ? 'on' : ''}" data-a="v-arm:${k}" ${on || no || !R.has(cost) ? 'disabled' : ''}><b>${q.n}</b><span>${q.t}. ${q.dmg ? `Урон ${q.dmg}, ` : ''}${q.r} м${q.ammo ? `, на складе ${ui.name(q.ammo).toLowerCase()}: ${floor(R.S.stock[q.ammo] || 0)}` : ''}.${on ? ' Стоит.' : no ? ` ${no}.` : ` Цена: ${R.costText(cost)}`}</span></button>`; }).join('')}`; return h;
}
function thing(o) { const id = o.p.id, B = D.BUILD[id], r = Layout.reach(id), w = C.shops().find(q => R.S.put[q.i] === o.p); const mx = Estate.hpOf(o.p); return `<h3>${Estate.nameOf(o.p)}</h3><p>${B.t}</p>${row('Прочность', `${round(min(1, (o.p.hp ?? mx) / mx) * 100)}%`)}${Estate.defOf(o.p) ? row('Оборона', '+' + round(Estate.defOf(o.p) * 10) / 10) : ''}${B.cheer ? row('Настроение', '+' + B.cheer) : ''}${r ? row('Обслуживает зданий', Layout.serves(o.x, o.z, r)) : ''}${w ? row('Работает', w.k > 0 ? round(w.k * 100) + '%' : (w.why || 'нет').toLowerCase()) : ''}${extras(o, w)}${id.startsWith('ward_') ? ui.btn('open:wards', 'Управлять районом') : ''}<div class="two2">${ui.btn('p-move', 'Перенести')}${ui.btn('v-del', 'Снести', 'bad')}</div>${Pl.PAVED[id] ? '' : paints(o.p.tint)}`; }
const put = (e, h) => { if (e.dataset.h !== h) { e.dataset.h = h; e.innerHTML = h; } };
export function draw() {
  if (!on()) return; const el = $('vil'), S = R.S, T = R.town(), r = C.rank(), nx = D.RANKS[r.i + 1], G = plots(); const placing = !!Pl.ghost.id; el.classList.toggle('put', placing); el.classList.toggle('cat', !!cat); if (placing) { tint(); return shelf(cat ? `<div class="its">${goods()}</div>` : ''); } if (sel && !alive(sel)) sel = null;
  put(el.querySelector('header'), `<div><b>${ui.esc(S.d.town ? S.d.name : 'Твой дом')}</b><span>${S.d.town ? `${r.n}, жителей ${T.pop} из ${T.beds}${nx ? `, до «${nx[0]}» нужно ${nx[1]}` : ''}` : 'Пока без флага'}</span></div><p>${[['tokens', T.day.tokens - T.pay], ['can', T.day.can - T.eat], ['water', T.day.water - T.drink], ['wood'], ['stone'], ['scrap'], ['parts']].map(([k, v = T.day[k] || 0]) => `<span title="${ui.name(k)}">${ui.img(k)}<b>${R.avail(k)}</b>${round(v) ? `<i class="${v < 0 ? 'dn' : 'up'}">${num(v)}</i>` : ''}</span>`).join('')}</p>${G.length > 1 ? ui.btn('v-next', `Участок ${plot + 1} из ${G.length}`) : ''}<button class="x" data-a="v-x" aria-label="Закрыть">×</button>`);
  put(el.querySelector('.lay'), LAYERS.filter(n => S.d.town || n === 'Здания').map(n => `<button class="${n === layer ? 'on' : ''}" data-a="v-lay:${n}">${n}</button>`).join('')); const A = el.querySelector('aside'), h = sel ? sel.o.obj ? house(sel.o) : thing(sel.o) : SIDEP[layer]();
  const key = sel ? sel.o.id || sel.o.p.id + sel.o.x : layer; if (A.dataset.k !== key) { A.dataset.k = key; A.scrollTop = 0; } put(A, h); el.classList.toggle('fold', fold && !sel); el.classList.toggle('cat', !!cat);
  shelf(`${cat ? `<div class="its">${goods()}</div>` : ''}<nav>${cats().map(n => `<button class="${n === cat ? 'on' : ''}" data-a="v-cat:${n}">${n}</button>`).join('')}</nav>`); clocks(); marks(); tint();
}
/** Лента построек: после обновления остаётся там, куда её докрутили */
let shelfCat = ''; function shelf(h) { const e = $('vil').querySelector('.pal'), at = shelfCat === cat && e.querySelector('.its')?.scrollLeft || 0; put(e, h); const L = e.querySelector('.its'); if (L && L.scrollLeft !== at) L.scrollLeft = at; shelfCat = cat; }
const clocks = () => { for (const e of $('vil').querySelectorAll('[data-w]')) { const w = Daily.work(e.dataset.w); e.textContent = w ? Daily.clock(w.end - Date.now()) : 'готово'; } };
/** Что написать над зданием: [текст, вид, что делает нажатие] */
function mark(s, b) {
  const q = R.S.b[s[0]], w = Daily.work(s[0]); if (layer === 'Доход') { const p = Daily.pile(s[0]); return p?.n ? [`${ui.img(p.k)}${p.n}`, p.n >= p.cap ? 'full' : '', 'v-get:' + s[0]] : null; } if (Blaze.at(s[0])) return ['горит', 'bad']; if (w) return [Daily.clock(w.end - Date.now()), 'work'];
  if (layer === 'Удобства') { const L = Layout.check(b.x, b.z, b.type, b.R * .6).filter(k => !k[1]); return L.length ? [L.slice(0, 2).map(k => Layout.RULE[k[0]].n).join(', ') + (L.length > 2 ? ` и ещё ${L.length - 2}` : ''), 'bad'] : ['всё есть', 'ok']; }
  if (q.c < 25) return ['аварийное', 'bad']; if (layer === 'Оборона' || q.c < 60) return [round(q.c) + '%', q.c < 60 ? 'bad' : '']; const n = Daily.inLine(s[0]), up = Daily.fits(s[0]) && R.S.d.dl.works.length < Daily.crews(); return [`${lvBar(q.l)}${n < 0 ? '' : ` ${n + 1}-й`}`, up ? 'can' : ''];
}
/** Слой красит сами дома: удобства, прочность, доход. На слое «Здания» и при стройке цвета обычные */
const HUE = { ok: '#6fe08a', md: '#ffd45e', bad: '#ff6a58', off: '#8b949c' }, hue = (s, b) => { const q = R.S.b[s[0]]; if (layer === 'Удобства') { const L = Layout.check(b.x, b.z, b.type, b.R * .6), n = L.filter(k => k[1]).length / (L.length || 1); return n > .85 ? HUE.ok : n > .5 ? HUE.md : HUE.bad; } if (layer === 'Оборона') return q.c > 75 ? HUE.ok : q.c > 45 ? HUE.md : HUE.bad; if (layer === 'Доход') { const p = Daily.pile(s[0]); return !p ? HUE.off : p.n >= p.cap ? HUE.md : p.n ? HUE.ok : HUE.off; } return ''; };
let dyed = new Map();
function tint(off) {
  const now = new Map(); if (!off && on() && !Pl.ghost.id) for (const s of R.mine()) { const b = X.building(s[0]), c = b && hue(s, b); if (c && b !== sel?.o) now.set(b, c); }
  for (const b of dyed.keys()) if (!now.has(b) && W.buildings.includes(b)) paintOf(b, b !== sel?.o ? b.tint || Facade.wash(b) : null); for (const [b, c] of now) paintOf(b, c); dyed = now;
}
const paintOf = (b, c) => { const u = c && b.mat?.userData.u?.uTint; if (u) u.value.set(c); };
let L0 = [];
function marks() { L0 = R.mine().map(s => [s[0], X.building(s[0])]).filter(q => q[1]).map(([id, b]) => [b, mark([id], b), 'v-sel:' + id]).filter(q => q[1]).map(([b, m, a]) => [b, m[0], m[1], m[2] || a]); if (layer === 'Границы') L0.push(...claims().map(b => [b, 'Занять', 'can', 'claim:' + b.id])); }
export function step(dt) {
  if (!on()) return; X.hero.inv = max(X.hero.inv, .5); if (X.raid() || !X.play() || R.S.h.hp <= 0) { close(); return X.raid() && ui.msg('Набег! Чертежи потом', 'bad'); } const box = $('vil').querySelector('.tags'), z = W.uiZoom.v; if ((sec += dt) > 1) { sec = 0; if (!ui.isOpen()) draw(); }
  const hide = !!Pl.ghost.id || ui.isOpen(), top = 48 * z, left = 98 * z, f = free(), right = innerHeight > innerWidth ? innerWidth : f.x + f.w; let n = 0; if (!hide) for (const [b, t, c, a] of L0) { const p = X.toScreen(b.x, b.y + b.m.h + b.extra * b.sh * 1 + 1.6, b.z); if (p[2] > 1 || p[0] < left || p[0] > right || p[1] < top + 14 || p[1] > innerHeight - 30) continue; const e = tags[n] ||= box.appendChild(document.createElement('button')); n++; e.hidden = false; e.className = c + (sel?.o === b ? ' on' : ''); e.dataset.a = a; e.setAttribute('aria-label', b.name); const h = sel?.o === b ? `<b>${ui.esc(b.name)}</b>` : t; if (e.dataset.h !== h) { e.dataset.h = h; e.innerHTML = h; } e.style.transform = `translate(${p[0] / z | 0}px,${p[1] / z | 0}px) translate(-50%,-100%)`; }
  for (; n < tags.length; n++) tags[n].hidden = true; const svg = $('vil').querySelector('svg.rim'); svg.style.display = layer === 'Оборона' && !hide ? '' : 'none'; if (layer === 'Оборона' && !hide) ringLine(svg, z);
}
let R0 = null, rT = 0;
function ringLine(svg, z) { if (!R0 || Date.now() - rT > 900) { R0 = rim(plots()[plot]); rT = Date.now(); } if (!R0.E) return; const at = (x, y) => { const p = X.toScreen(x, W.heightAt(x, y) + .6, y); return [p[0] / z | 0, p[1] / z | 0]; }; let ok = '', no = '', gt = ''; for (const q of ring()) { const u = cos(q.a) * 1.5, v = -sin(q.a) * 1.5, s = `M${at(q.x - u, q.z - v)}L${at(q.x + u, q.z + v)}`; q.have ? ok += s : q.gate ? gt += s : no += s; } svg.innerHTML = `<path class="no" d="${no}"/><path class="ok" d="${ok}"/><path class="gt" d="${gt}"/>`; }
/** Стройка закончилась, пока деревня на экране */
export function built(id) { const b = X.building(id); if (!b) return; for (let i = 0; i < 40; i++) { const a = Math.random() * 6.3; X.puff(b.x + sin(a) * b.m.w / 2, b.y + .3, b.z + cos(a) * b.m.d / 2, { life: 1.4, size: .6, grow: 1.4, vy: 1, spread: 1.5, a: .3, col: [.6, .55, .48] }); } X.snd('good'); draw(); }

// ---------- нажатия ----------
const own = f => () => { if (sel?.o.obj) f(sel.o); draw(); };
export const acts = {
  village: c => open(c), 'v-x': () => cat || sel ? (cat = null, pick(null), draw()) : close(), 'v-next': () => { plot = (plot + 1) % plots().length; pick(null); frame(); draw(); }, 'v-lay': n => { fold = n === layer && !sel && !cat ? !fold : false; layer = n; cat = null; pick(null); draw(); }, 'v-cat': n => { if (n === 'Чертежи') return ui.open('build', n); cat = cat === n ? null : n; pick(null); draw(); }, 'v-street': () => { const L = ['izba', 'hut', 'dacha', 'house', 'mansard', 'brickhouse', 'town'].filter(usable), id = L.find(k => has(R.buildCost(k))) || L[0]; if (!id) return ui.msg('Сначала оснуй посёлок: улице нужны дома', 'bad'); cat = 'Здания'; pick(null); Pl.avenue(id); draw(); reveal(); },
  'v-sel': id => { const b = X.building(id); if (sel?.o === b) pick(null); else pick(b); draw(); }, 'v-get': id => { Daily.collect(id); draw(); }, 'v-put': id => { if (Pl.ghost.st && D.HOUSES[id]) { Pl.streetOf(id); return draw(); } const q = cat; if (!q || q !== 'Нужное' && !(q === 'Здания' ? D.HOUSES : Object.fromEntries((D.GROUPS[q] || []).map(k => [k, 1])))[id]) cat = groupOf(id); pick(null); if (q) cat ||= q; Pl.place(id); draw(); reveal(); }, 'v-roads': () => { cat = null; Pl.roads(X.path); draw(); }, 'v-pave': () => { const L = dirt(); let n = 0; for (const p of L) if (R.pay({ stone: 1 })) { p.l = 2; n++; } else break; if (n) { Pl.repave(); X.snd('chop'); } ui.msg(n ? `Замощено: ${n}${n < L.length ? `. Ещё на ${L.length - n} не хватило камня` : ''}` : 'Нет камня', n ? 'good' : 'bad'); draw(); },
  'v-est': own(b => Estate.raise(b) && R.H.sync()), 'v-lift': () => { if (sel && !sel.o.obj) Estate.lift(sel.o); draw(); }, 'v-liftall': () => { if (sel && !sel.o.obj) Estate.liftAll(sel.o); draw(); }, 'v-ringm': k => { R.S.d.ringm = k; draw(); }, 'v-ringday': () => { R.S.d.ringday = R.S.d.ringday ? 0 : 1; draw(); },
  'v-ring': () => { const L = ring(), n = Pl.ringBuild(L), left = L.filter(q => !q.have).length; plan = R0 = null; ui.msg(n ? left ? `Поставлено секций: ${n}. Осталось ${left}` : 'Кольцо замкнуто. Пусть теперь стучат' : 'Не хватает материалов', n ? 'good' : 'bad'); draw(); }, 'v-arm': k => { if (sel && !sel.o.obj) Estate.arm(sel.o, k); draw(); }, 'v-crop': k => { if (sel?.o.p) sel.o.p.c = k; X.snd('ui'); draw(); }, 'v-proj': k => { Estate.fund(k); draw(); },
  'v-clear': () => { Pl.clearing(Pl.vil); draw(); }, 'v-land': () => { C.moreLand(); draw(); },
  'v-up': own(b => { if (Daily.order(b.id)) X.snd('ui'); }), 'v-first': id => { Daily.first(id); draw(); }, 'v-drop': id => { Daily.order(id); draw(); }, 'v-line': () => { for (const s of R.mine().filter(s => Daily.fits(s[0]) && Daily.inLine(s[0]) < 0).sort((a, b) => R.S.b[a[0]].l - R.S.b[b[0]].l)) if (R.S.d.dl.queue.length < Daily.LINE) Daily.order(s[0]); draw(); }, 'v-fix': own(b => R.repair(b.id)), 'v-hurry': own(b => Daily.hurry(b.id)), 'v-in': own(b => X.look(b.id)), 'v-spec': k => { if (sel?.o.obj) R.setSpec(sel.o.id, k); draw(); },
  'v-tint': i => { Pl.paint(+i); draw(); }, 'v-style': own(b => { const p = Ward.at(b.x, b.z), t = R.S.b[b.id].tint; if (!p) return; let n = 0; for (const s of R.mine()) { const q = X.building(s[0]); if (q && dist(q, p) < Ward.RAD) { R.S.b[s[0]].tint = t; n++; } } R.H.sync(); ui.msg(`Перекрашено зданий: ${n}`, 'good'); }),
  'v-home': own(b => Home.settle(b.id)), 'v-del': () => ui.dialog('Снести?', 'Половина материалов вернётся. Воспоминания нет.', [['Снести', () => { Pl.demolish(); sel = null; draw(); }, 'bad'], ['Оставить']]),
};
