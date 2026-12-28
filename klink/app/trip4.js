'use strict';
/* =========================================================
   2026-12-28 대표 컨펌(15시) — C12 실제 여는 시간 · K99 긴 여행 떠몽이 · K100 떠몽이가 쉴 때 · K101 나이별 입장료 ·
   K102 교통패스 · K103 배와 물때 · K104 산은 해 지기 전에 · K105 파일로 간직 · K106 먼저 예약할 곳
   장소 자료: 묶을 때 tools/hours_sync.py 가 화면의 운영 시간을 일정 값(o·hs·closed·cn·cx)으로 옮기고 build/flags.json(배·물때·산·예약)을 붙인다.
   모르는 값은 '확인 필요'. 예약·결제 버튼은 두지 않고 공식 안내 주소만 둔다.
   ========================================================= */
const T4 = {
  ko: { bkH: '먼저 예약할 곳', must: '꼭 예약', rec: '예약하면 편해요', from: (n, d) => `${n}일 전${d ? `(${d})` : ''}부터 열려요`, go: d => `가는 날 ${d}`,
    ship: '배 시간 먼저', tide: '물때 먼저', shipS: '돌아오는 배 시간부터 확인하세요', tideS: '바닷길 열리는 시간이 날마다 달라요', shipL: '여객선 시간표', tideL: '바다 갈라짐 시간표', set: '시간 정하기', at: t => `${t}로 정했어요`, off: '공식 안내',
    kid: '아이', sen: '65세 이상', ageB: '아이·어르신이 함께 가요', ageN: n => `나이별 요금을 모르는 ${n}곳은 어른 요금으로 셈했어요`,
    ps: '교통패스가 이득일까요?', psR: n => `하루에 가장 많이 타는 날이 ${n}번이에요`, psY: '패스가 이득이에요', psN: '한 번씩 내는 게 나아요', psQ: '타는 구간에 따라 달라요', psP: (nm, p, k) => `${nm} ${p} · 하루 ${k}번부터 이득`, psM: '자세히', psC: d => `요금 ${d} 확인`,
    fS: '파일로 저장', fO: '저장한 여행 파일 열기', fD: '여행을 파일로 저장했어요', fBad: '여행 파일이 아니에요', fMis: n => `지금은 없는 장소 ${n}곳은 뺐어요`, fOk: '파일의 여행을 열었어요',
    rest: '떠몽이가 쉬는 중이라 어라운드툴 장소 자료로 골랐어요', long: (a, b) => `떠몽이가 코스를 고르고 있어요 (${a}/${b})`, few: n => `이 지역은 ${n}일 치까지 채웠어요` },
  en: { bkH: 'Book these first', must: 'Booking required', rec: 'Booking helps', from: (n, d) => `Opens ${n} days before${d ? ` (${d})` : ''}`, go: d => `Your visit: ${d}`,
    ship: 'Check ferry times', tide: 'Check the tide', shipS: 'Check the last boat back first', tideS: 'The sea path opens at a different time each day', shipL: 'Ferry timetable', tideL: 'Sea-parting timetable', set: 'Set a time', at: t => `Set for ${t}`, off: 'Official info',
    kid: 'Children', sen: 'Aged 65+', ageB: 'Travelling with children or seniors', ageN: n => `${n} place(s) without age-based fees are counted at the adult price`,
    ps: 'Is a transit pass worth it?', psR: n => `Your busiest day has ${n} rides`, psY: 'The pass is cheaper', psN: 'Single tickets are cheaper', psQ: 'Depends on your route', psP: (nm, p, k) => `${nm} ${p} · worth it from ${k} rides a day`, psM: 'Details', psC: d => `Fares checked ${d}`,
    fS: 'Save as file', fO: 'Open a saved trip file', fD: 'Trip saved as a file', fBad: 'This is not a trip file', fMis: n => `${n} place(s) no longer available were removed`, fOk: 'Trip opened from file', rest: '', long: () => '', few: () => '' },
  zh: { bkH: '需要先预约', must: '必须预约', rec: '建议预约', from: (n, d) => `提前${n}天开放${d ? `（${d}）` : ''}`, go: d => `到访日 ${d}`,
    ship: '先确认船班', tide: '先确认潮汐', shipS: '请先确认返程船班', tideS: '海路开放时间每天不同', shipL: '客船时刻表', tideL: '海路开放时刻表', set: '设定时间', at: t => `已定 ${t}`, off: '官方信息',
    kid: '儿童', sen: '65岁以上', ageB: '有儿童或长者同行', ageN: n => `${n}处没有分年龄票价，按成人票计算`,
    ps: '交通通票划算吗？', psR: n => `乘坐最多的一天为${n}次`, psY: '买通票更划算', psN: '单次购票更划算', psQ: '视路线而定', psP: (nm, p, k) => `${nm} ${p} · 每天${k}次起划算`, psM: '详情', psC: d => `票价确认于${d}`,
    fS: '保存为文件', fO: '打开已保存的行程文件', fD: '行程已保存为文件', fBad: '这不是行程文件', fMis: n => `已移除${n}个不存在的地点`, fOk: '已从文件打开行程', rest: '', long: () => '', few: () => '' },
  ja: { bkH: '先に予約する所', must: '要予約', rec: '予約がおすすめ', from: (n, d) => `${n}日前${d ? `(${d})` : ''}から受付`, go: d => `行く日 ${d}`,
    ship: '船の時間を先に', tide: '潮の時間を先に', shipS: '帰りの船の時間から確認してください', tideS: '海の道が開く時間は毎日変わります', shipL: '旅客船の時刻表', tideL: '海割れの時刻表', set: '時間を決める', at: t => `${t}に決めました`, off: '公式案内',
    kid: '子ども', sen: '65歳以上', ageB: '子ども・シニアが一緒', ageN: n => `年齢別料金が分からない${n}か所は大人料金で計算しました`,
    ps: '交通パスはお得？', psR: n => `いちばん多い日は${n}回乗ります`, psY: 'パスがお得です', psN: '1回ずつ払う方がお得です', psQ: '区間によって変わります', psP: (nm, p, k) => `${nm} ${p} · 1日${k}回からお得`, psM: '詳しく', psC: d => `料金 ${d} 確認`,
    fS: 'ファイルに保存', fO: '保存した旅行ファイルを開く', fD: '旅行をファイルに保存しました', fBad: '旅行ファイルではありません', fMis: n => `今はない場所${n}か所を外しました`, fOk: 'ファイルの旅行を開きました', rest: '', long: () => '', few: () => '' } };
