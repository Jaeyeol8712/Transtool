// 여행 이야기 모임 (2026-12-29 대표): 모임방을 두고 그 안에서 정모를 연다. 소통은 카카오톡이 아니라 모임방 '대화'에서 한다.
//   누가  보기: 누구나 / 모임방·정모 열기: 대표(story_admin)와, 대표가 권한을 준 모임장(app_metadata.moim_host) / 참석·대화: 로그인한 회원
//   GET    /moim                 모임방 목록
//   GET    /moim/:id[?v=N]       모임방. 바뀐 게 없으면 {v}만. 자세한 장소는 그 정모에 참석하는 사람만, 대화와 닉네임은 그 모임방 사람만
//   POST   /moim                 {name, desc, meet}        모임방 만들기(+첫 정모)
//   PATCH  /moim/:id             {name, desc, st}          모임방 고치기 / 목록에서 내리기(off)·올리기(on)
//   DELETE /moim/:id                                       모임방을 대화까지 지운다(되돌릴 수 없음)
//   POST   /moim/:id/meet        {id?, topic, date, ...}   정모 열기·고치기, {id, st} 만 보내면 모집 마감(full)·다시 모집(on)·취소(off)
//   POST   /moim/:id/join|leave  {meet}                    참석·참석 취소
//   POST   /moim/:id/talk        {t}                       대화 쓰기      /erase {i} 지우기   /report {i} 신고
//   POST   /moim/:id/out         {p}                       모임장: 내보내기 (다시 참석할 수 없음)
//   POST   /moim/:id/extra       {meet, n}                 모임장: 사이트 밖에서 오기로 한 사람 수
//   POST   /admin/host           {id, on}                  대표: 모임장 권한 주기·거두기
// 저장: Supabase trips 표의 data 칸, data.co='moim'. 그래서 /trips/:id 로는 열리지 않고, 주간 백업에도 들어가지 않으며, co.js 도 건드리지 않는다.
//       표 한 줄은 2만 바이트까지다(size.js). 최근 대화는 모임방 줄에 두고, 넘치면 오래된 대화를 '지난 대화' 줄(co='moimt', rm=모임방)로 옮긴다(shrink).
//       모임방의 pg 에 그 줄들의 {id, 첫 번호 a, 끝 번호 b, 개수 n}, pv 는 지난 대화가 고쳐진 횟수. 정모는 자리가 다 차도 들어가는 만큼만 열 수 있다(ROOM_MS).
//       저장은 v 가 그대로일 때만 되므로 둘이 동시에 눌러도 서로 지우지 않는다. 1년 동안 아무도 안 쓰면 api-maintain.yml 이 지운다.
//       회원이 탈퇴하면 참석·대화를 바로 지우고, 그 회원이 연 모임방도 지운다(moimDrop). 회원 식별값은 밖으로 내보내지 않는다.
// 처리방침 7일 전 공지(12-29)에 맞춰 2027-01-06 0시(한국)부터 참석·대화·권한 주기가 된다. 그 전에는 대표만(시험용)
import { jb, LIM } from './size.js';
const ABC = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789';
const ROOMS = 5, ROOMS_ADMIN = 40, MEETS = 40, TALKS = 300, SHOW = 60, TXT = 500, BANS = 40;
const ROOM_MS = 12500, PP = 150, PAGE_LIM = 15000;   // 정모가 쓸 자리, 참석자 한 명 자리, 지난 대화 한 줄(이름이 길어질 여유를 남김)
const rid = n => [...crypto.getRandomValues(new Uint8Array(n))].map(x => ABC[x % ABC.length]).join('');
const from = env => Date.parse(env.MOIM_FROM || '2027-01-06T00:00:00+09:00');
const cut = (s, n) => [...s].slice(0, n).join('');
const line = (v, n) => cut((typeof v === 'string' ? v : '').replace(/[\u0000-\u001f\u007f<>]/g, ' ').replace(/\s+/g, ' ').trim(), n);
const para = (v, n) => cut((typeof v === 'string' ? v : '').replace(/\r\n?/g, '\n').replace(/[\u0000-\u0009\u000b-\u001f\u007f]/g, '').replace(/\n{3,}/g, '\n\n').trim(), n);
const at = m => Date.parse(`${m.dt}T${m.tm}:00+09:00`), end = m => at(m) + m.hr * 36e5;
const isDay = s => { if (!/^\d{4}-\d{2}-\d{2}$/.test(s)) return false; const d = new Date(s + 'T00:00:00Z'); return !isNaN(d) && d.toISOString().slice(0, 10) === s; };

