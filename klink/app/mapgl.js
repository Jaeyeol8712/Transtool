'use strict';
/* =========================================================
   실제 지도 (2026-11-12 K링크 2단계): MapLibre GL + OpenFreeMap(OSM) 타일, 키·요금 없음.
   Map2D 와 같은 함수(mount·showKorea·showWorld·showRegion·showRoute·refresh·focusOn·zoomBy·set3d)를 내놓는다.
   WebGL이 없거나 지도 스타일을 못 받으면 예전 SVG 지도(MapSVG)로 자동 전환한다.
   ========================================================= */
const MapGL = (() => {
  const STYLE = 'https://tiles.openfreemap.org/styles/liberty';
  const FONT = '"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR","Noto Sans CJK KR","PingFang SC","Hiragino Sans",sans-serif';
  const insts = new Map();
  let I = null, mode = null, ctx = {};
  const EMPTY = { type: 'FeatureCollection', features: [] };

  function create(el) {
    el.innerHTML = '';
    const map = new maplibregl.Map({ container: el, style: STYLE, center: [127.8, 36.2], zoom: 6, attributionControl: { compact: true },
      dragRotate: false, pitchWithRotate: false, localIdeographFontFamily: FONT, fadeDuration: 0, maxPitch: 65 });
    map.touchZoomRotate.disableRotation();
    const inst = { el, map, ready: false, queue: null, markers: [], lang: null, is3d: false };
    map.once('style.load', () => {
      inst.ready = true; restyle(inst.map); addLayers(inst);
      const q = inst.queue; inst.queue = null; if (q) q();
    });
    map.on('error', e => { if (!inst.ready && e && e.error && /style|Failed to fetch|NetworkError/i.test(String(e.error.message || e.error))) glFail(); });
    map.on('click', e => { const t = e.originalEvent && e.originalEvent.target; if (t && t.closest && t.closest('.gm')) return; if (I === inst && ctx.onBg) ctx.onBg(); });
    map.on('zoom', () => { if (I === inst) labelVis(); });
    map.on('moveend', () => { if (I === inst && mode === 'region') clusterPins(inst); if (I === inst && (mode === 'korea' || mode === 'world')) declutter(inst); });
    map.on('click', 'dist-fill', e => { if (I !== inst || mode !== 'region' || !ctx.onDistrict) return; const t = e.originalEvent && e.originalEvent.target; if (t && t.closest && t.closest('.gm')) return;
      const f = e.features && e.features[0]; if (f && f.properties.id !== ctx.district && map.getZoom() < 13) ctx.onDistrict(f.properties.id); });
    /* 작은 지도 칸에서는 출처 글을 5초 뒤 ⓘ로 접는다(누르면 다시 펼쳐진다) */
    if (el.id === 'rbox' || window.innerWidth < 980) setTimeout(() => { const a = el.querySelector('.maplibregl-ctrl-attrib.maplibregl-compact-show'); if (a) { a.classList.remove('maplibregl-compact-show'); a.removeAttribute('open'); } }, 5000);
    insts.set(el, inst);
    return inst;
  }
  /* 2026-12-07 리디자인: 시안 색감(연회색 땅·하늘색 바다·흰 도로·옅은 초록 공원)으로 바탕 지도 색을 바꾼다 */
  function restyle(m) {
    const set = (id, k, v) => { try { m.setPaintProperty(id, k, v); } catch (e) {} };
    for (const l of m.getStyle().layers) {
      const id = l.id;
      if (l.type === 'background') set(id, 'background-color', '#EEF0F2');
      else if (l.type === 'fill' && /water|ocean|lake|river/.test(id)) set(id, 'fill-color', '#C9DDF2');
      else if (l.type === 'line' && /water|river|waterway/.test(id)) set(id, 'line-color', '#B9D2EE');
      else if (l.type === 'fill' && /park|grass|wood|forest|landcover|green|cemetery|pitch/.test(id)) { set(id, 'fill-color', '#DDEBD8'); set(id, 'fill-opacity', 0.8); }
      else if (l.type === 'fill' && /landuse|residential|industrial|commercial/.test(id)) set(id, 'fill-color', '#E9ECEF');
      else if (l.type === 'fill' && /building/.test(id)) { set(id, 'fill-color', '#E3E6EA'); set(id, 'fill-outline-color', '#D7DBE1'); }
      else if (l.type === 'fill-extrusion') set(id, 'fill-extrusion-color', '#E3E6EA');
      else if (l.type === 'line' && /casing/.test(id) && /road|highway|bridge|tunnel|street|path/.test(id)) set(id, 'line-color', '#DADEE5');
      else if (l.type === 'line' && /motorway|trunk/.test(id) && !/casing/.test(id)) set(id, 'line-color', '#FBE3A6');
      else if (l.type === 'line' && /road|highway|bridge|tunnel|street|primary|secondary|tertiary|minor|service/.test(id) && !/rail|transit/.test(id)) set(id, 'line-color', '#FFFFFF');
      else if (l.type === 'line' && /boundary|admin/.test(id)) set(id, 'line-color', '#B8BFCC');
      else if (l.type === 'symbol') { set(id, 'text-color', /water|ocean|sea|lake/.test(id) ? '#2F5F96' : '#596275'); set(id, 'text-halo-color', 'rgba(255,255,255,.9)'); }
    }
  }
  function addLayers(inst) {
    const m = inst.map;
    m.addSource('dist', { type: 'geojson', data: EMPTY }); m.addSource('route', { type: 'geojson', data: EMPTY });
    m.addLayer({ id: 'dist-fill', type: 'fill', source: 'dist', paint: { 'fill-color': ['case', ['get', 'on'], '#2443E8', ['get', 'saved'], '#FF4F7B', '#2443E8'], 'fill-opacity': ['case', ['get', 'on'], 0.1, ['get', 'saved'], 0.06, 0.035] } });
    m.addLayer({ id: 'dist-line', type: 'line', source: 'dist', paint: { 'line-color': ['case', ['get', 'on'], '#2443E8', '#7F92EE'], 'line-width': ['case', ['get', 'on'], 2.2, 1.3], 'line-opacity': 0.7, 'line-dasharray': [3, 2] } });
    m.addLayer({ id: 'route-case', type: 'line', source: 'route', layout: { 'line-cap': 'round', 'line-join': 'round' }, paint: { 'line-color': '#fff', 'line-width': 8, 'line-opacity': 0.9 } });
    m.addLayer({ id: 'route-dash', type: 'line', source: 'route', filter: ['==', ['get', 's'], 1], layout: { 'line-cap': 'butt', 'line-join': 'round' }, paint: { 'line-color': ['get', 'c'], 'line-width': 3.5, 'line-dasharray': [1.6, 1.4] } });
    m.addLayer({ id: 'route-line', type: 'line', source: 'route', filter: ['!=', ['get', 's'], 1], layout: { 'line-cap': 'round', 'line-join': 'round' }, paint: { 'line-color': ['get', 'c'], 'line-width': 4.5 } });
  }
  // 지도 글자: 고른 언어 이름이 있는 것만 보여 준다(외국어 글자가 잔뜩 깔리지 않게).
  // 한국 지도를 한국어로 볼 때는 원래 이름(한글)을 쓰고, 영어는 로마자 이름으로 채운다. 나라·도시 이름만 예외로 로마자를 보탠다.
  function setLabels(inst) {
    const L = S.lang, kr = mode === 'korea' || (ctx.r && REGIONS[ctx.r] && !isOv(ctx.r));
    const key = L + (kr ? ':kr' : ':ov'); if (inst.lang === key) return; inst.lang = key;
    const m = inst.map, nm = ['get', 'name:' + L], loose = L === 'en' || (L === 'ko' && kr);
    inst.filt = inst.filt || {};
    for (const l of m.getStyle().layers) {
      if (l.type !== 'symbol' || !l.layout || !l.layout['text-field']) continue;
      if (!JSON.stringify(l.layout['text-field']).includes('name')) continue;
      const city = /country|state|city|capital|continent|town/.test(l.id), poi = /poi|transit|airport|aerialway/.test(l.id);
      let tf;
      if (L === 'en') tf = ['coalesce', nm, ['get', 'name_en'], ['get', 'name:latin'], ['get', 'name']];
      else if (loose) tf = ['coalesce', nm, ['get', 'name']];
      else tf = city ? ['coalesce', nm, ['get', 'name:latin'], ['get', 'name']] : ['coalesce', nm, ''];
      try { m.setLayoutProperty(l.id, 'text-field', tf); } catch (e) {}
      if (poi) {   // 고른 언어 이름이 없는 가게·정류장은 아이콘째 숨긴다
        if (!(l.id in inst.filt)) inst.filt[l.id] = m.getFilter(l.id) || null;
        const base = inst.filt[l.id];
        try { m.setFilter(l.id, loose ? base : (base ? ['all', base, ['has', 'name:' + L]] : ['has', 'name:' + L])); } catch (e) {}
      }
    }
  }
  function glOK() {
    if (!window.maplibregl) return false;
    try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch (e) { return false; }
  }
  function mount(el) {
    for (const [k, v] of insts) if (!k.isConnected) { try { v.map.remove(); } catch (e) {} insts.delete(k); }
    I = insts.get(el) || create(el);
    requestAnimationFrame(() => { if (I && I.el === el) I.map.resize(); });
  }
  const run = f => { const inst = I; if (inst.ready) { setLabels(inst); f(inst); } else inst.queue = () => { setLabels(inst); f(inst); }; };
  function clear(inst) { inst.markers.forEach(mk => mk.remove()); inst.markers = []; (inst.cl || []).forEach(m => m.remove()); inst.cl = []; inst.map.getSource('dist').setData(EMPTY); inst.map.getSource('route').setData(EMPTY); }
  function marker(inst, lng, lat, el, anchor = 'center', offset) {
    const mk = new maplibregl.Marker({ element: el, anchor, offset }).setLngLat([lng, lat]).addTo(inst.map); inst.markers.push(mk); return mk;
  }
  const mkEl = (tag, cls, html, onClick) => { const el = document.createElement(tag); el.className = 'gm ' + cls; el.innerHTML = html;
    if (onClick) el.addEventListener('click', ev => { ev.stopPropagation(); onClick(); }); return el; };
  function pads() {
    const r = I.el.getBoundingClientRect(), desk = window.innerWidth >= 980;
    const sheet = desk || ctx.noSheet ? 0 : (parseFloat(getComputedStyle(document.getElementById('app')).getPropertyValue('--sheet-px')) || r.height * 0.38);
    const t = Math.min(desk ? 90 : 116, r.height * .25), b = r.height < 320 ? 66 : Math.min(sheet + 24, Math.max(24, r.height - t - 120));   // 작은 지도 칸: 아래 출처 글이 장소를 덮지 않게 (2026-12-23)
    return { top: ctx.top != null ? ctx.top + 20 : t, bottom: b, left: r.height < 320 ? 44 : 28, right: desk ? 76 : 56 };
  }
  const bboxOf = pts => { const b = new maplibregl.LngLatBounds(); pts.forEach(p => b.extend([p[0], p[1]])); return b; };
  function fit(pts, maxZoom, dur = 600) { if (!pts.length) return; I.map.fitBounds(bboxOf(pts), { padding: pads(), maxZoom, duration: dur, pitch: I.is3d ? 55 : 0 }); }
  function labelVis() {
    if (!I) return; const z = I.map.getZoom(), mob = window.innerWidth < 980;
    I.el.classList.toggle('gl-lbl-off', mode === 'region' && !ctx.district && z < (mob ? 13.2 : 12.4));
    I.el.classList.toggle('gl-minor-off', mode === 'world' && z < 4.6);
    I.el.classList.toggle('gl-dist-off', mode === 'region' && z >= 13.6);
  }

  /* 2026-12-14 지역이 많아져도 깔끔하게: 처음엔 큰 도시만, 확대할수록 작은 도시가 단계적으로 나타난다.
     보이는 것끼리도 이름표가 겹치면 덜 중요한 쪽은 작은 점만 남긴다. 저장한 장소가 있는 지역은 항상 보인다. */
  const KR_TOP = ['seoul', 'busan', 'jeju', 'gyeongju', 'gangneung', 'jeonju', 'yeosu', 'sokcho', 'tongyeong', 'incheon', 'daegu', 'gwangju', 'daejeon', 'andong', 'pohang', 'chuncheon', 'mokpo', 'suncheon', 'namhae', 'pyeongchang'];
  const regPri = r => { const t = KR_TOP.indexOf(r); return (t >= 0 ? t : OV_TOP.has(r) ? 0 : 100) * 1e3 - PLACES.filter(x => x.r === r).length; };
  function tierOf(ms) {   // 중요도 순위 → 나타나는 확대 단계(0, 0.9, 1.7)
    const o = ms.slice().sort((a, b) => (+a.getElement().dataset.p) - (+b.getElement().dataset.p)), nTop = mode === 'korea' ? KR_TOP.length : OV_TOP.size;
    o.forEach((m, k) => { const r = m.getElement().dataset.r, saved = S.saved.some(id => PBY[id] && PBY[id].r === r);
      m.getElement().dataset.t = saved || k < nTop ? 0 : k < nTop * 2.5 ? 0.9 : 1.7; });
  }
  function declutter(inst) {
    if (inst.baseZ == null) return;
    const ms = inst.markers.filter(m => m.getElement().classList.contains('g-reg')), z = inst.map.getZoom() - inst.baseZ;
    ms.forEach(m => { const el = m.getElement(); el.classList.remove('g-x'); el.classList.toggle('g-h', z + 0.05 < +el.dataset.t); });
    const it = ms.filter(m => !m.getElement().classList.contains('g-h')).map(m => { const el = m.getElement(), sp = el.querySelector('span');
      return { el, p: +el.dataset.p || 0, a: sp ? sp.getBoundingClientRect() : null, b: el.querySelector('i').getBoundingClientRect() }; }).sort((x, y) => x.p - y.p);
    const hit = (u, v, g) => u.left < v.right + g && u.right + g > v.left && u.top < v.bottom + g && u.bottom + g > v.top;
    const keep = [];
    it.forEach(x => { const ok = x.a && !keep.some(v => hit(x.a, v, 2));
      if (ok) { keep.push(x.a, x.b); x.el.style.zIndex = 3; } else { x.el.classList.add('g-x'); x.el.style.zIndex = 1; } });
  }
  const startDeclutter = inst => { inst.baseZ = inst.map.getZoom(); tierOf(inst.markers.filter(m => m.getElement().classList.contains('g-reg'))); requestAnimationFrame(() => declutter(inst)); };
  /* ---------- 한국 전체 ---------- */
  function showKorea(opts) {
    clearTimeout(focusT);
    ctx = opts || {}; mode = 'korea';
    run(inst => { clear(inst); set3dRaw(inst, false);
      for (const r of KR_IDS) { const n = PLACES.filter(x => x.r === r).length, f = S.saved.filter(id => PBY[id].r === r).length;
        marker(inst, REGIONS[r].lng, REGIONS[r].lat, mkEl('button', 'g-reg', `<i></i><span>${esc(rn(r))}<small>${T.spots(n)}${f ? ` · <span class="hrt">✓${f}</span>` : ''}</small></span>`, () => ctx.onRegion(r)), 'left', [-9, 0]).getElement().dataset.p = regPri(r), inst.markers[inst.markers.length - 1].getElement().dataset.r = r; }
      fit([[124.9, 33.1], [130.9, 38.4]], 7.2, 0); labelVis(); startDeclutter(inst); });
  }
  /* ---------- 해외 전체 ---------- */
  const OV_TOP = new Set(['tokyo', 'osaka', 'fukuoka', 'sapporo', 'okinawa', 'taipei', 'hongkong', 'shanghai', 'hanoi', 'danang', 'hochiminh', 'bangkok', 'singapore', 'kualalumpur', 'cebu', 'guam']);
  function showWorld(opts) {
    clearTimeout(focusT);
    ctx = opts || {}; mode = 'world';
    run(inst => { clear(inst); set3dRaw(inst, false);
      for (const r of OV_IDS) { const f = S.saved.filter(id => PBY[id].r === r).length;
        marker(inst, REGIONS[r].lng, REGIONS[r].lat, mkEl('button', 'g-reg sm' + (OV_TOP.has(r) || f ? '' : ' minor'), `<i></i><span>${esc(rn(r))}${f ? `<small><span class="hrt">✓${f}</span></small>` : ''}</span>`, () => ctx.onRegion(r)), 'left', [-7, 0]).getElement().dataset.p = regPri(r), inst.markers[inst.markers.length - 1].getElement().dataset.r = r; }
      fit(OV_IDS.map(r => [REGIONS[r].lng, REGIONS[r].lat]), 6, 0); labelVis(); startDeclutter(inst); });
  }
  /* ---------- 지역·구역 ---------- */
  const ringPts = g => g.flat(2);
  let focusT = 0;
  function showRegion(r, opts) {
    clearTimeout(focusT);
    ctx = Object.assign({}, opts || {}, { r }); mode = 'region';
    run(inst => { draw(inst, r, true); });
  }
  function draw(inst, r, refit) {
    clear(inst);
    const reg = GEO.regions[r];
    inst.map.getSource('dist').setData({ type: 'FeatureCollection', features: reg.districts.map(d => ({ type: 'Feature', properties: { id: d.id, on: d.id === ctx.district, saved: d.ids.some(isSaved) }, geometry: { type: 'MultiPolygon', coordinates: d.g } })) });
    // 구역 이름은 지도에 띄우지 않는다(핀과 겹침) — 패널의 '구역 둘러보기'와 점선 구역으로 고른다
    const list = PLACES.concat(evPins(r, ctx.sel)).filter(p => p.r === r && !p.na && kindOk(p) && condOk(p) && (!ctx.district || p.dist === ctx.district || isSaved(p.id) || p.id === ctx.sel))
      .sort((a, b) => ((a.id === ctx.sel) - (b.id === ctx.sel)) || (isSaved(a.id) - isSaved(b.id)));
    for (const p of list) {
      const sel = p.id === ctx.sel, sv = isSaved(p.id);
      const ph = typeof spotOf === 'function' ? ((spotOf(p.id) || {}).s || {}).photo : null;   // 2026-12-07 리디자인: 사진이 있는 곳은 사진 핀
      const el = ph && ph.src ? mkEl('button', 'g-pin g-ph' + (sel ? ' on' : '') + (sv ? ' saved' : '') + (shutAll(p) ? ' t6-shut' : ''), `<span class="d" style="--c:${CATS[p.c].col}"><img src="${esc(ph.src)}" alt="" loading="lazy" decoding="async">${sv ? '<em>✓</em>' : ''}</span><span class="lb">${esc(pn(p.id))}</span>`, () => ctx.onPlace && ctx.onPlace(p.id))
        : mkEl('button', 'g-pin' + (sel ? ' on' : '') + (sv ? ' saved' : '') + (shutAll(p) ? ' t6-shut' : ''), `<span class="d" style="--c:${CATS[p.c].col}">${catIcon(p.c)}${sv ? '<em>✓</em>' : ''}</span><span class="lb">${esc(pn(p.id))}</span>`, () => ctx.onPlace && ctx.onPlace(p.id));
      el.setAttribute('aria-label', pn(p.id));
      const mk = marker(inst, p.lng, p.lat, el, 'top', [0, ph && ph.src ? -24 : -15]); mk._p = p; mk._fix = sel || sv; mk.getElement().setAttribute('aria-label', pn(p.id)); if (sel) mk.getElement().style.zIndex = 5; else if (sv) mk.getElement().style.zIndex = 3;
    }
    if (refit) {
      const focus = ctx.district && reg.districts.find(d => d.id === ctx.district);
      if (focus) fit(ringPts(focus.g), 15.5);
      else { let rp = PLACES.filter(p => p.r === r && !p.far && !p.na); if (!rp.length) rp = PLACES.filter(p => p.r === r); fit(rp.map(p => [p.lng, p.lat]), 14); }
      if (ctx.sel && PBY[ctx.sel]) { const want = ctx.sel, wr = r; clearTimeout(focusT); focusT = setTimeout(() => { if (mode === 'region' && ctx.r === wr && ctx.sel === want) focusOn(PBY[want].lat, PBY[want].lng); }, 650); }
    }
    labelVis(); clusterPins(inst);
  }
  /* 2026-12-07 묶음 핀: 화면에서 46px 안에 겹치는 핀은 하나로 묶고 개수를 보여 준다. 누르면 그 묶음으로 확대. 고른 곳·담은 곳은 묶지 않는다 */
  function clusterPins(inst) {
    (inst.cl || []).forEach(m => m.remove()); inst.cl = [];
    const ms = inst.markers.filter(m => m._p); ms.forEach(m => { m.getElement().style.display = ''; });
    if (mode !== 'region' || inst.map.getZoom() >= 15.5) return;
    const R = 46, pts = ms.filter(m => !m._fix).map(m => ({ m, q: inst.map.project([m._p.lng, m._p.lat]) })), used = new Set();
    for (const a of pts) {
      if (used.has(a)) continue;
      const g = pts.filter(b => !used.has(b) && Math.hypot(a.q.x - b.q.x, a.q.y - b.q.y) < R);
      if (g.length < 2) continue;
      g.forEach(b => { used.add(b); b.m.getElement().style.display = 'none'; });
      const lng = g.reduce((s, b) => s + b.m._p.lng, 0) / g.length, lat = g.reduce((s, b) => s + b.m._p.lat, 0) / g.length;
      const ph = g.map(b => ((typeof spotOf === 'function' ? (spotOf(b.m._p.id) || {}).s : null) || {}).photo).find(x => x && x.src);
      const el = mkEl('button', 'g-cl', `${ph ? `<img src="${esc(ph.src)}" alt="" loading="lazy">` : ''}<b>${g.length}</b>`, () => { fit(g.map(b => [b.m._p.lng, b.m._p.lat]), 16.5); });
      el.setAttribute('aria-label', g.map(b => pn(b.m._p.id)).slice(0, 3).join(', ') + (g.length > 3 ? ` +${g.length - 3}` : ''));
      const mk = new maplibregl.Marker({ element: el, anchor: 'center' }).setLngLat([lng, lat]).addTo(inst.map); inst.cl.push(mk);
    }
  }
  /* K131 미리 보기: 길을 따라 점이 움직인다 */
  function travel(xy, ms, c) { if (!I || !I.map || xy.length < 2) return; const el = mkEl('div', 'g-go', ''); el.style.setProperty('--c', c); const mk = new maplibregl.Marker({ element: el, anchor: 'center' }).setLngLat(xy[0]).addTo(I.map); I.markers.push(mk); wayRun(xy, ms, q => mk.setLngLat(q), () => mk.remove()); }
  function refresh(opts) { Object.assign(ctx, opts || {}); if (mode === 'region' && I) run(inst => draw(inst, ctx.r, false)); }

  /* ---------- 날짜별 동선 ---------- */
  function showRoute(plan, i, opts) {
    ctx = Object.assign({ noSheet: true }, opts || {}, { r: plan.days[i].r }); mode = 'route';
    run(inst => { clear(inst);
      const day = plan.days[i], r = day.r, sc = scheduleDay(plan, i), stay = STAY_BY[plan.stays[r]], col = LINE[i % LINE.length];
      const pts = [{ k: 'stay', lat: stay.lat, lng: stay.lng }];
      sc.rows.forEach(o => { const id = o.e.id; if (id && PBY[id].r === r) pts.push({ k: o.e.k, id, n: o.num, lat: PBY[id].lat, lng: PBY[id].lng }); });
      pts[0].id = stay.id; const put = () => { try { inst.map.getSource('route').setData(wayFC(pts, r, col)); } catch (e) {} }; put(); if (wayHas(r) && !(WYG[r] && WYD[r])) { const c0 = ctx; Promise.all([wayLoad([r]), wayGeo([r])]).then(() => { if (mode === 'route' && ctx === c0) put(); }); }
      marker(inst, stay.lng, stay.lat, mkEl('div', 'g-stay', `${ICONS.house}<span class="lb">${esc(sn(stay.id))}</span>`), 'center');
      for (const p of pts.slice(1)) {
        const el = mkEl('button', 'g-num' + (p.k === 'meal' ? ' meal' : ''), `<b style="--c:${col}">${p.n || ''}</b><span class="lb">${esc(pn(p.id))}</span>`, () => selectPlace(p.id));
        marker(inst, p.lng, p.lat, el, 'center');
      }
      fit(pts.map(p => [p.lng, p.lat]), 15); labelVis(); });
  }

  /* ---------- 카메라 ---------- */
  function focusOn(lat, lng, k) { if (!I) return; const z = Math.max(I.map.getZoom(), k ? 12 + k : 14.2); I.map.easeTo({ center: [lng, lat], zoom: Math.min(z, 16.5), padding: pads(), duration: 600 }); }
  function zoomBy(f) { if (I) I.map.easeTo({ zoom: I.map.getZoom() + Math.log2(f), duration: 280 }); }
  function onResize() { if (I) I.map.resize(); }
  function set3dRaw(inst, on) {
    const m = inst.map; inst.is3d = on;
    if (on && !m.getLayer('bld3d')) {
      const src = Object.keys(m.getStyle().sources).find(s => m.getStyle().sources[s].type === 'vector');
      if (src) m.addLayer({ id: 'bld3d', type: 'fill-extrusion', source: src, 'source-layer': 'building', minzoom: 13,
        paint: { 'fill-extrusion-color': '#E3E7F0', 'fill-extrusion-height': ['coalesce', ['get', 'render_height'], 8], 'fill-extrusion-base': ['coalesce', ['get', 'render_min_height'], 0], 'fill-extrusion-opacity': 0.88 } }, 'dist-fill');
    }
    if (m.getLayer('bld3d')) m.setLayoutProperty('bld3d', 'visibility', on ? 'visible' : 'none');
  }
  function set3d(on) {
    if (!I) return; run(inst => { set3dRaw(inst, on);
      inst.map.easeTo({ pitch: on ? 55 : 0, zoom: on ? Math.max(inst.map.getZoom(), 15) : inst.map.getZoom(), padding: pads(), duration: 800 }); });
  }
  return { STYLE, restyle, glOK, mount, showKorea, showWorld, showRegion, showRoute, travel, refresh, focusOn, zoomBy, onResize, set3d, gl: true,
    get mode() { return mode; }, get host() { return I && I.el; } };
})();

