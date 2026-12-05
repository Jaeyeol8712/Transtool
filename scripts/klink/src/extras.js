'use strict';
/* ---------- 2026-12-05 기능·디자인 2차 (대표 승인 "진행해")
   F3 준비물 체크리스트 · F5 인원 경비 · F6 D-day·오늘 일정 · G1 준비 탭 카드 · G2 저장 목록 사진 ---------- */
const EX_T = {
  ko: { chk: '준비물 체크', chkSub: '이 기기에만 저장돼요', add: '추가', ph: '준비물 직접 추가', del: '삭제', dday: n => n > 0 ? `D-${n}` : n === 0 ? 'D-DAY' : '', during: n => `여행 ${n}일차`, today: '오늘 일정 보기', ended: '여행 끝',
    per: '1인', tot: n => `${n}명 합계`,
    kr: ['신분증', '휴대폰 충전기·보조배터리', '열차·항공·버스 예매 확인', '숙소 예약 확인', '날씨에 맞는 옷·우산', '상비약', '교통카드'],
    ov: ['여권(유효기간 확인)', '항공권·숙소 예약 확인', '나라별 입국 조건 확인', '환전·해외 결제 카드', '데이터(유심·eSIM·로밍)', '여행자 보험', '멀티 어댑터', '상비약'] },
  en: { chk: 'Packing checklist', chkSub: 'Saved on this device only', add: 'Add', ph: 'Add your own item', del: 'Delete', dday: n => n > 0 ? `D-${n}` : n === 0 ? 'Today' : '', during: n => `Day ${n} of trip`, today: "See today's plan", ended: 'Trip ended',
    per: 'Per person', tot: n => `Total for ${n}`,
    kr: ['ID card', 'Phone charger · power bank', 'Train/flight/bus bookings', 'Stay booking', 'Weather-ready clothes · umbrella', 'Basic medicine', 'Transit card'],
    ov: ['Passport (check expiry)', 'Flight & stay bookings', 'Entry rules for the country', 'Cash · overseas card', 'Data (SIM · eSIM · roaming)', 'Travel insurance', 'Plug adapter', 'Basic medicine'] },
  zh: { chk: '行前清单', chkSub: '仅保存在本设备', add: '添加', ph: '自行添加物品', del: '删除', dday: n => n > 0 ? `D-${n}` : n === 0 ? '今天出发' : '', during: n => `旅行第 ${n} 天`, today: '查看今天行程', ended: '旅行已结束',
    per: '每人', tot: n => `${n} 人合计`,
    kr: ['身份证件', '手机充电器·充电宝', '确认车票·机票', '确认住宿预订', '合适的衣物·雨伞', '常备药', '交通卡'],
    ov: ['护照（确认有效期）', '确认机票·住宿', '确认入境条件', '换汇·境外支付卡', '流量（SIM·eSIM·漫游）', '旅行保险', '转换插头', '常备药'] },
  ja: { chk: '持ち物チェック', chkSub: 'この端末にだけ保存', add: '追加', ph: '持ち物を追加', del: '削除', dday: n => n > 0 ? `D-${n}` : n === 0 ? '出発日' : '', during: n => `旅行${n}日目`, today: '今日の日程を見る', ended: '旅行終了',
    per: '1人', tot: n => `${n}人の合計`,
    kr: ['身分証', '充電器・モバイルバッテリー', '列車・航空・バスの予約確認', '宿の予約確認', '天気に合う服・傘', '常備薬', '交通カード'],
    ov: ['パスポート（有効期限を確認）', '航空券・宿の予約確認', '入国条件の確認', '両替・海外で使えるカード', 'データ（SIM・eSIM・ローミング）', '旅行保険', '変換プラグ', '常備薬'] }
};
const EX = () => EX_T[S.lang] || EX_T.en;

/* ---------- F3 준비물 체크리스트 ---------- */
function chkState() { if (!S.check || typeof S.check !== 'object') S.check = { done: {}, add: [] }; S.check.done = S.check.done || {}; S.check.add = S.check.add || []; return S.check; }
function chkItems() { const t = EX(), ov = tripAir().ov, base = (ov ? t.ov : t.kr).map((x, i) => ({ k: (ov ? 'o' : 'k') + i, t: x }));
  return base.concat(chkState().add.map(a => ({ k: a.k, t: a.t, mine: true }))); }
function chkCard() {
  const t = EX(), it = chkItems(), d = chkState().done, n = it.filter(x => d[x.k]).length;
  return `<section class="k-chk"><div class="k-chk-hd"><div><h3>${esc(t.chk)}</h3><small>${esc(t.chkSub)}</small></div><span class="k-chk-n"><b>${n}</b>/${it.length}</span></div>
    <div class="k-chk-bar"><i style="width:${it.length ? Math.round(n / it.length * 100) : 0}%"></i></div>
    <ul class="k-chk-l">${it.map(x => `<li class="${d[x.k] ? 'on' : ''}"><button class="k-chk-b" data-act="chk" data-v="${esc(x.k)}" aria-pressed="${!!d[x.k]}"><i>${ICONS.check}</i><span>${esc(x.t)}</span></button>${x.mine ? `<button class="k-chk-x" data-act="chkDel" data-v="${esc(x.k)}" aria-label="${esc(t.del)}">${ICONS.x}</button>` : ''}</li>`).join('')}</ul>
    <form class="k-chk-f" onsubmit="event.preventDefault();ACT.chkAdd(this.q.value)"><input name="q" maxlength="40" placeholder="${esc(t.ph)}" autocomplete="off"><button class="btn sm soft" type="submit">${ICONS.plus}${esc(t.add)}</button></form></section>`;
}
ACT.chk = k => { const d = chkState().done; if (d[k]) delete d[k]; else d[k] = 1; persist(); renderPanel(); };
ACT.chkDel = k => { const c = chkState(); c.add = c.add.filter(a => a.k !== k); delete c.done[k]; persist(); renderPanel(); };
ACT.chkAdd = v => { v = String(v || '').trim().slice(0, 40); if (!v) return; const c = chkState(); if (c.add.length >= 30) return; c.add.push({ k: 'u' + Date.now().toString(36), t: v }); persist(); renderPanel();
  setTimeout(() => { const i = document.querySelector('.k-chk-f input'); if (i) i.focus(); }, 30); };
{
  const _pp = panelPrep;
  panelPrep = function () { const h = _pp.apply(this, arguments); const at = h.indexOf('<div class="sec"><h3>내 여행지</h3>');
    return at > 0 ? h.slice(0, at) + chkCard() + h.slice(at) : h + chkCard(); };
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
