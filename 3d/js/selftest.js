// Автопроверка: открыть /3d/?test. Проходит основные механики на временном состоянии, сохранение игрока не трогает.
import * as D from './data.js';
export function run(P) {
  const keep = localStorage.getItem(D.SAVE), R = P.R, bad = [], ok = (n, v) => v || bad.push(n), dlg = document.getElementById('dlg'), click = (i = 0) => { let k = 0; while (!dlg.hidden && k++ < 9) dlg.querySelectorAll('[data-a]')[i]?.click() ?? 0; }, tp = (x, z) => { P.hero.x = x; P.hero.z = z; P.step(8); }, calm = () => P.foes.forEach(e => e.x = 999);
  P.G.begin({ name: 'Тест', model: 'hero_m', origin: 'hunter', look: { hair: 'hair_short', hairColor: '#5a3a24', jacket: '#4a6a94', pants: '#5a5a60', skin: '#ffffff' } }); const S = P.S, d = S.d; d.ash.at = 1e6; S.t = 10;
  for (const k of ['wood', 'scrap', 'stone', 'cloth', 'parts', 'fuel', 'flask', 'sample', 'filter']) R.add(k, 99);
  const w = R.count('wood'); R.craft(D.RECIPES.find(r => r.id === 'axe'), {}); ok('крафт тратит материалы', R.count('axe') === 1 && R.count('wood') < w);
  S.h.hp = 40; R.add('can', 3); R.use('can'); P.step(90); ok('еда лечит', S.h.hp > 41);
  tp(-123.6, -119.5); calm(); P.G.claim('hut'); ok('здание занято', S.b.hut.o === 'me'); R.repair('hut'); ok('ремонт', S.b.hut.c === 100); R.upgrade('hut'); ok('улучшение', S.b.hut.l === 2); ok('граница', P.W.zones.value[0].w === 0 && P.W.zoneN.value > 0);
  const f = P.spawn(P.hero.x + 1, P.hero.z, 'zombie_m'); f.hp = 1; P.hero.busy = P.hero.cd = 0; S.wpn = 'axe'; P.G.hold(); P.attack(); P.step(40); ok('удар убивает', S.kills >= 1);
  const n = d.nodes[0]; tp(n.x + 5, n.z + 5); for (let i = 0; i < 16 && d.nodes.includes(n); i++) { S.h.hp = 100; P.deep.ignite(n.x, n.z); P.step(60); } ok('узел выжигается', d.burnt === 1 && !d.nodes.includes(n));
  d.inf = 0; d.ash = { at: S.day * 24 + S.t - .1, len: 5, w: 1 }; tp(64, 14); click(); calm(); P.step(60); ok('пепел заражает', d.inf > 1); const dirty = d.inf; R.add('mask', 1); P.step(60); ok('маска защищает', d.inf - dirty < .5); d.ash.at = 1e6; d.now = 0; d.inf = 0;
  d.rail = [1, 1, 1, 1]; P.deep.fixLoco(); P.deep.go(2); for (let i = 0; i < 900 && P.hero.ride; i++) { S.h.hp = 100; P.step(1); } ok('поезд доезжает', Math.abs(d.train.x - 114) < 1);
  R.join(R.newcomers(2)); const nm = S.folk[0].n; P.deep.infect(100); P.step(60); click(); click(); ok('наследник', S.name === nm && d.ghost?.n === 'Тест'); ok('вещи у прежнего героя', d.ghost?.inv.length > 3);
  d.res = 5; P.deep.finish('cure'); click(); ok('развязка', d.end === 'cure' && !d.nodes.length);
  R.save(); ok('сохранение читается', R.peek()?.d.end === 'cure'); keep ? localStorage.setItem(D.SAVE, keep) : localStorage.removeItem(D.SAVE); Storage.prototype.setItem = () => {};   // дальше тестовый мир не должен перезаписать сохранение игрока
  window.TEST = bad; ok('числа целы', ![S.h.hp, S.morale, S.xp].some(isNaN)); console.log(bad.length ? 'ОШИБКИ: ' + bad.join('; ') : 'Проверка пройдена');
}
