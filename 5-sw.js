// Network-first service worker: always tries the live site, falls back to the last cached copy when offline.
const CACHE = 'xs-v13';
self.addEventListener('install', e => { self.skipWaiting(); });
self.addEventListener('activate', e => {
  e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim()));
});
self.addEventListener('fetch', e => {
  const r = e.request;
  if (r.method !== 'GET' || new URL(r.url).origin !== location.origin) return;
  // page loads always go to the network with the HTTP cache bypassed, so a stale copy cannot win
  const req = r.mode === 'navigate' ? new Request(r.url, {cache:'no-store'}) : r;
  e.respondWith(
    fetch(req).then(res => {
      if (res && res.ok) { const copy = res.clone(); caches.open(CACHE).then(c => c.put(r, copy)); }
      return res;
    }).catch(() => caches.match(r).then(m => m || caches.match('./')))
  );
});
