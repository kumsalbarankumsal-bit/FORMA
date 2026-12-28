/* FORMA servis çalışanı: uygulama kabuğunu önbelleğe alır, internetsiz de açılır.
   Sayfa (HTML) her zaman önce ağdan istenir, böylece yeni sürüm hemen gelir. */
const KAP = "forma-v82-1";
self.addEventListener("notificationclick", (e) => { e.notification.close(); const h = (e.notification.data && e.notification.data.hedef) || null; e.waitUntil(self.clients.matchAll({ type: "window", includeUncontrolled: true }).then((l) => { for (const c of l) if ("focus" in c) { try { c.postMessage({ tip: "forma-bildirim", hedef: h }); } catch (x) {} return c.focus(); } return self.clients.openWindow ? self.clients.openWindow("./") : null; })); });
self.addEventListener("install", (e) => { e.waitUntil(caches.open(KAP).then((c) => c.addAll(["./", "./index.html", "./manifest.webmanifest"])).then(() => self.skipWaiting())); });
self.addEventListener("activate", (e) => { e.waitUntil(caches.keys().then((l) => Promise.all(l.filter((k) => k !== KAP && k !== "forma-kart-1").map((k) => caches.delete(k)))).then(() => self.clients.claim())); });
self.addEventListener("fetch", (e) => {
  const r = e.request; if (r.method !== "GET") return;
  const u = new URL(r.url);
  /* eşitleme ve Ekin cevapları asla saklanmaz: saklanan eski cevap yeni kaydı gizler. Film parçaları tarayıcının kendi belleğinde kalır (aralıklı istek). */
  if (u.pathname.startsWith("/api/") || r.headers.has("range")) return;
  if (r.mode === "navigate") { e.respondWith(fetch(r).then((y) => { if (y.ok) { const k = y.clone(); caches.open(KAP).then((c) => c.put("./index.html", k)); } return y; }).catch(() => caches.match("./index.html"))); return; }
  const yaziTipi = u.hostname === "fonts.googleapis.com" || u.hostname === "fonts.gstatic.com";
  if (u.origin !== self.location.origin && !yaziTipi) return;
  e.respondWith(caches.match(r).then((v) => v || fetch(r).then((y) => { if (y && (y.ok || y.type === "opaque")) { const k = y.clone(); caches.open(KAP).then((c) => c.put(r, k)); } return y; })));
});
