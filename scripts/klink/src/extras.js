'use strict';
/* ---------- 2026-12-05 기능·디자인 2차 (대표 승인 "진행해")
   F3 준비물 체크리스트 · F5 인원 경비 · F6 D-day·오늘 일정 · G1 준비 탭 카드 · G2 저장 목록 사진 ---------- */
const EX_T = {
  ko: { chk: '준비물 체크', add: '추가', ph: '준비물 직접 추가', del: '삭제', dday: n => n > 0 ? `D-${n}` : n === 0 ? 'D-DAY' : '', during: n => `여행 ${n}일차`, today: '오늘 일정 보기', ended: '여행 끝',
    per: '1인', tot: n => `${n}명 합계`,
    kr: ['신분증', '휴대폰 충전기·보조배터리', '열차·항공·버스 예매 확인', '숙소 예약 확인', '날씨에 맞는 옷·우산', '상비약', '교통카드'],
    ov: ['여권(유효기간 확인)', '항공권·숙소 예약 확인', '나라별 입국 조건 확인', '환전·해외 결제 카드', '데이터(유심·eSIM·로밍)', '여행자 보험', '멀티 어댑터', '상비약'] },
  en: { chk: 'Packing checklist', add: 'Add', ph: 'Add your own item', del: 'Delete', dday: n => n > 0 ? `D-${n}` : n === 0 ? 'Today' : '', during: n => `Day ${n} of trip`, today: "See today's plan", ended: 'Trip ended',
    per: 'Per person', tot: n => `Total for ${n}`,
    kr: ['ID card', 'Phone charger · power bank', 'Train/flight/bus bookings', 'Stay booking', 'Weather-ready clothes · umbrella', 'Basic medicine', 'Transit card'],
    ov: ['Passport (check expiry)', 'Flight & stay bookings', 'Entry rules for the country', 'Cash · overseas card', 'Data (SIM · eSIM · roaming)', 'Travel insurance', 'Plug adapter', 'Basic medicine'] },
  zh: { chk: '行前清单', add: '添加', ph: '自行添加物品', del: '删除', dday: n => n > 0 ? `D-${n}` : n === 0 ? '今天出发' : '', during: n => `旅行第 ${n} 天`, today: '查看今天行程', ended: '旅行已结束',
    per: '每人', tot: n => `${n} 人合计`,
    kr: ['身份证件', '手机充电器·充电宝', '确认车票·机票', '确认住宿预订', '合适的衣物·雨伞', '常备药', '交通卡'],
    ov: ['护照（确认有效期）', '确认机票·住宿', '确认入境条件', '换汇·境外支付卡', '流量（SIM·eSIM·漫游）', '旅行保险', '转换插头', '常备药'] },
  ja: { chk: '持ち物チェック', add: '追加', ph: '持ち物を追加', del: '削除', dday: n => n > 0 ? `D-${n}` : n === 0 ? '出発日' : '', during: n => `旅行${n}日目`, today: '今日の日程を見る', ended: '旅行終了',
    per: '1人', tot: n => `${n}人の合計`,
    kr: ['身分証', '充電器・モバイルバッテリー', '列車・航空・バスの予約確認', '宿の予約確認', '天気に合う服・傘', '常備薬', '交通カード'],
    ov: ['パスポート（有効期限を確認）', '航空券・宿の予約確認', '入国条件の確認', '両替・海外で使えるカード', 'データ（SIM・eSIM・ローミング）', '旅行保険', '変換プラグ', '常備薬'] }
};
const EX = () => EX_T[S.lang] || EX_T.en;

/* ---------- F3 준비물 체크리스트 ---------- */
function chkState() { if (!S.check || typeof S.check !== 'object') S.check = { done: {}, add: [] }; S.check.done = S.check.done || {}; S.check.add = S.check.add || []; return S.check; }
function chkItems() { const t = EX(), ov = tripAir().ov, base = (ov ? t.ov : t.kr).map((x, i) => ({ k: (ov ? 'o' : 'k') + i, t: x }));
  return pxItems(base, ov).concat(chkState().add.map(a => ({ k: a.k, t: a.t, mine: true }))); }
