// 어라운드툴 API — K링크 일정 저장·공유 (2026-12-04)
// POST /trips  {일정 JSON} → {id}     GET /trips/:id → {data}     GET /health
// 비밀값(SUPABASE_URL, SUPABASE_SECRET_KEY)은 GitHub Secrets → 배포 때 Workers secret으로만 들어간다.
const ORIGINS = ['https://www.aroundtool.com', 'https://aroundtool.com'];
const MAX_BYTES = 18000, DAY_LIMIT = 50;
const ABC = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789';

function cors(req) {
  const o = req.headers.get('Origin') || '';
  const ok = ORIGINS.includes(o) || /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o);
  return { 'Access-Control-Allow-Origin': ok ? o : ORIGINS[0], 'Access-Control-Allow-Methods': 'GET,POST,OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type', 'Access-Control-Max-Age': '86400', Vary: 'Origin' };
}
const json = (req, body, status = 200, extra = {}) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json; charset=utf-8', ...cors(req), ...extra } });
function newId() { const b = crypto.getRandomValues(new Uint8Array(8)); return [...b].map(x => ABC[x % ABC.length]).join(''); }
async function sha(s) { const d = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)); return [...new Uint8Array(d)].map(x => x.toString(16).padStart(2, '0')).join('').slice(0, 32); }
function sb(env, path, init = {}) {
  const k = env.SUPABASE_SECRET_KEY;
  return fetch(env.SUPABASE_URL.replace(/\/+$/, '').replace(/\/rest\/v1$/, '') + '/rest/v1/' + path, { ...init, headers: { apikey: k, Authorization: 'Bearer ' + k, 'Content-Type': 'application/json', ...(init.headers || {}) } });
}
function validTrip(d) {
  if (!d || typeof d !== 'object' || Array.isArray(d)) return false;
  if (!Array.isArray(d.saved) || d.saved.length > 200 || !d.saved.every(x => typeof x === 'string' && x.length < 60)) return false;
  if (d.trip && typeof d.trip !== 'object') return false;
  return true;
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url), p = url.pathname.replace(/\/+$/, '');
    if (req.method === 'OPTIONS') return new Response(null, { status: 204, headers: cors(req) });
    if (p === '' || p === '/health') return json(req, { ok: true, service: 'aroundtool-api' });

    // 카카오 로그인 시작 (2026-12-07 시험): Supabase Auth의 카카오 로그인으로 보낸다. 돌아올 곳은 우리 도메인만.
    if (p === '/auth/kakao' && req.method === 'GET') {
      const to = url.searchParams.get('to') || 'https://www.aroundtool.com/lab/kakao-test.html';
      if (!/^https:\/\/www\.aroundtool\.com\//.test(to)) return json(req, { error: 'bad_to' }, 400);
      const base = env.SUPABASE_URL.replace(/\/+$/, '').replace(/\/rest\/v1$/, '');
      return Response.redirect(base + '/auth/v1/authorize?provider=kakao&redirect_to=' + encodeURIComponent(to), 302);
    }

    if (p === '/trips' && req.method === 'POST') {
      const o = req.headers.get('Origin') || '';
      if (o && !ORIGINS.includes(o) && !/^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return json(req, { error: 'origin' }, 403);
      const raw = await req.text();
      if (raw.length > MAX_BYTES) return json(req, { error: 'too_large' }, 413);
      let data; try { data = JSON.parse(raw); } catch (e) { return json(req, { error: 'bad_json' }, 400); }
      if (!validTrip(data)) return json(req, { error: 'bad_trip' }, 400);
      const ip = req.headers.get('CF-Connecting-IP') || 'none';
      const ipHash = await sha(ip + '|' + new Date().toISOString().slice(0, 10) + '|aroundtool');
      const since = new Date(Date.now() - 864e5).toISOString();
      const c = await sb(env, `trips?select=id&ip_hash=eq.${ipHash}&created_at=gte.${encodeURIComponent(since)}`, { method: 'HEAD', headers: { Prefer: 'count=exact' } });
      const n = +((c.headers.get('content-range') || '*/0').split('/')[1] || 0);
      if (n >= DAY_LIMIT) return json(req, { error: 'rate_limited' }, 429);
      for (let i = 0; i < 4; i++) {
        const id = newId();
        const r = await sb(env, 'trips', { method: 'POST', headers: { Prefer: 'return=minimal' }, body: JSON.stringify({ id, data, ip_hash: ipHash }) });
        if (r.ok) return json(req, { id }, 201);
        if (r.status !== 409) return json(req, { error: 'db', status: r.status }, 502);
      }
      return json(req, { error: 'id_collision' }, 503);
    }

    if (p === '/requests' && req.method === 'POST') {   // 장소 제보 (2026-12-05)
      const o = req.headers.get('Origin') || '';
      if (o && !ORIGINS.includes(o) && !/^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return json(req, { error: 'origin' }, 403);
      const raw = await req.text(); if (raw.length > 2000) return json(req, { error: 'too_large' }, 413);
      let b; try { b = JSON.parse(raw); } catch (e) { return json(req, { error: 'bad_json' }, 400); }
      const cut = (v, n) => (typeof v === 'string' ? v.trim().slice(0, n) : null) || null;
      const row = { q: cut(b.q, 80), region: cut(b.region, 40), note: cut(b.note, 300), lang: cut(b.lang, 5) };
      if (!row.q) return json(req, { error: 'empty' }, 400);
      const ip = req.headers.get('CF-Connecting-IP') || 'none';
      const ipHash = await sha(ip + '|' + new Date().toISOString().slice(0, 10) + '|aroundtool');
      const since = new Date(Date.now() - 864e5).toISOString();
      const c = await sb(env, `place_requests?select=id&ip_hash=eq.${ipHash}&created_at=gte.${encodeURIComponent(since)}`, { method: 'HEAD', headers: { Prefer: 'count=exact' } });
      if (+((c.headers.get('content-range') || '*/0').split('/')[1] || 0) >= 20) return json(req, { error: 'rate_limited' }, 429);
      const r = await sb(env, 'place_requests', { method: 'POST', headers: { Prefer: 'return=minimal' }, body: JSON.stringify({ ...row, ip_hash: ipHash }) });
      return r.ok ? json(req, { ok: true }, 201) : json(req, { error: 'db', status: r.status }, 502);
    }

    const m = /^\/trips\/([A-Za-z0-9]{8})$/.exec(p);
    if (m && req.method === 'GET') {
      const r = await sb(env, 'rpc/trip_view', { method: 'POST', body: JSON.stringify({ p_id: m[1] }) });
      if (!r.ok) return json(req, { error: 'db', status: r.status }, 502);
      const data = await r.json();
      if (!data) return json(req, { error: 'not_found' }, 404);
      return json(req, { data }, 200, { 'Cache-Control': 'no-store' });
    }
    return json(req, { error: 'not_found' }, 404);
  }
};