const t4 = () => T4[S.lang] || T4.en;

/* ---------- C12·K104 여는 시간: 달마다 다른 곳은 여행 달의 시간으로, 산은 해 뜬 뒤 들어가 해 지기 30분 전에 끝나게 ---------- */
const HS0 = new Map(); let HS_K = '';
function hsSync() {
  const nd = noDate(S.trip), d = S.trip.start, k = `${nd ? 'n' : ''}${d.slice(0, 7)}:${PLACES.length}`; if (k === HS_K) return; HS_K = k; const m = +d.slice(5, 7);
  PLACES.forEach(p => { if (!p.hs && !p.mt) return; if (!HS0.has(p.id)) HS0.set(p.id, p.o.slice()); let o = HS0.get(p.id); const h = (p.hs || []).find(x => x[0].includes(m)); if (h) o = [h[1], h[2]];
    if (p.mt && o[0] <= 1 && o[1] >= 23) { const s = sunOf(p, d); o = s ? [Math.ceil(s.rise * 2) / 2, Math.floor((s.set - .5) * 4) / 4] : [7.5, 17]; }
    p.o = o; });
}
{ const _g = generatePlan; generatePlan = function () { hsSync(); return _g.apply(this, arguments); };
  const _w = withTrip; withTrip = function () { try { return _w.apply(this, arguments); } finally { hsSync(); } };
  const _r = renderPanel; renderPanel = function () { hsSync(); return _r.apply(this, arguments); }; }

/* ---------- K103 배와 물때 · K106 예약: 일정과 장소 화면, '떠나기 전 확인'에 같은 말로 ---------- */
const TR_URL = { s: 'https://island.theksa.co.kr/', t: 'https://www.khoa.go.kr/' };
const trKind = p => !p || !p.tr ? '' : p.tr === 't' ? 't' : 's';
const trTxt = p => trKind(p) ? t4()[trKind(p) === 't' ? 'tide' : 'ship'] : '';
const trLink = p => isOv(p.r) ? null : trKind(p) === 't' ? [t4().tideL, TR_URL.t] : [t4().shipL, TR_URL.s];
const bkPart = p => { const L = p.bk && p.bk[2]; return L ? L[{ ko: 0, en: 1, zh: 2, ja: 3 }[S.lang] || 0] : ''; };
const bkTxt = p => !p || !p.bk ? '' : `${bkPart(p) ? bkPart(p) + ' ' : ''}${p.bk[0] === 'm' ? t4().must : t4().rec}`;
{ const _s = scheduleDay; scheduleDay = function () { const r = _s.apply(this, arguments); r.rows.forEach(o => { const p = o.e.id && o.e.at == null && PBY[o.e.id]; if (p && p.tr) o.flags.push([trKind(p) === 't' ? 'tide' : 'ship']); }); return r; };
  const _f = flagPill; flagPill = function (f) { return f[0] === 'ship' || f[0] === 'tide' ? `<span class="pill warn">${esc(t4()[f[0]])}</span>` : _f.apply(this, arguments); };
  const _d = placeDetail2; placeDetail2 = function (id) { const h = _d.apply(this, arguments), p = PBY[id]; if (!p || (!p.tr && !p.bk)) return h; const t = t4(), L = [], sr = factSrc(spotOf(id).s);
    if (p.bk) L.push(`<li><b>${esc(bkTxt(p))}</b>${p.bk[1] ? `<span>${esc(t.from(p.bk[1]))}</span>` : ''}</li>`);
    if (p.tr) { const u = trLink(p); L.push(`<li><b>${esc(trTxt(p))}</b><span>${esc(trKind(p) === 't' ? t.tideS : t.shipS)}</span>${u ? `<a href="${u[1]}" target="_blank" rel="noopener">${esc(u[0])} ›</a>` : ''}</li>`); }
    const box = `<ul class="t4-need">${L.join('')}</ul>`; return /<p class="p2-one">[\s\S]*?<\/p>/.test(h) ? h.replace(/(<p class="p2-one">[\s\S]*?<\/p>)/, `$1${box}`) : h.replace(/(<p class="pdx-one"[^>]*>[\s\S]*?<\/p>)/, `$1${box}`); }; }
