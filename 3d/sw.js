// Игра без сети: сначала свежее из интернета, при обрыве — сохранённая копия. Библиотека three.js лежит по адресу с номером версии и не меняется
const BOX = 'pepel-1';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
self.addEventListener('fetch', e => {
  const q = e.request; if (q.method !== 'GET' || !q.url.startsWith('http')) return; const fixed = q.url.includes('cdn.jsdelivr.net');
  e.respondWith((async () => {
    const box = await caches.open(BOX), old = await box.match(q, { ignoreSearch: q.mode === 'navigate' }); if (fixed && old) return old;
    try { const a = await fetch(q); if (a.ok) e.waitUntil(box.put(q, a.clone()).catch(() => { })); return a; } catch (err) { if (old) return old; throw err; }
  })());
});
