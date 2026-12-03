/* 유희왕 정보포털 서비스 워커: 한 번 본 페이지·카드 그림은 오프라인에서도 열리고, 다시 열 때 빨라진다 */
const V = 'yp-v1';
self.addEventListener('install', e => { self.skipWaiting(); });
self.addEventListener('activate', e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== V).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener('fetch', e => {
  const r = e.request; if (r.method !== 'GET') return;
  const u = new URL(r.url); if (u.origin !== location.origin) return;
  if (u.pathname.startsWith('/img/')) {            // 카드 그림: 캐시 우선
    e.respondWith(caches.open(V).then(c => c.match(r).then(m => m || fetch(r).then(res => { if (res.ok) c.put(r, res.clone()); return res; }))));
    return;
  }
  // 나머지: 네트워크 우선, 안 되면 캐시 (항상 최신 시세·데이터)
  e.respondWith(fetch(r).then(res => { if (res.ok && (r.mode === 'navigate' || /\.(json|css|js|png|svg)$/.test(u.pathname))) { const cp = res.clone(); caches.open(V).then(c => c.put(r, cp)); } return res; })
    .catch(() => caches.match(r).then(m => m || (r.mode === 'navigate' ? caches.match('/') : Response.error()))));
});
