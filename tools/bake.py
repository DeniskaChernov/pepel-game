# После правок 3d/js/plan.js: python tools/bake.py — рисует дороги и площадки в 3d/tex/mask.webp и flat.webp. Нужен сервер на 8081 и Playwright.
import base64, hashlib, io, os
from PIL import Image
from playwright.sync_api import sync_playwright
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); g = b.new_page(); g.goto('http://localhost:8081/3d/?bake', wait_until='commit'); g.wait_for_function('window.MASKS', timeout=120000); M = g.evaluate('window.MASKS'); b.close()
for n, m, d in zip(('mask', 'flat'), ('RGB', 'L'), M): Image.open(io.BytesIO(base64.b64decode(d.split(',')[1]))).convert(m).save(f'3d/tex/{n}.webp', lossless=True, quality=100, method=6); print(n, os.path.getsize(f'3d/tex/{n}.webp'))
open('tools/bake.txt', 'w').write(hashlib.sha1(open('3d/js/plan.js', 'rb').read().replace(b'\r\n', b'\n')).hexdigest()[:10])
