const C = "tk-v67";
// Coquille de l'appli gardée dès l'installation : elle s'ouvre hors ligne après une seule visite. interface.css, lang-en.js et cosmetics.css suivent le N de tk-vN (même ?v=N que index.html).
const SHELL = ["/", "/manifest.webmanifest", "/interface.css?v=" + C.slice(4), "/lang-en.js?v=" + C.slice(4), "/cosmetics.css?v=" + C.slice(4), "/favicon.svg?v=66", "/favicon.ico?v=66", "/icon-192.png?v=66", "/icon-512.png?v=66", "/apple-touch-icon.png?v=66", "/badges/wave-t0@64.webp?v=67"];
// La page "/" est obligatoire : sans elle l'installation échoue et l'ancienne version (avec sa copie) reste en place. Le reste est facultatif.
const isPage = res => res.ok && res.headers.get("X-Tiksound") && (res.headers.get("Content-Type") || "").startsWith("text/html");
self.addEventListener("install", e => { self.skipWaiting(); e.waitUntil(caches.open(C).then(c => Promise.all(SHELL.map(u =>
  u === "/" ? fetch(u, { cache: "no-cache" }).then(res => { if (!isPage(res)) throw new Error("shell"); return c.put(u, res); })
    : fetch(u, { cache: "no-cache" }).then(res => res.ok && res.headers.get("X-Tiksound") && c.put(u, res)).catch(() => {}))))); });
self.addEventListener("activate", e => e.waitUntil(
  caches.keys().then(ks => Promise.all(ks.filter(k => k !== C).map(k => caches.delete(k)))).then(() => self.clients.claim())
));
self.addEventListener("fetch", e => {
  const r = e.request, u = new URL(r.url);
  if (r.method !== "GET" || u.origin !== location.origin || u.pathname.startsWith("/api") || u.pathname.startsWith("/audio") || u.pathname.startsWith("/ads") || u.pathname.startsWith("/confidentialite") || u.pathname.startsWith("/conditions") || u.pathname.startsWith("/signalement") || u.pathname.startsWith("/promo")) return;   // /promo : vidéo lue par morceaux (206), jamais gardée
  // navigation : seule une vraie page de l'appli (HTML) remplace la copie de "/" (ouvrir /favicon.svg directement ne doit pas la remplacer)
  const keep = res => { const nav = r.mode === "navigate"; if (nav ? u.pathname === "/" && isPage(res) : res.ok && res.headers.get("X-Tiksound")) { const cp = res.clone(); caches.open(C).then(c => c.put(nav ? "/" : r, cp)); } return res; };
  if (r.mode === "navigate") {
    // Réseau d'abord, 3 s au plus : au-delà (connexion bloquée), la copie gardée s'affiche et la version reçue ensuite sert au lancement suivant
    const net = fetch(r).then(keep);
    e.waitUntil(net.catch(() => {}));
    e.respondWith(Promise.race([net, new Promise(ok => setTimeout(ok, 3000))])
      .then(res => res && res.ok ? res : caches.match("/").then(h => h || res || net))   // erreur 5xx pendant un redémarrage : la copie gardée
      .catch(() => caches.match("/").then(h => h || Response.error())));
    return;
  }
  if (u.searchParams.has("v")) { e.respondWith(caches.match(r).then(hit => hit || fetch(r).then(keep))); return; }   // fichier versionné (?v=N) : la copie gardée ne change jamais, pas besoin du réseau
  const net = fetch(r).then(keep);
  e.waitUntil(net.catch(() => {}));                 // la mise à jour de la copie va au bout même si l'iPhone endort le service worker
  e.respondWith(caches.match(r).then(hit => hit || net));
});
