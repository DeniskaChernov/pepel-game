# Проверка как на телефоне в отдельном браузере (Playwright, профиль пользователя не трогает): python tools/phone.py [адрес] [папка для снимков]
# Снимает экран загрузки на медленной сети, меню, повторный запуск и запуск без сети.
import sys, time, os
from playwright.sync_api import sync_playwright
url = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8081/3d/?sw'; out = sys.argv[2] if len(sys.argv) > 2 else '.'
READY = "window.__p3d && !document.querySelector('.boot')"
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist']); c = b.new_context(**{**p.devices['Pixel 7 landscape']}); g = c.new_page(); err = []
    g.on('console', lambda m: m.type == 'error' and err.append(m.text)); g.on('pageerror', lambda e: err.append(str(e)))
    n = c.new_cdp_session(g); n.send('Network.enable'); n.send('Network.emulateNetworkConditions', dict(offline=False, latency=150, downloadThroughput=1.2e6, uploadThroughput=3e5))
    t = time.time(); g.goto(url, wait_until='commit'); time.sleep(1.2); g.screenshot(path=out + '/ph_boot.png'); print('первый экран', g.evaluate("performance.getEntriesByType('paint').map(q=>Math.round(q.startTime))"), 'мс')
    g.wait_for_function(READY, timeout=90000); print('медленная сеть 10 Мбит/с: меню за', round(time.time() - t, 1), 'с'); time.sleep(3); g.screenshot(path=out + '/ph_menu.png')
    g.wait_for_function("navigator.serviceWorker.getRegistration().then(r => !!r?.active)", timeout=60000); print('кеши', g.evaluate('caches.keys()')); time.sleep(2)
    t = time.time(); g.goto(url, wait_until='commit'); g.wait_for_function(READY, timeout=60000); print('второй запуск', round(time.time() - t, 1), 'с, из сети байт', g.evaluate("performance.getEntriesByType('resource').reduce((a,q)=>a+q.transferSize,0)"))
    c.set_offline(True); t = time.time(); g.goto(url, wait_until='commit'); g.wait_for_function(READY, timeout=60000); print('без сети', round(time.time() - t, 1), 'с')
    print('память МБ', g.evaluate('Math.round(performance.memory.usedJSHeapSize/1e6)'), 'видеокарта', g.evaluate("(()=>{const x=document.getElementById('gl').getContext('webgl2'),e=x.getExtension('WEBGL_debug_renderer_info');return x.getParameter(e?e.UNMASKED_RENDERER_WEBGL:x.RENDERER)})()"), 'кадров/с', g.evaluate("new Promise(f=>{let n=0,t=performance.now();const k=()=>{n++;performance.now()-t>2000?f(Math.round(n/2)):requestAnimationFrame(k)};k()})"))
    print('ошибки', err); b.close()