const can = (u, d) => !!u && (u.admin || (u.host && d.own === u.id));
const isIn = (d, u) => !!u && !d.ban.includes(u.id) && d.ms.some(m => m.pp.some(x => x.u === u.id));
const left = m => Math.max(0, m.sz - m.pp.length - m.ex);
const nameOf = u => (u.admin ? '어라운드툴' : cut(u.name, 12));

function pickMeet(b, old, u) {
  const m = { id: old ? old.id : rid(6), tp: line(b.topic, 40), dt: String(b.date || ''), tm: String(b.time || ''), hr: +b.hours || 2, pl: line(b.place, 20), ad: line(b.addr, 80), sz: Math.round(+b.seats) || 0,
    tk: (Array.isArray(b.talks) ? b.talks : []).map(x => line(x, 40)).filter(Boolean).slice(0, 5), fe: line(b.fee, 30), st: old ? old.st : 'on', ex: old ? old.ex : 0, pp: old ? old.pp : [{ u: u.id, n: nameOf(u), at: new Date().toISOString() }] };
  if (m.tp.length < 2) return 'topic';
  if (!isDay(m.dt)) return 'date';
  if (!/^([01]\d|2[0-3]):[0-5]\d$/.test(m.tm)) return 'time';
  if ((!old || at(old) !== at(m)) && at(m) < Date.now()) return 'past';
  if (at(m) > Date.now() + 366 * 864e5) return 'far';
  if (!(m.hr >= 1 && m.hr <= 8)) return 'hours';
  if (m.pl.length < 2) return 'place';
  if (!(m.sz >= 2 && m.sz <= 20)) return 'seats';
  if (m.sz < m.pp.length + m.ex) return 'seats_less';
  return m;
}

const talkN = d => d.pg.reduce((a, g) => a + g.n, 0) + d.tl.length;
async function out(id, d, u, H, env, past) {
  const manage = can(u, d), member = isIn(d, u), uid = u && u.id, P = {}, pp = async x => (P[x] ||= await pid(H, id, x));
  const seen = d.ms.filter(m => manage || m.st !== 'off' || m.pp.some(x => x.u === uid)).sort((a, b) => at(a) - at(b));
  const o = { id, v: d.v, name: d.nm, desc: d.ds, host: d.hn, st: d.st, manage, member, open: Date.now() >= from(env) || !!(u && u.admin), from: new Date(from(env) + 324e5).toISOString().slice(0, 10), meets: [] };
  for (const m of seen) {
    const me = !!uid && m.pp.some(x => x.u === uid) && !d.ban.includes(uid);
    const r = { id: m.id, topic: m.tp, date: m.dt, time: m.tm, hours: m.hr, place: m.pl, seats: m.sz, n: m.pp.length + m.ex, left: left(m), talks: m.tk, fee: m.fe, st: m.st, past: end(m) < Date.now(), me };
    if (me || manage) r.addr = m.ad;
    if (manage) r.extra = m.ex;
    if (member || manage) { r.people = []; for (const x of m.pp) r.people.push({ n: x.n, ...(x.u === uid ? { me: true } : {}), ...(x.u === d.own ? { host: true } : {}), ...(manage && x.u !== d.own ? { p: await pp(x.u) } : {}) }); }
    o.meets.push(r);
  }
  if (member || manage) {
    const t = past ? [...past, ...d.tl] : d.tl.slice(-SHOW);
    o.last = d.tn; o.pv = d.pv; o.more = past ? 0 : talkN(d) - t.length;
    o.talk = t.filter(x => manage || x.u === uid || x.rp.length < 2).map(x => ({ i: x.i, n: x.n, t: x.t, at: x.at, ...(x.u === uid ? { me: true } : {}), ...(x.u === d.own ? { host: true } : {}), ...(manage && x.rp.length ? { rep: x.rp.length } : {}) }));
  }
  return o;
}
const pid = async (H, id, uid) => (await H.sha(uid + '|' + id + '|moim')).slice(0, 12);

