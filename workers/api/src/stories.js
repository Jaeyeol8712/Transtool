// 회원 여행 이야기 (2026-12-07 시작, 2026-12-09 변경: 보기는 누구나, 쓰기는 카카오 회원, 대표 1차 검수 후 공개)
// 상태: pending(검수 중) → public(공개) | rejected(반려) | deleted(지움). 고치면 다시 pending.
// 검수자: auth.users.raw_app_meta_data.story_admin = true (Supabase에서만 바꿀 수 있음)
// 표: public.stories, 사진: Storage 버킷 'stories'(공개 읽기). 쓰기는 모두 이 Worker가 비밀 키로 한다.
// 로그인 확인: 사용자의 Supabase access token을 /auth/v1/user 로 확인한다.

import { moimDrop, moimNick } from './moim.js';
const POST_DAY_LIMIT = 5, PHOTO_DAY_LIMIT = 30, MAX_PHOTO = 1048576;
const LIST_COLS = 'id,title,region,author,author_pic,photos,views,created_at,status';
const noPic = (rows, viewer) => { if (!viewer) rows.forEach(r => { r.author_pic = null; }); return rows; };   // 비회원에게는 닉네임만

const base = env => env.SUPABASE_URL.replace(/\/+$/, '').replace(/\/rest\/v1$/, '');
const hdr = (env, extra = {}) => ({ apikey: env.SUPABASE_SECRET_KEY, Authorization: 'Bearer ' + env.SUPABASE_SECRET_KEY, ...extra });