function needList(P) { const seen = new Set(), L = []; (P ? P.days : []).forEach((d, i) => d.stops.forEach((s, si) => { const p = s.id && PBY[s.id]; if (!p || seen.has(p.id) || (!p.bk && !p.tr)) return; seen.add(p.id); L.push({ i, si, p, at: s.at, date: d.date }); })); return L.sort((a, b) => ((b.p.bk && b.p.bk[0] === 'm') || 0) - ((a.p.bk && a.p.bk[0] === 'm') || 0) || a.i - b.i); }
function needBox(P) { const L = needList(P), t = t4(), nd = noDate(S.trip); if (!L.length) return '';
  return `<section class="t4-nb"><h3>${esc(t.bkH)}</h3><ul>${L.map(x => { const p = x.p, sr = factSrc(spotOf(p.id).s), u = p.tr ? trLink(p) : null, a = u || (sr ? [t.off, sr[1]] : null), n = p.bk && p.bk[1];
    return `<li><span class="tx"><b>${esc(pn(p.id))}</b><small>${esc([nd ? T.day(x.i + 1) : F.date(x.date), bkTxt(p), trTxt(p)].filter(Boolean).join(' · '))}</small>${n ? `<small>${esc(t.from(n, nd ? '' : F.date(addDays(x.date, -n))))}</small>` : ''}</span><span class="ac">${p.tr ? `<button type="button" class="btn sm ghost" data-act="fixAt" data-v="${x.i}:${x.si}">${esc(x.at != null ? t.at(hm(x.at)) : t.set)}</button>` : ''}${a ? `<a class="btn sm ghost" href="${esc(a[1])}" target="_blank" rel="noopener">${esc(a[0])}</a>` : ''}</span></li>`; }).join('')}</ul></section>`; }
{ const _p = panelPrep; panelPrep = function () { const h = _p.apply(this, arguments), P = S.plan; if (!P) return h; const b = needBox(P); if (!b) return h; loadSpots([...new Set(P.days.map(d => d.r))]).then(() => { const o = document.querySelector('.t4-nb'); if (o && !o.dataset.ok) { o.outerHTML = needBox(P); const q = document.querySelector('.t4-nb'); if (q) q.dataset.ok = 1; } }).catch(() => {}); return /<h1[^>]*>[\s\S]*?<\/h1>/.test(h) ? h.replace(/(<h1[^>]*>[\s\S]*?<\/h1>)/, (m, x) => x + b) : b + h; }; }

/* ---------- K101 나이별 입장료: 인원 가운데 아이·65세 이상 수를 적으면 그 요금으로. 모르면 어른 요금 ---------- */
const ageN = () => { const n = ppl(), k = clamp(+S.trip.kid || 0, 0, n), s = clamp(+S.trip.sen || 0, 0, n - k); return { n, k, s, a: n - k - s }; };
function tixAll(p) { const g = ageN(), f = p.af || {}; return p.cost * g.a + (f.k != null ? Math.min(f.k, p.cost) : p.cost) * g.k + (f.s != null ? Math.min(f.s, p.cost) : p.cost) * g.s; }
const ageMiss = P => { const g = ageN(); if (!P || !(g.k + g.s) || !estOn(P)) return 0; return new Set(P.days.flatMap(d => d.stops.map(s => s.id && PBY[s.id])).filter(p => p && p.cost && !isFood(p) && !cafeCost(p) && p.c !== 'shop' && ((g.k && (!p.af || p.af.k == null)) || (g.s && (!p.af || p.af.s == null)))).map(p => p.id)).size; };
{ const _a = autoItems; autoItems = function (P) { const L = _a.apply(this, arguments), g = ageN(); if (g.k + g.s) L.forEach(x => { if (x.cat !== 'ticket' || x.amt == null) return; const p = PBY[x.key.split(':')[2]]; if (p && p.cost) x.amt = tixAll(p); }); return L; };
  const _b = budgetBox; budgetBox = function (P) { const h = _b.apply(this, arguments), n = ageMiss(P); return n ? h + `<p class="v3-note">${esc(t4().ageN(n))}</p>` : h; }; }
/* 여행 정보 창(ui_shell.js)의 인원 줄 아래에 들어가는 칸 */
function ageRow(t) { const n = t.people || 1, L = t4(), on = t.kid || t.sen || t.ageOpen; if (n < 2) { delete t.kid; delete t.sen; return ''; }
  if (!on) return `<button type="button" class="t4-agb" data-ageopen="1">${esc(L.ageB)} <i aria-hidden="true">›</i></button>`;
  const one = (k, l) => `<div class="t2-row t2-ppl t4-ag"><span class="t2-l">${esc(l)}</span><button type="button" class="t2-pm" data-age="${k}:-1" aria-label="${esc(l)} −">−</button><b class="t2-pn">${t[k] || 0}</b><button type="button" class="t2-pm" data-age="${k}:1" aria-label="${esc(l)} +">+</button></div>`; return one('kid', L.kid) + one('sen', L.sen); }
function ageWire(m, t, re) { $$('[data-ageopen]', m).forEach(b => b.onclick = () => { t.ageOpen = 1; re(); }); $$('[data-age]', m).forEach(b => b.onclick = () => { const [k, v] = b.dataset.age.split(':'), o = k === 'kid' ? 'sen' : 'kid'; t[k] = clamp((t[k] || 0) + +v, 0, (t.people || 1) - (t[o] || 0)); re(); }); }

/* ---------- K102 교통패스: 요금을 확인한 것만. 한 번 요금이 같은 곳(노면전차·순환버스)만 이득인지 답하고, 구간마다 다른 곳은 몇 번부터인지만 ---------- */
const PASS = {
  tokyo: { n: ['도쿄 서브웨이 티켓', 'Tokyo Subway Ticket', '东京地铁通票', '東京サブウェイチケット'], p: { 1: 1000, 2: 1500, 3: 2000 }, f: 200, same: 0, u: '/tokyo_subway_ticket_calculator.html', c: '2026-11-17' },
  fukuoka: { n: ['지하철 1일 승차권', 'Subway 1-day ticket', '地铁一日券', '地下鉄1日乗車券'], p: { 1: 640 }, f: 260, same: 0, u: '/travel-fukuoka.html', c: '2026-12-23' },
  kumamoto: { n: ['노면전차 1일권(모바일)', 'Tram 1-day pass (mobile)', '有轨电车一日券（手机）', '市電1日券(モバイル)'], p: { 1: 500 }, f: 200, same: 1, u: '/travel-kumamoto-attractions.html', c: '2026' },
  hiroshima: { n: ['노면전차 1일권', 'Tram 1-day pass', '有轨电车一日券', '路面電車1日券'], p: { 1: 700 }, f: 240, same: 1, u: '/guide-hiroshima-transport.html', c: '2026-11-21' },
  kanazawa: { n: ['시내 1일 승차권', 'City bus 1-day pass', '市内巴士一日券', '市内1日フリー乗車券'], p: { 1: 800 }, f: 220, same: 1, u: '/guide-kanazawa-from-tokyo.html', c: '2026-12-03' } };
