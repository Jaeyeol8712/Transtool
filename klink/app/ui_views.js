'use strict';
/* =========================================================
   Saved, Plan, Prep views
   ========================================================= */
function koRo(w) { const c = w.charCodeAt(w.length - 1) - 0xAC00; if (c < 0 || c > 11171) return '로'; const j = c % 28; return (j === 0 || j === 8) ? '로' : '으로'; }
const emptyArt = (ic) => `<div class="art"><svg viewBox="0 0 120 90"><rect x="8" y="14" width="104" height="66" rx="16" fill="#E9EDFF"/><circle cx="60" cy="47" r="22" fill="#fff"/><g transform="translate(46,33)" color="#2443E8">${ICONS[ic].replace('<svg ', '<svg width="28" height="28" ')}</g></svg></div>`;

/* ---------- Saved ---------- */
function needDays() {
  const per = PACE[S.trip.pace].cap;
  const mins = S.saved.map(id => PBY[id]).filter(p => !isFood(p)).reduce((a, p) => a + loadOf(p), 0);
  return { mins, days: mins / per };
}
function panelSaved() {
  if (!S.saved.length) return `<h1 class="h1">${T.savedTitle}</h1><div class="empty" style="margin-top:20px">${emptyArt('plus')}<b>${T.savedEmptyH}</b>${T.savedEmpty}<div style="margin-top:16px"><button class="btn" data-act="toMap">${ICONS.map}${T.exploreMap}</button></div></div>`;
  const order = tripOrder(), nd = needDays(), n = tripDates().length, ratio = clamp(nd.days / n, 0, 1.4);
  const sig = S.plan && S.plan.sig === planSig();
  return `<h1 class="h1">${T.savedTitle} <span class="muted" style="font-family:var(--sans);font-weight:var(--w2)">${S.saved.length}</span></h1><p class="lead">${T.savedLead}</p>
    <div class="need"><div class="grow"><b>${T.needDays(Math.max(1, Math.ceil(nd.days * 10) / 10))}</b><small>${T.tripDays(n)} · ${T.paces[S.trip.pace][0]}</small>
      <div class="bar" style="margin-top:8px"><i class="${nd.days > n ? 'over' : ''}" style="width:${Math.min(100, ratio / 1.4 * 100)}%"></i></div></div></div>
    ${nd.days > n ? `<p class="note" style="color:var(--amber)">${T.tooMany}</p>` : ''}
    <div class="sec"><h3>${T.regionOrder}</h3><small>${S.orderManual ? T.orderManual : T.orderAuto}</small></div>
    ${order.map((r, k) => { const ids = S.saved.filter(id => PBY[id].r === r); const hrs = ids.map(id => PBY[id]).filter(p => !isFood(p)).reduce((a, p) => a + p.h, 0);
      return `<div class="list" style="margin-bottom:12px"><div class="rg-head"><span class="cicon" style="background:var(--ink);font-family:var(--serif);font-weight:var(--w1);font-size:var(--f4)">${k + 1}</span>
        <div class="tx"><b>${esc(rn(r))}</b><small>${T.spots(ids.length)} · ${T.aboutH(Math.round(hrs * 10) / 10)}</small></div>
        <div class="ord"><button data-act="ordUp" data-v="${r}" ${k === 0 ? 'disabled' : ''} aria-label="${T.up}">${ICONS.up}</button><button data-act="ordDown" data-v="${r}" ${k === order.length - 1 ? 'disabled' : ''} aria-label="${T.down}">${ICONS.down}</button></div></div>
        ${ids.map(id => { const p = PBY[id]; return placeRow(p, { sub: `${esc(dn(p.dist))} · ${T.usually(F.dur(p.h * 60))} · ${F.hours(p)}` }); }).join('')}</div>`; }).join('')}
    ${S.orderManual ? `<button class="btn sm ghost" data-act="ordAuto">${ICONS.magic}${T.orderReset}</button>` : ''}
    <div class="stickycta"><button class="btn block" data-act="genPlan">${ICONS.magic}${S.plan ? (sig ? T.viewPlan : T.replan) : T.makePlan(S.saved.length)}</button></div>`;
}

/* ---------- Plan ---------- */
// 분 단위 시각 대신 시간대(오전·점심·오후·저녁)로 보여 준다. 공항 도착·출발만 입력한 시각 그대로.
const SLOT_BL = { ko: '점심 전', en: 'Midday', zh: '午餐前', ja: '昼食前' };
function slotOf(o) { const e = o.e;
  if (o.sl === 'eve' && e.k === 'meal' && e.slot === 'dinner') return T.dinner;
  if (o.sl) return { am: T.slotAm, bl: SLOT_BL[S.lang] || SLOT_BL.en, lunch: T.lunch, pm: T.slotPm, eve: T.slotEve }[o.sl];
  if (e.k === 'meal') return e.slot === 'dinner' ? T.dinner : T.lunch;
  const t = o.start; return t < 12 ? T.slotAm : t < 17.5 ? T.slotPm : T.slotEve; }
function slotLbl(o, prev) {
  if (o.e.k === 'arrive' || o.e.k === 'depart') return hm(o.start);
  const s = slotOf(o); return prev && !['arrive', 'depart'].includes(prev.e.k) && slotOf(prev) === s ? '' : s; }
const OWN_T = { ko: ['자동차', '기차·버스', '어떻게 가세요?', '통행료', '기름값', '시간은 지도의 길로 계산했어요. 막히면 더 걸려요'], en: ['Car', 'Train or bus', 'How will you travel?', 'Tolls', 'Fuel', 'Time is estimated from map routes. Traffic can add more'], zh: ['自驾', '火车·大巴', '怎么去？', '过路费', '油费', '时间按地图道路估算，堵车会更久'], ja: ['車', '列車・バス', '移動手段', '通行料', 'ガソリン代', '時間は地図の道からの目安です。渋滞で延びます'] };
const ownT = i => (OWN_T[S.lang] || OWN_T.en)[i];
const isOwn = L => !!(L && L.mode === 'own');
function modeLabel(leg) { if (isOwn(leg)) return ownT(0); const k = { walk: 'mWalk', subway: 'mSubway', taxi: 'mTaxi', car: 'mCar', rail: 'mRail', flight: 'mFlight', airport: 'mAirport' }[leg.mode];
  return leg.ov && T[k + 'Ov'] ? T[k + 'Ov'] : T[k]; }
/* 12-25 K54: 출발지를 고르기 전에는 '서울 출발'로 정해진 것처럼 보이지 않게. 계산은 서울 기준으로 하고 그렇다고 적는다 */
const FROM_T = { ko: ['출발지 정하기', a => `지금은 ${a} 출발로 계산했어요`], en: ['Set where you leave from', a => `Calculated from ${a} for now`], zh: ['选择出发地', a => `目前按从${a}出发计算`], ja: ['出発地を決める', a => `今は${a}出発で計算しています`] };
ACT.tripFrom = () => openTrip('from');
const fromAsk = () => S.trip.kind !== 'visit' && tripAir().home && tripAir().arr === 'SEL' && !S.trip.fromOk && !(S.plan && S.plan.fixed) && !S.co;
function entryName(o) {
  const e = o.e;
  switch (e.k) {
    case 'arrive': return tripAir().home ? T.eFrom(an(e.ap)) : T.eArrive(an(e.ap));
    case 'checkout': return T.eCheckout(sn(e.stay.id));
    case 'transfer': return T.eTransfer(rn(e.to));
    case 'stay': return e.drop ? T.eDrop(sn(e.stay.id)) : T.ePickup(sn(e.stay.id));
    case 'start': return T.eStart(sn(e.stay.id));
    case 'end': return T.eEnd(sn(e.stay.id));
    case 'depart': return tripAir().home ? T.eBack(an(e.ap)) : T.eDepart(an(e.ap));
    case 'meal': return e.id ? pn(e.id) : (e.slot === 'dinner' ? T.genericDinner : T.genericLunch);
    default: return pn(e.id);
  }
}
function flagPill(f) {
  const [k, v] = f;
  const m = { wait: ['warn', T.fWait(v)], closed: ['warn', T.fClosed], season: ['warn', T.fSeasonOff], shut: ['warn', T.fShut], late: ['warn', T.fLate], night: ['info', T.fNight], eve: ['info', T.fEve], sug: ['sug', T.fSug], free: ['ok', T.fFree(F.dur(v))], depLate: ['warn', T.fDepLate] }[k];
  return m ? `<span class="pill ${m[0]}">${m[1]}</span>` : '';
}
/* 2026-12-14 일정 화면 개선(대표 확인 샘플): 여행 제목 문장 + 한 줄 설명, 날짜 카드(그날 갈 곳 미리보기) 누르면 상세 열림, 다음 할 일 3개, '다시 짜기'는 확인 후 */
const PL_T = {
  ko: { title: (r, nt) => `${r} ${nt} 여행`, ex: n => `장소 ${n}곳을 가까운 곳끼리 날짜별로 나눴어요`, tap: '날짜를 누르면 그날 동선이 열려요', free: '자유 일정',
    move: d => `이동 ${d}`, far: d => `오가는 길 ${d} 따로`, color: '번호 색은 지도 위 동선 색과 같아요', send: '지도 앱으로', share: '공유하기', img: '이미지 저장', replan: '자동으로 다시 나누기', replanQ: '자동으로 다시 나누면 직접 바꾼 순서가 처음 자동 일정으로 돌아가요. 계속할까요?' },
  en: { title: (r, nt) => `${r} · ${nt}`, ex: n => `${n} places grouped by distance, split by day`, tap: 'Tap a day to open its route', free: 'Free time',
    move: d => `${d} moving`, far: d => `+${d} getting there`, color: 'Number colors match the route colors on the map', send: 'Map app', share: 'Share', img: 'Save image', replan: 'Re-split automatically', replanQ: 'Re-splitting resets any order you changed by hand. Continue?' },
  zh: { title: (r, nt) => `${r} ${nt}`, ex: n => `${n} 个地点已按距离分配到每天`, tap: '点击日期查看当天路线', free: '自由活动',
    move: d => `交通 ${d}`, far: d => `往返另计 ${d}`, color: '编号颜色与地图上的路线颜色相同', send: '地图应用', share: '分享', img: '保存图片', replan: '自动重新分配', replanQ: '重新分配后，手动调整的顺序会恢复为自动行程。继续吗？' },
  ja: { title: (r, nt) => `${r} ${nt}の旅`, ex: n => `${n}か所を近い場所ごとに日別に分けました`, tap: '日付をタップするとその日のルートが開きます', free: '自由行動',
    move: d => `移動 ${d}`, far: d => `往復 ${d} 別`, color: '番号の色は地図上のルートの色と同じです', send: '地図アプリへ', share: '共有', img: '画像を保存', replan: '自動で分け直す', replanQ: '分け直すと手動で変えた順番が自動の日程に戻ります。続けますか？' }
};
/* ---------- 2026-12-14 대표: 여행 예산 — 처음에 예산(전체 인원 합계)을 정하고, 일정의 예상 경비와 직접 적은 지출(교통·식비·커피 등)을 빼서 남은 경비를 보여 준다.
   남은 경비로 숙소 1박에 쓸 수 있는 금액을 알려 준다(나중에 아고다 연결 자리). 예상 경비는 국내 일정의 입장료·식사·현지 교통 '약' 값(1인) × 인원. ---------- */
