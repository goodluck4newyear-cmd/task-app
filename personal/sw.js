// Keeps the app usable with no signal. The page itself is fetched fresh when online (3 s limit),
// so updates show on the next open; everything falls back to the cache when offline.
const CACHE = 'personal-4';
const FILES = ['./', './index.html', './manifest.webmanifest', './icon-180.png', './icon-192.png', './icon-512.png'];
self.addEventListener('install', e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.open(CACHE).then(async c => {
    const net = fetch(e.request, { cache: 'no-cache' }).then(r => { if (r.ok) c.put(e.request, r.clone()); return r; }).catch(() => null);
    if (e.request.mode === 'navigate') {
      const r = await Promise.race([net, new Promise(ok => setTimeout(() => ok(null), 3000))]);
      if (r) return r;
      e.waitUntil(net);
      return (await c.match(e.request, { ignoreSearch: true })) || (await c.match('./index.html')) || (await net) || Response.error();
    }
    const hit = await c.match(e.request, { ignoreSearch: true });
    if (hit) { e.waitUntil(net); return hit; }
    return (await net) || Response.error();
  }));
});
