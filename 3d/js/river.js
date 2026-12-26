// Река, мостки и столб клана: плотина с током, баржа-лавка раз в неделю, проход над толпой, квартал клана, износ дорог, повтор дня. Состояние S.d.riv
import * as W from './world.js';
import { LAKES } from './plan.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as ui from './ui.js';
import * as Clans from './clans.js';
import * as Estate from './estate.js';
import * as Season from './season.js';
import { part, mat } from './gfx.js';

const { hypot, sin, cos, min, max, round, floor, random, abs, atan2, PI } = Math, pick = L => L[random() * L.length | 0], dist = (a, b) => hypot(a.x - b.x, a.z - b.z);
let X, d = null, ship = null, tk = 0, film = null; export const init = ctx => { X = ctx; };
const say = (t, k) => ui.msg(t, k), day = () => R.S.day, st = () => R.S.stock, mood = n => { R.S.morale = max(0, min(100, R.S.morale + n)); };
export function enter() { d = R.S.d.riv = { road: 0, log: [], old: [], robbed: 0, wrote: 0, ...R.S.d.riv }; sink(); if (day() % 7 === 5) dock(); }

// ---------- баржа ----------
const sink = () => { ship?.m.removeFromParent(); ship = null; };
/** Место у берега: борт в воде, прилавок смотрит на сушу */
export function berth(k) {
  const Q = [...LAKES].sort((a, b) => hypot(a[0] - X.hero.x, a[1] - X.hero.z) - hypot(b[0] - X.hero.x, b[1] - X.hero.z)), q = Q[k ?? 0]; if (!q) return null;
  for (let i = 0; i < 24; i++) { const a = PI / 4 + i * .26 * (i % 2 ? 1 : -1), s = sin(a), c = cos(a); for (let r = 6; r < q[2] * 2; r += 1) { const x = q[0] + s * r, z = q[1] + c * r; if (W.lake(x, z)) continue; const sx = x + s * .8, sz = z + c * .8, bx = x - s * 3.4, bz = z - c * 3.4; if (![-4, 0, 4].every(t => W.lake(bx + c * t, bz - s * t)) || !W.isFree(sx, sz) || W.under(sz) || abs(sx) > W.HALF - 20 || abs(sz) > W.HALF - 20) break; return { x: bx, z: bz, a, sx, sz }; } } return null;
}
export function dock(k) { if (W.FAR || ship) return; const p = berth(k); if (!p) return; const m = part('barge', mat('lit')); m.position.set(p.x, W.WATER_Y + .1, p.z); m.rotation.y = p.a; m.traverse(o => { o.castShadow = true; }); X.scene.add(m); ship = { ...p, m }; }
const buy = (i, n, p) => [`${ui.name(i)}, ${n} шт. за ${p}`, () => { if (R.pay({ tokens: p })) R.give([[i, n]]); else say('Не хватает жетонов', 'bad'); trade(); }, ''];
function trade() {
  if (!ship) return; const far = LAKES.length > 1; ui.dialog('Лавка «На плаву»', `Капитанша Зинаида, попугай и весь товар, который не тонет. «Стоим до полуночи. Дальше течение, а оно не ждёт». С собой жетонов: ${R.avail('tokens')}.`, [buy('fuel', 5, 24), buy('medkit', 1, 18), buy('cell', 1, 16), buy('fish', 6, 9), [`Сдать рыбу: все ${R.count('fish')} по 3 жет.`, () => { const n = R.count('fish'); if (!n) return say('Рыбы нет. Попугай разочарован', 'bad'); R.take('fish', n); R.give([['tokens', n * 3]]); trade(); }, ''], ...(far ? [['Уплыть с ней до другого берега', sail, '']] : []), ['Ограбить', rob, 'bad'], ['Сойти на берег']]);
}
function sail() { const p = berth(1 + floor(random() * (LAKES.length - 1))); if (!p) return say('Мель. Поплывём в другой раз', 'bad'); R.time(3); R.S.h.st = 100; sink(); X.hop(p.sx, p.sz, 'Три часа по воде. Попугай знает шесть песен, и все про тёщу'); R.xp(25); }
function rob() { sink(); d.robbed = day(); for (const k in R.S.rel) R.S.rel[k] = max(-100, R.S.rel[k] - 5); mood(-4); if (random() < .5) { R.give([['fuel', 6], ['tokens', 45], ['medkit', 1]]); say('Забрал кассу. Попугай запомнил твоё имя и теперь кричит его по всей реке', 'bad'); } else { X.hurt(24); say('Под прилавком был обрез. Зинаида хорошо стреляет с качки', 'bad'); } }

