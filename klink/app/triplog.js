'use strict';
/* ================================================================
   2026-12-23 대표: '나만의 여행' (시안대로 적용) — 확정한 여행 중 '도착했어요' 버튼, 다녀온 뒤 기록 화면
   이 파일은 '보여 줄 때가 됐는지'만 정한다. 화면은 klink/trip.js(원본 src/trip.js)에 있고, 필요한 사람만 그때 받는다(첫 화면이 무거워지지 않게).
   노출 단계 — 검색·속도에 부담 없게 차례대로 연다. 단계를 바꿀 때는 README '나만의 여행'도 같이 고친다.
     0단계 12-23 : 대표(관리자) 계정, 체험 주소 /klink/#trip-demo (저장 안 함)
     1단계 12-30 : 로그인한 회원. 개인정보처리방침 7일 전 공지(12-23)에 맞춘 날짜라 앞당기지 않는다. 서버(workers/api)의 사진 받기 시작일과 같다
     2단계      : 친구에게 공유 — 대표 확인 뒤 연다. 그 전에는 '준비 중'으로 보인다
   그대로 두는 것: 메인(index.html), 페이지 제목·주소·검색용 글(#seo), 사이트맵, 5탭 구조
   ================================================================ */
const TLG = { from: Date.parse('2026-12-30T00:00:00+09:00'), demo: location.hash === '#trip-demo', view: null, here: null, load: null };   // view = 열어 둔 기록, here = 방금 도착한 곳
const tlOn = () => S.lang === 'ko' && (TLG.demo || (MEMBER && (Date.now() >= TLG.from || (myMe() || {}).admin === true)));
/* 그 여행에서 내가 담은 곳만 차례대로(K링크가 끼워 넣은 식사 추천은 뺀다) */
const tlStops = x => { const seen = new Set(); return x.plan.days.flatMap((d, k) => d.stops.filter(s => s.id && PBY[s.id] && (x.saved || []).includes(s.id) && !seen.has(s.id) && seen.add(s.id)).map(s => ({ id: s.id, k, date: d.date }))); };
const tlLeft = x => { const g = x.log || {}, got = new Set([...(g.a || []).map(a => a[0]), ...(g.s || [])]); return tlStops(x).filter(s => !got.has(s.id)); };
const tlNext = x => { const t = ymd(new Date()), L = tlLeft(x); return L.find(s => s.date >= t) || L[0] || null; };
/* 지금 다니는 여행(live)과 도착 기록이 있는 끝난 여행(done). 일정을 고쳐 임시저장으로 바뀌어도 기록이 있으면 계속 보인다 */
function tlTrips() {
  const t = ymd(new Date()), cur = tripId(), has = x => !!(x.log && x.log.a && x.log.a.length);
  const all = [{ id: cur, trip: S.trip, saved: S.saved, plan: S.plan, stayOv: S.stayOv, log: S.log }].concat(tripList().filter(x => x.id !== cur)).filter(x => x.trip && x.plan && x.plan.days && x.plan.days.length);
  const on = x => tlLeft(x).length > 0 || !!(TLG.here && TLG.here.t === x.id);   // 마지막 곳에 막 도착했을 때도 사진을 남길 수 있게
  return { live: all.filter(x => (x.plan.fixed || has(x)) && x.trip.start <= t && t <= x.trip.end && on(x)),
    done: all.filter(x => has(x) && (x.trip.end < t || !on(x))).sort((a, b) => a.trip.end < b.trip.end ? 1 : -1) };
}
function tlLoad() {
  if (!TLG.load) TLG.load = new Promise(ok => { const s = document.createElement('script'); s.src = '/klink/trip.js?v=' + (window.__TRIPV__ || 1); s.onload = () => ok(true); s.onerror = () => { TLG.load = null; s.remove(); ok(false); }; document.head.appendChild(s); })
    .then(r => { if (r && pin && S.ui.tab === 'mine') renderPanel(); return r; });
  return TLG.load;
}
const tlEnd = w => { const m = String(w).match(/[가-힣](?=[^가-힣]*$)/), c = m ? m[0].charCodeAt(0) - 44032 : 0; return c % 28 > 0; };   // 받침이 있는지
const tlNextT = p => `다음은 ${pn(p)}${tlEnd(pn(p)) ? '이에요' : '예요'}`;

