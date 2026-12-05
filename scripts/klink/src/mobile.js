'use strict';
/* ---------- 2026-12-05 휴대폰 개선 (대표 승인 "다 해") ----------
   M1 일정 좌우 밀기 · M7 앱바 접기 · M8 누름 효과 · M10 장소 상세 아래 고정 버튼  (M4 공유창은 share.js) */
const isPhone = () => !isDesk();
const MOB_T = { ko: { save: '저장', saved: '저장됨', nav: '길찾기' }, en: { save: 'Save', saved: 'Saved', nav: 'Directions' }, zh: { save: '收藏', saved: '已收藏', nav: '导航' }, ja: { save: '保存', saved: '保存済み', nav: '道案内' } };
const MT = () => MOB_T[S.lang] || MOB_T.en;

/* M1 일정 탭: 좌우로 밀면 앞뒤 날짜 */
{
  let sx = null, sy = 0, st = 0;
  document.addEventListener('touchstart', e => { sx = null; if (S.ui.tab !== 'plan' || !S.plan || !isPhone()) return; const t = e.target; if (!t.closest || !t.closest('#pin')) return;
    if (t.closest('#rbox, .days, .k-dragmode, input, select, textarea, .k-trs')) return; sx = e.touches[0].clientX; sy = e.touches[0].clientY; st = Date.now(); }, { passive: true });
  document.addEventListener('touchend', e => { if (sx == null) return; const t = e.changedTouches[0], dx = t.clientX - sx, dy = t.clientY - sy; sx = null;
    if (Math.abs(dx) < 70 || Math.abs(dx) < Math.abs(dy) * 1.8 || Date.now() - st > 700 || document.querySelector('.k-dragging')) return;
    const n = S.plan.days.length, cur = clamp(S.ui.day, 0, n - 1), to = cur + (dx < 0 ? 1 : -1); if (to < 0 || to >= n) return;
    ACT.day(to); const tl = pin.querySelector('.tl'); if (tl) { tl.classList.add(dx < 0 ? 'k-in-r' : 'k-in-l'); }
    const ch = pin.querySelector('.days .dchip.on'); if (ch && ch.scrollIntoView) ch.scrollIntoView({ inline: 'center', block: 'nearest', behavior: 'smooth' });
    track('klink_swipe_day', {}); }, { passive: true });
}

/* M7 아래로 스크롤하면 위쪽 앱바 접기, 위로 올리면 다시 */
{
  let lastY = 0, acc = 0;
  const onScroll = e => { if (!isPhone() || S.ui.tab === 'map') { app.classList.remove('k-hidebar'); return; }
    const el = e.target === document ? document.scrollingElement : e.target; if (!el || el.scrollTop == null) return;
    const y = el.scrollTop, d = y - lastY; lastY = y; acc = (Math.sign(d) === Math.sign(acc)) ? acc + d : d;
    if (y < 40) app.classList.remove('k-hidebar'); else if (acc > 24) app.classList.add('k-hidebar'); else if (acc < -24) app.classList.remove('k-hidebar'); };
  document.addEventListener('scroll', onScroll, true);
  const _go = go; go = function () { if (typeof app !== 'undefined' && app) app.classList.remove('k-hidebar'); lastY = 0; return _go.apply(this, arguments); };
}

/* M8 저장·체크 누를 때 짧은 진동 + 튀는 효과, 저장 탭 숫자 움직임 */
{
  const buzz = () => { try { if (navigator.vibrate) navigator.vibrate(10); } catch (e) {} };
  document.addEventListener('click', e => {
    const sv = e.target.closest('[data-save]'), ck = e.target.closest('[data-act="chk"]');
    if (sv) { const id = sv.dataset.save; buzz(); setTimeout(() => { $$(`[data-save="${id}"]`).forEach(b => { b.classList.remove('k-pop'); void b.offsetWidth; b.classList.add('k-pop'); });
      $$('[data-tab="saved"] .badge').forEach(b => { b.classList.remove('k-bump'); void b.offsetWidth; b.classList.add('k-bump'); }); }, 0); }
    if (ck) { buzz(); const k = ck.dataset.v; setTimeout(() => { const b = document.querySelector(`[data-act="chk"][data-v="${k}"] i`); if (b) b.classList.add('k-pop'); }, 0); }
  }, true);
}

/* M10 장소 상세: 저장·길찾기를 화면 아래(엄지 닿는 곳)에 고정 */
{
  const _pd = placeDetail2;
  placeDetail2 = function (id) {
    const h = _pd.apply(this, arguments), p = PBY[id]; if (!p) return h;
    const t = MT(), on = isSaved(id), nm = (p.n && (p.n.ko || p.n.en)) || '', ll = `${p.lat},${p.lng}`;
    const u = isOv(p.r) ? `https://www.google.com/maps/dir/?api=1&destination=${ll}` : `https://map.kakao.com/link/to/${encodeURIComponent(nm)},${ll}`;
    const dock = `<div class="p2-dock"><button class="btn ${on ? 'ghost on' : ''} k-save" data-save="${id}" aria-pressed="${on}">${on ? ICONS.heartF : ICONS.heart}<span>${esc(on ? t.saved : t.save)}</span></button>
      <a class="btn" href="${esc(u)}" target="_blank" rel="noopener" onclick="track('klink_nav',{app:'${isOv(p.r) ? 'google' : 'kakao'}',from:'dock'})">${ICONS.pin}<span>${esc(t.nav)}</span></a></div>`;
    return h.replace('<div class="p2">', '<div class="p2 k-hasdock">').replace(/<\/div>\s*$/, dock + '</div>');
  };
}
