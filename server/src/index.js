// 모임 서버 (moim.aroundtool.com 전용, 2026-12-30). 어라운드툴 서버(aroundtool-api)와 따로 돈다.
// 로그인만 같은 Supabase 를 쓰고, 회원·동의·모임·정지는 모두 moim_ 표에 따로 둔다. 판단은 SQL 함수(sql/moim.sql), 넣는 값 검사는 여기서 한다.
const VER = '2026-12-30';                         // 약관·처리방침 날짜. 바꾸면 회원에게 다시 동의를 받는다
const HOME = 'https://moim.aroundtool.com', LOCAL = /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/;
const KINDS = ['여행', '커피', '독서', '운동', '문화'], MARKS = ['좋았어요', '보통이에요', '아쉬워요'], REPS = ['다쳤어요', '술을 권해요', '불쾌한 말과 행동', '영업이나 종교', '다른 일'];
const ABC = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789';
const rid = n => [...crypto.getRandomValues(new Uint8Array(n))].map(x => ABC[x % ABC.length]).join('');
const line = (v, n) => [...(typeof v === 'string' ? v : '').replace(/[\u0000-\u001f\u007f<>]/g, ' ').replace(/\s+/g, ' ').trim()].slice(0, n).join('');
const para = (v, n) => [...(typeof v === 'string' ? v : '').replace(/\r\n?/g, '\n').replace(/[\u0000-\u0009\u000b-\u001f\u007f]/g, '').replace(/\n{3,}/g, '\n\n').trim()].slice(0, n).join('');
// 술 모임 막기: '예술·미술·기술'처럼 다른 뜻으로 쓰는 말은 뺀다
export const boozy = s => /술|맥주|소주|와인|막걸리|위스키|칵테일|하이볼|사케|포차|호프집|이자카야|펍|주점|양조장|브루어리/.test(s.replace(/\s/g, '').replace(/(예|기|미|마|저|무|수|시|전|상|서|진|구|요|학|인)술/g, ''));
const BOSS = /(운영자|관리자|어라운드툴|aroundtool|admin)/i;
export const badName = (s, boss) => (!/^[가-힣A-Za-z0-9_ ]{1,12}$/.test(s) || (!boss && s.length < 2) ? 'name' : !boss && BOSS.test(s.replace(/\s/g, '')) ? 'reserved' : '');

const cors = req => { const o = req.headers.get('Origin') || ''; return { 'Access-Control-Allow-Origin': LOCAL.test(o) ? o : HOME, 'Access-Control-Allow-Methods': 'GET,POST,OPTIONS', 'Access-Control-Allow-Headers': 'Content-Type, Authorization', 'Access-Control-Max-Age': '86400', Vary: 'Origin' }; };
const json = (req, b, status = 200) => new Response(JSON.stringify(b), { status, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', ...cors(req) } });
const base = env => env.SUPABASE_URL.replace(/\/+$/, '').replace(/\/rest\/v1$/, '');
const hd = env => ({ apikey: env.SUPABASE_SECRET_KEY, Authorization: 'Bearer ' + env.SUPABASE_SECRET_KEY, 'Content-Type': 'application/json' });
async function call(env, fn, p) { const r = await fetch(base(env) + '/rest/v1/rpc/' + fn, { method: 'POST', headers: hd(env), body: JSON.stringify({ p }) }); if (!r.ok) throw new Error(fn + ' ' + r.status); return r.json(); }
async function sha(s) { return [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))].map(x => x.toString(16).padStart(2, '0')).join(''); }

async function who(req, env) {
  const a = req.headers.get('Authorization') || ''; if (!/^Bearer [\w.-]{20,}$/.test(a)) return null;
  const r = await fetch(base(env) + '/auth/v1/user', { headers: { apikey: env.SUPABASE_SECRET_KEY, Authorization: a } }); if (!r.ok) return null;
  const u = await r.json(); if (!u || !u.id) return null;
  const ids = (u.identities || []).filter(x => x && x.provider && x.id).map(x => x.provider + '|' + x.id).sort(); if (!ids.length) return null;
  const am = u.app_metadata || {};
  return { uid: u.id, keys: await Promise.all(ids.map(x => sha('moim|' + x + '|' + (env.MOIM_SALT || '')))), boss: am.story_admin === true, made: Date.parse(u.created_at) || 0, plain: !am.nick && !am.travel_type };
}
// 모임 때문에 처음 만들어진 로그인 계정이고 어라운드툴에 남긴 것이 없으면, 탈퇴할 때 계정도 지운다. 조금이라도 애매하면 남긴다
async function dropLogin(env, u) {
  if (!u.plain) return; const H = hd(env);
  const s = await fetch(base(env) + '/rest/v1/stories?user_id=eq.' + u.uid + '&select=id&limit=1', { headers: H }); if (!s.ok || (await s.json()).length) return;
  const k = await fetch(base(env) + '/storage/v1/object/list/klink', { method: 'POST', headers: H, body: JSON.stringify({ prefix: '', search: u.uid, limit: 1 }) }); if (!k.ok || (await k.json()).length) return;
  await fetch(base(env) + '/auth/v1/admin/users/' + u.uid, { method: 'DELETE', headers: H });
}