const EXP_CATS = [['move', '교통', ''], ['food', '식비', ''], ['cafe', '커피·간식', ''], ['ticket', '입장료', ''], ['stay', '숙소', ''], ['shop', '쇼핑', ''], ['etc', '기타', '']];
const EXP_COL = { move: '#1D4ED8', food: '#E07A1F', cafe: '#8B5A2B', ticket: '#2E9E4F', stay: '#0D1B3E', shop: '#D4537E', etc: '#7A8199' };
const manShort = v => { const a = Math.abs(v); if (S.lang !== 'ko') return '₩' + (Math.round(a / 100) * 100).toLocaleString(); return a >= 10000 ? `${(Math.round(a / 1000) / 10).toString().replace(/\.0$/, '')}만` : `${Math.round(a / 100) * 100 > 0 ? (Math.round(a / 100) * 100).toLocaleString() : a.toLocaleString()}원`; };
function expList() { if (!Array.isArray(S.exp)) S.exp = []; return S.exp; }
function ppl() { return Math.max(1, +S.trip.people || 1); }
function estOn(P) { return !P.days.some(d => isOv(d.r)); }
/* 2026-12-14 대표: 하나부터 열까지 직접 적게 하지 말고, 일정에서 예상 항목(이동·식비·입장료)을 금액과 함께 미리 넣고 숙소는 항목만(금액 비움).
   이용자는 고치기·지우기·더하기만. 자동 항목은 key 로 일정과 맞추고, 고친 항목(edited)과 지운 항목(S.expDel)은 다시 덮어쓰지 않는다.
   금액 = 1인 약 값 × 인원(해외는 금액 비움). */
const cafeCost = p => p.c === 'cafe' && p.id !== 'damyang_dambit_art_warehouse';   // 12-24 K21: 카페 값은 입장료가 아니라 커피·간식. 담빛예술창고는 전시관 입장료
function autoItems(P) {
  const out = [], n = ppl(); if (!P) return out;
  P.days.forEach((d, k) => { const ov = isOv(d.r), rows = scheduleDay(P, k).rows; let mv = 0;
    rows.forEach(r => { if (r.leg && r.leg.cost) mv += r.leg.group ? r.leg.cost : r.leg.cost * n;
      const e = r.e || {}, p = e.id ? PBY[e.id] : null;
      if (e.k === 'meal' || (p && isFood(p))) { const c = p ? (p.cost || (p.pz ? 0 : 12000)) : 12000; out.push({ key: `${k}:f:${p ? p.id : 'meal' + r.num}`, cat: 'food', d: k, memo: p ? `${pn(p.id)}${S.lang !== 'ko' ? '' : e.slot === 'dinner' ? ' 저녁' : e.k === 'meal' ? ' 점심' : ''}` : S.lang === 'ko' ? '식사' : catL('food'), amt: ov || !c ? null : c * n }); }
      else if (p && p.cost) out.push({ key: `${k}:t:${p.id}`, cat: cafeCost(p) ? 'cafe' : 'ticket', d: k, memo: S.lang === 'ko' && !cafeCost(p) ? `${pn(p.id)} 입장료` : pn(p.id), amt: ov ? null : p.cost * n }); });
    /* 12-25 K55: 여행 글의 1인 예상과 같은 기준. 하루 두 끼로 세고, 일정에 식당이 모자라면 근처 식당 값을 더한다 */
    const eat = out.filter(x => x.d === k && x.cat === 'food').length, more = 2 - eat;
    if (!ov && more > 0 && d.stops.length) out.push({ key: `${k}:f:more`, cat: 'food', d: k, memo: S.lang === 'ko' ? `식사 ${more}끼 (근처 식당)` : catL('food'), amt: 12000 * more * n });
    out.push({ key: `${k}:m`, cat: 'move', d: k, memo: S.lang === 'ko' ? (inCar(d.r) ? '기름값·주차비' : '이동 (지하철·버스·택시·기차)') : catL('move'), amt: ov ? null : (Math.round(mv / 100) * 100 || null) });
    if (k < P.days.length - 1) out.push({ key: `${k}:s`, cat: 'stay', d: k, memo: S.lang === 'ko' ? `${rn(d.r)} 숙소 1박` : `${rn(d.r)} ${catL('stay')}`, amt: null }); });
  return out;
}
function expSync(P) {
  const L = expList(), del = new Set(S.expDel || []), auto = autoItems(P), keys = new Set(auto.map(a => a.key)); let ch = false;
  for (let i = L.length - 1; i >= 0; i--) if (L[i].key && !keys.has(L[i].key)) { L.splice(i, 1); ch = true; }   // 일정에서 빠진 곳의 자동 항목은 정리
  auto.forEach(a => { if (del.has(a.key)) return; const x = L.find(e => e.key === a.key);
    if (!x) { L.push(Object.assign({ id: 'a' + a.key, auto: true, at: 0 }, a)); ch = true; }
    else if (!x.edited && (x.amt !== a.amt || x.memo !== a.memo || x.d !== a.d || x.cat !== a.cat)) { Object.assign(x, a); ch = true; } });
  if (ch) persist();
  return L;
}
function budgetCalc(P) {
  const L = P ? expSync(P) : expList(), by = {}; let used = 0, blank = 0;
  L.forEach(e => { if (e.amt == null) { blank++; return; } used += e.amt; by[e.cat] = (by[e.cat] || 0) + e.amt; });
  const money = +S.trip.money || 0; return { L, by, used, blank, money, left: money - used };
}
function daySpend(P, k) { return expList().filter(e => e.d === k && e.amt != null).reduce((a, e) => a + e.amt, 0); }
/* 2026-12-19 대표(사용성 1단계): 일정 화면은 날짜별 일정을 먼저, 예산은 한 줄로 접어 두고 누르면 펼친다 */
/* 12-23 S7: 합계에 없는 돈을 바로 밑에 알려 준다 — 집↔여행지 구간은 요금을 0으로 두고(시간만 어림) 숙소는 직접 넣기 전까지 비어 있다 */
function budMiss(P) {
  if (!P || !estOn(P)) return { far: false, stay: false };
  const L = expList(), typed = L.some(e => !e.auto && e.cat === 'move' && e.amt && (e.d == null || e.d < 0));
  const far = !typed && P.days.some((d, k) => scheduleDay(P, k).rows.some(r => r.leg && r.leg.far && r.leg.home && !r.leg.cost));
  return { far, stay: L.some(e => e.cat === 'stay' && e.amt == null) };
}
const missTxt = m => m.far && m.stay ? '오가는 길 교통비·숙소비' : m.far ? '오가는 길 교통비' : m.stay ? '숙소비' : '';
const budNote = P => { if (S.lang !== 'ko') return BT().warn; const x = missTxt(budMiss(P)); return x ? `${x}는 빠진 예상값이에요` : '예상값이라 실제와 다를 수 있어요'; };
ACT.expFar = () => expModal(null, { cat: 'move', amt: null, d: null, memo: '왕복 교통' });
ACT.expStay = () => { const e = expList().find(x => x.cat === 'stay' && x.amt == null); if (e) expModal(e); else expListModal(); };
const OV_NOTE = { ko: ['현지 비용은 직접 넣어 주세요', '해외 일정은 예상 금액을 계산하지 않아요'], en: ['Add your own costs', 'Overseas plans have no cost estimate'], zh: ['请自行填写当地费用', '海外行程不计算预计费用'], ja: ['現地の費用は自分で入れてください', '海外の日程は予想額を計算しません'] };
function budgetFold(P) {
  const b = budgetCalc(P), over = b.money && b.left < 0;
  if (!b.used && !estOn(P)) { const N = OV_NOTE[S.lang] || OV_NOTE.en; return `<details class="k-bud-d"${S.ui.budOpen ? ' open' : ''}><summary><span class="t"><b>${esc(N[0])}</b><small>${esc(N[1])}</small></span><span class="go">${esc(BT().more)}</span></summary>${budgetBox(P, true)}</details>`; }   /* 12-24 K22 */
  const B = BT(), line = b.money ? (S.lang === 'ko' ? `예산 ${esc(manShort(b.money))} · ${over ? `${esc(manShort(Math.abs(b.left)))} 넘어요` : `남은 돈 ${esc(manShort(b.left))}`}` : esc(over ? B.over(manShort(b.left)) : `${B.left} ${manShort(b.left)}`)) : `${esc(B.est(ppl()))} ${esc(B.about(manShort(b.used)))}`;
  return `<details class="k-bud-d"${S.ui.budOpen ? ' open' : ''}><summary><span class="t"><b>${line}</b><small>${esc(budNote(P))}</small></span><span class="go">${esc(B.more)}</span></summary>${budgetBox(P)}</details>`;
}
document.addEventListener('toggle', e => { const d = e.target; if (d && d.classList && d.classList.contains('k-bud-d')) { S.ui.budOpen = d.open; } }, true);
/* 2026-12-23 대표 "텍스트가 너무 많아 한눈에 안 들어와": 큰 금액 하나 + 쓰는 곳별 줄. 합계에 없는 돈(오가는 교통·숙소)은 문장 대신 같은 표의 빈 줄로 보여 주고 바로 넣게 한다. 주의 문구는 한 줄만 */
function budgetBox(P, inFold) {
  const b = budgetCalc(P), miss = budMiss(P), n = ppl(), over = b.money && b.left < 0;
  const today = ymd(new Date()), restDays = Math.max(1, P.days.filter(d => d.date >= today).length || P.days.length), perDay = Math.floor(b.left / restDays / 1000) * 1000;
  const won = v => { const t = manShort(v); return S.lang !== 'ko' || t.endsWith('원') ? t : t + '원'; }, B = BT();
  /* 입장료를 모르는 곳은 합계에서 빠진다: 몇 곳인지 입장료 줄에 적는다 (2026-12-23) */
  const unk = estOn(P) ? new Set(P.days.flatMap((d, k) => scheduleDay(P, k).rows.map(r => r.e && r.e.id && PBY[r.e.id]).filter(p => p && !p.my && !isFood(p) && p.c !== 'shop' && !feeOf(p).known).map(p => p.id))).size : 0;
  const pct = v => Math.max(0, Math.min(100, v / Math.max(b.money || b.used, b.used, 1) * 100)).toFixed(1);
  const cats = EXP_CATS.filter(c => b.by[c[0]] || b.L.some(e => e.cat === c[0]) || (c[0] === 'stay' && miss.stay) || (c[0] === 'ticket' && unk));
  const ic = c => `<i class="ic" style="--c:${EXP_COL[c]}"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${BUD_IC[c] || BUD_IC.etc}</svg></i>`;
  const add = (act, label, v) => `<button type="button" class="add" data-act="${act}"${v ? ` data-v="${v}"` : ''} aria-label="${label} ${esc(B.add)}">${esc(B.add)}</button>`;
  const row = c => { const k = c[0], t = catL(k), v = b.by[k], uk = k === 'ticket' && unk ? `<small>${esc(B.unk(unk))}</small>` : '', blank = b.L.filter(e => e.cat === k && e.amt == null).length;
    if (!v) return `<li class="no">${ic(k)}<span class="t">${t}${uk}</span>${k === 'stay' ? add('expStay', t) : add('expCat', t, k)}</li>`;
    return `<li><button type="button" class="r" data-act="expCat" data-v="${k}" aria-label="${t} ${esc(won(v))}">${ic(k)}<span class="t">${t}${blank ? `<small>${esc(B.blank(blank))}</small>` : uk}</span><b>${esc(won(v))}</b><em aria-hidden="true">›</em></button></li>`; };
  const calcA = (f, t, k) => `<a href="/${f}.html" target="_blank" rel="noopener" data-track="klink-car-${k}">${esc(t)} ›</a>`;   /* K70: 자동차로 가면 통행료·기름값 계산기로 바로 */
  const far = miss.far ? `<li class="no">${ic('far')}<span class="t">${esc(B.far)}${S.trip.car && tripAir().home && S.lang === 'ko' ? `<small class="k-carl">${calcA('highway_toll_calculator', ownT(3), 'toll')}${calcA('fuel_economy_calculator', ownT(4), 'fuel')}</small>` : ''}</span>${add('expFar', B.far)}</li>` : '';
  const one = n > 1 && b.used ? `<span class="one">${esc(B.one(won(Math.round(b.used / n)), b.money))}</span>` : '';
  const head = b.money
    ? `<div class="h"><span>${esc(over ? B.overT : B.left)}</span><button type="button" class="lk" data-act="trip" data-v="money">${esc(B.chg)}</button></div>
       <div class="big"><b>${esc(over ? B.over(won(Math.abs(b.left))) : won(b.left))}</b>${one}</div>
       <p class="sub">${esc(B.of(won(b.money), won(b.used), !over && perDay > 0 ? won(perDay) : ''))}</p>`
    : `<div class="h"><span>${esc(B.est(n))}</span><button type="button" class="lk" data-act="trip" data-v="money">${esc(B.set)}</button></div>
       <div class="big"><b>${b.used ? esc(B.about(won(b.used))) : esc(B.none)}</b>${one}</div>`;
  /* 12-24 K45: 해외 일정은 예상 금액이 없다. 아직 넣은 값이 없으면 안내 한 줄과 단추 하나만 */
  if (!b.used && !estOn(P)) return `<section class="k-bud k-bud2">${b.money ? head : inFold ? '' : `<div class="big none"><b>${esc((OV_NOTE[S.lang] || OV_NOTE.en)[0])}</b></div>`}<div class="acts"><button type="button" class="btn sm" data-act="expAdd">${esc(B.addE)}</button></div></section>`;
  const segs = EXP_CATS.filter(c => b.by[c[0]]);
  return `<section class="k-bud k-bud2 ${over ? 'over' : ''}">${head}
    ${segs.length ? `<div class="bar" aria-hidden="true">${segs.map(c => `<i style="width:${pct(b.by[c[0]])}%;background:${EXP_COL[c[0]]}"></i>`).join('')}</div>` : ''}
    <ul class="rows">${cats.map(row).join('')}${far}</ul>
    <div class="acts"><button type="button" class="btn sm" data-act="expAdd">${esc(B.addE)}</button><button type="button" class="btn sm ghost" data-act="expList">${esc(B.all(b.L.length))}</button>${over && S.trip.budget > 0 && S.lang === 'ko' ? `<button type="button" class="btn sm ghost" data-act="budFit">예산에 맞게 다시 짜기</button>` : ''}</div>
    <p class="warn">${esc(B.warn)}</p>
  </section>`;
}
const BUD_IC = {
  move: '<rect x="5" y="3" width="14" height="14" rx="3"/><path d="M5 11h14M9 17l-2 4M15 17l2 4M9 14h.01M15 14h.01"/>',
  far: '<path d="M3 17h2.5M18.5 17H21v-5l-3-5H3v10M8.5 17h7M14 7v5h7"/><circle cx="7" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/>',
  food: '<path d="M7 3v18M4 3v5a3 3 0 0 0 6 0V3M17 21V3c-2.5 1.5-3.5 4-3.5 7.5H17"/>',
  cafe: '<path d="M4 9h12v6a4 4 0 0 1-4 4H8a4 4 0 0 1-4-4zM16 10.5h1.5a2.5 2.5 0 0 1 0 5H16M8 3v2.5M12 3v2.5"/>',
  ticket: '<path d="M3 8a1.5 1.5 0 0 1 1.5-1.5h15A1.5 1.5 0 0 1 21 8v2a2 2 0 0 0 0 4v2a1.5 1.5 0 0 1-1.5 1.5h-15A1.5 1.5 0 0 1 3 16v-2a2 2 0 0 0 0-4zM14 6.5v11"/>',
  stay: '<path d="M3 20V6M3 16h18v4M21 16v-2.5a3 3 0 0 0-3-3h-7V16"/><circle cx="7" cy="11.5" r="1.8"/>',
  shop: '<path d="M5 8h14l1 13H4zM8.5 8a3.5 3.5 0 0 1 7 0"/>',
  etc: '<circle cx="6" cy="12" r="1.2"/><circle cx="12" cy="12" r="1.2"/><circle cx="18" cy="12" r="1.2"/>' };