/* 2026-12-23 대표: 해외는 '서비스 중', 호텔 예약처럼 아직 안 되는 것은 '준비 중'으로 표시 */
const TL_SOON = { ko: '호텔 예약 준비 중', en: 'Hotel booking coming soon', zh: '酒店预订筹备中', ja: 'ホテル予約は準備中' };
document.head.insertAdjacentHTML('beforeend', '<style>.v3-mine .tl-svc span.on{color:#1D4ED8;font-weight:var(--w2)}.panel .sec small.tl-soon{color:#475467!important;background:#E9EDF5;border-radius:11px;padding:3px 9px}</style>');
const tlSvc = () => `<section class="v3-use tl-svc" aria-label="서비스"><h2>서비스</h2><div class="g"><div><b>국내 여행</b><span class="on">서비스 중</span></div><div><b>해외 여행</b><span class="on">서비스 중</span></div><div><b>호텔 예약</b><span>준비 중</span></div></div></section>`;
{
  const _pp = panelPlan;
  panelPlan = function () { return _pp.apply(this, arguments).replace(/(<h3>[^<]{1,16}<\/h3>)(<\/div><div class="k-stays">)/, `$1<small class="tl-soon">${esc(TL_SOON[S.lang] || TL_SOON.en)}</small>$2`); };
  const _pm = panelMine;
  panelMine = function () {
    if (S.lang !== 'ko') return _pm.apply(this, arguments);
    const svc = h => h.replace('<div class="v2-reset">', tlSvc() + '<div class="v2-reset">');
    const W = tlOn() ? tlTrips() : null;
    if (!W || !(TLG.view || W.live.length || W.done.length)) return svc(_pm.apply(this, arguments));
    if (!window.KLTrip) { tlLoad(); if (TLG.view) return '<div class="k-mapwait"><i></i></div>'; }
    else if (TLG.view) { const h = KLTrip.story(TLG.view); if (h) return h; TLG.view = null; }
    const live = W.live[0], L = tripList(), i = live ? L.findIndex(x => x.id === live.id) : -1; if (i > 0) L.unshift(L.splice(i, 1)[0]);   // 다니는 여행이 목록 다섯 개 안에 들게
    const was = S.ui.fixTop; let h; if (live) S.ui.fixTop = true; try { h = _pm.apply(this, arguments); } finally { S.ui.fixTop = was; }   // 여행 중에는 달력보다 여행 카드가 먼저
    return svc(window.KLTrip ? KLTrip.mine(h, W) : h);
  };
  /* K링크 홈: 여행 중이면 '이어서 보기' 자리에 다음 갈 곳 */
  const _ph = panelHome;
  panelHome = function () {
    const h = _ph.apply(this, arguments); if (S.aiRes || !tlOn()) return h;
    const x = tlTrips().live[0], n = x && tlNext(x); if (!n) return h;
    const c = `<button type="button" class="v3-cont" data-act="v2go" data-v="mine"><span>여행 중</span><b>${esc(tlNextT(n.id))}</b><i aria-hidden="true">›</i></button>`, re = /<button type="button" class="v3-cont"[\s\S]*?<\/button>/;
    return re.test(h) ? h.replace(re, () => c) : h.replace(/<\/div>\s*$/, () => c + '</div>');
  };
  const _go = go; go = function () { TLG.view = TLG.here = null; return _go.apply(this, arguments); };   // 탭을 누르면 기록 화면은 닫힌다
  const _up = NAVB.up; NAVB.up = () => { if (S.ui.tab === 'mine' && TLG.view && !document.querySelector('.scrim')) { TLG.view = null; renderPanel(); return; } _up(); };   // 휴대폰 뒤로가기 → 마이 여행
}
/* 휴대폰에서 남긴 도착 기록이, 다른 기기에 열어 둔 예전 화면이 저장될 때 덮여 사라지지 않게: 계정 기록을 받을 때 여행마다 더 나중에 고친 기록(log.at)을 남긴다 */
{
  const _id = idNow;
  idNow = function (d) {
    const o = _id.apply(this, arguments); if (!o || o.v !== 3 || o === S) return o; let n = 0;
    const mine = [{ id: S.tripId, log: S.log }].concat(Array.isArray(S.trips) ? S.trips : []);
    mine.forEach(m => { if (!m.id || !m.log || !m.log.at) return; const t = o.tripId === m.id ? o : (Array.isArray(o.trips) ? o.trips : []).find(x => x.id === m.id); if (t && m.log.at > ((t.log && t.log.at) || 0)) { t.log = m.log; n++; } });
    if (n) setTimeout(() => persist(), 1500); return o;
  };
}
ACT.tlOpen = id => { go('mine'); TLG.view = id; renderPanel(); (pin.closest('.panel') || pin).scrollTop = pin.scrollTop = 0; track('klink_tl_open', {}); };
ACT.tlClose = () => { TLG.view = null; renderPanel(); };
/* 여행을 지우면 그 여행의 비공개 사진도 서버에서 지운다(개인정보처리방침에 적은 약속). 지우는 길이 둘이라 둘 다 잇는다 */
const tlPhotosOf = id => { const x = id === tripId() ? S : tripList().find(t => t.id === id); return x && x.log && x.log.p ? Object.values(x.log.p).flat() : []; };
function tlDropPh(ids) { ids = ids.filter(i => /^[A-Za-z0-9]{8}$/.test(i)); if (TLG.demo || !ids.length) return; kToken().then(t => { if (t) ids.forEach(i => fetch(K_API + '/klink/photo/' + i, { method: 'DELETE', headers: { Authorization: 'Bearer ' + t } }).catch(() => {})); }); }
{ const _d = ACT.v3Del; ACT.v3Del = Object.assign(id => { if (S.ui.delAsk === id) tlDropPh(tlPhotosOf(id)); return _d(id); }, _d); }
document.addEventListener('click', e => { const b = e.target.closest && e.target.closest('[data-tact="tripDel"].sure'); if (b) tlDropPh(tlPhotosOf(b.dataset.v)); }, true);
if (TLG.demo) {   // 체험: 예시 여행으로 눌러 보기. 내 기록·서버·통계를 건드리지 않는다
  persist = () => {}; kToken = () => Promise.resolve(null); track = () => {}; v3Splash = () => false; LEAVING_OK = true; RESTORED = false;
  tlLoad();
}