const ROOM = 'moim', PAGE = 'moimt', Q = 'data->>co=eq.moim';
const whole = d => { if (d.co === ROOM) { d.pg ||= []; d.pv ||= 0; } return d; };
async function load(env, sb, id, co = ROOM) {
  const r = await sb(env, `trips?id=eq.${id}&data->>co=eq.${co}&select=data`); if (!r.ok) throw new Error('db ' + r.status);
  const x = (await r.json())[0]; return x ? whole(x.data) : null;
}
async function save(env, sb, id, d, co = ROOM) {
  const was = d.v; d.v = was + 1;
  const r = await sb(env, `trips?id=eq.${id}&data->>co=eq.${co}&data->>v=eq.${was}`, { method: 'PATCH', headers: { Prefer: 'return=representation' }, body: JSON.stringify({ data: d, last_viewed_at: new Date().toISOString() }) });
  if (!r.ok) throw new Error('db ' + r.status);
  return (await r.json()).length > 0;
}
const drop = async (env, sb, q) => { const r = await sb(env, 'trips?' + q, { method: 'DELETE' }); if (!r.ok) throw new Error('db ' + r.status); };
const dropPage = (env, sb, id) => drop(env, sb, `id=eq.${id}&data->>co=eq.${PAGE}`);
// 모임방을 지울 때는 지난 대화 줄부터 지운다(중간에 멈춰도 남의 글이 떠돌지 않고, 다시 누르면 이어서 지워진다)
const dropRoom = async (env, sb, id) => { await drop(env, sb, `data->>co=eq.${PAGE}&data->>rm=eq.${id}`); await drop(env, sb, `id=eq.${id}&${Q}`); };
// 지난 대화: 방에 적힌 끝 번호(b)까지만 진짜다. 그 뒤는 방 저장이 밀렸을 때 남은 것이라 보지 않는다
const inPage = (g, x) => x.i >= g.a && x.i <= g.b;
async function past(env, sb, d) {
  if (!d.pg.length) return [];
  const r = await sb(env, `trips?id=in.(${d.pg.map(g => g.id).join(',')})&data->>co=eq.${PAGE}&select=id,data`); if (!r.ok) throw new Error('db ' + r.status);
  const q = Object.fromEntries((await r.json()).map(x => [x.id, x.data.tl])); return d.pg.flatMap(g => (q[g.id] || []).filter(x => inPage(g, x)));
}
// 넘치면 오래된 대화를 지난 대화로 옮긴다. 묶음을 먼저 저장하고 방을 저장하므로 글이 사라지지 않는다. 새로 만든 묶음의 id 를 돌려준다(방 저장이 밀리면 지운다)
const hash = async t => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(t)))].map(x => x.toString(16).padStart(2, '0')).join('').slice(0, 32);
async function shrink(env, sb, id, d) {
  let n = jb(d) + 4, made = null;
  if (n > LIM && d.tl.length > 1) {
    const base = n - jb(d.tl), goal = base + (LIM - base) * .4, mv = [];
    while (n > goal && d.tl.length > 1) { const x = d.tl.shift(); n -= jb(x) + 4; mv.push(x); }
    const g = d.pg[d.pg.length - 1], q = g && await load(env, sb, g.id, PAGE), b = mv[mv.length - 1].i;
    // b 뒤의 글은 덮어쓰지 않는다: 같은 순간 다른 사람이 더 많이 옮겨 둔 것일 수 있다. g.b 와 b 사이는 mv 가 전부다(거기 없으면 그새 지운 글)
    if (q) q.tl = [...q.tl.filter(x => inPage(g, x)), ...mv, ...q.tl.filter(x => x.i > b)];
    if (q && jb(q) <= PAGE_LIM && await save(env, sb, g.id, q, PAGE)) { g.b = b; g.n = q.tl.filter(x => inPage(g, x)).length; }
    else {
      made = rid(8); const r = await sb(env, 'trips', { method: 'POST', headers: { Prefer: 'return=minimal' }, body: JSON.stringify({ id: made, data: { co: PAGE, rm: id, v: 1, tl: mv }, ip_hash: await hash('moim|' + made), last_viewed_at: new Date().toISOString() }) });
      if (!r.ok) throw new Error('db ' + r.status);
      d.pg.push({ id: made, a: mv[0].i, b, n: mv.length });
    }
  }
  while (talkN(d) > TALKS && d.pg.length) await dropPage(env, sb, d.pg.shift().id);
  return made;
}
const put = async (env, sb, id, d) => { const made = await shrink(env, sb, id, d); if (await save(env, sb, id, d)) return true; if (made) await dropPage(env, sb, made); return false; };
// 정모가 쓸 자리: 앞으로 할 정모는 자리가 다 찼을 때로 센다. 넘치면 가장 오래된 지난 정모부터 덜어 내고, 그래도 넘치면 더 열 수 없다
const over = m => end(m) < Date.now(), weigh = ms => ms.reduce((a, m) => a + 11 + jb({ ...m, pp: [] }) + Math.max(jb(m.pp), over(m) ? 0 : m.sz * PP), 0);
function roomy(d) { while (weigh(d.ms) > ROOM_MS) { const i = d.ms.findIndex(over); if (i < 0) return false; d.ms.splice(i, 1); } return true; }