ACT.expCat = c => expListModal(c);
ACT.budFit = () => { if (!confirm('예산에 맞춰 저렴한 식당 위주로 일정을 다시 짤까요? 직접 바꾼 순서는 처음 자동 일정으로 돌아가요.')) return; S.trip.budget = 0; ACT.genPlan(); toast('예산에 맞게 다시 짰어요'); };
function stayAllow(P) {
  const b = budgetCalc(P), nights = Math.max(0, P.days.length - 1); if (!b.money || !nights) return '';
  const stayPaid = b.by.stay || 0, can = Math.floor((b.left + stayPaid) / nights / 1000) * 1000;
  return `<div class="k-stayallow ${can <= 0 ? 'over' : ''}"><b>${can > 0 ? `남은 경비로 숙소 1박 약 ${esc(manShort(can))}까지` : '숙소에 쓸 예산이 남지 않았어요'}</b><small>${can > 0 ? `${nights}박 · ${ppl()}명 기준${stayPaid ? ' · 넣은 숙소비 포함' : ''} · 예상값이라 실제 숙소 요금과 다를 수 있어요` : '예산을 늘리거나 항목을 줄여 보세요'}</small></div>`;
}
function expModal(edit, pre) {
  const P = S.plan, days = P ? P.days : [], e0 = edit || pre || { cat: 'food', amt: null, d: Math.min(S.ui.day || 0, Math.max(0, days.length - 1)), memo: '' }, st = Object.assign({}, e0), X = XT();
  const draw = m => {
    m.innerHTML = `<h2 class="h2" style="margin-bottom:4px">${esc(edit ? X.eT : X.aT)}</h2>${(edit && edit.auto ? X.eS : X.aS) ? `<p class="lead" style="margin-bottom:12px">${esc(edit && edit.auto ? X.eS : X.aS)}</p>` : ''}
      <div class="ex-cats">${EXP_CATS.map(c => `<button data-cat="${c[0]}" class="${st.cat === c[0] ? 'on' : ''}" style="--c:${EXP_COL[c[0]]}">${esc(catL(c[0]))}</button>`).join('')}</div>
      <label class="ex-amt"><input id="ex-a" type="text" inputmode="numeric" placeholder="${esc(X.ph)}" value="${st.amt ? st.amt.toLocaleString() : ''}"><span>${esc(X.won)}</span></label>
      <div class="ex-q">${[1000, 5000, 10000, 50000].map(v => `<button data-q="${v}">+${manShort(v)}</button>`).join('')}<button data-q="0">${esc(X.clr)}</button></div>
      ${days.length ? `<label class="ex-row"><span>${esc(X.when)}</span><select id="ex-d"><option value="-1" ${st.d == null || st.d < 0 ? 'selected' : ''}>${esc(X.whole)}</option>${days.map((d, k) => `<option value="${k}" ${st.d === k ? 'selected' : ''}>${esc(T.day(k + 1))} · ${esc(F.date(d.date))}</option>`).join('')}</select></label>` : ''}
      <label class="ex-row"><span>${esc(X.what)}</span><input id="ex-m" type="text" maxlength="30" placeholder="${esc(X.wph)}" value="${esc(st.memo || '')}"></label>
      <p class="ex-err" id="ex-e" role="alert"></p>
      <button class="btn block" id="ex-ok">${esc(edit ? X.sv : X.ad)}</button>${edit ? `<button class="btn block ghost" id="ex-del" style="margin-top:8px">${esc(X.del)}</button>` : ''}`;
    const a = $('#ex-a', m), num = () => +String(a.value).replace(/[^0-9]/g, '') || 0;
    a.oninput = () => { const v = num(); a.value = v ? v.toLocaleString() : ''; $('#ex-e', m).textContent = ''; };
    $$('[data-cat]', m).forEach(b => b.onclick = () => { st.amt = num() || null; st.memo = $('#ex-m', m).value; if ($('#ex-d', m)) st.d = +$('#ex-d', m).value; st.cat = b.dataset.cat; draw(m); });
    $$('[data-q]', m).forEach(b => b.onclick = () => { const q = +b.dataset.q; const v = q ? num() + q : 0; a.value = v ? v.toLocaleString() : ''; });
    $('#ex-ok', m).onclick = () => { const v = num(), memo = $('#ex-m', m).value.trim().slice(0, 30);
      if (v > 100000000) { $('#ex-e', m).textContent = X.big; return; }
      if (!v && !memo) { $('#ex-e', m).textContent = X.need; a.focus(); return; }
      const d = $('#ex-d', m) ? +$('#ex-d', m).value : -1, rec = Object.assign({}, edit || {}, { id: st.id || ('x' + Date.now().toString(36)), cat: st.cat, amt: v || null, d: d >= 0 ? d : null, memo, at: st.at || Date.now() });
      if (edit && edit.auto) rec.edited = true;
      const L = expList(), i = L.findIndex(x => x.id === rec.id); if (i >= 0) L[i] = rec; else L.push(rec);
      persist(); closeModal(); renderPanel(); track('klink_expense', { cat: rec.cat, edit: !!edit, auto: !!(edit && edit.auto) }); toast(edit ? X.okE : X.okA); };
    if (edit) $('#ex-del', m).onclick = () => { if (edit.key) S.expDel = [...new Set([...(S.expDel || []), edit.key])]; S.exp = expList().filter(x => x.id !== edit.id); persist(); closeModal(); renderPanel(); toast(X.okD); };
    if (!edit) setTimeout(() => { try { a.focus(); } catch (e) {} }, 50);
  };
  openModal('', draw);
}
function expListModal(cat) {
  const X = XT(), P = S.plan, L = (P ? expSync(P) : expList()).filter(e => !cat || e.cat === cat), groups = [[-1, X.w0]].concat(P ? P.days.map((d, k) => [k, `${T.day(k + 1)} · ${F.date(d.date)} · ${rn(d.r)}`]) : []);
  const tot = L.reduce((a, e) => a + (e.amt || 0), 0), catN = catL;
  const row = e => `<button class="ex-it ${e.amt == null ? 'blank' : ''}" data-ex="${esc(e.id)}"><i style="background:${EXP_COL[e.cat]}"></i><span class="tx"><b>${esc(e.memo || catN(e.cat))}</b><small>${esc(catN(e.cat))}${e.edited ? ' · ' + esc(X.fix) : e.auto && e.amt == null ? ' · ' + esc(X.self) : e.auto ? ' · ' + esc(X.est) : ''}</small></span><span class="am">${e.amt == null ? esc(X.put) : S.lang === 'ko' ? esc(e.amt.toLocaleString()) + '원' : '₩' + esc(e.amt.toLocaleString())}</span></button>`;
  openModal(`<h2 class="h2" style="margin-bottom:4px">${cat ? esc(catN(cat)) + (S.lang === 'ko' ? ' 항목' : '') : esc(X.lT)}</h2><p class="lead" style="margin-bottom:6px">${esc(X.lS)}</p>
    <div class="ex-settle"><b>${esc(X.tot(tot.toLocaleString(), ppl(), (Math.ceil(tot / ppl() / 10) * 10).toLocaleString()))}</b><small>${esc(BT().warn)}</small></div>
    <div class="ex-list">${groups.map(([k, t]) => { const g = L.filter(e => (e.d == null ? -1 : e.d) === k); if (!g.length && (k === -1 || cat)) return '';
      return `<div class="ex-g"><div class="ex-gh"><b>${esc(t)}</b><button data-exadd="${k}">${esc(X.plus)}</button></div>${g.map(row).join('') || `<p class="ex-none">${esc(X.no)}</p>`}</div>`; }).join('')}</div>
    ${!cat && (S.expDel || []).length ? `<button class="btn block ghost" style="margin-top:10px" data-exrestore>${esc(X.back)}</button>` : ''}`, m => {
    $$('[data-ex]', m).forEach(b => b.onclick = () => { const e = expList().find(x => x.id === b.dataset.ex); if (e) expModal(e); });
    $$('[data-exadd]', m).forEach(b => b.onclick = () => { const k = +b.dataset.exadd; S.ui.day = k >= 0 ? k : 0; const e = { cat: cat || 'food', amt: null, d: k >= 0 ? k : null, memo: '' }; expModal(null, e); setTimeout(() => { const sel = document.getElementById('ex-d'); if (sel) sel.value = String(k); }, 30); });
    const rs = $('[data-exrestore]', m); if (rs) rs.onclick = () => { S.expDel = []; persist(); closeModal(); renderPanel(); expListModal(); };
  });
}
ACT.expAdd = () => expModal(); ACT.expList = () => expListModal(); ACT.expDay = v => { S.ui.day = +v; expModal(); };
function panelPlan() {
  if (!S.plan) {
    if (!S.saved.length) return `<h1 class="h1">${T.planTitle}</h1><div class="empty" style="margin-top:20px">${emptyArt('cal')}<b>${T.planEmptyH}</b>${T.planEmpty}<div style="margin-top:16px"><button class="btn" data-act="toMap">${ICONS.map}${T.exploreMap}</button></div></div>`;
    return `<h1 class="h1">${T.planTitle}</h1><div class="empty" style="margin-top:20px">${emptyArt('magic')}<b>${T.planReadyH(S.saved.length)}</b>${T.planReady}<div style="margin-top:16px"><button class="btn" data-act="genPlan">${ICONS.magic}${T.makePlan(S.saved.length)}</button></div></div>
      <div class="sec"><h3>${T.savedTitle}</h3></div><div class="list">${S.saved.map(id => placeRow(PBY[id], { sub: `${esc(rn(PBY[id].r))} · ${esc(PBY[id].shop ? pd(id) : T.cats[PBY[id].c])}` }).replace('prow sel', 'prow')).join('')}</div>`;   // 12-24 무엇을 담았는지 여기서 보고 뺄 수 있게
  }
  const P = S.plan, ds = P.days, n = ds.length, i = clamp(S.ui.day, 0, n - 1), day = ds[i], sc = scheduleDay(P, i);
  document.documentElement.style.setProperty('--lc', LINE[i % LINE.length]);
  const R = [...new Set(ds.map(d => d.r))];
  const route = R.map((r, k) => { const cnt = ds.filter(d => d.r === r).length; const tr = k ? interRegion(R[k - 1], r) : null;
    return `${tr ? `<span class="tr">${ICONS[tr.mode === 'flight' ? 'plane' : 'rail']}${F.dur(tr.ride)}</span>` : ''}<span class="rc">${esc(rn(r))}<small>${T.daysN(cnt)}</small></span>`; }).join('');
  const stale = P.sig !== planSig();
  const totals = ds.map((_, k) => scheduleDay(P, k)).reduce((a, s) => ({ cost: a.cost + s.cost, move: a.move + s.moveMin, places: a.places + s.places }), { cost: 0, move: 0, places: 0 });
  const stays = R.map(r => { const st = STAY_BY[P.stays[r]], sc2 = stayScore(st, r, S.saved), nights = ds.filter((d, k) => d.r === r && k < n - 1).length;
    const dIdx = ds.map((d, k) => d.r === r ? k + 1 : 0).filter(Boolean); 
    const ta = tripAir(), apCode = R[0] === r ? ta.arr : (R[R.length - 1] === r ? ta.dep : (REGIONS[r].air));
    const apMin = airportLeg(apCode, st, r).min;
    return `<details class="k-stay"><summary><b>${esc(rn(r))}</b><span class="nm">${esc(sn(st.id))}</span><span class="mt">${esc(tr4(st.st))}${sc2.total ? ` · ${S.lang === 'ko' ? `평균 ${sc2.avg}분` : `~${sc2.avg} min`}` : ''}</span></summary>
      <div class="k-stay-in"><label class="stsel"><span>숙소 위치 바꾸기</span><select data-stay="${r}">${STAYS.filter(s => s.r === r).map(s => `<option value="${s.id}" ${s.id === st.id ? 'selected' : ''}>${esc(sn(s.id))}</option>`).join('')}</select></label>
      <p>${T.dayRange(dIdx[0], dIdx[dIdx.length - 1])}${nights ? ` · ${nights}박` : ''} · ${T.nearN(sc2.near, sc2.total)} ${T.nearSub} · ${esc(an(apCode))}까지 ${F.dur(apMin)}</p>
      ${S.stayOv[r] ? `<p>${T.stayManual} <button class="btn sm ghost" data-act="stayAuto" data-v="${r}">${T.stayAuto}</button></p>` : ''}</div></details>`; }).join('');
  const rows = sc.rows, last = rows.length - 1;
  let tl = '';
  rows.forEach((o, k) => {
    if (o.leg && o.leg.min) tl += `<div class="seg"><span></span><span class="rl"></span><div class="sg">${ICONS[MODE_ICON[o.leg.mode]] || ''}<span><b>${modeLabel(o.leg)} ${F.dur(o.leg.min)}</b>${o.leg.km ? ` · ${o.leg.km < 1 ? Math.round(o.leg.km * 1000) + 'm' : o.leg.km.toFixed(1) + 'km'}` : ''}${o.leg.mode === 'walk' && o.leg.up >= 30 ? `<em class="wy-up">${esc(wyT().up(Math.round(o.leg.up / 5) * 5))}</em>` : ''}</span></div></div>`;
    const e = o.e, sp = !['place', 'meal'].includes(e.k), p = e.id ? PBY[e.id] : null;
    const tags = (o.flags || []).map(flagPill).join('') + (e.k === 'meal' ? `<span class="pill" style="background:#FFF1E3;color:#B5560F">${e.slot === 'dinner' ? T.dinner : T.lunch}</span>` : '');
    const sub = p ? `${esc(T.cats[p.c])} · ${F.dur(p.h * 60)}` : (e.k === 'transfer' ? `${T.mRail === modeLabel(o.leg || {}) ? '' : ''}${esc(rn(e.from))} → ${esc(rn(e.to))}` : '');
    const icon = sp ? ({ arrive: tripAir().home ? (ownCar(P.days[i].r) ? 'taxi' : 'rail') : 'plane', depart: tripAir().home ? (ownCar(P.days[i].r) ? 'taxi' : 'rail') : 'plane', transfer: (o.leg && o.leg.mode === 'flight') ? 'plane' : isOwn(o.leg) ? 'taxi' : 'rail', checkout: 'house', stay: 'house', start: 'house', end: 'house' }[e.k]) : null;
    tl += `<div class="ent ${sp ? 'sp' : ''} ${e.k === 'meal' ? 'meal' : ''} ${k === 0 ? 'first' : ''} ${k === last ? 'last' : ''}">
      <div class="tm">${slotLbl(o, rows[k - 1])}</div><div class="rl"><i>${sp ? ICONS[icon] : (o.num || '')}</i></div>
      <div class="bx">${p ? `<button class="tx" style="text-align:left" data-act="openPlace" data-v="${p.id}">` : '<div class="tx">'}<div class="nm">${o.e.k === 'arrive' && fromAsk() ? `<button type="button" class="k-from" data-act="tripFrom">${esc(FROM_T[S.lang][0])} ›</button></div><div class="sub">${esc(FROM_T[S.lang][1](an(o.e.ap)))}</div><div hidden>` : ''}${esc(entryName(o))}</div>${sub ? `<div class="sub">${sub}</div>` : ''}${p && okNow(p.id) ? `<div class="k-eok">${ICONS.check}<span${/\d:\d/.test(okTxt(p.id)) ? ' class="n"' : ''}>${esc(okTxt(p.id))}</span></div>` : ''}${p && S.course && S.course.ai && S.aiWhy && S.aiWhy[p.id] ? `<div class="ai-why"><span class="ai-b sm">AI</span>${esc(S.aiWhy[p.id])}</div>` : ''}${tags ? `<div class="tags">${tags}</div>` : ''}${p ? '</button>' : '</div>'}${p ? entPh(p) : ''}
      ${!sp ? `<button class="more" data-act="stopMenu" data-v="${e.si}" aria-label="${T.more}">${ICONS.more}</button>` : ''}</div></div>`;
  });
  const uns = P.unsched.filter(u => PBY[u.id]);
  const PT = PL_T[S.lang] || PL_T.ko, open = S.ui.dayOpen === true;   // 2026-12-14 대표: 처음부터 접어 두고 누를 때만 열기
  const dayIds = k => [...new Set(scheduleDay(P, k).rows.map(o => o.e && o.e.id && PBY[o.e.id] ? o.e.id : null).filter(Boolean))];
  const prev = k => { const r = dayIds(k).map(pn); return r.length ? r.join(' → ') : PT.free; };
  const allIds = new Set(ds.flatMap((_, k) => dayIds(k)));
  // 2026-12-23 K1: 제목·날짜는 위 머리글에 이미 있다. 여기는 떠몽이가 고른 이유와 도시 순서처럼 새로 알려 줄 것이 있을 때만
  const ai = S.course && S.course.ai, wish = ai && S.aiFor && S.aiFor.wish;
  return `<section class="k-sum${ai || R.length > 1 ? '' : ' none'}">
      <div class="k-sum-hd"><div></div></div>
      ${ai ? `<p class="k-sum-ex ai-sum"><span class="ai-b">AI</span>떠몽이(A.I)가 고른 코스${S.aiFor && S.aiFor.mbti ? ` · ${esc(S.aiFor.mbti)}` : ''}${wish ? ` · '${esc(wish)}'` : ''}${S.aiNote ? `<br><span class="ai-note">${esc(S.aiNote)}</span>` : ''}</p>` : ''}
      ${R.length > 1 ? `<div class="route">${route}</div>` : '<div class="route" hidden></div>'}
      <!--ksum-end--></section>
    ${stale ? `<div class="banner">${ICONS.info.replace('<svg ', '<svg width="20" height="20" style="flex-shrink:0" ')}<span class="grow">${T.stale}</span><button class="btn sm" data-act="genPlan">${T.replanShort}</button></div>` : ''}
    ${P.warn && P.warn.k === 'farDep' ? `<div class="banner">${ICONS.warn.replace('<svg ', '<svg width="20" height="20" style="flex-shrink:0" ')}<span class="grow">${T.farDep(rn(P.warn.r), F.dur(P.warn.min))}</span><button class="btn sm ghost" data-act="trip">${T.editTrip}</button></div>` : ''}
    <div class="k-dlist">${ds.map((d, k) => { const s2 = scheduleDay(P, k), on = k === i && open;
      return `<button class="k-dcard ${on ? 'on' : ''}" style="--c:${LINE[k % LINE.length]}" data-act="dayCard" data-v="${k}" aria-expanded="${on}"><span class="n">${k + 1}</span><span class="tx"><b>${F.date(d.date)} · ${esc(T.spots(dayIds(k).length))}${R.length > 1 ? ` · ${esc(rn(d.r))}` : ''}</b><small>${esc(prev(k))}</small></span><span class="mv">${s2.inMin ? esc(PT.move(F.dur(s2.inMin))) : ''}${(() => { const m = daySpend(P, k); return m ? `<em>${S.lang === 'ko' ? '약 ' + esc(manShort(m)).replace(/만$/, '만원') : '~' + esc(manShort(m))}</em>` : ''; })()}</span><span class="ch" aria-hidden="true">›</span></button>`
        + (on ? `<div class="k-dopen" style="--c:${LINE[k % LINE.length]}">
      <div class="dhead"><div><h2>${T.day(i + 1)} · ${esc(rn(day.r))}</h2><small>${F.date(day.date, true)} · ${T.daySumOv(dayIds(i).length, F.dur(sc.inMin))}${sc.airMin ? ` · ${esc(PT.far(F.dur(sc.airMin)))}` : ''}</small></div></div>
      <div class="routebox inline" id="rbox"></div>
      <div class="tl">${tl}</div>
      ${sendBox(rows, day)}
      <div class="dayacts"><button class="btn sm ghost" data-act="optDay" data-v="${i}">${ICONS.magic}${T.optimize}</button><button class="btn sm ghost" data-act="addStop" data-v="${i}">${ICONS.plus}${T.addStop}</button><button class="btn sm ghost" data-act="expDay" data-v="${i}">+ 이 날 경비 추가</button></div>
    </div>` : ''); }).join('')}</div>
    ${budgetFold(P)}
    ${guestLine()}
    <div class="k-nexts"><button data-act="goSend">${ICONS.pin}<span>${esc(PT.send)}</span></button><button data-act="shareTrip">${ICONS.copy}<span>${esc(PT.share)}</span></button><button data-act="planImage">${ICONS.cal || ''}<span>${esc(PT.img)}</span></button></div>
    <div class="k-replan"><button data-act="replanAsk">${esc(PT.replan)}</button></div>
    ${uns.length ? `<div class="sec"><h3>${T.unsched}</h3><small>${T.unschedSub}</small></div><div class="list">${uns.map(u => { const p = PBY[u.id]; const can = ds.some(d => d.r === p.r);
      return `<div class="prow">${cicon(p.c)}<span class="tx"><span class="nm">${esc(pn(u.id))}</span><span class="ds">${esc(rn(p.r))} · ${T.why[u.why] || ''}</span></span>${can ? `<button class="btn sm soft" data-act="placeUns" data-v="${u.id}">${T.putIn}</button>` : ''}</div>`; }).join('')}</div>` : ''}
    ${(() => { const KW = { ko: ['도착', '이동', '귀가', '출국', '숙소 '], en: ['Arrive', 'Move', 'Home', 'Depart', ''], zh: ['抵达', '移动', '返程', '出发', ''], ja: ['到着', '移動', '帰り', '出発', ''] }[S.lang] || ['Arrive', 'Move', 'Home', 'Depart', '']; const ta = tripAir(), st0 = STAY_BY[P.stays[R[0]]], stN = STAY_BY[P.stays[R[R.length - 1]]];
      const lk = m => S.lang !== 'ko' ? null : m === 'rail' ? ['https://www.letskorail.com/', '코레일'] : m === 'flight' ? null : (ta.arr === 'ICN' || ta.dep === 'ICN') && m !== 'walk' ? ['https://www.arex.or.kr/', '공항철도'] : null;
      const row = (k, from, to, L) => { const l = lk(L.mode); const body = `<span class="k">${k}</span><span class="tx"><b>${esc(from)} → ${esc(to)}</b><small>${esc(modeLabel(L))} · ${S.lang === 'ko' ? '약 ' : '~'}${F.dur(L.min)}</small></span>${l ? `<span class="go">${l[1]} ›</span>` : ''}`;
        return l ? `<a class="k-tr" href="${l[0]}" target="_blank" rel="noopener">${body}</a>` : `<div class="k-tr">${body}</div>`; };
      const MAIN = { gwangju: '광주송정역', seosan: '서산공용버스터미널', yeoju: '여주역', icheon: '이천역', cheongsong: '청송버스터미널', ulleungdo: '도동항', sancheong: '산청시외버스터미널', hapcheon: '합천시외버스터미널', jinan: '진안시외버스터미널', gokseong: '곡성역', sinan: '압해 송공항', gimhae: '김해공항', geochang: '거창시외버스터미널', hamyang: '함양시외버스터미널', goryeong: '고령시외버스터미널', yeongcheon: '영천역', cheongdo: '청도역', bonghwa: '봉화시외버스터미널', yecheon: '예천시외버스터미널', sangju: '상주종합버스터미널', gimcheon: '김천(구미)역', uiseong: '의성시외버스터미널', goesan: '괴산시외버스터미널', chungju: '충주공용버스터미널', boeun: '보은시외버스터미널', yeongdong: '영동역', okcheon: '옥천역', nonsan: '논산역', seocheon: '서천역', yesan: '예산종합터미널', dangjin: '당진버스터미널', hongseong: '홍성역', wanju: '완주 삼례읍', jeongeup: '정읍역', gimje: '김제역', imsil: '임실역', sunchang: '순창공용버스터미널', yeonggwang: '영광종합버스터미널', naju: '나주역', yeongam: '영암버스터미널', jangheung: '장흥버스터미널', goheung: '고흥공용버스터미널', gwangyang: '광양버스터미널', hwasun: '화순버스터미널', cheorwon: '신철원 버스터미널', hwacheon: '화천공영버스터미널', taebaek: '태백역', sacheon: '사천공항', changnyeong: '창녕시외버스터미널', goseong: '간성시외버스터미널', inje: '인제시외버스터미널', hongcheon: '홍천시외버스터미널', gangjin: '강진버스여객터미널', haenam: '해남종합버스터미널', wando: '완도공용버스터미널', jindo: '진도공용터미널', gochang: '고창공용버스터미널', buan: '부안종합버스터미널', muju: '무주공용버스터미널', iksan: '익산역', yeongju: '영주역', mungyeong: '점촌시외버스터미널', yeongdeok: '영덕시외버스터미널', uljin: '울진시외버스터미널', miryang: '밀양역', jinju: '진주역', samcheok: '삼척종합버스터미널', yeongwol: '영월역', hadong: '하동버스터미널', boseong: '보성시외버스터미널', yangpyeong: '양평역', donghae: '동해역', gurye: '구례구역', geoje: '거제고현버스터미널', yangyang: '양양종합여객터미널', pyeongchang: '진부(오대산)역', jeongseon: '정선공영버스터미널', taean: '태안공영버스터미널', boryeong: '대천역', gongju: '공주종합버스터미널', ganghwa: '강화버스터미널', namwon: '남원역', seoul: '서울역', busan: '부산역', gyeongju: '경주역', gangneung: '강릉역', jeonju: '전주역', yeosu: '여수엑스포역', gunsan: '군산역', mokpo: '목포역', danyang: '단양역', pohang: '포항역', sokcho: '속초고속버스터미널', daegu: '동대구역', chuncheon: '춘천역', tongyeong: '통영종합버스터미널', ulsan: '울산역', damyang: '담양공용버스터미널', gapyeong: '가평역', incheon: '인천역', andong: '안동역', namhae: '남해공용터미널', daejeon: '대전역', wonju: '원주역', cheongju: '오송역', paju: '문산역', suncheon: '순천역', suwon: '수원역', jecheon: '제천역', pocheon: '포천시외버스터미널', buyeo: '부여시외버스터미널', asan: '온양온천역', jeju: '제주공항' };
      const RAIL = { gwangju: ['용산역', 'KTX 호남선'], yeoju: ['판교역', '경강선 전철'], icheon: ['판교역', '경강선 전철'], gokseong: ['용산역', 'KTX 전라선'], yeongcheon: ['서울역', 'KTX-이음'], cheongdo: ['서울역', 'KTX 경부선'], gimcheon: ['서울역', 'KTX 경부선'], yeongdong: ['서울역', 'KTX·ITX 경부선'], okcheon: ['서울역', 'ITX·무궁화호'], nonsan: ['용산역', 'KTX 호남선'], seocheon: ['용산역', '장항선 열차'], hongseong: ['용산역', '장항선 열차'], jeongeup: ['용산역', 'KTX 호남선'], gimje: ['용산역', 'KTX 호남선'], imsil: ['용산역', 'KTX 전라선'], naju: ['용산역', 'KTX 호남선'], taebaek: ['청량리역', '태백선 열차'], iksan: ['용산역', 'KTX 호남선'], yeongju: ['청량리역', 'KTX-이음 중앙선'], miryang: ['서울역', 'KTX 경부선'], jinju: ['서울역', 'KTX 경전선'], yeongwol: ['청량리역', '태백선 열차'], yangpyeong: ['청량리역', '경의중앙선 전철'], donghae: ['청량리역', 'KTX 강릉선(동해행)'], gurye: ['용산역', 'KTX 전라선'], pyeongchang: ['서울역·청량리역', 'KTX 강릉선'], boryeong: ['용산역', '장항선 열차'], namwon: ['용산역', 'KTX 전라선'], asan: ['용산역', '장항선 열차·수도권 전철 1호선'], busan: ['서울역', 'KTX 경부선'], gyeongju: ['서울역', 'KTX 경부선'], gangneung: ['서울역·청량리역', 'KTX 강릉선'], jeonju: ['용산역', 'KTX 전라선'], yeosu: ['용산역', 'KTX 전라선'], gunsan: ['용산역', '장항선 열차'], mokpo: ['용산역', 'KTX 호남선'], danyang: ['청량리역', 'KTX-이음 중앙선'], pohang: ['서울역', 'KTX 경부선(포항행)'], daegu: ['서울역', 'KTX 경부선'], chuncheon: ['용산역·청량리역', 'ITX-청춘 경춘선'], gapyeong: ['용산역·청량리역', 'ITX-청춘 경춘선'], andong: ['청량리역', 'KTX-이음 중앙선'], daejeon: ['서울역', 'KTX 경부선'], wonju: ['청량리역', 'KTX-이음 중앙선'], cheongju: ['서울역', 'KTX 경부선'], suncheon: ['용산역', 'KTX 전라선'], jecheon: ['청량리역', 'KTX-이음 중앙선'] };
      const stTx = s => (s && s.st && s.st[0]) || '';
      const last = (r, s) => { if (!s) return []; const t = stTx(s), nm = sn(s.id);
        if (r === 'seoul' || r === 'busan') return [`지하철로 ${t.replace(' · ', '(') + (t.includes(' · ') ? ')' : '')}`];
        if (r === 'jeju') return [`렌터카 또는 택시·버스로 ${nm}`];
        if (t.startsWith('KTX') || nm === MAIN[r]) return [`${MAIN[r]} 앞 숙소`];
        return [`${MAIN[r]}에서 택시·시내버스로 ${nm}`]; };
      const fromSeoul = (r, rev) => { if (r === 'jeju') return rev ? ['제주공항 → 김포공항 항공편', '김포공항에서 지하철 5·9호선·공항철도로 시내'] : ['지하철 5·9호선·공항철도로 김포공항', '김포공항 → 제주공항 항공편'];
        const x = RAIL[r]; if (!x) return null; return rev ? [`${MAIN[r]}에서 ${x[1]}`, `${x[0].split('·')[0]} 도착`] : [`${x[0]}에서 ${x[1]}`, `${MAIN[r]} 도착`]; };
      const between = (a, b, sb) => { if (a === 'seoul') return (b === 'jeju' ? [] : [`숙소에서 지하철로 ${RAIL[b] ? RAIL[b][0].replace('·', ' 또는 ') : '역'}`]).concat(fromSeoul(b) || [], last(b, sb)); if (b === 'seoul') return [`숙소에서 ${MAIN[a]}`].concat(fromSeoul(a, true), last('seoul', sb));
        if (a === 'jeju' || b === 'jeju') return [`${MAIN[a]} → ${MAIN[b]} 항공편 (직항 여부는 예매에서 확인)`].concat(last(b, sb));
        return [`${MAIN[a]}에서 KTX·고속버스로 ${MAIN[b]} (직통이 없으면 서울·대전·동대구 환승)`].concat(last(b, sb)); };
      const toSeoulHub = (code, r) => { const need = RAIL[r] && RAIL[r][0];
        if (code === 'ICN') { if (r === 'seoul') return ['공항철도 타고 서울역' + (/홍대/.test(sn(st0.id)) ? '·홍대입구역' : '')];
          return ['공항철도 타고 서울역'].concat(need === '용산역' ? ['서울역에서 지하철 1호선으로 용산역'] : need === '서울역·청량리역' ? [] : []); }
        if (code === 'GMP') return ['지하철 5·9호선 또는 공항철도로 시내' + (r === 'seoul' ? '' : (need === '용산역' ? '(용산역)' : '(서울역)'))];
        return null; };
      const arrSteps = (code, r, s) => { const ap = AIRPORTS[code] || {};
        if (ap.cc !== 'kr') return null;
        if (code === 'CJU') return r === 'jeju' ? last('jeju', s) : null;
        if (code === 'PUS') return r === 'busan' ? ['김해경전철 타고 사상역', '사상역에서 지하철 2호선 환승'].concat(last('busan', s).map(x => x.replace('지하철로', '숙소 역:'))) : null;
        if (ap.home) { const hr = ap.r; if (hr === r) return last(r, s); if (hr === 'seoul') return fromSeoul(r).concat(last(r, s));
          if (['ICH', 'SWN'].includes(code) && r === 'seoul') return [`${an(code)}에서 지하철·광역버스로 서울 시내`].concat(last(r, s));
          if (hr) return between(hr, r, s); return [`${an(code)}에서 KTX·고속버스로 ${MAIN[r] || rn(r)} (환승이 있을 수 있어요, 노선은 예매 사이트에서 확인)`].concat(last(r, s)); }
        const h = toSeoulHub(code, r); if (!h) return null; if (r === 'seoul') return h.concat(last('seoul', s)); return h.concat(fromSeoul(r) || [], last(r, s)); };
      const depSteps = (code, r, s) => { const a = arrSteps(code, r, s); if (!a) return null;
        const ap = AIRPORTS[code] || {}; if (code === 'CJU' && r === 'jeju') return [`${sn(s.id)}에서 렌터카 또는 택시·버스로 제주공항`];
        if (r === 'seoul' && code === 'ICN') return ['숙소 근처 역에서 지하철로 서울역', '서울역에서 공항철도로 인천공항'];
        if (r === 'seoul' && code === 'GMP') return ['지하철 5·9호선 또는 공항철도로 김포공항'];
        if (ap.home && ap.r === r) return [`숙소에서 ${an(code)}`];
        const out = [`숙소에서 ${MAIN[r] || '역'}까지 이동`];
        if (['ICH', 'SWN'].includes(code) && r === 'seoul') return ['숙소 근처 역에서 지하철·광역버스로 ' + an(code)];
        if (ap.home && ap.r === 'jeju') return r === 'seoul' ? ['지하철 5·9호선·공항철도로 김포공항', '김포공항 → 제주공항 항공편'] : [`숙소에서 ${rn(r)} 가까운 공항으로 이동`, '제주공항 행 항공편 (직항 여부는 예매에서 확인)'];
        if (ap.home && r === 'jeju') return [`${sn(s.id)}에서 제주공항`, `제주공항 → ${an(code)} 가까운 공항 항공편`];
        if (ap.home) return out.concat(ap.r === 'seoul' ? fromSeoul(r, true).concat(code === 'SEL' && RAIL[r] && RAIL[r][0] === '용산역' ? ['용산역에서 지하철 1호선으로 서울역'] : []) : [`KTX·고속버스로 ${an(code)} (환승이 있을 수 있어요)`]);
        if (code === 'PUS') return r === 'busan' ? ['지하철 2호선으로 사상역', '김해경전철로 김해공항'] : null;
        const back = r === 'seoul' ? [] : (fromSeoul(r, true) || []);
        const fin = code === 'ICN' ? ['서울역에서 공항철도로 인천공항'] : ['지하철 5·9호선 또는 공항철도로 김포공항'];
        if (r === 'jeju') return out.slice(0, 0).concat([`${sn(s.id)}에서 제주공항`, `제주공항 → 김포공항 항공편`], code === 'ICN' ? ['김포공항에서 공항철도로 인천공항'] : []);
        return out.concat(back, RAIL[r] && RAIL[r][0] === '용산역' ? ['용산역에서 지하철 1호선으로 서울역'] : [], fin); };
      const rows = [];
      const row2 = (k, from, to, L, steps) => { if (isOwn(L)) return row(k, from, to, L); if (!steps || !steps.length || S.lang !== 'ko') return row(k, from, to, L);
        const l = lk(L.mode); return `<div class="k-tr k-tr2"><span class="k">${k}</span><span class="tx"><b>${esc(from)} → ${esc(to)}</b><ol class="k-st">${steps.map(x => `<li>${esc(x)}</li>`).join('')}</ol><small>약 ${F.dur(L.min)}${l ? ` · <a href="${l[0]}" target="_blank" rel="noopener">${l[1]} 예매 ›</a>` : ''}</small></span></div>`; };
      try { rows.push(row2(KW[0], an(ta.arr), `${rn(R[0])} ${KW[4]}${sn(st0.id)}`, airportLeg(ta.arr, st0, R[0]), arrSteps(ta.arr, R[0], st0))); } catch (e) {}
      R.forEach((r, k) => { if (k) { const t = interRegion(R[k - 1], r); if (t) rows.push(row2(KW[1], rn(R[k - 1]), rn(r), Object.assign({}, t, { min: t.ride || t.min }), isOv(r) || isOv(R[k - 1]) ? null : between(R[k - 1], r, STAY_BY[P.stays[r]]))); } });
      try { rows.push(row2(ta.home ? KW[2] : KW[3], `${rn(R[R.length - 1])} ${KW[4]}${sn(stN.id)}`, an(ta.dep), airportLeg(ta.dep, stN, R[R.length - 1]), depSteps(ta.dep, R[R.length - 1], stN))); } catch (e) {}
      return rows.length ? `<details class="k-trd"><summary><span class="tx"><b>${{ ko: '교통편', en: 'Getting around', zh: '交通', ja: '交通' }[S.lang] || 'Getting around'}</b></span><span class="n">${rows.length}</span></summary><div class="k-trs">${rows.join('')}</div></details>` : ''; })()}
    <div class="sec"><h3>숙소</h3><small>누르면 자세히</small></div><div class="k-stays">${stays}</div>${stayAllow(P)}
    <!-- 2026-12-14 1인 예상 경비는 위 예산·경비 상자로 합침 -->
    ${Share.button()}
    <div class="stickycta"><button class="btn block" data-act="toPrep">${ICONS.ticket}${T.toPrep}</button></div>`;
}
/* ---------- 여행 준비: 어라운드툴 계산기·가이드가 정보를 댄다 ---------- */
const PREP_CC = [['ph', /필리핀/], ['cn', /위안화|중국/], ['vn', /베트남/], ['th', /바트|태국/], ['my', /말레이시아/], ['sg', /싱가포르/], ['hk', /홍콩/], ['mo', /마카오/], ['tw', /대만/], ['gu', /괌/], ['jp', /일본|JR|Visit Japan|비짓재팬/], ['id', /발리|인도네시아/], ['xx', /영국|미국|ESTA|ETA|솅겐|유럽|호주/]];
const PREP_REG = [[/남이섬/, ['gapyeong', 'chuncheon']], [/롯데월드/, ['seoul']], [/이월드/, ['daegu']], [/소금산/, ['wonju']]];
function prepItems() {
  const pr = AROUND && AROUND.prep; if (!pr) return { mine: () => 0, tools: [], guides: [] };
  const ta = tripAir(), fit = x => x.when === 'all' || x.when === ta.cc || (x.when === 'ov' && ta.ov);
  /* 12-24 K39: 다른 나라 돈·입국 글과 다른 지역 계산기는 빼고, 우리 여행지 것은 맨 앞으로 */
  const R = S.plan ? [...new Set(S.plan.days.map(d => d.r))] : savedRegions(), ccs = R.map(r => REGIONS[r] && REGIONS[r].cc || 'kr');
  const ccOf = n => (PREP_CC.find(z => z[1].test(n)) || [])[0], regOf = n => REGION_IDS.filter(r => { const w = REGIONS[r].t[0]; return w && w.length > 1 && w !== '고성' && n.includes(w); }).concat((PREP_REG.find(z => z[0].test(n)) || [0, []])[1]);
  const mineOf = x => { const g = regOf(x.name), c = ccOf(x.name); return g.length ? g.some(r => R.includes(r)) ? 2 : c && ccs.includes(c) ? 1 : -1 : c ? ccs.includes(c) ? 1 : -1 : 0; };
  const fit0 = fit, fit2 = x => fit0(x) && (!R.length || mineOf(x) >= 0);
  const rank = x => mineOf(x) > 0 && R.length ? -mineOf(x) : x.when === ta.cc ? 0 : x.when === 'all' ? 2 : 1;
  return { mine: mineOf, tools: pr.tools.filter(fit2).sort((a, b) => rank(a) - rank(b)), guides: pr.guides.filter(fit2).sort((a, b) => rank(a) - rank(b)) };
}
const prepRow = (x, ic) => ext(x.url, `<span class="cicon sm" style="background:var(--at)">${ICONS[ic]}</span><span class="tx"><b lang="ko">${esc(x.name)}</b>${x.desc ? `<small lang="ko">${esc(x.desc.length > 46 ? x.desc.slice(0, 45) + '…' : x.desc)}</small>` : ''}</span>${ICONS.right}`, 'arow');
function prepCard(max) {
  const it = prepItems(), rows = [...it.tools.map(x => prepRow(x, 'ticket')), ...it.guides.map(x => prepRow(x, 'info'))].slice(0, max || 99);
  return rows.length ? `<div class="sec"><h3>${T.prepTitle}</h3><small>${koOnly()}</small></div><div class="around">${rows.join('')}</div>` : '';
}
function panelPrep() {
  const it = prepItems(), P = S.plan, R = P ? [...new Set(P.days.map(d => d.r))] : savedRegions();
  const keys = tripAir().ov ? ['환율', '여권', '입국', '면세'] : ['KTX', '호텔', '주유', '통행료'];
  const sc = x => { const k = keys.findIndex(w => x.name.includes(w)); return (k < 0 ? 99 : k) + (it.mine(x) > 0 ? -100 * it.mine(x) : 0); };
  const tools = it.tools.slice().sort((a, b) => sc(a) - sc(b)), top = tools.slice(0, 3), restT = tools.slice(3);
  const tIc = n => /KTX|열차|기차/.test(n) ? 'rail' : /호텔|숙소|숙박/.test(n) ? 'house' : /주유|통행료|자가용|렌터카/.test(n) ? 'taxi' : /환율|환전/.test(n) ? 'globe' : /여권|입국|항공/.test(n) ? 'plane' : 'ticket';
  const tile = x => ext(x.url, `<span class="k-pti">${ICONS[tIc(x.name)]}</span><b lang="ko">${esc(x.name)}</b>`, 'k-ptile');
  const line = (u, t) => `<a class="k-pl" href="${esc(u)}" target="_blank" rel="noopener" lang="ko">${esc(t)}</a>`;
  const mine = R.map(r => { const ar = aroundRegion(r); if (!ar) return ''; return `<div class="k-prow"><b>${esc(rn(r))}</b>${ar.trip ? line(ar.trip.url, '여행 가이드') : ''}${ar.food ? line(ar.food.url, `맛집 ${ar.food.count}곳`) : ''}</div>`; }).join('');
  /* 2026-12-23 K2: 탭 이름이 '준비물'이라 체크리스트를 맨 앞에. 카드 설명은 늘 잘려서 뺐다 */
  return `<h1 class="h1">${T.prepTitle}</h1>
    <!--chk-->
    ${spcCard()}
    ${top.length ? `<div class="sec"><h3>${{ ko: '떠나기 전 계산', en: 'Before you go (Korean)', zh: '出发前计算（韩语）', ja: '出発前の計算（韓国語）' }[S.lang] || 'Before you go'}</h3></div><div class="k-ptiles">${top.map(tile).join('')}</div>` : ''}
    ${mine ? `<div class="sec"><h3>내 여행지</h3></div><div class="k-prows">${mine}</div>` : ''}
    ${restT.length ? `<details class="k-pmore"><summary>계산기 ${restT.length}개 더 보기</summary><div>${restT.map(x => line(x.url, x.name)).join('')}</div></details>` : ''}
    ${it.guides.length ? `<details class="k-pmore"><summary>가이드 ${it.guides.length}개 더 보기</summary><div>${it.guides.map(x => line(x.url, x.name)).join('')}</div></details>` : ''}
`;
}
function afterPlanRender() {
  $$('[data-stay]', pin).forEach(s => s.onchange = () => { S.stayOv[s.dataset.stay] = s.value; regenerate(true); });
  const rb = $('#rbox');
  if (rb && !isDesk() && S.plan) { const tmp = Map2D.host; Map2D.mount(rb); Map2D.showRoute(S.plan, clamp(S.ui.day, 0, S.plan.days.length - 1), { top: 24 }); if (tmp && tmp !== rb) { /* stage map remounts on map tab */ } }
}
function regenerate(keepDay) {
  const prev = S.ui.day; S.plan = generatePlan(); S.ui.day = keepDay ? clamp(prev, 0, S.plan ? S.plan.days.length - 1 : 0) : 0; persist();
  renderAll(); toast(T.planned);
}

