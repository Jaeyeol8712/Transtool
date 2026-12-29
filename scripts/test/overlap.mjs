// 2026-12-29 글자끼리 겹침·칸 밖으로 나감·잘림을 찾는다(대표가 휴대폰에서 '날짜 정하기'와 '이 창에 저장됨'이 겹친 것을 찾으심).
// SCAN 은 페이지 안에서 돌아 문제 목록을 돌려준다. smoke.mjs 와 site_scan.mjs 가 함께 쓴다.
export const SCAN = () => {
  const out = [], T = [], W = document.documentElement.clientWidth, seen = new Set();
  const nm = e => { let s = e.tagName.toLowerCase(); if (e.id) s += '#' + e.id; const c = String(e.className && e.className.baseVal === undefined ? e.className : '').trim().split(/\s+/).slice(0, 2).join('.'); return s + (c ? '.' + c : ''); };
  const path = e => { const a = []; for (let x = e, k = 0; x && x !== document.body && k < 3; x = x.parentElement, k++) a.unshift(nm(x)); return a.join(' > '); };
  const st = new Map(), S = e => { let v = st.get(e); if (!v) st.set(e, v = getComputedStyle(e)); return v; };
  const layer = e => { for (let x = e; x && x !== document.documentElement; x = x.parentElement) { const s = S(x); if (s.position === 'fixed' || s.position === 'sticky') return x; } return document.body; };
  const clip = (e, r) => { let l = r.left, t = r.top, R = r.right, b = r.bottom, sx = false; for (let x = e; x && x !== document.documentElement; x = x.parentElement) { const s = S(x); if (s.overflowX !== 'visible' || s.overflowY !== 'visible') { const q = x.getBoundingClientRect(); if (s.overflowX !== 'visible') { l = Math.max(l, q.left); R = Math.min(R, q.right); if (/auto|scroll/.test(s.overflowX)) sx = true; } if (s.overflowY !== 'visible') { t = Math.max(t, q.top); b = Math.min(b, q.bottom); } } if (s.position === 'fixed') break; } return { left: l, top: t, right: R, bottom: b, w: R - l, h: b - t, sx }; };
  /* 한쪽이 바탕이 있는 덮개(위 막대·아래 단추·창)라서 다른 쪽을 가리는 것은 겹쳐 보이지 않는다 */
  const solid = c => { const m = /rgba?\(([^)]+)\)/.exec(c); if (!m) return false; const v = m[1].split(/[ ,/]+/).filter(Boolean); return v.length < 4 || parseFloat(v[3]) >= .85; };
  const FLOAT = '#k-tray,.mv-pill,#mvbox,.toast,.undo,.at-skip,.v3-del';
  const covers = (a, b, x, y, r) => { if (a.closest(FLOAT)) return true; let up = false, pos = false; for (let e = a; e && !e.contains(b); e = e.parentElement) { const s = S(e); if (s.position !== 'static') pos = true; if (solid(s.backgroundColor) || /gradient|url/.test(s.backgroundImage)) { const q = e.getBoundingClientRect(); if (q.left <= r.left + 2 && q.right >= r.right - 2 && q.top <= y && q.bottom >= y) up = true; } } return up && pos; };
  const add = (k, a, b, x) => { const key = k + '|' + a + '|' + (b || ''); if (seen.has(key)) return; seen.add(key); out.push({ k, a, b, x }); };
  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n;
  while ((n = tw.nextNode())) {
    const d = n.data.trim(); if (!d) continue; const e = n.parentElement; if (!e || e.closest('script,style,noscript,template,svg,option,select,textarea,.at-skip')) continue;
    if (e.checkVisibility && !e.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true })) continue;
    if (/\bundefined\b|\bNaN\b|\[object/.test(d)) add('값', d.slice(0, 40), path(e));
    const g = document.createRange(); g.selectNodeContents(n);
    for (const r0 of g.getClientRects()) {
      if (r0.width < 3 || r0.height < 5) continue; const r = clip(e, r0); if (r.w < 3 || r.h < 5) continue;
      T.push({ n, e, d, r, L: layer(e) });
      if (!r.sx && (r.right > W + 1.5 || r.left < -1.5)) add('화면 밖', d.slice(0, 40), path(e), Math.round(r.right - W));
      let x = e, k = 0; while (x && x !== document.body && k < 4) { const s = S(x); if (s.display !== 'inline' && s.display !== 'contents' && (s.backgroundColor !== 'rgba(0, 0, 0, 0)' || parseFloat(s.borderLeftWidth) > 0 && s.borderLeftColor !== 'rgba(0, 0, 0, 0)')) { const q = x.getBoundingClientRect(); if (r.right > q.right + 2 || r.left < q.left - 2 || r.bottom > q.bottom + 5 || r.top < q.top - 5) add('칸 밖', d.slice(0, 40), path(x), Math.round(Math.max(r.right - q.right, q.left - r.left, r.bottom - q.bottom, q.top - r.top))); break; } x = x.parentElement; k++; }
    }
    const s = S(e); if (s.textOverflow === 'ellipsis' && s.overflowX !== 'visible' && e.scrollWidth > e.clientWidth + 1) add('잘림', d.slice(0, 40), path(e));
    if (s.webkitLineClamp && s.webkitLineClamp !== 'none' && e.scrollHeight > e.clientHeight + 3) add('잘림', d.slice(0, 40), path(e));
  }
  T.sort((a, b) => a.r.top - b.r.top);
  for (let i = 0; i < T.length; i++) for (let j = i + 1; j < T.length; j++) {
    const a = T[i], b = T[j]; if (b.r.top > a.r.bottom) break; if (a.n === b.n || a.L !== b.L) continue;
    const w = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left), h = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
    if (w > 3 && h > .4 * Math.min(a.r.h, b.r.h)) { const x = (Math.min(a.r.right, b.r.right) + Math.max(a.r.left, b.r.left)) / 2, y = (Math.min(a.r.bottom, b.r.bottom) + Math.max(a.r.top, b.r.top)) / 2; if (covers(a.e, b.e, x, y, b.r) || covers(b.e, a.e, x, y, a.r)) continue; add('겹침', a.d.slice(0, 30) + ' ✕ ' + b.d.slice(0, 30), path(a.e) + '  ✕  ' + path(b.e), Math.round(w) + 'x' + Math.round(h)); }
  }
  /* 누르는 것끼리 겹침 */
  const B = [...document.querySelectorAll('button,a[href],input:not([type=hidden]),select,summary')].filter(e => (!e.checkVisibility || e.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true })) && !e.closest('.maplibregl-map,svg')).flatMap(e => (S(e).display === 'inline' ? [...e.getClientRects()] : [e.getBoundingClientRect()]).map(q => ({ e, r: clip(e, q), L: layer(e) }))).filter(x => x.r.w > 4 && x.r.h > 4).sort((a, b) => a.r.top - b.r.top);
  for (let i = 0; i < B.length; i++) for (let j = i + 1; j < B.length; j++) {
    const a = B[i], b = B[j]; if (b.r.top > a.r.bottom) break; if (a.L !== b.L || a.e.contains(b.e) || b.e.contains(a.e)) continue;
    const w = Math.min(a.r.right, b.r.right) - Math.max(a.r.left, b.r.left), h = Math.min(a.r.bottom, b.r.bottom) - Math.max(a.r.top, b.r.top);
    if (w > 5 && h > 7) { const x = (Math.min(a.r.right, b.r.right) + Math.max(a.r.left, b.r.left)) / 2, y = (Math.min(a.r.bottom, b.r.bottom) + Math.max(a.r.top, b.r.top)) / 2; if (a.e.closest(FLOAT) || b.e.closest(FLOAT) || covers(a.e.parentElement, b.e, x, y, b.r) || covers(b.e.parentElement, a.e, x, y, a.r)) continue; add('누르는 곳 겹침', (a.e.innerText || a.e.ariaLabel || a.e.tagName).trim().slice(0, 24) + ' ✕ ' + (b.e.innerText || b.e.ariaLabel || b.e.tagName).trim().slice(0, 24), path(a.e) + '  ✕  ' + path(b.e), Math.round(w) + 'x' + Math.round(h)); }
  }
  document.querySelectorAll('img').forEach(i => { if (i.complete && !i.naturalWidth && i.getBoundingClientRect().width > 8 && (!i.checkVisibility || i.checkVisibility()) && /^(https?:\/\/localhost|\/)/.test(i.src)) add('깨진 사진', i.getAttribute('src'), path(i)); });
  return out;
};
