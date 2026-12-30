// 여행 이야기 모임(workers/api/src/moim.js)과 같이 고치기(co.js) 서버 시험. 진짜 서버 없이 Supabase 를 흉내 내어 돌린다.
//   node scripts/test/moim_check.mjs            권한·비공개·동시에 누르기·탈퇴 시험
//   node scripts/test/moim_check.mjs --serve 8799 [--open]   화면 시험용 가짜 서버(이용자는 토큰으로 고름)
import http from 'node:http';
globalThis.caches ||= { default: { match: async () => null, put: async () => {} } };
const ENV = { SUPABASE_URL: 'https://fake.supabase.test', SUPABASE_SECRET_KEY: 'k', MOIM_ON: 'on' };
const OPEN = { ...ENV, MOIM_FROM: '2026-01-01T00:00:00+09:00' }, LATER = { ...ENV, MOIM_FROM: '2999-01-01T00:00:00+09:00' };
const U = {}, T = {}, DB = new Map(); let slow = 0;
function user(key, name, app = {}) { const id = [...key.padEnd(8, '0')].map(c => (c.charCodeAt(0) % 16).toString(16)).join('') + '-0000-4000-8000-' + String(Object.keys(U).length).padStart(12, '0'); U[id] = { id, created_at: '2026-12-01T00:00:00Z', app_metadata: { provider: 'kakao', ...app }, user_metadata: { name } }; T[key] = 'tok-' + key.padEnd(24, 'x'); U[id].tok = T[key]; U[key] = undefined; delete U[key]; return id; }
const real = globalThis.fetch, J = (b, s = 200, h = {}) => new Response(s === 204 ? null : JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', ...h } });
const dig = (row, k) => { if (!k.includes('->')) return row[k]; const [c, ...r] = k.split(/->>?/); return r.reduce((o, x) => (o == null ? o : o[x]), row[c]); };
// jsonb 가 표에서 차지하는 크기(Postgres pg_column_size 와 같은 셈). 실제 표는 2만 바이트를 넘으면 400 으로 거절한다 → 가짜 표도 똑같이
const pgSize = root => {
  let o = 0; const pad = () => { o = (o + 3) & ~3; }, len = s => Buffer.byteLength(s);
  const num = n => { if (!n) return 6; const [i, f = ''] = String(Math.abs(n)).split('.'); return 6 + 2 * ((i === '0' ? 0 : Math.ceil(i.length / 4)) + Math.ceil(f.length / 4)); };
  const put = v => { if (typeof v === 'string') o += len(v); else if (typeof v === 'number') { pad(); o += num(v); } else if (v && typeof v === 'object') { pad(); if (Array.isArray(v)) { o += 4 + 4 * v.length; v.forEach(put); } else { const k = Object.keys(v).sort((a, b) => len(a) - len(b) || (a < b ? -1 : 1)); o += 4 + 8 * k.length; k.forEach(x => { o += len(x); }); k.forEach(x => put(v[x])); } } };
  put(root); return o + 4;
};
let strict = true, broken = false, hook = null; const TOO = () => J({ code: '23514', message: 'violates check constraint "trips_data_check"' }, 400);
async function supa(url, init = {}) {
  const u = new URL(url), m = init.method || 'GET', p = u.pathname; if (slow) await new Promise(r => setTimeout(r, Math.random() * slow));
  if (p === '/auth/v1/user') { const x = Object.values(U).find(v => 'Bearer ' + v.tok === init.headers.Authorization); return x ? J(x) : J({}, 401); }
  if (p === '/auth/v1/admin/users') return J({ users: Object.values(U) });
  const a = /^\/auth\/v1\/admin\/users\/(.+)$/.exec(p);
  if (a) { const x = U[a[1]]; if (!x) return J({}, 404); if (m === 'PUT') x.app_metadata = JSON.parse(init.body).app_metadata; if (m === 'DELETE') delete U[a[1]]; return J(x); }
  if (p === '/rest/v1/rpc/trip_view') { const r = DB.get(JSON.parse(init.body).p_id); return J(r ? r.data : null); }
  if (p === '/rest/v1/trips') {
    if (broken && m === 'PATCH') return J({}, 500);
    if (hook && m === 'PATCH') await hook(JSON.parse(init.body).data);
    if (m === 'POST') { const r = JSON.parse(init.body); if (!/^[A-Za-z0-9]{8}$/.test(r.id)) return J({}, 400); if (DB.has(r.id)) return J({}, 409); if (strict && pgSize(r.data) > 20000) return TOO(); DB.set(r.id, { created_at: new Date().toISOString(), ...r, data: structuredClone(r.data) }); return J(null, 201); }
    let rows = [...DB.values()];
    for (const [k, v] of u.searchParams) if (!['select', 'order', 'limit'].includes(k)) { const [, op, x] = /^(eq|gte|in)\.(.*)$/s.exec(v) || []; if (!op) throw new Error('모르는 조건 ' + k + v); const L = op === 'in' ? x.slice(1, -1).split(',') : 0; rows = rows.filter(r => (L ? L.includes(String(dig(r, k))) : op === 'eq' ? String(dig(r, k)) === x : String(dig(r, k)) >= x)); }
    if (m === 'HEAD') return new Response(null, { headers: { 'content-range': '*/' + rows.length } });
    if (m === 'DELETE') { rows.forEach(r => DB.delete(r.id)); return J([]); }
    if (m === 'PATCH') { const b = JSON.parse(init.body); if (strict && b.data && pgSize(b.data) > 20000) return TOO(); rows.forEach(r => Object.assign(r, structuredClone(b))); return J(rows.map(r => ({ id: r.id }))); }
    const sel = (u.searchParams.get('select') || '*').split(',').map(s => { const [al, k] = s.includes(':') ? s.split(':') : [s, s]; return [al, k]; });
    return J(structuredClone(rows.map(r => Object.fromEntries(sel.map(([al, k]) => [al, dig(r, k)])))));
  }
  return J([]);
}
globalThis.fetch = (u, i) => (String(u.url || u).startsWith(ENV.SUPABASE_URL) ? supa(String(u.url || u), i) : real(u, i));
const W = (await import('../../workers/api/src/index.js')).default, { jb, LIM } = await import('../../workers/api/src/size.js');
const call = async (env, who, m, path, body, origin = 'https://www.aroundtool.com') => { const h = { Origin: origin }; if (who) h.Authorization = 'Bearer ' + T[who]; const r = await W.fetch(new Request('https://api.test' + path, { method: m, headers: h, body: body === undefined ? undefined : JSON.stringify(body) }), env); const t = await r.text(); let j = {}; try { j = JSON.parse(t); } catch (e) {} j._s = r.status; j._t = t; return j; };
const day = n => new Date(Date.now() + 9 * 36e5 + n * 864e5).toISOString().slice(0, 10);

user('boss', 'Owner Real', { story_admin: true, nick: '떠몽대표' }); for (const [k, n] of [['mina', '미나'], ['jun', '준'], ['sora', '소라'], ['dal', '달이'], ['byul', '별이'], ['hana', '하나'], ['host', '여행반장']]) user(k, n); user('goog', 'Real Name', { provider: 'google' }); user('fake', '어라운\u200b드 툴'); user('fak2', '운영자');
const idOf = k => Object.values(U).find(x => x.tok === T[k]).id;

if (process.argv.includes('--serve')) {
  const port = +process.argv[process.argv.indexOf('--serve') + 1] || 8799, env = process.argv.includes('--open') ? OPEN : ENV;
  http.createServer(async (q, s) => {
    const c = []; for await (const x of q) c.push(x);
    if (q.url === '/__users') { s.writeHead(200, { 'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/json' }); return s.end(JSON.stringify(T)); }
    const r = await W.fetch(new Request('http://localhost:' + port + q.url, { method: q.method, headers: q.headers, body: ['GET', 'HEAD'].includes(q.method) ? undefined : Buffer.concat(c) }), env);
    s.writeHead(r.status, Object.fromEntries(r.headers)); s.end(Buffer.from(await r.arrayBuffer()));
  }).listen(port, () => console.log('가짜 서버 ' + port));
} else {
  let ok = 0; const bad = []; const t = (n, c) => { c ? ok++ : bad.push(n); };
  const M = { topic: '2027년 연차, 어디에 쓰세요?', date: day(10), time: '19:30', hours: 2, place: '서울 종로', addr: '종로 어느 카페 2층', seats: 4, talks: ['올해 제일 좋았던 여행', '내년에 가고 싶은 곳'], fee: '찻값만 각자 내요' };
  let r = await call(OPEN, null, 'GET', '/moim'); t('빈 목록', r._s === 200 && r.data.length === 0 && r.can === false);
  r = await call(OPEN, null, 'POST', '/moim', { name: '몰래', meet: M }); t('비회원은 못 연다', r._s === 401);
  r = await call(OPEN, 'mina', 'POST', '/moim', { name: '몰래', meet: M }); t('회원은 못 연다', r._s === 403);
  r = await call(OPEN, 'boss', 'POST', '/moim', { name: '몰래', meet: M }, 'https://evil.example'); t('다른 사이트에서는 못 연다', r._s === 403);
  for (const [k, v, e] of [['topic', '', 'topic'], ['date', '2027-02-30', 'date'], ['date', '2020-01-01', 'past'], ['date', '2099-01-01', 'far'], ['time', '25:00', 'time'], ['place', '', 'place'], ['seats', 1, 'seats'], ['seats', 99, 'seats'], ['hours', 20, 'hours']]) { r = await call(OPEN, 'boss', 'POST', '/moim', { name: '연차로 떠나는 직장인', meet: { ...M, [k]: v } }); t('잘못 넣은 값 ' + k + ' ' + v, r._s === 400 && r.error === e); }
  r = await call(OPEN, 'boss', 'POST', '/moim', { name: '연차로 떠나는 <b>직장인</b>', desc: '하루 연차로 어디까지 갈까요?', meet: M }); const id = r.data.id, mid = r.data.meets[0].id;
  t('대표는 연다', r._s === 201 && /^[A-Za-z0-9]{8}$/.test(id) && r.data.host === '어라운드툴' && r.data.manage === true); t('이름에서 꺾쇠를 뺀다', !/[<>]/.test(r.data.name));
  t('모임장이 첫 참석자', r.data.meets[0].n === 1 && r.data.meets[0].left === 3);
  // 밖으로 새지 않는가
  r = await call(OPEN, null, 'GET', '/moim/' + id); t('방문자: 자세한 장소·이름·대화가 없다', r._s === 200 && !r._t.includes('어느 카페') && r.data.talk === undefined && r.data.meets[0].people === undefined && r.data.meets[0].addr === undefined);
  const leak = s => Object.keys(U).some(x => s.includes(x)) || /Real Name|Owner Real/.test(s);
  t('방문자: 회원 식별값이 없다', !leak(r._t)); r = await call(OPEN, null, 'GET', '/moim'); t('목록: 식별값·장소가 없다', r.data.length === 1 && !leak(r._t) && !r._t.includes('어느 카페'));
  r = await call(OPEN, null, 'GET', '/trips/' + id); t('일정 공유 주소로는 안 열린다', r._s === 404);
  r = await call(OPEN, null, 'POST', '/trips', { v: 1, saved: [], trip: {}, co: 'moim', own: 'x', nm: '가짜', ds: '', st: 'on', ms: [], tn: 0, tl: [], ban: [] }); t('일정 저장으로 가짜 모임방을 못 만든다', r._s === 201 && (await call(OPEN, null, 'GET', '/moim')).data.length === 1);
  // 여는 날 전
  r = await call(LATER, 'mina', 'POST', `/moim/${id}/join`, { meet: mid, ok: true }); t('공지한 날 전에는 참석을 안 받는다', r._s === 403 && r.error === 'not_yet');
  r = await call(LATER, 'boss', 'POST', `/moim/${id}/talk`, { t: '시험' }); t('대표는 미리 시험할 수 있다', r._s === 200 && r.data.talk.length === 1); await call(OPEN, 'boss', 'POST', `/moim/${id}/erase`, { i: 1 });
  r = await call(LATER, 'boss', 'POST', '/admin/host', { id: idOf('host').slice(0, 8), on: true }); t('공지한 날 전에는 권한을 못 준다', r.error === 'not_yet');
  r = await call(LATER, null, 'GET', '/moim'); t('여는 날을 알려 준다', r.open === false && r.from === '2998-12-31' || r.from === '2999-01-01');
  // 참석
  r = await call(OPEN, null, 'POST', `/moim/${id}/join`, { meet: mid, ok: true }); t('비회원은 참석 못 한다', r._s === 401);
  r = await call(OPEN, 'mina', 'POST', `/moim/${id}/join`, { meet: mid }); t('약속 확인이 없으면 안 된다', r.error === 'confirm');
  r = await call(OPEN, 'goog', 'POST', `/moim/${id}/join`, { meet: mid, ok: true }); t('구글 회원은 닉네임부터(실명 보호)', r.error === 'need_nick');
  for (const k of ['fake', 'fak2']) { r = await call(OPEN, k, 'GET', '/me'); t('운영자처럼 보이는 카카오 이름은 쓰지 않는다', r.user && r.user.name === '여행자' && !r.user.admin); }
  r = await call(OPEN, 'boss', 'GET', '/me'); t('대표 이름은 그대로', r.user.name === '떠몽대표' && r.user.admin === true);
  r = await call(OPEN, 'mina', 'GET', '/moim/' + id); t('참석 전 회원에게도 장소가 안 보인다', r.data.meets[0].addr === undefined && r.data.talk === undefined);
  r = await call(OPEN, 'mina', 'POST', `/moim/${id}/join`, { meet: mid, ok: true }); t('참석하면 장소·이름·대화가 보인다', r._s === 200 && r.data.meets[0].addr === M.addr && r.data.meets[0].people.length === 2 && Array.isArray(r.data.talk) && r.data.member === true);
  t('참석한 회원에게도 식별값은 없다', !leak(r._t) && r.data.meets[0].people.every(x => x.p === undefined));
  r = await call(OPEN, 'mina', 'POST', `/moim/${id}/join`, { meet: mid, ok: true }); t('두 번 눌러도 한 번', r.data.meets[0].n === 2);
  slow = 6; const four = await Promise.all(['jun', 'sora', 'dal', 'byul', 'hana'].map(k => call(OPEN, k, 'POST', `/moim/${id}/join`, { meet: mid, ok: true }))); slow = 0;
  t('동시에 눌러도 정원을 넘지 않는다', four.filter(x => x._s === 200).length === 2 && four.filter(x => x.error === 'full').length === 3); r = await call(OPEN, null, 'GET', '/moim/' + id); t('4/4명', r.data.meets[0].n === 4 && r.data.meets[0].left === 0);
  // 대화
  const inn = ['jun', 'sora', 'dal', 'byul', 'hana'].filter((k, i) => four[i]._s === 200), outn = ['jun', 'sora', 'dal', 'byul', 'hana'].filter((k, i) => four[i]._s !== 200);
  r = await call(OPEN, outn[0], 'POST', `/moim/${id}/talk`, { t: '들어가도 되나요' }); t('참석하지 않으면 대화를 못 쓴다', r._s === 403);
  r = await call(OPEN, 'mina', 'POST', `/moim/${id}/talk`, { t: '안녕하세요 <img src=x onerror=alert(1)>\n\n\n\n반가워요' }); t('대화 쓰기', r._s === 200 && r.data.talk.at(-1).n === '미나' && r.data.talk.at(-1).me === true && !/\n{3}/.test(r.data.talk.at(-1).t)); const i1 = r.data.talk.at(-1).i, v1 = r.data.v;
  r = await call(OPEN, 'mina', 'POST', `/moim/${id}/talk`, { t: '   ' }); t('빈 글은 안 된다', r.error === 'empty'); r = await call(OPEN, 'mina', 'POST', `/moim/${id}/talk`, { t: '가'.repeat(900) }); t('500자까지', [...r.data.talk.at(-1).t].length === 500);
  slow = 5; await Promise.all(inn.concat('mina').map((k, i) => call(OPEN, k, 'POST', `/moim/${id}/talk`, { t: '동시에 ' + i }))); slow = 0; r = await call(OPEN, 'mina', 'GET', '/moim/' + id); t('동시에 써도 하나도 안 사라진다', r.data.talk.filter(x => x.t.startsWith('동시에')).length === 3 && new Set(r.data.talk.map(x => x.i)).size === r.data.talk.length);
  r = await call(OPEN, 'mina', 'GET', `/moim/${id}?v=${r.data.v}`); t('바뀐 게 없으면 번호만', r.v > v1 && r.data === undefined);
  r = await call(OPEN, inn[0], 'POST', `/moim/${id}/erase`, { i: i1 }); t('남의 글은 못 지운다', r._s === 403); r = await call(OPEN, 'mina', 'POST', `/moim/${id}/erase`, { i: i1 }); t('내 글은 지운다', !r.data.talk.some(x => x.i === i1));
  r = await call(OPEN, inn[0], 'POST', `/moim/${id}/talk`, { t: '광고입니다' }); const ad = r.data.talk.at(-1).i; await call(OPEN, 'mina', 'POST', `/moim/${id}/report`, { i: ad }); await call(OPEN, 'mina', 'POST', `/moim/${id}/report`, { i: ad }); r = await call(OPEN, inn[1], 'GET', '/moim/' + id); t('신고 하나로는 안 가려진다(같은 사람이 두 번 눌러도)', r.data.talk.some(x => x.i === ad));
  r = await call(OPEN, inn[1], 'POST', `/moim/${id}/report`, { i: ad }); t('두 명이 신고하면 가려진다', !r.data.talk.some(x => x.i === ad)); r = await call(OPEN, 'boss', 'GET', '/moim/' + id); t('모임장에게는 신고 수와 함께 보인다', r.data.talk.find(x => x.i === ad).rep === 2);
  r = await call(OPEN, 'boss', 'POST', `/moim/${id}/erase`, { i: ad }); t('모임장은 지울 수 있다', !r.data.talk.some(x => x.i === ad));
  for (let i = 0; i < 25; i++) r = await call(OPEN, inn[1], 'POST', `/moim/${id}/talk`, { t: '도배 ' + i }); t('도배를 막는다', r._s === 429);
  // 모임장 일
  for (const [a, x] of [['meet', { id: mid, st: 'full' }], ['extra', { meet: mid, n: 1 }], ['out', { p: 'x' }]]) { r = await call(OPEN, 'mina', 'POST', `/moim/${id}/${a}`, x); t('회원은 못 한다: ' + a, r._s === 403); }
  r = await call(OPEN, 'mina', 'PATCH', '/moim/' + id, { name: '바꾸기' }); t('회원은 이름을 못 바꾼다', r._s === 403); r = await call(OPEN, 'mina', 'DELETE', '/moim/' + id); t('회원은 방을 못 지운다', r._s === 403);
  r = await call(OPEN, 'boss', 'POST', `/moim/${id}/meet`, { ...M, id: mid, seats: 3 }); t('온 사람보다 자리를 줄이지 못한다', r.error === 'seats_less'); r = await call(OPEN, 'boss', 'POST', `/moim/${id}/meet`, { ...M, id: mid, seats: 6, place: '서울 성수' }); t('고치기: 참석한 사람은 그대로', r.data.meets[0].n === 4 && r.data.meets[0].place === '서울 성수');
  r = await call(OPEN, 'boss', 'POST', `/moim/${id}/extra`, { meet: mid, n: 9 }); t('따로 오는 사람은 남은 자리까지만', r.data.meets[0].extra === 2 && r.data.meets[0].left === 0); await call(OPEN, 'boss', 'POST', `/moim/${id}/extra`, { meet: mid, n: 0 });
  await call(OPEN, 'boss', 'POST', `/moim/${id}/meet`, { id: mid, st: 'full' }); r = await call(OPEN, outn[0], 'POST', `/moim/${id}/join`, { meet: mid, ok: true }); t('모집 마감이면 못 들어온다', r.error === 'closed'); await call(OPEN, 'boss', 'POST', `/moim/${id}/meet`, { id: mid, st: 'on' });
  r = await call(OPEN, 'boss', 'GET', '/moim/' + id); const k = r.data.meets[0].people.find(x => x.n === '미나'); t('모임장에게만 내보내기 표가 있다', !!k.p && !leak(r._t));
  r = await call(OPEN, 'boss', 'POST', `/moim/${id}/out`, { p: k.p }); t('내보내기', r.data.meets[0].n === 3); r = await call(OPEN, 'mina', 'GET', '/moim/' + id); t('내보낸 사람은 대화를 못 본다', r.data.talk === undefined && r.data.meets[0].addr === undefined); r = await call(OPEN, 'mina', 'POST', `/moim/${id}/join`, { meet: mid, ok: true }); t('다시 들어오지 못한다', r.error === 'banned');
  // 모임장 권한
  r = await call(OPEN, 'mina', 'POST', '/admin/host', { id: idOf('host').slice(0, 8), on: true }); t('권한은 대표만 준다', r._s === 403);
  r = await call(OPEN, 'host', 'POST', '/moim', { name: '반장 모임', meet: M }); t('권한 전에는 못 연다', r._s === 403); r = await call(OPEN, 'boss', 'POST', '/admin/host', { id: idOf('host').slice(0, 8), on: true }); t('권한 주기', r.ok === true);
  r = await call(OPEN, 'host', 'POST', '/moim', { name: '반장 모임', meet: M }); const hid = r.data && r.data.id, hm = r.data && r.data.meets[0].id; t('모임장은 연다', r._s === 201 && r.data.host === '여행반장');
  r = await call(OPEN, 'host', 'POST', `/moim/${id}/meet`, { id: mid, st: 'off' }); t('모임장은 남의 방을 못 건드린다', r._s === 403); r = await call(OPEN, 'host', 'GET', '/moim/' + id); t('모임장도 남의 방 대화는 못 본다', r.data.talk === undefined && !r.data.manage);
  for (let i = 0; i < 6; i++) r = await call(OPEN, 'host', 'POST', '/moim', { name: '방 ' + i }); t('모임장은 방 다섯 개까지', r.error === 'too_many');
  await call(OPEN, 'boss', 'POST', '/admin/host', { id: idOf('host').slice(0, 8), on: false }); r = await call(OPEN, 'host', 'POST', `/moim/${hid}/meet`, { id: hm, st: 'full' }); t('권한을 거두면 바로 못 한다', r._s === 403);
  r = await call(OPEN, 'boss', 'POST', `/moim/${hid}/meet`, { id: hm, st: 'full' }); t('대표는 모든 방을 고친다', r._s === 200);
  // 닉네임·취소·내리기
  await call(OPEN, inn[0], 'POST', '/me/nick', { nick: '새이름' }); r = await call(OPEN, inn[1], 'GET', '/moim/' + id); t('닉네임을 바꾸면 모임방에도', r.data.meets[0].people.some(x => x.n === '새이름') && r.data.talk.some(x => x.n === '새이름'));
  await call(OPEN, 'boss', 'POST', `/moim/${id}/meet`, { id: mid, st: 'off' }); r = await call(OPEN, null, 'GET', '/moim/' + id); t('취소한 정모는 방문자에게 안 보인다', r.data.meets.length === 0); r = await call(OPEN, inn[0], 'GET', '/moim/' + id); t('참석하던 사람에게는 취소로 보인다', r.data.meets[0].st === 'off'); r = await call(OPEN, null, 'GET', '/moim'); t('목록에서는 다음 정모가 없다', r.data.find(x => x.id === id).next === null);
  await call(OPEN, 'boss', 'PATCH', '/moim/' + id, { st: 'off' }); r = await call(OPEN, null, 'GET', '/moim/' + id); t('내린 방은 안 열린다', r._s === 404); r = await call(OPEN, inn[0], 'GET', '/moim/' + id); t('참석하던 사람은 계속 본다', r._s === 200); await call(OPEN, 'boss', 'PATCH', '/moim/' + id, { st: 'on' });
  // 지난 정모
  const row = DB.get(id); row.data.ms[0].st = 'on'; row.data.ms[0].dt = day(-3); row.data.v++; r = await call(OPEN, outn[0], 'POST', `/moim/${id}/join`, { meet: mid, ok: true }); t('지난 정모에는 못 들어간다', r.error === 'past'); r = await call(OPEN, null, 'GET', '/moim'); t('지난 정모는 다음 정모가 아니다', r.data.find(x => x.id === id).next === null);
  // 탈퇴
  const gone = idOf(inn[0]); r = await call(OPEN, inn[0], 'DELETE', '/me', { confirm: '탈퇴' }); t('탈퇴하면 참석·대화가 모두 지워진다', r.ok === true && ![...DB.values()].some(x => JSON.stringify(x).includes(gone) || JSON.stringify(x).includes('새이름')));
  const hg = idOf('host'); r = await call(OPEN, 'host', 'DELETE', '/me', { confirm: '탈퇴' }); t('모임장이 탈퇴하면 그 모임방도 지워진다', ![...DB.values()].some(x => x.data.own === hg));
  r = await call(OPEN, 'boss', 'DELETE', '/moim/' + id); t('모임방 지우기', r.ok === true && !DB.has(id)); r = await call(OPEN, null, 'GET', '/moim/' + id); t('지운 방은 없다', r._s === 404);
  // 오래 이야기하는 방: 표 한 줄은 2만 바이트까지라 오래된 대화는 다른 줄로 옮겨 간다. 몇 개를 쓰든 저장되고, 순서가 맞고, 사라지거나 겹치지 않아야 한다
  const gone2 = [], now0 = Date.now; let skew = 0; Date.now = () => now0.call(Date) + skew; const later = min => { skew += min * 6e4; };
  const C = Array.from({ length: 80 }, (_, i) => 'c' + i); C.forEach((k, i) => user(k, '회원' + i));
  const mk = (o = {}) => ({ topic: '여행 이야기', date: day(30), time: '19:30', hours: 2, place: '서울', addr: '어느 카페', seats: 20, talks: [], fee: '', ...o });
  r = await call(OPEN, 'boss', 'POST', '/moim', { name: '오래 이야기', desc: '', meet: mk() }); const L = r.data.id, lm = r.data.meets[0].id;
  for (const k of C.slice(0, 6)) await call(OPEN, k, 'POST', `/moim/${L}/join`, { meet: lm, ok: true });
  const say = (k, x) => call(OPEN, k, 'POST', `/moim/${L}/talk`, { t: x }), all = async k => (await call(OPEN, k, 'GET', `/moim/${L}?all=1`)).data, pages = () => [...DB.values()].filter(x => x.data.co === 'moimt' && x.data.rm === L);
  let sent = 0; for (let i = 1; i <= 400; i++) { if (i % 60 === 0) later(11); r = await say(C[i % 6], `${i}번째 글이에요. 작년에 하루 연차로 여수에 다녀왔는데 정말 좋았어요.`); if (r._s === 200) sent++; }
  t('대화 400개가 모두 저장된다', sent === 400 && r.data.last === 400 && pages().length >= 2);
  let A = await all(C[0]); const seq = x => x.talk.every((y, i) => !i || y.i === x.talk[i - 1].i + 1) && x.talk.every(y => y.t.startsWith(y.i + '번째'));
  t('지난 대화까지 순서대로, 겹치거나 빠진 것 없이', seq(A) && A.talk.at(-1).i === 400 && A.more === 0); t('최근 300개까지만 남긴다', A.talk.length <= 300 && A.talk.length > 200);
  r = await call(OPEN, C[0], 'GET', '/moim/' + L); t('처음에는 최근 글만, 더 볼 수 있는 개수가 맞다', r.data.talk.length <= 60 && r.data.talk.length + r.data.more === A.talk.length && r.data.talk.at(-1).i === 400);
  r = await call(OPEN, C[40], 'GET', `/moim/${L}?all=1`); t('지난 대화도 남에게는 안 보인다', r.data.talk === undefined && !r._t.includes('번째')); r = await call(OPEN, null, 'GET', `/moim/${L}?all=1`); t('지난 대화도 방문자에게는 안 보인다', r.data.talk === undefined && !r._t.includes('번째'));
  const pid0 = pages()[0].id; r = await call(OPEN, C[0], 'GET', '/moim/' + pid0); t('지난 대화 줄은 모임 주소로 안 열린다', r._s === 404); r = await call(OPEN, null, 'GET', '/trips/' + pid0); t('지난 대화 줄은 일정 주소로 안 열린다', r._s === 404); r = await call(OPEN, null, 'GET', '/moim'); t('목록에 지난 대화 줄이 없다', !r.data.some(x => pages().some(q => q.id === x.id)) && !r._t.includes('번째'));
  // 오래된 글 지우기·신고
  const me0 = A.talk.find(x => x.me), ot = A.talk.find(x => !x.me); const v0 = A.pv;
  r = await call(OPEN, C[0], 'POST', `/moim/${L}/erase`, { i: ot.i }); t('지난 대화에서 남의 글은 못 지운다', r._s === 403);
  r = await call(OPEN, C[0], 'POST', `/moim/${L}/erase`, { i: me0.i }); A = await all(C[0]); t('지난 대화에서 내 글을 지운다', r._s === 200 && r.data.pv > v0 && !A.talk.some(x => x.i === me0.i) && !JSON.stringify([...DB.values()]).includes(`"${me0.i}번째`)); r = await call(OPEN, C[0], 'POST', `/moim/${L}/erase`, { i: me0.i }); t('이미 지운 글을 또 지워도 괜찮다', r._s === 200);
  await call(OPEN, C[0], 'POST', `/moim/${L}/report`, { i: ot.i }); const o2 = C.slice(1, 6).find(k => idOf(k) !== [...DB.values()].flatMap(x => x.data.tl || []).find(x => x.i === ot.i && x.t === ot.t).u); await call(OPEN, o2, 'POST', `/moim/${L}/report`, { i: ot.i });
  A = await all(C[0]); r = await all('boss'); t('지난 대화도 두 명이 신고하면 가려지고 대표는 본다', !A.talk.some(x => x.i === ot.i) && r.talk.find(x => x.i === ot.i).rep === 2);
  // 긴 글, 여럿이 동시에
  later(11); sent = 0; for (let i = 0; i < 60; i++) { if (i % 60 === 59) later(11); r = await say(C[i % 6], '가'.repeat(500)); if (r._s === 200) sent++; } t('500자 글 60개도 저장된다', sent === 60);
  slow = 6; let okN = 0; const want = []; for (let g = 0; g < 12; g++) { later(11); const R = await Promise.all(C.slice(0, 6).map((k, j) => say(k, `동시${g}-${j} ` + '나'.repeat(200)))); R.forEach((x, j) => { if (x._s === 200) { okN++; want.push(`동시${g}-${j} `); } }); } slow = 0;
  A = await all(C[0]); const cnt = q => A.talk.filter(x => x.t.startsWith(q)).length; t(`여럿이 동시에 써도 저장됐다고 한 글은 정확히 한 번씩 있다(${okN}/72)`, okN >= 68 && want.every(q => cnt(q) === 1) && new Set(A.talk.map(x => x.i)).size === A.talk.length && A.talk.every((x, i) => !i || x.i > A.talk[i - 1].i));
  t('주인 없는 지난 대화 줄이 없다', pages().every(q => DB.get(L).data.pg.some(g => g.id === q.id)));
  broken = true; r = await say(C[0], '저장 안 됨'); broken = false; t('저장하지 못하면 끊기지 않고 알려 준다', r._s === 502 && r.error === 'db');
  // 길이가 제각각인 글을 동시에: 두 사람이 한꺼번에 지난 대화로 옮기면 옮기는 양이 서로 다르다. 그래도 저장됐다고 한 글은 빠지면 안 된다
  for (let turn = 0; turn < 3; turn++) {
    r = await call(OPEN, 'boss', 'POST', '/moim', { name: '동시에 ' + turn, desc: '', meet: mk() }); const X = r.data.id; for (const k of C.slice(3, 9)) await call(OPEN, k, 'POST', `/moim/${X}/join`, { meet: r.data.meets[0].id, ok: true });
    const keep2 = [], rub = []; slow = 5; for (let g = 0; g < 40; g++) { if (g % 3 === 0) later(11); const R = await Promise.all(C.slice(3, 9).map((k, j) => call(OPEN, k, 'POST', `/moim/${X}/talk`, { t: `#${g}-${j}# ` + '다'.repeat(Math.floor(Math.random() ** 3 * 480)) }))); R.forEach((x, j) => { if (x._s === 200) { const q = x.data.talk.find(y => y.me && y.t.startsWith(`#${g}-${j}#`)); if (q && Math.random() < .1) rub.push([C[3 + j], q.i, `#${g}-${j}#`]); else keep2.push(`#${g}-${j}#`); } }); if (rub.length && g % 4 === 3) { await Promise.all(rub.splice(0).map(async ([k, i, q]) => { const z = await call(OPEN, k, 'POST', `/moim/${X}/erase`, { i }); (z._s === 200 ? gone2 : keep2).push(q); })); } } slow = 0;
    for (const [, , q] of rub) keep2.push(q); const Z = (await call(OPEN, C[3], 'GET', `/moim/${X}?all=1`)).data.talk, has2 = q => Z.filter(y => y.t.startsWith(q)).length, lost = keep2.filter(q => has2(q) !== 1), back2 = gone2.filter(q => has2(q)); gone2.length = 0;
    t(`동시에 쓰고 지워도 빠지거나 되살아나는 글이 없다 (쓴 글 ${keep2.length}, 빠짐 ${lost.length}, 되살아남 ${back2.length})`, keep2.length > 180 && !lost.length && !back2.length && Z.every((y, i) => !i || y.i > Z[i - 1].i)); await call(OPEN, 'boss', 'DELETE', '/moim/' + X);
  }
  const big = i => mk({ topic: '주'.repeat(40), date: day(31 + i), place: '지'.repeat(20), addr: '주'.repeat(80), talks: Array(5).fill('이'.repeat(40)), fee: '비'.repeat(30) });
  // 가장 고약한 순서를 일부러 맞춘다(정모가 많아 대화 자리가 좁은 방이라 같은 묶음에 이어 붙인다): 긴 글을 쓴 사람이 지난 대화까지 옮기고 방을 저장하기 직전에, 짧은 글을 쓴 사람이 같은 묶음에 (더 적게) 옮긴다
  for (const erase of [false, true]) {
    r = await call(OPEN, 'boss', 'POST', '/moim', { name: '엇갈림', desc: '', meet: mk() }); const X = r.data.id; for (const k of C.slice(3, 9)) await call(OPEN, k, 'POST', `/moim/${X}/join`, { meet: r.data.meets[0].id, ok: true });
    for (const k of C.slice(9, 22)) await call(OPEN, k, 'POST', `/moim/${X}/join`, { meet: r.data.meets[0].id, ok: true });
    for (let i = 0; i < 2; i++) { r = await call(OPEN, 'boss', 'POST', `/moim/${X}/meet`, big(i)); for (const k of C.slice(9, 28)) await call(OPEN, k, 'POST', `/moim/${X}/join`, { meet: r.data.meets.at(-1).id, ok: true }); }
    const row = () => DB.get(X).data, talk1 = (k, x) => call(OPEN, k, 'POST', `/moim/${X}/talk`, { t: x }); let c = 0, ids = []; const put1 = async () => { if (c % 40 === 0) later(11); const q = `<${c}>`.replace(/[<>]/g, '#'); const z = await talk1(C[3 + c % 6], q + '라'.repeat(80)); if (z._s === 200) ids.push(q); c++; };
    while (row().pg.length < 1 || jb(row()) + 4 < LIM - 300) await put1();
    let goA, goB; const holdA = new Promise(f => { goA = f; }), holdB = new Promise(f => { goB = f; }); let sawA, sawB; const atA = new Promise(f => { sawA = f; }), atB = new Promise(f => { sawB = f; }); let one1 = 0, two1 = 0;
    hook = async d => { if (d.co !== 'moim') return; const x = d.tl.at(-1).t; if (x.startsWith('긴글') && !one1++) { sawA(); await holdA; } else if (x.startsWith('짧은글') && !two1++) { sawB(); await holdB; } };
    later(11); const pa = talk1(C[3], '긴글' + '마'.repeat(490)); await atA; const pb = talk1(C[4], '짧은글' + '바'.repeat(70)); await atB;
    let ex = null; if (erase) { const m0 = row().tl[1]; const w = Object.values(U).find(x => x.id === m0.u), k = Object.keys(T).find(q => T[q] === w.tok); hook = null; r = await call(OPEN, k, 'POST', `/moim/${X}/erase`, { i: m0.i }); ex = m0.t.slice(0, m0.t.indexOf('라')); ids = ids.filter(q => q !== ex); }
    goA(); const ra = await pa; goB(); const rb = await pb; hook = null; for (let i = 0; i < 90; i++) await put1();
    const Z = (await call(OPEN, C[3], 'GET', `/moim/${X}?all=1`)).data.talk, lost = ids.concat('긴글', '짧은글').filter(q => Z.filter(y => y.t.startsWith(q)).length !== 1);
    t(`엇갈려 옮겨도 빠지는 글이 없다${erase ? ' (그 사이 지운 글은 되살아나지 않는다)' : ''}: 빠짐 ${lost.length}`, ra._s === 200 && rb._s === 200 && !lost.length && !(ex && Z.some(y => y.t.startsWith(ex))) && Z.every((y, i) => !i || y.i > Z[i - 1].i)); await call(OPEN, 'boss', 'DELETE', '/moim/' + X);
  }
  r = await call(OPEN, 'boss', 'GET', '/moim?pub=1'); const vz = await call(OPEN, null, 'GET', '/moim'); t('누구에게나 같은 목록(pub)은 대표가 불러도 방문자와 똑같다', r.t > 0 && r.can === false && JSON.stringify(r.data) === JSON.stringify(vz.data) && !r.data.some(x => x.manage || x.member || x.last !== undefined));
  // 이름 바꾸기·탈퇴·방 지우기가 지난 대화까지 닿는다
  await call(OPEN, C[1], 'POST', '/me/nick', { nick: '열두글자닉네임으로바꿈' }); A = await all(C[0]); t('이름을 바꾸면 지난 대화에서도 바뀐다', !JSON.stringify(A).includes('"회원1"') && A.talk.filter(x => x.n === '열두글자닉네임으로바꿈').length > 20);
  const g2 = idOf(C[2]); r = await call(OPEN, C[2], 'DELETE', '/me', { confirm: '탈퇴' }); t('탈퇴하면 지난 대화에서도 모두 지워진다', r.ok === true && ![...DB.values()].some(x => JSON.stringify(x).includes(g2)) && !(await all(C[0])).talk.some(x => x.n === '회원2'));
  // 정모 자리: 자리가 다 차도 저장돼야 하므로, 들어가는 만큼만 열린다. 지난 정모는 알아서 덜어 낸다
  const ids3 = [lm]; let stop = '';
  for (let i = 0; i < 12 && !stop; i++) { r = await call(OPEN, 'boss', 'POST', `/moim/${L}/meet`, big(i)); if (r._s === 200) ids3.push(r.data.meets.at(-1).id); else stop = r.error; } t('들어갈 만큼만 열린다', stop === 'too_many' && ids3.length >= 3);
  let full = 0, fail = 0; for (const m of ids3) for (const k of C.slice(3, 80)) { r = await call(OPEN, k, 'POST', `/moim/${L}/join`, { meet: m, ok: true }); if (r._s === 200) full++; else if (r.error !== 'full') fail++; } t('열린 정모는 자리가 끝까지 찬다', fail === 0 && (await call(OPEN, 'boss', 'GET', '/moim/' + L)).data.meets.every(m => m.left === 0));
  later(11); sent = 0; for (let i = 0; i < 40; i++) { r = await say(C[3 + i % 3], '다'.repeat(500)); if (r._s === 200) sent++; } t('자리가 다 찬 방에서도 긴 글이 저장된다', sent === 40);
  later(60 * 24 * 33); r = await call(OPEN, 'boss', 'POST', `/moim/${L}/meet`, big(20)); t('지난 정모를 덜어 내고 새 정모를 연다', r._s === 200 && r.data.meets.length <= ids3.length + 1);
  r = await call(OPEN, 'boss', 'DELETE', '/moim/' + L); t('방을 지우면 지난 대화 줄도 지워진다', r.ok === true && !DB.has(L) && pages().length === 0); skew = 0;
  // 같이 고치기: 실제 표처럼 2만 바이트에서 거절될 때도, 몇 번을 고치든 저장돼야 한다 (2026-12-29 실제 표로 잰 값: 영문 19,818자까지 됨·19,838자는 안 됨 / 한글 6,605자까지 됨)
  const probe = (c, n) => pgSize({ co: 'moim', v: 1, own: 'x', hn: '', nm: '', ds: '', st: 'off', ms: [], tn: 0, tl: [], ban: [], f: c.repeat(n) });
  t('가짜 표의 크기 셈이 실제 표와 같다', probe('a', 19818) <= 20000 && probe('a', 19838) > 20000 && probe('가', 6605) <= 20000 && probe('가', 6625) > 20000);
  const snap = (n, k = 0, memo = 0) => ({ trip: { start: '2027-01-02', end: day(n), adults: 2, kids: 0, style: 'normal' }, saved: Array.from({ length: n * 4 }, (_, i) => 'ys_place_' + i), order: ['yeosu'], stayOv: {}, course: { id: 'yeosu', i: 0 }, my: memo ? { my_abcd: { n: '가'.repeat(memo) } } : {}, plan: { days: Array.from({ length: n }, (_, i) => ({ date: '2027-01-0' + (i % 9 + 1), r: 'yeosu', stops: Array.from({ length: 4 }, (_, j) => ({ k: 'place', id: 'ys_place_' + ((i * 4 + j + k) % (n * 4)), at: 540 + j * 97, slot: null })) })), stays: { yeosu: 'ys_stay' }, fixed: false } });
  for (const [n, times, keep] of [[2, 60, 6], [7, 40, 1], [14, 20, 0]]) {
    const c = await call(OPEN, null, 'POST', '/co', { n: '미나', snap: snap(n) }), id2 = c.id; let good = c._s === 201 ? 1 : 0, rev = 1;
    for (let i = 1; i <= times; i++) { const q = await call(OPEN, null, 'PUT', '/co/' + id2, { rev, u: c.u, snap: snap(n, i), ops: [{ k: 'add', id: 'ys_place_1', c: 2, t: '여수 해상케이블카' }], by: {} }); if (q._s === 200) { good++; rev = q.rev; } }
    t(`같이 고치기 ${n}일 일정을 ${times}번 고쳐도 저장된다`, good === times + 1 && rev === times + 1);
    const at = async x => (await call(OPEN, null, 'GET', `/co/${id2}/at/${x}`)); const now = await at(rev), g = await call(OPEN, null, 'GET', '/co/' + id2);
    t(`같이 고치기 ${n}일: 지금 일정이 맞다`, now._s === 200 && now.snap.plan.days[0].stops[0].id === 'ys_place_' + (times % (n * 4)) && JSON.stringify(g.snap) === JSON.stringify(now.snap) && g.log.length >= 3);
    let back = 0; while (back < 20 && (await at(rev - 1 - back))._s === 200) back++; t(`같이 고치기 ${n}일: 되돌릴 일정이 ${keep}개 이상`, back >= keep); t(`같이 고치기 ${n}일: 아주 오래된 것은 410`, (await at(1))._s === 410);
  }
  t('같이 고치기: 너무 큰 일정은 413', (await call(OPEN, null, 'POST', '/co', { n: '미나', snap: snap(2, 0, 7000) }))._s === 413);
  t('일정 저장: 한글이 많아 표보다 크면 413', (await call(OPEN, null, 'POST', '/trips', { v: 1, saved: [], trip: {}, memo: '가'.repeat(7000) }))._s === 413);
  console.log(`모임·같이 고치기 서버 시험 ${ok + bad.length}개 · 통과 ${ok} · 틀림 ${bad.length}`); bad.forEach(x => console.log('  ✗ ' + x)); process.exit(bad.length ? 1 : 0);
}