/* ---------- 어라운드툴 추천 코스: 여행 가이드 일정을 그대로 담는다 ---------- */
function courseCards(r) {
  const cs = ((aroundRegion(r) || {}).courses || []).filter(c => c.days.some(d => d.ids.some(id => PBY[id])));
  if (!cs.length) return '';
  return `<div class="sec"><h3>${T.coursesTitle}</h3><small>${T.coursesSub}</small></div><div class="crs">${cs.map((c, k) => `<div class="crs-c">
    <div class="crs-h"><b lang="ko">${esc(c.t.replace(/\s*—.*$/, ''))}</b>${c.t.includes('—') ? `<small lang="ko">${esc(c.t.replace(/^.*?—\s*/, ''))}</small>` : ''}</div>
    <ol class="crs-d">${c.days.map((d, i) => `<li style="--lc:${LINE[i % LINE.length]}"><span class="n">${i + 1}</span><span class="s">${d.ids.filter(id => PBY[id]).map(id => esc(pn(id))).join(' → ') || `<em lang="ko">${esc(d.t)}</em>`}</span></li>`).join('')}</ol>
    <div class="crs-a"><button class="btn sm" data-act="loadCourse" data-v="${r}:${k}">${ICONS.magic}${T.courseLoad}</button>${c.url ? ext(c.url, T.courseOpen, 'btn sm ghost') : ''}</div></div>`).join('')}</div>`;
}
/* 12-24 K37: 추천 코스의 날들. 밤에 도착하는 코스(late: 3박 5일)는 첫날을 비워 두고 도착 22시·출국 23시로 */
function crsDays(c) { const D = c.days.map(d => d.ids.filter(id => PBY[id])); return D.filter((d, i) => d.length || (c.late && !i)); }
function lateOff(t) { if (!t || !t.late) return; delete t.late; if (t.arrT === 22 && t.depT === 23) { t.arrT = t.kind === 'kr' ? 8 : 10; t.depT = t.kind === 'kr' ? 21 : 19; } }
function crsLate(c) { lateOff(S.trip); if (c.late) { S.trip.arrT = 22; S.trip.depT = 23; S.trip.late = c.n; } }
/* 밤에 떠나 새벽에 닿는 여행은 '3박 5일'로 부른다. 날수를 바꾸면 보통 이름으로 */
function nn(n, t) { t = t || S.trip; const s = F.nights(n); return t && t.late === n && S.lang !== 'en' ? s.replace(/\d+(?=[일天日]$)/, String(n + 1)) : s; }
function loadCourse(v) {
  const [r, k] = v.split(':'), c = ((aroundRegion(r) || {}).courses || []).filter(c => c.days.some(d => d.ids.some(id => PBY[id])))[+k]; if (!c) return;
  const days = crsDays(c), ids = days.flat(); crsLate(c);   // 장소가 없는 날은 빼고 날짜 수를 맞춘다 (2026-12-05)
  S.saved = [...S.saved.filter(id => PBY[id].r !== r), ...ids]; savedRegions();
  if (S.order.length === 1) S.trip.end = addDays(S.trip.start, days.length - 1);
  S.course = { r, days }; S.plan = generatePlan(); S.ui.day = 0;
  let grown = c.n ? 0 : v3CourseFit();
  /* 2026-12-24 대표: 시간이 모자란다고 코스의 명소를 빼지 않고 글에 적힌 순서·날짜 그대로 담는다(12-22 결정과 같게). 그날 쉬는 곳만 '못 넣은 곳'으로 남긴다 */
  if (S.order.length === 1 && S.plan.unsched.some(u => u.why !== 'closed' && ids.includes(u.id))) { grown = 0; S.trip.end = addDays(S.trip.start, days.length - 1); S.course = { r, days, exact: true, shut: true }; S.plan = generatePlan(); }
  persist(); track('klink_course', { region: r }); go('plan');   /* 12-23 L2 */
  const inP = new Set(S.plan.days.flatMap(d => d.stops.map(x => x.id))), put = ids.filter(id => inP.has(id)).length;
  toast(S.lang !== 'ko' ? T.courseLoaded(ids.length) : put < ids.length ? `코스 ${ids.length}곳 중 ${put}곳을 일정에 넣었어요` : grown ? `오가는 길이 길어 ${F.nights(grown)}로 잡고 ${ids.length}곳을 모두 담았어요` : T.courseLoaded(ids.length));
}

