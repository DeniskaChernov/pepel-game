// Память мест: там, где погиб житель, остаётся могила с его вещами. Помянуть — забрать вещь в «Книгу памяти». Состояние в S.d.mem
import * as D from './data.js';
import * as R from './game.js';
import * as W from './world.js';
import * as ui from './ui.js';
import { part, mat } from './gfx.js';

let X; const objs = new Map(), { hypot, min, max, random, sin, cos } = Math;
export function init(ctx) { X = ctx; }
export function enter() { for (const m of objs.values()) m.removeFromParent(); objs.clear(); sync(); }
function sync() { for (const q of R.S.d.mem) if (R.here(q) && !objs.has(q)) { const m = part('grave', mat('prop')); m.position.set(q.x, W.heightAt(q.x, q.z), q.z); m.rotation.y = q.x; X.scene.add(m); objs.set(q, m); } for (const [q, m] of objs) if (!R.S.d.mem.includes(q)) { m.removeFromParent(); objs.delete(q); } }
/** Житель погиб. Без координат (вылазка) место находится на обочине в дальней стороне */
export function lost(f, how, x, z) {
  const d = R.S.d; if (x === undefined) { const h = X.hero; for (let i = 0; i < 60; i++) { const a = random() * 6.28, r = 90 + random() * 90; x = h.x + sin(a) * r; z = h.z + cos(a) * r; if (Math.abs(x) < W.HALF - 20 && Math.abs(z) < W.HALF - 20 && W.isFree(x, z, .8) && !W.buildingAt(x, z, 2) && W.heightAt(x, z) > W.WATER_Y + .5) break; x = undefined; } if (x === undefined) return; }
  d.mem.unshift({ n: f.n, pro: f.pro, how, day: R.S.day, lived: max(0, R.S.day - (f.day || 1)), x, z, r: W.REG }); d.mem.length = min(d.mem.length, 14); sync();
}
export const kept = () => R.S.d.mem.filter(q => q.got).length;
export function near(cand, f) { for (const q of R.S.d.mem) if (R.here(q) && !q.got && hypot(q.x - f.x, q.z - f.z) < 2.2) cand(.3, { t: 'Помянуть', x: q.x, z: q.z, do: () => { X.busy(1.2, 'Gather', q.x, q.z); X.after(1.1, () => { if (q.got) return; q.got = 1; R.S.morale = min(100, R.S.morale + 5); R.S.d.know += 3; R.xp(20); ui.dialog(q.n, `${q.how}. В посёлке прожито дней: ${q.lived}.\n\nСреди вещей ${thing(q)}. Ты забираешь это для «Книги памяти».`, [['Мы помним']]); }); } }); }
const thing = q => (D.KEEPSAKE[q.pro] || D.KEEPSAKE.wood);
export const marks = () => R.S.d.mem.filter(q => R.here(q) && !q.got).map(q => ({ x: q.x, z: q.z, c: '#cfe3e6' }));
export const book = esc => { const L = R.S.d.mem; return L.length ? `<h3 class="t">Книга памяти</h3><p class="note">Каждая сохранённая вещь даёт полбалла знаний в день. Где искать остальные, отмечено на карте.</p><div class="list">${L.map(q => `<div class="row np"><div><b>${esc(q.n)}, ${(D.PROS[q.pro]?.[0] || 'житель').toLowerCase()}</b><p>День ${q.day}. ${q.how}</p><p>${q.got ? 'Сохранено: ' + thing(q) : 'Вещи ещё там, где всё случилось'}</p></div></div>`).join('')}</div>` : ''; };