export function readMeet(b, env, now = Date.now()) {
  const m = { kind: b.kind, title: line(b.title, 30), desc: para(b.desc, 200), area: line(b.area, 20), addr: line(b.addr, 80), fee: line(b.fee, 20), seats: Math.round(+b.seats) || 0, hours: Math.round(+b.hours) || 2, steps: (Array.isArray(b.steps) ? b.steps : []).map(x => line(x, 24)).filter(Boolean).slice(0, 3) };
  if (!KINDS.includes(m.kind)) return 'kind';
  if (m.kind === '운동' && env.SPORT !== 'on') return 'sport';
  if (m.title.length < 2) return 'title'; if (m.area.length < 2) return 'area'; if (m.addr.length < 2) return 'addr';
  if (!/^\d{4}-\d{2}-\d{2}$/.test(b.date || '') || !/^([01]\d|2[0-3]):[0-5]\d$/.test(b.time || '')) return 'date';
  const t = Date.parse(b.date + 'T' + b.time + ':00+09:00'); if (isNaN(t) || new Date(t + 324e5).toISOString().slice(0, 10) !== b.date) return 'date';
  if (t < now + 36e5) return 'soon'; if (t > now + 120 * 864e5) return 'far';
  if (m.hours < 1 || m.hours > 4) return 'hours';
  const [h, mi] = b.time.split(':').map(Number); if (h < 7 || h * 60 + mi + m.hours * 60 > 21 * 60) return 'night';
  if (m.seats < 3 || m.seats > 10) return 'seats';
  if ([m.title, m.desc, m.area, m.addr, m.fee, ...m.steps].some(boozy)) return 'alcohol';
  return { ...m, starts: new Date(t).toISOString() };
}

