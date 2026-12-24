#!/usr/bin/env node
/* 화면 자동 훑기 (2026-12-24 대표 지시: 고칠 레이아웃을 매일 자동으로 찾기)
   NODE_PATH=$(npm root -g) node 도구/layout_scan.js <사이트 폴더> [YYYY-MM-DD] [쪽수=60] [먼저 볼 쪽,쉼표로]
   날마다 다른 쪽을 골라 휴대폰 360·PC 1280 으로 열고, 기계로 셀 수 있는 문제만 적는다. 문제인지는 사람이 화면을 보고 정한다. 사이트는 바꾸지 않는다. */
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), http = require('http');
const [root, day = new Date(Date.now() + 324e5).toISOString().slice(0, 10), n = '60', first = ''] = process.argv.slice(2);
const T = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { let f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (f.endsWith('/')) f += 'index.html'; if (!path.resolve(f).startsWith(path.resolve(root)) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': T[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
const pages = () => { const all = fs.readdirSync(root).filter(f => f.endsWith('.html') && !/^(404|google|naver)/.test(f) && !/http-equiv="refresh"/i.test(fs.readFileSync(path.join(root, f), 'utf8').slice(0, 3000))).sort(), k = +n, d = Math.floor(Date.parse(day) / 864e5);
  const a = first.split(',').filter(f => all.includes(f)), step = Math.max(1, Math.ceil(all.length / k)); return [...new Set([...a, ...all.filter((f, i) => i % step === d % step)])].slice(0, k); };
const look = () => {
  const V = innerWidth, H = innerHeight, o = [], nm = e => (e.tagName.toLowerCase() + (e.className && e.className.baseVal === undefined ? '.' + String(e.className).trim().split(/\s+/)[0] : '')).slice(0, 40), tx = e => (e.innerText || e.getAttribute('aria-label') || '').trim().replace(/\s+/g, ' ').slice(0, 40);
  const seen = e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 0 && r.height > 0 && c.visibility !== 'hidden' && +c.opacity > 0; };
  const over = document.documentElement.scrollWidth - V;
  if (over > 1) { const w = [...document.body.querySelectorAll('*')].filter(e => seen(e) && e.getBoundingClientRect().right > V + 1).pop(); o.push(['가로 넘침', over + 'px ' + (w ? nm(w) + ' ' + tx(w) : '')]); }
  for (const e of document.querySelectorAll('a,button,h1,h2,h3,span,p,td,th,label,summary')) { if (!seen(e) || !tx(e)) continue; const c = getComputedStyle(e);
    if (c.overflowX === 'hidden' && e.scrollWidth > e.clientWidth + 2 && e.clientWidth > 20) o.push(['글자 잘림', nm(e) + ' ' + tx(e)]); }
  for (const e of document.querySelectorAll('button,[role=button],select,input:not([type=hidden])')) { if (!seen(e)) continue; const r = e.getBoundingClientRect(); if (/checkbox|radio/.test(e.type || '') ? e.closest('label') : 0) continue; if (r.height < 24 || r.width < 24) o.push(['누를 곳 작음', nm(e) + ' ' + tx(e) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height)]); }
  for (const e of document.querySelectorAll('a[href],button')) if (seen(e) && !tx(e) && !e.title && !e.querySelector('img[alt]:not([alt=""]),svg title,[aria-label]')) o.push(['이름 없는 버튼', nm(e) + ' ' + (e.getAttribute('href') || '').slice(0, 40)]);
  const h = document.querySelector('h1'); if (h && seen(h)) { const y = h.getBoundingClientRect().top + scrollY; if (y > H * .5) o.push(['제목이 아래에', Math.round(y) + 'px']); }
  const len = Math.round(document.documentElement.scrollHeight / H); if (len > 14) o.push(['긴 화면', len + '화면']);
  for (const e of document.images) if (e.complete && !e.naturalWidth && seen(e) && e.src.startsWith(location.origin)) o.push(['깨진 그림', e.src.slice(-60)]);
  return o; };
(async () => {
  await new Promise(r => srv.listen(0, '127.0.0.1', r)); const base = `http://127.0.0.1:${srv.address().port}/`, L = pages(), b = await chromium.launch(), R = {}; let ok = 0;
  for (const [name, opt] of [['휴대폰', { viewport: { width: 360, height: 740 }, isMobile: true, hasTouch: true }], ['PC', { viewport: { width: 1280, height: 800 } }]]) {
    const c = await b.newContext({ ...opt, locale: 'ko-KR' }); await c.route('**/*', r => r.request().url().startsWith(base) ? r.continue() : r.abort());
    for (const f of L) { const p = await c.newPage(), er = []; p.on('pageerror', e => er.push(['자바스크립트 오류', e.message.slice(0, 100)])); p.on('dialog', d => d.dismiss());
      try { await p.goto(base + f, { waitUntil: 'load', timeout: 20000 }); await p.waitForTimeout(250); ok++; for (const [k, v] of [...er, ...await p.evaluate(look)]) { const g = (R[name + ' ' + k] = R[name + ' ' + k] || {}); (g[f] = g[f] || []).push(v); } } catch (e) { const g = (R[name + ' 열기 실패'] = R[name + ' 열기 실패'] || {}); g[f] = [e.message.split('\n')[0].slice(0, 100)]; }
      await p.close(); }
    await c.close(); }
  await b.close(); srv.close(); console.log(`${day} · ${L.length}쪽 · 연 횟수 ${ok}`);
  for (const [k, g] of Object.entries(R).sort((a, b) => Object.keys(b[1]).length - Object.keys(a[1]).length)) { const F = Object.entries(g); console.log(`\n■ ${k}: ${F.length}쪽`); F.slice(0, 5).forEach(([f, v]) => console.log(`  ${f} | ${v.length}곳 | ${[...new Set(v)].slice(0, 2).join(' / ')}`)); }
})();
