const CACHE_NAME = "prawodrive-shell-v2";
const scopeUrl = self.registration.scope;
const PRECACHE = [
  scopeUrl,
  new URL("offline.html", scopeUrl).toString(),
  new URL("manifest.webmanifest", scopeUrl).toString(),
  new URL("icon.svg", scopeUrl).toString(),
  new URL("data/questions.json", scopeUrl).toString()
];

self.addEventListener("install", (event) => {
  event.waitUntil(
    caches.open(CACHE_NAME)
      .then(async (cache) => {
        await cache.addAll(PRECACHE);
        const shell = await cache.match(scopeUrl);
        if (shell) {
          const html = await shell.text();
          const assets = Array.from(html.matchAll(/(?:src|href)=["']([^"']*\\/_next\\/static\\/[^"']+)["']/g), (match) => new URL(match[1], scopeUrl).toString());
          await Promise.all(assets.map((asset) => cache.add(asset).catch(() => undefined)));
        }
      })
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (event) => {
  event.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((key) => key.startsWith("prawodrive-") && key !== CACHE_NAME).map((key) => caches.delete(key))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (event) => {
  const request = event.request;
  if (request.method !== "GET") return;
  const url = new URL(request.url);
  if (url.origin !== self.location.origin) return;

  if (request.mode === "navigate") {
    event.respondWith(
      fetch(request).then((response) => {
        const copy = response.clone();
        caches.open(CACHE_NAME).then((cache) => cache.put(request, copy));
        return response;
      }).catch(async () => {
        const cache = await caches.open(CACHE_NAME);
        return (await cache.match(request)) || (await cache.match(scopeUrl)) || (await cache.match(new URL("offline.html", scopeUrl).toString()));
      })
    );
    return;
  }

  if (url.pathname.includes("/_next/static/") || url.pathname.includes("/data/") || url.pathname.includes("/media/") || url.pathname.endsWith("/manifest.webmanifest")) {
    event.respondWith(
      caches.match(request).then((cached) => {
        const network = fetch(request).then((response) => {
          if (response.ok) caches.open(CACHE_NAME).then((cache) => cache.put(request, response.clone()));
          return response;
        });
        return cached || network;
      })
    );
  }
});
