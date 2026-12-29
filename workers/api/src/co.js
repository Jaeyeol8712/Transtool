// K링크 '같이 고치기' (2026-12-23 대표 컨펌 K16-가): 링크를 받은 친구가 이름만 넣고 같은 일정을 고친다.
//   POST   /co                 {snap, n}                → {id, key, u, ...}   key 는 만든 사람만 갖는다(끝내기용). 서버에는 해시만 둔다
//   GET    /co/:id?v=N         바뀐 게 없으면 {v}, 있으면 {v, rev, snap, people, by, log}
//   POST   /co/:id/join        {n}  같은 이름이면 그 사람으로 이어서
//   PUT    /co/:id             {rev, u, snap, ops, by}   rev 가 옛것이면 409 와 함께 지금 내용
//   GET    /co/:id/at/:rev     그때의 일정(되돌리기·합치기용, 최근 12번)
//   POST   /co/:id/leave       {u}
//   DELETE /co/:id             {key}  모두의 같이 고치기를 끝내고 서버에서 지운다
// 저장: Supabase trips 표의 data 칸(아이디 8자는 표의 제약. data.co=1 인 줄만 여기서 다루고 /trips/:id 로는 열리지 않는다). 이름은 10자까지 별명. 1년 동안 아무도 안 고치면 api-maintain.yml 이 지운다.
// rev = 일정이 바뀐 횟수, v = 저장 횟수(사람이 늘어도 오른다). 저장은 v 가 그대로일 때만 되므로 둘이 동시에 눌러도 서로 지우지 않는다.
// 크기: 표의 한 줄은 2만 바이트까지다. 1박 2일 일정 한 벌이 1.5KB라 12번치를 다 담으면 넘쳐 저장이 막힌다(2026-12-29 찾음) → fit 이 저장 전에 덜어 낸다.
import { jb, LIM } from './size.js';
const ABC = 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789';
const MAX = 26000, HIST = 12, LOG = 30, MAX_P = 12;
const rid = n => [...crypto.getRandomValues(new Uint8Array(n))].map(x => ABC[x % ABC.length]).join('');
const nm = v => String(typeof v === 'string' ? v : '').replace(/[<>"'`&\\{}\[\]\n\r\t]/g, '').replace(/\s+/g, ' ').trim().slice(0, 10);
const okId = v => typeof v === 'string' && /^\w{1,60}$/.test(v);

// 넘치면 덜 중요한 것부터 덜어 낸다: 오래된 기록 → 오래된 '그때 일정'. 지금 일정은 줄이지 않는다. 그래도 넘치면 false
const fit = d => {
  let n = jb(d) + 4; const cut = (a, keep) => { while (n > LIM && a.length > keep) n -= jb(a.shift()) + 4; };
  cut(d.log, 15); cut(d.hist, 1); cut(d.log, 3); cut(d.hist, 0); return n <= LIM;
};
const BIG = new Error('too_large');
function snapOk(d) {
  if (!d || typeof d !== 'object' || Array.isArray(d)) return false;
  if (!Array.isArray(d.saved) || d.saved.length > 200 || !d.saved.every(okId)) return false;
  if (!d.trip || typeof d.trip !== 'object' || !/^\d{4}-\d{2}-\d{2}$/.test(d.trip.start || '') || !/^\d{4}-\d{2}-\d{2}$/.test(d.trip.end || '')) return false;
  if (d.plan && (!Array.isArray(d.plan.days) || d.plan.days.length > 40)) return false;
  return true;
}
const KEEP = ['trip', 'saved', 'order', 'stayOv', 'course', 'my', 'plan'];
const pickSnap = d => Object.fromEntries(KEEP.filter(k => d[k] !== undefined).map(k => [k, d[k]]));
const KINDS = ['add', 'del', 'mv', 'ord', 'date', 'ppl', 'stay', 'fix', 'unfix', 'new', 'etc', 'undo', 'join', 'make'];
const pickOps = a => (Array.isArray(a) ? a : []).slice(0, 6).filter(o => o && KINDS.includes(o.k)).map(o => {
  const r = { k: o.k }; if (okId(o.id)) r.id = o.id; if (Number.isInteger(o.d) && o.d >= 0 && o.d < 60) r.d = o.d; if (Number.isInteger(o.c) && o.c > 1 && o.c <= 200) r.c = o.c;
  const t = nm20(o.t); if (t) r.t = t; return r; });
const nm20 = v => String(typeof v === 'string' ? v : '').replace(/[<>"`\\\n\r]/g, '').trim().slice(0, 30);
const pickBy = (b, people) => { const P = new Set(people.map(p => p.u)), o = {}; for (const [k, v] of Object.entries(b && typeof b === 'object' ? b : {}).slice(0, 200)) if (okId(k) && P.has(v)) o[k] = v; return o; };

export async function co(req, env, p, H) {
  const { json, sb, sha } = H;
  const head = p === '/co' ? [] : (/^\/co\/([A-Za-z0-9]{8})(?:\/(join|leave|at)(?:\/(\d{1,6}))?)?$/.exec(p) || null);
  if (!head) return null;
  const id = head[1], act = head[2], m = req.method;
  const url = new URL(req.url);
  const sel = 'select=v:data->v,rev:data->rev,snap:data->snap,people:data->people,by:data->by,log:data->log';
  const row = async q => { const r = await sb(env, `trips?id=eq.${id}&data->>co=eq.1&${q}`); if (!r.ok) throw new Error('db ' + r.status); return (await r.json())[0] || null; };
  const save = async d => { const was = d.v; d.v = was + 1; if (!fit(d)) throw BIG; const r = await sb(env, `trips?id=eq.${id}&data->>v=eq.${was}`, { method: 'PATCH', headers: { Prefer: 'return=representation' }, body: JSON.stringify({ data: d, last_viewed_at: new Date().toISOString() }) }); if (!r.ok) throw new Error('db ' + r.status); return (await r.json()).length > 0; };
  // 하루 횟수는 캐시에만 둔다(IP 는 저장하지 않고 하루짜리 해시만)
  const limit = async (kind, max) => { const day = new Date().toISOString().slice(0, 10), k = new Request('https://ai-cache.aroundtool/co-' + kind + '/' + await sha((req.headers.get('CF-Connecting-IP') || 'none') + '|' + day)); const h = await caches.default.match(k), n = h ? +(await h.text()) || 0 : 0; if (n >= max) return true; await caches.default.put(k, new Response(String(n + 1), { headers: { 'Cache-Control': 'max-age=86400' } })); return false; };
  const body = async () => { const raw = await req.text(); if (raw.length > MAX) return { err: json(req, { error: 'too_large' }, 413) }; try { return { b: JSON.parse(raw.replace(/[<>]/g, '')) }; } catch (e) { return { err: json(req, { error: 'bad_json' }, 400) }; } };
  try {
    if (!id) {
      if (m !== 'POST') return json(req, { error: 'method' }, 405);
      const { b, err } = await body(); if (err) return err;
      const n = nm(b && b.n); if (!n) return json(req, { error: 'name' }, 400);
      if (!snapOk(b.snap)) return json(req, { error: 'bad_trip' }, 400);
      if (await limit('new', 30)) return json(req, { error: 'rate_limited' }, 429);
      const key = rid(24), u = rid(6), snap = pickSnap(b.snap), people = [{ u, n }], log = [{ r: 1, u, at: Date.now(), ops: [{ k: 'make' }] }];
      const data = { co: 1, v: 1, rev: 1, snap, people, by: {}, log, hist: [], key: await sha(key + '|co') };   // hist = 고치기 전 일정들(지금 것은 snap)
      if (!fit(data)) throw BIG;
      const nid = rid(8), ipHash = await sha((req.headers.get('CF-Connecting-IP') || 'none') + '|' + new Date().toISOString().slice(0, 10) + '|aroundtool');
      const r = await sb(env, 'trips', { method: 'POST', headers: { Prefer: 'return=minimal' }, body: JSON.stringify({ id: nid, data, ip_hash: ipHash, last_viewed_at: new Date().toISOString() }) });
      return r.ok ? json(req, { id: nid, key, u, v: 1, rev: 1, people, by: {}, log }, 201) : json(req, { error: 'db', status: r.status }, 502);
    }
    if (!act && m === 'GET') {
      const v = +url.searchParams.get('v') || 0;
      if (v) { const q = await row('select=v:data->v'); if (!q) return json(req, { error: 'not_found' }, 404); if (q.v === v) return json(req, { v }, 200, { 'Cache-Control': 'no-store' }); }
      const d = await row(sel); if (!d) return json(req, { error: 'not_found' }, 404);
      return json(req, d, 200, { 'Cache-Control': 'no-store' });
    }
    if (act === 'at' && m === 'GET') {
      const d = await row('select=hist:data->hist,rev:data->rev,snap:data->snap'); if (!d) return json(req, { error: 'not_found' }, 404);
      const h = d.rev === +head[3] ? { s: d.snap } : (d.hist || []).find(x => x.r === +head[3]); return h ? json(req, { snap: h.s }, 200, { 'Cache-Control': 'no-store' }) : json(req, { error: 'gone' }, 410);
    }
    const { b, err } = await body(); if (err) return err; if (!b || typeof b !== 'object') return json(req, { error: 'bad_json' }, 400);
    if (await limit('put', 1500)) return json(req, { error: 'rate_limited' }, 429);
    if (!act && m === 'DELETE') {
      const d = await row('select=key:data->>key'); if (!d) return json(req, { ok: true });
      if (d.key !== await sha(String(b.key || '') + '|co')) return json(req, { error: 'forbidden' }, 403);
      const r = await sb(env, `trips?id=eq.${id}&data->>co=eq.1`, { method: 'DELETE' }); return r.ok ? json(req, { ok: true }) : json(req, { error: 'db', status: r.status }, 502);
    }
    if (act === 'join' && m === 'POST') {
      const n = nm(b.n); if (!n) return json(req, { error: 'name' }, 400);
      for (let i = 0; i < 4; i++) {
        const x = await row('select=data'); if (!x) return json(req, { error: 'not_found' }, 404); const d = x.data;
        const had = d.people.find(q => q.n === n); let u = had && had.u;
        if (!had) { if (d.people.length >= MAX_P) return json(req, { error: 'full' }, 409); u = rid(6); d.people.push({ u, n }); }
        if (!had && !(await save(d))) continue;
        return json(req, { u, v: d.v, rev: d.rev, snap: d.snap, people: d.people, by: d.by, log: d.log });
      }
      return json(req, { error: 'busy' }, 503);
    }
    if (act === 'leave' && m === 'POST') {
      for (let i = 0; i < 4; i++) {
        const x = await row('select=data'); if (!x) return json(req, { ok: true }); const d = x.data;
        d.people = d.people.filter(q => q.u !== b.u); if (!d.people.length) { await sb(env, `trips?id=eq.${id}&data->>co=eq.1`, { method: 'DELETE' }); return json(req, { ok: true }); }
        d.by = pickBy(d.by, d.people); if (await save(d)) return json(req, { ok: true });
      }
      return json(req, { error: 'busy' }, 503);
    }
    if (!act && m === 'PUT') {
      if (!snapOk(b.snap)) return json(req, { error: 'bad_trip' }, 400);
      const x = await row('select=data'); if (!x) return json(req, { error: 'not_found' }, 404); const d = x.data;
      if (!d.people.some(q => q.u === b.u)) return json(req, { error: 'who' }, 403);
      const now = () => ({ v: d.v, rev: d.rev, snap: d.snap, people: d.people, by: d.by, log: d.log });
      if (d.rev !== b.rev) return json(req, { error: 'conflict', ...now() }, 409);
      d.hist = [...d.hist.filter(h => h.r !== d.rev), { r: d.rev, s: d.snap }].slice(-HIST);
      d.rev += 1; d.snap = pickSnap(b.snap); d.by = pickBy(b.by, d.people);
      d.log = [...d.log, { r: d.rev, u: b.u, at: Date.now(), ops: pickOps(b.ops) }].slice(-LOG);
      if (!(await save(d))) { const c = await row(sel); return c ? json(req, { error: 'conflict', ...c }, 409) : json(req, { error: 'not_found' }, 404); }
      return json(req, { v: d.v, rev: d.rev, people: d.people, by: d.by, log: d.log });
    }
    return json(req, { error: 'method' }, 405);
  } catch (e) { return e === BIG ? json(req, { error: 'too_large' }, 413) : json(req, { error: 'db' }, 502); }
}