function chkCard() {
  const t = EX(), it = chkItems(), d = chkState().done, n = it.filter(x => d[x.k]).length;
  return `<section class="k-chk"><div class="k-chk-hd"><div><h3>${esc(t.chk)}</h3></div><span class="k-chk-n"><b>${n}</b>/${it.length}</span></div>
    <div class="k-chk-bar"><i style="width:${it.length ? Math.round(n / it.length * 100) : 0}%"></i></div>
    <ul class="k-chk-l">${it.map(x => `<li class="${d[x.k] ? 'on' : ''}"><button class="k-chk-b" data-act="chk" data-v="${esc(x.k)}" aria-pressed="${!!d[x.k]}"><i>${ICONS.check}</i><span>${esc(x.t)}</span></button>${(x.u || []).map(([l, u]) => `<a class="k-chk-u" href="${u}" target="_blank" rel="noopener" onclick="track('klink_prep_guide')">${esc(l)}</a>`).join('')}${x.mine ? `<button class="k-chk-x" data-act="chkDel" data-v="${esc(x.k)}" aria-label="${esc(t.del)}">${ICONS.x}</button>` : ''}</li>`).join('')}</ul>
    <form class="k-chk-f" onsubmit="event.preventDefault();ACT.chkAdd(this.q.value)"><input name="q" maxlength="40" placeholder="${esc(t.ph)}" autocomplete="off"><button class="btn sm soft" type="submit">${ICONS.plus}${esc(t.add)}</button></form></section>`;
}
ACT.chk = k => { const d = chkState().done; if (d[k]) delete d[k]; else d[k] = 1; persist(); renderPanel(); };
ACT.chkDel = k => { const c = chkState(); c.add = c.add.filter(a => a.k !== k); delete c.done[k]; persist(); renderPanel(); };
ACT.chkAdd = v => { v = String(v || '').trim().slice(0, 40); if (!v) return; const c = chkState(); if (c.add.length >= 30) return; c.add.push({ k: 'u' + Date.now().toString(36), t: v }); persist(); renderPanel();
  setTimeout(() => { const i = document.querySelector('.k-chk-f input'); if (i) i.focus(); }, 30); };
{
  const _pp = panelPrep;
  panelPrep = function () { const h = _pp.apply(this, arguments);
    return h.includes('<!--chk-->') ? h.replace('<!--chk-->', () => chkCard()) : h + chkCard(); };
}

/* ---------- F6 D-day · 오늘 일정 ---------- */
function tripToday() { const P = S.plan; if (!P) return null; const today = ymd(new Date()), ds = P.days.map(d => d.date);
  const k = ds.indexOf(today); if (k >= 0) return { during: k };
  const left = Math.round((new Date(ds[0] + 'T00:00') - new Date(today + 'T00:00')) / 864e5); return left >= 0 ? { left } : { ended: true }; }
{
  const _pp = panelPlan;
  panelPlan = function () { let h = _pp.apply(this, arguments); const tt = tripToday(); if (!tt || tt.ended) return h; const t = EX();
    const badge = tt.during != null ? `<span class="k-dd on">${esc(t.during(tt.during + 1))}</span>` : `<span class="k-dd">${esc(t.dday(tt.left))}</span>`;
    const btn = tt.during != null && S.ui.day !== tt.during ? `<button class="btn sm k-todaybtn" data-act="day" data-v="${tt.during}">${ICONS.cal}${esc(t.today)}</button>` : '';
    return h.replace('<div class="k-sum-hd"><div>', `<div class="k-sum-hd"><div>${badge}`).replace('<div class="route">', btn + '<div class="route">'); };
}
/* 여행 중에 열면 오늘 날짜로 바로 */
try { const tt = tripToday(); if (tt && tt.during != null && RESTORED) S.ui.day = tt.during; } catch (e) {}