function passBox(P) { const t = t4(), li = { ko: 0, en: 1, zh: 2, ja: 3 }[S.lang] || 0, yen = v => S.lang === 'ko' ? v.toLocaleString() + '엔' : '¥' + v.toLocaleString();
  return Object.keys(PASS).map(r => { const X = PASS[r], D = P.days.map((d, i) => d.r === r ? scheduleDay(P, i).rows.filter(o => o.leg && o.leg.min && !o.leg.far && ['subway', 'taxi'].includes(o.leg.mode)).length : 0), n = Math.max(0, ...D); if (!n) return ''; const k = Math.floor(X.p[1] / X.f) + 1, y = n >= k;
    return `<section class="t4-ps"><h3>${esc(t.ps)}</h3><p><b>${esc(X.same ? (y ? t.psY : t.psN) : t.psQ)}</b> ${esc(t.psR(n))}</p><p class="s">${esc(t.psP(X.n[li], yen(X.p[1]), k))}</p><p class="s">${esc(t.psC(X.c.replace(/-/g, '.')))} · <a href="${X.u}" target="_blank" rel="noopener">${esc(t.psM)} ›</a></p></section>`; }).join(''); }

/* ---------- K105 파일로 간직: 서버에 두지 않는다. 연 파일은 새 여행으로 담아 짜던 것을 건드리지 않는다 ---------- */
ACT.fileSave = () => { if (!S.plan && !S.saved.length) return; const o = tripSnap(); delete o.co; const x = JSON.stringify({ app: 'aroundtool-klink', v: 1, trip: o }), a = document.createElement('a'), nm = `${[...new Set((S.plan ? S.plan.days.map(d => d.r) : S.saved.map(id => PBY[id].r)))].slice(0, 2).map(rn).join('_') || 'trip'}_${noDate(S.trip) ? 'klink' : S.trip.start}`.replace(/[^0-9A-Za-z가-힣ぁ-んァ-ヶ一-龥_-]+/g, '');
  a.href = URL.createObjectURL(new Blob([x], { type: 'application/json' })); a.download = nm + '.json'; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); track('klink_file', { a: 'save' }); toast(t4().fD); };
function fileRead(txt) { let j = null; try { j = JSON.parse(txt); } catch (e) { return null; } const x = j && j.app === 'aroundtool-klink' && j.trip; if (!x || typeof x !== 'object' || !x.trip || !Array.isArray(x.saved) || !/^\d{4}-\d\d-\d\d$/.test(x.trip.start || '') || !/^\d{4}-\d\d-\d\d$/.test(x.trip.end || '') || x.trip.end < x.trip.start || addDays(x.trip.start, 13) < x.trip.end) return null;
  const okS = v => JSON.stringify(v === undefined ? null : v).length < 400000 && !/<\s*(script|img|iframe|svg|object)/i.test(JSON.stringify(v === undefined ? null : v)); const o = {}; let miss = 0; for (const k of TRIP_KEYS) { if (k === 'co' || x[k] === undefined) continue; if (!okS(x[k])) return null; o[k] = J2(x[k]); }
  const have = id => typeof id === 'string' && !!PBY[id]; o.saved = o.saved.filter(id => have(id) || (miss++, false)); o.order = (Array.isArray(o.order) ? o.order : []).filter(r => REGIONS[r]); o.exp = (Array.isArray(o.exp) ? o.exp : []).filter(e => e && typeof e === 'object').map(e => Object.assign({}, e, { memo: String(e.memo || '').slice(0, 60), amt: Number.isFinite(+e.amt) && e.amt != null ? +e.amt : null }));
  const P = o.plan; if (P && !(Array.isArray(P.days) && P.days.length && P.days.every(d => d && REGIONS[d.r] && Array.isArray(d.stops)) && P.stays && Object.keys(P.stays).every(r => STAY_BY[P.stays[r]]))) o.plan = null; else if (P) P.days.forEach(d => { d.stops = d.stops.filter(s => !s.id || have(s.id)); });
  return { o, miss }; }
