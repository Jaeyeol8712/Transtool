/* 2026-12-29 누리집 모든 쪽에서 글자 겹침·칸 밖·화면 밖·잘림·자바스크립트 오류·깨진 사진을 찾는다.
   쓰는 법: BASE=http://localhost:8770 NODE_PATH=$(npm root -g) node scripts/test/site_scan.mjs [너비 360] [파일 이름에 든 말] */
import { createRequire } from 'module'; import fs from 'fs'; import { SCAN } from './overlap.mjs';
const { chromium } = createRequire(import.meta.url)('playwright'), U = process.env.BASE || 'http://localhost:8770', W = +(process.argv[2] || 360), only = process.argv[3] || '', N = +(process.env.N || 6);
const L = fs.readdirSync('.').filter(f => f.endsWith('.html') && (!only || new RegExp(only).test(f)) && !/http-equiv="refresh"/i.test(fs.readFileSync(f, 'utf8').slice(0, 3000))); const res = {}, put = (k, f) => (res[k] = res[k] || []).push(f); let i = 0;
const b = await chromium.launch();
await Promise.all([...Array(N)].map(async () => { const c = await b.newContext({ viewport: { width: W, height: 800 }, locale: 'ko-KR', isMobile: W < 900, hasTouch: W < 900 }); await c.route(u => !/localhost/.test(u.host), r => r.abort());
  while (i < L.length) { const f = L[i++], p = await c.newPage(), E = []; p.on('pageerror', e => E.push(e.message)); try { await p.goto(U + '/' + f, { waitUntil: 'load', timeout: 20000 }); await p.waitForTimeout(500);
      const o = await p.evaluate(SCAN); for (const x of o) put(`${x.k} | ${x.a} | ${x.b}`, f); const w = await p.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth); if (w > 1) put('가로 넘침 ' + w, f); E.forEach(e => put('오류 | ' + e.slice(0, 140), f)); } catch (e) { put('못 엶 | ' + e.message.split('\n')[0].slice(0, 100), f); } await p.close(); } await c.close(); }));
await b.close(); const K = Object.entries(res).sort((a, b) => b[1].length - a[1].length); fs.writeFileSync(process.env.OUT || '/tmp/site_scan.json', JSON.stringify(res)); console.log(`쪽 ${L.length} · 문제 종류 ${K.length}`);
for (const [k, v] of K.slice(0, +(process.env.TOP || 60))) console.log(`${v.length}쪽 ${k.replace(/\s+/g, ' ').slice(0, 230)}  ← ${v.slice(0, 2).join(', ')}`);
