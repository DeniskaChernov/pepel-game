# Перед выкладкой: python tools/release.py — записывает в 3d/sw.js список файлов с отпечатками. По нему телефон ставит новую версию целиком, без смеси старых и новых файлов.
import glob, hashlib, json, os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '3d'))
L = sorted(f.replace('\\', '/') for p in ('index.html', 'style.css', 'manifest.webmanifest', 'js/*.js', 'kit*/*', 'hd/*/*', 'models/*', 'tex/*', 'img/*', 'snd/*') for f in glob.glob(p) if not f.endswith(('selftest.js', 'sim.js', 'dev.js')))
h = open('index.html', encoding='utf-8').read(); H = lambda f: hashlib.sha1(open(f, 'rb').read().replace(b'\r\n', b'\n')).hexdigest()[:10]
# отпечаток в адресе: браузер не смешает старый файл из кеша с новым
imp = json.loads(re.search(r'<script type="importmap">(.*?)</script>', h, re.S)[1]); imp['imports'] = {k: v for k, v in imp['imports'].items() if not k.startswith('./')} | {'./' + f: f'./{f}?v={H(f)}' for f in L if f.startswith('js/')}
h = re.sub(r'(<script type="importmap">).*?(</script>)', lambda m: m[1] + json.dumps(imp, separators=(',', ':')) + m[2], h, flags=re.S); h = re.sub(r'style\.css(\?v=\w+)?"', f'style.css?v={H("style.css")}"', h); h = re.sub(r'js/main\.js(\?v=\w+)?"></script>', f'js/main.js?v={H("js/main.js")}"></script>', h)
# все скрипты одним залпом: иначе браузер узнаёт о каждом следующем только из предыдущего, на медленной сети это секунды
PRE = ''.join(f'<link rel="modulepreload" href="{u}"{x}>' for u, x in [('https://cdn.jsdelivr.net/npm/three@0.188.0/build/' + n, ' crossorigin') for n in ('three.module.js', 'three.core.js')] + [(imp['imports']['./' + f][2:], '') for f in L if f.startswith('js/')])
h = re.sub(r'(<script type="importmap">.*?</script>)(<link rel="modulepreload"[^>]*>)*', lambda m: m[1] + PRE, h, flags=re.S)
h = re.sub(r'window\.FV=\{.*?\}', lambda m: 'window.FV=' + json.dumps({f: H(f) for f in L if f.startswith(('kit', 'hd/', 'models', 'tex', 'snd'))}, separators=(',', ':')), h)
h = re.sub(r'window\.TOTAL=\d+', f"window.TOTAL={sum(os.path.getsize(f) for f in L if f.startswith(('kit', 'models')) and not f.endswith('.json') and not re.match(r'models/([mfz]_|hd_|hero_f|trader)|kit(7|8|1[1-4]|19|2\d|3[0135])/', f))}", h); open('index.html', 'w', encoding='utf-8', newline='\n').write(h)
# тёзка из нового набора молча подменяет чужую модель на всей карте
seen = {}
for f in sorted(glob.glob('kit*/kit.json')):
    for n in json.load(open(f, encoding='utf-8'))['parts']:
        if n in seen and n not in ('car_bus', 'wagon'): raise SystemExit(f'Модель {n} есть и в {seen[n]}, и в {f}: переименуй новую')
        seen[n] = f
F = {f: H(f) for f in L}; V = hashlib.sha1(json.dumps(F).encode()).hexdigest()[:8]
s = open('sw.js', encoding='utf-8').read(); s = re.sub(r"^const V = .*$", lambda m: f"const V = '{V}', FILES = {json.dumps(F, separators=(',', ':'))};", s, count=1, flags=re.M); open('sw.js', 'w', encoding='utf-8', newline='\n').write(s)
if open('../tools/bake.txt').read() != H('js/plan.js'): raise SystemExit('План мира изменился: сначала python tools/bake.py')
print('версия', V, 'файлов', len(F), 'МБ', round(sum(map(os.path.getsize, L)) / 1e6, 1))
