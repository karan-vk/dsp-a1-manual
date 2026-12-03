/*
 * DSP-A1 service worker. scripts/postbuild.ts writes this file to dist/sw.js with the precache list and
 * cache names filled in (the __SW_CONFIG__ line). Never registered in dev.
 *
 * Caches
 *   shell-<hash>  index.html, every built asset (JS chunks, CSS, fonts), manifest, icons. Precached on install.
 *   data-<hash>   public/data/**: warmed in the background on install (best effort), then cache-first.
 *   tiles-<hash>  public/pages/** (deep-zoom tiles, thumbs, mid images, .dzi, manifest): the manifest and
 *                 thumbnails are warmed on install; everything else is cache-first on demand,
 *                 or all at once from the "Download everything" action in the page.
 * Old caches whose names this version does not use are deleted on activate.
 *
 * Strategy
 *   navigations      network first (3 s), falling back to the cached index.html (SPA shell)
 *   assets / shell   cache first
 *   data, pages      cache first, filled on miss
 *   everything else  network
 */
/* eslint-disable no-restricted-globals */
const CONFIG = __SW_CONFIG__;

const scope = new URL(self.registration.scope);
const base = scope.pathname; // ends with '/'
const abs = (p) => new URL(p, scope).href;

self.addEventListener('install', (event) => {
  event.waitUntil(
    (async () => {
      const shell = await caches.open(CONFIG.caches.shell);
      await shell.addAll(CONFIG.shell.map(abs));
      // data is warmed best-effort: a missing file must not fail the install
      const data = await caches.open(CONFIG.caches.data);
      const have = new Set((await data.keys()).map((r) => r.url));
      await Promise.allSettled(CONFIG.data.filter((p) => !have.has(abs(p))).map((p) => data.add(abs(p))));
      const tiles = await caches.open(CONFIG.caches.tiles);
      const haveT = new Set((await tiles.keys()).map((r) => r.url));
      await Promise.allSettled((CONFIG.warmTiles || []).filter((p) => !haveT.has(abs(p))).map((p) => tiles.add(abs(p))));
      // first install: take over at once so this visit already caches tiles. Updates wait for the page.
      if (!(await self.registration.active)) await self.skipWaiting();
    })(),
  );
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    (async () => {
      const keep = new Set(Object.values(CONFIG.caches));
      for (const k of await caches.keys()) if (k.startsWith('dsp-a1-') && !keep.has(k)) await caches.delete(k);
      await self.clients.claim();
    })(),
  );
});

self.addEventListener('message', (event) => {
  const msg = event.data || {};
  if (msg.type === 'SKIP_WAITING') self.skipWaiting();
  if (msg.type === 'GET_CONFIG') event.source && event.source.postMessage({ type: 'CONFIG', config: CONFIG });
});

function kind(url) {
  if (url.origin !== scope.origin || !url.pathname.startsWith(base)) return null;
  const p = url.pathname.slice(base.length);
  if (p.startsWith('assets/')) return 'shell';
  if (p.startsWith('data/')) return 'data';
  if (p.startsWith('pages/')) return 'tiles';
  if (CONFIG.shellSet.includes(p)) return 'shell';
  return null;
}

async function cacheFirst(cacheName, request) {
  const cache = await caches.open(cacheName);
  const hit = await cache.match(request, { ignoreSearch: true });
  if (hit) return hit;
  const res = await fetch(request);
  if (res.ok && res.type === 'basic') cache.put(request, res.clone()).catch(() => {});
  return res;
}

async function navigation(request) {
  const shell = await caches.open(CONFIG.caches.shell);
  try {
    const res = await Promise.race([
      fetch(request),
      new Promise((_, rej) => setTimeout(() => rej(new Error('timeout')), 3000)),
    ]);
    if (res.ok) return res;
    // 404 from a static host without SPA fallback: serve the shell instead
    return (await shell.match(abs('index.html'))) || res;
  } catch {
    const cached = await shell.match(abs('index.html'));
    if (cached) return cached;
    throw new Error('offline and no cached shell');
  }
}

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET' || req.headers.has('range')) return;
  const url = new URL(req.url);
  if (req.mode === 'navigate' && url.origin === scope.origin && url.pathname.startsWith(base)) {
    event.respondWith(navigation(req));
    return;
  }
  const k = kind(url);
  if (!k) return;
  event.respondWith(cacheFirst(CONFIG.caches[k], req));
});