/* 2026-12-18 MBTI 여행 성향 테스트에서 받은 떠몽이 일정을 담고, K링크 일정 엔진으로 교통·숙소·경비까지 다시 계산한다 */
function loadMbtiPlan(o) {
  const ids = o.days.flat();
  S.saved = [...S.saved.filter(id => PBY[id].r !== o.r), ...ids]; savedRegions();
  if (S.order.length === 1) S.trip.end = addDays(S.trip.start, o.days.length - 1);
  if (o.ppl >= 1 && o.ppl <= 8) S.trip.people = o.ppl;
  S.course = { r: o.r, days: o.days, exact: true }; S.plan = generatePlan();   /* exact: 카드·테스트 결과에 보인 코스 그대로 담는다 (12-23) */ S.ui.day = 0; S.seenIntro = true; persist();
  track('klink_mbti', { region: o.r, mbti: o.mbti }); go('plan'); toast(`일정 ${ids.length}곳을 담았어요`);
}

/* ---------- 일정 텍스트 ---------- */
function itineraryText() {
  const P = S.plan, L = [];
  const ds = P.days; L.push(`${T.brand} · ${F.date(ds[0].date)}–${F.date(ds[ds.length - 1].date)} (${F.nights(ds.length)})`);
  ds.forEach((d, i) => { L.push(''); L.push(`[${T.day(i + 1)} · ${F.date(d.date, true)} · ${rn(d.r)}]`);
    { let prev = null; scheduleDay(P, i).rows.forEach(o => { if (['start', 'end'].includes(o.e.k)) return; const lb = slotLbl(o, prev); prev = o; L.push(`${lb ? `[${lb}] ` : '    '}${entryName(o)}`); }); } });
  L.push(''); [...new Set(ds.map(d => d.r))].forEach(r => L.push(`${T.staysTitle}: ${rn(r)} ${sn(P.stays[r])}`));
  return L.join('\n');
}
/* ---------- actions (views) ---------- */
Object.assign(ACT, {
  toMap: () => go('map'), toPlanTab: () => go('plan'), toPrep: () => go('prep'), loadCourse: v => loadCourse(v), trip: v => openTrip(v),
  ordUp: v => { const o = tripOrder(), k = o.indexOf(v); if (k > 0) { [o[k - 1], o[k]] = [o[k], o[k - 1]]; S.order = o; S.orderManual = true; persist(); renderPanel(); } },
  ordDown: v => { const o = tripOrder(), k = o.indexOf(v); if (k >= 0 && k < o.length - 1) { [o[k + 1], o[k]] = [o[k], o[k + 1]]; S.order = o; S.orderManual = true; persist(); renderPanel(); } },
  ordAuto: () => { S.orderManual = false; persist(); renderPanel(); },
  genPlan: () => { if (S.ui.tab === 'saved' && S.plan && S.plan.sig === planSig()) { go('plan'); return; } const fitN = v3AutoDays(); S.plan = generatePlan(); S.ui.day = 0; S.ui.dayOpen = false; persist(); track('klink_plan', { places: S.saved.length }); go('plan'); toast(fitN && S.lang === 'ko' ? `담은 곳과 오가는 길에 맞춰 ${F.nights(fitN)}로 잡았어요 · 날짜를 누르면 바꿀 수 있어요` : T.planned); },
  day: v => { S.ui.day = +v; S.ui.dayOpen = true; persist(); renderPanel(); if (isDesk()) renderStage(); },
  dayCard: v => { const k = +v, was = S.ui.day === k && S.ui.dayOpen === true; S.ui.day = k; S.ui.dayOpen = !was; persist(); renderPanel(); if (isDesk()) renderStage();
    track('klink_day_card', { open: !was }); if (!was) setTimeout(() => { const c = document.querySelector(`.k-dcard[data-v="${k}"]`); if (c && c.scrollIntoView) c.scrollIntoView({ block: 'start', behavior: 'smooth' }); }, 60); },
  goSend: () => { if (S.ui.dayOpen !== true) { S.ui.dayOpen = true; persist(); renderPanel(); } setTimeout(() => { const b = document.querySelector('.k-send'); if (b && b.scrollIntoView) b.scrollIntoView({ block: 'center', behavior: 'smooth' }); }, 60); track('klink_next', { a: 'send' }); },
  replanAsk: () => { if (confirm((PL_T[S.lang] || PL_T.ko).replanQ)) ACT.genPlan(); },
  openPlace: v => selectPlace(v),
  stopMenu: (v, el) => { const i = S.ui.day, si = +v, st = S.plan.days[i].stops, e = st[si];
    const others = S.plan.days.map((d, k) => ({ d, k })).filter(x => x.k !== i && x.d.r === S.plan.days[i].r);
    const items = [{ icon: 'up', label: T.mUp, disabled: si === 0, fn: () => { Plan.move(i, si, -1); renderPanel(); if (isDesk()) renderStage(); } },
      { icon: 'down', label: T.mDown, disabled: si === st.length - 1, fn: () => { Plan.move(i, si, 1); renderPanel(); if (isDesk()) renderStage(); } }];
    if (e.k === 'meal') items.push({ icon: 'swap', label: T.mSwap, fn: () => { if (!Plan.swapMeal(i, si)) toast(T.noOther); renderPanel(); if (isDesk()) renderStage(); } });
    const pp = e.id ? PBY[e.id] : null, shutHere = pp && !openOn(pp, S.plan.days[i].date);   // 휴무일이면 영업하는 날을 먼저 (2026-12-05)
    if (shutHere) others.sort((a, b) => openOn(pp, b.d.date) - openOn(pp, a.d.date));
    others.forEach(x => items.push({ icon: 'move', label: T.mMoveTo(x.k + 1) + (shutHere && openOn(pp, x.d.date) ? ' ✓' : ''), fn: () => { Plan.moveTo(i, si, x.k); toast(T.movedTo(x.k + 1)); renderPanel(); if (isDesk()) renderStage(); } }));
    if (e.id) items.push({ icon: 'taxi', label: T.taxiCard, fn: () => openTaxi(e.id) });
    if (e.id) { const q = PBY[e.id], t = NAV_T[S.lang] || NAV_T.en, nm = encodeURIComponent((q.n && (q.n.ko || q.n.en)) || ''), ll = `${q.lat},${q.lng}`;   // 길찾기 (2026-12-05)
      const u = isOv(q.r) ? `https://www.google.com/maps/dir/?api=1&destination=${ll}` : `https://map.kakao.com/link/to/${nm},${ll}`;
      items.push({ icon: 'pin', label: isOv(q.r) ? t[3] : t[2], fn: () => { track('klink_nav', { app: isOv(q.r) ? 'google' : 'kakao', from: 'plan' }); window.open(u, '_blank', 'noopener'); } }); }
    items.push('-', { icon: 'trash', label: T.mRemove, danger: true, fn: () => { const back = undoSnap(), nm = e.id ? pn(e.id) : ''; Plan.remove(i, si); undoBar(({ ko: x => `${x ? x + ' · ' : ''}일정에서 뺐어요`, en: x => `Removed ${x}`, zh: x => `已移除 ${x}`, ja: x => `${x} を外しました` }[S.lang] || (x => `Removed ${x}`))(nm), back); renderPanel(); if (isDesk()) renderStage(); } });
    openMenu(el, items); },
  optDay: v => { Plan.optimize(+v); toast(T.optimized); renderPanel(); if (isDesk()) renderStage(); },
  addStop: v => addStopModal(+v),
  placeUns: (v, el) => { const p = PBY[v]; openMenu(el, S.plan.days.map((d, k) => ({ d, k })).filter(x => x.d.r === p.r).map(x => ({ icon: 'cal', label: `${T.day(x.k + 1)} · ${F.date(x.d.date)}`, fn: () => { Plan.add(v, x.k); toast(T.addedDay(x.k + 1)); S.ui.day = x.k; renderPanel(); if (isDesk()) renderStage(); } }))); },
  stayAuto: v => { delete S.stayOv[v]; regenerate(true); },
  copyTxt: async () => { const txt = itineraryText(); try { await navigator.clipboard.writeText(txt); toast(T.copied); } catch (e) {
      openModal(`<h3>${T.copyTxt}</h3><textarea class="txtin" style="height:300px;margin-top:12px" readonly>${esc(txt)}</textarea><button class="btn block ink" style="margin-top:12px" data-close>${T.close}</button>`); } },
});
const _renderPanel0 = renderPanel;
renderPanel = function () { _renderPanel0(); if (S.ui.tab === 'plan') afterPlanRender(); };