ACT.fileOpen = () => { const i = document.createElement('input'); i.type = 'file'; i.accept = '.json,application/json'; i.style.display = 'none'; document.body.appendChild(i); i.onchange = () => { const f = i.files[0]; i.remove(); if (!f) return; if (f.size > 1e6) { toast(t4().fBad); return; } const rd = new FileReader(); rd.onerror = () => toast(t4().fBad); rd.onload = () => { const run = () => fileTake(String(rd.result)); OV_READY ? run() : ovLoad(run); }; rd.readAsText(f); }; i.click(); };
function fileTake(txt) { const R = fileRead(txt); if (!R || (!R.o.saved.length && !R.o.plan)) { toast(t4().fBad); return false; } const k = v3Fresh(); if (!k) return false; TRIP_KEYS.forEach(q => { if (R.o[q] !== undefined) S[q] = R.o[q]; }); delete S.trip.nd0; S.tripId = null; tripId(); if (!S.plan && S.saved.length) S.plan = generatePlan(); S.ui.day = 0; S.ui.sel = null; persist(); track('klink_file', { a: 'open' }); go(S.plan ? 'plan' : 'saved'); renderAll(true); toast(R.miss ? t4().fMis(R.miss) : t4().fOk); return true; }
{ const _m = panelMine; panelMine = function () { const h = _m.apply(this, arguments), b = `<div class="t4-fl">${S.plan ? `<button type="button" class="btn ghost" data-act="fileSave">${esc(t4().fS)}</button>` : ''}<button type="button" class="btn ghost" data-act="fileOpen">${esc(t4().fO)}</button></div>`; return /class="v3-newtrip"/.test(h) ? h.replace(/(<button type="button" class="v3-newtrip"[\s\S]*?<\/button>)/, `$1${b}`) : h + b; };
  const _p = panelPlan; panelPlan = function () { const h = _p.apply(this, arguments); return S.plan ? h.replace(/(<button type="button" data-act="book">)/, `<button type="button" data-act="fileSave"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h9l4 4v14H6zM14 3v5h5M12 11v6M9 14l3 3 3-3"/></svg><span>${esc(t4().fS)}</span></button>$1`) : h; }; }

