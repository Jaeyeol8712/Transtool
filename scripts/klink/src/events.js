/* =========================================================
   지역 행사 (2026-12-24 대표 승인). 자료는 tools/events_data.py 한 벌(→ build/events.json → window.__EVENTS__)
   - 행사는 PBY 에는 있고 PLACES 에는 없다(core.js): 대표 장소·추천·떠몽이·장소 수에는 끼지 않고, 지역 화면 '이곳의 행사'와 검색·지도 핀에만 나온다
   - 날짜가 정해진 행사만 담을 수 있다. 끝난 행사는 저절로 사라진다. 날짜는 planner.js inSeason 이 지킨다
   ========================================================= */
const EVW = { ko: { h: '이곳의 행사', mine: '내 여행 날짜에 열려요', ok: '날짜 확정', on: '진행 중', no: '발표 전', until: d => `${d}까지`, last: (y, d) => `${y}년에는 ${d}`, when: '기간', where: '장소', fee: '요금', hours: '시간', chk: '확인한 날', src: '보기', check: '확인 필요', wait: '올해 날짜가 아직 나오지 않았어요', fit: n => `행사에 맞춘 ${n}`, go: d => `${d}부터 일정 만들기`, set: d => `여행 날짜를 ${d}부터로 맞췄어요`, off: '여행 날짜에는 열리지 않아요', move: '행사 날짜로', may: '일정은 주최 쪽 사정으로 바뀔 수 있어요', more: n => `행사 ${n}개 더 보기`, md: (m, d) => `${m}월 ${d}일` },
  en: { h: 'Events here', mine: 'On during your trip', ok: 'Dates set', on: 'On now', no: 'Not announced', until: d => `Until ${d}`, last: (y, d) => `In ${y}: ${d}`, when: 'Dates', where: 'Place', fee: 'Fee', hours: 'Hours', chk: 'Checked', src: 'source', check: 'Check before you go', wait: 'This year’s dates are not out yet', fit: n => `Plan around it: ${n}`, go: d => `Plan from ${d}`, set: d => `Trip now starts ${d}`, off: 'Not on during your trip', move: 'Use event dates', may: 'Dates may change', more: n => `${n} more events`, md: (m, d) => `${MON[m - 1]} ${d}` },
  zh: { h: '当地活动', mine: '旅行期间正好举办', ok: '日期已定', on: '进行中', no: '未公布', until: d => `至${d}`, last: (y, d) => `${y}年为 ${d}`, when: '日期', where: '地点', fee: '费用', hours: '时间', chk: '确认日期', src: '查看', check: '请在出发前确认', wait: '今年日期尚未公布', fit: n => `配合活动的${n}`, go: d => `从${d}开始安排行程`, set: d => `旅行日期已改为${d}起`, off: '旅行期间不举办', move: '改为活动日期', may: '日程可能变动', more: n => `更多活动 ${n} 个`, md: (m, d) => `${m}月${d}日` },
  ja: { h: 'ここのイベント', mine: '旅行中に開催', ok: '日程決定', on: '開催中', no: '発表前', until: d => `${d}まで`, last: (y, d) => `${y}年は ${d}`, when: '期間', where: '場所', fee: '料金', hours: '時間', chk: '確認日', src: '見る', check: '訪問前に確認', wait: '今年の日程はまだ発表されていません', fit: n => `イベントに合わせた${n}`, go: d => `${d}から日程を作る`, set: d => `旅行の日付を${d}からに合わせました`, off: '旅行中は開催されません', move: 'イベントの日付に', may: '日程は変わることがあります', more: n => `ほか ${n} 件`, md: (m, d) => `${m}月${d}日` } };