/* 2026-12-14 지도 앱으로 보내기 (17:20 티맵 목적지 안 넘어옴 → 안드로이드·아이폰 공통 goalname/goalx/goaly + referrer, 예전 rGo 값도 함께): 국내 일정의 그날 장소를 순서대로 네이버 지도(경유지 최대 5 → 한 번에 7곳, 넘으면 나눔)·티맵(한 곳씩)으로 연다.
   휴대폰에서만 앱이 열린다. 앱이 없으면 스토어로 보낸다. 근거: 네이버 지도 URL Scheme 공식 문서(경유지 v1~v5). */
const SEND_T = {
  ko: { h: '지도 앱으로 보내기', sub: n => `이 날 장소 ${n}곳을 순서대로 열어요`, nv: '네이버 지도로 동선 열기', part: (a, b) => `${a}–${b}번째`, tm: '티맵으로 한 곳씩 길안내', pc: '휴대폰에서 누르면 네이버 지도·티맵 앱으로 바로 열려요.' },
  en: { h: 'Send to a map app', sub: n => `Open today's ${n} stops in order`, nv: 'Open route in Naver Map', part: (a, b) => `Stops ${a}–${b}`, tm: 'TMAP turn-by-turn, one stop at a time', pc: 'Tap on your phone to open Naver Map or TMAP.' },
  zh: { h: '发送到地图应用', sub: n => `按顺序打开当天 ${n} 个地点`, nv: '用 Naver 地图打开路线', part: (a, b) => `第 ${a}–${b} 个`, tm: '用 TMAP 逐个导航', pc: '在手机上点击即可打开 Naver 地图或 TMAP。' },
  ja: { h: '地図アプリに送る', sub: n => `この日の ${n} か所を順番に開きます`, nv: 'NAVER地図でルートを開く', part: (a, b) => `${a}〜${b}番目`, tm: 'TMAPで1か所ずつ案内', pc: 'スマホでタップするとNAVER地図・TMAPが開きます。' }
};
const SEND_PHONE = () => /Android|iPhone|iPad|iPod/i.test(navigator.userAgent || '');
const SEND_AND = () => /Android/i.test(navigator.userAgent || '');
function sendOpen(scheme, pkg, store) {   // scheme: nmap://... / tmap://...
  if (SEND_AND()) {   // 안드로이드: 티맵은 goal 값만(예전 rGo 값이 섞이면 목적지가 비는 경우 대비), 앱이 없으면 플레이 스토어
    if (scheme.startsWith('tmap:')) scheme = scheme.replace(/&rGo(Name|X|Y)=[^&]*/g, '');
    const [sc, rest] = scheme.split('://'); location.href = `intent://${rest}#Intent;scheme=${sc};package=${pkg};S.browser_fallback_url=${encodeURIComponent('https://play.google.com/store/apps/details?id=' + pkg)};end`; return; }
  const t0 = Date.now(); location.href = scheme;
  setTimeout(() => { if (!document.hidden && Date.now() - t0 < 2500) location.href = store; }, 1600);   // 앱이 없으면 앱스토어
}
/* 2026-12-14 해외 일정: 구글 지도 길찾기 URL(공식 Maps URLs, api=1). 휴대폰 브라우저는 경유지 최대 3 → 한 번에 5곳, 넘으면 이어서 나눔. 이동 수단은 구글 지도에서 고른다. */
const GSEND_T = {
  ko: { h: '구글 지도로 보내기', sub: n => `이 날 장소 ${n}곳을 순서대로 열어요`, g: '구글 지도로 동선 열기', one: '구글 지도에서 보기' },
  en: { h: 'Send to Google Maps', sub: n => `Open today's ${n} stops in order`, g: 'Open route in Google Maps', one: 'View in Google Maps' },
  zh: { h: '发送到 Google 地图', sub: n => `按顺序打开当天 ${n} 个地点`, g: '用 Google 地图打开路线', one: '在 Google 地图中查看' },
  ja: { h: 'Googleマップに送る', sub: n => `この日の ${n} か所を順番に開きます`, g: 'Googleマップでルートを開く', one: 'Googleマップで見る' }
};
function gsendBox(pts) {
  const t = GSEND_T[S.lang] || GSEND_T.en, tp = SEND_T[S.lang] || SEND_T.en, ll = p => `${p.lat},${p.lng}`;
  const chunks = []; for (let a = 0; a < pts.length; a += 4) { const c = pts.slice(a, a + 5); if (c.length > 1 || !chunks.length) chunks.push([a, c]); if (a + 5 >= pts.length) break; }
  const btn = ([a, c]) => {
    const url = c.length === 1 ? `https://www.google.com/maps/search/?api=1&query=${ll(c[0])}`
      : `https://www.google.com/maps/dir/?api=1&origin=${ll(c[0])}&destination=${ll(c[c.length - 1])}` + (c.length > 2 ? `&waypoints=${encodeURIComponent(c.slice(1, -1).map(ll).join('|'))}` : '');
    return `<a class="k-send-nv k-send-g" href="${esc(url)}" target="_blank" rel="noopener" data-gsend="1"><span class="k-send-ic g">${ICONS.pin}</span><span class="tx"><b>${esc(c.length === 1 ? t.one : t.g)}</b>${chunks.length > 1 ? `<small>${esc(tp.part(a + 1, a + c.length))}</small>` : ''}</span><span class="ar">›</span></a>`;
  };
  return `<section class="k-send">
    <div class="k-send-h"><b>${esc(t.h)}</b><small>${esc(t.sub(pts.length))}</small></div>
    <div class="k-send-nvs">${chunks.map(btn).join('')}</div>
  </section>`;
}
function sendBox(rows, day) {
  if (!day) return '';
  if (isOv(day.r)) {
    const gp = rows.map(o => o.e && o.e.id ? PBY[o.e.id] : null).filter(Boolean).filter((p, k, a) => a.findIndex(q => q.id === p.id) === k);
    return gp.length ? gsendBox(gp) : '';
  }
  const pts = rows.map(o => o.e && o.e.id ? PBY[o.e.id] : null).filter(Boolean).filter((p, k, a) => a.findIndex(q => q.id === p.id) === k);
  if (!pts.length) return '';
  const t = SEND_T[S.lang] || SEND_T.en, nm = p => (p.n.ko || p.n.en || '').slice(0, 40);
  const chunks = []; for (let a = 0; a < pts.length; a += 6) { const c = pts.slice(a, a + 7); if (c.length > 1 || !chunks.length) chunks.push([a, c]); if (a + 7 >= pts.length) break; }
  const nv = ([a, c]) => {
    const q = [], s0 = c[0], d0 = c[c.length - 1];
    if (c.length > 1) q.push(`slat=${s0.lat}&slng=${s0.lng}&sname=${encodeURIComponent(nm(s0))}`);
    q.push(`dlat=${d0.lat}&dlng=${d0.lng}&dname=${encodeURIComponent(nm(d0))}`);
    c.slice(1, -1).forEach((p, k) => q.push(`v${k + 1}lat=${p.lat}&v${k + 1}lng=${p.lng}&v${k + 1}name=${encodeURIComponent(nm(p))}`));
    const url = `nmap://route/car?${q.join('&')}&appname=www.aroundtool.com`;
    return `<button class="k-send-nv" data-send="nv" data-u="${esc(url)}"><span class="k-send-ic nv">${ICONS.pin}</span><span class="tx"><b>${esc(t.nv)}</b>${chunks.length > 1 ? `<small>${esc(t.part(a + 1, a + c.length))}</small>` : ''}</span><span class="ar">›</span></button>`;
  };
  const tm = pts.map((p, k) => `<button class="k-send-tm" data-send="tm" data-u="${esc(`tmap://route?referrer=com.skt.Tmap&goalname=${encodeURIComponent(nm(p))}&goalx=${p.lng}&goaly=${p.lat}&rGoName=${encodeURIComponent(nm(p))}&rGoX=${p.lng}&rGoY=${p.lat}`)}"><i>${k + 1}</i><span>${esc(pn(p.id))}</span></button>`).join('');
  return `<section class="k-send">
    <div class="k-send-h"><b>${esc(t.h)}</b><small>${esc(t.sub(pts.length))}</small></div>
    <div class="k-send-nvs">${chunks.map(nv).join('')}</div>
    <div class="k-send-tmh"><span class="k-send-ic tm">${ICONS.pin}</span><b>${esc(t.tm)}</b></div>
    <div class="k-send-tms">${tm}</div>
    ${SEND_PHONE() ? '' : `<p class="k-send-pc">${esc(t.pc)}</p>`}
  </section>`;
}
document.addEventListener('click', e => {
  const g = e.target.closest && e.target.closest('[data-gsend]'); if (g) { try { track('klink_send', { app: 'gm' }); } catch (x) {} return; }
  const b = e.target.closest && e.target.closest('[data-send]'); if (!b) return;
  e.preventDefault(); e.stopPropagation();
  const k = b.dataset.send; try { track('klink_send', { app: k }); } catch (x) {}
  if (!SEND_PHONE()) { toast((SEND_T[S.lang] || SEND_T.en).pc); return; }
  if (k === 'nv') sendOpen(b.dataset.u, 'com.nhn.android.nmap', 'https://apps.apple.com/kr/app/id311867728');
  else sendOpen(b.dataset.u, 'com.skt.tmap.ku', 'https://apps.apple.com/kr/app/id431589174');
}, true);