// ---------- плотина ----------
/** Ток без топлива: плотина, ветряки, солнечные панели */
export const watts = () => R.S.put.reduce((a, p) => a + (D.WATT[p.id] && !p.off ? D.WATT[p.id] * Estate.mul(p) * (Season.winter() ? { wturb: 1.3, solar: .5 }[p.id] || 1 : 1) : 0), 0);
function gates(o) { const s = R.power(); ui.dialog('Плотина', `Колесо скрипит, турбина гудит. Держит нагрузок: ${round(watts())}, сейчас в посёлке ${s.load}. Топлива не просит.\n\nРыба выше по течению смотрит на бетон и не понимает.`, [['Наловить руками у шлюза', () => { if (o.p.fish === day()) return say('Сегодня рыба уже умнее', ''); o.p.fish = day(); R.give([['fish', 2 + floor(random() * 3)]]); }], [d.wrote ? 'Открыть шлюз для соседа' : 'Послушать воду', () => { if (d.wrote) { R.S.rel[d.wrote] = min(100, (R.S.rel[d.wrote] || 0) + 10); d.wrote = 0; say('Вода пошла вниз, рыба за ней, претензии тоже утихли', 'good'); } else { R.S.h.st = 100; say('Шумит. Впервые за день не думаешь ни о чём', 'good'); } }]]); }
function complain() { const id = pick(Object.keys(D.FACTIONS)); d.wrote = id; ui.dialog('Письмо с низовья', `${C.who(id).n} пишут: «Раньше у нас была река. Теперь у нас тропинка. Рыба ходит пешком. Просим объяснить». Приложена рыба. С ногами, нарисованными.`, [['Открывать шлюз по ночам', () => { R.S.rel[id] = min(100, (R.S.rel[id] || 0) + 8); d.wrote = 0; st().fuel = max(0, (st().fuel || 0) - 2); say('Сосед доволен. Генератор ночью доедает 2 топлива', 'good'); }], ['Отправить им тока (8 жет.)', () => { if (!R.haul({ tokens: 8 })) return say('Нечем платить монтёру', 'bad'); R.S.rel[id] = min(100, (R.S.rel[id] || 0) + 12); d.wrote = 0; say('Теперь у них свет и нет рыбы. Рассматривают отсутствие рыбы при лампе', 'good'); }], ['«Река тут начинается»', () => { R.S.rel[id] = max(-100, (R.S.rel[id] || 0) - 12); say('Обиделись. Рисуют злую рыбу', 'bad'); }]]); }

// ---------- квартал клана ----------
/** Сколько домов вокруг столба отдано клану */
export const quarter = k => !R.S ? 0 : R.S.put.filter(p => p.id === 'kinpole' && p.kin === k && (p.r || 0) === W.REG).reduce((a, p) => a + R.mine().filter(s => hypot(s[2] - p.x, s[3] - p.z) < 24).length, 0);
function kin(o) { const cur = o.p.kin, n = R.mine().filter(s => hypot(s[2] - o.x, s[3] - o.z) < 24).length; ui.dialog('Клановый столб', `Вокруг столба домов: ${n}. Кому отдать улицу? Каждый дом радует клан, остальные считают чужие окна.${cur ? `\n\nСейчас здесь ${D.KIN[cur].n.toLowerCase()}.` : ''}`, [...Object.entries(D.KIN).map(([k, q]) => [q.n, () => { if (cur === k) return; if (cur) Clans.please(cur, -14); o.p.kin = k; Clans.please(k, 8); mood(1); X.snd('good'); say(`Улица теперь их: ${q.n.toLowerCase()}. Уже спорят о цвете ставней`, 'good'); R.H.sync(); }, cur === k ? 'pri' : '']), ['Уйти']]); }

