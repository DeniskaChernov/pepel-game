// Сохранения: запись, три копии по кругу, спасение испорченного и перенос кодом. Копия и код одинаковы: gzip в base64, контрольная сумма (CRC-32) уже внутри gzip.
import * as D from './data.js';
import * as R from './game.js';
import * as ui from './ui.js';

const BAD = 'pepel3d-bad', KEY = i => 'pepel3d-b' + i, HEAD = 'MG1.', GAP = 24e4, MAXC = 2e6, MAXJ = 5e6, $ = i => document.getElementById(i), own = Object.hasOwn, num = v => typeof v === 'number';
/** on — снимать копии (в самопроверке нельзя: затрёт копии игрока), stop — игру подменили, ждём перезапуска и больше не пишем, go — перезапуск */
export const cfg = { on: typeof location === 'undefined' || !/[?&]test/.test(location.search), stop: 0, last: 0, go: () => location.reload() };
const set = (k, s) => { try { localStorage.setItem(k, s); return true; } catch { return false; } };

// ---------- запись ----------
/** Копии, свежие впереди. Нечитаемая идёт последней: её место займут первым */
export const list = () => [1, 2, 3].flatMap(i => { const s = localStorage.getItem(KEY(i)); if (!s) return []; let q; try { q = JSON.parse(s); } catch { } return [{ i, at: +q?.at || 0, day: +q?.day || 0, lvl: +q?.lvl || 0, name: String(q?.name ?? ''), z: q?.z }]; }).sort((a, b) => b.at - a.at);
/** Место кончилось: старые копии уходят первыми. Неудачная запись прежнее сохранение не трогает */
const put = s => set(D.SAVE, s) || list().reverse().some(q => { localStorage.removeItem(KEY(q.i)); return set(D.SAVE, s); });
export function write(s, force) { if (cfg.stop) return true; if (!put(s)) return false; snap(s, force); return true; }
/** Снять копию. force — главарь и новый день: снимается всегда, но если свежей нет и минуты, встаёт на её место, иначе сон подряд вытеснит всю историю */
export async function snap(s, force) {
  const t = Date.now(); if (!cfg.on) return false; cfg.last ||= list()[0]?.at || 0; if (!force && Math.abs(t - cfg.last) < GAP) return false; cfg.last = t;
  try { const q = JSON.parse(s), z = await pack(s), L = list(), i = [1, 2, 3].find(i => !L.some(c => c.i === i)) ?? (force && Math.abs(t - L[0].at) < 6e4 ? L[0] : L.at(-1)).i; return set(KEY(i), JSON.stringify({ at: t, day: q.day, lvl: q.lvl, name: q.name, z })); } catch (e) { console.warn(e); return false; }
}

