/* 2026-12-28 U31 하트로 담은 글을 인터넷 없이도 열기. 담은 글이 있는 분에게만 등록되고(assets/site.js), 인터넷이 되면 늘 새 글을 받는다.
   글마다 저장 칸(saved:/주소)이 따로라, 담기를 풀면 그 칸만 지운다. K링크(/klink/)는 자기 것(klink/sw.js)이 맡는다. */
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.clients.claim()));
const find = async r => { for (const k of await caches.keys()) if (k.startsWith('saved:')) { const m = await (await caches.open(k)).match(r, { ignoreSearch: true }); if (m) return m; } return null; };
self.addEventListener('fetch', e => {
  const r = e.request; if (r.method !== 'GET') return; const u = new URL(r.url); if (u.origin !== location.origin || u.pathname.startsWith('/klink/')) return;
  if (r.mode === 'navigate' ? !/^\/[\w-]+\.html$/.test(u.pathname) : !/^\/assets\//.test(u.pathname)) return;
  e.respondWith(fetch(r).catch(async err => (await find(r.mode === 'navigate' ? u.origin + u.pathname : r)) || Promise.reject(err)));
});
