// 여행 이야기 모임 서버(workers/api/src/moim.js) 시험. 진짜 서버 없이 Supabase 를 흉내 내어 돌린다.
//   node scripts/test/moim_check.mjs            권한·비공개·동시에 누르기·탈퇴 시험
//   node scripts/test/moim_check.mjs --serve 8799 [--open]   화면 시험용 가짜 서버(이용자는 토큰으로 고름)
import http from 'node:http';
globalThis.caches ||= { default: { match: async () => null, put: async () => {} } };
const ENV = { SUPABASE_URL: 'https://fake.supabase.test', SUPABASE_SECRET_KEY: 'k' };
const OPEN = { ...ENV, MOIM_FROM: '2026-01-01T00:00:00+09:00' }, LATER = { ...ENV, MOIM_FROM: '2999-01-01T00:00:00+09:00' };
const U = {}, T = {}, DB = new Map(); let slow = 0;
function user(key, name, app = {}) { const id = [...key.padEnd(8, '0')].map(c => (c.charCodeAt(0) % 16).toString(16)).join('') + '-0000-4000-8000-' + String(Object.keys(U).length).padStart(12, '0'); U[id] = { id, created_at: '2026-12-01T00:00:00Z', app_metadata: { provider: 'kakao', ...app }, user_metadata: { name } }; T[key] = 'tok-' + key.padEnd(24, 'x'); U[id].tok = T[key]; U[key] = undefined; delete U[key]; return id; }
const real = globalThis.fetch, J = (b, s = 200, h = {}) => new Response(s === 204 ? null : JSON.stringify(b), { status: s, headers: { 'Content-Type': 'application/json', ...h } });
const dig = (row, k) => { if (!k.includes('->')) return row[k]; const [c, ...r] = k.split(/->>?/); return r.reduce((o, x) => (o == null ? o : o[x]), row[c]); };
async function supa(url, init = {}) {
  const u = new URL(url), m = init.method || 'GET', p = u.pathname; if (slow) await new Promise(r => setTimeout(r, Math.random() * slow));
  if (p === '/auth/v1/user') { const x = Object.values(U).find(v => 'Bearer ' + v.tok === init.headers.Authorization); return x ? J(x) : J({}, 401); }
  if (p === '/auth/v1/admin/users') return J({ users: Object.values(U) });
  const a = /^\/auth\/v1\/admin\/users\/(.+)$/.exec(p);
  if (a) { const x = U[a[1]]; if (!x) return J({}, 404); if (m === 'PUT') x.app_metadata = JSON.parse(init.body).app_metadata; if (m === 'DELETE') delete U[a[1]]; return J(x); }
  if (p === '/rest/v1/rpc/trip_view') { const r = DB.get(JSON.parse(init.body).p_id); return J(r ? r.data : null); }
  if (p === '/rest/v1/trips') {
    if (m === 'POST') { const r = JSON.parse(init.body); if (!/^[A-Za-z0-9]{8}$/.test(r.id)) return J({}, 400); if (DB.has(r.id)) return J({}, 409); DB.set(r.id, { created_at: new Date().toISOString(), ...r, data: structuredClone(r.data) }); return J(null, 201); }
    let rows = [...DB.values()];
    for (const [k, v] of u.searchParams) if (!['select', 'order', 'limit'].includes(k)) { const [, op, x] = /^(eq|gte)\.(.*)$/s.exec(v) || []; if (!op) throw new Error('모르는 조건 ' + k + v); rows = rows.filter(r => (op === 'eq' ? String(dig(r, k)) === x : String(dig(r, k)) >= x)); }
    if (m === 'HEAD') return new Response(null, { headers: { 'content-range': '*/' + rows.length } });
    if (m === 'DELETE') { rows.forEach(r => DB.delete(r.id)); return J([]); }
    if (m === 'PATCH') { const b = JSON.parse(init.body); rows.forEach(r => Object.assign(r, structuredClone(b))); return J(rows.map(r => ({ id: r.id }))); }
    const sel = (u.searchParams.get('select') || '*').split(',').map(s => { const [al, k] = s.includes(':') ? s.split(':') : [s, s]; return [al, k]; });
    return J(structuredClone(rows.map(r => Object.fromEntries(sel.map(([al, k]) => [al, dig(r, k)])))));
  }
  return J([]);
}
globalThis.fetch = (u, i) => (String(u.url || u).startsWith(ENV.SUPABASE_URL) ? supa(String(u.url || u), i) : real(u, i));
const W = (await import('../../workers/api/src/index.js')).default;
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
  console.log(`모임 서버 시험 ${ok + bad.length}개 · 통과 ${ok} · 틀림 ${bad.length}`); bad.forEach(x => console.log('  ✗ ' + x)); process.exit(bad.length ? 1 : 0);
}
