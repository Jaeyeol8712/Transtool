#!/usr/bin/env node
/* '그대로 가도 되는 일정' 재기 (2026-12-24 비전 문서): 코스에 든 장소의 여는 시간과 요금이 모두 확인됐는지 센다.
   사이트 폴더에서 python3 -m http.server 8765 를 켜고:
     NODE_PATH=$(npm root -g) node 도구/confirmed_courses.js [ga4-landing 의 landing.json] [지역 수=20]
   landing.json 을 주면 검색 방문이 많은 지역부터 남은 장소를 보여 준다. 확인 기준:
   - 시간: 명소 안내에 숫자나 '상시·가게마다' 같은 말이 있어야 한다. '공식 누리집 확인'만 있으면 모르는 것으로 본다. 안내가 없으면 est·hx 표시가 없는 곳만 아는 것으로 본다
   - 요금: 무료이거나 금액이 있어야 한다. 식당·카페·쇼핑은 요금을 보지 않는다 */
const { chromium } = require('playwright'), fs = require('fs');
(async () => {
  const [, , land, top] = process.argv, b = await chromium.launch(), c = await b.newContext({ viewport: { width: 390, height: 844 }, serviceWorkers: 'block', locale: 'ko-KR' }), p = await c.newPage();
  await p.goto('http://localhost:8765/klink/', { waitUntil: 'load' }); await p.waitForTimeout(6000);
  const R = await p.evaluate(async () => {
    await loadSpots(Object.keys(REGIONS)); await new Promise(r => setTimeout(r, 1500));
    const th = await (await fetch('/klink/themes.json')).json(), F = q => (spotOf(q.id).s || {}).facts || {};
    const vague = s => /확인/.test(s) && !/\d/.test(s.replace(/\([^)]*\)/g, ''));
    const okTxt = s => !!s && !vague(s) && (/\d/.test(s) || /상시|24시간|언제나|연중|자유|제한 없|일출|해 뜨|해 진|저녁|가게마다|점포마다|점포별|상점마다|매장마다|시설마다/.test(s));
    const hk = q => { const h = String(F(q).hours || ''); return h ? okTxt(h) : (!q.est && !q.hx); }, nofee = q => ['food', 'cafe', 'shop'].includes(q.c);
    const fk = q => { const f = feeOf(q); if (!f.known) return false; if (f.free) return true; return !vague(String(f.t)) && (/\d/.test(f.t) || /무료|가게마다|별도|없음/.test(f.t)); };
    const ok = q => hk(q) && (nofee(q) || fk(q)), CS = [];
    Object.entries(AROUND.regions).forEach(([r, g]) => (g.courses || []).forEach(x => CS.push({ r, t: (g.name || r) + ' ' + x.t, url: x.url, ids: x.days.flatMap(d => d.ids) })));
    th.items.forEach(t => CS.push({ r: t.region, t: t.title, ids: (t.days || [t.picks || []]).flat() }));
    return { places: PLACES.length, okPlaces: PLACES.filter(ok).length, dated: PLACES.filter(q => (spotOf(q.id).s || {}).checked).length,
      C: CS.map(x => ({ r: x.r, nm: rn(x.r), t: x.t, url: x.url, ids: x.ids.filter(i => PBY[i]), miss: x.ids.filter(i => PBY[i] && !ok(PBY[i])).map(i => [i, pn(i), hk(PBY[i]) ? '' : '시간', nofee(PBY[i]) || fk(PBY[i]) ? '' : '요금']) })) };
  });
  await b.close();
  const C = R.C, full = S => C.filter(x => x.miss.every(m => S.has(m[0]))).length, all = new Set(C.flatMap(x => x.miss.map(m => m[0]))), near = new Set(C.filter(x => x.miss.length && x.miss.length < 3).flatMap(x => x.miss.map(m => m[0])));
  console.log(`장소 ${R.places}곳 중 확인 ${R.okPlaces}곳 · 확인한 날 있음 ${R.dated}곳`);
  console.log(`코스 ${C.length}개 중 모두 확인 ${full(new Set())}개 · 남은 장소 ${all.size}곳 · 1~2곳만 남은 코스를 채우면(${near.size}곳) ${full(near)}개`);
  if (!land) return;
  const s2 = {}, by = {}, v = {}; let tot = 0;
  C.forEach(x => { const m = /\/travel-([a-z0-9-]+)\.html/.exec(x.url || ''); if (m) s2[m[1]] = x.r; (by[x.r] = by[x.r] || []).push(x); });
  JSON.parse(fs.readFileSync(land, 'utf8')).forEach(([, u, , n]) => { const m = /^\/travel-([a-z0-9-]+?)(?:\.html)?$/.exec(u.split('?')[0]); if (!m) return; tot += n; const g = m[1], r = s2[g] || (by[g] && g) || Object.keys(by).find(k => g.startsWith(k + '-')); if (r) v[r] = (v[r] || 0) + n; });
  const T = Object.entries(v).sort((a, b) => b[1] - a[1]).slice(0, +top || 20), S = new Set(); let vis = 0, cs = 0, done = 0;
  T.forEach(([r, n]) => { const m = new Map(by[r].flatMap(x => x.miss.map(y => [y[0], y]))); m.forEach((y, i) => S.add(i)); vis += n; cs += by[r].length; done += by[r].filter(x => !x.miss.length).length;
    console.log(`- ${by[r][0].nm}: 코스 ${by[r].length}개 중 ${by[r].filter(x => !x.miss.length).length}개 확인${m.size ? ` · 남은 ${m.size}곳: ` + [...m.values()].map(y => `${y[1]}(${[y[2], y[3]].filter(Boolean).join('·')})`).join(', ') : ''}`); });
  const nx = new Map(); T.forEach(([r]) => by[r].forEach(x => x.miss.forEach(y => nx.set(y[0], [y, r])))); C.filter(x => x.miss.length && x.miss.length < 3).forEach(x => x.miss.forEach(y => nx.has(y[0]) || nx.set(y[0], [y, x.r])));
  console.log('다음에 확인할 곳 12: ' + [...nx.values()].slice(0, 12).map(([y, r]) => `${y[0]} ${by[r][0].nm} ${y[1]}(${[y[2], y[3]].filter(Boolean).join('·')})`).join(' / '));
  console.log(`상위 ${T.length}개 지역 = 여행 글 검색 방문의 ${Math.round(vis / tot * 100)}% · 코스 ${cs}개 중 ${done}개 확인 · 남은 장소 ${S.size}곳 · 채우면 전체 ${full(S)}개, 1~2곳 남은 코스까지(${new Set([...S, ...near]).size}곳) ${full(new Set([...S, ...near]))}개`);
})();
