# Перед выкладкой: python tools/release.py — записывает в 3d/sw.js список файлов с отпечатками. По нему телефон ставит новую версию целиком, без смеси старых и новых файлов.
import glob, hashlib, json, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '3d'))
L = sorted(f.replace('\\', '/') for p in ('index.html', 'style.css', 'manifest.webmanifest', 'js/*.js', 'kit*/*', 'models/*', 'tex/*', 'img/*') for f in glob.glob(p) if not f.endswith(('selftest.js', 'sim.js', 'dev.js')))
F = {f: hashlib.sha1(open(f, 'rb').read().replace(b'\r\n', b'\n')).hexdigest()[:10] for f in L}; V = hashlib.sha1(json.dumps(F).encode()).hexdigest()[:8]
s = open('sw.js', encoding='utf-8').read(); s = re.sub(r"^const V = .*$", lambda m: f"const V = '{V}', FILES = {json.dumps(F, separators=(',', ':'))};", s, count=1, flags=re.M); open('sw.js', 'w', encoding='utf-8', newline='\n').write(s)
h = open('index.html', encoding='utf-8').read(); h = re.sub(r'window\.TOTAL=\d+', f"window.TOTAL={sum(os.path.getsize(f) for f in L if f.startswith(('kit', 'models')) and not f.endswith('.json'))}", h); open('index.html', 'w', encoding='utf-8', newline='\n').write(h)
print('версия', V, 'файлов', len(F), 'МБ', round(sum(map(os.path.getsize, L)) / 1e6, 1))