/* ---------- F5 인원 수 경비 ---------- */
{
  const _cl = costLine;
  costLine = function (P, totals) { const h = _cl.apply(this, arguments), n = Math.max(1, +S.trip.people || 1);
    if (n < 2 || !/k-cost-v/.test(h)) return h; const t = EX();
    return h
      .replace('</div><small>', `</div><div class="k-cost-tot"><span>${esc(t.tot(n))}</span><b>${esc(F.money(totals.cost * n))}</b></div><small>`); };
}

/* ---------- G2 저장 목록: 장소 사진 썸네일 ---------- */
{
  const _pr = placeRow;
  placeRow = function (p, opts) { const h = _pr.apply(this, arguments); if (S.ui.tab !== 'saved') return h;
    const ph = (spotOf(p.id).s || {}).photo; if (!ph || !ph.src) return h;
    return h.replace(cicon(p.c), `<span class="k-th"><img src="${esc(ph.src)}" alt="" loading="lazy" decoding="async">${cicon(p.c, 'sm')}</span>`); };
}

/* ---------- F2 여행 여러 개 (이 기기에만 저장, 최대 10개) ---------- */
const TRIP_T = {
  ko: { my: '내 여행', n: n => `내 여행 ${n}`, title: '내 여행', sub: '이 기기에 저장된 여행이에요. 눌러서 열어요.', now: '지금 보는 여행', open: '열기', del: '삭제', sure: '정말 삭제', new: '새 여행 시작', empty: '담은 곳 없음', spots: n => `${n}곳`, planned: '일정 있음', max: '여행은 10개까지 저장돼요. 안 쓰는 여행을 지워 주세요.', started: '새 여행을 시작했어요', opened: '여행을 열었어요' },
  en: { my: 'My trips', n: n => `My trips ${n}`, title: 'My trips', sub: 'Trips saved on this device. Tap to open.', now: 'Current trip', open: 'Open', del: 'Delete', sure: 'Delete?', new: 'Start a new trip', empty: 'No places yet', spots: n => `${n} places`, planned: 'Planned', max: 'Up to 10 trips. Delete one you no longer need.', started: 'New trip started', opened: 'Trip opened' },
  zh: { my: '我的旅行', n: n => `我的旅行 ${n}`, title: '我的旅行', sub: '保存在本设备的旅行，点击打开。', now: '当前旅行', open: '打开', del: '删除', sure: '确认删除', new: '开始新旅行', empty: '还没有地点', spots: n => `${n} 个地点`, planned: '已有行程', max: '最多保存 10 个旅行，请删除不用的。', started: '已开始新旅行', opened: '已打开旅行' },
  ja: { my: 'マイ旅行', n: n => `マイ旅行 ${n}`, title: 'マイ旅行', sub: 'この端末に保存した旅行です。タップで開きます。', now: '表示中の旅行', open: '開く', del: '削除', sure: '本当に削除', new: '新しい旅行を始める', empty: 'まだ場所がありません', spots: n => `${n}か所`, planned: '日程あり', max: '旅行は10件まで保存できます。不要な旅行を削除してください。', started: '新しい旅行を始めました', opened: '旅行を開きました' }
};
const TT = () => TRIP_T[S.lang] || TRIP_T.en;
const TRIP_KEYS = ['trip', 'saved', 'order', 'orderManual', 'plan', 'stayOv', 'check', 'exp', 'log', 'course', 'co', 'who', 'fxr'];   // log: 나만의 여행 기록(12-23)
const tripId = () => S.tripId || (S.tripId = 't' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6));
function tripSnap() { const o = { id: tripId(), at: Date.now() }; TRIP_KEYS.forEach(k => { if (S[k] !== undefined) o[k] = JSON.parse(JSON.stringify(S[k])); }); return o; }
function tripList() { if (!Array.isArray(S.trips)) S.trips = []; return S.trips; }
function tripStash() { const L = tripList(), cur = tripSnap(); const i = L.findIndex(t => t.id === cur.id);
  if (!S.saved.length && !S.plan) { if (i >= 0) L.splice(i, 1); return true; }
  if (i >= 0) L[i] = cur; else { if (L.length >= 10) return false; L.unshift(cur); } return true; }