/* ---------- K100 떠몽이가 쉴 때: 물은 말에서 지역·날수·일행·바라는 것을 읽어 확인된 곳 위주로 ---------- */
const nightsOf = q => { const s = String(q); let m = /(\d{1,2})\s*박/.exec(s); if (m) return +m[1]; m = /(\d{1,2})\s*일(?!\s*차|\s*[에부까~월])/.exec(s); if (m && +m[1] <= 14) return Math.max(0, +m[1] - 1); if (/당일/.test(s)) return 0; if (/일주일/.test(s)) return 6; return null; };
const ASK_W = [['온천', /온천|스파|찜질|족욕/], ['바다', /바다|해변|해수욕|해안|바닷가|섬/], ['산', /산(?!책)|등산|숲|단풍|눈꽃/], ['야경', /야경|밤|노을/], ['역사', /역사|한옥|궁|유적|절|사찰/], ['실내', /비 오|비오|실내|추운|추워/], ['아이', /아이|애기|아기|유아|초등/], ['카페', /카페|커피|디저트/], ['맛집', /맛집|먹|미식/], ['시장', /시장/]];
const ASK_M = { 온천: p => !isFood(p) && (/온천|스파|찜질|족욕/.test(p.n.ko) || /온천/.test(p.d.ko || '')), 바다: p => /바다|해변|해수욕|해안|비치|섬|항$/.test(p.n.ko + (p.d.ko || '')), 산: p => p.mt || /(?<![부울군익일경안논서예양오마])산(?=$|[\s·(])|숲|수목원|휴양림|계곡/.test(p.n.ko), 야경: p => p.c === 'night' || /야경|노을/.test(p.n.ko + (p.d.ko || '')), 역사: p => p.c === 'palace', 실내: p => COND.rain(p), 아이: p => p.c === 'fun' || /체험|동물|수족관|아쿠아|과학관|놀이/.test(p.n.ko + (p.d.ko || '')), 카페: p => p.c === 'cafe', 맛집: p => isFood(p), 시장: p => /시장/.test(p.n.ko) };
const askWant = q => ASK_W.filter(x => x[1].test(q)).map(x => x[0]);
function askRegion(q) { const k = pkN(q), L = REGION_IDS.filter(r => REGIONS[r]).map(r => [r, pkN(REGIONS[r].t[0])]).filter(x => x[1].length > 1 && k.includes(x[1])).sort((a, b) => b[1].length - a[1].length); if (L.length) return L[0][0];
  const cc = Object.keys(COUNTRY_KO).find(c => k.includes(COUNTRY_KO[c])), W = askWant(q), far = cc || /해외|외국|비행기/.test(q), R = REGION_IDS.filter(r => REGIONS[r] && (cc ? REGIONS[r].cc === cc : isOv(r) === !!far)); let b = null, v = -1;
  R.forEach(r => { const Q = PLACES.filter(p => p.r === r && !p.shop && !p.ev), n = Q.filter(p => W.some(w => (w === '맛집' || !isFood(p)) && ASK_M[w](p))).length, s = (W.length ? n / Math.max(12, Q.length) * 60 + Math.min(n, 6) * 4 : 0) + Math.min(Q.length, 20) + (['busan', 'gangneung', 'gyeongju', 'jeju', 'yeosu', 'seoul', 'tokyo', 'osaka', 'danang', 'taipei'].includes(r) ? (W.length ? 3 : 12) : 0); if (W.length && !n) return; if (s > v) { v = s; b = r; } }); return b; }
const COUNTRY_KO = { jp: '일본', tw: '대만', hk: '홍콩', mo: '마카오', cn: '중국', th: '태국', vn: '베트남', ph: '필리핀', sg: '싱가포르', my: '말레이시아', gu: '괌', mp: '사이판', kh: '캄보디아', la: '라오스', id: '인도네시아' };
/* 규칙 코스: 바라는 것 → 확인된 곳 → 이름난 곳 순으로 고르고 가까운 곳끼리 하루로 묶는다. skip 은 앞에서 이미 고른 곳 */
function ruleDays(r, nd, per, q, skip) { const W = askWant(q), used = new Set(skip || []), at = noDate(S.trip) ? '' : S.trip.start, ok = p => p.r === r && !p.far && !p.ev && !p.my && !p.noloc && !p.na && !used.has(p.id) && (!at || inSeason(p, at));
  const sc = p => (W.reduce((a, w) => a + (ASK_M[w](p) ? 5 : 0), 0)) + (factOk(p.id) ? 1 : 0) + (TOP.has(p.id) ? 4 : 0) + (p.tr ? -4 : 0) + (p.c === 'shop' ? -2 : 0), mk = p => W.includes('시장') && ASK_M['시장'](p) && !/야시장/.test(p.n.ko), S1 = PLACES.filter(p => ok(p) && (!isFood(p) || mk(p)) && p.c !== 'night' && !p.shop).map((p, i) => ({ p, v: sc(p) - i * .12 })).sort((a, b) => b.v - a.v), F1 = PLACES.filter(p => ok(p) && isFood(p) && shopOk(p) && !nightOnly(p, 'lunch')), N1 = W.includes('야경') ? PLACES.filter(p => ok(p) && !p.shop && !isFood(p) && ASK_M['야경'](p)) : nd > 1 && per > 3 && !/아이|아기|유아/.test(q) ? PLACES.filter(p => ok(p) && !p.shop && p.c === 'night').slice(0, 1) : [], days = [];
  for (let d = 0; d < nd; d++) { const pool = S1.filter(x => !used.has(x.p.id)); if (pool.length < 2) break; const day = [pool[0].p]; used.add(day[0].id); let h = day[0].h;
    while (day.length < per && h < 7.5) { const l = day[day.length - 1], n = S1.filter(x => !used.has(x.p.id)).map(x => [x.v - hav(l, x.p) * .7 - (day.filter(z => z.c === x.p.c).length > 1 ? 2 : 0), x.p]).sort((a, b) => b[0] - a[0])[0]; if (!n || hav(l, n[1]) > 25) break; used.add(n[1].id); day.push(n[1]); h += n[1].h; }
    const mid = day[Math.max(0, Math.ceil(day.length / 2) - 1)], f = F1.filter(p => !used.has(p.id)).map(p => [hav(mid, p), p]).sort((a, b) => a[0] - b[0])[0]; if (f && f[0] < 12) { used.add(f[1].id); day.splice(Math.ceil(day.length / 2), 0, f[1]); }
    const e = N1.filter(p => !used.has(p.id)).map(p => [hav(day[day.length - 1], p) - (p.c === 'night' ? 5 : 0), p]).sort((a, b) => a[0] - b[0])[0]; if (e && e[0] < 15) { used.add(e[1].id); day.push(e[1]); }
    days.push(day.map(p => p.id)); } return days; }
const askPer = A => ({ relax: 3, normal: 4, full: 5 }[A.pace] || 4);
function askRule(q) { const t = myMbti(), r = askRegion(q); if (!r) return false; const hd = S.ui.hd, n = nightsOf(q), ov = isOv(r), P2 = /(\d{1,2})\s*명/.exec(q); if (hd) { S.trip.start = hd.s; S.trip.end = hd.e; S.trip.nd = 0; S.trip.pick = 1; } else S.trip.end = addDays(S.trip.start, clamp(n == null ? 1 : n, 0, 6)); if (P2) S.trip.people = clamp(+P2[1], 1, 10); else if (/혼자/.test(q)) S.trip.people = 1; else if (/부모님|가족|아이/.test(q)) S.trip.people = Math.max(3, +S.trip.people || 3);
  S.trip.kind = ov ? 'ov' : 'kr'; setKindTimes(S.trip, S.trip.kind); S.ui.scope = ov ? 'ov' : 'kr'; const A = { pace: /여유|천천|부모님|쉬/.test(q) ? 'relax' : mbPace(t), q, wish: q };
  const run = async () => { try { await loadSpots([r]); } catch (e) {} const D = ruleDays(r, Math.min(7, tripDates().length), askPer(A), q); if (!D.length) { S.ui.aiFail = 1; renderPanel(); return; } window.__v3askAt = Date.now(); S.ui.aiFail = 0; S.aiAskWhy = t4().rest; S.aiWhy = null; track('klink_ai_rest', { region: r }); loadMbtiPlan({ r, mbti: 'THEME', ppl: S.trip.people, days: D }); }; ov && !OV_READY ? ovLoad(run) : run(); return true; }

/* ---------- K99 4일 넘는 여행: 3일씩 나눠 묻고 앞에서 고른 곳은 뺀다. 중간에 답이 없으면 규칙으로 이어서 채운다 ---------- */
async function aiLong(r, A, nd) { const t = myMbti(), per = askPer(A), used = new Set(), days = [], why = {}, parts = Math.ceil(nd / 3); let note = ''; try { await loadSpots([r]); } catch (e) {}
  for (let k = 0; k < parts; k++) { const n = Math.min(3, nd - days.length); if (n <= 0) break; toast(t4().long(k + 1, parts)); const pool = aiPool(r, A, t, nd * per, 400).filter(p => !used.has(p.id)); let j = null;
    if (pool.filter(p => !isFood(p)).length >= n * 2) { const caps = Array(n).fill(per), L = pool.slice(0, 40), info = p => String((spotOf(p.id).s || {}).one || (p.d && p.d.ko) || '').replace(/\s+/g, ' ').slice(0, 90);
      try { const res = await fetch(AI_API + '/ai/course', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ region: (isOv(r) ? countryName(REGIONS[r].cc) + ' ' : '') + rn(r), ov: isOv(r) ? 1 : 0, wish: A.wish, mbti: t ? t.mbti : '', night: t && t.night != null ? t.night : undefined, days: n, caps, pace: A.pace, crowd: A.crowd, comp: A.comp, month: +String(S.trip.start).slice(5, 7) || 0, places: L.map(p => [p.id, pn(p.id), p.c, info(p), p.dist ? dn(p.dist) : '']) }) }); j = res.ok ? await res.json() : null; } catch (e) {} }
    const got = j && Array.isArray(j.days) ? j.days.map(d => (Array.isArray(d) ? d : []).filter(x => x && PBY[x.id] && !used.has(x.id)).map(x => { used.add(x.id); if (x.why) why[x.id] = x.why; return x.id; })).filter(d => d.length) : []; if (j && !note) note = j.note || '';
    if (got.length < n) ruleDays(r, n - got.length, per, A.q || A.wish || '', used).forEach(d => { d.forEach(id => used.add(id)); got.push(d); }); if (!got.length) break; days.push(...got.slice(0, n)); }
  if (!days.length) return false; S.aiWhy = why; S.aiNote = S.aiAskWhy || note || ''; S.aiFor = { r, wish: A.wish, mbti: t ? t.mbti : '' }; window.__v3askAt = window.__v3askAt ? Date.now() : 0; if (days.length < nd) S.aiAskWhy = [S.aiAskWhy, t4().few(days.length)].filter(Boolean).join(' '); loadMbtiPlan({ r, mbti: t ? t.mbti : 'AI', ppl: S.trip.people, days }); S.aiAskWhy = ''; if (S.course) S.course.ai = true; persist(); renderPanel(); return true; }
{ const _c = aiCourse; aiCourse = async function (r, A) { const nd = Math.min(7, tripDates().length); if (nd <= 3) return _c.apply(this, arguments); track('klink_ai_course', { region: r, long: nd }); if (!(await aiLong(r, A, nd))) return _c.apply(this, arguments); }; }

