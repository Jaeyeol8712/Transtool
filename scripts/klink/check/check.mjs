// K링크 자동 점검 (2026-12-05): 모든 지역을 열어 지도 경계선·명소 안내·추천 코스·오류를 확인한다.
// 사용: node scripts/klink/check/check.mjs http://localhost:8080  → klink-check.json / 종료 코드 1 = 문제 있음
import { chromium } from 'playwright';
import fs from 'fs';
const base = process.argv[2] || 'http://localhost:8080';
const b = await chromium.launch();
const p = await b.newPage({ viewport: { width: 390, height: 844 } });
const errs = [], bad = [];
p.on('pageerror', e => errs.push(e.message));
p.on('response', r => { const u = r.url(); if (u.includes('/klink/') && r.status() >= 400) bad.push(`${r.status()} ${u.split('/klink/')[1]}`); });
await p.route(/googletag|clarity|openfreemap|tiles/, r => r.abort());
await p.goto(base + '/klink/'); await p.waitForTimeout(3000);
const meta = await p.evaluate(() => ({ places: PLACES.length, regions: Object.keys(GEO.regions).length, around: !!(AROUND && AROUND.regions), photos: AROUND && AROUND.spots ? Object.keys(AROUND.spots).length : 0, spotReg: (window.__SPOTREG__ || []).length }));
const regs = await p.evaluate(() => Object.keys(GEO.regions));
const rows = [];
for (const r of regs) {
  const e0 = errs.length;
  const res = await p.evaluate(async r => {
    S.seenIntro = true; document.querySelectorAll('.intro,.k-intro').forEach(x => x.remove());
    go('map'); openRegion(r);
    for (let i = 0; i < 40 && GEO.regions[r]._lazy; i++) await new Promise(z => setTimeout(z, 100));
    await new Promise(z => setTimeout(z, 300));
    const pl = PLACES.filter(x => x.r === r);
    const courses = ((aroundRegion(r) || {}).courses || []).length;
    const geo = !GEO.regions[r]._lazy, dist = GEO.regions[r].districts.filter(d => d.g && d.g.length).length;
    let tips = 0;
    if (pl[0]) { S.ui.sel = pl[0].id; renderAll(); for (let i = 0; i < 40 && !SPOTS[pl[0].id]; i++) await new Promise(z => setTimeout(z, 100)); tips = (spotOf(pl[0].id).s || {}).tips ? 1 : 0; S.ui.sel = null; }
    return { places: pl.length, courses, geo, dist, tips };
  }, r);
  const problems = [];
  if (!res.places) problems.push('장소 0');
  if (!res.geo) problems.push('지도 경계선 못 받음');
  if (!res.courses) problems.push('추천 코스 없음');
  if (!res.tips) problems.push('명소 안내·꿀팁 못 받음');
  if (errs.length > e0) problems.push('오류: ' + errs.slice(e0).join(' / ').slice(0, 160));
  rows.push({ r, ...res, problems });
}
await b.close();
const fail = rows.filter(x => x.problems.length);
const out = { at: new Date().toISOString(), meta, regions: rows.length, fail: fail.length, failed: fail, badResponses: [...new Set(bad)].slice(0, 30) };
if (!meta.around) out.meta_problem = 'AROUND 비어 있음 (빌드 세 번째 인자 확인)';
fs.writeFileSync('klink-check.json', JSON.stringify(out, null, 1));
console.log(JSON.stringify({ meta, regions: rows.length, fail: fail.length, bad: out.badResponses.length }));
process.exit(fail.length || bad.length || !meta.around ? 1 : 0);