const evw = () => EVW[S.lang] || EVW.en;
const evToday = () => ymd(new Date());
const evLive = p => !!(p.ev && p.ev.s && p.ev.e >= evToday());
/* 발표 전인 행사는 지난번 날짜로 보아 올해 것도 지났을 때(2주 뒤)까지만 보인다 */
const evShow = p => evLive(p) || !!(p.ev && p.ev.prev && addDays(`${+p.ev.prev[1].slice(0, 4) + 1}${p.ev.prev[1].slice(4)}`, 14) >= evToday());
const evCan = p => evLive(p) && !p.na;
const evKp = p => !!(p.ev && p.ev.kp);   // K팝 공연 (2026-12-24 대표 지시)
const evHit = (p, a, b) => evLive(p) && p.ev.s <= b && p.ev.e >= a;
const evOf = r => EVENTS.filter(p => p.r === r && evShow(p)).sort((a, b) => (evLive(b) - evLive(a)) || String(a.ev.s || a.ev.prev[0]).localeCompare(String(b.ev.s || b.ev.prev[0])));
EVENTS.filter(evKp).forEach(p => { PLACE_ALIAS[p.id] = `K팝 케이팝 kpop k-pop concert ${p.d.ko} ${p.st}`; });   // 'k팝'·공연 제목·공연장으로도 찾게
const evMine = r => noDate(S.trip) || S.trip.end < evToday() ? [] : evOf(r).filter(p => evCan(p) && !isSaved(p.id) && evHit(p, S.trip.start, S.trip.end));
const evFind = () => EVENTS.filter(evShow);
/* 지도 핀: 담은 것, 보고 있는 것, 여행 날짜에 열리는 것, 두 달 안에 열리는 것 */
const evPins = (r, sel) => EVENTS.filter(p => p.r === r && !p.na && (p.id === sel || isSaved(p.id) || (evLive(p) && (noDate(S.trip) ? !evKp(p) && p.ev.s <= addDays(evToday(), 60) : evHit(p, S.trip.start, S.trip.end)))));
const evD = (s, y) => { const d = toDate(s), k = S.lang === 'ko' ? '.' : '/'; return `${y ? d.getFullYear() + k : ''}${d.getMonth() + 1}${k}${d.getDate()} (${T.wd[d.getDay()]})`; };
const evMD = s => { const d = toDate(s); return evw().md(d.getMonth() + 1, d.getDate()); };
function evDates(p, long) {
  const v = p.ev, w = evw(), dash = S.lang === 'ko' ? ' ~ ' : ' – ', sh = s => evD(s).replace(/ \(.*/, '');
  if (!v.s) return w.last(v.prev[0].slice(0, 4), sh(v.prev[0]) + dash + sh(v.prev[1]));
  if (v.s === v.e) return evD(v.s, long);
  if (long) return evD(v.s, 1) + dash + evD(v.e, v.s.slice(0, 4) !== v.e.slice(0, 4));
  return v.s <= evToday() ? w.until(evD(v.e)) : evD(v.s) + dash + evD(v.e);
}
const evTag = p => { const w = evw(); return !p.ev.s ? `<em class="ev-s no">${esc(w.no)}</em>` : `<em class="ev-s">${esc(p.ev.s <= evToday() ? w.on : w.ok)}</em>`; };
const evRow = p => `<div class="prow ev-r ${S.ui.sel === p.id ? 'sel' : ''}"><button class="row grow" style="text-align:left;gap:12px" data-act="place" data-v="${p.id}">${rowPh(p)}<span class="tx"><span class="nm">${esc(pn(p.id))}</span><span class="ds">${esc(evDates(p))}</span></span></button><span class="ev-rt">${evTag(p)}${evCan(p) ? heartBtn(p.id) : ''}</span></div>`;
/* 지역 화면: '내 여행 날짜에 열려요' + '이곳의 행사' */
function evSection(r) {
  const L = evOf(r); if (!L.length) return '';
  const w = evw(), mine = evMine(r), M = mine.filter(p => !evKp(p)).slice(0, 2).concat(mine.filter(evKp).slice(0, 2)), R_ = L.filter(p => !M.includes(p));
  const box = (h, X) => { const A = X.slice(0, 3), B = X.slice(3); return A.length ? `<div class="sec"><h3>${esc(h)}</h3><small>${X.length}</small></div><div class="list">${A.map(evRow).join('')}</div>${B.length ? `<details class="k-pmore2"><summary>${esc(w.more(B.length))}</summary><div class="list">${B.map(evRow).join('')}</div></details>` : ''}` : ''; };
  return `${M.length ? `<div class="ev-now"><div class="t">${ICONS.cal}<span>${esc(w.mine)}</span></div>${M.map(evRow).join('')}</div>` : ''}
    ${box(w.h, R_.filter(p => !evKp(p)))}${box(euT().kph, R_.filter(evKp))}`;
}
/* 여행 시작일: 행사 안에 여행이 들어가면 토요일 먼저, 하루 이틀짜리 행사면 하루 앞서 도착 */
function evStart(p, n) {
  if (p.ev.pk && p.ev.pk > evToday()) { const d = addDays(p.ev.pk, n > 1 ? -1 : 0); if (d > evToday()) return d; }
  const from = p.ev.s > addDays(evToday(), 1) ? p.ev.s : addDays(evToday(), 1), last = addDays(p.ev.e, 1 - n);
  if (last < from) { const b = addDays(from, -1); return n > (evKp(p) ? 2 : 1) && b > evToday() ? b : from; }   // 밤에 끝나는 공연은 돌아오는 날에 두지 않는다
  for (let d = from, k = 0; k < 7 && d <= last; d = addDays(d, 1), k++) if (toDate(d).getDay() === 6) return d;
  return from;
}
const evKeys = ['trip', 'saved', 'order', 'course', 'plan', 'orderManual', 'stayOv'];
/* 행사에 맞춘 코스: 그 지역 추천 코스에서 행사와 가장 가까운 날에 행사를 끼워 실제 일정 엔진으로 짠다. 화면에 보인 그대로 담긴다 */
function evApply(id) {
  const p = PBY[id], ov = isOv(p.r), cap = ov ? 3 : 2, cs = ((aroundRegion(p.r) || {}).courses || []);
  let days = []; for (const c of cs) { const d = c.days.map(x => x.ids.filter(i => PBY[i] && !PBY[i].ev)).filter(x => x.length); if (d.length) { days = d; if (d.length >= cap) break; } }
  days = days.slice(0, cap).map(d => d.slice()); if (!days.length) days = [[]];
  const n = days.length, st = evStart(p, n), okDay = i => { const d = addDays(st, i); return p.ev.pk && p.ev.pk >= st && p.ev.pk <= addDays(st, n - 1) ? d === p.ev.pk : d >= p.ev.s && d <= p.ev.e; };
  const far = d => d.length ? d.reduce((a, i) => a + hav(p, PBY[i]), 0) / d.length : 0;
  const late = i => evKp(p) && n > 1 && i === n - 1 ? 1 : 0, C = days.map((d, i) => i).filter(okDay).sort((a, b) => late(a) - late(b) || far(days[a]) - far(days[b])), k = C.length ? C[0] : 0;
  const room = p.h >= 2.5 && !evKp(p) ? 2 : 3; if (evKp(p)) days[k] = days[k].filter(i => PBY[i].best !== 'night'); days[k] = days[k].map(i => [hav(p, PBY[i]), i]).sort((a, b) => a[0] - b[0]).slice(0, room).map(x => x[1]).sort((a, b) => days[k].indexOf(a) - days[k].indexOf(b));
  if (p.best === 'am') days[k].unshift(id); else days[k].push(id);
  S.saved = days.flat(); S.order = []; savedRegions();
  Object.assign(S.trip, { start: st, end: addDays(st, n - 1), nd: 0 }); if (S.trip.kind !== 'visit') { S.trip.kind = ov ? 'ov' : 'kr'; setKindTimes(S.trip, S.trip.kind); }
  S.course = { r: p.r, days, exact: true, shut: true }; S.plan = generatePlan();
}
const EV_FIT = {};
function evFit(id) {
  const k = [id, S.lang, evToday(), S.trip.pace, S.trip.kind].join('|'); if (EV_FIT[k] !== undefined) return EV_FIT[k];
  const keep = evKeys.map(x => [x, S[x] === undefined ? undefined : JSON.parse(JSON.stringify(S[x]))]); let out = null;
  try { evApply(id); const inP = S.plan.days.some(d => d.stops.some(x => x.id === id));
    if (inP) out = { start: S.trip.start, n: S.plan.days.length, days: S.plan.days.map(d => d.stops.filter(x => x.id && S.saved.includes(x.id)).map(x => x.id)) };
  } catch (e) { console.error(e); } finally { keep.forEach(([x, v]) => { S[x] = v; }); }
  return EV_FIT[k] = out;
}
ACT.evPlan = id => {
  const p = PBY[id]; if (!p || !evCan(p)) return;
  if (!OV_READY && isOv(p.r)) { ovLoad(() => ACT.evPlan(id)); return; }
  const key = 'ev:' + id; if (S.plan && S.course && S.course.key === key) { S.ui.planSeg = 'route'; go('plan'); return; }
  const had = tripList().find(t => t.id !== tripId() && t.course && t.course.key === key); if (had) { ACT.tripOpen(had.id); return; }
  V3_AGAIN = () => ACT.evPlan(id); const r = v3Fresh(); V3_AGAIN = null; if (!r) return;
  evApply(id); S.course.key = key; S.ui.day = 0; S.ui.planSeg = 'route'; S.ui.sel = null; persist(); track('klink_event_plan', { event: id }); go('plan'); toast(evw().set(evMD(S.trip.start))); v3Kept(r);
};
/* 행사를 담으면 여행 날짜를 맞춘다: 안 정했으면 바로(되돌리기), 정했는데 안 겹치면 묻는다. true = 알림을 이미 띄웠다 */
function evMove(p) { const n = tripDates().length || 1; S.trip.start = evStart(p, n); S.trip.end = addDays(S.trip.start, n - 1); S.trip.nd = 0; }
function evAdded(id) {
  const p = PBY[id], w = evw(); if (!evLive(p)) return false; track('klink_event_save', { event: id });
  if (!noDate(S.trip) && evHit(p, S.trip.start, S.trip.end)) return false;
  const was = JSON.stringify(S.trip), done = () => { persist(); renderAll(true); };
  if (noDate(S.trip)) { evMove(p); persist(); undoBar(w.set(evMD(S.trip.start)), () => { S.trip = JSON.parse(was); done(); }); return true; }
  if (S.plan && S.plan.fixed) { undoBar(w.off); return true; }
  undoBar(w.off, () => { evMove(p); done(); toast(w.set(evMD(S.trip.start))); }, w.move); return true;
}
/* 추천 코스·테마에 행사가 들어 있고 날짜를 안 정했으면 행사 날짜로 */
function evAlign() {
  if (!noDate(S.trip) || !S.plan) return; const p = S.saved.map(id => PBY[id]).find(x => x && evLive(x)); if (!p) return;
  evMove(p); S.plan = generatePlan(); persist(); renderAll(); setTimeout(() => toast(evw().set(evMD(S.trip.start))), 0);
}
{ const _lc = loadCourse; loadCourse = function () { const o = _lc.apply(this, arguments); evAlign(); return o; };
  const _tt = v3TakeTheme; v3TakeTheme = function (x) { if (x && x.days) x = Object.assign({}, x, { days: x.days.map(d => d.filter ? d.filter(i => !(PBY[i] && PBY[i].ev && !evLive(PBY[i]))) : d) }); const o = _tt.call(this, x); evAlign(); return o; };
  const _pd = placeDetail2; placeDetail2 = function (id) { return PBY[id] && PBY[id].ev ? evDetail(id) : _pd.apply(this, arguments); }; }
function evDetail(id) {
  const p = PBY[id], v = p.ev, w = evw(), li = Math.max(0, ['ko', 'en', 'zh', 'ja'].indexOf(S.lang)), ko = S.lang === 'ko', on = isSaved(id), can = evCan(p);
  if (isOv(p.r) && !OV_READY) ovLoad(() => { if (S.ui.sel === id) renderPanel(); });
  const ph = (spotOf(id).s || {}).photo, hero = ph ? `<figure class="p2-hero"><img src="${esc(ph.src)}" alt="${esc(ph.alt || pn(id))}" decoding="async"><figcaption>${photoCredit(ph)}</figcaption></figure>` : '';
  const fee = v.fee ? v.fee[li] : w.check, hrs = v.hours && (ko || !/[가-힣]/.test(v.hours)) ? v.hours : w.check;
  const rows = [[w.when, v.s ? evDates(p, 1) : `${evDates(p)} · ${w.no}`], ko && p.st ? [w.where, p.st + (p.na && can === false && v.s ? ' · 자세한 자리 확인 필요' : '')] : null, [w.hours, hrs], [w.fee, fee], v.tel && ko ? ['문의', v.tel, `tel:${v.tel}`] : null,
    [w.chk, v.chk.replace(/-/g, '.'), v.src && v.src[1], v.src && (ko ? v.src[0] : w.src)]].filter(Boolean);
  const ready = OV_READY || !isOv(p.r), fit = can && ready ? evFit(id) : null;
  const pick = `<button class="btn ghost k-save ${on ? 'on' : ''}" data-save="${id}" aria-pressed="${on}">${on ? ICONS.check : ICONS.plus}<span>${esc(on ? T.savedBtn : T.saveBtn)}</span></button>`;
  const go_ = fit ? `<button class="btn ev-go" data-act="evPlan" data-v="${id}"><span>${esc(w.go(evMD(fit.start)))}</span></button>` : '';
  return `<div class="p2 ev-d${can ? ' k-hasdock' : ''}">${hero}
    <h2 class="p2-name">${esc(pn(id))}</h2><p class="p2-one">${esc(pd(id))}</p>
    ${v.s ? '' : `<p class="ev-wait">${esc(w.wait)}</p>`}
    <dl class="ev-i">${rows.map(([a, b, u, n]) => `<div><dt>${esc(a)}</dt><dd>${u && !n ? `<a href="${esc(u)}">${esc(b)}</a>` : esc(b)}${u && n ? ` · <a href="${esc(u)}" target="_blank" rel="noopener nofollow">${esc(n)} ›</a>` : ''}</dd></div>`).join('')}</dl>
    <p class="ev-may">${esc(w.may)}${evKp(p) ? '<br>' + esc(euT().kpn) : ''}</p>
    ${fit ? `<h3 class="p2-h">${esc(w.fit(F.nights(fit.n)))}</h3><div class="ev-fit">${fit.days.map((d, i) => `<div><b>${esc(T.day(i + 1))}</b><span>${d.map(x => x === id ? `<strong>${esc(pn(x))}</strong>` : esc(pn(x))).join(' → ')}</span></div>`).join('')}</div>` : ''}
    ${can ? `<div class="p2-acts">${pick}${go_}</div>${navLinks(p)}<div class="p2-dock k-dock2 ev-dock">${on ? pick.replace('k-save', 'k-save k-in') : pick}${go_}</div>` : ''}
  </div>`;
}

/* ---------- 2026-12-24 K41 다가오는 행사 (대표 승인 시안): 테마 화면에 3개, '모두 보기'는 달별 ----------
   날짜가 정해진 행사만. 여는 중인 것은 끝나는 날이 가까운 순, 나머지는 시작하는 날 순 */
const EU = { all: 0, g: '', from: null, pos: null };
const EU_T = { ko: { h: '다가오는 행사', all: n => `${n}개 모두 보기`, now: '지금 열려요', on: ['진행', '중'], m: m => `${m}월`, y: y => `${y}년 `, back: '테마', kp: 'K팝', kph: 'K팝 공연', kpn: '예매와 매진 여부는 공식 예매처에서 확인하세요' }, en: { h: 'Upcoming events', all: n => `See all ${n}`, now: 'On now', on: ['On', 'now'], m: m => MON[m - 1], y: y => `${y} `, back: 'Themes', kp: 'K-pop', kph: 'K-pop concerts', kpn: 'Check tickets with the official seller' },
  zh: { h: '近期活动', all: n => `查看全部 ${n} 个`, now: '正在举办', on: ['进行', '中'], m: m => `${m}月`, y: y => `${y}年 `, back: '主题', kp: 'K-pop', kph: 'K-pop 演出', kpn: '门票请在官方售票处确认' }, ja: { h: 'これからのイベント', all: n => `${n}件すべて見る`, now: '開催中', on: ['開催', '中'], m: m => `${m}月`, y: y => `${y}年 `, back: 'テーマ', kp: 'K-POP', kph: 'K-POP公演', kpn: 'チケットは公式販売元で確認してください' } };
const euT = () => EU_T[S.lang] || EU_T.en, euOn = p => p.ev.s <= evToday();
const euList = g => { const L = EVENTS.filter(p => evLive(p) && (!g || (g === 'kp' ? evKp(p) : isOv(p.r) === (g === 'abr')))); return [L.filter(euOn).sort((a, b) => a.ev.e.localeCompare(b.ev.e)), L.filter(p => !euOn(p)).sort((a, b) => a.ev.s.localeCompare(b.ev.s))]; };
const euRow = p => { const t = euT(), d = toDate(p.ev.s), on = euOn(p); return `<button type="button" class="eu-r" data-act="euOpen" data-v="${p.id}"><span class="eu-d${on ? ' on' : ''}">${on ? `<b>${t.on.map(esc).join('<br>')}</b>` : `<small>${esc(t.m(d.getMonth() + 1))}</small><b>${d.getDate()}</b>`}</span><span class="tx"><b>${esc(pn(p.id))}</b><span>${esc(rn(p.r))} · ${esc(evDates(p))}</span></span></button>`; };
function euHome(g) {
  const [A, B] = euList(g), n = A.length + B.length, t = euT(); if (!n) return '';
  /* 세 줄: 여는 중 하나, 다가올 행사 하나, K팝 공연 하나. 모자라면 가까운 순으로 채운다 */
  const L = A.slice(0, 1), b = B.filter(p => !evKp(p))[0], k = B.filter(evKp)[0]; [b, k, ...B, ...A].forEach(p => { if (p && L.length < 3 && !L.includes(p)) L.push(p); });
  const o = [...A, ...B]; L.sort((x, y) => o.indexOf(x) - o.indexOf(y));
  return `<section class="eu"><div class="eu-h"><h2 class="v3-h2">${esc(t.h)}</h2>${n > L.length ? `<button type="button" data-act="euAll" data-v="${g || ''}">${esc(t.all(n))} ›</button>` : ''}</div>${L.map(euRow).join('')}</section>`;
}
function euPage() {
  const t = euT(), [A, B] = euList(EU.g), M = new Map(), Y = new Date().getFullYear(), N = g => { const x = euList(g); return x[0].length + x[1].length; };
  B.forEach(p => { const k = p.ev.s.slice(0, 7); M.set(k, (M.get(k) || []).concat(p)); });
  const first = B.length ? +B[0].ev.s.slice(0, 4) : Y, lab = k => `${+k.slice(0, 4) > first ? t.y(k.slice(0, 4)) : ''}${t.m(+k.slice(5))}`;
  const sec = (h, L) => `<h2 class="eu-m">${esc(h)}</h2>${L.map(euRow).join('')}`;
  return `<button type="button" class="eu-b" data-act="euBack">${ICONS.left}<span>${esc(t.back)}</span></button><h1 class="v2-h1 sm">${esc(t.h)}</h1>
    <div class="v3-gseg eu-seg" role="tablist" aria-label="${esc(TL().seg.concat(t.kp).join(' · '))}">${[['', 0], ['dom', 1], ['abr', 2], ['kp', 3]].map(([k, i]) => `<button type="button" role="tab" aria-selected="${k === EU.g}" class="${k === EU.g ? 'on' : ''}" data-act="euG" data-v="${k}">${esc(i > 2 ? t.kp : TL().seg[i])} ${N(k)}</button>`).join('')}</div>
    <div class="eu">${A.length ? sec(t.now, A) : ''}${[...M].map(([k, L]) => sec(lab(k), L)).join('')}</div><p class="ev-may">${esc(evw().may)}${EU.g === 'kp' ? '<br>' + esc(t.kpn) : ''}</p>`;
}
const euScroll = v => { const i = document.querySelector('.panel-in'); if (!v) return [panel.scrollTop, i ? i.scrollTop : 0, pin.scrollTop]; panel.scrollTop = v[0]; if (i) i.scrollTop = v[1]; pin.scrollTop = v[2]; };
ACT.euAll = g => { EU.home = euScroll(); EU.all = 1; EU.g = g || ''; renderPanel(); euScroll([0, 0, 0]); track('klink_event_list', {}); };
ACT.euG = g => { EU.g = g || ''; renderPanel(); };
ACT.euBack = () => { EU.all = 0; renderPanel(); euScroll(EU.home || [0, 0, 0]); };
ACT.euOpen = id => { EU.from = id; EU.pos = euScroll(); track('klink_event_open', { event: id }); selectPlace(id); };
/* 행사 안내에서 뒤로 → 보던 행사 목록 자리로 */
const euReturn = () => { if (!EU.from || S.ui.tab !== 'map' || S.ui.sel !== EU.from) return false; const v = EU.pos; EU.from = null; S.ui.sel = null; S.ui.tab = 'theme'; persist(); renderAll(); euScroll(v); return true; };
{ const _g = go; go = function (tab) { if (tab === 'theme') EU.all = 0; EU.from = null; return _g.apply(this, arguments); };
  const _u = ACT.unsel; ACT.unsel = function () { return euReturn() ? undefined : _u.apply(this, arguments); }; }
