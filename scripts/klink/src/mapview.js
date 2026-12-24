/* =========================================================
   휴대폰 지도 탭: 한 번에 하나만 크게 (2026-12-24 대표 '시안 1번으로 하자')
   - 목록(여행지 정보)이 화면 전체로 먼저 나오고, '지도 보기'·'목록 보기' 단추로 오간다. 장소 안내는 늘 화면 전체
   - 지도에서는 아래에 장소 카드 한 줄. 카드를 넘기면 지도가 따라가고, 핀을 누르면 그 카드로 간다
   - 상태: S.ui.mv = 'list' | 'map', S.ui.mc = 지도에서 고른 곳. PC(980px~)는 전처럼 목록과 지도가 나란히
   ========================================================= */
const MV_T = { ko: ['지도 보기', '목록 보기', '지도', '검색'], en: ['Map', 'List', 'Map', 'Search'], zh: ['看地图', '看列表', '地图', '搜索'], ja: ['地図を見る', 'リストを見る', '地図', '検索'] };
const mvt = () => MV_T[S.lang] || MV_T.en;
const MV_LIST = '<svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01"/></svg>';
S.ui.mv = 'list'; S.ui.mc = null;
const mvMap = () => !isDesk() && S.ui.tab === 'map' && !S.ui.sel && S.ui.mv === 'map';
const mvSel = () => mvMap() && S.ui.mc && PBY[S.ui.mc] && PBY[S.ui.mc].r === S.ui.r ? S.ui.mc : null;
/* 카드에 올릴 곳: 지금 고른 분류·구역의 장소. 핀으로 고른 곳이 있으면 그곳에서 가까운 순서 */
function mvIds() {
  const r = S.ui.r; if (!r || S.ui.lvl === 'korea') return [];
  const near = S.ui.mn && PBY[S.ui.mn] && PBY[S.ui.mn].r === r ? PBY[S.ui.mn] : null;
  const L = PLACES.concat(evPins(r, S.ui.mc)).filter(p => p.r === r && !p.na && (S.ui.lvl !== 'district' || p.dist === S.ui.d) && (S.ui.filter === 'all' || p.c === S.ui.filter) && condOk(p));
  if (near) L.sort((a, b) => (a !== near) - (b !== near) || hav(near, a) - hav(near, b)); else L.sort((a, b) => (a.far ? 1 : 0) - (b.far ? 1 : 0));
  return L.slice(0, 40).map(p => p.id);
}
const mvCard = id => { const p = PBY[id], f = p.ev ? evDates(p) : [p.shop ? pd(id) : p.c === 'food' && S.lang === 'ko' ? foodKind(p) : T.cats[p.c], feeShort(p)].filter(Boolean).join(' · ');
  return `<div class="mv-c ${S.ui.mc === id ? 'on' : ''}" data-id="${id}"><button type="button" class="mv-m" data-mv="${id}">${rowPh(p)}<span class="tx"><b>${esc(pn(id))}</b><small>${esc(f)}</small></span></button>${p.ev && !evCan(p) ? '' : heartBtn(id)}</div>`; };
