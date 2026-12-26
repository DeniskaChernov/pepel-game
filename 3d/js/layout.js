// Планировка: чего не хватает каждому дому (дорога, вода, свет, охрана, врач, торговля, зелень) и что с этим делать
import * as THREE from 'three';
import * as W from './world.js';
import * as D from './data.js';
import * as R from './game.js';
import * as C from './city.js';
import * as Power from './power.js';
import { KIT } from './gfx.js';
import { placed, PAVED } from './place.js';

import * as Life from './life.js';
import * as Drama from './drama.js';

const { hypot, sin, cos, max, min, PI } = Math;
/** r — радиус обслуживания, ids и kinds — что его даёт, fix — что поставить, step — с какой ступени посёлка спрашивают */
export const RULE = {
  road: { n: 'Дорога', no: 'без дороги', r: 9, fix: 'path', t: 'Телега не проедет: проложи дорожку к дому' }, water: { n: 'Вода', no: 'без воды', r: 45, ids: ['well', 'fountain'], fix: 'well', t: 'Колодец ближе 45 м' }, light: { n: 'Свет', no: 'без света', r: Power.REACH, fix: 'generator', t: 'Генератор ближе 45 м и топливо на складе' }, guard: { n: 'Охрана', no: 'без охраны', r: 60, ids: ['tower', 'turret'], kinds: ['police', 'barracks'], fix: 'tower', t: 'Вышка ближе 60 м' },
  green: { n: 'Зелень', no: 'без зелени', r: 30, ids: ['flowers', 'bench', 'statue', 'fountain'], fix: 'flowers', step: 2, t: 'Клумба или скамейка ближе 30 м' }, med: { n: 'Врач', no: 'без врача', r: 110, ids: ['medtent'], kinds: ['clinic'], fix: 'medtent', step: 2, t: 'Медпалатка или больница ближе 110 м' }, shop: { n: 'Торговля', no: 'без торговли', r: 80, ids: ['stall', 'market'], kinds: ['shop', 'bar'], fix: 'stall', step: 2, t: 'Прилавок ближе 80 м' }, fire: { n: 'Пожарные', no: 'без пожарного поста', r: 45, ids: ['firepost'], fix: 'firepost', step: 2, t: 'Пожарный пост ближе 45 м' }, quiet: { n: 'Тишина', no: 'шумно', r: 24, fix: '', t: 'Цех слишком близко: перенеси его за 24 м от жилья' }
};
const HOME = ['road', 'water', 'light', 'guard', 'green', 'med', 'shop', 'fire', 'quiet'], WORK = ['road', 'light', 'guard', 'fire'], LOUD = /factory|garage|sawmill|kiln|smelter|mill$|joinery|cartr|pigsty/, mine = () => W.buildings.filter(b => b.owner === 'me');
const near = (x, z, r, q) => placed.some(o => q.ids?.includes(o.p.id) && hypot(o.x - x, o.z - z) < r) || mine().some(b => q.kinds?.includes(R.kind(b.type)) && hypot(b.x - x, b.z - z) < r);
/** Что есть у места: [[правило, есть ли]] */
export function check(x, z, type, half = 5) {
  const home = R.kind(type) === 'home', st = C.rank().i; return (home ? HOME : WORK).filter(k => (RULE[k].step || 1) <= max(1, st)).map(k => { const q = RULE[k]; let ok; if (k === 'road') { ok = placed.some(o => PAVED[o.p.id] && hypot(o.x - x, o.z - z) < half + q.r); for (let i = 0; i < 16 && !ok; i++) for (const d of [2, 5, 8]) if (W.ground(x + sin(i * PI / 8) * (half + d), z + cos(i * PI / 8) * (half + d)).road > .3) { ok = true; break; } } else if (k === 'light') ok = Power.at(x, z); else if (k === 'quiet') ok = !placed.some(o => LOUD.test(o.p.id) && hypot(o.x - x, o.z - z) < q.r) && !mine().some(b => LOUD.test(R.kind(b.type)) && hypot(b.x - x, b.z - z) < q.r + 6); else ok = near(x, z, q.r, q) || k === 'water' && W.piped.some(p => hypot(p.x - x, p.z - z) < half + 6); return [k, ok]; });
}
let rows = []; const at = b => check(b.x, b.z, b.type, b.R * .6);
/** Пересчёт после любой перемены: доля удобств по всем зданиям и список нехваток */
export function sync() { if (!R.S.d.town || R.baseReg() !== W.REG) return; rows = mine().map(b => ({ b, L: at(b) })); let n = 0, ok = 0; for (const r of rows) for (const q of r.L) { n++; ok += q[1]; } R.S.d.plan = n ? ok / n : .5; }
/** Нехватки: [правило, здания], самые частые первыми */
export const lacks = () => Object.keys(RULE).map(k => [k, rows.filter(r => r.L.some(q => q[0] === k && !q[1])).map(r => r.b)]).filter(q => q[1].length).sort((a, b) => b[1].length - a[1].length);
/** Где поставить id, чтобы помочь дому, которому этого не хватает */
export const where = id => { const q = lacks().find(([k]) => RULE[k].fix === id); return q && q[1][0]; };
export const chips = (x, z, type, half) => `<span class="chips">${check(x, z, type, half).map(([k, ok]) => `<i class="${ok ? 'ok' : ''}" title="${RULE[k].t}">${RULE[k].n}</i>`).join('')}</span>`;
export const chipsOf = b => chips(b.x, b.z, b.type, b.R * .6);
/** Радиус обслуживания постройки и сколько домов она закроет */
export const reach = id => id === 'generator' || D.WATT[id] ? RULE.light.r : Object.values(RULE).find(q => q.ids?.includes(id) || q.kinds?.includes(R.kind(id)))?.r || 0;
export const serves = (x, z, r) => mine().filter(b => hypot(b.x - x, b.z - z) < r).length;
let line = null; export function ring(scene, x, z, r) {
  if (!r) { if (line) line.visible = false; return; } if (!line) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(new Float32Array(97 * 3), 3)); line = new THREE.Line(g, new THREE.LineBasicMaterial({ color: '#7fe0b0', transparent: true, opacity: .8, depthTest: false })); line.frustumCulled = false; line.renderOrder = 9; scene.add(line); }
  const p = line.geometry.attributes.position; for (let i = 0; i <= 96; i++) { const a = i / 48 * PI, X = x + sin(a) * r, Z = z + cos(a) * r; p.setXYZ(i, X, W.heightAt(X, Z) + .25, Z); } p.needsUpdate = true; line.visible = true;
}
/** Что сделать сейчас: до пяти дел с причиной и кнопкой [текст, причина, действие, подпись кнопки] */
export function advice() {
  const S = R.S, T = R.town(), L = [], nm = id => (D.BUILD[id]?.n || KIT[id]?.name || D.HOUSES[id]?.n || id), add = (...q) => L.some(o => o[2] === q[2]) || L.push(q); const w = C.wants(), WHY = { well: `Воды ${Math.round(T.day.water || 0)} в день, а пьют ${Math.round(T.drink)}`, farm: 'Еды в день меньше, чем едят', tent: 'Людям негде спать', tower: `Оборона ${T.def}, этого мало`, storage: 'Склад забит', clinic: 'Больных некому лечить', generator: 'Генератор не тянет все дома' };
  if (!T.net.on && !T.net.grid) add(T.net.why.includes('топлива') ? 'Привезти топливо' : 'Поставить генератор', T.net.why, T.net.why.includes('топлива') ? 'open:town:Склад' : 'build:generator', T.net.why.includes('топлива') ? 'Склад' : 'Ставить');
  if (w && !C.locked(w)) add(nm(w), WHY[w] || (D.HOUSES[w] ? 'Людям негде жить' : 'Посёлок до этого дорос'), 'build:' + w, 'Ставить');
  if (T.jobs.free) add(`Без дела: ${T.jobs.free}`, 'Раздать работу по нуждам посёлка', 'jobs', 'Раздать');
  for (const [k, B] of lacks()) if (RULE[k].fix && !C.locked(RULE[k].fix)) add(nm(RULE[k].fix), `${B.length} ${B.length === 1 ? 'здание' : B.length < 5 ? 'здания' : 'зданий'} ${RULE[k].no}: ${B.slice(0, 2).map(b => b.name).join(', ')}`, 'build:' + RULE[k].fix, 'Ставить');
  for (const w of [Life.wish(), Drama.advice()]) if (w) L.splice(min(2, L.length), 0, w); const worn = R.mine().filter(s => S.b[s[0]].c < 60); if (worn.length) add(`Ветхих зданий: ${worn.length}`, 'Ниже 30% здание почти не работает', 'fixall', 'Чинить'); return L.slice(0, 5);
}
