const CACHE = 'mutets-v1'
const BASE = self.registration.scope
self.addEventListener('install', event => event.waitUntil(caches.open(CACHE).then(cache => cache.addAll([BASE, BASE + 'index.html', BASE + 'manifest.webmanifest']))))
self.addEventListener('fetch', event => event.respondWith(caches.match(event.request).then(cached => cached || fetch(event.request).then(response => { const copy = response.clone(); caches.open(CACHE).then(cache => cache.put(event.request, copy)); return response }).catch(() => caches.match(BASE + 'index.html')))))
