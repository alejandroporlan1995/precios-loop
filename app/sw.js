// Service worker de la app Precios Loop: guarda la página y los últimos precios para abrir sin conexión.
const CACHE = "precios-loop-v24";
const SHELL = ["./", "./index.html", "./manifest.webmanifest", "./icon-192.png", "./icon-512.png", "./apple-touch-icon.png", "./logo.png"];
self.addEventListener("install", e => { e.waitUntil(caches.open(CACHE).then(c => c.addAll(SHELL))); self.skipWaiting(); });
self.addEventListener("activate", e => { e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", e => {
  const req = e.request; if (req.method !== "GET") return;
  const url = new URL(req.url);
  // Precios y la propia página: primero la red (siempre lo último), si no hay conexión lo guardado.
  if (url.pathname.endsWith("/data.json") || url.pathname.endsWith("/reviews.json") || url.pathname.endsWith("/alerts.json") || url.pathname.endsWith("/recos.json") || url.pathname.endsWith("/promos.json") || url.pathname.endsWith("/ocupacion.json") || url.pathname.endsWith("/tarifas.json") || url.pathname.endsWith("/extras.json") || req.mode === "navigate" || url.pathname.endsWith("/index.html")) {
    const key = url.origin + url.pathname;
    e.respondWith(fetch(url.href, { cache: "no-cache", credentials: "same-origin" }).then(r => { if (r.ok) { const cp = r.clone(); caches.open(CACHE).then(c => c.put(key, cp)); } return r; })
      .catch(() => caches.match(key).then(m => m || caches.match("./index.html"))));
    return;
  }
  // Íconos, fuentes y demás: lo guardado, y se actualiza en segundo plano.
  e.respondWith(caches.match(req).then(m => { const net = fetch(req).then(r => { if (r.ok && (url.origin === location.origin || url.hostname.includes("gstatic") || url.hostname.includes("googleapis"))) { const cp = r.clone(); caches.open(CACHE).then(c => c.put(req, cp)); } return r; }).catch(() => m); return m || net; }));
});
