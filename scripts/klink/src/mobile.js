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

/* ---------- M2 여행 중: '다음 장소' 카드를 아래에 고정 (일정 탭) ---------- */
const NEXT_T = { ko: { next: '다음', nav: '길찾기', done: '오늘 일정을 다 돌았어요' }, en: { next: 'Next', nav: 'Go', done: "You've finished today's plan" }, zh: { next: '下一站', nav: '导航', done: '今天的行程已完成' }, ja: { next: '次', nav: '道案内', done: '今日の日程はすべて回りました' } };
function nextStop() {
  const tt = typeof tripToday === 'function' ? tripToday() : null; if (!tt || tt.during == null) return null;
  const sc = scheduleDay(S.plan, tt.during), now = new Date(), h = now.getHours() + now.getMinutes() / 60;
  const rows = sc.rows.filter(o => o.e && o.e.id && PBY[o.e.id] && ['place', 'meal'].includes(o.e.k));
  const nx = rows.find(o => (o.end || o.start) > h); return { day: tt.during, o: nx || null };
}
function navUrl(p) { const nm = (p.n && (p.n.ko || p.n.en)) || '', ll = `${p.lat},${p.lng}`; return isOv(p.r) ? `https://www.google.com/maps/dir/?api=1&destination=${ll}` : `https://map.kakao.com/link/to/${encodeURIComponent(nm)},${ll}`; }
{
  const _pp = panelPlan;
  panelPlan = function () { const h = _pp.apply(this, arguments); let ns; try { ns = nextStop(); } catch (e) { ns = null; } if (!ns) return h;
    const t = NEXT_T[S.lang] || NEXT_T.en;
    let card;
    if (!ns.o) card = `<div class="k-next done">${ICONS.check}<span>${esc(t.done)}</span></div>`;
    else { const p = PBY[ns.o.e.id], leg = ns.o.leg;
      card = `<div class="k-next"><button class="tx" data-act="openPlace" data-v="${p.id}"><small>${esc(t.next)} · ${esc(slotOf(ns.o))}${leg && leg.min ? ` · ${esc(modeLabel(leg))} ${F.dur(leg.min)}` : ''}</small><b>${esc(pn(p.id))}</b></button>
        <a class="btn sm" href="${esc(navUrl(p))}" target="_blank" rel="noopener" onclick="track('klink_nav',{app:'next'})">${ICONS.pin}${esc(t.nav)}</a></div>`; }
    return h.replace(/<div class="stickycta">[\s\S]*?<\/div>\s*$/, `<div class="stickycta k-nextwrap">${card}</div>`); };
}

/* ---------- M3 지도 '내 주변': 현재 위치에서 가까운 저장한 곳(없으면 전체) — 위치는 기기 안에서만 씀 ---------- */
const LOC_T = { ko: { btn: '내 주변', t: '내 주변', sub: '현재 위치는 이 기기에서 거리 계산에만 쓰고 저장·전송하지 않아요.', saved: '저장한 곳', all: '가까운 여행지', far: '근처(50km 안)에 K링크 여행지가 없어요.', deny: '위치 권한이 꺼져 있어요. 브라우저 설정에서 위치를 허용해 주세요.', fail: '위치를 찾지 못했어요. 잠시 뒤 다시 눌러 주세요.', busy: '위치 찾는 중…', open: '지역 지도 열기' },
  en: { btn: 'Near me', t: 'Near me', sub: 'Your location is only used on this device to measure distance. It is not saved or sent.', saved: 'Saved places', all: 'Nearby places', far: 'No K-Link places within 50 km.', deny: 'Location is blocked. Allow it in your browser settings.', fail: "Couldn't get your location. Try again shortly.", busy: 'Finding your location…', open: 'Open area map' },
  zh: { btn: '附近', t: '我的附近', sub: '位置只在本设备上用于计算距离，不会保存或发送。', saved: '我的收藏', all: '附近地点', far: '50公里内没有 K-Link 地点。', deny: '定位权限已关闭，请在浏览器设置中允许。', fail: '无法获取位置，请稍后再试。', busy: '正在定位…', open: '打开地区地图' },
  ja: { btn: '近く', t: '現在地の近く', sub: '現在地はこの端末で距離を測るためだけに使い、保存・送信しません。', saved: '保存した場所', all: '近くのスポット', far: '50km以内にK-Linkのスポットがありません。', deny: '位置情報がオフです。ブラウザの設定で許可してください。', fail: '位置を取得できませんでした。少し後でもう一度お試しください。', busy: '位置を確認中…', open: 'エリア地図を開く' } };