function tripLabel(t) { const rs = [...new Set((t.saved || []).map(id => PBY[id] && PBY[id].r).filter(Boolean))];
  return { name: rs.length ? rs.slice(0, 3).map(rn).join(' · ') + (rs.length > 3 ? ` +${rs.length - 3}` : '') : TT().empty, date: t.trip ? `${F.date(t.trip.start)} – ${F.date(t.trip.end)}` : '' }; }
function tripCount() { return tripList().filter(t => t.id !== S.tripId).length + 1; }
function tripsModal() {
  const t = TT(), others = tripList().filter(x => x.id !== tripId()), cur = tripLabel(tripSnap());
  const row = (x, on) => { const L = tripLabel(x), n = (x.saved || []).filter(id => PBY[id]).length;
    return `<div class="k-trow ${on ? 'on' : ''}"><div class="tx"><b>${esc(L.name)}</b><small>${esc(L.date)} · ${esc(t.spots(n))}${x.plan ? ' · ' + esc(t.planned) : ''}</small></div>
      ${on ? `<span class="k-tnow">${esc(t.now)}</span>` : `<button class="btn sm soft" data-tact="tripOpen" data-v="${esc(x.id)}">${esc(t.open)}</button><button class="k-tdel" data-tact="tripDel" data-v="${esc(x.id)}" aria-label="${esc(t.del)}">${ICONS.trash}</button>`}</div>`; };
  openModal(`<h2 class="h2" style="margin-bottom:4px">${esc(t.title)}</h2><p class="lead" style="margin-bottom:14px">${esc(t.sub)}</p>
    <div class="k-trows">${row(Object.assign(tripSnap(), {}), true)}${others.map(x => row(x, false)).join('')}</div>
    <button class="btn block" style="margin-top:16px" data-tact="tripNew">${ICONS.plus}${esc(t.new)}</button>`, m => {
    $$('[data-tact]', m).forEach(b => b.onclick = () => {
      const a = b.dataset.tact, v = b.dataset.v;
      if (a === 'tripDel') { if (!b.classList.contains('sure')) { b.classList.add('sure'); b.innerHTML = esc(t.sure); return; }
        S.trips = tripList().filter(x => x.id !== v); persist(); tripsModal(); return; }
      ACT[a](v);
    });
  });
}
ACT.trips = () => tripsModal();
ACT.tripNew = () => { if (!tripStash()) { toast(TT().max); return; } const base = DEFAULT();
  TRIP_KEYS.forEach(k => { S[k] = base[k] !== undefined ? base[k] : (k === 'orderManual' ? false : undefined); }); S.check = undefined; S.tripId = null; tripId();
  S.ui.day = 0; S.ui.sel = null; persist(); closeModal(); go('map'); toast(TT().started); };
ACT.tripOpen = id => { const L = tripList(), x = L.find(t => t.id === id); if (!x) return; if (!tripStash()) { toast(TT().max); return; }
  S.trips = tripList().filter(t => t.id !== id); TRIP_KEYS.forEach(k => { S[k] = x[k] !== undefined ? x[k] : (k === 'stayOv' ? {} : k === 'order' || k === 'saved' ? [] : k === 'plan' ? null : undefined); });
  S.tripId = x.id; S.saved = S.saved.filter(id => PBY[id]); S.ui.day = 0; S.ui.sel = null; persist(); closeModal(); go(S.plan ? 'plan' : 'saved'); toast(TT().opened); };