/* ---------- F41 담아 둔 글로 일정 만들기: 홈의 버튼(#saved)에서 온다. 글마다의 지역·장소는 from.json. 가까운 지역은 한 여행, 먼 지역은 다른 여행으로. 짜던 여행은 마이 여행에 그대로 ---------- */
function savedGroups(L, M) {
  const by = new Map(); L.forEach(x => { const m = M[String(x && x.u || '').replace(/^\/|\.html$/g, '')]; if (!m || !REGIONS[m[0]]) return; const o = by.get(m[0]) || { r: m[0], ids: [], n: 0 }; (m[1] || []).forEach(id => { if (PBY[id] && !o.ids.includes(id)) o.ids.push(id); }); o.n++; by.set(m[0], o); });
  const G = [], jeju = r => /jeju|ulleung/.test(r), near = (a, b) => isOv(a) === isOv(b) && !jeju(a) && !jeju(b) && REGIONS[a].cc === REGIONS[b].cc && hav(REGIONS[a], REGIONS[b]) <= (isOv(a) ? 90 : 110);
  [...by.values()].forEach(o => { const g = G.find(g => g.length < 3 && g.every(q => near(q.r, o.r))); if (g) g.push(o); else G.push([o]); }); return G; }
function savedMake(g) { const D = g.map(o => { const cs = ((aroundRegion(o.r) || {}).courses || []).filter(c => c.days.some(d => d.ids.some(id => PBY[id])))[0], days = cs ? crsDays(cs) : [], ids = days.flat(); if (!ids.length) { PLACES.filter(p => p.r === o.r && !p.ev && !p.far && !p.shop && !p.noloc && p.c !== 'night').slice(0, Math.max(0, 5 - o.ids.length)).forEach(p => { if (!o.ids.includes(p.id)) ids.push(p.id); }); } return { r: o.r, n: Math.max(1, days.length), ids: [...o.ids, ...ids.filter(id => !o.ids.includes(id))], extra: o.ids.filter(id => !ids.includes(id)) }; });
  const ov = isOv(g[0].r); S.trip.kind = ov ? 'ov' : 'kr'; setKindTimes(S.trip, S.trip.kind); S.ui.scope = ov ? 'ov' : 'kr';
  if (D.length === 1 && !D[0].extra.length && aroundRegion(D[0].r) && (aroundRegion(D[0].r).courses || []).length) loadCourse(D[0].r + ':0');
  else { S.saved = D.flatMap(o => o.ids); S.course = null; savedRegions(); S.trip.end = addDays(S.trip.start, Math.min(7, D.reduce((a, o) => a + o.n, 0)) - 1); S.plan = generatePlan(); const fit = () => S.plan.unsched.filter(u => V3_WHY.includes(u.why)).length; let n = tripDates().length; while (fit() && n < 7) { n++; S.trip.end = addDays(S.trip.start, n - 1); S.plan = generatePlan(); } }
  S.ui.day = 0; S.seenIntro = true; persist(); return S.plan ? S.plan.days.length : 0; }
async function savedTrips() { let L = []; try { L = JSON.parse(localStorage.getItem('at_saved') || '[]'); } catch (e) {} L = (Array.isArray(L) ? L : []).slice(0, 20); let M = null; try { M = await (await fetch('/klink/from.json')).json(); } catch (e) {} if (!M || !L.length) { go('home'); toast('담아 둔 글을 불러오지 못했어요'); return 0; }
  const need = L.some(x => { const m = M[String(x && x.u || '').replace(/^\/|\.html$/g, '')]; return m && (!REGIONS[m[0]] || isOv(m[0])); }); if (need && !OV_READY) await new Promise(r => { const t = setTimeout(r, 9000); ovLoad(() => { clearTimeout(t); r(); }); });
  if (typeof AROUND === 'undefined' || !AROUND) await new Promise(r => { const t = setTimeout(r, 6000); loadAround(() => { clearTimeout(t); r(); }); });
  const G = savedGroups(L, M); if (!G.length) { go('home'); toast('담아 둔 글 가운데 여행 글이 없어요'); return 0; } let made = 0; const n = G.reduce((a, g) => a + g.reduce((b, o) => b + o.n, 0), 0);
  for (const g of G.slice(0, 3).reverse()) { if (!v3Fresh()) break; try { if (savedMake(g)) made++; } catch (e) { console.error(e); } }
  if (made) { S.ui.planSeg = 'route'; go('plan'); track('klink_from_saved', { n: made }); setTimeout(() => toast(made > 1 ? `멀리 떨어져 있어 여행 ${made}개로 나눴어요 · 나머지는 마이 여행에 있어요` : `담은 글 ${n}개로 일정을 만들었어요`), 300); } return made; }
{ const h = () => { if (location.hash !== '#saved') return; try { history.replaceState(null, '', location.pathname + location.search); } catch (e) {} const w = k => document.querySelector('.appbar') || k > 150 ? savedTrips() : setTimeout(() => w(k + 1), 80); w(0); }; window.addEventListener('hashchange', h); setTimeout(h, 0); }