// 지도 선택: 실제 지도를 쓰고, 안 되면 SVG 지도로. 둘 다 같은 함수 이름을 쓴다.
let USE_GL = false, LIBS = !!window.d3, libP = null;
/* 2026-12-23 K5 첫 화면 빨리 열기: 지도 도구는 처음 쓸 때(PC는 바로, 휴대폰은 화면이 다 뜬 뒤 미리) 받아 온다 */
function klLibs() {
  if (libP) return libP;
  const js = u => new Promise(ok => { const s = document.createElement('script'); s.src = u; s.async = true; s.onload = () => ok(true); s.onerror = () => ok(false); document.head.appendChild(s); });
  const css = document.createElement('link'); css.rel = 'stylesheet'; css.href = 'lib/maplibre-gl-4.7.1.css'; document.head.appendChild(css);
  libP = Promise.all([window.d3 ? true : js('lib/d3-7.8.5.min.js'), window.maplibregl ? true : js('lib/maplibre-gl-4.7.1.js')]).then(() => {
    LIBS = !!window.d3; USE_GL = MapGL.glOK();
    document.querySelectorAll('.k-mapwait').forEach(x => x.remove());
    if (!LIBS) { libP = null; const m = document.getElementById('mapbox'); if (m && !m.firstChild) m.innerHTML = `<div class="empty" style="padding-top:30vh">${esc(T.noMap || 'Map unavailable')}</div>`; return; }
    try { stageKey = ''; safeStage(); if (LIBS && S.ui.tab === 'plan') renderPanel(); } catch (e) { console.error(e); }
  });
  return libP;
}
function glFail() { if (!USE_GL) return; USE_GL = false; console.warn('K링크: 실제 지도를 불러오지 못해 기본 지도로 바꿉니다.'); try { stageKey = ''; renderStage(true); } catch (e) {} }
const Map2D = new Proxy({}, { get: (_, k) => !LIBS ? (k === 'gl' ? false : k === 'mode' || k === 'host' ? null : k === 'thumb' ? () => '' : k === 'mount' ? el => { if (el && !el.firstChild) el.innerHTML = '<div class="k-mapwait"><i></i></div>'; klLibs(); } : () => {}) : k === 'thumb' ? MapSVG.thumb : k === 'gl' ? USE_GL : k === 'set3d' ? (USE_GL ? MapGL.set3d : () => {}) : (USE_GL ? MapGL : MapSVG)[k] });