/* 진입점: 저장 탭 제목 옆 · 일정 요약 카드 · 빈 저장 화면 */
function tripsBtn() { const n = tripCount(); return `<button class="k-tripsbtn" data-act="trips">${ICONS.cal}<span>${esc(n > 1 ? TT().n(n) : TT().my)}</span></button>`; }
{
  const _ps = panelSaved, _pp = panelPlan;
  panelSaved = function () { const h = _ps.apply(this, arguments); if (!S.saved.length && tripCount() < 2) return h;
    return h.replace(/<h1 class="h1">/, `<div class="k-h1row">${tripsBtn()}</div><h1 class="h1">`); };
  panelPlan = function () { const h = _pp.apply(this, arguments); if (!S.plan) return h;
    return h.replace('<!--ksum-end-->', `<div class="k-sum-ft">${tripsBtn()}</div>`); };
}
/* 공유 링크(?trip=)로 열 때 기기에 있던 여행을 지우지 않고 '내 여행'에 보관 */
try {
  if (/[?&]trip=/.test(location.search)) { const d = JSON.parse((STORE && STORE.getItem(KEY3)) || 'null');
    if (d && d.v === 3) { S.trips = Array.isArray(d.trips) ? d.trips : [];
      if ((d.saved || []).length || d.plan) { const o = { id: d.tripId || ('t' + Date.now().toString(36) + 'x'), at: Date.now() }; TRIP_KEYS.forEach(k => { if (d[k] !== undefined) o[k] = d[k]; });
        S.trips = S.trips.filter(t => t.id !== o.id); S.trips.unshift(o); S.trips = S.trips.slice(0, 10); }
      S.tripId = null; } }
} catch (e) {}

/* ---------- F1 홈 화면에 추가 · 오프라인 ---------- */
const PWA_T = {
  ko: { t: '홈 화면에 K링크 추가', sub: '앱처럼 바로 열리고, 한 번 연 일정은 인터넷이 약해도 볼 수 있어요.', btn: '추가하기', ios: 'Safari 아래 공유 버튼 → "홈 화면에 추가"를 눌러 주세요.', off: '인터넷 연결이 없어요. 저장해 둔 일정만 볼 수 있어요.' },
  en: { t: 'Add K-Link to your home screen', sub: 'Opens like an app, and plans you opened stay viewable on weak connections.', btn: 'Add', ios: 'In Safari, tap Share → "Add to Home Screen".', off: "You're offline. Only saved plans are available." },
  zh: { t: '将 K-Link 添加到主屏幕', sub: '像应用一样打开，打开过的行程在网络差时也能查看。', btn: '添加', ios: '在 Safari 点“分享”→“添加到主屏幕”。', off: '当前没有网络，只能查看已保存的行程。' },
  ja: { t: 'K-Linkをホーム画面に追加', sub: 'アプリのようにすぐ開き、一度開いた日程は電波が弱くても見られます。', btn: '追加', ios: 'Safariの共有ボタン →「ホーム画面に追加」を押してください。', off: 'オフラインです。保存した日程だけ見られます。' }
};
const PW = () => PWA_T[S.lang] || PWA_T.en;
let PWA_EVT = null;
const isStandalone = () => (window.matchMedia && matchMedia('(display-mode: standalone)').matches) || navigator.standalone === true;
const isIOS = () => /iPhone|iPad|iPod/.test(navigator.userAgent) && !window.MSStream;
try {
  if ('serviceWorker' in navigator && /(^|\.)aroundtool\.com$/.test(location.hostname)) window.addEventListener('load', () => navigator.serviceWorker.register('/klink/sw.js', { scope: '/klink/' }).catch(() => {}));
  window.addEventListener('beforeinstallprompt', e => { e.preventDefault(); PWA_EVT = e; if (S.ui.tab === 'prep') renderPanel(); });
  window.addEventListener('appinstalled', () => { PWA_EVT = null; track('klink_pwa_installed', {}); });
  const offT = () => { if (!navigator.onLine) toast(PW().off); }; window.addEventListener('offline', offT); setTimeout(offT, 1500);
} catch (e) {}
function pwaCard() {
  if (isStandalone() || S.pwaHide) return ''; const t = PW(), can = !!PWA_EVT, ios = isIOS();
  if (!can && !ios) return '';
  return `<section class="k-pwa"><img src="/klink/icon-192.png" alt="" width="48" height="48"><div class="tx"><b>${esc(t.t)}</b><small>${esc(ios && !can ? t.ios : t.sub)}</small></div>
    ${can ? `<button class="btn sm" data-act="pwaAdd">${esc(t.btn)}</button>` : ''}<button class="k-pwa-x" data-act="pwaHide" aria-label="close">${ICONS.x}</button></section>`;
}
ACT.pwaAdd = async () => { if (!PWA_EVT) return; PWA_EVT.prompt(); try { const r = await PWA_EVT.userChoice; track('klink_pwa_prompt', { outcome: r && r.outcome }); } catch (e) {} PWA_EVT = null; renderPanel(); };
ACT.pwaHide = () => { S.pwaHide = 1; persist(); renderPanel(); };
{
  const _pp = panelPrep;
  panelPrep = function () { const h = _pp.apply(this, arguments), c = pwaCard(); if (!c) return h; const at = h.indexOf('</h1>'); return at > 0 ? h.slice(0, at + 5) + c + h.slice(at + 5) : c + h; };
}

