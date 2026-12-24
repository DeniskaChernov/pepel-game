// Осмотр здания: разрез в сумерках, выноски к частям, улучшения до и после. Камеру и свет ставит main.js, правила в city.js и game.js.
import * as Layout from './layout.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import { ring } from './hall.js';
import * as Daily from './daily.js';
import * as Cellar from './cellar.js';

const { max, min, round, sin, cos, hypot, PI } = Math, $ = i => document.getElementById(i);
let X, sel = 'shell', pop = null, trees = [], hid = [], tags = [];
/** b — здание, yaw — откуда смотрит камера */
export const cam = { b: null, yaw: 0, h: 20 };
export function init(ctx) {
  X = ctx; const el = $('look'); let px = null; el.addEventListener('pointerdown', e => { if (!e.target.closest('button,aside')) px = e.clientX; }); addEventListener('pointerup', () => px = null);
  el.addEventListener('pointermove', e => { if (px === null || !cam.b) return; cam.yaw -= (e.clientX - px) * .008; px = e.clientX; clear(); });
}
const types = b => ['shell', ...Object.keys(C.furnOf(b.type))];
export function open(id) { if (cam.b) shut(); const b = X.W.buildings.find(b => b.id === id); if (!b || R.S.b[id].o !== 'me') return; cam.b = b; cam.yaw = b.a + .72; cam.h = max(b.m.w, b.m.d) * 1.25 + 5 + b.extra * 2.4; sel = 'shell'; b.setInside(false); clear(); draw(); $('look').hidden = false; }
function shut() { cam.b.setInside(false); restore(); cam.b = null; }
export function close() { if (cam.b) shut(); $('look').hidden = true; }
const restore = () => { for (const n of trees) if (!n.gone) X.W.transformNode(n, 1); trees = []; for (const o of hid) o.visible = true; hid = []; };
/** Убрать с линии взгляда деревья и соседние дома */
function clear() {
  restore(); const b = cam.b, sx = sin(cam.yaw), sz = cos(cam.yaw), inWay = (x, z, r) => { const dx = x - b.x, dz = z - b.z, f = dx * sx + dz * sz, s = Math.abs(dx * sz - dz * sx); return f > -r && f < 34 && s < b.R + r && hypot(dx, dz) < 40; };
  for (const n of X.W.nodes.values()) if (n.kind === 'tree' && !n.gone && inWay(n.x, n.z, 3)) { X.W.transformNode(n, 0); trees.push(n); } for (const o of X.W.buildings) if (o !== b && inWay(o.x, o.z, o.R - 1.5)) { o.obj.visible = false; hid.push(o.obj); }
}
const spot = (b, t) => { if (t === 'shell') return { ...b.toWorld(-b.m.w / 2, -b.m.d / 2, {}), y: b.y + b.m.h }; const f = (b.fl0 || []).find(f => f[4] === t) || (b.m.furn || []).find(f => f[0] === t); const p = f ? f.length === 5 && typeof f[4] === 'string' ? [f[1], f[2]] : [f[1], f[2]] : [0, 0]; return { ...b.toWorld(p[0], p[1], {}), y: b.y + 1.1 }; };
const eff = (F, l, n) => `${F.one ? F.v[l] : +(F.v[l] * n).toFixed(1)} ${F.u}`;
/** Баффы здания: полученные, следующий и будущие */
const buffs = (kind, l) => `<ul class="bf">${(D.LVL[kind] || D.LVL.home).map(([k, n, t], i) => `<li class="${i + 2 <= l ? 'on' : i + 1 === l ? 'nx' : ''}"><i>${i + 2}</i><b>${t}</b><span>${/^%/.test(D.FXN[k]) ? `+${n}${D.FXN[k]}` : `${D.FXN[k]} +${n}`.replace(/^(.*?) \+(\d+)$/, (_, a, b) => /^(к |настр)/.test(a) ? `${a} +${b}` : `+${b} ${a}`)}</span></li>`).join('')}</ul>`;
/** Кнопка стройки или её ход */
const build = (id, s) => { const w = Daily.work(id), { btn, cost } = X.ui, busy = R.S.d.dl.works.length >= Daily.crews(); return w ? `<div class="bw2"><i class="bar"><u></u></i><b></b></div>${btn('k-hurry', `Закончить сейчас: ${Daily.hurryCost(w)} жетонов`, 'pri', R.avail('tokens') < Daily.hurryCost(w))}` : cost(R.upgCost(s.l)) + btn('k-up', busy ? 'Все бригады заняты' : `Улучшить, ${Daily.clock(Daily.time(s.l))}`, 'pri', busy || !R.has(R.upgCost(s.l)) || s.c < 60); };
/** Стройка этого дома закончилась, пока он на экране */
export function built() { if (!cam.b) return; burst(); rise(); draw(); }
function tick() { const e = $('look').querySelector('.bw2'), w = e && Daily.work(cam.b.id); if (!w) return; e.querySelector('u').style.transform = `scaleX(${(Date.now() - w.t0) / (w.end - w.t0)})`; e.querySelector('b').textContent = Daily.clock(w.end - Date.now()); }
function draw() {
  const b = cam.b, S = R.S, s = S.b[b.id], k = D.KINDS[R.kind(b.type)], { btn, cost, img, esc } = X.ui, F = D.FURN[sel], n = C.furnOf(b.type)[sel] || 0, l = s.f?.[sel] || 1, L = R.near(), kind = R.kind(b.type);
  const part = sel === 'shell' ? s.l > 4 ? `<h3>Здание</h3><p>Высший уровень: лучше в крае не найти.</p>${buffs(kind, s.l)}` : `<h3>Здание, уровень ${s.l + 1}</h3><p>${k.f}: ${k.v[s.l - 1]} → <b>${k.v[s.l]}</b> ${k.t}. Снаружи: ${D.LOOKS[s.l]}${s.l < 3 ? `. Откроется мебель ${s.l + 1} уровня` : ''}${kind === 'home' ? `, предел уровня героя ${7 + (s.l + 1) * 4}` : kind === 'barracks' ? `, предел уровня героя ${12 + (s.l + 1) * 8}` : ''}.</p>${build(b.id, s)}${s.c < 60 ? '<p class="warn">Сначала почини.</p>' : ''}${buffs(kind, s.l)}`
    : `<h3>${F.n}</h3><div class="ba"><figure>${sel === 'cozy' ? '' : img(`f_${sel}${l}`)}<figcaption>${F.l[l - 1]}<b>${eff(F, l - 1, n)}</b></figcaption></figure>${l < 3 ? `<i>→</i><figure class="next">${sel === 'cozy' ? '' : img(`f_${sel}${l + 1}`)}<figcaption>${F.l[l]}<b>${eff(F, l, n)}</b></figcaption></figure>` : ''}</div>${l < 3 ? cost(C.furCost(b.id, sel)) + btn('k-fur', l + 1 > s.l ? `Нужен ${l + 1} уровень здания` : 'Улучшить', 'pri', l + 1 > s.l || !R.has(C.furCost(b.id, sel))) : '<p>Лучше не бывает.</p>'}`;
  $('look').querySelector('aside').innerHTML = `<header><button data-a="k-go:-1" aria-label="Предыдущее здание" ${L.length < 2 ? 'disabled' : ''}>‹</button><div><b>${esc(b.name)}</b><span>${k.f}. Уровень ${s.l} из 5</span></div><button data-a="k-go:1" aria-label="Следующее здание" ${L.length < 2 ? 'disabled' : ''}>›</button></header>
    <div class="ringrow"><div>${ring(s.c / 100, round(s.c), s.c < 50 ? 'var(--red)' : 'var(--cy)')}<span>состояние</span></div><div>${ring(s.l / 5, s.l, 'var(--amb)')}<span>уровень</span></div><div>${ring(k.v[s.l - 1] / k.v[4], k.v[s.l - 1], 'var(--grn)')}<span>${k.f.toLowerCase()}</span></div></div>
    ${R.S.d.town ? Layout.chipsOf(b) : ''}<div class="up">${part}${sel === 'shell' ? Cellar.panel(b, X.ui) : ''}</div><div class="more">${s.c < 100 ? btn('k-fix', 'Починить', '', !R.has(R.repairCost(s))) + cost(R.repairCost(s)) : ''}${kind === 'home' && X.inside() === b ? btn('k-sleep', 'Спать до утра') : ''}${kind === 'clinic' && X.inside() === b ? btn('heal', 'Лечиться') : ''}${kind === 'hall' ? btn('k-hall', 'Открыть управление', 'pri') : ''}</div>`;
  const T = $('look').querySelector('.tags'); T.innerHTML = types(b).map(t => `<button data-a="k-sel:${t}" class="${t === sel ? 'on' : ''}">${t === 'shell' ? 'Здание' : D.FURN[t].n}<i>${t === 'shell' ? s.l : s.f?.[t] || 1}</i></button>`).join('') + '<svg></svg>'; tags = types(b).map((t, i) => ({ t, el: T.children[i], p: spot(b, t) })); place();
}
/** Выноски: тонкая вертикаль от предмета к подписи, подписи не налезают друг на друга */
function place() {
  const T = $('look').querySelector('.tags'); if (!cam.b || !tags.length) return; const row = [], P = tags.map(g => { const s = X.toScreen(g.p.x, g.p.y, g.p.z); return { g, x: s[0] / X.W.uiZoom.v, y: s[1] / X.W.uiZoom.v, w: g.el.offsetWidth + 10 }; }).sort((a, b) => a.x - b.x), top = 12, maxX = T.clientWidth; let line = '';
  for (const q of P) { let r = 0; while (row[r] !== undefined && row[r] > q.x - q.w / 2) r++; row[r] = q.x + q.w / 2; const y = top + r * 34, x = max(q.w / 2, min(maxX - q.w / 2, q.x)); q.g.el.style.transform = `translate(${x - q.w / 2 + 5}px,${y}px)`; line += `<path class="${q.g.t === sel ? 'on' : ''}" d="M${x} ${y + 28}L${q.x} ${y + 40}V${max(y + 44, q.y)}"/><circle class="${q.g.t === sel ? 'on' : ''}" cx="${q.x}" cy="${max(y + 44, q.y)}" r="3"/>`; }
  T.lastElementChild.innerHTML = line;
}
export function step(dt) {
  if (drop) { drop.t += dt; const k = min(1, drop.t / .6), q = 1 - (1 - k) ** 2; for (const [m, y] of drop.L) { m.position.y = y + (1 - q) * 2.2 + (k > .8 ? sin((k - .8) * 5 * PI) * -.06 : 0); m.updateMatrixWorld(true); } if (k >= 1) { for (const [m, y] of drop.L) { m.position.y = y; m.updateMatrixWorld(true); } drop = null; } }
  if (!cam.b) return; tick(); place(); if (pop) { pop.t += dt; const k = min(1, pop.t / .45), s = 1 + sin(k * PI) * .18 - (1 - k) * .5; for (const m of pop.m) m.scale.setScalar(s); cam.b.fur.updateMatrixWorld(true); if (k >= 1) pop = null; }
}
const go = d => { const L = R.mine(), i = L.findIndex(s => s[0] === cam.b.id); open(L[(i + d + L.length) % L.length][0]); };
export const acts = {
  'k-sel': t => { if ((t === 'shell') !== (sel === 'shell')) cam.b.setInside(t !== 'shell', true); sel = t; draw(); }, 'k-go': d => go(+d), 'k-x': close, 'k-hall': () => { close(); X.ui.open('hall'); }, 'k-sleep': () => { close(); X.sleep(); }, 'k-fix': () => { R.repair(cam.b.id); draw(); },
  'k-floor': () => { if (Cellar.addFloor(cam.b)) { burst(); rise(); draw(); } }, 'k-dig': () => { const b = cam.b; if (R.has(D.DIG)) { close(); Cellar.dig(b); } }, 'k-cel': () => { const b = cam.b; close(); Cellar.down(b); },
  'k-up': () => { if (Daily.start(cam.b.id)) { burst(); draw(); } }, 'k-hurry': () => { Daily.hurry(cam.b.id); draw(); },
  'k-fur': () => { if (!C.furUp(cam.b.id, sel)) return; const n = `f_${sel}`, b = cam.b; b.furnish(); pop = { t: 0, m: b.fur.children.filter(m => sel === 'cozy' ? m.name.startsWith('d_') && !m.name.startsWith('d_night') : m.name.startsWith(n) || sel === 'bed' && m.name.startsWith('d_night')) }; for (const m of pop.m) { const p = b.toWorld(m.position.x, m.position.z, {}); sparks(p.x, b.y + .8, p.z, 6); } draw(); },
};
const sparks = (x, y, z, n) => { for (let i = 0; i < n; i++) X.puff(x, y, z, { life: .7, size: .12, vy: 1.6, spread: 2.2, g: 2, col: [.45, .95, .9], a: .9 }); };
/** Новый уровень: верхние этажи и крыша опускаются на место */
function rise() { const b = cam.b, L = [b.roof, b.up3, b.up5, ...b.fls].filter(Boolean).map(m => [m, m.position.y]); drop = { t: 0, L }; }
let drop = null;
function burst() { const b = cam.b; X.snd('crash', .3); for (let i = 0; i < 40; i++) { const a = Math.random() * 6.3; X.puff(b.x + sin(a) * b.m.w / 2, b.y + .3, b.z + cos(a) * b.m.d / 2, { life: 1.4, size: .6, grow: 1.4, vy: 1, spread: 1.5, a: .3, col: [.6, .55, .48] }); } }
