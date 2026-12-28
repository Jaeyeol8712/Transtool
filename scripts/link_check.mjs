// 2026-12-28 C14 글 속 바깥 링크가 살아 있는지 본다. 손으로만 돌린다(.github/workflows/link-check.yml).
// 없어짐(404·410)과 주소 없음(DNS)만 '끊김'으로 적는다. 막음(401·403·405·429)과 느림은 끊긴 것이 아니라 '확인 못 함'이다.
import fs from 'node:fs'; import dns from 'node:dns/promises';
const M = new Map();
for (const f of fs.readdirSync('.').filter(x => x.endsWith('.html'))) for (const m of fs.readFileSync(f, 'utf8').matchAll(/href=["'](https?:\/\/[^"'#]+)/g)) {
  const u = m[1].replace(/&amp;/g, '&'); if (/aroundtool\.com|creativecommons|wikimedia|googletagmanager|cdn\.jsdelivr|fonts\.g|clarity\.ms|brandconnect|naver\.me|map\.naver|map\.kakao|google\.com\/maps/.test(u)) continue;
  if (!M.has(u)) M.set(u, new Set()); M.get(u).add(f);
}
const L = [...M.keys()], out = { made: new Date().toISOString(), total: L.length, bad: [], unsure: [], ok: 0 }, UA = { 'User-Agent': 'Mozilla/5.0 (compatible; aroundtool-linkcheck; +https://www.aroundtool.com/)', Accept: 'text/html,*/*', 'Accept-Language': 'ko,en;q=0.8' };
const nap = ms => new Promise(r => setTimeout(r, ms)), busy = {};
async function one(u, n = 0) {
  const h = new URL(u).host; while (busy[h]) await nap(300); busy[h] = 1;
  try {
    const r = await fetch(u, { headers: UA, redirect: 'follow', signal: AbortSignal.timeout(20000) }); const t = r.ok ? (await r.text()).slice(0, 60000) : ''; await nap(350);
    if (r.status === 404 || r.status === 410) return n ? ['bad', r.status, r.url] : (busy[h] = 0, await nap(1500), one(u, 1));
    if (!r.ok) return ['unsure', r.status, r.url];
    const ti = (t.match(/<title[^>]*>([^<]{0,120})/i) || [])[1] || '';
    if (/404|not found|페이지를 찾을 수 없|존재하지 않는 페이지|삭제된 페이지/i.test(ti)) return ['bad', 'title: ' + ti.trim(), r.url];
    const a = new URL(u), b = new URL(r.url); if (a.pathname.length > 3 && (b.pathname === '/' || /error|404/i.test(b.pathname))) return ['bad', '첫 화면으로 돌아감', r.url];
    return ['ok'];
  } catch (e) { const c = (e.cause && e.cause.code) || e.name; if (/ENOTFOUND/.test(c)) { try { await dns.lookup(h); } catch (x) { return ['bad', 'DNS', '']; } } return ['unsure', c, '']; } finally { busy[h] = 0; }
}
let i = 0; await Promise.all(Array.from({ length: 40 }, async () => { while (i < L.length) { const u = L[i++], r = await one(u); if (r[0] === 'ok') out.ok++; else out[r[0]].push([u, r[1], r[2] === u ? '' : r[2], [...M.get(u)].slice(0, 12)]); } }));
fs.mkdirSync('_lc', { recursive: true }); fs.writeFileSync('_lc/links.json', JSON.stringify(out)); console.log(out.total, 'ok', out.ok, 'bad', out.bad.length, 'unsure', out.unsure.length);