let MV_KEY = '', mvT = 0, mvHold = 0;
function mvSync() {
  if (!app) return; const on = !isDesk() && S.ui.tab === 'map', m = mvMap(), main = $('.main'); if (!main) return;
  app.classList.toggle('mv-map', m); app.classList.toggle('mv-list', on && !m); app.classList.toggle('sheet-full', on && !m);
  let box = $('#mvbox'); if (!box) { box = document.createElement('div'); box.id = 'mvbox'; main.appendChild(box); mvBind(box); }
  const reg = S.ui.lvl !== 'korea', px = isDesk() ? 0 : reg ? 124 : 24;   // 지도가 화면 맞춤 때 비워 둘 아래쪽
  app.style.setProperty('--sheet-h', px + 'px'); app.style.setProperty('--sheet-px', isDesk() ? 0 : px + 46);
  if (!on || S.ui.sel) { box.hidden = true; return; }
  box.hidden = false; const ids = m ? mvIds() : [], t = mvt(); if (ids.length && S.ui.mc && !ids.includes(S.ui.mc)) S.ui.mc = null;
  const html = `<button type="button" class="mv-pill" data-mvgo="${m ? 'list' : 'map'}">${m ? MV_LIST : ICONS.map}<span class="l">${esc(m ? t[1] : t[0])}</span><span class="s" aria-hidden="true">${esc(t[2])}</span></button>${ids.length ? `<div class="mv-cs">${ids.map(mvCard).join('')}</div>` : ''}`;
  if (box._h === html) return;
  const key = [S.ui.lvl, S.ui.r, S.ui.d, S.ui.filter, (S.ui.cond || []).join(), S.ui.mn].join('|'), o = $('.mv-cs', box), x = o && key === MV_KEY ? o.scrollLeft : 0;
  box._h = html; box.innerHTML = html; MV_KEY = key; const n = $('.mv-cs', box);
  if (n) { mvHold = Date.now() + 350; n.scrollLeft = x; if (!x && S.ui.mc) mvTo(S.ui.mc, true); n.addEventListener('scroll', mvScroll, { passive: true }); }
}
function mvTo(id, now) { const n = $('.mv-cs'), c = n && n.querySelector(`[data-id="${id}"]`); if (!c) return false;
  mvHold = Date.now() + (now ? 350 : 900); n.scrollTo({ left: c.offsetLeft - (n.clientWidth - c.offsetWidth) / 2, behavior: now || matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); return true; }
function mvMark(id) { S.ui.mc = id; $$('.mv-c').forEach(c => c.classList.toggle('on', c.dataset.id === id)); const b = $('#mvbox'); if (b) b._h = ''; Map2D.refresh({ sel: id }); if (id) Map2D.focusOn(PBY[id].lat, PBY[id].lng); }
function mvScroll() { clearTimeout(mvT); mvT = setTimeout(() => { const n = $('.mv-cs'); if (!n || Date.now() < mvHold) return;
  const r = n.getBoundingClientRect(), mid = r.left + r.width / 2, c = $$('.mv-c', n).map(e => { const q = e.getBoundingClientRect(); return [Math.abs(q.left + q.width / 2 - mid), e.dataset.id]; }).sort((a, b) => a[0] - b[0])[0];
  if (c && c[1] !== S.ui.mc) { mvMark(c[1]); track('klink_map_swipe', {}); } }, 140); }
/* 지도에서 핀을 누름 */
function mvPick(id) {
  if (!mvMap()) { selectPlace(id); return; }
  if ($(`.mv-c[data-id="${id}"]`)) { mvMark(id); mvTo(id); return; }
  S.ui.mn = id; S.ui.mc = id; mvSync(); mvMark(id); mvTo(id, true);
}
function mvBind(box) {
  box.addEventListener('click', e => {
    const g = e.target.closest('[data-mvgo]'), c = e.target.closest('[data-mv]');
    if (g) { ACT[g.dataset.mvgo === 'map' ? 'mvMap' : 'mvList'](); return; }
    if (c) { S.ui.mc = c.dataset.mv; selectPlace(c.dataset.mv); } });
}
ACT.mvMap = () => { const s = S.ui.sel; if (s && !PBY[s].na) { S.ui.mc = s; S.ui.mn = s; } S.ui.sel = null; S.ui.mv = 'map'; track('klink_view', { view: 'map' }); renderPanel(); mvSync();
  if (S.ui.lvl === 'korea') return; Map2D.refresh({ sel: mvSel() }); const c = mvSel(); if (c) Map2D.focusOn(PBY[c].lat, PBY[c].lng); };
ACT.mvList = () => { S.ui.mv = 'list'; track('klink_view', { view: 'list' }); renderPanel(); mvSync(); };
/* 목록·장소 안내의 돋보기: 지도 위 검색창으로 (최근 본 곳·인기 지역이 바로 보인다) */
ACT.mvFind = () => { S.ui.sel = null; S.ui.mv = 'map'; renderPanel(); mvSync(); const q = $('#q'); if (q) { q.focus(); showSearch(q.value); } };
/* 위 경로 줄 오른쪽: 돋보기, 장소 안내에서는 '지도' */
{ const _cb = crumbBar; crumbBar = function () { const h = _cb.apply(this, arguments); if (!h || isDesk()) return h; const t = mvt(), s = S.ui.sel && PBY[S.ui.sel];
    return h.replace(/<\/nav>$/, `${s ? (s.na ? '' : `<button type="button" class="mv-b" data-act="mvMap">${ICONS.map}<span>${esc(t[2])}</span></button>`) : `<button type="button" class="mv-b i" data-act="mvFind" aria-label="${esc(t[3])}">${ICONS.search}</button>`}</nav>`); }; }
{ const _bp = bindPanel; bindPanel = function () { const o = _bp.apply(this, arguments); mvSync(); return o; };
  const _cs = clearSel; clearSel = function () { const o = _cs.apply(this, arguments); if (mvSel()) { Map2D.refresh({ sel: mvSel() }); mvTo(mvSel(), true); } return o; };
  const _or = openRegion; openRegion = function (r) { S.ui.mc = null; S.ui.mn = null; return _or.apply(this, arguments); };
  const _ok = openKorea; openKorea = function () { S.ui.mc = null; S.ui.mn = null; return _ok.apply(this, arguments); };
  const _od = openDistrict; openDistrict = function () { S.ui.mc = null; S.ui.mn = null; return _od.apply(this, arguments); };
  const _go = go; go = function (tab) { if (tab !== 'map') S.ui.mv = 'list'; const o = _go.apply(this, arguments); mvSync(); return o; }; }