/* ---------- G3 일정 지도: 날짜를 바꾸면 경로를 1→2→3 순서로 한 번 그린다 ---------- */
{
  let lastKey = '';
  const _sr = MapSVG.showRoute;
  MapSVG.showRoute = function (plan, i) {
    const r = _sr.apply(this, arguments);
    try {
      const key = (plan && plan.sig || '') + ':' + i; if (key === lastKey) return r; lastKey = key;
      if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return r;
      let tries = 0; const run = () => { const ps = MapSVG.host ? MapSVG.host.querySelectorAll('path.route') : []; if ((!ps.length || !ps[0].getAttribute('d')) && tries++ < 30) { setTimeout(run, 60); return; } if (!ps.length || !ps[0].getTotalLength) return;
        const main = ps[0], L = main.getTotalLength(); if (!L) return;
        const dots = [...ps].slice(1);
        main.style.strokeDasharray = L; main.style.strokeDashoffset = L; dots.forEach(d => d.style.opacity = 0);
        main.getBoundingClientRect();
        main.style.transition = 'stroke-dashoffset 1.1s cubic-bezier(.45,.05,.25,1)'; main.style.strokeDashoffset = 0;
        setTimeout(() => { main.style.transition = ''; main.style.strokeDasharray = ''; main.style.strokeDashoffset = ''; dots.forEach(d => { d.style.transition = 'opacity .3s'; d.style.opacity = ''; }); }, 1150);
      }; requestAnimationFrame(run);
    } catch (e) {}
    return r;
  };
}

/* ---------- F4 일정 안 장소 끌어서 순서 바꾸기 (같은 날 안에서) ----------
   휴대폰: 카드를 0.35초 누르고 있다가 끌기 · PC: 카드를 위아래로 끌기. 메뉴의 위로·아래로도 그대로 쓸 수 있다. */