async function handle(req, env) {
  const url = new URL(req.url), p = url.pathname.replace(/\/+$/, ''), M = req.method, no = (e, s = 400, x) => json(req, { error: e, ...(x || {}) }, s);
  if (M === 'OPTIONS') return new Response(null, { status: 204, headers: cors(req) });
  if (p === '' || p === '/health') return json(req, { ok: true, service: 'moim-api' });
  const go = /^\/auth\/(kakao|google)$/.exec(p);
  if (go && M === 'GET') { const to = url.searchParams.get('to') || HOME + '/'; let o; try { o = new URL(to).origin; } catch (e) { return no('bad_to'); } if (o !== HOME && !LOCAL.test(o)) return no('bad_to'); return Response.redirect(base(env) + '/auth/v1/authorize?provider=' + go[1] + '&redirect_to=' + encodeURIComponent(to), 302); }
  let b = {};
  if (M === 'POST') {
    const o = req.headers.get('Origin') || ''; if (o && o !== HOME && !LOCAL.test(o)) return no('origin', 403);
    const raw = await req.text(); if (raw.length > 8000) return no('too_large', 413); if (raw) { try { b = JSON.parse(raw); } catch (e) { return no('bad_json'); } } if (!b || typeof b !== 'object' || Array.isArray(b)) return no('bad_json');
  } else if (M !== 'GET') return no('method', 405);
  if (p === '/auth/refresh' && M === 'POST') {
    if (typeof b.refresh_token !== 'string' || b.refresh_token.length > 200) return no('bad_token');
    const r = await fetch(base(env) + '/auth/v1/token?grant_type=refresh_token', { method: 'POST', headers: { apikey: env.SUPABASE_SECRET_KEY, 'Content-Type': 'application/json' }, body: JSON.stringify({ refresh_token: b.refresh_token }) });
    if (!r.ok) return no('expired', 401); const t = await r.json(); return json(req, { access_token: t.access_token, refresh_token: t.refresh_token, expires_at: t.expires_at });
  }
  const u = await who(req, env), my = u ? await call(env, 'moim_me', { keys: u.keys }) : null, mb = my && my.member, boss = !!(u && u.boss && mb), host = boss || !!(mb && mb.role === 'host');
  const give = r => (r && r.error ? no(r.error, { not_found: 404, forbidden: 403, full: 409, closed: 409, past: 409, out: 403, slow: 429, blocked: 403 }[r.error] || 400) : json(req, r));
  const one = /^\/meets\/([A-Za-z0-9]{8})(?:\/(join|leave|run|talk|review))?$/.exec(p), id = one && one[1], act = one && one[2];

  if (M === 'GET') {
    if (p === '/meets') return json(req, await call(env, 'moim_list', { me: mb ? mb.id : null }));
    if (one && !act) return give(await call(env, 'moim_open', { id, me: mb ? mb.id : null, boss }));
    if (p === '/me') { if (!u) return no('login', 401); const { member: x, ...rest } = my; return json(req, { ...rest, ver: VER, member: x && { id: x.id, name: x.name, ig: x.ig, host, boss, again: x.ver !== VER } }); }
    if (one && act === 'talk') { if (!mb) return no('login', 401); return give(await call(env, 'moim_talk', { id, me: mb.id, boss })); }
    if (p === '/admin') return boss ? json(req, await call(env, 'moim_admin', {})) : no('forbidden', 403);
    return no('not_found', 404);
  }
  if (!u) return no('login', 401);
  if (p === '/signup') {
    if (mb) return no('already', 409); if (my.blocked) return no('blocked', 403, my.blocked);
    if (b.age !== true || b.terms !== true || b.privacy !== true) return no('agree');
    const name = line(b.name, 20), bad = badName(name, u.boss); if (bad) return no(bad);
    return give(await call(env, 'moim_signup', { id: rid(10), keys: u.keys, name, ver: VER, fresh: u.plain && Date.now() - u.made < 18e5 }));
  }
  if (!mb) return no('signup', 403);
  // 정지 중에도 할 수 있는 일: 신고, 탈퇴
  if (p === '/report') { const kind = b.kind, t = para(b.t, 500); if (!REPS.includes(kind)) return no('kind'); return give(await call(env, 'moim_report', { id: /^[A-Za-z0-9]{8}$/.test(b.id || '') ? b.id : null, me: mb.id, kind, t })); }
  if (p === '/quit') { if (b.confirm !== true) return no('confirm'); const r = await call(env, 'moim_quit', { me: mb.id }); if (mb.fresh) try { await dropLogin(env, u); } catch (e) {} return give(r); }
  if (my.blocked) return no('blocked', 403, my.blocked);
  if (p === '/agree') return b.terms === true && b.privacy === true ? give(await call(env, 'moim_agree', { me: mb.id, ver: VER })) : no('agree');
  if (mb.ver !== VER) return no('again', 403);
  if (p === '/name') { const name = line(b.name, 20), bad = badName(name, u.boss); return bad ? no(bad) : give(await call(env, 'moim_name', { me: mb.id, name })); }
  if (p === '/apply') { const ig = String(b.ig || '').trim().replace(/^@/, '').toLowerCase(); if (!/^[a-z0-9._]{2,30}$/.test(ig)) return no('ig'); if (b.rules !== true) return no('agree'); if (host) return no('already', 409); if (my.came < 2 || my.warns > 0) return no('came', 403); return give(await call(env, 'moim_apply', { me: mb.id, ig, code: rid(6).toUpperCase() })); }
  if (p === '/meets') { if (!host) return no('forbidden', 403); const m = readMeet(b, env); return typeof m === 'string' ? no(m) : give(await call(env, 'moim_make', { ...m, id: rid(8), me: mb.id, max: boss ? 30 : 5 })); }
  if (one) {
    if (act === 'join') { const need = ['dry', 'tell', 'care'], pl = (Array.isArray(b.pledged) ? b.pledged : []).filter(x => [...need, 'body'].includes(x)); if (!need.every(x => pl.includes(x))) return no('pledge'); return give(await call(env, 'moim_join', { id, me: mb.id, pledged: pl, ver: VER })); }
    if (act === 'leave') return give(await call(env, 'moim_leave', { id, me: mb.id }));
    if (act === 'run') return give(await call(env, 'moim_run', { id, me: mb.id, boss, do: String(b.do || ''), who: String(b.who || '') }));
    if (act === 'review') { if (!MARKS.includes(b.mark)) return no('mark'); return give(await call(env, 'moim_review', { id, me: mb.id, mark: b.mark, t: line(b.t, 100) })); }
    if (act === 'talk') { const x = { id, me: mb.id, boss }; if (Number.isSafeInteger(b.erase)) x.erase = b.erase; else if (Number.isSafeInteger(b.flag)) x.flag = b.flag; else { x.t = para(b.t, 500); if (!x.t) return no('empty'); } return give(await call(env, 'moim_talk', x)); }
  }
  if (p === '/admin') {
    if (!boss) return no('forbidden', 403); const x = {};
    if (b.apply) { x.apply = String(b.apply); x.ok = b.ok === true; } else if (['warn', 'stop', 'ban', 'clear'].includes(b.act)) { x.act = b.act; x.who = String(b.who || ''); x.why = line(b.why, 60) || '운영자 확인'; if (x.who === mb.id) return no('self'); } else if (Number.isSafeInteger(b.done)) x.done = b.done; else return no('bad');
    return give(await call(env, 'moim_admin', x));
  }
  return no('not_found', 404);
}
export default {
  async fetch(req, env) { try { return await handle(req, env); } catch (e) { console.log(String(e && e.message)); return json(req, { error: 'server' }, 502); } },
  async scheduled(ev, env) { await call(env, 'moim_clean', {}); }
};
