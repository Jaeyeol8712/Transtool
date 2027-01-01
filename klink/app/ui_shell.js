'use strict';
/* =========================================================
   Shell, formatting, chrome, bottom sheet, map tab, modals
   ========================================================= */
let T = I18N.ko;
const isDesk = () => window.innerWidth >= 980;
let sample = null;
(async () => { try { sample = await (window.claude && window.claude.use ? window.claude.use('sample') : null); } catch (e) { sample = null; } })();

/* ---------- formatting ---------- */
const F = {
  date(s, long) { const d = toDate(s); return long ? T.dateLong(d) : T.dateShort(d); },
  wd(s) { return T.wd[toDate(s).getDay()]; },
  dur(min) { min = Math.round(min); const h = Math.floor(min / 60), m = min % 60; return T.dur(h, m); },
  hours(p) { if (p.est || p.hx) return T.localCheck; if (p.o[0] === 0 && p.o[1] >= 24) return T.always; return `${hm(p.o[0])}–${p.o[1] > 24 ? hm(p.o[1] - 24) + T.nextDay : hm(p.o[1])}`; },
  closed(p) { return p.closed && p.closed.length ? T.closedOn(p.closed.map(d => T.wd[d]).join(T.listSep)) : T.openDaily; },
  money: n => T.won(Math.round(n)), full: n => T.full(Math.round(n)),
  nights(n) { return T.nights(n); }
};
function setLang(l) {
  S.lang = l; T = I18N[l]; document.documentElement.lang = HTML_LANG[l]; loadFonts(); persist();
  plLoad(l, () => { try { if (S.lang === l) renderAll(true); } catch (e) {} });
  if (!setLang.t0) setLang.t0 = document.title;
  document.title = l === 'ko' ? setLang.t0 : T.brand;   // 한국어는 검색용 제목 유지
}
function loadFonts() {
  const want = { zh: 'Noto+Sans+SC:wght@400;500;700&family=Noto+Serif+SC:wght@600;700;900', ja: 'Noto+Sans+JP:wght@400;500;700&family=Noto+Serif+JP:wght@600;700;900' }[S.lang];
  if (!want || document.getElementById('f-' + S.lang)) return;
  const l = document.createElement('link'); l.id = 'f-' + S.lang; l.rel = 'stylesheet'; l.href = `https://fonts.googleapis.com/css2?family=${want}&display=swap`; document.head.appendChild(l);
}
function toast(msg) { $$('.toast').forEach(t => t.remove()); const el = document.createElement('div'); el.className = 'toast'; el.textContent = msg; document.body.appendChild(el); setTimeout(() => el.remove(), 2200); }
const cicon = (c, cls = '') => `<span class="cicon ${cls}" style="background:${CATS[c].col};--cc:${CATS[c].col}">${catIcon(c)}</span>`;
/* 12-24 K28 대표 확정: 담기 표시는 어디서나 '＋ 담기'·'✓ 담음'. 하트는 쓰지 않는다(여행 글의 '글 담아 두기'와 헷갈림) */
const PICK_T = { ko: ['담기', '담음'], en: ['Add', 'Added'], zh: ['加入', '已加入'], ja: ['追加', '追加済'] };
const pickIn = id => `${isSaved(id) ? ICONS.check : ICONS.plus}<span>${(PICK_T[S.lang] || PICK_T.en)[isSaved(id) ? 1 : 0]}</span>`;
const heartBtn = id => `<button class="heart ${isSaved(id) ? 'on' : ''}" data-save="${id}" aria-pressed="${isSaved(id)}" aria-label="${esc(pn(id))} ${(PICK_T[S.lang] || PICK_T.en)[isSaved(id) ? 1 : 0]}">${pickIn(id)}</button>`;

/* ---------- shell ---------- */
let app, panel, pin, stage;
function buildShell() {
  { const kc = document.getElementById('kcss'); if (kc) kc.media = 'all'; }
  document.body.innerHTML = `<div class="app" id="app">
    <header class="appbar"><a class="brand at-home" href="/" aria-label="어라운드툴 홈으로"><img class="at-logo-k" src="/assets/brand/aroundtool-logo.webp" alt="어라운드툴" width="83" height="26"><span id="brandt" hidden></span></a><span class="k3-crumb" aria-hidden="true">›</span><b class="k3-kl" id="k3kl">K링크</b><span class="sp"></span>
      <button class="tripbtn" id="tripbtn">${ICONS.cal}<span id="tript"></span></button><div class="langs" id="langs" role="radiogroup" aria-label="Language"></div><span class="k3-acct" id="k3acct"></span><button type="button" class="k3-lang" id="k3lang" aria-label="Language">KO</button></header>
    <div class="main"><section class="panel" id="panel"><div class="grab" id="grab" role="button" aria-label="sheet"><i></i></div><div class="tabtop" id="tabtop"></div><div class="panel-in" id="pin"></div></section>
      <section class="stage" id="stage"><div id="mapbox"></div><div id="worldbox" style="display:none"></div><div id="ovl"></div></section></div>
    <nav class="tabbar" id="tabbar"></nav></div>`;
  app = $('#app'); panel = $('#panel'); pin = $('#pin'); stage = $('#stage');
  $('#tripbtn').onclick = openTrip;
  setupSheet();
  document.addEventListener('click', onGlobalClick);
  let rt = 0, rDesk = isDesk(); window.addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(() => { setSheet(S.ui.sheet || 'half', true);
    if (Map2D.gl && rDesk === isDesk()) Map2D.onResize(); else { rDesk = isDesk(); renderStage(true); } }, 150); });
}
function onGlobalClick(e) {
  const sv = e.target.closest('[data-save]');
  if (sv) { e.stopPropagation(); const id = sv.dataset.save; const back = isSaved(id) ? undoSnap() : null, added = toggleSave(id); if (added) { if (!(PBY[id] && PBY[id].ev && evAdded(id))) toast(T.saved1); } else undoBar(T.unsaved1, back); afterSaveChange(id); return; }
}
function afterSaveChange(id) {
  renderChrome();
  if (S.ui.tab === 'map') { renderPanel(); Map2D.refresh({ sel: S.ui.sel || mvSel(), filter: S.ui.filter, district: S.ui.lvl === 'district' ? S.ui.d : null }); }
  else renderPanel();
  if (isDesk() && S.ui.tab !== 'map') renderStage();
}
const TABS = [['home', 'home'], ['map', 'map'], ['theme', 'theme'], ['plan', 'plan'], ['mine', 'mine']];   // 2026-12-19 대표 개편: 홈(AI)·지도·테마·플래너·마이 여행
// (이전)    // 2026-12-07 리디자인 → 2026-12-19 대표: 탭 3개(홈·지도·내 여행), 일정은 내 여행 안에서
function renderChrome() {
  $('#brandt').textContent = T.brand;
  const ds = tripDates();
  $('#tript').innerHTML = noDate(S.trip) ? esc(ND_T()[0]) : `${esc(T.mdShort(toDate(ds[0])))}–${esc(T.mdShort(toDate(ds[ds.length - 1])))}`;
  if (!$('#langsel')) $('#langs').insertAdjacentHTML('afterend', '<select id="langsel" class="langsel" aria-label="Language"></select>');
  $('#langsel').innerHTML = LANGS.map(([k, , s]) => `<option value="${k}" ${k === S.lang ? 'selected' : ''}>${s}</option>`).join('');
  $('#langsel').onchange = e => { if (e.target.value !== S.lang) { setLang(e.target.value); renderAll(true); } };
  $('#langs').innerHTML = LANGS.map(([k, , s]) => `<button role="radio" aria-checked="${k === S.lang}" class="${k === S.lang ? 'on' : ''}" data-lang="${k}" lang="${HTML_LANG[k]}">${s}</button>`).join('');
  $$('#langs [data-lang]').forEach(b => b.onclick = () => { if (b.dataset.lang !== S.lang) { setLang(b.dataset.lang); renderAll(true); } });
  const badge = n => n ? `<span class="badge">${n}</span>` : '';
  const items = TABS.map(([k, ic]) => ({ k, ic, label: T['tab_' + k], b: k === 'plan' ? badge(S.plan && S.plan.fixed ? 0 : S.saved.length) : '' }));
  const onT = k => S.ui.tab === k || (k === 'mine' && S.ui.tab === 'saved') || (k === 'plan' && S.ui.tab === 'prep');
  $('#tabbar').innerHTML = items.map(t => `<button class="${onT(t.k) ? 'on' : ''}" data-tab="${t.k}" aria-current="${onT(t.k) ? 'page' : 'false'}">${V2_IC[t.ic]}<span>${t.label}</span>${t.b}</button>`).join('');
  $('#tabtop').innerHTML = items.map(t => `<button class="${onT(t.k) ? 'on' : ''}" data-tab="${t.k}" aria-current="${onT(t.k) ? 'page' : 'false'}">${V2_IC[t.ic]}<span>${t.label}</span>${t.b}</button>`).join('');
  $$('[data-tab]').forEach(b => b.onclick = () => go(b.dataset.tab));
  app.classList.toggle('t-map', S.ui.tab === 'map'); ['home', 'mine', 'plan', 'saved', 'prep'].forEach(t => app.classList.toggle('t-' + t, S.ui.tab === t || (t === 'saved' && S.ui.tab === 'mine' && S.ui.mineSeg !== 'prep') || (t === 'prep' && S.ui.tab === 'mine' && S.ui.mineSeg === 'prep')));
}
function go(tab) {
  if (S.ui.tab === tab && tab === 'map' && S.ui.sel) { S.ui.sel = null; }
  S.ui.tab = tab; persist(); if (tab === 'prep') track('klink_prep'); renderAll();
  panel.scrollTop = 0; const inn = $('.panel-in'); if (inn) inn.scrollTop = 0;
}
function renderAll(keepStage) { renderChrome(); renderPanel(); renderStage(!keepStage ? false : true); }
function renderPanel() {
  const fn = ({ home: panelHome, theme: panelTheme, mine: panelMine, map: panelMap, saved: panelSaved, plan: panelPlan, prep: panelPrep }[S.ui.tab] || panelHome);
  pin.innerHTML = fn(); bindPanel();
  const rs = spotRegions();
  if (rs.some(r => r && !SPOT_DONE[r] && (window.__SPOTREG__ || []).includes(r))) loadSpots(rs).then(ch => { if (ch) { const y = pin.scrollTop; pin.innerHTML = ({ home: panelHome, theme: panelTheme, mine: panelMine, map: panelMap, saved: panelSaved, plan: panelPlan, prep: panelPrep }[S.ui.tab] || panelHome)(); bindPanel(); pin.scrollTop = y; const lg = $('#ovl .legend'); if (lg) { lg.outerHTML = legendHtml(); $$('#ovl .legend button').forEach(b => { b.onclick = e => { e.stopPropagation(); ACT.pick6(b.dataset.c); }; }); } } });   /* 12-25 요금 자료가 늦게 와도 지도 위 선택지에 '무료'가 빠지지 않게 */
}
function bindPanel() {
  $$('[data-act]', pin).forEach(el => { el.onclick = ev => { ev.stopPropagation(); ACT[el.dataset.act] && ACT[el.dataset.act](el.dataset.v, el, ev); }; });
}

/* 2026-12-24: 휴대폰 아래 시트(끌어 올리기)는 없애고 목록·지도를 한 번에 하나씩 크게 → mapview.js */
function setSheet() { mvSync(); }
function setupSheet() { mvSync(); }

/* ---------- map tab: navigation ---------- */
function openKorea(scope) { S.ui.scope = scope || (S.ui.r && isOv(S.ui.r) ? 'ov' : S.ui.r ? 'kr' : (S.ui.scope || 'kr')); S.ui.lvl = 'korea'; S.ui.r = null; S.ui.d = null; S.ui.sel = null; persist(); setSheet('half'); renderChrome(); renderPanel(); renderStage(); }
function openRegion(r, keepSel) { S.ui.lvl = 'region'; S.ui.r = r; S.ui.scope = isOv(r) ? 'ov' : 'kr'; S.ui.d = null; if (!keepSel) S.ui.sel = null; S.ui.filter = 'all'; S.ui.cond = []; persist(); if (S.ui.sheet === 'full') setSheet('half', true); renderChrome(); renderPanel(); renderStage(); }
function openDistrict(did) { const d = DISTRICTS[did], ov = isOv(d.r); S.ui.lvl = 'district'; S.ui.r = d.r; S.ui.d = did; S.ui.sel = null; persist(); setSheet('half', true); renderPanel(); renderStage(); }   // 해외는 3D 거리 준비 중 → 2D 지도
function selectPlace(id, opt = {}) {
  const p = PBY[id]; if (!p) return;
  if (S.ui.tab !== 'map') { S.ui.tab = 'map'; renderChrome(); }
  if (S.ui.lvl === 'korea' || S.ui.r !== p.r) { S.ui.lvl = 'region'; S.ui.r = p.r; S.ui.scope = isOv(p.r) ? 'ov' : 'kr'; S.ui.d = null; }
  S.ui.sel = id; persist();
  if (!isDesk() && S.ui.sheet !== 'full') setSheet('half', true);
  renderPanel(); (pin.closest('.panel-in') || pin).scrollTop = 0; pin.scrollTop = 0;
  if (Map2D.gl && stageR === p.r + '|' + (S.ui.lvl === 'district' ? S.ui.d : '')) { Map2D.refresh({ sel: id }); Map2D.focusOn(p.lat, p.lng); }
  else { renderStage(); if (!Map2D.gl) setTimeout(() => Map2D.focusOn(p.lat, p.lng, 2.6), 60); }
}
function clearSel() { S.ui.sel = null; persist(); renderPanel(); Map2D.refresh({ sel: null }); }