const LT = () => LOC_T[S.lang] || LOC_T.en;
function nearMe() {
  const t = LT(); if (!navigator.geolocation) { toast(t.fail); return; } toast(t.busy);
  navigator.geolocation.getCurrentPosition(pos => {
    $$('.toast').forEach(x => x.remove()); const me = { lat: pos.coords.latitude, lng: pos.coords.longitude }; track('klink_nearme', {});
    const dist = p => hav(me, p), km = d => d < 1 ? Math.round(d * 1000) + 'm' : (d < 10 ? d.toFixed(1) : Math.round(d)) + 'km';
    const sv = S.saved.map(id => PBY[id]).filter(Boolean).map(p => [dist(p), p]).filter(x => x[0] < 50).sort((a, b) => a[0] - b[0]).slice(0, 8);
    const al = PLACES.map(p => [dist(p), p]).filter(x => x[0] < 50 && !S.saved.includes(x[1].id)).sort((a, b) => a[0] - b[0]).slice(0, 8);
    const row = ([d, p]) => `<div class="k-nrow"><button class="tx" data-near="${p.id}">${cicon(p.c, 'sm')}<span><b>${esc(pn(p.id))}</b><small>${esc(rn(p.r))} · ${esc(T.cats[p.c] || '')}</small></span></button><span class="km">${km(d)}</span><a class="iconbtn sm" href="${esc(navUrl(p))}" target="_blank" rel="noopener" aria-label="nav">${ICONS.pin}</a></div>`;
    const r0 = (sv[0] || al[0] || [])[1];
    openModal(`<h3>${esc(t.t)}</h3><p class="lead" style="margin-bottom:10px">${esc(t.sub)}</p>
      ${!sv.length && !al.length ? `<div class="empty">${esc(t.far)}</div>` : ''}
      ${sv.length ? `<h4 class="k-nh">${esc(t.saved)}</h4><div class="k-nl">${sv.map(row).join('')}</div>` : ''}
      ${al.length ? `<h4 class="k-nh">${esc(t.all)}</h4><div class="k-nl">${al.map(row).join('')}</div>` : ''}
      <div class="row" style="gap:8px;margin-top:14px"><button class="btn ghost grow" data-close>${esc(T.close)}</button>${r0 ? `<button class="btn grow" id="nm-open">${ICONS.map}${esc(t.open)}</button>` : ''}</div>`, m => {
      $$('[data-near]', m).forEach(b => b.onclick = () => { closeModal(); go('map'); ACT.openPlace(b.dataset.near); });
      const o = $('#nm-open', m); if (o) o.onclick = () => { closeModal(); go('map'); openRegion(r0.r); };
    });
  }, err => { toast(err && err.code === 1 ? t.deny : t.fail); }, { enableHighAccuracy: false, timeout: 10000, maximumAge: 120000 });
}
{
  const _bo = bindOverlay;
  bindOverlay = function () { const r = _bo.apply(this, arguments);
    try { const c = document.querySelector('#ovl .ov-ctrl'); if (c && !c.querySelector('.k-locbtn')) { const b = document.createElement('button'); b.className = 'iconbtn k-locbtn'; b.setAttribute('aria-label', LT().btn); b.title = LT().btn;
      b.innerHTML = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/></svg>';
      b.onclick = e => { e.stopPropagation(); nearMe(); }; c.insertBefore(b, c.firstChild); } } catch (e) {}
    return r; };
}
