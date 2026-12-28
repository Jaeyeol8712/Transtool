/* K링크 오프라인 (2026-12-05): 화면(HTML)은 인터넷 우선·안 되면 저장본, 지역 데이터·글꼴·라이브러리는 저장본 우선.
   지도 타일·공유 API는 저장하지 않는다. 범위는 /klink/ 만. */
const C = 'klink-v1';
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil((async () => { for (const k of await caches.keys()) if (k !== C && !k.startsWith('saved:')) await caches.delete(k); await self.clients.claim(); })()));
self.addEventListener('fetch', e => {
  const r = e.request; if (r.method !== 'GET') return;
  const u = new URL(r.url), same = u.origin === location.origin;
  const page = same && r.mode === 'navigate' && (u.pathname === '/klink/' || u.pathname === '/klink/index.html');
  const data = same && r.mode !== 'navigate' && (u.pathname.startsWith('/klink/') || u.pathname.startsWith('/assets/photos/')) && !page;
  const lib = /^(fonts\.googleapis\.com|fonts\.gstatic\.com|unpkg\.com|cdnjs\.cloudflare\.com|cdn\.jsdelivr\.net)$/.test(u.host);
  if (same && r.mode === 'navigate' && u.pathname === '/klink/my-trip.html') { e.respondWith((async () => (await (await caches.open(C)).match('/klink/my-trip.html')) || fetch(r))()); return; }   // 2026-12-28 K86 휴대폰에 담은 여행
  if (page) { e.respondWith((async () => { const c = await caches.open(C);
    try { const res = await fetch(r); if (res.ok) c.put('/klink/', res.clone()); return res; }
    catch (err) { return (await c.match('/klink/')) || Response.error(); } })()); return; }
  if (data || lib) { e.respondWith((async () => { const c = await caches.open(C), hit = await c.match(r), ver = same && u.searchParams.has('v');
    if (hit && ver) return hit;   // 2026-12-28 K80 ?v= 는 내용이 바뀌면 주소가 바뀐다. 있으면 다시 받지 않는다
    if (ver) for (const k of await c.keys()) { const o = new URL(k.url); if (o.origin === u.origin && o.pathname === u.pathname && o.search !== u.search) await c.delete(k); }   // 옛것은 지운다
    const net = fetch(r).then(res => { if (res.ok || res.type === 'opaque') c.put(r, res.clone()); return res; }).catch(() => hit);
    return hit || net; })()); }
});
