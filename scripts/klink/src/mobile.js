'use strict';
/* ---------- 2026-12-05 휴대폰 개선 (대표 승인 "다 해") ----------
   M1 일정 좌우 밀기 · M7 앱바 접기 · M8 누름 효과 · M10 장소 상세 아래 고정 버튼  (M4 공유창은 share.js) */
const isPhone = () => !isDesk();
const MOB_T = { ko: { save: '일정에 담기', saved: '담았어요', nav: '길찾기' }, en: { save: 'Add to trip', saved: 'Added', nav: 'Directions' }, zh: { save: '加入行程', saved: '已加入', nav: '导航' }, ja: { save: '旅程に追加', saved: '追加済み', nav: '道案内' } };   // 2026-12-19 대표: 장소 화면 주 버튼은 '일정에 담기', 길찾기는 보조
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
    /* 12-24 K25: 담은 뒤에는 길찾기 자리에 '담음', 큰 버튼은 다음 할 일(일정 만들기·보기). 길찾기는 위 '지도 앱으로 길찾기'에 그대로 있다 */
    const fresh = S.plan && S.plan.sig === planSig(), nx = { ko: ['담음', `담은 곳 ${S.saved.length}`, '일정 만들기', '일정 보기'], en: ['Saved', `${S.saved.length} saved`, 'Make plan', 'See plan'], zh: ['已选', `已选 ${S.saved.length} 处`, '生成行程', '查看行程'], ja: ['追加済み', `${S.saved.length}か所`, '日程を作る', '日程を見る'] }[S.lang] || ['Saved', `${S.saved.length} saved`, 'Make plan', 'See plan'];
    if (on) return h.replace('<div class="p2">', '<div class="p2 k-hasdock">').replace(/<\/div>\s*$/, `<div class="p2-dock k-dock2 k-dock3"><button class="btn ghost on k-save k-in" data-save="${id}" aria-pressed="true">${ICONS.check || ICONS.heartF}<span>${esc(nx[0])}</span></button><button class="btn k-add" data-act="${fresh ? 'toPlanTab' : 'genPlan'}"><span>${esc(nx[1])} · ${esc(fresh ? nx[3] : nx[2])}</span></button></div></div>`);
    const dock = `<div class="p2-dock k-dock2"><a class="btn ghost k-nav" href="${esc(u)}" target="_blank" rel="noopener" onclick="track('klink_nav',{app:'${isOv(p.r) ? 'google' : 'kakao'}',from:'dock'})">${ICONS.pin}<span>${esc(t.nav)}</span></a>
      <button class="btn ${on ? 'ghost on' : ''} k-save k-add" data-save="${id}" aria-pressed="${on}">${on ? ICONS.check || ICONS.heartF : ICONS.plus}<span>${esc(on ? t.saved : t.save)}</span></button></div>`;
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
function navUrl(p) { if (p.noloc) return isOv(p.r) ? 'https://www.google.com/maps/search/' + encodeURIComponent(rn(p.r) + ' ' + p.n.ko) : 'https://map.naver.com/p/search/' + encodeURIComponent(rn(p.r) + ' ' + p.n.ko); const nm = (p.n && (p.n.ko || p.n.en)) || '', ll = `${p.lat},${p.lng}`; return isOv(p.r) ? `https://www.google.com/maps/dir/?api=1&destination=${ll}` : `https://map.kakao.com/link/to/${encodeURIComponent(nm)},${ll}`; }
/* 2026-12-12 대표: 일정 탭 아래 '다음 장소·길찾기' 카드는 불필요 → 끔 (장소 상세의 길찾기는 유지) */
if (false) {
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
    const al = PLACES.map(p => [dist(p), p]).filter(x => x[0] < 50 && !x[1].na && !S.saved.includes(x[1].id)).sort((a, b) => a[0] - b[0]).slice(0, 8);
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

/* ---------- M5 저장 목록: 왼쪽으로 밀면 저장 해제(되돌리기 가능), 오른쪽으로 밀면 일정에 넣기 ---------- */
const SW_T = { ko: { del: '저장 해제', add: '일정에 넣기', undo: '되돌리기', removed: '저장에서 뺐어요', added: n => `${n}일차에 넣었어요`, hint: '밀어서 정리: ← 저장 해제 · → 일정에 넣기', inPlan: '이미 일정에 있어요' },
  en: { del: 'Remove', add: 'Add to plan', undo: 'Undo', removed: 'Removed from saved', added: n => `Added to day ${n}`, hint: 'Swipe: ← remove · → add to plan', inPlan: 'Already in the plan' },
  zh: { del: '取消收藏', add: '加入行程', undo: '撤销', removed: '已取消收藏', added: n => `已加入第 ${n} 天`, hint: '滑动整理：← 取消收藏 · → 加入行程', inPlan: '已在行程中' },
  ja: { del: '保存解除', add: '日程に追加', undo: '元に戻す', removed: '保存から外しました', added: n => `${n}日目に追加しました`, hint: 'スワイプで整理：← 保存解除 · → 日程に追加', inPlan: 'すでに日程にあります' } };
const SWT = () => SW_T[S.lang] || SW_T.en;
/* 12-24 K23: 장소를 빼거나 담기를 풀었을 때 5초 동안 '되돌리기' */
function undoSnap() { const keys = ['saved', 'order', 'plan', 'course', 'exp', 'expDel'], z = JSON.stringify(keys.map(k => S[k] === undefined ? null : S[k])); return () => { JSON.parse(z).forEach((v, i) => { S[keys[i]] = v == null && ['plan', 'course'].includes(keys[i]) ? null : v == null ? undefined : v; }); persist(); renderAll(); if (isDesk()) renderStage(); }; }
function undoBar(msg, fn) { $$('.k-undo').forEach(x => x.remove()); const d = document.createElement('div'); d.className = 'k-undo'; d.setAttribute('role', 'status');
  d.innerHTML = `<span>${esc(msg)}</span>${fn ? `<button>${esc(SWT().undo)}</button>` : ''}`; document.body.appendChild(d);
  if (fn) d.querySelector('button').onclick = () => { d.remove(); fn(); }; setTimeout(() => d.remove(), 4500); }
{
  let s = null;
  document.addEventListener('touchstart', e => { s = null; if (S.ui.tab !== 'saved' || !isPhone()) return; const row = e.target.closest && e.target.closest('#pin .list .prow'); if (!row || e.target.closest('.heart')) return;
    const b = row.querySelector('[data-act="place"]'); if (!b) return; s = { row, id: b.dataset.v, x: e.touches[0].clientX, y: e.touches[0].clientY, on: false, w: row.offsetWidth }; }, { passive: true });
  document.addEventListener('touchmove', e => { if (!s) return; const dx = e.touches[0].clientX - s.x, dy = e.touches[0].clientY - s.y;
    if (!s.on) { if (Math.abs(dy) > 10 && Math.abs(dy) > Math.abs(dx)) { s = null; return; } if (Math.abs(dx) < 12) return; s.on = true; s.row.classList.add('k-sw'); }
    if (e.cancelable) e.preventDefault(); s.dx = dx; s.row.style.transform = `translateX(${dx}px)`; s.row.dataset.dir = dx < 0 ? 'l' : 'r';
    s.row.classList.toggle('k-sw-go', Math.abs(dx) > s.w * .35); }, { passive: false });
  document.addEventListener('touchend', () => { if (!s || !s.on) { s = null; return; } const { row, id, dx, w } = s; s = null; row.style.transition = 'transform .2s'; 
    const go_ = Math.abs(dx || 0) > w * .35;
    if (!go_) { row.style.transform = ''; setTimeout(() => { row.classList.remove('k-sw', 'k-sw-go'); row.style.transition = ''; }, 200); return; }
    const sup = ev => { ev.stopPropagation(); ev.preventDefault(); }; row.addEventListener('click', sup, { capture: true, once: true }); setTimeout(() => row.removeEventListener('click', sup, true), 400);
    const t = SWT();
    if (dx < 0) { row.style.transform = `translateX(${-w}px)`; setTimeout(() => { const prevSaved = S.saved.slice(), prevOrder = S.order.slice(); toggleSave(id); afterSaveChange(id); try { if (navigator.vibrate) navigator.vibrate(10); } catch (e) {}
        undoBar(t.removed, () => { S.saved = prevSaved; S.order = prevOrder; persist(); renderAll(true); }); }, 180); }
    else { row.style.transform = ''; setTimeout(() => { row.classList.remove('k-sw', 'k-sw-go'); row.style.transition = ''; }, 200);
      if (!S.plan) { ACT.genPlan && ACT.genPlan(); return; }
      if (S.plan.days.some(d => d.stops.some(x => x.id === id))) { undoBar(t.inPlan); return; }
      const p = PBY[id], k = S.plan.days.findIndex(d => d.r === p.r); if (k < 0) { ACT.genPlan && ACT.genPlan(); return; }
      Plan.add(id, k); undoBar(t.added(k + 1)); renderPanel(); } });
  const _ps = panelSaved;
  panelSaved = function () { const h = _ps.apply(this, arguments); if (!S.saved.length || !isPhone()) return h;
    return h.replace(/(<div class="sec"><h3>[^<]*<\/h3>)/, `<p class="k-swhint">${esc(SWT().hint)}</p>$1`); };
}

/* ---------- M6 검색: 비어 있을 때 최근 본 장소와 인기 지역 ---------- */
const SR_T = { ko: { rec: '최근 본 장소', pop: '인기 지역', clr: '지우기' }, en: { rec: 'Recently viewed', pop: 'Popular areas', clr: 'Clear' }, zh: { rec: '最近浏览', pop: '热门地区', clr: '清除' }, ja: { rec: '最近見た場所', pop: '人気エリア', clr: '消去' } };
{
  const _ss = showSearch;
  showSearch = function (v) { const r = _ss.apply(this, arguments); const box = $('#sres'), q = $('#q');
    if (box && !String(v || '').trim() && q && document.activeElement === q) {
      const t = SR_T[S.lang] || SR_T.en, rec = (S.recent || []).filter(id => PBY[id]).slice(0, 5);
      const pops = (S.ui.scope === 'ov' ? ['tokyo', 'osaka', 'fukuoka', 'danang', 'bangkok', 'taipei'] : ['seoul', 'busan', 'jeju', 'gyeongju', 'gangneung', 'yeosu']).filter(x => REGIONS[x]);
      box.hidden = false;
      box.innerHTML = `${rec.length ? `<div class="k-srh"><b>${esc(t.rec)}</b><button data-rclr>${esc(t.clr)}</button></div>${rec.map(id => `<button class="prow" data-hit="${id}">${cicon(PBY[id].c, 'sm')}<span class="tx"><span class="nm">${esc(pn(id))}</span><span class="ds">${esc(rn(PBY[id].r))}</span></span></button>`).join('')}` : ''}
        <div class="k-srh"><b>${esc(t.pop)}</b></div><div class="k-srchips">${pops.map(x => `<button class="chip" data-reg="${x}">${esc(rn(x))}</button>`).join('')}</div>`;
      $$('[data-hit]', box).forEach(b => b.onmousedown = b.onclick = e => { e.preventDefault(); box.hidden = true; q.blur(); selectPlace(b.dataset.hit); });
      $$('[data-reg]', box).forEach(b => b.onmousedown = b.onclick = e => { e.preventDefault(); box.hidden = true; q.blur(); openRegion(b.dataset.reg); });
      const c = box.querySelector('[data-rclr]'); if (c) c.onmousedown = c.onclick = e => { e.preventDefault(); S.recent = []; persist(); showSearch(''); };
    }
    return r; };
  const _sp = selectPlace;
  selectPlace = function (id) { try { if (PBY[id]) { S.recent = [id].concat((S.recent || []).filter(x => x !== id)).slice(0, 8); } } catch (e) {} return _sp.apply(this, arguments); };
  document.addEventListener('pointerdown', e => { const box = $('#sres'); if (box && !box.hidden && !e.target.closest('.ov-top') && !($('#q') || {}).value) box.hidden = true; });
}

/* ---------- M9 일정 타임라인: 시간대 색 + 휴대폰 글자 조금 크게 ---------- */
{
  const _ap = afterPlanRender;
  afterPlanRender = function () { const r = _ap.apply(this, arguments);
    try { const M = { [T.slotAm]: 's-am', [T.lunch]: 's-lunch', [T.slotPm]: 's-pm', [T.dinner]: 's-din', [T.slotEve]: 's-eve' };
      $$('.tl .ent .tm', pin).forEach(x => { const c = M[x.textContent.trim()]; if (c) x.classList.add('k-slot', c); }); } catch (e) {}
    return r; };
}

/* ---------- M11 글자 크게 보기(준비 탭 맨 아래 켜기/끄기) + 작은 버튼 누르는 영역 넓히기 ---------- */
const BIG_T = { ko: ['글자 크게 보기', '일정·장소 안내 글자를 조금 키워요'], en: ['Larger text', 'Makes plan and place text a bit bigger'], zh: ['放大字体', '稍微放大行程和地点文字'], ja: ['文字を大きく', '日程・スポット案内の文字を少し大きくします'] };
const applyBig = () => { try { document.documentElement.classList.toggle('k-big', !!S.big); } catch (e) {} };
applyBig();
ACT.bigText = () => { S.big = !S.big; persist(); applyBig(); renderPanel(); track('klink_bigtext', { on: S.big ? 1 : 0 }); };
{
  const _pp = panelPrep;
  panelPrep = function () { const h = _pp.apply(this, arguments), t = BIG_T[S.lang] || BIG_T.en;
    return h + `<button class="k-bigrow" data-act="bigText" role="switch" aria-checked="${!!S.big}"><span class="tx"><b>${esc(t[0])}</b></span><span class="k-sw2 ${S.big ? 'on' : ''}"><i></i></span></button>`; };
}

/* ---------- M12 첫 안내: 국내 여행은 날짜 창을 건너뛰고 바로 지도로 (날짜는 위 달력 버튼에서) ---------- */
const INTRO_T = { ko: d => `${d} 일정으로 시작했어요. 날짜는 위 달력 버튼에서 바꿀 수 있어요`, en: d => `Started with ${d}. Change dates with the calendar button above`, zh: d => `已按 ${d} 开始，可用上方日历按钮更改日期`, ja: d => `${d}の日程で始めました。日付は上のカレンダーボタンで変更できます` };
let K_INTRO = false;
document.addEventListener('click', e => { if (e.target.closest && e.target.closest('.intro [data-k="kr"]')) K_INTRO = true; }, true);
{
  const _ot = openTrip;
  openTrip = function () { if (K_INTRO) { K_INTRO = false; const f = INTRO_T[S.lang] || INTRO_T.en; setTimeout(() => toast(f(`${F.date(S.trip.start)} – ${F.date(S.trip.end)}`)), 300); return; }
    return _ot.apply(this, arguments); };
}
/* 2026-12-14 '여행 준비 보기' 바: 내리는 동안 숨기고, 올리거나 끝에 닿으면 다시 보이기 (지도·카드를 가리지 않게) */
{ let ly = 0; document.addEventListener('scroll', e => { const el = e.target; if (!el || el.id !== 'pin') return; const c = el.querySelector('.stickycta'); if (!c) return;
  const y = el.scrollTop, end = y + el.clientHeight >= el.scrollHeight - 40; c.classList.toggle('k-hide', y > ly + 4 && !end && y > 120); if (y < ly - 4 || end) c.classList.remove('k-hide'); ly = y; }, true); }
