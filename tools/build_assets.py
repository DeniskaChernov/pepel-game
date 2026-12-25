"""Собирает атласы Kenney (CC0) в game/2d/assets и размечает тайлы для генератора мира.

Запуск: python tools/build_assets.py <папка_с_распакованными_паками_kenney>
Нужен Pillow. Пишет 2d/assets/*.png и 2d/assets/atlas.json.
Разметка: дорожные тайлы классифицируются по цвету кромок верхнего ромба
(асфальт/тротуар/трава), этажи зданий подбираются к основаниям по цвету стен.
"""
import json, os, re, shutil, sys, xml.etree.ElementTree as ET
from PIL import Image

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(__file__), '..', '2d', 'assets')
SHEETS = {
    'city': 'isometricCity/Spritesheet/cityTiles_sheet',
    'land': 'isometricLandscape/Spritesheet/landscapeTiles_sheet',
    'bld': 'Isometric_Buildings/Spritesheet/buildingTiles_sheet',
    'cars': 'isometricVehicles/Spritesheet/sheet_allCars',
    'det': 'isometricCity/Spritesheet/cityDetails_sheet',
}

atlas = {'sheets': {}, 'frames': {}}
imgs = {}
for key, base in SHEETS.items():
    shutil.copy(os.path.join(SRC, base + '.png'), os.path.join(OUT, key + '.png'))
    imgs[key] = Image.open(os.path.join(SRC, base + '.png')).convert('RGBA')
    for st in ET.parse(os.path.join(SRC, base + '.xml')).getroot():
        n = st.get('name').rsplit('.', 1)[0]
        atlas['frames'][n] = [key] + [int(st.get(a)) for a in ('x', 'y', 'width', 'height')]


def crop(n):
    k, x, y, w, h = atlas['frames'][n]
    return imgs[k].crop((x, y, x + w, y + h))


def cls(p):
    r, g, b, a = p
    if a < 128: return '.'
    if b > r + 25 and b > g: return 'W'
    if g > r + 15 and g > b + 15: return 'G'
    if abs(r - g) < 12 and abs(g - b) < 14 and r < 140: return 'A'
    if r > 180 and g > 170 and b > 140: return 'S'
    return '?'


def edges(n):
    im = crop(n); w, h = im.size
    cx, cy, k = w // 2, h - 66, .8
    s = lambda dx, dy: cls(im.getpixel((int(cx + dx), int(cy + dy))))
    # центр, NE(j-1), SE(i+1), SW(j+1), NW(i-1)
    return s(0, 0) + s(33 * k, -16.5 * k) + s(33 * k, 16.5 * k) + s(-33 * k, 16.5 * k) + s(-33 * k, -16.5 * k)


# Дороги: ключ — 4 бита выездов NE,SE,SW,NW. Ручной выбор среди подходящих по кромкам вариантов.
CITY_PICK = {'1111': 89, '1110': 95, '1101': 94, '1011': 88, '0111': 96, '1010': 81, '0101': 73,
             '1001': 126, '0011': 125, '1100': 124, '0110': 122, '1000': 116, '0100': 104, '0010': 110, '0001': 111}
LAND_PICK = {'1111': 81, '1110': 96, '1101': 95, '1011': 89, '0111': 97, '1010': 82, '0101': 74,
             '1001': 122, '0011': 126, '1100': 125, '0110': 123, '1000': 117, '0100': 105, '0010': 111, '0001': 112}
roads = {'city': {}, 'land': {}}
for kind, pick, side in (('city', CITY_PICK, 'S'), ('land', LAND_PICK, 'G')):
    for bits, num in pick.items():
        n = f"{'cityTiles' if kind == 'city' else 'landscapeTiles'}_{num:03d}"
        code = edges(n)
        want = 'A' + ''.join('A' if b == '1' else side for b in bits)
        assert code == want, (n, code, want)  # проверка, что ручной выбор совпадает с кромками
        roads[kind][bits] = n

# Здания: основания (h=127), этажи (h=85), крыши (ширина 99..100, h<85).
B = lambda i: f'buildingTiles_{i:03d}'
bases = [i for i in range(129) if crop(B(i)).size[1] == 127]
floors = [i for i in range(129) if crop(B(i)).size[1] == 85]


def wall(i, isbase):
    im = crop(B(i)); w, h = im.size
    y0, y1 = (h - 75, h - 50) if isbase else (h - 35, h - 12)
    pts = sorted((im.getpixel((x, y))[:3] for x in range(int(w * .12), int(w * .45), 2) for y in range(y0, y1, 2)
                  if im.getpixel((x, y))[3] > 200), key=sum)
    return pts[len(pts) // 2]


d2 = lambda a, b: sum((x - y) ** 2 for x, y in zip(a, b))
fc = {f: wall(f, 0) for f in floors}
match = {b: sorted(floors, key=lambda f: d2(wall(b, 1), fc[f]))[:2] for b in bases}

cars = sorted(n for n in atlas['frames'] if re.match(r'car(Black|Blue|Green|Red|Silver)\d_0\d\d$', n))
atlas['meta'] = {'roads': roads, 'bases': bases, 'floors': floors, 'match': match, 'cars': cars}
json.dump(atlas, open(os.path.join(OUT, 'atlas.json'), 'w'), separators=(',', ':'))
print('ok', len(atlas['frames']), 'frames,', len(cars), 'cars')