/* ---------- stage ---------- */
let stageKey = '', stageR = '';
function renderStage(force) {
  const mapbox = $('#mapbox'), worldbox = $('#worldbox'), ovl = $('#ovl');
  if (worldbox) { worldbox.style.display = 'none'; worldbox.innerHTML = ''; }
  mapbox.style.display = 'block'; stageR = '';
  if (S.ui.tab !== 'map') {
    ovl.innerHTML = '';
    if (!isDesk()) { stageKey = ''; return; }
    Map2D.mount(mapbox);
    if ((S.ui.tab === 'plan' || (S.ui.tab === 'mine' && S.ui.mineSeg === 'prep')) && S.plan) { const i = clamp(S.ui.day, 0, S.plan.days.length - 1); Map2D.showRoute(S.plan, i, { top: 30 }); stageKey = 'route' + i; }
    else if (S.ui.tab === 'mine' && S.saved.length) { const r = tripOrder()[0]; Map2D.showRegion(r, { onPlace: id => selectPlace(id), onDistrict: openDistrict, onBg() {} }); stageKey = 'saved'; }
    else if (tripAir().ov || S.ui.scope === 'ov') { Map2D.showWorld({ onRegion: r => { go('map'); openRegion(r); } }); stageKey = 'world'; }
    else { Map2D.showKorea({ onRegion: r => { go('map'); openRegion(r); } }); stageKey = 'korea'; }
    return;
  }
  const lvl = S.ui.lvl;
  Map2D.mount(mapbox);
  if (lvl === 'korea') (S.ui.scope === 'ov' ? Map2D.showWorld : Map2D.showKorea)({ onRegion: openRegion });
  else { Map2D.showRegion(S.ui.r, { district: lvl === 'district' ? S.ui.d : null, sel: S.ui.sel || mvSel(), filter: S.ui.filter, onPlace: id => mvPick(id), onDistrict: openDistrict, onBg: () => { if (S.ui.sel) clearSel(); } });
    stageR = S.ui.r + '|' + (lvl === 'district' ? S.ui.d : ''); if (S.ui.mode3d) Map2D.set3d(true); }
  ovl.innerHTML = overlayHtml(); bindOverlay();
}
function overlayHtml() {
  const lvl = S.ui.lvl, in3d = lvl !== 'korea' && S.ui.mode3d && Map2D.gl;
  const crumbs = [];
  if (lvl !== 'korea') crumbs.push(`<button data-o="korea">${ICONS.left}${esc(isOv(S.ui.r) ? T.scopeOv : T.korea)}</button>`);
  if (lvl === 'district') crumbs.push(`<button data-o="region">${esc(rn(S.ui.r))}</button>`, `<span>${esc(dn(S.ui.d))}</span>`);
  else if (lvl === 'region') crumbs.push(`<span>${esc(rn(S.ui.r))}</span>`);
  const ctrl = `<button class="iconbtn" data-o="zin" aria-label="+">${ICONS.plus}</button><button class="iconbtn" data-o="zout" aria-label="−">${ICONS.minus}</button>`
    + '';   // 2026-12-12 대표: 지도에서 3D 버튼 뺌
  return `<div class="ov-top"><label class="search">${ICONS.search}<input id="q" placeholder="${esc(T.searchPh)}" autocomplete="off" value="${esc(S.ui.q || '')}"><button class="clr" data-o="clr" aria-label="${T.close}" ${S.ui.q ? '' : 'hidden'}>${ICONS.x}</button></label>
    <div class="searchres" id="sres" hidden></div>${crumbs.length ? `<div class="crumbs">${crumbs.join('')}</div>` : ''}${legendHtml()}</div>
    <div class="ov-ctrl">${ctrl}</div>`;
}
// 지도 아이콘 설명: 이 지역에 있는 분류만 작은 글씨로. 누르면 그 분류만 보기(다시 누르면 전체)
function legendHtml() {
  if (S.ui.lvl === 'korea' || !S.ui.r) return '';
  const L = pick6(PLACES.filter(p => p.r === S.ui.r));
  return `<div class="legend" role="group" aria-label="${esc(T.legend)}">${L.map(x => `<button class="${x.on ? 'on' : ''}" data-o="flt" data-c="${x.k}">${esc(x.t)}</button>`).join('')}</div>`;
}
function bindOverlay() {
  $$('#ovl [data-o]').forEach(b => b.onclick = e => { e.stopPropagation(); const o = b.dataset.o;
    if (o === 'korea') openKorea(); else if (o === 'region') openRegion(S.ui.r);
    else if (o === 'zin') Map2D.zoomBy(1.6); else if (o === 'zout') Map2D.zoomBy(1 / 1.6);
    else if (o === 'mode') { S.ui.mode3d = !S.ui.mode3d; persist(); Map2D.set3d(S.ui.mode3d); b.classList.toggle('on', S.ui.mode3d); b.setAttribute('aria-pressed', S.ui.mode3d); }
    else if (o === 'flt') ACT.pick6(b.dataset.c);   // 12-24 지도 위 분류를 누르면 아래 카드도 그 분류만(mapview.js)
    else if (o === 'clr') { S.ui.q = ''; $('#q').value = ''; showSearch(''); } });
  const q = $('#q'); if (q) { q.oninput = () => { S.ui.q = q.value; showSearch(q.value); }; q.onfocus = () => showSearch(q.value); q.onkeydown = e => { if (e.key === 'Escape') { q.blur(); showSearch(''); } }; }
}
const norm = s => String(s).toLowerCase().replace(/[\s·・\-'’]/g, '');
const PLACE_ALIAS = { namsan: '남산타워 서울타워 엔서울타워', lotte: '롯데타워 시그니엘 서울스카이', os_usj: 'USJ 유니버설스튜디오재팬 유니버설', dg_eworld: '대구타워 83타워', tk_disney: '도쿄디즈니랜드 디즈니씨', gbg: '광화문', ddp: '동대문디자인플라자' };   // 12-24 F17: 사람들이 부르는 이름
function showSearch(v) {
  const box = $('#sres'), clr = $('[data-o="clr"]'); if (clr) clr.hidden = !v; if (!box) return;
  const q = norm(v.trim()); if (!q) { box.hidden = true; box.innerHTML = ''; return; }
  const hits = PLACES.concat(evFind()).map(p => { const hay = norm([...Object.values(p.n), ...(p.shop ? Object.values(p.d) : []), ...REGIONS[p.r].t, ...(OVD.countries[REGIONS[p.r].cc] || []), DISTRICTS[p.dist] ? DISTRICTS[p.dist].n.join('') : '', ...Object.values(I18N).map(L => L.cats[p.c])].join('|'));
    const nm = norm(Object.values(p.n).join('|') + '|' + (PLACE_ALIAS[p.id] || '')); return { p, s: nm.includes(q) ? 2 : hay.includes(q) ? 1 : 0 }; }).filter(x => x.s).sort((a, b) => b.s - a.s || (S.ui.lvl === 'korea' ? 0 : (b.p.r === S.ui.r) - (a.p.r === S.ui.r))).slice(0, 8);   // 12-24 보고 있는 지역의 곳을 먼저
  box.hidden = false;
  box.innerHTML = hits.length ? hits.map(({ p }) => `<button class="prow" data-hit="${p.id}">${cicon(p.c, 'sm')}<span class="tx"><span class="nm">${esc(pn(p.id))}</span><span class="ds">${esc(rn(p.r))} · ${esc(p.ev ? evDates(p) : p.shop ? pd(p.id) : dn(p.dist))}</span></span></button>`).join('') : `<div class="empty" style="padding:16px">${esc(T.noResult(v.trim()))}</div>`;
  $$('[data-hit]', box).forEach(b => b.onclick = () => { const id = b.dataset.hit; S.ui.q = ''; box.hidden = true; selectPlace(id); });
  if (!hits.length && typeof Req !== 'undefined' && Req.on) box.insertAdjacentHTML('beforeend', Req.button(v.trim()));
  $$('[data-req]', box).forEach(b => b.onclick = e => { e.stopPropagation(); Req.open(b.dataset.req); });
}

/* ---------- map tab: panel ---------- */
function backBtn() {
  if (S.ui.sel) return `<button class="k-back" data-act="unsel">${ICONS.left}<span>이전</span></button>`;
  if (S.ui.lvl === 'district') return `<button class="k-back" data-act="region" data-v="${S.ui.r}">${ICONS.left}<span>이전</span></button>`;
  if (S.ui.lvl === 'region') return `<button class="k-back" data-act="korea">${ICONS.left}<span>이전</span></button>`;
  return '';
}
function panelMap() { return backBtn() + panelMap0(); }
function panelMap0() {
  if (S.ui.sel) return placeDetail(S.ui.sel);
  const lvl = S.ui.lvl;
  if (lvl === 'korea') {
    const ov = S.ui.scope === 'ov';
    const card = r => { const L = PLACES.filter(p => p.r === r), f = L.filter(p => isSaved(p.id)).length;
      return `<button class="k-rt" data-act="region" data-v="${r}"><b>${esc(rn(r))}</b>${f ? `<span class="hrt">✓ ${f}</span>` : ''}</button>`; };
    const seg = `<div class="segc scope" role="tablist"><button role="tab" class="${ov ? '' : 'on'}" data-act="scope" data-v="kr">${T.scopeKr}</button><button role="tab" class="${ov ? 'on' : ''}" data-act="scope" data-v="ov">${T.scopeOv}</button></div>`;
    /* 디자인 D1 (2026-12-05): 인기 지역은 사진 카드, 나머지는 윤곽 칩 */
    const TOPR = (ov ? ['tokyo', 'osaka', 'fukuoka', 'danang', 'bangkok', 'taipei', 'kyoto', 'cebu', 'hanoi', 'okinawa', 'sapporo', 'chiangmai'] : ['seoul', 'busan', 'jeju', 'gyeongju', 'gangneung', 'jeonju', 'yeosu', 'sokcho', 'tongyeong']).filter(r => REGIONS[r] && regionCover(r)).slice(0, 6);
    const ptxt = { ko: '곳', en: ' places', zh: '个地点', ja: 'か所' }[S.lang] || ' places';
    const pcard = r => { const ph = regionCover(r), n = PLACES.filter(p => p.r === r).length, f = PLACES.filter(p => p.r === r && isSaved(p.id)).length;
      return `<button class="k-pc" data-act="region" data-v="${r}">${ph ? `<img src="${esc(ph.src)}" alt="" loading="lazy" decoding="async">` : ''}<span class="k-pc-t"><b>${esc(rn(r))}</b><small>${n}${ptxt}${f ? ` · ✓${f}` : ''}</small></span></button>`; };
    const chip = r => { const f = PLACES.filter(p => p.r === r && isSaved(p.id)).length; return `<button class="k-rc" data-act="region" data-v="${r}">${ov ? '' : `<span class="k-rc-s">${Map2D.thumb(r)}</span>`}<b>${esc(rn(r))}</b>${f ? `<span class="hrt">✓${f}</span>` : ''}</button>`; };
    const topHtml = `<div class="k-pcs">${TOPR.map(pcard).join('')}</div>`;
    /* 2026-12-19 대표: PC는 지도 검색창을 목록 위로, 지역 칩은 몇 개만 보이고 나머지는 '더 보기' (휴대폰은 검색창이 지도 위에 그대로) */
    const psearch = `<label class="k-psearch">${ICONS.search}<input id="pq" type="search" placeholder="${esc(T.searchPh)}" autocomplete="off" enterkeyhint="search"></label><div class="k-psres" id="psres" hidden></div>`;   // 12-24 휴대폰도 목록이 먼저라 검색창을 목록 위에
    const restR = KR_IDS.filter(r => !TOPR.includes(r)), SHOW = 6;
    const moreTxt = { ko: n => `지역 ${n}곳 더 보기`, en: n => `${n} more regions`, zh: n => `更多 ${n} 个地区`, ja: n => `ほか ${n} 地域` }[S.lang] || (n => `${n} more`);
    if (!ov) return `<h1 class="h1">${T.where}</h1>${psearch}${seg}${topHtml}
      <div class="k-rcs">${restR.slice(0, SHOW).map(chip).join('')}</div>
      ${restR.length > SHOW ? `<details class="k-rmore"><summary>${esc(moreTxt(restR.length - SHOW))}</summary><div class="k-rcs">${restR.slice(SHOW).map(chip).join('')}</div></details>` : ''}`;
    return `<h1 class="h1">${T.where}</h1>${psearch}${seg}${topHtml}
      ${OVD.order.map(cc => { const rs = OV_IDS.filter(r => REGIONS[r].cc === cc); return rs.length ? `<details class="k-cc"><summary><b>${esc(countryName(cc))}</b><span>${rs.length}</span></summary><div class="k-rcs">${rs.map(chip).join('')}</div></details>` : ''; }).join('')}`;
  }
  const r = S.ui.r, inD = lvl === 'district', ds = GEO.regions[r].districts;
  const zx = !inD && S.ui.zx === r, zOk = p => !zx || !p.dist || !ds.some(d => d.id === p.dist);   // 2026-12-29 U33 '그 밖': 구역에 들지 않는 곳만 (눌러도 아무 일이 없던 것)
  const list = PLACES.filter(p => p.r === r && (!inD || p.dist === S.ui.d) && zOk(p) && kindOk(p) && condOk(p));
  const head = inD
    ? `<div class="eyebrow"><button data-act="region" data-v="${r}">${esc(rn(r))}</button><span class="sep">›</span><span>${esc(dn(S.ui.d))}</span></div><h1 class="h1">${esc(dn(S.ui.d))}</h1>`
    : `<div class="eyebrow"><button data-act="korea">${esc(isOv(r) ? `${T.scopeOv} · ${countryName(REGIONS[r].cc)}` : T.korea)}</button><span class="sep">›</span><span>${esc(rn(r))}</span></div>${regionHero(r)}
       <div class="sec"><h3>${T.pickDistrict}</h3></div>
       <div class="chips k-zones">${zoneChips(r, ds)}</div>`;
  // 2026-12-14 깔끔하게: '전체'일 때는 종류가 고루 섞인 대표 8곳만, 나머지는 '더 보기'. 종류 칩은 한 줄 + 개수.
  const base = PLACES.filter(p => p.r === r && (!inD || p.dist === S.ui.d) && zOk(p));
  let top = list, rest = [];
  const cd = condList();   // 2026-12-23 대표 컨펌 K13: 무료·비 오는 날·밤
  if (zx || cd.length || fltKind() !== 'all') { top = list.slice(0, 20); rest = list.slice(20); }
  else if (list.length > 10) {
    const pool = {}; for (const p of list) (pool[p.c] = pool[p.c] || []).push(p);
    for (const c in pool) pool[c].sort((a, b) => (a.far ? 1 : 0) - (b.far ? 1 : 0));
    top = []; const cs = CAT_ORDER.filter(c => pool[c]);
    const mt = !inD && mbtiOn(r); if (mt) { cs.sort((a, b) => (mt.w[b] || .5) - (mt.w[a] || .5)); for (const c in pool) pool[c].sort((a, b) => mbtiW(mt, b) - mbtiW(mt, a)); }   // 2026-12-18 MBTI 성향 순서
    for (let k = 0; top.length < 8 && k < 8; k++) for (const c of cs) { if (top.length < 8 && pool[c][k]) top.push(pool[c][k]); }
    const ids = new Set(top.map(p => p.id)); rest = list.filter(p => !ids.has(p.id));
    if (S.ui.sel && rest.some(p => p.id === S.ui.sel)) { top = list; rest = []; }
  }
  return `${head}
    ${inD ? '' : mbtiCourseBtn(r)}
    ${!inD && fltKind() === 'all' && !cd.length ? evSection(r) : ''}
    <div class="sec"><h3>${zx ? ({ ko: '그 밖의 장소', en: 'Elsewhere', zh: '其他地点', ja: 'その他の場所' }[S.lang] || 'Elsewhere') : rest.length && !cd.length && fltKind() === 'all' ? (!inD && mbtiOn(r) ? `${mbtiOn(r).mbti} 떠몽이 추천 장소` : '대표 장소') : (inD ? T.inDistrict : T.allPlaces)}</h3><small>${!zx && rest.length && !cd.length && fltKind() === 'all' ? `${top.length} / ${list.length}` : list.length}</small></div>
    <div class="chips k-fchips">${pick6(base).map(x => `<button class="chip ${x.on ? 'on' : ''}" data-act="pick6" data-v="${x.k}" aria-pressed="${x.on}">${esc(x.t)}<span class="k-fn">${x.n}</span></button>`).join('')}</div>
    <div class="list k-short">${top.map(p => placeRow(p, { sub: ' ' })).join('') || `<div class="empty">${cd.length ? esc(DL().none) : T.noneFilter}</div>`}</div>
    ${rest.length ? `<details class="k-pmore2"><summary>장소 ${rest.length}곳 더 보기</summary><div class="list k-short">${rest.map(p => placeRow(p, { sub: ' ' })).join('')}</div></details>` : ''}`;
}
/* ---------- 디자인 D2 (2026-12-05): 지역 화면 머리 — 커버 사진·한 줄 소개·숫자·추천 코스 바로 담기 ---------- */
const credTr = v => S.lang === 'ko' ? v || '' : String(v || '').replace('퍼블릭 도메인', 'Public domain').replace('작가 미상', 'Unknown');   // 이름은 원문 그대로 둔다
const photoCredit = ph => `${T.photoBy || '사진'} ${ph.link ? `<a href="${esc(ph.link)}" target="_blank" rel="noopener nofollow">${esc(credTr(ph.by))}</a>` : esc(credTr(ph.by))}${ph.lic ? ` · ${esc(credTr(ph.lic))}` : ''}`;
function regionCover(r) {
  const pl = PLACES.filter(p => p.r === r);
  const q = pl.find(p => !p.far && (spotOf(p.id).s || {}).photo) || pl.find(p => (spotOf(p.id).s || {}).photo);
  return q ? spotOf(q.id).s.photo : ((GEO.covers || {})[r] || null);
}
/* 12-24 K17: 버튼에 적는 일수·곳 수를 실제로 담았을 때의 일정과 같게. 담는 과정을 한 번 해 보고(화면은 그대로) 되돌린다 */
const CSUB = {};
function courseSub(r, c) {
  const days = crsDays(c), ids = days.flat(), k = [r, S.lang, S.trip.start, S.trip.pace, S.trip.arr, S.trip.arrT, S.trip.depT, S.trip.kind, S.saved.length ? 1 : 0].join('|');
  if (CSUB[k]) return CSUB[k];
  const keep = ['trip', 'saved', 'order', 'course', 'plan', 'orderManual', 'stayOv'].map(x => [x, S[x] === undefined ? undefined : JSON.parse(JSON.stringify(S[x]))]);
  let n = days.length, sug = 0;
  try { S.saved = ids.slice(); S.order = []; savedRegions(); S.trip.end = addDays(S.trip.start, days.length - 1); crsLate(c); S.course = { r, days }; S.plan = generatePlan();
    if (!c.n) v3CourseFit(); if (S.plan.unsched.some(u => u.why !== 'closed' && ids.includes(u.id))) { S.trip.end = addDays(S.trip.start, days.length - 1); S.course = { r, days, exact: true, shut: true }; S.plan = generatePlan(); }
    n = S.plan.days.length; sug = S.plan.days.flatMap(d => d.stops).filter(x => x.id && !ids.includes(x.id)).length;
  } catch (e) { console.error(e); } finally { keep.forEach(([x, v]) => { S[x] = v; }); }
  const more = { ko: `식당 ${sug}곳 추천`, en: `+${sug} places to eat`, zh: `另荐餐厅 ${sug} 家`, ja: `おすすめの店 ${sug}` }[S.lang] || `+${sug}`;
  return CSUB[k] = esc(`${nn(n, { late: c.late ? c.n : 0 })} · ${T.spots(ids.length)}`) + (sug ? `<br>${esc(more)}` : '');
}
function regionHero(r) {
  const ph = regionCover(r), ar = aroundRegion(r) || {}, n = PLACES.filter(p => p.r === r).length;
  const cs = (ar.courses || []).filter(c => c.days.some(d => d.ids.some(id => PBY[id])));
  const top = PLACES.filter(p => p.r === r && !p.far).slice(0, 4).map(p => pn(p.id)), one = top.length ? top.join(' · ') : '';
  const t = { ko: ['곳', '추천 코스', '추천 코스 바로 담기'], en: ['places', 'routes', 'Load a ready-made route'], zh: ['个地点', '推荐路线', '直接载入推荐路线'], ja: ['か所', 'おすすめコース', 'おすすめコースを入れる'] }[S.lang] || ['places', 'routes', 'Load a route'];
  const nm = `<h1 class="h1 rh-name">${esc(rn(r))}</h1>`;
  if (ph) {   // 12-25 K69 (대표 '모두 적용'): 큰 사진 위에 이름·한 줄·확인 표시·일정 만들기 버튼. 사진이 없는 지역은 아래 모양 그대로
    const go = rhGo(r, cs), m = /<small>(.*?)<\/small>/.exec(go), p = m ? m[1].split(' · ') : [], ok = p.length && rhOk(r, cs);
    const btn = !ok ? go : go.replace(/<small>.*?<\/small>/, p.length > 1 ? `<small>${p.slice(1).join(' · ')}</small>` : '');
    return `<div class="rh rh-big"><img class="rh-bg" src="${esc(ph.src)}" alt="${esc(ph.alt || rn(r))}" decoding="async" fetchpriority="high"><small class="rh-cr">${photoCredit(ph)}</small>
      <div class="rh-in">${nm}${one ? `<p class="rh-one">${esc(one)}</p>` : ''}${ok ? `<span class="rh-ok">${ICONS.check}${p[0]}</span>` : ''}${btn}</div></div>`;
  }
  return `<div class="rh">
    ${nm}${one ? `<p class="rh-one">${esc(one)}</p>` : ''}
    ${rhGo(r, cs)}</div>`;
}
/* 2026-12-24 대표 '여러 개 두면 선택하기 어렵다': 추천 코스·장소 보기·떠몽이 맞춤 셋을 '일정 만들기' 하나로. 추천 코스로 바로 짜고, 취향대로 바꾸기(떠몽이)는 일정 화면에서 */
const rhOk = (r, cs) => { const ids = cs.length ? crsDays(cs[0]).flat() : []; return ids.length > 0 && ids.every(id => SPOT_DONE[PBY[id].r] && factOk(id)); };
function rhGo(r, cs) {
  if (S.saved.some(id => PBY[id] && PBY[id].r === r)) return '';   // 이 지역에서 담은 곳이 있으면 '담은 곳 · 일정 만들기' 하나만
  const L = { ko: x => `${x} 일정 만들기`, en: x => `Plan ${x}`, zh: x => `生成${x}行程`, ja: x => `${x}の日程を作る` }[S.lang] || (x => `Plan ${x}`);
  if (!cs.length) return S.lang === 'ko' ? `<button class="btn block rh-go" data-act="aiCourseAsk" data-v="${r}"><b>떠몽이와 일정 만들기</b></button>` : '';
  const [n, ...x] = courseSub(r, cs[0]).split(' · ');
  if (x.length && rhOk(r, cs))   // 12-24 코스의 모든 곳을 확인했을 때만 적는다
    x[0] = x[0].replace(/^[^<]+/, t => ({ ko: `${t} 모두 시간·요금 확인`, en: `${t}, hours and fees checked`, zh: `${t} 时间·门票均已确认`, ja: `${t} 時間・料金を確認済み` }[S.lang] || t));
  return `<button class="btn block rh-go" data-act="loadCourse" data-v="${r}:0"><b>${esc(L(n))}</b><small>${x.join(' · ').replace('<br>', ' · ')}</small></button>`;
}
/* ---------- 어라운드툴 연결 ---------- */
const ext = (url, inner, cls = '') => `<a class="${cls}" href="${esc(url)}" target="_blank" rel="noopener">${inner}</a>`;
const koOnly = () => S.lang === 'ko' ? '' : `<span class="pill sug">${T.atKo}</span>`;
function aroundCard(r, did, compact) {
  const ar = aroundRegion(r); if (!ar) return '';
  const gu = did ? aroundGu(did) : null, rows = [];
  if (ar.trip) rows.push(ext(ar.trip.url, `<span class="cicon sm" style="background:var(--at)">${ICONS.map}</span><span class="tx"><b>${esc(T.atTrip(rn(r)))}</b><small>${T.atTripSub}</small></span>${ICONS.right}`, 'arow'));
  const gus = gu ? [gu] : (compact ? [] : ar.gus);
  if (!gu && ar.food) rows.push(ext(ar.food.url, `<span class="cicon sm" style="background:var(--at)">${ICONS.food2}</span><span class="tx"><b>${esc(T.atFood(rn(r), ar.food.count))}</b><small>${T.atFoodSub}</small></span>${ICONS.right}`, 'arow'));
  if (gu) rows.push(ext(gu.url, `<span class="cicon sm" style="background:var(--at)">${ICONS.food2}</span><span class="tx"><b>${esc(T.atFood(S.lang === 'ko' ? gu.gu : `${rn(r)} ${gu.gu}`, gu.count))}</b><small>${T.atFoodSub}</small></span>${ICONS.right}`, 'arow'));
  if (!rows.length) return '';
  if (compact === 'rows') return rows.join('');
  const chips = gu ? gu.cats.map(c => ext(c.url, `<span lang="ko">${esc(c.cat)}</span><span class="muted">${c.count}</span>`, 'chip')).join('')
    : (!compact && gus.length > 1 ? gus.map(g => ext(g.url, `<span lang="ko">${esc(g.gu)}</span><span class="muted">${g.count}</span>`, 'chip')).join('') : '');
  return `<div class="sec"><h3>${T.atTitle}</h3><small>${koOnly()}</small></div><div class="around">${rows.join('')}${chips ? `<div class="chips achips">${chips}</div>` : ''}</div>`;
}
function aroundMore() {
  if (!AROUND) return '';
  const more = (AROUND.moreTrips || []).slice(0, 12);
  return `<div class="sec"><h3>${T.atMoreTitle}</h3><small>${koOnly()}</small></div>
    <div class="around">${ext(AROUND.travel, `<span class="cicon sm" style="background:var(--at)">${ICONS.map}</span><span class="tx"><b>${T.atAllTrips(AROUND.counts.trips)}</b><small>${T.atTripSub}</small></span>${ICONS.right}`, 'arow')}
      ${ext(AROUND.food, `<span class="cicon sm" style="background:var(--at)">${ICONS.food2}</span><span class="tx"><b>${T.atAllFood(AROUND.counts.gu, AROUND.counts.places)}</b><small>${T.atFoodSub}</small></span>${ICONS.right}`, 'arow')}
      ${more.length ? `<div class="chips achips">${more.map(m => ext(m.url, `<span lang="ko">${esc(m.name)}</span>`, 'chip')).join('')}</div>` : ''}</div>
    <p class="note">${T.atBy}</p>`;
}
/* 12-24 K34: 목록에서 어느 동네인지, 거리·시장인지 한 가게인지 보이게. 이름으로 알 수 없으면 '맛집'으로 둔다 */
function foodKind(p) {
  const n = p.n.ko || '', st = String(p.st || ''), a = p.dist && dn(p.dist) ? dn(p.dist) : (/(\S+[동읍면리구])(?:\s|$)/.exec(st) || /^(\S+역)/.exec(st) || [])[1] || '';
  const k = /시장|야시장|회센터|공판장/.test(n) ? '시장' : /거리|골목|타운|마을|포차|단지/.test(n) ? '먹거리 거리' : '맛집';
  return a ? `${a} · ${k}` : k; }
function placeRow(p, opts = {}) {
  const tags = [];
  if (p.far) tags.push(`<span class="pill sug">${T.far}</span>`);
  return `<div class="prow ${S.ui.sel === p.id ? 'sel' : ''}"><button class="row grow" style="text-align:left;gap:12px" data-act="place" data-v="${p.id}">${opts.sub ? rowPh(p) : cicon(p.c)}<span class="tx"><span class="nm">${esc(pn(p.id))}</span>
    <span class="ds">${opts.sub ? esc([p.shop ? pd(p.id) : p.c === 'food' && S.lang === 'ko' ? foodKind(p) : T.cats[p.c], feeShort(p)].filter(Boolean).join(' · ')) : esc(pd(p.id))}</span>${tags.length ? `<span class="mt">${tags.join('')}</span>` : ''}</span></button>${heartBtn(p.id)}</div>`;
}
function placeInPlan(id) { if (!S.plan) return -1; return S.plan.days.findIndex(d => d.stops.some(s => s.id === id)); }
/* ---------- 장소 상세: 어라운드툴 명소 안내 + 가이드 코스 (2026-11-12) ---------- */
/* 2026-12-05 속도 개선: 명소 안내(spots)는 페이지에 사진만 넣고, 전체 안내는 /klink/spots/<지역>.json 을 필요할 때 불러온다 */
const SPOTS = {}, SPOT_DONE = {}, SPOT_WAIT = {};
const spotOf = id => SPOTS[id] || (AROUND && AROUND.spots && AROUND.spots[id]) || {};
function loadSpots(rs) {
  const need = [...new Set(rs.filter(r => r && !SPOT_DONE[r] && (window.__SPOTREG__ || []).includes(r)))];
  return Promise.all(need.map(r => SPOT_WAIT[r] || (SPOT_WAIT[r] = fetch(`/klink/spots/${r}.json?v=${window.__SPOTV__ || 1}`)
    .then(x => x.ok ? x.json() : {}).then(j => { Object.assign(SPOTS, j); SPOT_DONE[r] = 1; }).catch(() => { delete SPOT_WAIT[r]; }))))
    .then(() => need.length > 0);
}
function spotRegions() {
  const rs = [S.ui.r];
  if (S.ui.sel && PBY[S.ui.sel]) rs.push(PBY[S.ui.sel].r);
  return rs;
}
const hiRoute = (txt, keys) => { let h = esc(txt); for (const k of (keys || []).slice().sort((a, b) => b.length - a.length)) { const e = esc(k); if (e && h.includes(e)) { h = h.split(e).join(`<b>${e}</b>`); break; } } return h; };
const ic = (name, s = 18) => ICONS[name].replace('<svg ', `<svg width="${s}" height="${s}" `);
function placeDetail(id) {
  return placeDetail2(id);
  const p = PBY[id], di = placeInPlan(id), { s: sp, g } = spotOf(id), ko = S.lang !== 'ko' ? ` lang="ko"` : '';
  const col = CATS[p.c].col, best = { am: T.bestAmL, eve: T.bestEveL, night: T.bestNightL }[p.best];
  // 한눈에 보는 정보: 명소 안내가 있으면 그 내용(한국어), 없으면 K링크 기본값
  const F_ = sp ? sp.facts : null;
  const facts = F_ ? [['clock', T.fHours, F_.hours], ['ticket', T.fFee, F_.fee], ['walk', T.fStay, F_.stay], ['sun', T.fWhen, F_.when], ['pin', T.fWhere, F_.access, 1]]
      .filter(x => x[2]).map(([i, k, v, w]) => [i, k, `<span${ko}>${esc(v)}</span>`, w])
    : p.est ? [['clock', T.fHours, `${T.localCheck}${p.closed && p.closed.length ? `<small>${F.closed(p)}</small>` : ''}`], ['walk', T.fStay, T.usually(F.dur(p.h * 60))],
        ['ticket', T.fFee, T.localCheck], ['pin', T.fWhere, esc(`${rn(p.r)} · ${dn(p.dist)}`)]]
    : [['clock', T.fHours, T.localCheck], ['walk', T.fStay, T.usually(F.dur(p.h * 60))],
        ['pin', T.fWhere, `${esc(stationOf(p))}${S.lang !== 'ko' ? `<small lang="ko">${esc(p.st)}</small>` : ''}`, 1]];
  if (!F_ && best) facts.splice(2, 0, ['sun', T.fWhen, best]);
  if (p.season) facts.splice(1, 0, ['cal', T.fSeason, T.season(p.season[0], p.season[1]), 1]);
  { const half = facts.filter(f => !f[3]); if (half.length % 2) half[half.length - 1][3] = 1; }   // 두 칸씩 맞추고 남는 칸은 넓게
  const factsHtml = `<div class="pdx-facts">${facts.map(([i, k, v, w]) => `<div class="pdx-f ${w ? 'wide' : ''}"><span class="i" style="color:${col}">${ic(i)}</span><div><small>${k}</small><b>${v}</b></div></div>`).join('')}</div>`;
  const photo = sp && sp.photo ? `<figure class="pdx-ph"><img src="${esc(sp.photo.src)}" alt="${esc(sp.photo.alt)}" loading="lazy" decoding="async"><figcaption>${T.photoBy} ${sp.photo.link ? `<a href="${esc(sp.photo.link)}" target="_blank" rel="noopener nofollow">${esc(sp.photo.by)}</a>` : esc(sp.photo.by)} · ${esc(sp.photo.lic)}</figcaption></figure>`
    : '';   // 사진이 없으면 큰 색 상자 대신 바로 이름부터 (2026-11-12 배치 개선)
  const chips = [`<span class="pdx-cat" style="background:${col}">${catIcon(p.c).replace('<svg ', '<svg width="14" height="14" ')}${esc(T.cats[p.c])}</span>`,
    p.best === 'night' && p.c !== 'night' ? `<span class="pdx-chip">${T.bestNight}</span>` : p.best === 'am' ? `<span class="pdx-chip">${T.bestAm}</span>` : '',
    p.far ? `<span class="pdx-chip">${T.far}</span>` : ''].join('');
  const sec = (title, body, extra = '') => `<section class="pdx-sec"><h3>${title}${extra}</h3>${body}</section>`;
  const see = sp && sp.see && sp.see.length ? sec(T.seeTitle, `<ol class="pdx-see"${ko}>${sp.see.map(([a, b]) => `<li><b>${esc(a)}</b><span>${esc(b)}</span></li>`).join('')}</ol>`, koOnly()) : '';
  const tips = sp && sp.tips && sp.tips.length ? `<div class="pdx-tips"${ko}><h3>${T.tipsTitle}</h3><ul>${sp.tips.map(t => `<li>${ic('check', 16)}<span>${esc(t)}</span></li>`).join('')}</ul></div>` : '';
  const course = g && (g.days || g.area) ? sec(T.courseTitle, `${g.area ? `<div class="pdx-area"${ko}><small>${T.areaLbl}</small><b>${esc(g.area[0])}</b><span>${esc(g.area[1])}${g.area[2] ? ` · ${esc(g.area[2])}` : ''}</span></div>` : ''}
      ${(g.days || []).map(d => `<div class="pdx-day"${ko}><div class="lbl"><span>${esc(d[0].replace(/\s*—.*$/, ''))}</span><em>${esc(d[1])}</em>${d[2] ? `<b>${esc(d[2])}</b>` : ''}</div><p>${hiRoute(d[3], g.keys)}</p></div>`).join('')}`, koOnly()) : '';
  const moves = g && g.moves ? sec(T.movesTitle, `<div class="pdx-moves"${ko}>${g.moves.map(m => `<div><span>${esc(m[0])}</span><em>${esc(m[1])}</em><b>${esc(m[2])}</b></div>`).join('')}</div>`) : '';
  const faq = g && g.faq ? sec(T.faqTitle, `<div class="pdx-faq"${ko}>${g.faq.map(([q, a]) => `<details><summary>${esc(q)}</summary><p>${esc(a)}</p></details>`).join('')}</div>`) : '';
  const lk = spotOf(id), linkRow = (url, icn, b, sm) => ext(url, `<span class="cicon sm" style="background:var(--at)">${ICONS[icn]}</span><span class="tx"><b lang="ko">${esc(b)}</b>${sm ? `<small lang="ko">${esc(sm)}</small>` : ''}</span>${ICONS.right}`, 'arow');
  const foodRows = [lk.gu ? linkRow(lk.gu.url, 'food2', T.atFood(S.lang === 'ko' ? lk.gu.gu : `${rn(p.r)} ${lk.gu.gu}`, lk.gu.count), lk.gu.cats.map(c => c.cat).join(' · ')) : '',
    ...(lk.f || []).map(x => linkRow(x.url, 'food2', x.name, x.desc))].join('');
  const food = foodRows ? sec(T.foodTitle, `<div class="around">${foodRows}</div>`, koOnly()) : '';
  const trips = lk.t && lk.t.length ? sec(T.tripsTitle, `<div class="around">${lk.t.map(x => linkRow(x.url, 'map', x.name)).join('')}</div>`, koOnly()) : '';
  const near = PLACES.filter(q => q.r === p.r && q.id !== id).map(q => [hav(p, q), q]).sort((a, b) => a[0] - b[0]).slice(0, 3)
    .map(([, q]) => { const L = legBetween(p, q, p.r); return `<div class="prow"><button class="row grow" style="text-align:left;gap:12px" data-act="place" data-v="${q.id}">${cicon(q.c, 'sm')}<span class="tx"><span class="nm">${esc(pn(q.id))}</span><span class="ds">${modeLabel(L)} ${F.dur(L.min)}</span></span></button>${heartBtn(q.id)}</div>`; }).join('');
  const srcRow = sp ? `<div class="pdx-src"><div class="who">${ic('check', 16)}<span>${T.spotFrom}<small>${T.checkedOn(sp.checked)} · ${T.checkBefore}</small></span></div>
      ${(sp.src || []).filter(x => !/aroundtool\.com/.test(x[1])).length ? `<div class="links">${sp.src.filter(x => !/aroundtool\.com/.test(x[1])).map(([n, u]) => ext(u, esc(n))).join('')}</div>` : ''}
      ${sp.url ? ext(sp.url, `${ic('map', 18)}${T.guideMore}`, 'btn ghost block') : ''}</div>`
    : `<div class="pdx-soon">${ic('info', 20)}<div><b>${T.spotSoonH}</b><span>${T.spotSoon}</span>${g ? ext(g.url, `${esc(g.title)} ›`, 'lnk') : ''}</div></div>`;
  return `<button class="back" data-act="unsel">${ICONS.left}${esc(S.ui.lvl === 'district' ? dn(S.ui.d) : rn(p.r))}</button>
    ${photo}
    <div class="pdx-head"><div class="grow"><div class="pdx-chips">${chips}</div><h2 class="pdx-name">${esc(pn(id))}</h2>
      ${S.lang !== 'ko' ? `<div class="pd-ko" lang="ko">${esc(p.n.ko)}</div>` : ''}<div class="pdx-where">${ic('pin', 14)}${esc(rn(p.r))} · ${esc(dn(p.dist))}</div></div>${heartBtn(id)}</div>
    <p class="pdx-one"${sp ? ko : ''}>${esc(sp ? sp.one : pd(id))}</p>
    ${di >= 0 ? `<div class="banner" style="background:var(--green-soft);color:var(--green)">${ic('check')}<span>${T.inPlanDay(di + 1)}</span><button class="btn sm soft" data-act="gotoDay" data-v="${di}">${T.viewPlan}</button></div>` : ''}
    ${factsHtml}
    <div class="pd-acts"><button class="btn ${isSaved(id) ? 'ghost' : ''}" data-save="${id}">${isSaved(id) ? ICONS.check : ICONS.plus}${isSaved(id) ? T.savedBtn : T.saveBtn}</button>
      ${S.plan && di < 0 && S.plan.days.some(d => d.r === p.r) ? `<button class="btn ghost" data-act="addToPlan" data-v="${id}">${ICONS.plus}${T.addToPlan}</button>` : ''}
      <button class="btn ghost taxi" data-act="taxi" data-v="${id}" style="flex:0 0 auto" aria-label="${esc(T.taxiCard)}">${ICONS.taxi}<span>${T.taxiShort}</span></button></div>
    ${p.est ? `${ext(mapUrl(p), `${ICONS.pin}${T.openMap}`, 'btn ghost block maplink')}${sp ? '' : `<p class="note">${T.estNote}</p>`}` : ''}
    ${see}${tips}${course}${food}${moves}${faq}${trips}
    ${near ? sec(T.nearTitle, `<div class="list">${near}</div>`) : ''}
    ${srcRow}
    ${aroundCard(p.r, p.dist, true)}`;
}

/* ---------- 장소 상세 새 틀 시안 (2026-11-19, 대표 확인용 · PDX2가 켜진 장소만) ---------- */
const P2_TIP = { ko: ['호텔 총액 계산기', '봉사료·세금 넣은 실제 숙박비', 'https://www.aroundtool.com/hotel_total_price_calculator.html', [['봉사료', '% 입력'], ['세금', '% 입력'], ['리조트피', '고정 요금']], '1박 표시 요금에 봉사료·세금·리조트피를 더해 실제로 낼 숙박비를 계산해요.'],
  ov: ['환율 계산기', '현지 금액을 원화로 바로', 'https://www.aroundtool.com/exchange_rate_calculator.html', [['통화', '달러·엔·바트 등'], ['금액', '현지 금액 입력'], ['결과', '원화 환산']], '여행지 금액을 원화로 바꿔 예산을 잡아요.'] };
function p2Data(id) {
  const p = PBY[id], lk = spotOf(id), g = lk.g, tip = P2_TIP[isOv(p.r) ? 'ov' : 'ko'], items = [];
  if (lk.gu) items.push(['food', '맛집', `${lk.gu.gu} 맛집 ${lk.gu.count}곳`, `${lk.gu.cats.length}개 카테고리`]);
  if (g) items.push(['course', '코스', g.title, g.days && g.days.length ? `${g.days[0][0].replace(/\s*—.*$/, '')}~${g.days[g.days.length - 1][0].replace(/\s*—.*$/, '')} 일정별 동선` : '일정별 동선·교통']);
  items.push(['tip', '꿀팁', tip[0], tip[1]]);
  return { p, lk, g, tip, items };
}
/* 이 장소가 나오는 글 (2026-11-25 i261125-03): around.json spots[id].t(여행)·f(맛집) — 3개까지 보이고 나머지는 접기 */
function p2Posts(lk) {
  const seen = new Set(), rows = [...(lk.t || []).map(x => ['여행', x]), ...(lk.f || []).map(x => ['맛집', x])]
    .filter(([, x]) => x && x.url && !seen.has(x.url) && seen.add(x.url));
  if (!rows.length) return '';
  const row = ([tag, x]) => `<a class="p2-it" href="${esc(x.url)}" target="_blank" rel="noopener"><span class="p2-tag">${tag}</span><span class="tx"><b>${esc(x.name)}</b>${x.desc ? `<small>${esc(x.desc)}</small>` : ''}</span><span class="p2-ar">›</span></a>`;
  const more = rows.slice(3);
  return `<h3 class="p2-h p2-line">이 장소가 나오는 글</h3>${rows.slice(0, 3).map(row).join('')}${more.length ? `<details class="p2-more"><summary>글 ${more.length}개 더 보기</summary>${more.map(row).join('')}</details>` : ''}`;
}
/* 길찾기 (2026-12-05): 국내는 네이버지도·카카오맵, 해외는 구글 지도. 좌표로 바로 연다 */
const NAV_T = { ko: ['지도 앱으로 길찾기', '네이버지도', '카카오맵 길찾기', '구글 지도 길찾기'], en: ['Directions', 'Naver Map', 'KakaoMap route', 'Google Maps route'], zh: ['导航', 'Naver地图', 'Kakao地图导航', 'Google地图导航'], ja: ['道案内', 'NAVER地図', 'カカオマップで経路', 'Googleマップで経路'] };
/* 12-24 대표: 애매한 정보는 아는 데까지만 보이고 '확인 필요' */
const LOC_CHECK = { ko: '정확한 위치 확인 필요', en: 'Check the exact location', zh: '请确认具体位置', ja: '正確な場所は要確認' };
/* 12-25 K65 대표 '6개는 넘기지 말자': 구역도 장소 많은 차례로 5개 + 더 보기 */
function zoneChips(r, ds) {
  const all = PLACES.filter(p => p.r === r), other = all.length - all.filter(p => p.dist && ds.some(d => d.id === p.dist)).length, W = { ko: ['그 밖', '더 보기'], en: ['Elsewhere', 'More'], zh: ['其他', '更多'], ja: ['その他', 'もっと見る'] }[S.lang] || ['Elsewhere', 'More'];
  const n = x => `<span class="muted" style="font-weight:var(--w3)">${x}</span>`, pin = ICONS.pin.replace('<svg ', '<svg width="16" height="16" ');
  const L = ds.map(d => [d.ids.length, `<button class="chip" data-act="district" data-v="${d.id}">${pin}${esc(tr4(d.n))}${n(d.ids.length)}</button>`]);
  const tail = other > 0 && other < all.length ? [`<button class="chip ${S.ui.zx === r ? 'on' : ''}" data-act="zoneRest" data-v="${r}" aria-pressed="${S.ui.zx === r}">${W[0]}${n(other)}</button>`] : [];
  if (L.length + tail.length <= 6 || S.ui.zAll === r) return L.map(x => x[1]).concat(tail).join('');
  return L.sort((a, b) => b[0] - a[0]).slice(0, 5).map(x => x[1]).join('') + `<button class="chip k-zmore" data-act="zoneAll" data-v="${r}" aria-expanded="false">${W[1]}</button>`;
}
function navUrls(p) {
  const t = NAV_T[S.lang] || NAV_T.en, nm = p.lo ? `${p.st.split(' ')[1] || p.st} ${p.n.ko}` : (p.n && (p.n.ko || p.n.en)) || '', ll = `${p.lat},${p.lng}`;
  return isOv(p.r) ? [{ u: `https://www.google.com/maps/dir/?api=1&destination=${ll}`, l: t[3], k: 'google' }]
    : [{ u: `https://map.naver.com/p/search/${encodeURIComponent(nm)}${p.na ? '' : `?c=${p.lng},${p.lat},15,0,0,0,dh`}`, l: t[1], k: 'naver' }, { u: p.ax || p.lo ? `https://map.kakao.com/link/search/${encodeURIComponent(p.lo ? nm : p.st)}` : `https://map.kakao.com/link/to/${encodeURIComponent(nm)},${ll}`, l: t[2], k: 'kakao' }];   // ax: 자리를 근처로만 아는 맛집은 주소로 찾는다
}
function navLinks(p) {
  const t = NAV_T[S.lang] || NAV_T.en;
  return `<div class="p2-nav"><small>${esc(t[0])}</small><div class="p2-acts">${navUrls(p).map(x => `<a class="btn ghost" href="${esc(x.u)}" target="_blank" rel="noopener" onclick="track('klink_nav',{app:'${x.k}'})">${ICONS.pin}<span>${esc(x.l)}</span></a>`).join('')}</div></div>`;
}
/* 12-25 K60: 휴대폰은 길찾기가 아래 버튼 하나. 지도 앱이 둘이면 눌러서 고른다 */
function navDock(p, label) {
  const L = navUrls(p), c = 'btn ghost k-nav';
  return L.length === 1 ? `<a class="${c}" href="${esc(L[0].u)}" target="_blank" rel="noopener" onclick="track('klink_nav',{app:'${L[0].k}',from:'dock'})">${ICONS.pin}<span>${esc(label)}</span></a>` : `<button type="button" class="${c}" data-act="navPick" data-v="${p.id}" aria-haspopup="menu">${ICONS.pin}<span>${esc(label)}</span></button>`;
}
const offDay = p => p.my ? '' : [p.season && T.season(p.season[0], p.season[1]), p.closed && p.closed.length && p.closed.length < 7 && F.closed(p)].filter(Boolean).join(' · ');   // 12-23 K14: 안내 글이 없는 곳도 쉬는 요일은 보여 준다
function placeDetail2(id) {
  const { p, lk, items } = p2Data(id), sp = lk.s, F_ = sp ? sp.facts : null, D = DL();
  let shopN = 0; const near = p.na ? [] : PLACES.filter(q => q.r === p.r && q.id !== id && !q.na).map(q => [hav(p, q), q]).sort((a, b) => a[0] - b[0]).filter(x => !x[1].shop || ++shopN < 2).slice(0, 3);   // 12-24 맛집은 한 곳까지
  const nearHtml = near.map(([d, q]) => { const ph = spotOf(q.id).s && spotOf(q.id).s.photo; return `<button class="p2-near" data-act="place" data-v="${q.id}">${ph ? `<img src="${esc(ph.src)}" alt="${esc(ph.alt)}" loading="lazy">` : `<span class="p2-noph" style="background:${CATS[q.c].col}">${catIcon(q.c)}</span>`}<b>${esc(pn(q.id))}</b><small>${esc(T.cats[q.c])} · ${esc(D.km(d < 10 ? d.toFixed(1) : Math.round(d)))}</small></button>`; }).join('');
  const short = (v, fee) => { let x = String(v || ''), a = x.split(/\s*[·(]/)[0]; const ok = /무료|\d|확인|유료|다름|없음|변동|free|check|免|無料|[¥$₩]/i; if (fee && !ok.test(a)) { const q = x.replace(/\([^)]*\)/g, ' ').replace(/\s+/g, ' ').split(/ · |, |\. /).map(z => z.trim()).filter(Boolean); a = q.find(z => ok.test(z)) || (/확인/.test(x) ? '확인 필요' : q[0] || a); } return esc(a.replace('방문 전 확인', '확인 필요')).replace(/~(?=[^\d\s])/g, '~<wbr>'); };   /* 12-28 '대릉원·첨성대 무료'가 '대릉원'으로만 보이던 것 */
  /* 12-23: 확인 전(est)인 0원은 무료가 아니라 '현지 확인'. 외국어는 사실만 짧게 옮긴다 */
  const fo = feeOf(p), fee = fo.known ? (KOFF() ? factTr(fo.t, 'fee') : fo.t) : T.localCheck, bestL = D[p.best] || D.any;
  const cut1 = v => String(v || '').split(/\s*[·(]/)[0].trim(), wT = F_ && KOFF() ? factTr(cut1(F_.when), 'when') : '';
  const won = /^(.*?) ?(\d[\d,]*원(?:대|~)?)$/.exec((F_ && F_.fee) || '');
  const nums = p.shop ? [KOFF() ? [p.cost ? factTr(p.cost.toLocaleString() + '원', 'fee') : FACT_CHECK[S.lang] || FACT_CHECK.en, D.price] : won ? [won[2], won[1]] : ['확인 필요', D.price], [F.dur(p.h * 60), D.stay], [F_ ? (KOFF() ? factTr(F_.when, 'when') : F_.when) : bestL, D.when]]
    : !F_ ? [[fee, p.c === 'cafe' ? D.price : D.fee], [F.dur(p.h * 60), D.stay], [bestL, D.when]]
    : KOFF() ? [[factTr(cut1(F_.fee), 'fee'), (p.c === 'cafe' ? D.price : D.fee)], [factTr(cut1(F_.stay), 'stay') || F.dur(p.h * 60), D.stay], [!wT || wT === FACT_CHECK[S.lang] ? bestL : wT, D.when]]
    : [[F_.fee, (p.c === 'cafe' ? D.price : D.fee)], [F_.stay, D.stay], [F_.when, D.when]];
  const tipL = sp && sp.tips && sp.tips.length ? (KOFF() ? ((window.__TIPS__ || {})[id] || []) : sp.tips) : [];
  const di = placeInPlan(id);
  const hph = (sp && sp.photo) || ((spotOf(id).s || {}).photo);   // 디자인 D3: 큰 대표 사진 + 분류·저장 버튼
  const hero = hph ? `<figure class="p2-hero"><img src="${esc(hph.src)}" alt="${esc(hph.alt || pn(id))}" decoding="async"><span class="p2-hcat">${cicon(p.c, 'sm')}${esc(T.cats[p.c] || '')}</span><button class="p2-hsave k-save ${isSaved(id) ? 'on' : ''}" data-save="${id}" aria-pressed="${isSaved(id)}" aria-label="${esc(pn(id))} ${(PICK_T[S.lang] || PICK_T.en)[isSaved(id) ? 1 : 0]}">${pickIn(id)}</button><figcaption>${photoCredit(hph)}</figcaption></figure>` : '';
  return `<div class="p2">${hero}
    <div class="p2-path"><button data-act="korea">${esc(isOv(p.r) ? countryName(REGIONS[p.r].cc) : T.korea)}</button> › <button data-act="region" data-v="${p.r}">${esc(rn(p.r))}</button> › <span>${esc(dn(p.dist))}</span></div>
    <h2 class="p2-name">${esc(pn(id))}</h2><p class="p2-one">${esc(pd(id))}</p>
    ${tipL.length ? `<div class="p2-tips"><h3>${esc(D.tips)}</h3><ol>${tipL.slice(0, 3).map(t => `<li>${esc(t)}</li>`).join('')}</ol></div>` : (!SPOT_DONE[p.r] && (window.__SPOTREG__ || []).includes(p.r) ? `<div class="k-skel" aria-hidden="true"><i style="width:38%"></i><i></i><i style="width:82%"></i></div>` : '')}
    <div class="p2-nums">${nums.map(([v, k], i) => `<div><b>${short(v, !i)}</b><small>${k}</small></div>`).join('')}</div>
    ${p.shop ? `<p class="p2-sub">${esc(KOFF() ? stationOf(p) : p.st)}${p.lo ? ` · ${LOC_CHECK[S.lang] || LOC_CHECK.en}` : ''}<br>${shopHours(p).replace(/ · /g, ', ').split(/(?<=,) /).filter(Boolean).map(x => `<span style="white-space:nowrap">${esc(x)}</span>`).join(' ')}</p>` : ''}
    <p class="p2-sub"${p.shop ? ' hidden' : ''}>${(p.shop ? [] : KOFF() ? [stationOf(p), F_ && F_.hours ? factTr(String(F_.hours).split(' · ')[0], 'hours') : '', offDay(p)] : [p.st || (F_ && F_.access), F_ && F_.hours ? String(F_.hours).split(' · ')[0] : '', offDay(p)]).filter(Boolean).map(esc).join(' · ')}</p>
    ${!KOFF() && sp && sp.see && sp.see.length ? `<div class="p2-see"><h3>볼거리</h3><ul>${sp.see.slice(0, 3).map(([a, b]) => `<li><b>${esc(a)}</b>${esc(String(b || ''))}</li>`).join('')}</ul></div>` : ''}
    ${checkedLine(id)}
    <div class="p2-acts"><button class="btn ghost k-save ${isSaved(id) ? 'on' : ''}" data-save="${id}" aria-pressed="${isSaved(id)}">${isSaved(id) ? ICONS.check : ICONS.plus}<span>${esc(isSaved(id) ? T.savedBtn : T.saveBtn)}</span></button></div>
    ${navLinks(p)}
    ${nearHtml ? `<h3 class="p2-h">${esc(D.near)}</h3><div class="p2-nears">${nearHtml}</div>` : ''}
    ${KOFF() ? '' : p2Posts(lk)}
    ${KOFF() ? '' : `<h3 class="p2-h p2-line">어라운드툴에서 보기</h3>${items.map(([k, tag, t, d]) => `<button class="p2-it" onclick="p2Pop('${k}','${id}')"><span class="p2-tag">${tag}</span><span class="tx"><b>${esc(t)}</b><small>${esc(d)}</small></span><span class="p2-ar">›</span></button>`).join('')}`}
  </div>`;
}
function p2Pop(kind, id) {
  const { lk, g, tip } = p2Data(id), nums = x => `<div class="p2-nums">${x.map(([v, k]) => `<div><b>${esc(v)}</b><small>${esc(k)}</small></div>`).join('')}</div>`;
  const go = (u, t = '어라운드툴에서 전체 보기') => `<a class="btn block p2-go" href="${esc(u)}" target="_blank" rel="noopener">${t}</a>`;
  let h = '';
  if (kind === 'food' && lk.gu) h = `<span class="p2-tag">맛집</span><h3 class="p2-pt">${esc(lk.gu.gu)} 맛집 ${lk.gu.count}곳</h3><p class="p2-one">광고·협찬 빼고 재방문 언급·공식 지정 근거로 골랐어요</p>
    ${nums([[`${lk.gu.count}곳`, '전체'], [`${lk.gu.cats.length}개`, '카테고리'], [`${(lk.f || []).length}개`, '근처 먹거리 글']])}
    <h4 class="p2-h">카테고리</h4><div class="p2-chips">${lk.gu.cats.map(c => `<a href="${esc(c.url)}" target="_blank" rel="noopener">${esc(c.cat)} ${c.count}</a>`).join('')}</div>
    ${(lk.f || []).length ? `<h4 class="p2-h">근처 먹거리</h4>${lk.f.map(x => `<div class="p2-row"><b>${esc(x.name)}</b><span>${esc(x.desc)}</span></div>`).join('')}` : ''}${go(lk.gu.url)}`;
  if (kind === 'course' && g) h = `<span class="p2-tag">코스</span><h3 class="p2-pt">${esc(g.title)}</h3><p class="p2-one">이 장소가 들어간 어라운드툴 일정이에요</p>
    ${nums([[`${(g.days || []).length}가지`, '일정'], [g.area ? g.area[0] : '-', '권역'], [g.area && g.area[2] ? g.area[2].replace(/^.*?(\d+시간|\d+분)$/, '$1') : '-', '둘러보기']])}
    <h4 class="p2-h">일정에서는</h4>${(g.days || []).map(d => `<div class="p2-row"><b>${esc(d[0].replace(/\s*—.*$/, ''))} ${esc(d[1])}</b><span>${esc(d[3])}</span></div>`).join('')}
    ${g.moves && g.moves[0] ? `<h4 class="p2-h">가는 법</h4><div class="p2-row"><b>${esc(g.moves[0][0])}</b><span>${esc(g.moves[0][1])} · ${esc(g.moves[0][2])}</span></div>` : ''}${go(g.url)}`;
  if (kind === 'tip') h = `<span class="p2-tag">꿀팁</span><h3 class="p2-pt">${esc(tip[0])}</h3><p class="p2-one">${esc(tip[4])}</p>
    ${nums(tip[3].map(([a, b]) => [a, b]))}${go(tip[2], '계산기 열기')}`;
  openModal(`<button class="p2-x" data-close aria-label="닫기">×</button>${h}`);
}

/* ---------- 지역·구역 화면도 장소와 같은 새 틀 (2026-11-19) ---------- */
function areaDetail2() {
  const r = S.ui.r, inD = S.ui.lvl === 'district', ds = GEO.regions[r].districts, did = inD ? S.ui.d : null;
  const list = PLACES.filter(p => p.r === r && (!inD || p.dist === did)), ar = aroundRegion(r), gu = did ? aroundGu(did) : null;
  const withPh = list.filter(p => spotOf(p.id).s && spotOf(p.id).s.photo), pick = withPh.concat(list.filter(p => !withPh.includes(p))).slice(0, 3);
  const nearHtml = pick.map(q => { const ph = spotOf(q.id).s && spotOf(q.id).s.photo; return `<button class="p2-near" data-act="place" data-v="${q.id}">${ph ? `<img src="${esc(ph.src)}" alt="${esc(ph.alt)}" loading="lazy">` : `<span class="p2-noph" style="background:${CATS[q.c].col}">${catIcon(q.c)}</span>`}<b>${esc(pn(q.id))}</b><small>${esc(T.cats[q.c])}</small></button>`; }).join('');
  const cats = new Set(list.map(p => p.c)).size;
  const food = gu ? gu.count : ar && ar.food ? ar.food.count : 0;
  const nums = [[`${list.length}곳`, '장소'], inD ? [`${cats}가지`, '종류'] : [`${ds.length}곳`, '구역'], [food ? `${food}곳` : '-', '맛집 기록']];
  const cs = ((ar || {}).courses || []).filter(c => c.days.some(d => d.ids.some(id => PBY[id])));
  const items = [];
  if (gu) items.push(['food', '맛집', `${gu.gu} 맛집 ${gu.count}곳`, `${gu.cats.length}개 카테고리`]);
  else if (ar && ar.food) items.push(['food', '맛집', `${rn(r)} 맛집 ${ar.food.count}곳`, `${ar.gus.length}개 지역 기록`]);
  if (ar && ar.trip) items.push(['course', '코스', ar.trip.name || `${rn(r)} 여행`, cs.length ? `추천 코스 ${cs.length}가지` : '일정별 동선·교통']);
  items.push(['tip', '꿀팁', P2_TIP[isOv(r) ? 'ov' : 'ko'][0], P2_TIP[isOv(r) ? 'ov' : 'ko'][1]]);
  const key = `${r}|${did || ''}`;
  const path = `<button data-act="korea">${esc(isOv(r) ? countryName(REGIONS[r].cc) : T.korea)}</button> › ${inD ? `<button data-act="region" data-v="${r}">${esc(rn(r))}</button> › <span>${esc(dn(did))}</span>` : `<span>${esc(rn(r))}</span>`}`;
  const more = inD ? `<details class="p2-more"><summary>장소 ${list.length}곳 모두 보기</summary><div class="list">${list.map(p => placeRow(p)).join('')}</div></details>`
    : `<details class="p2-more"><summary>구역 ${ds.length}곳 보기</summary><div class="p2-chips">${ds.map(d => `<button data-act="district" data-v="${d.id}">${esc(tr4(d.n))} ${d.ids.length}</button>`).join('')}</div></details>`;
  return `<div class="p2"><div class="p2-path">${path}</div>
    <h2 class="p2-name">${esc(inD ? dn(did) : rn(r))}</h2><p class="p2-one">${esc(inD ? `${rn(r)} · ${dn(did)}` : tr4(REGION_TAG[r]))}</p>
    ${nearHtml ? `<h3 class="p2-h">추천 여행지</h3><div class="p2-nears">${nearHtml}</div>` : ''}
    <div class="p2-nums">${nums.map(([v, k]) => `<div><b>${esc(v)}</b><small>${k}</small></div>`).join('')}</div>
    <div class="p2-acts"><button class="btn ghost k-save" data-act="tab" data-v="saved">${ICONS.plus}<span>${esc(T.saveBtn)}</span></button></div>
    <h3 class="p2-h p2-line">어라운드툴에서 보기</h3>
    ${items.map(([k, tag, t, d]) => `<button class="p2-it" onclick="a2Pop('${k}','${key}')"><span class="p2-tag">${tag}</span><span class="tx"><b>${esc(t)}</b><small>${esc(d)}</small></span><span class="p2-ar">›</span></button>`).join('')}
    ${more}</div>`;
}
function a2Pop(kind, key) {
  const [r, did] = key.split('|'), ar = aroundRegion(r) || {}, gu = did ? aroundGu(did) : null, tip = P2_TIP[isOv(r) ? 'ov' : 'ko'];
  const nums = x => `<div class="p2-nums">${x.map(([v, k]) => `<div><b>${esc(v)}</b><small>${esc(k)}</small></div>`).join('')}</div>`;
  const go = (u, t = '어라운드툴에서 전체 보기') => `<a class="btn block p2-go" href="${esc(u)}" target="_blank" rel="noopener">${t}</a>`;
  const cs = (ar.courses || []).filter(c => c.days.some(d => d.ids.some(id => PBY[id])));
  let h = '';
  if (kind === 'food' && gu) h = `<span class="p2-tag">맛집</span><h3 class="p2-pt">${esc(gu.gu)} 맛집 ${gu.count}곳</h3><p class="p2-one">광고·협찬 빼고 재방문 언급·공식 지정 근거로 골랐어요</p>
    ${nums([[`${gu.count}곳`, '전체'], [`${gu.cats.length}개`, '카테고리'], [rn(r), '지역']])}<h4 class="p2-h">카테고리</h4><div class="p2-chips">${gu.cats.map(c => `<a href="${esc(c.url)}" target="_blank" rel="noopener">${esc(c.cat)} ${c.count}</a>`).join('')}</div>${go(gu.url)}`;
  else if (kind === 'food' && ar.food) h = `<span class="p2-tag">맛집</span><h3 class="p2-pt">${esc(rn(r))} 맛집 ${ar.food.count}곳</h3><p class="p2-one">광고·협찬 빼고 재방문 언급·공식 지정 근거로 골랐어요</p>
    ${nums([[`${ar.food.count}곳`, '전체'], [`${ar.gus.length}곳`, '지역'], [`${ar.gus.reduce((a, g) => a + g.cats.length, 0)}개`, '카테고리']])}<h4 class="p2-h">지역</h4><div class="p2-chips">${ar.gus.map(g => `<a href="${esc(g.url)}" target="_blank" rel="noopener">${esc(g.gu)} ${g.count}</a>`).join('')}</div>${go(ar.food.url)}`;
  if (kind === 'course' && ar.trip) h = `<span class="p2-tag">코스</span><h3 class="p2-pt">${esc(ar.trip.name || rn(r) + ' 여행')}</h3><p class="p2-one">${esc(ar.trip.title || '')}</p>
    ${cs.length ? `<h4 class="p2-h">추천 코스</h4>${cs.map((c, k) => `<div class="p2-row"><b>${esc(c.t.replace(/\s*—.*$/, ''))}</b><span>${c.days.length}일 · ${esc(c.days[0].ids.filter(id => PBY[id]).map(id => pn(id)).slice(0, 3).join(' → '))}</span></div>`).join('')}` : ''}${go(ar.trip.url)}`;
  if (kind === 'tip') h = `<span class="p2-tag">꿀팁</span><h3 class="p2-pt">${esc(tip[0])}</h3><p class="p2-one">${esc(tip[4])}</p>${nums(tip[3])}${go(tip[2], '계산기 열기')}`;
  openModal(`<button class="p2-x" data-close aria-label="닫기">×</button>${h}`);
}

/* ---------- 첫 화면(어디로 갈까요)도 같은 새 틀 — 시안 ---------- */
function koreaDetail2() {
  const ov = S.ui.scope === 'ov', ids = ov ? OV_IDS : KR_IDS;
  const pool = PLACES.filter(p => ids.includes(p.r) && spotOf(p.id).s && spotOf(p.id).s.photo);
  const pick = ids.map(r => pool.find(p => p.r === r)).filter(Boolean).slice(0, 3);
  const nearHtml = pick.map(q => { const ph = spotOf(q.id).s.photo; return `<button class="p2-near" data-act="place" data-v="${q.id}"><img src="${esc(ph.src)}" alt="${esc(ph.alt)}" loading="lazy"><b>${esc(pn(q.id))}</b><small>${esc(rn(q.r))}</small></button>`; }).join('');
  const seg = `<div class="p2-seg"><button class="${ov ? '' : 'on'}" data-act="scope" data-v="kr">국내 ${KR_IDS.length}</button><button class="${ov ? 'on' : ''}" data-act="scope" data-v="ov">해외 ${OV_IDS.length}</button></div>`;
  const tiles = ids.map(r => `<button class="p2-tile" data-act="region" data-v="${r}"><b>${esc(rn(r))}</b><small>${PLACES.filter(p => p.r === r).length}곳</small></button>`).join('');
  const A = AROUND || {}, c = A.counts || {};
  const items = [['맛집', `전국 맛집 ${c.places || ''}곳`, `${c.gu || ''}개 지역 기록`, A.food], ['코스', `여행 코스 ${c.trips || ''}곳`, '일정별 동선·예산·교통', A.travel], ['꿀팁', P2_TIP.ko[0], P2_TIP.ko[1], P2_TIP.ko[2]]];
  return `<div class="p2"><h2 class="p2-name">어디로 갈까요?</h2><p class="p2-one">지역을 고르면 장소와 일정을 볼 수 있어요</p>${seg}
    <h3 class="p2-h">추천 여행지</h3><div class="p2-nears">${nearHtml}</div>
    <h3 class="p2-h">${ov ? '해외 도시' : '국내 지역'}</h3><div class="p2-tiles">${tiles}</div>
    <h3 class="p2-h p2-line">어라운드툴에서 보기</h3>
    ${items.map(([tag, t, d, u]) => `<a class="p2-it" href="${esc(u || '#')}" target="_blank" rel="noopener"><span class="p2-tag">${tag}</span><span class="tx"><b>${esc(t)}</b><small>${esc(d)}</small></span><span class="p2-ar">›</span></a>`).join('')}</div>`;
}
function stationOf(p) { const v = /역/.test(p.st) ? stationTr(p.st) : ''; return v && (S.lang === 'ko' || !/[가-힣]/.test(v)) ? v : `${rn(p.r)} ${dn(p.dist)}`; }   // 외국어 화면에 한국어 주소가 섞이지 않게 (2026-12-24)
const mapUrl = p => `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(`${p.n.en} ${REGIONS[p.r].t[2]}`)}`;
// 해외에서 기사님께 보여 줄 현지어 이름과 한마디
const LOCAL_LANG = { jp: 'ja', tw: 'zh', hk: 'zh', mo: 'zh', cn: 'zh' };
const LOCAL_SAY = { ja: n => `${n}までお願いします。`, zh: n => `请到${n}。`, en: n => `Please take me to ${n}.` };
const ST_NAMES = { '경복궁': ['景福宫', 'Gyeongbokgung', '景福宮'], '안국': ['安国', 'Anguk', '安国'], '이촌': ['二村', 'Ichon', '二村'], '종로5가': ['钟路5街', 'Jongno 5-ga', '鍾路5街'], '을지로3가': ['乙支路3街', 'Euljiro 3-ga', '乙支路3街'],
  '신사': ['新沙', 'Sinsa', '新沙'], '명동': ['明洞', 'Myeong-dong', '明洞'], '홍대입구': ['弘大入口', 'Hongik Univ.', '弘大入口'], '서울숲': ['首尔林', 'Seoul Forest', 'ソウルの森'], '압구정로데오': ['狎鸥亭罗德奥', 'Apgujeong Rodeo', '狎鴎亭ロデオ'],
  '신논현': ['新论岘', 'Sinnonhyeon', '新論峴'], '성수': ['圣水', 'Seongsu', '聖水'], '동대문역사문화공원': ['东大门历史文化公园', 'DDP', '東大門歴史文化公園'], '여의나루': ['汝矣渡口', 'Yeouinaru', '汝矣ナル'], '종로3가': ['钟路3街', 'Jongno 3-ga', '鍾路3街'],
  '신용산': ['新龙山', 'Sinyongsan', '新龍山'], '삼성': ['三成', 'Samseong', '三成'], '잠실': ['蚕室', 'Jamsil', '蚕室'], '광화문': ['光化门', 'Gwanghwamun', '光化門'], '고속터미널': ['高速巴士客运站', 'Express Bus Terminal', '高速ターミナル'],
  '해운대': ['海云台', 'Haeundae', '海雲台'], '토성': ['土城', 'Toseong', '土城'], '자갈치': ['札嘎其', 'Jagalchi', 'チャガルチ'], '광안': ['广安', 'Gwangan', '広安'], '서면': ['西面', 'Seomyeon', '西面'], '오시리아': ['奥西利亚', 'OSIRIA', 'オシリア'],
  '센텀시티': ['Centum City', 'Centum City', 'センタムシティ'], '시청': ['市厅', 'City Hall', '市庁'], '회현': ['会贤', 'Hoehyeon', '会賢'], '혜화': ['惠化', 'Hyehwa', '恵化'], '망원': ['望远', 'Mangwon', '望遠'], '노량진': ['鹭梁津', 'Noryangjin', '鷺梁津'] };
function stationTr(st) { const m = /^(.+?)역(?: (\S+)번 출구)?$/.exec(st); if (!m || S.lang === 'ko') return st; const nm = ST_NAMES[m[1]] ? ST_NAMES[m[1]][LANG_IDX[S.lang] - 1] : m[1]; return T.station(nm, m[2]); }

/* ---------- modals ---------- */
function openModal(html, onMount) {
  closeModal(); const sc = document.createElement('div'); sc.className = 'scrim'; sc.innerHTML = `<div class="modal" role="dialog" aria-modal="true"><div class="grab2"></div>${html}</div>`;
  sc.addEventListener('click', e => { if (e.target === sc) closeModal(); }); document.body.appendChild(sc);
  $$('[data-close]', sc).forEach(b => b.onclick = closeModal);
  const md = sc.querySelector('.modal'); if (onMount) onMount(md);
  /* 12-24 K32: 모든 창에 × (안에서 다시 그리는 창은 그린 뒤 다시 붙인다). 자기 × 가 있는 창은 그대로 */
  const cx = () => { if (md.querySelector('.p2-x,.t2-x,.m-x')) return; const b = document.createElement('button'); b.type = 'button'; b.className = 'm-x'; b.setAttribute('aria-label', T.close || '닫기'); b.textContent = '×'; b.onclick = closeModal; md.insertBefore(b, md.firstChild); };
  cx(); new MutationObserver(cx).observe(md, { childList: true }); return sc;
}
function closeModal() { setTimeout(() => { window.__v3fixAfter = 0; }, 0); $$('.scrim').forEach(s => s.remove()); }
document.addEventListener('keydown', e => { if (e.key !== 'Escape') return; const mn = $$('.menu'); if (mn.length) { mn.forEach(m => m.remove()); return; } if ($('.scrim')) closeModal(); });
function openMenu(anchor, items) {
  $$('.menu').forEach(m => m.remove()); const m = document.createElement('div'); m.className = 'menu'; m.setAttribute('role', 'menu');
  m.innerHTML = items.map((it, k) => it === '-' ? '<hr>' : `<button role="menuitem" data-k="${k}" class="${it.danger ? 'danger' : ''}" ${it.disabled ? 'disabled style="opacity:.35"' : ''}>${ICONS[it.icon] || ''}<span>${it.label}</span></button>`).join('');
  document.body.appendChild(m);
  const r = anchor.getBoundingClientRect(), mw = m.offsetWidth, mh = m.offsetHeight;
  m.style.left = clamp(r.right - mw, 8, window.innerWidth - mw - 8) + 'px'; m.style.top = (r.bottom + mh + 8 > window.innerHeight ? Math.max(8, r.top - mh - 6) : r.bottom + 6) + 'px';
  $$('[data-k]', m).forEach(b => b.onclick = e => { e.stopPropagation(); m.remove(); const it = items[+b.dataset.k]; it.fn && it.fn(); });
  setTimeout(() => document.addEventListener('click', function h(e) { if (!m.contains(e.target)) { m.remove(); document.removeEventListener('click', h); } }), 0);
}
function openTaxi(id) {
  const p = PBY[id];
  if (isOv(p.r)) {
    const ll = LOCAL_LANG[REGIONS[p.r].cc] || 'en', nm = p.n[ll] || p.n.en;
    openModal(`<h3>${T.taxiCard}</h3><p class="lead">${T.taxiLead}</p>
      <div class="taxi"><div class="ko" lang="${HTML_LANG[ll]}">${esc(nm)}</div>${nm !== p.n.en ? `<div class="ad" lang="en">${esc(p.n.en)}</div>` : ''}<small>${esc(pn(id))} · ${esc(rn(p.r))}</small></div>
      <div class="taxi" style="background:var(--cobalt-soft)"><div class="ad" lang="${HTML_LANG[ll]}">${esc(LOCAL_SAY[ll](nm))}</div><small>${T.taxiSay}</small></div>
      <button class="btn block ink" style="margin-top:16px" data-close>${T.close}</button>`);
    return;
  }
  openModal(`<h3>${T.taxiCard}</h3><p class="lead">${T.taxiLead}</p>
    <div class="taxi"><div class="ko" lang="ko">${esc(p.n.ko)}</div><div class="ad" lang="ko">${esc(p.st)}</div>${S.lang !== 'ko' ? `<small>${esc(pn(id))} · ${esc(stationOf(p))}</small>` : ''}</div>
    <div class="taxi" style="background:var(--cobalt-soft)"><div class="ad" lang="ko">${esc(`${p.n.ko}${koRo(p.n.ko)} 가 주세요.`)}</div><small>${T.taxiSay}</small></div>
    <button class="btn block ink" style="margin-top:16px" data-close>${T.close}</button>`);
}

/* ---------- trip settings ---------- */
/* 2026-12-23 K3: 날짜·인원만 먼저 보이고, 출발지·예산·하루 일정은 접어 둔다. 저장 버튼은 늘 아래에 보인다. focus='money'면 예산을 바로 연다 */
/* 12-24 K46: '일정 확정하기'에서 열면 단추가 하는 일을 그대로 적는다(일수를 바꾸면 확정하지 않으니 '저장하기') */
const FIX_T = { ko: '이 날짜로 정하기', en: 'Confirm with these dates', zh: '按此日期确定', ja: 'この日付で確定' };
function openTrip(focus) {
  let more = focus === 'money' || focus === 'from', seen = more;
  const t = JSON.parse(JSON.stringify(S.trip)), ta = tripAir();
  t.arr = ta.arr; t.dep = ta.dep; t.kind = tripKind();   // 이번 여행 나라의 공항(국내 여행은 역)으로 맞춘다
  const homeNow = () => ta.cc === 'kr' && t.kind === 'kr';
  // 고를 수 있는 공항·역: 국내 여행=역, 해외 여행(아직 도시 안 고름)=해외 공항 전체, 그 밖=여행 나라 공항
  const apMode = () => homeNow() ? 'home' : (t.kind === 'ov' && !ta.ov) ? 'ovany' : 'cc';
  const codes = () => { const md = apMode(); return Object.keys(AIRPORTS).filter(c => { const a = AIRPORTS[c]; return md === 'home' ? a.home : md === 'ovany' ? a.cc !== 'kr' : (a.cc === ta.cc && !a.home); }); };
  const fix = () => { const L = codes(); if (!L.includes(t.arr)) t.arr = L[0]; if (!L.includes(t.dep)) t.dep = L[0]; };
  fix();
  const draw = m => {
    const ds = []; for (let d = t.start, k = 0; d <= t.end && k < 14; d = addDays(d, 1), k++) ds.push(d); const n = ds.length, pn = S.plan && S.plan.days ? S.plan.days.length : 0;   /* 12-31 K136: 담은 일정이 3박 4일 이상이면 그 일수 단추를 더한다 */
    const hrs = Array.from({ length: 19 }, (_, k) => 6 + k);
    const H = homeNow();
    const opt = (c, v) => `<option value="${c}" ${c === v ? 'selected' : ''}>${esc(an(c))}</option>`;
    const apOpts = v => { const L = codes(); if (apMode() !== 'ovany') return L.map(c => opt(c, v)).join('');
      return [...new Set(L.map(c => AIRPORTS[c].cc))].map(cc => `<optgroup label="${esc(countryName(cc))}">${L.filter(c => AIRPORTS[c].cc === cc).map(c => opt(c, v)).join('')}</optgroup>`).join(''); };
    const hOpts = v => hrs.map(h => `<option value="${h}" ${h === v ? 'selected' : ''}>${hm(h)}</option>`).join('');
    if (t.diffBack == null) t.diffBack = t.dep !== t.arr;
    if (!t.diffBack) t.dep = t.arr;
    const dl = d => { const x = toDate(d); return `${x.getMonth() + 1}월 ${x.getDate()}일(${T.wdL[x.getDay()].slice(0, 1)})`; };
    const pc = PACE[t.pace], hh = h => `${Math.floor(h)}시${h % 1 ? ' 반' : ''}`;
    const paceTxt = `${hh(pc.start)}~${hh(pc.end)} · 관광 하루 약 ${Math.floor(pc.cap / 60)}시간${pc.cap % 60 ? ` ${pc.cap % 60}분` : ''}`;
    m.innerHTML = `<button class="t2-x" data-close aria-label="닫기">×</button><h3 class="t2-h">${T.tripTitle}</h3>
      <div class="t2-f"><div class="t2-l">날짜<small>${n > 0 ? F.nights(n) : ''}</small></div>
        <div class="t2-dates"><label class="dbox t2-d"><b>${dl(t.start)}</b><input type="date" id="t-s" value="${t.start}"></label><span class="t2-ar">→</span><label class="dbox t2-d"><b>${dl(t.end)}</b><input type="date" id="t-e" value="${t.end}" min="${t.start}"></label></div>
        <div class="t2-chips t3-nt" role="group" aria-label="${esc(F.nights(2))}">${(pn > 3 && pn <= 14 ? [1, 2, 3, pn] : [1, 2, 3]).map(k => `<button type="button" data-nt="${k}" class="${n === k ? 'on' : ''}" aria-pressed="${n === k}">${esc(F.nights(k))}</button>`).join('')}</div>
        ${S.plan && noDate(S.trip) ? `<button type="button" class="t2-gd" data-gd>${ICONS.cal}${esc(t3().gd)}<i aria-hidden="true">›</i></button>` : ''}${n >= 14 ? `<p class="note">${T.max14}</p>` : ''}</div>
      <div class="t2-f"><div class="t2-row t2-ppl"><span class="t2-l">인원</span><button class="t2-pm" data-pm="-1" aria-label="한 명 줄이기">−</button><b class="t2-pn">${t.people || 1}명</b><button class="t2-pm" data-pm="1" aria-label="한 명 늘리기">+</button></div>${ageRow(t)}</div>
      <details class="t2-more"${more ? ' open' : ''}><summary><b>출발지·예산·하루 일정</b><small>${esc(an(t.arr))} ${hm(t.arrT)}${H && t.car ? ' · ' + ownT(0) : ''} · ${t.money ? manShort(+t.money).replace(/만$/, '만원') : '예산 없음'} · ${T.paces[t.pace][0]}</small></summary>
      <div class="t2-f"><div class="t2-l">${H ? '오가는 길' : '항공편'}</div>
        ${H ? `<div class="t2-chips t2-car" role="group" aria-label="${ownT(2)}">${[0, 1].map(v => `<button type="button" data-car="${v}" class="${!!t.car === !!v ? 'on' : ''}" aria-pressed="${!!t.car === !!v}">${ownT(v ? 0 : 1)}</button>`).join('')}</div>${t.car ? `<p class="t2-note">${ownT(5)}</p>` : ''}` : ''}
        <div class="t2-row"><span class="t2-k">${H ? '가는 날' : '도착'}</span><select id="t-aa" class="t2-s">${apOpts(t.arr)}</select><span>${H ? '에서' : ''}</span><select id="t-at" class="t2-s">${hOpts(t.arrT)}</select><span>${H ? '출발' : '도착'}</span></div>
        <div class="t2-row"><span class="t2-k">${H ? '오는 날' : '출발'}</span>${t.diffBack ? `<select id="t-da" class="t2-s">${apOpts(t.dep)}</select>` : `<span class="t2-same">${esc(an(t.arr))}</span>`}<span>${H ? '에' : ''}</span><select id="t-dt" class="t2-s">${hOpts(t.depT)}</select><span>${H ? '도착' : '출발'}</span></div>
        <label class="t2-chk"><input type="checkbox" id="t-diff" ${t.diffBack ? 'checked' : ''}> ${H ? (t.car ? '돌아오는 곳이 달라요' : '돌아오는 역이 달라요') : '돌아오는 공항이 달라요'}</label></div>
      <div class="t2-f"><div class="t2-l">예산<small>${t.people || 1}명 합계</small></div>
        <label class="t2-money"><input id="t-m" type="text" inputmode="numeric" placeholder="예산 (비워 둬도 돼요)" value="${t.money ? (+t.money).toLocaleString() : ''}"><span>원</span></label>
        <div class="t2-chips t2-mq">${[200000, 300000, 500000, 1000000, 2000000].map(v => `<button data-mq="${v}" class="${+t.money === v ? 'on' : ''}">${v / 10000}만</button>`).join('')}</div></div>
      <div class="t2-f"><div class="t2-l">하루 일정</div><div class="t2-chips">${T.paces.map((b, i) => `<button class="${t.pace === i ? 'on' : ''}" data-pace="${i}">${b[0]}</button>`).join('')}</div><p class="t2-note">${paceTxt}</p></div>
      <div class="t2-f"><div class="t2-l">${T.kindTitle}</div><div class="segc kindseg">${['kr', 'ov', 'visit'].map(k => `<button class="${t.kind === k ? 'on' : ''}" data-kind="${k}">${T.kinds[k][0]}</button>`).join('')}</div></div>
      </details>
      <div class="t2-foot"><button class="btn block" id="t-ok">${focus === 'fix' && S.plan && S.plan.days.length === n ? FIX_T[S.lang] || FIX_T.en : T.saveTrip}</button></div>`;
    $('.t2-more', m).ontoggle = e => { more = e.target.open; if (more) seen = true; };
    const re = () => { const y = m.scrollTop; draw(m); m.scrollTop = y; };
    $('#t-s', m).onchange = e => { t.start = e.target.value || t.start; if (t.end < t.start) t.end = t.start; if (addDays(t.start, 13) < t.end) t.end = addDays(t.start, 13); re(); };
    $('#t-e', m).onchange = e => { t.end = e.target.value || t.end; if (t.end < t.start) t.end = t.start; if (addDays(t.start, 13) < t.end) t.end = addDays(t.start, 13); re(); };
    $$('[data-nt]', m).forEach(b => b.onclick = () => { t.end = addDays(t.start, +b.dataset.nt - 1); re(); });   /* K88 */
    $$('.dbox', m).forEach(b => b.onclick = e => { const i = b.querySelector('input'); if (e.target !== i) { try { i.showPicker(); } catch (er) { i.focus(); } } });
    const mIn = $('#t-m', m), mNum = () => +String(mIn.value).replace(/[^0-9]/g, '') || 0, band = () => { const pp = t.money / Math.max(1, t.people || 1); t.budget = !t.money ? t.budget : pp <= 500000 ? 0 : pp <= 1000000 ? 1 : 2; };
    mIn.oninput = () => { const v = mNum(); mIn.value = v ? v.toLocaleString() : ''; t.money = v || null; band(); $$('[data-mq]', m).forEach(b => b.classList.toggle('on', +b.dataset.mq === v)); };
    $$('[data-mq]', m).forEach(b => b.onclick = () => { t.money = +b.dataset.mq; band(); re(); });
    $$('[data-pm]', m).forEach(b => b.onclick = () => { t.people = Math.max(1, Math.min(20, (t.people || 1) + +b.dataset.pm)); band(); re(); });
    const gd = $('[data-gd]', m); if (gd) gd.onclick = () => { closeModal(); ACT.goodDay(); };
    ageWire(m, t, re);   /* K101 */
    $('#t-aa', m).onchange = e => { t.arr = e.target.value; if (!t.diffBack) t.dep = t.arr; }; if ($('#t-da', m)) $('#t-da', m).onchange = e => t.dep = e.target.value;
    $('#t-diff', m).onchange = e => { t.diffBack = e.target.checked; if (!t.diffBack) t.dep = t.arr; re(); };
    $('#t-at', m).onchange = e => t.arrT = +e.target.value; $('#t-dt', m).onchange = e => t.depT = +e.target.value;
    $$('[data-kind]', m).forEach(b => b.onclick = () => { t.kind = b.dataset.kind; setKindTimes(t, t.kind); fix(); re(); });
    $$('[data-car]', m).forEach(b => b.onclick = () => { if (b.dataset.car === '1') t.car = 1; else delete t.car; re(); });   /* K70 */
    $$('[data-pace]', m).forEach(b => b.onclick = () => { t.pace = +b.dataset.pace; re(); });
    $$('[data-close]', m).forEach(b => b.onclick = closeModal);
    $('#t-ok', m).onclick = () => { const kc = S.trip.kind !== t.kind, was = S.trip; delete t.diffBack; delete t.auto; delete t.ageOpen; if ((t.kid || 0) + (t.sen || 0) > (t.people || 1)) { delete t.kid; delete t.sen; } t.pick = focus === 'from' && noDate(was) && t.start === was.start && t.end === was.end ? 0 : 1; if (seen) t.fromOk = 1; S.trip = t; if (kc) { S.ui.scope = t.kind === 'ov' ? 'ov' : 'kr'; if (S.ui.lvl !== 'korea' && isOv(S.ui.r) !== (t.kind === 'ov')) { S.ui.lvl = 'korea'; S.ui.r = null; S.ui.d = null; S.ui.sel = null; } } const re2 = v3Redate(was), fx = window.__v3fixAfter, willFix = fx && S.plan && S.plan.days.length === fx; window.__v3fixAfter = 0; persist(); closeModal(); if (!willFix || /다시/.test(re2)) toast(re2 || T.tripSaved); else if (S.lang !== 'ko') toast(PSW()[0]);   /* 한국어는 마이 여행 위의 '일정을 확정했어요' 하나만 */
      renderAll(true); if (S.ui.tab === 'plan' || isDesk()) renderStage();
      if (willFix) ACT.v3Fix(); };   /* 12-24 K18: '확정하기'에서 온 것이면 이어서 확정(일수가 바뀌면 바뀐 일정을 먼저 보게 둔다) */
  };
  openModal('', m => { draw(m); if (focus === 'money') setTimeout(() => { const i = $('#t-m', m); if (i) { i.scrollIntoView({ block: 'center' }); i.focus(); } }, 350); });
}

/* 첫 안내 창(intro)은 2026-12-07 리디자인에서 시작 화면(v2.js)으로 바뀌어 지웠다 */
/* ---------- actions ---------- */
const ACT = {
  region: v => { if (S.ui.tab !== 'map') go('map'); openRegion(v); },   /* 12-24 테마의 '○○ 지도 보기'와 새 여행의 지역 버튼을 눌러도 화면이 그대로였던 것 */ korea: () => openKorea(), district: v => openDistrict(v), scope: v => openKorea(v),
  place: v => selectPlace(v), unsel: () => clearSel(),
  taxi: v => openTaxi(v),
  gotoDay: v => { S.ui.day = +v; go('plan'); },
  addToPlan: (v, el) => { const p = PBY[v]; const days = S.plan.days.map((d, i) => ({ d, i })).filter(x => x.d.r === p.r);
    openMenu(el, days.map(({ d, i }) => ({ icon: 'cal', label: `${T.day(i + 1)} · ${F.date(d.date)}`, fn: () => { Plan.add(v, i); toast(T.addedDay(i + 1)); renderPanel(); } }))); }
};