export async function moim(req, env, url, p, H) {
  const { json, sb, sha, me } = H, M = req.method, NS = { 'Cache-Control': 'no-store' };
  const no = (error, status, more) => json(req, { error, ...(more || {}) }, status, NS);
  const g = /^\/moim(?:\/([A-Za-z0-9]{8})(?:\/(meet|join|leave|talk|erase|report|out|extra))?)?$/.exec(p);
  if (!g && p !== '/admin/host') return null;
  const id = g && g[1], act = g && g[2];
  try {
    // 누구에게나 같은 목록(?pub=1): 회원을 확인하지 않고, 브라우저가 잠깐 보관해 다시 열 때 바로 보인다
    const pub = M === 'GET' && !id && g && url.searchParams.get('pub') === '1', who = pub ? null : me(req, env);
    // 볼 때는 회원 확인과 읽기를 같이 시작한다(차례로 하면 그만큼 늦다)
    const early = M === 'GET' && g && !act ? (id ? load(env, sb, id) : sb(env, `trips?${Q}&select=id,v:data->v,own:data->own,hn:data->hn,nm:data->nm,ds:data->ds,st:data->st,ms:data->ms,tn:data->tn,ban:data->ban&order=created_at.asc&limit=100`)) : null;
    if (early) early.catch(() => 0);
    const u = await who;
    let b = {};
    if (M !== 'GET') {
      if (!u) return no('login', 401);
      const raw = await req.text(); if (raw.length > 8000) return no('too_large', 413);
      if (raw) { try { b = JSON.parse(raw); } catch (e) { return no('bad_json', 400); } }
      if (!b || typeof b !== 'object' || Array.isArray(b)) return no('bad_json', 400);
    }
    const started = Date.now() >= from(env) || !!(u && u.admin);

    if (p === '/admin/host') {
      if (M !== 'POST') return no('method', 405);
      if (!u.admin) return no('forbidden', 403);
      if (Date.now() < from(env)) return no('not_yet', 403);   // 회원 계정에 새 표시를 저장하는 일이라 공지한 날부터
      if (!/^[0-9a-f]{8}$/.test(String(b.id || ''))) return no('bad_id', 400);
      const base = env.SUPABASE_URL.replace(/\/+$/, '').replace(/\/rest\/v1$/, '') + '/auth/v1/admin/users', hd = { apikey: env.SUPABASE_SECRET_KEY, Authorization: 'Bearer ' + env.SUPABASE_SECRET_KEY };
      const r = await fetch(base + '?page=1&per_page=500', { headers: hd }); if (!r.ok) return no('auth', 502);
      const f = ((await r.json()).users || []).filter(x => String(x.id).startsWith(b.id));
      if (f.length !== 1) return no('not_found', 404);
      const w = await fetch(base + '/' + f[0].id, { method: 'PUT', headers: { ...hd, 'Content-Type': 'application/json' }, body: JSON.stringify({ app_metadata: { ...(f[0].app_metadata || {}), moim_host: b.on === true } }) });
      return w.ok ? json(req, { ok: true, on: b.on === true }, 200, NS) : no('auth', 502);
    }

    if (!id) {
      if (M === 'GET') {
        const r = await early;
        if (!r.ok) return no('db', 502);
        const rows = (await r.json()).filter(d => d.st === 'on' || can(u, d) || isIn(d, u)).map(d => {
          const live = d.ms.filter(m => m.st !== 'off' && end(m) >= Date.now()).sort((a, c) => at(a) - at(c)), m = live.find(x => x.st === 'on' && left(x)) || live[0], mem = isIn(d, u);
          return { id: d.id, name: d.nm, desc: d.ds, host: d.hn, st: d.st, manage: can(u, d), member: mem, ...(mem || can(u, d) ? { last: d.tn } : {}),
            next: m ? { id: m.id, topic: m.tp, date: m.dt, time: m.tm, place: m.pl, seats: m.sz, n: m.pp.length + m.ex, left: left(m), st: m.st, me: !!u && m.pp.some(x => x.u === u.id) } : null };
        });
        return json(req, { data: rows, open: started, from: new Date(from(env) + 324e5).toISOString().slice(0, 10), can: !!(u && (u.admin || u.host)), admin: !!(u && u.admin), ...(pub ? { t: Date.now() } : {}) }, 200, pub ? { 'Cache-Control': 'public, max-age=30' } : NS);
      }
      if (M !== 'POST') return no('method', 405);
      if (!u.admin && !u.host) return no('forbidden', 403);
      if (!started) return no('not_yet', 403);
      if (u.need_nick) return no('need_nick', 400);
      const nm = line(b.name, 20), ds = line(b.desc, 60); if (nm.length < 2) return no('name', 400);
      const mine = await sb(env, `trips?${Q}&data->>own=eq.${u.id}&select=id`); if (!mine.ok) return no('db', 502);
      if ((await mine.json()).length >= (u.admin ? ROOMS_ADMIN : ROOMS)) return no('too_many', 409);
      const m = b.meet ? pickMeet(b.meet, null, u) : null; if (typeof m === 'string') return no(m, 400);
      const d = { co: 'moim', v: 1, own: u.id, hn: nameOf(u), nm, ds, st: 'on', ms: m ? [m] : [], tn: 0, tl: [], pg: [], pv: 0, ban: [] };
      for (let i = 0; i < 4; i++) {
        const nid = rid(8), r = await sb(env, 'trips', { method: 'POST', headers: { Prefer: 'return=minimal' }, body: JSON.stringify({ id: nid, data: d, ip_hash: await sha('moim|' + nid), last_viewed_at: new Date().toISOString() }) });
        if (r.ok) return json(req, { data: await out(nid, d, u, H, env) }, 201, NS);
        if (r.status !== 409) return no('db', 502);
      }
      return no('busy', 503);
    }

    if (M === 'GET') {
      if (act) return no('method', 405);
      const d = await early;
      if (!d || (d.st !== 'on' && !can(u, d) && !isIn(d, u))) return no('not_found', 404);
      if (+url.searchParams.get('v') === d.v) return json(req, { v: d.v }, 200, NS);
      return json(req, { data: await out(id, d, u, H, env, url.searchParams.get('all') === '1' && (can(u, d) || isIn(d, u)) ? await past(env, sb, d) : null) }, 200, NS);
    }
    // 고치는 일: 읽고 → 바꾸고 → 그 사이 바뀌지 않았을 때만 저장. 바뀌었으면 처음부터 다시
    const SAME = {};
    const change = async fn => { try {
      for (let i = 0; i < 7; i++) {
        if (i) await new Promise(f => setTimeout(f, 15 + Math.random() * 60 * i));   // 여럿이 한꺼번에 누르면 조금씩 엇갈리게
        const d = await load(env, sb, id); if (!d || (d.st !== 'on' && !can(u, d) && !isIn(d, u))) return no('not_found', 404);
        const r = await fn(d); if (r && r !== SAME) return r;
        if (r === SAME || await put(env, sb, id, d)) return json(req, { data: await out(id, d, u, H, env) }, 200, NS);
      }
      return no('busy', 503);
    } catch (e) { return no('db', 502); } };
    const boss = fn => change(d => (can(u, d) ? fn(d) : no('forbidden', 403)));
    const meet = d => d.ms.find(m => m.id === b.meet);

    if (!act) {
      if (M === 'PATCH') return boss(d => {
        if (b.name !== undefined) { const nm = line(b.name, 20); if (nm.length < 2) return no('name', 400); d.nm = nm; }
        if (b.desc !== undefined) d.ds = line(b.desc, 60);
        if (b.st === 'on' || b.st === 'off') d.st = b.st;
      });
      if (M === 'DELETE') {
        const d = await load(env, sb, id); if (!d) return json(req, { ok: true }, 200, NS);
        if (!can(u, d)) return no('forbidden', 403);
        await dropRoom(env, sb, id); return json(req, { ok: true }, 200, NS);
      }
      return no('method', 405);
    }
    if (M !== 'POST') return no('method', 405);

    if (act === 'meet') return boss(d => {
      const old = b.id ? d.ms.find(m => m.id === b.id) : null; if (b.id && !old) return no('not_found', 404);
      if (old && b.topic === undefined) { if (!['on', 'full', 'off'].includes(b.st)) return no('bad_st', 400); old.st = b.st; return; }
      const m = pickMeet(b, old, u); if (typeof m === 'string') return no(m, 400);
      if (old) { d.ms[d.ms.indexOf(old)] = m; if (!roomy(d)) return no('too_many', 409); }
      else { if (d.ms.filter(x => end(x) >= Date.now()).length >= 12) return no('too_many', 409); d.ms.push(m); d.ms = d.ms.sort((a, c) => at(a) - at(c)).slice(-MEETS); if (!roomy(d)) return no('too_many', 409); d.st = 'on'; }
    });
    if (act === 'extra') return boss(d => { const m = meet(d); if (!m) return no('not_found', 404); m.ex = Math.max(0, Math.min(m.sz - m.pp.length, Math.round(+b.n) || 0)); });
    if (act === 'out') return boss(async d => {
      for (const x of d.ms.flatMap(m => m.pp)) if (x.u !== d.own && await pid(H, id, x.u) === b.p) { d.ms.forEach(m => { if (end(m) >= Date.now()) m.pp = m.pp.filter(y => y.u !== x.u); }); if (!d.ban.includes(x.u)) d.ban = [...d.ban, x.u].slice(-BANS); return; }
      return no('not_found', 404);
    });

    if (!started) return no('not_yet', 403);
    if (u.need_nick) return no('need_nick', 400);
    if (act === 'join') {
      if (b.ok !== true) return no('confirm', 400);   // 만 19세 이상이고 약속을 읽었다는 확인
      return change(d => {
        const m = meet(d); if (!m || m.st === 'off') return no('not_found', 404);
        if (d.ban.includes(u.id)) return no('banned', 403);
        if (m.pp.some(x => x.u === u.id)) return SAME;
        if (at(m) < Date.now()) return no('past', 409);
        if (m.st !== 'on' || d.st !== 'on') return no('closed', 409);
        if (!left(m)) return no('full', 409);
        m.pp.push({ u: u.id, n: nameOf(u), at: new Date().toISOString() });
      });
    }
    if (act === 'leave') return change(d => { const m = meet(d); if (!m) return no('not_found', 404); if (!m.pp.some(x => x.u === u.id)) return SAME; m.pp = m.pp.filter(x => x.u !== u.id); });
    const guest = fn => change(d => (can(u, d) || isIn(d, u) ? fn(d) : no('forbidden', 403)));
    if (act === 'talk') return guest(d => {
      const t = para(b.t, TXT); if (!t) return no('empty', 400);
      if (d.tl.filter(x => x.u === u.id && x.at > Date.now() - 6e5).length >= 20) return no('rate_limited', 429);
      d.tn += 1; d.tl.push({ i: d.tn, u: u.id, n: nameOf(u), t, at: Date.now(), rp: [] });
    });
    // 글 하나 고치기: 모임방에 있으면 거기서, 오래된 글이면 지난 대화 줄에서. fn 은 GONE(지우기)·SAME(그대로)·거절 답을 주거나, 고쳤으면 아무것도 주지 않는다
    const GONE = {}; let left1 = -1;   // 지난 대화 줄을 이미 고쳤으면 거기 남은 글 수(방 저장이 밀려 다시 올 때 두 번 고치지 않게)
    const one = (miss, fn) => guest(async d => {
      const n = d.tl.findIndex(x => x.i === b.i);
      if (n >= 0) { const r = fn(d.tl[n], d); if (r !== GONE) return r; d.tl.splice(n, 1); return; }
      const g = d.pg.find(y => inPage(y, { i: b.i })); if (!g) return miss;
      for (let k = 0; left1 < 0; k++) {
        if (k > 5) return no('busy', 503);
        const q = await load(env, sb, g.id, PAGE), j = q ? q.tl.findIndex(x => x.i === b.i) : -1; if (j < 0) return miss;
        const r = fn(q.tl[j], d); if (r === GONE) q.tl.splice(j, 1); else if (r) return r;
        if (await save(env, sb, g.id, q, PAGE)) left1 = q.tl.filter(x => inPage(g, x)).length;
      }
      g.n = left1; d.pv += 1;
    });
    if (act === 'erase') return one(SAME, (x, d) => (x.u !== u.id && !can(u, d) ? no('forbidden', 403) : GONE));
    if (act === 'report') return one(no('not_found', 404), x => { if (x.u === u.id || x.rp.includes(u.id) || x.rp.length >= 5) return SAME; x.rp.push(u.id); });
    return no('method', 405);
  } catch (e) { return no('db', 502); }
}

