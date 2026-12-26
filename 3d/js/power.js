// Электричество: генератор тянет провода к домам поблизости. Нет топлива или домов слишком много — темно
import * as THREE from 'three';
import { KIT } from './gfx.js';
import * as W from './world.js';
import * as C from './city.js';
import * as D from './data.js';
import * as R from './game.js';
import * as ui from './ui.js';

export const REACH = 45;
const { hypot, sin, cos, max, floor } = Math, WIRED = /^(turret|lamp|tower|booth|market)$/; let X, net = null, state = null; export function init(ctx) { X = ctx; }
const gens = () => X.placed.filter(o => (o.p.id === 'generator' || D.WATT[o.p.id]) && !o.p.off);
/** Доходит ли ток до точки */
export const at = (x, z) => { state ||= R.power(); return state.on && (state.grid || gens().some(g => hypot(g.x - x, g.z - z) < REACH)); };
/** После любой перемены: свет в домах, фонари и провода */
export function sync() {
  state = R.power(); for (const b of W.buildings) { const on = b.owner !== 'me' || at(b.x, b.z); if (b.pw !== on) { b.pw = on; b._li = null; } } const pts = [], G = state.on ? gens() : [];
  const line = (a, b) => { const n = 10, L = hypot(a[0] - b[0], a[2] - b[2]), sag = L * .06; let p = a; for (let i = 1; i <= n; i++) { const t = i / n, q = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - sag * 4 * t * (1 - t), a[2] + (b[2] - a[2]) * t]; pts.push(...p, ...q); p = q; } };
  const near = (x, z) => G.map(g => [hypot(g.x - x, g.z - z), g]).filter(q => q[0] < REACH).sort((a, b) => a[0] - b[0])[0]?.[1];
  for (const b of W.buildings) if (b.owner === 'me') { const g = near(b.x, b.z); if (!g) continue; const l = b.toLocal(g.x, g.z, {}), e = b.toWorld(Math.sign(l.x) * (b.m.w / 2 - .2), Math.sign(l.z) * (b.m.d / 2 - .2), {}); line([g.x, g.y + 1.4, g.z], [e.x, b.y + b.m.h + b.extra * b.sh - .1, e.z]); }
  for (const o of X.placed) if (WIRED.test(o.p.id)) { const g = near(o.x, o.z), on = !!g || state.grid; if (o.pw !== on) { o.pw = on; X.relight(o, on); } if (g) line([g.x, g.y + 1.4, g.z], [o.x, o.y + max(.9, (KIT[o.p.id].sz?.[1] || 1) * .9), o.z]); }
  if (net) { X.scene.remove(net); net.geometry.dispose(); net = null; } if (pts.length) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3)); X.scene.add(net = new THREE.LineSegments(g, X.wire ||= new THREE.LineBasicMaterial({ color: '#15181a' }))); }
}
/** Пульт генератора */
export function panel(o) {
  const s = R.power(), have = R.count('fuel'), st = floor(R.S.stock.fuel || 0), sw = () => { o.p.off = o.p.off ? 0 : 1; X.sync(); X.snd('ui'); };
  ui.dialog('Генератор', `${o.p.off ? 'Заглушен.' : s.on ? 'Гудит, свет есть.' : s.why + '.'} На складе топлива: ${st}, хватит на ${s.burn ? floor(st / s.burn) : '—'} дн.\nНагрузка: ${s.load} из ${s.grid ? 'сколько угодно' : s.cap}. Провода тянутся на ${REACH} м.`, [...(have ? [[`Залить всё топливо (${have})`, () => { R.take('fuel', have); R.S.stock.fuel = (R.S.stock.fuel || 0) + have; X.sync(); ui.msg('Топливо в баке', 'good'); R.check(); }]] : []), [o.p.off ? 'Завести' : 'Заглушить', sw], ['Готово']]);
}