// ---------- код ----------
const no = t => { throw Object.assign(Error(t), { ru: 1 }); };
export async function pack(s) { const u = new Uint8Array(await new Response(new Blob([s]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer()); let b = ''; for (let i = 0; i < u.length; i += 8192) b += String.fromCharCode(...u.subarray(i, i + 8192)); return HEAD + btoa(b); }
/** far — код пришёл извне: ему не верим, проверяем состав и обезвреживаем строки */
export async function unpack(c, far) {
  c = String(c).replace(/\s+/g, ''); if (!c) no('Пусто. Код начинается с букв MG.'); if (!/^MG\d+\./.test(c)) no('Это не код игры. Он начинается с букв MG.'); if (!c.startsWith(HEAD)) no('Код из другой версии игры. Обнови обе и повтори.'); if (c.length > MAXC) no('Код слишком длинный. Столько не живут.');
  let s = '', q; try { const u = Uint8Array.from(atob(c.slice(HEAD.length)), x => x.charCodeAt(0)), r = new Blob([u]).stream().pipeThrough(new DecompressionStream('gzip')).pipeThrough(new TextDecoderStream()).getReader(); for (;;) { const { done, value } = await r.read(); if (done) break; if ((s += value).length > MAXJ) { r.cancel(); no('Код раздулся сверх меры. Не берём.'); } } q = JSON.parse(s, far ? clean : undefined); } catch (e) { if (e.ru) throw e; no('Код битый: сумма не сошлась. Скопируй его целиком, до последней буквы.'); }
  if (q?.v !== 1) no('Код из другой версии игры. Обнови обе и повтори.'); if (far) { const e = wrong(q); if (e) no(`Внутри кода ерунда (${e}). Обнови игру на обоих телефонах и повтори.`); } return q;
}
/** Имена и записки местами вставляются в разметку как есть, поэтому чужие скобки и кавычки меняем на безобидные */
const SAFE = { '<': '‹', '>': '›', '"': '”', '`': '’' };
function clean(k, v) { if (k === '__proto__' || /[<>"`]/.test(k)) no('В коде посторонние вещи. Не берём.'); if (num(v) && !isFinite(v)) no('В коде числа не от мира сего. Не берём.'); return typeof v === 'string' ? v.replace(/[<>"`]/g, x => SAFE[x]) : v; }
const NEED = { name: '', look: {}, model: '', h: {}, sk: {}, inv: [], day: 1, lvl: 1, b: {}, built: [], put: [], gone: {}, rel: {}, folk: [], stock: {}, cars: [], notes: [], seen: [], d: {} }, MAY = { origin: '', trait: '', wpn: '', reg: 0, regs: {}, abroad: [], xp: 0, pts: 0, hot: [], t: 0, q: 0, got: {}, kills: 0, routes: [], morale: 0, px: {}, raid: 0 };
const kind = v => v === null ? 'null' : Array.isArray(v) ? 'array' : typeof v;
/** Что не так с чужим состоянием: имя поля или пустая строка */
export function wrong(s) {
  for (const k in NEED) if (kind(s[k]) !== kind(NEED[k])) return k; for (const k in MAY) if (s[k] != null && kind(s[k]) !== kind(MAY[k])) return k; const F = R.deepState(), all = (L, f) => L.every(q => q && f(q)), g = s.reg ?? 0;
  for (const k in F) if (s.d[k] != null && F[k] !== null && typeof F[k] === 'object' && kind(s.d[k]) !== kind(F[k])) return 'd.' + k;
  return !(Number.isInteger(s.day) && s.day > 0 && s.day < 1e5) ? 'day' : !(s.lvl > 0 && s.lvl < 1e4) ? 'lvl' : !(Number.isInteger(g) && (g >= 0 && g < 8 || g >= 100 && g < 500)) ? 'reg' : !['x', 'z', 'hp'].every(k => num(s.h[k])) ? 'h' : !Object.values(s.sk).every(num) ? 'sk' : !Object.values(s.b).every(q => kind(q) === 'object') ? 'b'
    : !all(s.inv, q => own(D.ITEMS, q.id) && num(q.n) && (q.m == null || Array.isArray(q.m))) ? 'inv' : !(s.hot || []).every(k => own(D.ITEMS, k)) ? 'hot' : s.wpn != null && !own(D.WEAPONS, s.wpn) ? 'wpn' : !all(s.put, q => typeof q.id === 'string' && num(q.x) && num(q.z)) ? 'put' : !all(s.built, Array.isArray) ? 'built' : !all(s.folk, q => typeof q.n === 'string') ? 'folk' : !all(s.cars, q => own(D.CARS, q.t)) ? 'cars' : '';
}

// ---------- подмена и спасение ----------
/** Битую строку убираем с дороги, но не выбрасываем. Первую находку вторая не затирает */
export function aside() { const s = localStorage.getItem(D.SAVE), was = localStorage.getItem(BAD); if (s === null) return; localStorage.removeItem(D.SAVE); if (s !== was && !set(was === null ? BAD : BAD + 2, s)) set(D.SAVE, s); }
export async function swap(q) {
  if (R.S) { cfg.last = Date.now(); R.save(); } const old = localStorage.getItem(D.SAVE); if (old !== null) { if (!R.peek()) aside(); else if (!await snap(old, 1)) return ui.dialog('Некуда отложить', 'Память телефона забита, нынешнюю игру в копию не спрятать. Освободи место и повтори. Ничего не тронуто.'); }
  if (!put(JSON.stringify(q))) return ui.dialog('Не влезло', 'Память телефона забита. Освободи место и повтори. Нынешняя игра цела.'); cfg.stop = 1; sessionStorage.setItem('pepel-go', '{}'); cfg.go();
}
const when = t => new Date(t).toLocaleString('ru', { day: 'numeric', month: 'long', hour: '2-digit', minute: '2-digit' }), who = q => `${q.name}, день ${q.day}, уровень ${q.lvl}`;
/** Основное сохранение не читается (или, crash, на нём падает вход): предложить свежую годную копию */
export async function rescue(crash) {
  const raw = localStorage.getItem(D.SAVE); if (!crash && (raw === null || R.peek())) return; if (crash) cfg.stop = 1; let c, q; for (c of list()) try { q = await unpack(c.z); if (JSON.stringify(q) !== raw) break; q = null; } catch { }
  const back = [`Вернуться в день ${+q?.day}`, () => { if (crash) aside(); return swap(q); }], tail = q ? `Зато в погребе нашлась копия: ${who(q)}, от ${when(c.at)}. Пахнет, но жить можно.` : 'Копий в погребе нет, мыши доели.';
  if (crash) return ui.dialog('Игра подавилась', `Жевала твоё сохранение и выплюнула. ${tail}`, [...(q ? [back] : []), ['Попробовать ещё раз', () => cfg.go()]]);
  ui.dialog('Сохранение сгнило', `Открываем, а там фарш. ${tail}\n\nИспорченное не выбросим, отложим: вдруг наука дойдёт.`, q ? [back, ['Начать с нуля', aside]] : [['Помянем', aside]]);
}

// ---------- «Меню» ----------
export const block = () => `<h3 class="t">Сохранения</h3><div class="list"><div class="row np"><div><b>Другой телефон</b><p>Вся игра одной длинной строкой. Шли заметкой или почтой: мессенджер порежет её на куски</p></div><div class="step">${ui.btn('svout', 'Скопировать код')}${ui.btn('svin', 'Вставить код')}</div></div>${list().map(q => `<div class="row np"><div><b>Копия: день ${q.day}, уровень ${q.lvl}</b><p>${ui.esc(q.name)}, ${when(q.at)}</p></div>${ui.btn('svback:' + q.i, 'Вернуться')}</div>`).join('') || '<p class="note">Копий пока нет. Первая появится сама.</p>'}</div>`;
function field(t, x, v, b) { ui.dialog(t, x, b); const e = document.createElement('textarea'); e.value = v; e.spellcheck = false; e.setAttribute('aria-label', 'Код игры'); $('dlg').querySelector('p').after(e); return e; }
async function give(z) { try { await navigator.clipboard.writeText(z); ui.msg(`Код в буфере, знаков: ${z.length}`, 'good'); } catch { field('Буфер не даётся', 'Телефон не пускает в буфер. Выдели всё и скопируй руками.', z, [['Скопировать', () => give(z)], ['Закрыть']]).select(); } }
async function check(c) {
  let q; try { q = await unpack(c, 1); } catch (e) { return acts.svin(e.message); } const me = R.S || R.peek();
  ui.dialog('Меняем жизнь?', `В коде: ${who(q)}.${me ? `\nСейчас: ${who(me)}.\n\nНынешняя игра ляжет в копию, вернёшь её через меню.` : ''}`, [['Заменить', () => swap(q)], ['Оставить как есть']]);
}
export const acts = {
  svout: async () => { R.save(); give(await pack(JSON.stringify(R.S))); },
  svin: note => { const e = field('Вставить код', note || 'Вставь сюда код с другого телефона. Сначала покажу, что внутри.', '', [['Проверить', () => check(e.value)], ['Отмена']]); navigator.clipboard?.readText?.().then(s => { if (!e.value && /^\s*MG\d/.test(s)) e.value = s; }, () => { }); },
  svback: async i => { const c = list().find(q => q.i === +i); let q; try { q = await unpack(c.z); } catch { return ui.dialog('Копия не открылась', 'Мыши добрались и сюда. Попробуй другую.'); } ui.dialog(`Вернуться в день ${+q.day}?`, `Там: ${who(q)}.\nСейчас: ${who(R.S)}.\n\nНынешняя игра ляжет в копию.`, [['Вернуться', () => swap(q)], ['Остаться']]); },
};
