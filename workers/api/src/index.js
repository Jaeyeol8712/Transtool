// 어라운드툴 API — K링크 일정 저장·공유 (2026-12-04)
// POST /trips  {일정 JSON} → {id}     GET /trips/:id → {data}     GET /health
// 비밀값(SUPABASE_URL, SUPABASE_SECRET_KEY)은 GitHub Secrets → 배포 때 Workers secret으로만 들어간다.
import { stories } from './stories.js';
const ORIGINS = ['https://www.aroundtool.com', 'https://aroundtool.com'];
const MAX_BYTES = 18000, DAY_LIMIT = 50;
const ABC = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789';

function cors(req) {
  const o = req.headers.get('Origin') || '';
  const ok = ORIGINS.includes(o) || /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o);
  return { 'Access-Control-Allow-Origin': ok ? o : ORIGINS[0], 'Access-Control-Allow-Methods': 'GET,POST,PUT,PATCH,DELETE,OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type, Authorization', 'Access-Control-Max-Age': '86400', Vary: 'Origin' };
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

    // 2026-12-18 MBTI 여행 성향 테스트: AI 떠몽이 한마디. 받은 장소 목록만 쓰게 하고, 금액·시간 숫자가 나오면 버린다(화면 숫자는 규칙 계산 값만).
    if (p === '/ai/mong' && req.method === 'POST') {
      const o = req.headers.get('Origin') || '';
      if (o && !ORIGINS.includes(o) && !/^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return json(req, { error: 'origin' }, 403);
      if (!env.AI) return json(req, { error: 'no_ai' }, 503);
      const raw = await req.text(); if (raw.length > 3000) return json(req, { error: 'too_large' }, 413);
      let b; try { b = JSON.parse(raw); } catch (e) { return json(req, { error: 'bad_json' }, 400); }
      const s1 = (v, n) => (typeof v === 'string' ? v.replace(/[<>{}\n\r]/g, ' ').trim().slice(0, n) : '');
      const mbti = String(b.mbti || '').toUpperCase(), duo = String(b.duo || '').toUpperCase();
      if (!/^[EI][SN][TF][JP]$/.test(mbti) || (duo && !/^[EI][SN][TF][JP]$/.test(duo))) return json(req, { error: 'bad_mbti' }, 400);
      const name = s1(b.name, 30), region = s1(b.region, 20);
      const days = Array.isArray(b.days) ? b.days.slice(0, 3).map(d => (Array.isArray(d) ? d : []).slice(0, 8).map(x => s1(x, 30)).filter(Boolean)).filter(d => d.length) : [];
      if (!name || !region || !days.length) return json(req, { error: 'bad_input' }, 400);
      const key = new Request('https://ai-cache.aroundtool/mong/' + await sha(JSON.stringify(['v2', mbti, duo, name, region, days])));
      const cache = caches.default, hit = await cache.match(key);
      if (hit) { const j = await hit.json(); return json(req, j); }
      const who = duo ? `${mbti}와 친구 ${duo}가 함께` : `MBTI ${mbti} '${name}' 성향의 여행자가`;
      const plan = days.map((d, i) => `DAY ${i + 1}: ${d.join(' → ')}`).join('\n');
      const messages = [
        { role: 'system', content: "너는 여행 사이트 어라운드툴의 구름 캐릭터 '떠몽이'야. 한국어 존댓말(~해요)로 3문장, 180자 안으로 말해. 아래 일정에 나온 장소 이름만 쓰고, 새 장소·가격·운영 시간·거리·날씨 같은 사실은 절대 지어내지 마. 숫자는 쓰지 마. 첫 문장은 이 성향의 여행 스타일과 이 일정이 잘 맞는 까닭, 둘째 문장은 일정 속 장소 하나를 골라 이 성향답게 즐기는 방법, 셋째 문장은 짧은 응원이야. 장소를 나열만 하지 마." },
        { role: 'user', content: `${who} ${region} 여행을 가요.\n${plan}` }
      ];
      let text = '', model = '';
      for (const m of ['@cf/meta/llama-3.3-70b-instruct-fp8-fast', '@cf/meta/llama-3.1-8b-instruct']) {
        try { const r = await env.AI.run(m, { messages, max_tokens: 220, temperature: 0.6 }); text = String((r && (r.response || r.result || '')) || '').trim(); model = m; if (text) break; } catch (e) { text = ''; }
      }
      text = text.replace(/\s+/g, ' ').trim();
      if (!text || /[0-9０-９]/.test(text) || !/[가-힣]/.test(text) || text.length > 400) return json(req, { error: 'ai_unavailable' }, 503);
      const out = { text, model };
      await cache.put(key, new Response(JSON.stringify(out), { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'max-age=604800' } }));
      return json(req, out);
    }
    const m = /^\/trips\/([A-Za-z0-9]{8})$/.exec(p);
    if (m && req.method === 'GET') {
      const r = await sb(env, 'rpc/trip_view', { method: 'POST', body: JSON.stringify({ p_id: m[1] }) });
      if (!r.ok) return json(req, { error: 'db', status: r.status }, 502);
      const data = await r.json();
      if (!data) return json(req, { error: 'not_found' }, 404);
      return json(req, { data }, 200, { 'Cache-Control': 'no-store' });
    }
    // 회원 여행 이야기 (stories.js). 쓰기 요청은 우리 사이트에서만.
    if (req.method !== 'GET') { const o = req.headers.get('Origin') || ''; if (o && !ORIGINS.includes(o) && !/^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(o)) return json(req, { error: 'origin' }, 403); }
    const st = await stories(req, env, url, p, { json, sb, newId });
    if (st) return st;
    return json(req, { error: 'not_found' }, 404);
  }
};