// ---------- повтор дня ----------
/** Каждые полчаса запоминает, кто где был. Вечером это можно прокрутить сверху */
function shot() { const h = X.hero, z = R.S.t; if (d.log.length && z < d.log.at(-1)[0]) { d.old = d.log; d.log = []; } if (d.log.length && z - d.log.at(-1)[0] < .5) return; const f = v => round(v * 2) / 2; d.log.push([round(z * 10) / 10, f(h.x), f(h.z), X.men.filter(m => m.folk && dist(m, h) < 120).slice(0, 12).flatMap(m => [round(m.x), round(m.z)]), X.foes.filter(e => e.seen > 0 && dist(e, h) < 60).length]); if (d.log.length > 60) d.log.shift(); }
export function replay() {
  const L = d.log.length > 5 ? d.log : d.old; if (L.length < 4) return say('Сегодня ещё нечего показывать', ''); stop(); const v = document.createElement('div'); v.style.cssText = 'position:fixed;inset:0;z-index:60;background:#12181df2;display:grid;place-items:center;touch-action:none'; const c = document.createElement('canvas'), s = min(innerWidth, innerHeight) - 16; c.width = c.height = 640; c.style.cssText = `width:${s}px;height:${s}px;border-radius:14px`; v.append(c); document.body.append(v); film = v; v.onclick = stop;
  const g = c.getContext('2d'), xs = L.map(q => q[1]), zs = L.map(q => q[2]), cx = (min(...xs) + max(...xs)) / 2, cz = (min(...zs) + max(...zs)) / 2, k = 560 / max(70, max(...xs) - min(...xs), max(...zs) - min(...zs)), P = (x, z) => [320 + (x - cx) * k, 320 + (z - cz) * k], t0 = performance.now(), T = min(14000, L.length * 420);
  const dot = (x, z, r, col) => { const p = P(x, z); g.fillStyle = col; g.beginPath(); g.arc(p[0], p[1], r, 0, 7); g.fill(); }; const go = now => {
    if (film !== v) return; const u = min(.999, (now - t0) / T) * (L.length - 1), i = floor(u), e = u - i, a = L[i], b = L[i + 1] || a, mix = (p, q) => p + (q - p) * e; g.fillStyle = '#1d262b'; g.fillRect(0, 0, 640, 640); g.save(); const o = P(-W.HALF, -W.HALF); g.globalAlpha = .75; g.drawImage(X.map(), o[0], o[1], W.SIZE * k, W.SIZE * k); g.restore();
    g.strokeStyle = '#ffc233'; g.lineWidth = 3; g.beginPath(); for (let j = 0; j <= i; j++) g.lineTo(...P(L[j][1], L[j][2])); g.lineTo(...P(mix(a[1], b[1]), mix(a[2], b[2]))); g.stroke(); for (let j = 0; j <= i; j++) if (L[j][4] > 0) dot(L[j][1], L[j][2], 5 + min(12, L[j][4] * 1.6), '#e0503c99');
    for (let j = 0; j < a[3].length; j += 2) dot(mix(a[3][j], b[3][j] ?? a[3][j]), mix(a[3][j + 1], b[3][j + 1] ?? a[3][j + 1]), 4, '#5fd3c6'); dot(mix(a[1], b[1]), mix(a[2], b[2]), 7, '#fff'); g.fillStyle = '#fff'; g.font = '600 26px Exo, sans-serif'; g.fillText(`${floor(a[0]) % 24}:${String(round(a[0] % 1 * 60)).padStart(2, '0')}`, 20, 38); g.font = '500 17px Exo, sans-serif'; g.fillStyle = '#c8d0d2'; g.fillText('Жёлтое: твой путь. Бирюза: жители. Красное: драки', 20, 622); requestAnimationFrame(go);
  }; requestAnimationFrame(go);
}
export const stop = () => { film?.remove(); film = null; };

// ---------- износ дорог ----------
export const bumps = () => !d ? 1 : 1 - d.road * .003;
function gravel() { const n = max(4, round(d.road / 5)); if (!R.haul({ stone: n })) return say(`Нужно камня: ${n}`, 'bad'); d.road = 0; mood(2); X.snd('good'); say('Ямы засыпали. Одну оставили: к ней привыкли', 'good'); ui.refresh(); }
export const card = btn => !d || d.road < 3 ? '' : `<div class="row np"><div><b>Износ дорог ${round(d.road)}%</b><p>Машины идут медленнее на ${round(d.road * .3)}%, караваны везут меньше. Разбивают колёса, особенно твои</p></div>${btn('rv-fix', `Подсыпать: ${max(4, round(d.road / 5))} камня`, 'pri')}</div>`;
export const acts = { 'rv-fix': gravel, 'rv-day': () => { ui.close(); replay(); } };

const USE = { dam: ['Плотина', gates], kinpole: ['Чья это улица', kin] };
export function near(c, f) { if (!d || X.hero.car || X.hero.ride) return; if (ship) { const q = hypot(ship.sx - f.x, ship.sz - f.z); if (q < 3.6) c(q - 2.5, { t: 'Лавка на барже', x: ship.x, z: ship.z, do: trade }); } for (const o of X.placed) { const u = USE[o.p.id]; if (!u || abs(o.x - f.x) > 8 || dist(o, f) > o.half + 1.5) continue; c(dist(o, f) - o.half - 1, { t: u[0], x: o.x, z: o.z, do: () => u[1](o) }); } }
export const marks = () => ship ? [{ x: ship.sx, z: ship.sz, c: '#5fd3c6' }] : [];
let wave = 0, prev = null; export function step(dt) { if (!d) return; if (ship) { wave += dt; ship.m.position.y = W.WATER_Y + .1 + sin(wave * 1.1) * .05; ship.m.rotation.z = sin(wave * .8) * .012; } const h = X.hero; if (h.car && prev) { const m = dist(h, prev); if (m < 4 && W.pace(h.x, h.z) > 1) d.road = min(100, d.road + m * .0011); } prev = h.car ? { x: h.x, z: h.z } : null; if ((tk -= dt) < 0) { tk = 2; shot(); } }
export function dawn() { if (!d) return; sink(); d.road = min(100, d.road + R.S.routes.length * .5); if (day() % 7 === 5 && day() - d.robbed > 14) { dock(); if (ship) X.after(14, () => ship && say('По реке пришла баржа-лавка. Отметка на карте, стоит до полуночи', 'good')); } if (R.num('dam') && R.S.d.town && !d.wrote && random() < .16) X.after(22, complain); }
export const lights = L => { if (ship) L.push({ x: ship.x, y: W.WATER_Y + 2.2, z: ship.z, power: 26, range: 11, prio: 40 }); };
export const state = () => ({ d, ship, film });