/* ---------- C15 유모차·휠체어·주차 · K109 장날: 확인한 것만 적고, 한쪽만 알면 다른 쪽은 '확인 필요' ---------- */
const AC4 = {
  ko: { w: '유모차·휠체어', p: '주차', u: '확인 필요', f: '무료', c: '유료', n: '주차장이 없어요', y: '주차장이 있어요', mk: '장날', mt: (a, b) => `날짜 끝자리 ${a}·${b}일`, mo: '장날에 서는 시장이에요', md: '장날', mx: '장날 아님', ok: '무장애 길이 있어요', flat: '평탄한 길이에요', stairs: '계단이 많아요', slope: '비탈이 있어요', rent: '휠체어를 빌릴 수 있어요', rents: '유모차도 빌릴 수 있어요', nost: '유모차 대여는 없어요', wc: '장애인 화장실이 있어요', step0: '출입구에 턱이 없어요', lim: '휠체어로 못 가는 곳이 있어요', open: '2025년 열린관광지로 뽑혔어요' },
  en: { w: 'Stroller · wheelchair', p: 'Parking', u: 'Please check', f: 'Free', c: 'Paid', n: 'No parking on site', y: 'Parking available', mk: 'Market days', mt: (a, b) => `Dates ending in ${a} or ${b}`, mo: 'Held on market days', md: 'Market day', mx: 'Not a market day', ok: 'Has a barrier-free path', flat: 'Flat path', stairs: 'Many stairs', slope: 'Steep in places', rent: 'Wheelchair rental', rents: 'Stroller rental', nost: 'No stroller rental', wc: 'Accessible toilet', step0: 'Step-free entrance', lim: 'Parts are not wheelchair accessible', open: 'Chosen as an accessible site in 2025' },
  zh: { w: '婴儿车·轮椅', p: '停车', u: '需确认', f: '免费', c: '收费', n: '没有停车场', y: '有停车场', mk: '集市日', mt: (a, b) => `日期尾数为${a}、${b}的日子`, mo: '仅在集市日开市', md: '集市日', mx: '非集市日', ok: '有无障碍步道', flat: '道路平坦', stairs: '台阶较多', slope: '有坡路', rent: '可借轮椅', rents: '可借婴儿车', nost: '不提供婴儿车', wc: '有无障碍卫生间', step0: '入口无门槛', lim: '部分区域轮椅无法进入', open: '2025年入选无障碍景点' },
  ja: { w: 'ベビーカー・車いす', p: '駐車', u: '要確認', f: '無料', c: '有料', n: '駐車場がありません', y: '駐車場があります', mk: '市の日', mt: (a, b) => `日付の末尾が${a}・${b}の日`, mo: '市の日に開かれます', md: '市の日', mx: '市の日ではありません', ok: 'バリアフリーの道があります', flat: '平らな道です', stairs: '階段が多いです', slope: '坂があります', rent: '車いすを借りられます', rents: 'ベビーカーも借りられます', nost: 'ベビーカーの貸出はありません', wc: '多目的トイレがあります', step0: '入口に段差がありません', lim: '車いすで行けない所があります', open: '2025年の「開かれた観光地」に選ばれました' } };
const ac4 = () => AC4[S.lang] || AC4.en;
function acRows(p) { const t = ac4(), a = p.ac, L = []; if (a) { const k = a.p; L.push([t.w, a.w ? a.w.map(x => t[x]).filter(Boolean).join(' · ') : t.u, !a.w]); L.push([t.p, !k ? t.u : k[0] === 'p' ? (S.lang === 'ko' && k[1] ? k[1] : t.c) : t[k[0]], !k]); }
  if (p.mk) L.push([t.mk, t.mt(p.mk[0][0], p.mk[0][1]) + (p.mk[1] ? '' : ` · ${t.mo}`)]); return L; }
{ const _d = placeDetail2; placeDetail2 = function (id) { const h = _d.apply(this, arguments), p = PBY[id], L = p && !p.shop ? acRows(p) : []; if (!L.length) return h; const box = `<dl class="t4-ac">${L.map(x => `<div><dt>${esc(x[0])}</dt><dd${x[2] ? ' class="u"' : ''}>${esc(x[1])}</dd></div>`).join('')}</dl>`; let k = h.lastIndexOf('<p class="p2-sub"'); if (k < 0) return h; k = h.indexOf('</p>', k) + 4; return h.slice(0, k) + box + h.slice(k); };
  const _s = scheduleDay; scheduleDay = function (P, i) { const r = _s.apply(this, arguments), d = P && P.days[i]; if (d && !noDate(S.trip)) r.rows.forEach(o => { const p = o.e.id && PBY[o.e.id]; if (p && p.mk) { const on = mkDay(p, d.date); if (on || !p.mk[1]) o.flags.push([on ? 'mkon' : 'mkoff']); } }); return r; };
  const _f = flagPill; flagPill = function (f) { return f[0] === 'mkon' ? `<span class="pill info">${esc(ac4().md)}</span>` : f[0] === 'mkoff' ? `<span class="pill warn">${esc(ac4().mx)}</span>` : _f.apply(this, arguments); }; }