// 모임방 줄마다 room, 지난 대화 줄마다 page 를 부른다. false 를 주면 다시 읽어 한 번 더
async function each(env, sb, uid, room, page) {
  for (const [co, fn] of [[ROOM, room], [PAGE, page]]) {
    const r = await sb(env, `trips?data->>co=eq.${co}&select=id,data`); if (!r.ok) throw new Error('db ' + r.status);
    for (const row of await r.json()) {
      if (!JSON.stringify(row.data).includes(uid)) continue;
      let ok = false;
      for (let i = 0; i < 6 && !ok; i++) { const d = i ? await load(env, sb, row.id, co) : whole(row.data); ok = !d || await fn(row.id, d); }
      if (!ok) throw new Error('busy');
    }
  }
}
// 탈퇴: 그 회원이 연 모임방은 통째로, 나머지 방에서는 참석·대화·신고·내보낸 기록을 지운다
const forget = (d, uid) => { d.tl = d.tl.filter(x => x.u !== uid); d.tl.forEach(x => { x.rp = x.rp.filter(y => y !== uid); }); };
export const moimDrop = (env, sb, uid) => each(env, sb, uid, async (id, d) => {
  if (d.own === uid) { await dropRoom(env, sb, id); return true; }
  d.ms.forEach(m => { m.pp = m.pp.filter(x => x.u !== uid); });
  d.ban = d.ban.filter(x => x !== uid); forget(d, uid); return save(env, sb, id, d);
}, (id, d) => { forget(d, uid); return save(env, sb, id, d, PAGE); });
// 닉네임을 바꾸면 모임방에 보이는 이름도 같이 바꾼다
export const moimNick = (env, sb, uid, nick) => {
  const re = a => a.forEach(x => { if (x.u === uid && x.n !== '어라운드툴') x.n = nick; });
  return each(env, sb, uid, (id, d) => { d.ms.forEach(m => re(m.pp)); re(d.tl); if (d.own === uid && d.hn !== '어라운드툴') d.hn = nick; return put(env, sb, id, d); },
    (id, d) => { re(d.tl); return save(env, sb, id, d, PAGE); });
};
