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
export const winter = () => now() === 2;
/** Урожай на открытых грядках */
export const crop = () => [1, 1.25, .45, 1.1][now()];
export const NAMES = [['Лето', 'Всё растёт. Запасай впрок: зима придёт', '#84a857'], ['Осень', 'Урожай больше на четверть. Через неделю ляжет снег', '#ffc233'], ['Зима', 'Поля почти не кормят, домам нужны дрова, а на холоде быстрее хочется есть', '#a9cfe0'], ['Весна', 'Снег сошёл. Реки шумят, поля оживают', '#9cc56a']];
