// Помощники для ручной проверки из консоли: await import('./js/dev.js')
const P = window.__p3d, D = P.D; window.P2 = P;
window.go = (x, z, h, t) => { P.hero.x = x; P.hero.z = z; P.view.want = P.view.h = h; P.S.t = t ?? 13; P.S.h.hp = 100; P.foes.forEach(e => e.x = 9999); P.S.d.ash.at = 1e6; P.W.stream(x, z, 120, 1); P.step(12); const r = P.info(); return r.calls + ' ' + r.triangles; };
window.drag = (id, pts) => { const c = document.getElementById('gl'), ev = (t, p) => c.dispatchEvent(new PointerEvent(t, { pointerId: 5, pointerType: 'touch', clientX: p[0], clientY: p[1], bubbles: true })); ev('pointerdown', pts[0]); for (const p of pts.slice(1)) { ev('pointermove', p); P.step(2); } ev('pointerup', pts.at(-1)); };
window.mk = (id, x, z, a) => { const n = ['my' + id, id, x, z, a, 'me']; P.S.built.push(n); P.S.b[n[0]] = { o: 'me', l: 1, c: 90, k: [] }; P.Pl.addHouse(n); };
/** Новая игра с богатой деревней */
window.rich = () => { P.G.begin({ name: 'Тест', model: 'hero_m', origin: 'hunter', look: { hair: 'hair_short', hairColor: '#5a3a24', jacket: '#4a6a94', pants: '#5a5a60', skin: '#ffffff' } }); let k = 0; const d = document.getElementById('dlg'); while (!d.hidden && k++ < 9) d.querySelector('[data-a]')?.click(); for (const k in D.ITEMS) P.S.stock[k] = 300; for (const k of ['wood', 'stone', 'scrap', 'planks', 'brick', 'metal', 'parts', 'cloth', 'fuel']) P.R.add(k, 60); go(-176, -150, 15); P.G.claim('hut'); mk('hall', -150, -60, 45); mk('barracks', -172, -44, 0); for (const t in D.TECH) P.S.d.tech.push(t); P.R.join(P.R.newcomers(5)); P.sync(); };
/** Чистая площадка для боя: x, z; оружие; день */
window.arena = (x, z, w = 'machete', day = 9, h = 13, t = 11) => { P.S.d.evn = 1e9; P.S.raid = day + 9; P.S.day = day; go(x, z, h, t); P.R.add(w); P.S.wpn = w; P.G.hold(); P.hero.cd = P.hero.busy = 0; for (const e of [...P.foes]) { e.A.dispose(); } P.foes.length = 0; P.step(2); };
/** Поставить машину рядом: тип, доработки */
window.ride = (t, up = {}, col = '') => { const h = P.hero, s = { t, x: h.x, z: h.z + 4, a: 2.4, hp: 100, fuel: 30, col, up }; P.S.cars.push(s); P.Car.refit(s); h.x = s.x; h.z = s.z; P.Car.step(0); P.Car.sit(); return s; };
