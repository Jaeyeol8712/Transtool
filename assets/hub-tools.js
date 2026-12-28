/* 2026-12-28 대표 컨펌 F38 여행지 나란히 견주기(여행 목록) · F39 맛집 오늘 여는 곳·가까운 순·지도(맛집 목록).
   값은 글과 K링크에 있는 것만 쓴다. 없으면 '확인 필요'. 위치는 거리 계산에만 쓰고 저장·전송하지 않는다. */
(function () {
  'use strict';
  var doc = document, $ = function (s, e) { return (e || doc).querySelector(s); }, $$ = function (s, e) { return [].slice.call((e || doc).querySelectorAll(s)); };
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); };
  var ev = function (n, p) { if (window.gtag) gtag('event', n, p || {}); }, get = function (u) { return fetch(u).then(function (r) { if (!r.ok) throw 0; return r.json(); }); };
  var NO = '<span class="no">확인 필요</span>';
  if (/travel/.test(location.pathname)) {
    var cond = $('.hub-cond'); if (!cond) return;
    var bt = doc.createElement('button'), bar = null, on = false, pick = [], D = null; bt.type = 'button'; bt.className = 'ht-cmp'; bt.setAttribute('aria-pressed', 'false'); bt.textContent = '여행지 견주기'; cond.insertAdjacentElement('afterend', bt);
    var links = function () { return $$('.hub-list a[href^="/travel-"]'); }, id = function (a) { return a.getAttribute('href').slice(8, -5); };
    var draw = function () {
      links().forEach(function (a) { var k = pick.indexOf(id(a)); a.classList.toggle('ht-on', on && k >= 0); if (on) { a.setAttribute('role', 'checkbox'); a.setAttribute('aria-checked', k >= 0); } else { a.removeAttribute('role'); a.removeAttribute('aria-checked'); } });
      if (!on) { if (bar) bar.remove(); bar = null; return; }
      if (!bar) { bar = doc.createElement('div'); bar.className = 'ht-bar'; doc.body.appendChild(bar); }
      bar.innerHTML = '<span role="status">' + (pick.length ? pick.length + '곳 골랐어요' : '두세 곳을 눌러 고르세요') + '</span><button type="button" class="off">그만두기</button><button type="button" class="go"' + (pick.length < 2 ? ' disabled' : '') + '>견주기</button>';
      $('.off', bar).onclick = function () { on = false; pick = []; bt.setAttribute('aria-pressed', 'false'); bt.focus(); draw(); }; $('.go', bar).onclick = show;
    };
    bt.onclick = function () { on = !on; pick = []; bt.setAttribute('aria-pressed', on); draw(); if (on) { D = D || get('/assets/compare.json'); ev('compare_open'); } };
    doc.addEventListener('click', function (e) { var a = on && e.target.closest && e.target.closest('.hub-list a[href^="/travel-"]'); if (!a) return; e.preventDefault(); var k = id(a), i = pick.indexOf(k); if (i >= 0) pick.splice(i, 1); else { if (pick.length === 3) pick.shift(); pick.push(k); } draw(); }, true);
    var show = function () { D.then(function (all) {
      var C = pick.map(function (k) { return all[k]; }).filter(Boolean), row = function (t, f) { var v = C.map(f); return v.every(function (x) { return !x; }) ? '' : '<tr><th scope="row">' + t + '</th>' + v.map(function (x) { return '<td>' + (x ? esc(x) : NO) + '</td>'; }).join('') + '</tr>'; };
      sheet('여행지 견주기', '<div class="ht-t"><table><thead><tr><th scope="col"><span class="at-sr">항목</span></th>' + C.map(function (c) { return '<th scope="col">' + esc(c.n) + '</th>'; }).join('') + '</tr></thead><tbody>'
        + row('날수', function (c) { return c.d; }) + row('1인 경비', function (c) { return c.c; }) + row('이동', function (c) { return c.m; }) + row('특징', function (c) { return c.t || '—'; }) + row('갈 곳', function (c) { return c.p ? c.p + '곳' : ''; })
        + '<tr><th scope="row">더 보기</th>' + C.map(function (c) { return '<td><a href="/' + c.u + '">글 보기</a>' + (c.k ? '<a class="b" href="/klink/#' + (c.k2 ? 'course-' + c.k + '-0' : c.k) + '">일정 짜기</a>' : '') + '</td>'; }).join('') + '</tr></tbody></table></div><p class="ht-n">경비에 넣은 것이 달라 괄호를 함께 보세요. 글에 적은 예상값이라 실제와 다를 수 있어요</p>'); ev('compare_show', { items: pick.join('+') });
    }).catch(function () { sheet('여행지 견주기', '<p>지금은 불러오지 못했어요. 잠시 뒤 다시 해 주세요.</p>'); }); };
  }
  function sheet(t, h) { var back = doc.activeElement, w = doc.createElement('div'); w.className = 'ht-sh'; w.innerHTML = '<div role="dialog" aria-modal="true" aria-label="' + esc(t) + '"><button type="button" class="x" aria-label="닫기">×</button><h2>' + esc(t) + '</h2>' + h + '</div>'; doc.body.appendChild(w);
    var end = function () { w.remove(); doc.removeEventListener('keydown', k, true); try { back.focus(); } catch (e) {} }, k = function (e) { if (e.key === 'Escape') end(); else if (e.key === 'Tab') { var f = $$('a,button', w), a = doc.activeElement; if (e.shiftKey && a === f[0]) { e.preventDefault(); f[f.length - 1].focus(); } else if (!e.shiftKey && a === f[f.length - 1]) { e.preventDefault(); f[0].focus(); } } };
    doc.addEventListener('keydown', k, true); $('.x', w).onclick = end; w.onclick = function (e) { if (e.target === w) end(); }; $('.x', w).focus(); return w; }

  if (/food/.test(location.pathname)) {
    var q = $('.hub-q'); if (!q) return;
    var box = doc.createElement('section'), S = null, st = { open: false, area: '', near: null, map: false, more: 0 }, mp = null; box.className = 'ht-food'; box.setAttribute('aria-label', '맛집 고르기');
    box.innerHTML = '<div class="r"><button type="button" data-k="open" aria-pressed="false">오늘 여는 곳</button><button type="button" data-k="near" aria-pressed="false">가까운 순</button><button type="button" data-k="map" aria-pressed="false">지도</button></div><div class="o" hidden></div>'; q.insertAdjacentElement('afterend', box);
    var wd = function () { return new Date(Date.now() + 9 * 36e5).getUTCDay(); }, hav = function (a, b, c, d) { var r = Math.PI / 180, x = (c - a) * r, y = (d - b) * r, z = Math.pow(Math.sin(x / 2), 2) + Math.cos(a * r) * Math.cos(c * r) * Math.pow(Math.sin(y / 2), 2); return 12742 * Math.asin(Math.sqrt(z)); };
    var list = function () { var d = wd(), L = S.filter(function (x) { return (!st.area || x.a === st.area) && (!st.open || (x.h && x.o.indexOf(d) < 0)); }); if (st.near) { L = L.filter(function (x) { return x.y; }).map(function (x) { x.km = hav(st.near[0], st.near[1], x.y, x.x); return x; }).sort(function (a, b) { return a.km - b.km; }); } return L; };
    var paint = function () {
      var o = $('.o', box), any = st.open || st.near || st.map; $$('.r button', box).forEach(function (b) { b.setAttribute('aria-pressed', !!st[b.getAttribute('data-k')]); }); o.hidden = !any; if (!any) { o.innerHTML = ''; mp = null; return; }
      var L = list(), n = 8 + st.more, areas = S.map(function (x) { return x.a; }).filter(function (x, i, a) { return a.indexOf(x) === i; });
      if (!$('.l', o)) o.innerHTML = '<label class="s">지역 <select><option value="">전체</option>' + areas.map(function (a) { return '<option>' + esc(a) + '</option>'; }).join('') + '</select></label><p class="n" role="status"></p><div class="m" hidden></div><ul class="l"></ul><button type="button" class="mr">더 보기</button><p class="ht-n">글을 쓸 때 확인한 시간이에요. 임시로 쉴 수 있으니 전화로 확인하고 가세요</p>';
      var se = $('select', o); se.value = st.area; se.onchange = function () { st.area = se.value; st.more = 0; paint(); }; $('.n', o).textContent = L.length + '곳' + (st.open ? ' · 오늘(' + '일월화수목금토'[wd()] + ') 여는 곳' : '');
      $('.l', o).innerHTML = L.slice(0, n).map(function (x) { return '<li><a href="' + esc(x.u) + '"><b>' + esc(x.n) + '</b><small>' + esc([x.g, x.d, x.km != null && st.near ? (x.km < 1 ? Math.round(x.km * 10) * 100 + 'm' : x.km.toFixed(1) + 'km') : ''].filter(Boolean).join(' · ')) + '</small><small>' + (x.h ? esc(x.h) : '영업시간 확인 필요') + '</small></a></li>'; }).join('') || '<li class="e">맞는 곳이 없어요. 지역을 바꿔 보세요</li>';
      var mr = $('.mr', o); mr.hidden = L.length <= n; mr.onclick = function () { st.more += 12; paint(); }; $('.m', o).hidden = !st.map; if (st.map) drawMap($('.m', o), L.filter(function (x) { return x.y; }));
    };
    var lib = function () { return lib.p || (lib.p = new Promise(function (ok, no) { var c = doc.createElement('link'); c.rel = 'stylesheet'; c.href = '/klink/lib/maplibre-gl-4.7.1.css'; doc.head.appendChild(c); var s = doc.createElement('script'); s.src = '/klink/lib/maplibre-gl-4.7.1.js'; s.onload = ok; s.onerror = no; doc.head.appendChild(s); })); };
    var drawMap = function (el, L) { lib().then(function () {
      if (!mp || !el.contains(mp.getContainer())) { el.innerHTML = '<div class="c"></div>'; mp = new maplibregl.Map({ container: el.firstChild, style: 'https://tiles.openfreemap.org/styles/liberty', center: [127.8, 36.2], zoom: 6, attributionControl: { compact: true }, cooperativeGestures: true, locale: { 'CooperativeGesturesHandler.MobileHelpText': '두 손가락으로 지도를 움직이세요', 'CooperativeGesturesHandler.WindowsHelpText': 'Ctrl을 누르고 굴리면 확대돼요', 'CooperativeGesturesHandler.MacHelpText': '⌘을 누르고 굴리면 확대돼요' } }); mp._m = []; }
      mp._m.forEach(function (m) { m.remove(); }); mp._m = []; if (!L.length) return; var b = new maplibregl.LngLatBounds();
      L.forEach(function (x) { var e = doc.createElement('button'); e.type = 'button'; e.className = 'ht-pin'; e.setAttribute('aria-label', x.n); var p = new maplibregl.Popup({ offset: 14, closeButton: false }).setHTML('<a class="ht-pop" href="' + esc(x.u) + '"><b>' + esc(x.n) + '</b><small>' + esc(x.d) + (x.w ? ' · 위치는 근처예요' : '') + '</small><small>' + esc(x.h || '영업시간 확인 필요') + '</small></a>'); mp._m.push(new maplibregl.Marker({ element: e }).setLngLat([x.x, x.y]).setPopup(p).addTo(mp)); b.extend([x.x, x.y]); }); mp.fitBounds(b, { padding: 40, maxZoom: 14, duration: 0 });
    }).catch(function () { el.innerHTML = '<p class="e">지도를 불러오지 못했어요</p>'; }); };
    box.addEventListener('click', function (e) { var b = e.target.closest('.r button'); if (!b) return; var k = b.getAttribute('data-k'), go = function () { (S ? Promise.resolve(S) : get('/assets/shops.json').then(function (a) { return S = a; })).then(paint); }; ev('food_pick', { k: k }); st.more = 0;
      if (k === 'near' && !st.near) { if (!navigator.geolocation) return; b.textContent = '찾는 중…'; navigator.geolocation.getCurrentPosition(function (p) { b.textContent = '가까운 순'; st.near = [p.coords.latitude, p.coords.longitude]; go(); }, function () { b.textContent = '위치를 켜 주세요'; setTimeout(function () { b.textContent = '가까운 순'; }, 2200); }, { timeout: 10000, maximumAge: 120000 }); return; }
      if (k === 'near') st.near = null; else st[k] = !st[k]; go(); });
  }
})();