const DRAG_T = { ko: { hint: '꾹 눌러 끌면 순서를 바꿀 수 있어요', hintPc: '카드를 위아래로 끌면 순서를 바꿀 수 있어요', moved: '순서를 바꿨어요' }, en: { hint: 'Press and drag to reorder', hintPc: 'Drag cards up or down to reorder', moved: 'Order changed' }, zh: { hint: '长按拖动可调整顺序', hintPc: '上下拖动卡片可调整顺序', moved: '已调整顺序' }, ja: { hint: '長押しでドラッグすると順番を変えられます', hintPc: 'カードを上下にドラッグすると順番を変えられます', moved: '順番を変えました' } };
let DRAG_FIN = null; window.addEventListener('pointerup', () => { if (DRAG_FIN) DRAG_FIN(); });
function planDrag() {
  const tl = pin.querySelector('.tl'); if (!tl || !S.plan) return;
  const ents = () => [...tl.querySelectorAll('.ent')].filter(e => !e.classList.contains('sp') && e.querySelector('[data-act="stopMenu"]'));
  if (ents().length < 2) return;
  if ((!tl.previousElementSibling || !tl.previousElementSibling.classList.contains('k-draghint')) && hintOnce('drag')) tl.insertAdjacentHTML('beforebegin', `<p class="k-draghint">${esc((DRAG_T[S.lang] || DRAG_T.en)[window.matchMedia && matchMedia('(hover:hover)').matches ? 'hintPc' : 'hint'])}</p>`);
  let st = null, timer = 0, suppress = false;
  const siOf = e => +e.querySelector('[data-act="stopMenu"]').dataset.v;
  const begin = () => { if (!st) return; st.on = true; st.el.classList.add('k-dragging'); tl.classList.add('k-dragmode'); if (navigator.vibrate) try { navigator.vibrate(12); } catch (e) {}
    st.line = document.createElement('div'); st.line.className = 'k-dropline'; tl.appendChild(st.line); };
  const target = y => { const L = ents().filter(e => e !== st.el); let to = null;
    for (const e of L) { const r = e.getBoundingClientRect(); if (y < r.top + r.height / 2) { to = e; break; } }
    return to; };
  const moveTo = y => { const dy = y - st.y0; st.el.style.transform = `translateY(${dy}px)`; const to = target(y), tr = tl.getBoundingClientRect();
    const ref = to ? to.getBoundingClientRect().top - 4 : (ents().filter(e => e !== st.el).pop().getBoundingClientRect().bottom + 2);
    st.line.style.top = (ref - tr.top) + 'px'; st.to = to; };
  const finish = () => { clearTimeout(timer); if (!st) return; const s = st; st = null; tl.classList.remove('k-dragmode');
    if (!s.on) return; suppress = true; setTimeout(() => suppress = false, 50); s.el.classList.remove('k-dragging'); s.el.style.transform = ''; s.line.remove();
    const L = ents(), from = siOf(s.el), order = L.map(siOf);
    let toSi = s.to ? siOf(s.to) : order[order.length - 1] + 1; let dest = toSi > from ? toSi - 1 : toSi;   // 목적지 인덱스(stops 기준)
    const i = S.ui.day, n = S.plan.days[i].stops.length; dest = clamp(dest, 0, n - 1); if (dest === from) return;
    let cur = from; const dir = dest > from ? 1 : -1; while (cur !== dest) { Plan.move(i, cur, dir); cur += dir; }
    track('klink_drag', {}); toast((DRAG_T[S.lang] || DRAG_T.en).moved); renderPanel(); if (isDesk()) renderStage(); };
  ents().forEach(el => {
    const bx = el.querySelector('.bx'); if (!bx) return;
    bx.addEventListener('pointerdown', e => { if (e.target.closest('[data-act="stopMenu"]') || e.button > 0) return;
      st = { el, y0: e.clientY, x0: e.clientX, on: false, touch: e.pointerType !== 'mouse' };
      if (st.touch) timer = setTimeout(begin, 350); });
    bx.addEventListener('click', e => { if (suppress) { e.stopPropagation(); e.preventDefault(); } }, true);
  });
  const onMove = (y, x, ev) => { if (!st) return;
    if (!st.on) { if (st.touch) { if (Math.abs(y - st.y0) > 8 || Math.abs(x - st.x0) > 8) { clearTimeout(timer); st = null; } return; }
      if (Math.abs(y - st.y0) > 6) begin(); else return; }
    if (ev && ev.cancelable) ev.preventDefault(); moveTo(y); };
  tl.addEventListener('pointermove', e => { if (st && !st.touch) onMove(e.clientY, e.clientX, e); });
  tl.addEventListener('touchmove', e => { if (st) onMove(e.touches[0].clientY, e.touches[0].clientX, e); }, { passive: false });
  DRAG_FIN = finish; tl.addEventListener('touchend', finish); tl.addEventListener('pointercancel', () => { if (st && !st.on) { clearTimeout(timer); st = null; } });
}
{
  const _ap = afterPlanRender;
  afterPlanRender = function () { const r = _ap.apply(this, arguments); try { planDrag(); } catch (e) {} return r; };
}
