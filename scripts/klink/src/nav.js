'use strict';
/* ---------- 2026-12-05 '이전' 개선 (대표 승인) ----------
   B2+B3 패널 맨 위 고정 경로: [전국] › [부산] › [해운대구] › 장소 — 누르면 그 단계로 바로
   B1 휴대폰 뒤로가기 = 한 단계 위로 (열린 창 → 다른 탭이면 지도 → 장소 → 동네 → 지역 → 전국 → K링크 밖)
   B4 맨 위 '‹ 어라운드툴'은 화살표 없는 로고로 (뒤로가기와 헷갈리지 않게) */
const NAV2_T = { ko: { kr: '전국', ov: '해외' }, en: { kr: 'Korea', ov: 'Overseas' }, zh: { kr: '全国', ov: '海外' }, ja: { kr: '韓国全体', ov: '海外' } };
function crumbBar() {
  if (S.ui.tab !== 'map' || (S.ui.lvl === 'korea' && !S.ui.sel)) return '';
  const t = NAV2_T[S.lang] || NAV2_T.en, p = S.ui.sel ? PBY[S.ui.sel] : null, r = S.ui.r || (p && p.r);
  if (!r) return '';
  const ov = isOv(r), d = S.ui.lvl === 'district' ? S.ui.d : (p && p.dist && DISTRICTS[p.dist] && DISTRICTS[p.dist].r === r ? p.dist : null);
  const parts = [`<button data-act="korea">${esc(ov ? t.ov : t.kr)}</button>`];
  const here = (label) => `<span class="cur" aria-current="page">${esc(label)}</span>`;
  if (!p && S.ui.lvl === 'region') parts.push(here(rn(r)));
  else parts.push(`<button data-act="region" data-v="${r}">${esc(rn(r))}</button>`);
  if (d) { if (!p && S.ui.lvl === 'district') parts.push(here(dn(d))); else parts.push(`<button data-act="district" data-v="${d}">${esc(dn(d))}</button>`); }
  if (p) parts.push(here(pn(p.id)));
  const up = p ? 'unsel' : S.ui.lvl === 'district' ? 'region' : 'korea';
  return `<nav class="k-crumb" aria-label="path"><button class="k-crumb-up" data-act="${up}" ${up === 'region' ? `data-v="${r}"` : ''} aria-label="${esc(T.back || 'back')}">${ICONS.left}</button><div class="k-crumb-p">${parts.join('<i>›</i>')}</div></nav>`;
}
backBtn = function () { return crumbBar(); };
{
  const _pd = placeDetail2;   // 장소 안의 경로 줄은 위 고정 경로와 겹치므로 뺀다
  placeDetail2 = function () { return _pd.apply(this, arguments).replace(/<div class="p2-path">[\s\S]*?<\/div>/, ''); };
}
/* 경로가 길면 현재 위치가 보이도록 오른쪽 끝으로 */
function crumbScroll() { const c = document.querySelector('.k-crumb-p'); if (c) c.scrollLeft = c.scrollWidth; }

/* ---------- B1 휴대폰 뒤로가기 ---------- */
const NAVB = {
  root: () => !document.querySelector('.scrim') && S.ui.tab === 'map' && S.ui.lvl === 'korea' && !S.ui.sel,
  up() {
    if (document.querySelector('.scrim')) { closeModal(); return; }
    if (S.ui.tab !== 'map') { go('map'); return; }
    if (S.ui.sel) { clearSel(); return; }
    if (S.ui.lvl === 'district') { openRegion(S.ui.r); return; }
    if (S.ui.lvl === 'region') { openKorea(); return; }
  },
  trap: false, leaving: false,
  sync() { if (NAVB.leaving) return; try {
    if (!NAVB.root() && !(history.state && history.state.kl)) { history.pushState({ kl: 1 }, '', location.href); }
  } catch (e) {} }
};
window.addEventListener('popstate', () => {
  if (NAVB.leaving) return;
  if (NAVB.root()) { NAVB.leaving = true; history.back(); setTimeout(() => { NAVB.leaving = false; }, 800); return; }   // 전국 화면에서 뒤로 → K링크 밖으로
  NAVB.up(); track('klink_back', {});
  setTimeout(NAVB.sync, 0);
});
{
  const _rp = renderPanel;
  renderPanel = function () { const r = _rp.apply(this, arguments); crumbScroll(); setTimeout(NAVB.sync, 0); return r; };
  const _om = openModal;
  openModal = function () { const r = _om.apply(this, arguments); setTimeout(NAVB.sync, 0); return r; };
}

/* ---------- B4 맨 위 링크: 화살표 대신 로고 ---------- */
{
  const fix = () => { const a = document.querySelector('.appbar .brand.at-home'); if (!a || a.dataset.logo) return; a.dataset.logo = 1;
    const sv = a.querySelector('svg'); if (sv) sv.outerHTML = '<img class="k-atlogo" src="/favicon.svg" alt="" width="22" height="22">'; };
  const _rc = renderChrome; renderChrome = function () { const r = _rc.apply(this, arguments); try { fix(); } catch (e) {} return r; };
}