const BOSS = /(운영자|관리자|어라운드툴|aroundtool|admin)/i;   // 운영자 사칭 낱말
export async function me(req, env) {
  const a = req.headers.get('Authorization') || '';
  if (!/^Bearer [\w.-]{20,}$/.test(a)) return null;
  const r = await fetch(base(env) + '/auth/v1/user', { headers: { apikey: env.SUPABASE_SECRET_KEY, Authorization: a } });
  if (!r.ok) return null;
  const u = await r.json();
  if (!u || !u.id) return null;
  const m = u.user_metadata || {};
  const am = u.app_metadata || {};
  // 2026-12-14: 닉네임(app_metadata.nick)이 있으면 그것을 쓴다. 구글은 실명이 오므로 처음 로그인 때 닉네임을 정하게 한다(need_nick).
  // 2026-12-29: 카카오는 프로필 이름이 그대로 오므로, 운영자로 보이는 이름이면 쓰지 않는다(안 보이는 글자를 끼워 넣은 것도).
  const n0 = String(am.nick || m.name || m.full_name || m.nickname || m.preferred_username || '여행자').slice(0, 30);
  const name = am.story_admin !== true && BOSS.test(n0.replace(/[\s\p{Cf}]/gu, '')) ? '여행자' : n0;
  const p0 = String(m.avatar_url || m.picture || '').replace(/^http:\/\//, 'https://');
  const pic = /^https:\/\/[^\s"'<>]+$/.test(p0) ? p0.slice(0, 300) : null;
  const provider = am.provider || 'kakao';
  return { id: u.id, name, pic, joined: u.created_at || null, provider, providers: am.providers || [provider], nick: !!am.nick, need_nick: provider !== 'kakao' && !am.nick, email: !!u.email, admin: am.story_admin === true, host: am.moim_host === true, travel: am.travel_type || null };
}

const clean = (v, n) => (typeof v === 'string' ? v.replace(/\r\n/g, '\n').replace(/[\u0000-\u0008\u000b\u000c\u000e-\u001f]/g, '').trim().slice(0, n) : '');

async function countSince(env, path) {
  const r = await fetch(base(env) + '/rest/v1/' + path, { method: 'HEAD', headers: hdr(env, { Prefer: 'count=exact' }) });
  return +((r.headers.get('content-range') || '*/0').split('/')[1] || 0);
}

/* 2026-12-23 K링크 '나만의 여행' 사진: 비공개 버킷 'klink-photos' 의 <회원id>/<사진id>. 본인만 올리고 보고 지운다. 공개 주소는 만들지 않는다.
   개인정보처리방침 7일 전 공지(12-23)에 맞춰 2026-12-30 0시(한국)부터 받는다. 그 전에는 관리자만(시험용) */
const KP_FROM = Date.parse('2026-12-30T00:00:00+09:00'), KP_MAX = 300, KP_DAY = 60;
const kpObj = (env, path) => base(env) + '/storage/v1/object/klink-photos/' + path;
async function kpList(env, uid) { const r = await fetch(base(env) + '/storage/v1/object/list/klink-photos', { method: 'POST', headers: hdr(env, { 'Content-Type': 'application/json' }), body: JSON.stringify({ prefix: uid, limit: 1000 }) }); return r.ok ? (await r.json()).filter(f => f && f.name && f.id) : []; }
async function kpDrop(env, uid, names) { for (let i = 0; i < names.length; i += 100) await fetch(base(env) + '/storage/v1/object/klink-photos', { method: 'DELETE', headers: hdr(env, { 'Content-Type': 'application/json' }), body: JSON.stringify({ prefixes: names.slice(i, i + 100).map(n => uid + '/' + n) }) }); }

export async function stories(req, env, url, p, { json, sb, newId, cors }) {
  // 카카오 로그인 시작: 돌아올 곳은 우리 도메인만
  if (p === '/auth/kakao' && req.method === 'GET') {
    const to = url.searchParams.get('to') || 'https://www.aroundtool.com/story/';
    if (!/^https:\/\/www\.aroundtool\.com\//.test(to)) return json(req, { error: 'bad_to' }, 400);
    return Response.redirect(base(env) + '/auth/v1/authorize?provider=kakao&redirect_to=' + encodeURIComponent(to), 302);
  }
  // 2026-12-14 구글 로그인 시작(카카오와 같은 방식, Supabase Google provider)
  if (p === '/auth/google' && req.method === 'GET') {
    const to = url.searchParams.get('to') || 'https://www.aroundtool.com/story/';
    if (!/^https:\/\/www\.aroundtool\.com\//.test(to)) return json(req, { error: 'bad_to' }, 400);
    return Response.redirect(base(env) + '/auth/v1/authorize?provider=google&redirect_to=' + encodeURIComponent(to), 302);
  }
  // 로그인 유지: refresh token → 새 access token
  if (p === '/auth/refresh' && req.method === 'POST') {
    let b; try { b = await req.json(); } catch (e) { return json(req, { error: 'bad_json' }, 400); }
    if (typeof b.refresh_token !== 'string' || b.refresh_token.length > 200) return json(req, { error: 'bad_token' }, 400);
    const r = await fetch(base(env) + '/auth/v1/token?grant_type=refresh_token', { method: 'POST', headers: { apikey: env.SUPABASE_SECRET_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ refresh_token: b.refresh_token }) });
    if (!r.ok) return json(req, { error: 'expired' }, 401);
    const t = await r.json();
    return json(req, { access_token: t.access_token, refresh_token: t.refresh_token, expires_at: t.expires_at });
  }
  // 2026-12-14 닉네임 정하기·바꾸기: 2~12자, 한글·영문·숫자·공백·_ 만. 운영자 사칭 낱말 금지(관리자 제외). 내가 쓴 글의 글쓴이도 같이 바꾼다.
  if (p === '/me/nick' && req.method === 'POST') {
    const u = await me(req, env); if (!u) return json(req, { error: 'login' }, 401);
    let b = {}; try { b = await req.json(); } catch (e) {}
    const nick = clean(b.nick, 40).replace(/\s+/g, ' ');
    if (!/^[가-힣A-Za-z0-9_ ]{2,12}$/.test(nick)) return json(req, { error: 'bad_nick' }, 400);
    if (!u.admin && BOSS.test(nick.replace(/\s/g, ''))) return json(req, { error: 'reserved' }, 400);
    const g = await fetch(base(env) + '/auth/v1/admin/users/' + u.id, { headers: hdr(env) });
    if (!g.ok) return json(req, { error: 'auth', status: g.status }, 502);
    const full = await g.json();
    const r = await fetch(base(env) + '/auth/v1/admin/users/' + u.id, { method: 'PUT', headers: hdr(env, { 'Content-Type': 'application/json' }), body: JSON.stringify({ app_metadata: { ...(full.app_metadata || {}), nick } }) });
    if (!r.ok) return json(req, { error: 'auth', status: r.status }, 502);
    await sb(env, `stories?user_id=eq.${u.id}`, { method: 'PATCH', body: JSON.stringify({ author: nick }) });
    if (!u.admin) try { await moimNick(env, sb, u.id, nick); } catch (e) {}   // 모임방에 보이는 이름도
    return json(req, { ok: true, nick });
  }
  // 2026-12-18 대표 지시: 회원의 MBTI 여행 성향 테스트 결과를 계정에 자동 저장(app_metadata.travel_type). 탈퇴하면 계정과 함께 지워진다.
  if (p === '/me/travel-type' && req.method === 'DELETE') {   // 2026-12-18: 내 여행 성향 지우기
    const u = await me(req, env); if (!u) return json(req, { error: 'login' }, 401);
    const g = await fetch(base(env) + '/auth/v1/admin/users/' + u.id, { headers: hdr(env) });
    if (!g.ok) return json(req, { error: 'auth', status: g.status }, 502);
    const full = await g.json(), am = { ...(full.app_metadata || {}) }; delete am.travel_type;
    const r = await fetch(base(env) + '/auth/v1/admin/users/' + u.id, { method: 'PUT', headers: hdr(env, { 'Content-Type': 'application/json' }), body: JSON.stringify({ app_metadata: { ...am, travel_type: null } }) });
    if (!r.ok) return json(req, { error: 'auth', status: r.status }, 502);
    return json(req, { ok: true });
  }
  if (p === '/me/travel-type' && req.method === 'POST') {
    const u = await me(req, env); if (!u) return json(req, { error: 'login' }, 401);
    let b = {}; try { b = await req.json(); } catch (e) {}
    const mbti = String(b.mbti || '').toUpperCase();
    if (!/^[EI][SN][TF][JP]$/.test(mbti)) return json(req, { error: 'bad_mbti' }, 400);
    const type = (mbti[0] === 'E' ? 'A' : 'R') + (mbti[1] === 'S' ? 'C' : 'N') + (mbti[3] === 'J' ? 'J' : 'F');
    const g = await fetch(base(env) + '/auth/v1/admin/users/' + u.id, { headers: hdr(env) });
    if (!g.ok) return json(req, { error: 'auth', status: g.status }, 502);
    const full = await g.json();
    const travel_type = { mbti, type, at: new Date().toISOString().slice(0, 10) };
    const r = await fetch(base(env) + '/auth/v1/admin/users/' + u.id, { method: 'PUT', headers: hdr(env, { 'Content-Type': 'application/json' }), body: JSON.stringify({ app_metadata: { ...(full.app_metadata || {}), travel_type } }) });
    if (!r.ok) return json(req, { error: 'auth', status: r.status }, 502);
    return json(req, { ok: true, travel_type });
  }
  // 2026-12-14 관리자: 회원 목록(가입 방식·가입일·마지막 로그인·관리자 여부). 이메일은 보내지 않는다.
  if (p === '/admin/members' && req.method === 'GET') {
    const u = await me(req, env); if (!u || !u.admin) return json(req, { error: 'forbidden' }, 403);
    const r = await fetch(base(env) + '/auth/v1/admin/users?page=1&per_page=500', { headers: hdr(env) });
    if (!r.ok) return json(req, { error: 'auth', status: r.status }, 502);
    const list = ((await r.json()).users || []).map(x => {
      const a = x.app_metadata || {}, m = x.user_metadata || {};
      return { id: x.id.slice(0, 8), name: String(a.nick || m.name || m.full_name || m.nickname || '여행자').slice(0, 30), provider: a.provider || 'kakao', providers: a.providers || [a.provider || 'kakao'],
        joined: x.created_at || null, last: x.last_sign_in_at || null, admin: a.story_admin === true, host: a.moim_host === true, me: x.id === u.id };
    }).sort((a, b) => (b.joined || '').localeCompare(a.joined || ''));
    return json(req, { data: list });
  }
  // 2026-12-14 K링크 여행기록 계정 저장: 비공개 Storage 버킷 'klink' 의 <회원id>.json (회원 본인만, 비밀 키로 이 Worker 가 읽고 쓴다)
  if (p === '/klink/state') {
    const u = await me(req, env); if (!u) return json(req, { error: 'login' }, 401);
    const obj = base(env) + '/storage/v1/object/klink/' + u.id + '.json';
    if (req.method === 'GET') {
      const r = await fetch(obj, { headers: hdr(env) });
      if (!r.ok) return json(req, { data: null });
      let d = null; try { d = await r.json(); } catch (e) {}
      return json(req, { data: d }, 200, { 'Cache-Control': 'no-store' });
    }
    if (req.method === 'PUT') {
      const raw = await req.text();
      if (raw.length > 200000) return json(req, { error: 'too_large' }, 413);
      let d; try { d = JSON.parse(raw); } catch (e) { return json(req, { error: 'bad_json' }, 400); }
      if (!d || d.v !== 3 || !Array.isArray(d.saved) || d.saved.length > 400) return json(req, { error: 'bad_state' }, 400);
      const put = () => fetch(obj, { method: 'POST', headers: hdr(env, { 'Content-Type': 'application/json', 'x-upsert': 'true' }), body: raw });
      let r = await put();
      if (r.status === 404 || r.status === 400) {   // 버킷이 아직 없으면 비공개로 만든다(처음 한 번)
        await fetch(base(env) + '/storage/v1/bucket', { method: 'POST', headers: hdr(env, { 'Content-Type': 'application/json' }), body: JSON.stringify({ id: 'klink', name: 'klink', public: false, file_size_limit: 262144 }) });
        r = await put();
      }
      return r.ok ? json(req, { ok: true }) : json(req, { error: 'storage', status: r.status }, 502);
    }
    if (req.method === 'DELETE') {
      await fetch(base(env) + '/storage/v1/object/klink', { method: 'DELETE', headers: hdr(env, { 'Content-Type': 'application/json' }), body: JSON.stringify({ prefixes: [u.id + '.json'] }) });
      await kpDrop(env, u.id, (await kpList(env, u.id)).map(f => f.name));   // '여행 기록 모두 지우기' → 나만의 여행 사진도
      return json(req, { ok: true });
    }
  }
  const kp = /^\/klink\/photo(?:\/([A-Za-z0-9]{8}))?$/.exec(p);
  if (kp) {
    const u = await me(req, env); if (!u) return json(req, { error: 'login' }, 401);
    if (!kp[1] && req.method === 'POST') {
      if (Date.now() < KP_FROM && !u.admin) return json(req, { error: 'not_yet', from: '2026-12-30' }, 403);
      const ct = (req.headers.get('Content-Type') || '').split(';')[0];
      if (!['image/jpeg', 'image/webp'].includes(ct)) return json(req, { error: 'type' }, 415);
      const buf = await req.arrayBuffer(), h = new Uint8Array(buf.slice(0, 12));
      if (!buf.byteLength || buf.byteLength > MAX_PHOTO) return json(req, { error: 'too_large' }, 413);
      if (!(ct === 'image/jpeg' ? h[0] === 0xFF && h[1] === 0xD8 && h[2] === 0xFF : h[0] === 0x52 && h[1] === 0x49 && h[8] === 0x57 && h[9] === 0x45)) return json(req, { error: 'type' }, 415);
      const L = await kpList(env, u.id), day = new Date(Date.now() - 864e5).toISOString();
      if (L.length >= KP_MAX) return json(req, { error: 'full' }, 409);
      if (L.filter(f => (f.created_at || '') > day).length >= KP_DAY) return json(req, { error: 'rate_limited' }, 429);
      const id = newId(), put = () => fetch(kpObj(env, u.id + '/' + id), { method: 'POST', headers: hdr(env, { 'Content-Type': ct }), body: buf });
      let r = await put();
      if (r.status === 404 || r.status === 400) {   // 버킷이 아직 없으면 비공개로 만든다(처음 한 번)
        await fetch(base(env) + '/storage/v1/bucket', { method: 'POST', headers: hdr(env, { 'Content-Type': 'application/json' }), body: JSON.stringify({ id: 'klink-photos', name: 'klink-photos', public: false, file_size_limit: MAX_PHOTO, allowed_mime_types: ['image/jpeg', 'image/webp'] }) });
        r = await put();
      }
      return r.ok ? json(req, { id }, 201) : json(req, { error: 'storage', status: r.status }, 502);
    }
    if (kp[1] && req.method === 'GET') {
      const r = await fetch(kpObj(env, u.id + '/' + kp[1]), { headers: hdr(env) });
      if (!r.ok) return json(req, { error: 'not_found' }, 404);
      return new Response(r.body, { status: 200, headers: { ...cors(req), 'Content-Type': r.headers.get('content-type') === 'image/webp' ? 'image/webp' : 'image/jpeg', 'Cache-Control': 'private, max-age=31536000, immutable', 'X-Content-Type-Options': 'nosniff', 'X-Robots-Tag': 'noindex, noimageindex' } });
    }
    if (kp[1] && req.method === 'DELETE') { await kpDrop(env, u.id, [kp[1]]); return json(req, { ok: true }); }
    return json(req, { error: 'method' }, 405);
  }
  if (p === '/me' && req.method === 'GET') {
    const u = await me(req, env); if (!u) return json(req, { error: 'login' }, 401);
    return json(req, { user: u });
  }

  // 목록: 최신순, 지역 필터, before(created_at)로 다음 쪽
  if (p === '/stories' && req.method === 'GET') {
    const viewer = await me(req, env);   // 12-09: 보기는 누구나
    const q = [`select=${LIST_COLS}`, 'status=eq.public', 'order=created_at.desc', 'limit=20'];
    const region = url.searchParams.get('region'); if (region && /^[a-z0-9-]{2,30}$/.test(region)) q.push('region=eq.' + region);
    const before = url.searchParams.get('before'); if (before && !isNaN(Date.parse(before))) q.push('created_at=lt.' + encodeURIComponent(new Date(before).toISOString()));
    if (url.searchParams.get('mine')) {
      if (!viewer) return json(req, { error: 'login' }, 401);
      q[1] = 'user_id=eq.' + viewer.id; q.push('status=neq.deleted');
    } else if (url.searchParams.get('pending')) {
      if (!viewer || !viewer.admin) return json(req, { error: 'forbidden' }, 403);
      q[1] = 'status=eq.pending'; q[2] = 'order=created_at.asc'; q[3] = 'limit=50';
    }
    const r = await sb(env, 'stories?' + q.join('&'));
    if (!r.ok) return json(req, { error: 'db', status: r.status }, 502);
    return json(req, { data: noPic(await r.json(), viewer) }, 200, { 'Cache-Control': 'no-store' });
  }

  // 사진 올리기 (이미 브라우저에서 줄인 JPEG/WebP)
  if (p === '/stories/photo' && req.method === 'POST') {
    const u = await me(req, env); if (!u) return json(req, { error: 'login' }, 401);
    const ct = (req.headers.get('Content-Type') || '').split(';')[0];
    if (!['image/jpeg', 'image/webp'].includes(ct)) return json(req, { error: 'type' }, 415);
    const buf = await req.arrayBuffer();
    if (!buf.byteLength || buf.byteLength > MAX_PHOTO) return json(req, { error: 'too_large' }, 413);
    const day = new Date().toISOString().slice(0, 10);
    const lr = await fetch(base(env) + '/storage/v1/object/list/stories', { method: 'POST', headers: hdr(env, { 'Content-Type': 'application/json' }), body: JSON.stringify({ prefix: `${u.id}/${day}`, limit: PHOTO_DAY_LIMIT + 1 }) });
    if (lr.ok && (await lr.json()).length >= PHOTO_DAY_LIMIT) return json(req, { error: 'rate_limited' }, 429);
    const path = `${u.id}/${day}/${newId()}.${ct === 'image/webp' ? 'webp' : 'jpg'}`;
    const r = await fetch(base(env) + '/storage/v1/object/stories/' + path, { method: 'POST', headers: hdr(env, { 'Content-Type': ct, 'Cache-Control': 'max-age=31536000' }), body: buf });
    if (!r.ok) return json(req, { error: 'storage', status: r.status }, 502);
    return json(req, { url: base(env) + '/storage/v1/object/public/stories/' + path }, 201);
  }

  // 글쓰기 (검수 대기로 저장 → 대표가 공개)
  if (p === '/stories' && req.method === 'POST') {
    const u = await me(req, env); if (!u) return json(req, { error: 'login' }, 401);
    if (u.need_nick) return json(req, { error: 'need_nick' }, 400);   // 구글 회원은 닉네임을 정한 뒤 글쓰기(실명 노출 방지)
    const raw = await req.text(); if (raw.length > 30000) return json(req, { error: 'too_large' }, 413);
    let b; try { b = JSON.parse(raw); } catch (e) { return json(req, { error: 'bad_json' }, 400); }
    const title = clean(b.title, 60), body = clean(b.body, 8000), region = /^[a-z0-9-]{2,30}$/.test(b.region || '') ? b.region : /^t:[가-힣A-Za-z0-9·\- ]{1,20}$/.test(b.region || '') ? b.region : null;   // 2026-12-14 목록에 없는 지역은 t:이름
    if (title.length < 2 || body.length < 20) return json(req, { error: 'short' }, 400);
    const pre = base(env) + '/storage/v1/object/public/stories/' + u.id + '/';
    const photos = Array.isArray(b.photos) ? b.photos.filter(x => typeof x === 'string' && x.startsWith(pre) && x.length < 300).slice(0, 5) : [];
    const since = new Date(Date.now() - 864e5).toISOString();
    if (await countSince(env, `stories?select=id&user_id=eq.${u.id}&created_at=gte.${encodeURIComponent(since)}`) >= POST_DAY_LIMIT) return json(req, { error: 'rate_limited' }, 429);
    for (let i = 0; i < 4; i++) {
      const id = newId();
      const r = await sb(env, 'stories', { method: 'POST', headers: { Prefer: 'return=minimal' }, body: JSON.stringify({ id, user_id: u.id, author: u.name, author_pic: u.pic, title, region, body, photos, status: u.admin ? 'public' : 'pending' }) });
      if (r.ok) return json(req, { id, status: u.admin ? 'public' : 'pending' }, 201);
      if (r.status !== 409) return json(req, { error: 'db', status: r.status }, 502);
    }
    return json(req, { error: 'id_collision' }, 503);
  }

  const m = /^\/stories\/([A-Za-z0-9]{8})$/.exec(p);
  if (m && req.method === 'GET') {
    const u = await me(req, env);   // 공개 글은 누구나, 검수 중·반려 글은 글쓴이와 검수자만
    const r = await sb(env, `stories?select=${LIST_COLS},body,user_id&id=eq.${m[1]}&status=neq.deleted`);
    if (!r.ok) return json(req, { error: 'db', status: r.status }, 502);
    const d = (await r.json())[0];
    const mine = !!(d && u && u.id === d.user_id);
    if (!d || (d.status !== 'public' && !mine && !(u && u.admin))) return json(req, { error: 'not_found' }, 404);
    if (d.status === 'public' && url.searchParams.get('view') === '1') { await sb(env, 'rpc/story_view', { method: 'POST', body: JSON.stringify({ p_id: m[1] }) }); d.views += 1; }
    d.mine = mine; d.can_review = !!(u && u.admin); delete d.user_id; noPic([d], u);
    return json(req, { data: d }, 200, { 'Cache-Control': 'no-store' });
  }
  // 내 글 지우기(숨김 처리: status=deleted, 데이터는 남김)
  if (m && req.method === 'DELETE') {
    const u = await me(req, env); if (!u) return json(req, { error: 'login' }, 401);
    const r = await sb(env, `stories?id=eq.${m[1]}&user_id=eq.${u.id}`, { method: 'PATCH', headers: { Prefer: 'return=representation' }, body: JSON.stringify({ status: 'deleted', updated_at: new Date().toISOString() }) });
    if (!r.ok) return json(req, { error: 'db', status: r.status }, 502);
    return (await r.json()).length ? json(req, { ok: true }) : json(req, { error: 'not_found' }, 404);
  }
  // 내 글 고치기
  if (m && req.method === 'PATCH') {
    const u = await me(req, env); if (!u) return json(req, { error: 'login' }, 401);
    const raw = await req.text(); if (raw.length > 30000) return json(req, { error: 'too_large' }, 413);
    let b; try { b = JSON.parse(raw); } catch (e) { return json(req, { error: 'bad_json' }, 400); }
    const title = clean(b.title, 60), body = clean(b.body, 8000), region = /^[a-z0-9-]{2,30}$/.test(b.region || '') ? b.region : /^t:[가-힣A-Za-z0-9·\- ]{1,20}$/.test(b.region || '') ? b.region : null;   // 2026-12-14 목록에 없는 지역은 t:이름
    if (title.length < 2 || body.length < 20) return json(req, { error: 'short' }, 400);
    const pre = base(env) + '/storage/v1/object/public/stories/' + u.id + '/';
    const photos = Array.isArray(b.photos) ? b.photos.filter(x => typeof x === 'string' && x.startsWith(pre) && x.length < 300).slice(0, 5) : [];
    const r = await sb(env, `stories?id=eq.${m[1]}&user_id=eq.${u.id}&status=neq.deleted`, { method: 'PATCH', headers: { Prefer: 'return=representation' }, body: JSON.stringify({ title, region, body, photos, author: u.name, author_pic: u.pic, status: u.admin ? 'public' : 'pending', updated_at: new Date().toISOString() }) });
    if (!r.ok) return json(req, { error: 'db', status: r.status }, 502);
    return (await r.json()).length ? json(req, { ok: true, id: m[1], status: u.admin ? 'public' : 'pending' }) : json(req, { error: 'not_found' }, 404);
  }
  // 검수: 대표만 공개·반려
  const rv = /^\/stories\/([A-Za-z0-9]{8})\/review$/.exec(p);
  if (rv && req.method === 'POST') {
    const u = await me(req, env); if (!u || !u.admin) return json(req, { error: 'forbidden' }, 403);
    let b = {}; try { b = await req.json(); } catch (e) {}
    const st = b.action === 'approve' ? 'public' : b.action === 'reject' ? 'rejected' : null;
    if (!st) return json(req, { error: 'bad_action' }, 400);
    const r = await sb(env, `stories?id=eq.${rv[1]}&status=neq.deleted`, { method: 'PATCH', headers: { Prefer: 'return=representation' }, body: JSON.stringify({ status: st, updated_at: new Date().toISOString() }) });
    if (!r.ok) return json(req, { error: 'db', status: r.status }, 502);
    return (await r.json()).length ? json(req, { ok: true, status: st }) : json(req, { error: 'not_found' }, 404);
  }
  // 탈퇴: 내 글·사진을 지우고 계정을 지운다 (되돌릴 수 없음)
  if (p === '/me' && req.method === 'DELETE') {
    const u = await me(req, env); if (!u) return json(req, { error: 'login' }, 401);
    let b = {}; try { b = await req.json(); } catch (e) {}
    if (b.confirm !== '탈퇴') return json(req, { error: 'confirm' }, 400);
    try { await moimDrop(env, sb, u.id); } catch (e) { return json(req, { error: 'moim' }, 502); }   // 모임 참석·대화, 내가 연 모임방(moim.js). 지우지 못하면 계정도 남겨 두고 다시 하게 한다
    // 사진: stories/<user>/<날짜>/<파일>
    const ls = async prefix => { const r = await fetch(base(env) + '/storage/v1/object/list/stories', { method: 'POST', headers: hdr(env, { 'Content-Type': 'application/json' }), body: JSON.stringify({ prefix, limit: 1000 }) }); return r.ok ? r.json() : []; };
    const paths = [];
    for (const d of await ls(u.id)) { if (d && d.name && !d.id) for (const f of await ls(`${u.id}/${d.name}`)) if (f && f.name) paths.push(`${u.id}/${d.name}/${f.name}`); }
    for (let i = 0; i < paths.length; i += 100) await fetch(base(env) + '/storage/v1/object/stories', { method: 'DELETE', headers: hdr(env, { 'Content-Type': 'application/json' }), body: JSON.stringify({ prefixes: paths.slice(i, i + 100) }) });
    const r1 = await sb(env, `stories?user_id=eq.${u.id}`, { method: 'DELETE' });
    if (!r1.ok) return json(req, { error: 'db', status: r1.status }, 502);
    await fetch(base(env) + '/storage/v1/object/klink', { method: 'DELETE', headers: hdr(env, { 'Content-Type': 'application/json' }), body: JSON.stringify({ prefixes: [u.id + '.json'] }) });   // K링크 계정 기록도 지움
    await kpDrop(env, u.id, (await kpList(env, u.id)).map(f => f.name));   // 나만의 여행 사진도 지움
    const r2 = await fetch(base(env) + '/auth/v1/admin/users/' + u.id, { method: 'DELETE', headers: hdr(env) });
    if (!r2.ok) return json(req, { error: 'auth', status: r2.status }, 502);
    return json(req, { ok: true, photos: paths.length });
  }
  return null;
}
