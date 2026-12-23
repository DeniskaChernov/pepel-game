// Кадры для картинок к запискам и концовкам. Снимают из консоли: await import('./js/pics.js'), затем pic('hut')
const Z = (m, x, z, a) => [m, x, z, a, 'ZWalk', .5], H = (m, x, z, a, mv = 'Idle') => [m, x, z, a, mv];
export const PICS = {
  hut: { a: [-120, -116, 17, 75, 12, 1.8], hour: 18.6 }, gas: { a: [-66, 8, 22, -35, 11, 2], hour: 19.6, cast: [Z('zombie_m', -64, 14, .3), Z('zombie_f', -75, 12, .2)] },
  medpoint: { a: [-52, 136, 24, 30, 13, 2], hour: 6.8, ash: .2 }, hospital: { a: [120, 10, 17, -18, 8, 2], hour: 23, cast: [Z('zombie_f', 121, 9.5, .1)] }, police: { a: [146, 28, 20, 200, 10, 2.2], hour: 20.4, ash: .4 },
  lab: { a: [204, -196, 22, 300, 9, 3], hour: 21, ash: .5, fx: [['fire', 198, -194], ['smoke', 200, -200, 3]] }, road: { a: [20, 20, 26, 85, 10, 1.6], hour: 18.8, ash: .2 },
  cure: { a: [104, 22, 60, 215, 14, 6], hour: 7.4, cast: [] }, burn: { a: [-150, 92, 22, 40, 11, 2.4], hour: 19.8, ash: .7, fx: [[-146, 98, 0], [-142, 97, 0], [-150, 99, 0], [-143, 92, 1], [-145, 88, 2.5], [-148, 94, 4], [-152, 97, 3], [-145, 95, 5]].flatMap(([x, z, y]) => [['fire', x, z, y], ['fire', x + .6, z + .4, y + .4], ['smoke', x, z, y + 2]]) },
  sym: { a: [0, 0, 13, 45, 8, 1.4], node: 1, hour: 21.4, cast: [] },
};
window.pic = k => { const P = window.__p3d, s = { t: 8, ...PICS[k] }; if (s.node) { const n = P.S.d.nodes[0]; s.at = () => [n.x, n.z]; s.cast = [H('hero_m', n.x + 1.5, n.z + 3.5, 3.6), Z('zombie_m', n.x - 3, n.z + 1, .8), Z('zombie_f', n.x + 4.5, n.z - 1, -.6)]; } return window.shot([s], 0, .4, 1); };
