// Времена года: по семь дней каждое, начинаем летом. Хранить нечего, всё считается от дня
import * as R from './game.js';
import { FAR } from './plan.js';

export const LEN = 7; const ramp = (a, b, x) => { const k = Math.max(0, Math.min(1, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
export const at = () => { const S = R.S; return S ? (S.day - 1 + S.t / 24) / LEN % 4 : 0; };
export const now = () => Math.floor(at()), left = () => LEN - (R.S.day - 1) % LEN;
/** Для шейдера: насколько пожелтела листва и сколько лежит снега */
const WARM = FAR && (FAR.sand || FAR.trop || FAR.rock);
export const fall = () => { if (WARM || FAR?.snow) return 0; const t = at(); return ramp(.9, 1.4, t) * (1 - ramp(3, 3.35, t)); };
/** Праздник по календарю телефона укрывает мир снегом в любое время года. На урожай и расход дров не влияет: это winter() */
let party = 0; export const feast = v => { party = v; };
export const snow = () => { if (WARM) return 0; if (FAR?.snow || party) return 1; const t = at(); return ramp(1.93, 2.2, t) * (1 - ramp(2.9, 3.15, t)); };
/** Погода дня: дождь, гроза, радуга, жара и утренний туман. Хранить нечего: всё считается от номера дня */
const roll = q => { const k = Math.abs(Math.sin((R.S?.day || 0) * q) * 43758.5453) % 1; return k; }, wetDay = () => roll(12.9898) > .6;
const spell = () => { const k = roll(12.9898); return [8 + k * 6, k > .78 ? 11 + k * 6 : 13 + k * 9]; };      // ливень покороче оставляет вечер для радуги
export const rain = () => { const S = R.S; if (!S || !wetDay()) return 0; const [a, b] = spell(); return S.t > a && S.t < b ? 1 : 0; };
export const storm = () => rain() && R.S.day > 1 && !(FAR && (FAR.sand || FAR.snow)) && !party && now() !== 2 && roll(78.233) > .4;
export const rainbow = () => { const S = R.S; if (!S || !wetDay() || FAR && (FAR.sand || FAR.snow) || snow() > .2) return false; const b = spell()[1]; return b < 17.5 && S.t > b + .1 && S.t < b + 1.6; };
export const heat = () => { const S = R.S; if (!S || FAR?.snow || party || wetDay() || !(FAR?.sand || now() === 0) || S.day < 2 || roll(39.425) < .5) return 0; return ramp(10.5, 12, S.t) * (1 - ramp(16.5, 18, S.t)); };
export const mist = () => { const S = R.S; if (!S || FAR?.sand || now() === 2 || roll(51.17) < .55 || S.day < 2) return 0; return ramp(4, 5.5, S.t) * (1 - ramp(7.5, 10, S.t)); };
export const winter = () => now() === 2;
/** Урожай на открытых грядках */
export const crop = () => [1, 1.25, .45, 1.1][now()];
export const NAMES = [['Лето', 'Всё растёт. Запасай впрок: зима придёт', '#84a857'], ['Осень', 'Урожай больше на четверть. Через неделю ляжет снег', '#ffc233'], ['Зима', 'Поля почти не кормят, домам нужны дрова, а на холоде быстрее хочется есть', '#a9cfe0'], ['Весна', 'Снег сошёл. Реки шумят, поля оживают', '#9cc56a']];
