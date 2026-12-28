// 2026-12-28 U24 올리기 전 시험. 하나라도 틀리면 1로 끝난다. 쓰는 법은 scripts/check_all.sh
// 12-28 아침에 해외 일정으로만 시험해 국내 경비 창이 멈춘 일을 막으려고 늘 국내·해외·일정 없음을 모두 눌러 본다.
import { createRequire } from 'module'; const { chromium } = createRequire(import.meta.url)('playwright');
const U = process.env.BASE || 'http://localhost:8765', b = await chromium.launch(); let ok = 0; const bad = [];
const lim = (p, ms, n) => Promise.race([p, new Promise((_, j) => setTimeout(() => j(new Error('멈춤: ' + n)), ms))]);
for (const W of [360, 1280]) {
  const mk = async () => { const c = await b.newContext({ viewport: { width: W, height: 800 }, locale: 'ko-KR' }); await c.route(u => !/localhost/.test(u.host), r => r.abort()); const p = await c.newPage(); p.setDefaultTimeout(6000); p.er = []; p.on('pageerror', e => p.er.push(e.message)); return p; };
  const T = async (n, p, f) => { n = `${W} ${n}`; try { p.er.length = 0; const v = await lim(f(), 15000, n); const o = await lim(p.evaluate(() => document.documentElement.scrollWidth - innerWidth), 3000, n); if (v === false) throw new Error('결과가 다름'); if (p.er.length) throw new Error(p.er[0]); if (o > 0) throw new Error('가로로 넘침 ' + o); ok++; } catch (e) { bad.push(n + ' — ' + e.message.slice(0, 160)); if (/^멈춤/.test(e.message)) { console.log(`시험을 멈춥니다(화면이 멈춤) · 통과 ${ok}`); bad.forEach(x => console.log('  ✗ ' + x)); process.exit(1); } } };
  const has = (p, s) => p.evaluate(s => !!document.querySelector(s), s);
  for (const [h, nm] of [['', '일정 없음'], ['#course-gyeongju-0', '국내'], ['#course-osaka-0', '해외']]) {
    const p = await mk(); await p.goto(U + '/klink/' + h); await p.waitForTimeout(3000); await p.evaluate(() => { const s = document.querySelector('.v2-splash'); if (s) s.remove(); });
    await T(nm + ' 열림', p, () => p.evaluate(h => !!document.querySelector('.appbar') && getComputedStyle(document.body).fontFamily.includes('Pretendard') && !!S.plan === !!h, h));
    for (const t of ['home', 'map', 'theme', 'plan', 'mine']) await T(`${nm} 탭 ${t}`, p, () => p.evaluate(async t => { go(t); await new Promise(r => setTimeout(r, 250)); return S.ui.tab === t; }, t));
    await T(nm + ' 경비 넣기', p, () => p.evaluate(async () => { expModal(); await new Promise(r => setTimeout(r, 200)); document.querySelector('#ex-a').value = '12,000'; document.querySelector('#ex-m').value = '시험'; document.querySelector('[data-cat=ticket]').click(); await new Promise(r => setTimeout(r, 100)); document.querySelector('#ex-ok').click(); return expList().some(x => x.memo === '시험' && x.amt === 12000); }));
    await T(nm + ' 여행 정보 창', p, () => p.evaluate(async () => { ACT.trip(); await new Promise(r => setTimeout(r, 200)); document.querySelector('[data-nt="2"]').click(); const e = document.querySelector('#t-e').value, s = document.querySelector('#t-s').value; closeModal(); return addDays(s, 1) === e; }));
    if (!h) { await T('첫 화면 날짜', p, () => p.evaluate(async () => { go('home'); const i = document.getElementById('hd-s'); i.value = addDays(ymd(new Date()), 9); i.dispatchEvent(new Event('change', { bubbles: true })); return !!S.ui.hd; }));
      await T('예산으로 찾기', p, async () => { await p.evaluate(() => ACT.budFind()); await p.waitForSelector('.t3-bn', { timeout: 12000 }); await p.evaluate(() => closeModal()); });
      await T('짜 둔 일정 확인', p, async () => { await p.evaluate(() => ACT.pasteOpen()); await p.fill('#pk-in', '1일차 불국사 → 석굴암'); await p.click('#pk-ok'); await p.waitForSelector('.pk-l li.ok,.pk-l li.unk'); await p.evaluate(() => closeModal()); }); continue; }
    await p.evaluate(() => go('plan'));
    for (const s of ['cost', 'prep', 'route']) await T(`${nm} ${s}`, p, () => p.evaluate(s => { S.ui.planSeg = s; renderPanel(); return document.querySelector('.v3-plan').innerText.length > 60; }, s));
    for (const [n, a, sel] of [['더 보기', "ACT.v3X('more')", '.v3-xm'], ['대신 갈 곳', "ACT.altGo('0:0')", '.scrim h3'], ['가기 좋은 날', 'ACT.goodDay()', '.t3-gd button'], ['바뀐 기록', 'ACT.hist()', '.scrim h3'], ['정산', 'ACT.settle()', '.scrim h3'], ['공유 창', 'ACT.shareSheet()', '.scrim'], ['예약 문자', 'ACT.booking()', '#bk-in'], ['떠나기 전', 'ACT.preGo()', '.scrim h3'], ['책자', 'ACT.book()', '#k-book .pg']]) await T(`${nm} ${n}`, p, async () => { await p.evaluate(a => { (0, eval)(a); }, a); await p.waitForSelector(sel); await p.evaluate(() => { const k = document.querySelector('#k-book [data-x]'); if (k) k.click(); else if (document.querySelector('.scrim')) closeModal(); }); });
    await T(nm + ' 순서 바꾸고 되돌리기', p, () => p.evaluate(() => { const back = undoSnap(), a = JSON.stringify(S.plan.days[0].stops); Plan.move(0, 0, 1); const m = JSON.stringify(S.plan.days[0].stops) !== a; back(); return m && JSON.stringify(S.plan.days[0].stops) === a; }));
    await T(nm + ' 비 오는 날', p, () => p.evaluate(() => { ACT.rainDay('0'); return S.plan.days.length > 0; }));
    await p.context().close();
  }
  const p = await mk();
  await T('홈', p, async () => { await p.goto(U + '/'); return p.evaluate(() => document.querySelectorAll('.ah-card').length > 3); });
  await T('검색창 바로 답', p, async () => { const i = await p.$('input[type=search]:visible'); await i.fill('25평'); await p.waitForSelector('.at-sg li.ans'); return (await p.$eval('.at-sg li.ans', e => e.innerText)).includes('82.64'); });
  await T('여행 목록 견주기', p, async () => { await p.goto(U + '/travel.html'); await p.click('.ht-cmp'); await p.evaluate(() => ['osaka', 'danang'].forEach(k => document.querySelector(`.hub-list a[href="/travel-${k}.html"]`).click())); await p.click('.ht-bar .go'); await p.waitForSelector('.ht-t'); });
  await T('맛집 오늘 여는 곳', p, async () => { await p.goto(U + '/food.html'); await p.click('[data-k=open]'); await p.waitForSelector('.ht-food .l li a'); });
  await T('여행 글 날짜 확인', p, async () => { await p.goto(U + '/travel-gyeongju.html'); await p.evaluate(() => { const i = document.querySelector('.cd input'), d = new Date(Date.now() + 9e8); i.value = d.toISOString().slice(0, 10); i.dispatchEvent(new Event('change', { bubbles: true })); }); await p.waitForSelector('.cd-r li'); });
  await T('대출 계산기', p, async () => { await p.goto(U + '/loan_calculator.html'); await p.fill('#principal', '100000000'); await p.fill('#rate', '4.5'); await p.fill('#years', '30'); await p.click('.at-tool button:has-text("계산")'); await p.waitForSelector('.cp-g svg'); if (await p.$eval('#monthlyPayment', e => e.textContent) !== '506,685원') return false; await p.fill('#cp-in', '1000000'); await p.click('.cp-r button'); return (await p.$eval('.cp-r p', e => e.innerText)).includes('1.97억'); });
  await T('하나씩 답하기', p, async () => { await p.goto(U + '/andong_trip_budget_calculator.html'); await p.click('.at-ask button'); for (let i = 0; i < 3; i++) await p.click('.at-step .n'); await p.waitForSelector('.at-cbar'); return !(await has(p, '.at-step')); });
  await T('검색', p, async () => { await p.goto(U + '/search.html?q=' + encodeURIComponent('오사카 여행')); await p.waitForFunction(() => /오사카/.test(document.querySelector('main').innerText) && document.querySelectorAll('main a[href*="osaka"]').length > 0); });
  for (const f of ['season-andong-food.html', 'guide-holidays-2027.html', 'shop-philips-sonicare.html', 'mbti-travel-test.html', 'tools.html']) await T(f, p, async () => { await p.goto(U + '/' + f); return p.evaluate(() => document.querySelectorAll('h1').length === 1); });
  await p.context().close();
}
await b.close(); console.log(`시험 ${ok + bad.length}개 · 통과 ${ok} · 틀림 ${bad.length}`); bad.forEach(x => console.log('  ✗ ' + x)); process.exit(bad.length ? 1 : 0);
