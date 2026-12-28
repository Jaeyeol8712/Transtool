/* =========================================================
   지역 행사 (2026-12-24 대표 승인). 자료는 tools/events_data.py 한 벌(→ build/events.json → window.__EVENTS__)
   - 행사는 PBY 에는 있고 PLACES 에는 없다(core.js): 대표 장소·추천·떠몽이·장소 수에는 끼지 않고, 지역 화면 '이곳의 행사'와 검색·지도 핀에만 나온다
   - 날짜가 정해진 행사만 담을 수 있다. 끝난 행사는 저절로 사라진다. 날짜는 planner.js inSeason 이 지킨다
   ========================================================= */
const EVW = { ko: { h: '이곳의 행사', mine: '내 여행 날짜에 열려요', ok: '날짜 확정', on: '진행 중', no: '발표 전', until: d => `${d}까지`, last: (y, d) => `${y}년에는 ${d}`, when: '기간', where: '장소', fee: '요금', hours: '시간', chk: '확인한 날', src: '보기', check: '확인 필요', wait: '올해 날짜가 아직 나오지 않았어요', fit: n => `행사에 맞춘 ${n}`, go: d => `${d}부터 일정 만들기`, set: d => `여행 날짜를 ${d}부터로 맞췄어요`, off: '여행 날짜에는 열리지 않아요', move: '행사 날짜로', with: x => typeof x === 'number' ? `담아 둔 행사 ${x}개도 일정에 넣었어요` : `${x}도 일정에 넣었어요`, miss: (n, d) => `${n} · ${d}에 열려요`, may: '일정은 주최 쪽 사정으로 바뀔 수 있어요', more: n => `행사 ${n}개 더 보기`, md: (m, d) => `${m}월 ${d}일` },
  en: { h: 'Events here', mine: 'On during your trip', ok: 'Dates set', on: 'On now', no: 'Not announced', until: d => `Until ${d}`, last: (y, d) => `In ${y}: ${d}`, when: 'Dates', where: 'Place', fee: 'Fee', hours: 'Hours', chk: 'Checked', src: 'source', check: 'Check before you go', wait: 'This year’s dates are not out yet', fit: n => `Plan around it: ${n}`, go: d => `Plan from ${d}`, set: d => `Trip now starts ${d}`, off: 'Not on during your trip', move: 'Use event dates', with: x => typeof x === 'number' ? `Added your ${x} events too` : `Added ${x} too`, miss: (n, d) => `${n} · on ${d}`, may: 'Dates may change', more: n => `${n} more events`, md: (m, d) => `${MON[m - 1]} ${d}` },
  zh: { h: '当地活动', mine: '旅行期间正好举办', ok: '日期已定', on: '进行中', no: '未公布', until: d => `至${d}`, last: (y, d) => `${y}年为 ${d}`, when: '日期', where: '地点', fee: '费用', hours: '时间', chk: '确认日期', src: '查看', check: '请在出发前确认', wait: '今年日期尚未公布', fit: n => `配合活动的${n}`, go: d => `从${d}开始安排行程`, set: d => `旅行日期已改为${d}起`, off: '旅行期间不举办', move: '改为活动日期', with: x => typeof x === 'number' ? `已将收藏的${x}个活动加入行程` : `已将${x}加入行程`, miss: (n, d) => `${n} · 举办日期 ${d}`, may: '日程可能变动', more: n => `更多活动 ${n} 个`, md: (m, d) => `${m}月${d}日` },
  ja: { h: 'ここのイベント', mine: '旅行中に開催', ok: '日程決定', on: '開催中', no: '発表前', until: d => `${d}まで`, last: (y, d) => `${y}年は ${d}`, when: '期間', where: '場所', fee: '料金', hours: '時間', chk: '確認日', src: '見る', check: '訪問前に確認', wait: '今年の日程はまだ発表されていません', fit: n => `イベントに合わせた${n}`, go: d => `${d}から日程を作る`, set: d => `旅行の日付を${d}からに合わせました`, off: '旅行中は開催されません', move: 'イベントの日付に', with: x => typeof x === 'number' ? `保存したイベント${x}件も日程に入れました` : `${x}も日程に入れました`, miss: (n, d) => `${n} · 開催 ${d}`, may: '日程は変わることがあります', more: n => `ほか ${n} 件`, md: (m, d) => `${m}月${d}日` } };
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
  const was = JSON.stringify(S.trip), pl = S.plan ? JSON.stringify(S.plan) : '', fresh = evFresh(id), done = () => { persist(); renderAll(true); };
  if (!noDate(S.trip) && evHit(p, S.trip.start, S.trip.end)) { if (fresh) { evInto(id); persist(); } return false; }
  if (noDate(S.trip)) { evMove(p); if (fresh) evInto(id); persist(); undoBar(w.set(evMD(S.trip.start)), () => { S.trip = JSON.parse(was); if (pl) S.plan = JSON.parse(pl); done(); }); return true; }
  if (S.plan && S.plan.fixed) { undoBar(w.off); return true; }
  undoBar(w.off, () => { evMove(p); if (fresh) evInto(id); done(); toast(w.set(evMD(S.trip.start))); }, w.move); return true;
}
/* ---------- 2026-12-24 대표: 담은 콘서트·축제가 일정에서 빠지지 않게 ----------
   행사는 날짜가 정해져 있어 다른 장소보다 먼저 자리를 준다. 시간이 모자라면 다른 장소를 같은 지역의 다른 날로 옮기고, 그래도 안 되면 그 장소를 '못 넣은 곳'에 둔다 */
function evPut(P, id) {
  const p = PBY[id], kp = evKp(p), at = P.days.findIndex(d => d.stops.some(x => x.id === id));
  const idx = P.days.map((d, i) => i).filter(i => P.days[i].r === p.r && openOn(p, P.days[i].date)), mid = idx.filter(i => !P.days[i].last), pk = idx.filter(i => P.days[i].date === p.ev.pk);
  const D = pk.length ? pk : kp && mid.length ? mid : idx;   // 공연은 밤에 끝나니 돌아오는 날은 되도록 피한다
  if (!D.length) { if (at >= 0) P.days[at].stops = P.days[at].stops.filter(x => x.id !== id); if (!P.unsched.some(u => u.id === id)) P.unsched.push({ id, why: 'season' }); return false; }
  const after = at < 0 ? 0 : P.days[at].stops.slice(P.days[at].stops.findIndex(x => x.id === id) + 1).filter(x => x.k === 'place').length;
  if (at >= 0 && D.includes(at) && !(kp && after)) { if (kp) { const q = P.days[at].stops, n = q.findIndex(x => x.id === id); P.days[at].stops = q.filter((x, k) => k <= n || (x.id && isSaved(x.id))); }   // 공연이 끝난 뒤에 권하는 저녁 식사는 넣지 않는다
    P.unsched = P.unsched.filter(u => u.id !== id); return true; }
  const exact = !!(S.course && S.course.exact), base = P.days.map(d => d.stops.filter(x => x.id !== id)), un0 = P.unsched.filter(u => u.id !== id); let best = null;
  const try1 = i => {
    P.days.forEach((d, k) => { d.stops = base[k].slice(); }); P.unsched = un0.slice();
    const st = P.days[i].stops, e = { k: 'place', id }, same = P.days.map((d, k) => k).filter(k => k !== i && P.days[k].r === p.r); let cost = 0;
    P.days[i].stops = [e]; const c0 = dayOver(P, i), alone = c0.over || c0.late.length; P.days[i].stops = st;   // 이 행사만 있어도 그날 안에 못 끝나면 다른 곳을 빼도 소용없다
    if (alone) cost += 8;
    if (kp) st.push(e); else if (p.best === 'am') st.unshift(e); else st.splice(bestInsertAt(P, i, id), 0, e);
    for (let g = 0; g < 14 && !alone; g++) {
      const c = dayOver(P, i); if (!c.over && !c.late.length) break;
      const S_ = P.days[i].stops, sug = S_.filter(x => x.k === 'meal' && x.sug).pop(), mv = S_.filter(x => x.id && x.id !== id && !(PBY[x.id].ev) && x.k === 'place');
      if (sug && (!mv.length || sug.slot === 'dinner')) { S_.splice(S_.indexOf(sug), 1); continue; }
      if (!mv.length) { const m = S_.filter(x => x.id !== id && x.k === 'meal' && !(x.id && isSaved(x.id))).pop(); if (!m) break; S_.splice(S_.indexOf(m), 1); continue; }
      const v = mv.sort((a, b) => bucketOf(PBY[b.id]) - bucketOf(PBY[a.id]) || (TOP.has(a.id) - TOP.has(b.id)) || hav(p, PBY[b.id]) - hav(p, PBY[a.id]))[0]; S_.splice(S_.indexOf(v), 1); cost += 1;
      let ok = false;
      for (const k of same.slice().sort((a, b) => P.days[a].stops.length - P.days[b].stops.length)) { const q = P.days[k].stops, n = bestInsertAt(P, k, v.id); if (!openOn(PBY[v.id], P.days[k].date)) continue;
        q.splice(n, 0, v); const c2 = dayOver(P, k); if ((!c2.over && !c2.late.length) || (exact && !c2.late.some(o => o.e.id === v.id))) { ok = true; break; } q.splice(n, 1); }
      if (!ok) { P.unsched.push({ id: v.id, why: 'full' }); cost += 10; }
    }
    if (P.days[i].last) cost += kp ? 5 : 1; const nb = P.days[i].stops.filter(x => x.id && x.id !== id); cost += nb.length * .1 + (nb.length ? Math.min(6, nb.reduce((a, x) => a + hav(p, PBY[x.id]), 0) / nb.length * .15) : 0);
    if (!best || cost < best.cost) best = { cost, st: P.days.map(d => d.stops), un: P.unsched };
  };
  D.forEach(try1); P.days.forEach((d, k) => { d.stops = best.st[k]; }); P.unsched = best.un; if (best.cost >= 8) P.evTight = 1; return true;
}
/* 행사를 넣느라 코스의 장소가 밀려났고 날짜를 직접 고른 여행이 아니면 하루를 늘려 빈 날에 행사를 둔다 */
function evRoom(id) {
  const P = S.plan, C = S.course, p = PBY[id]; if (!P || S.trip.pick || S.co || !C || !C.days || C.days.length !== P.days.length || P.days.length > 5 || P.days.some(d => d.r !== C.r)) return false;
  if (!P.evTight && !P.unsched.some(u => u.why === 'full')) return false;
  const bad = X => X.unsched.length * 10 + (X.evTight ? 8 : 0), t0 = JSON.stringify(S.trip), n = P.days.length + 1; let best = { s: bad(P), P, C, t: t0 };
  for (const st of new Set([evStart(p, n), addDays(p.ev.s, -1), p.ev.s])) { if (st <= evToday()) continue;
    for (let k = 0; k < n; k++) { const d = addDays(st, k); if (d < p.ev.s || d > p.ev.e || (evKp(p) && k === n - 1)) continue;
      S.trip = Object.assign(JSON.parse(t0), { start: st, end: addDays(st, n - 1), nd: 0 }); S.course = Object.assign({}, C, { days: [...C.days.slice(0, k), [], ...C.days.slice(k)] }); const Q = generatePlan(), s = bad(Q); if (s < best.s) best = { s, P: Q, C: S.course, t: JSON.stringify(S.trip) }; if (!s) break; }
    if (!best.s) break; }
  const free = X => X.days.filter(d => !d.stops.some(x => x.id && isSaved(x.id))).length;
  if (best.P !== P && free(best.P)) {   /* 늘린 뒤에도 빈 날이 남으면 코스 순서를 지키며 고르게 나눈다(행사 날은 반만) */
    S.trip = JSON.parse(best.t); const F = C.days.flat(), e = best.P.days.findIndex(d => d.stops.some(x => x.id === id)), W = best.P.days.map((d, i) => i === e ? .5 : 1), sum = W.reduce((a, b) => a + b, 0), D = W.map(() => []);
    let acc = 0, k = 0; W.forEach((w, i) => { acc += w; const to = i === W.length - 1 ? F.length : Math.round(F.length * acc / sum); while (k < to) D[i].push(F[k++]); });
    for (const ds of [D, []]) { S.course = Object.assign({}, C, { days: ds }); const Q = generatePlan(); if (bad(Q) <= best.s && free(Q) < free(best.P)) { best = { s: bad(Q), P: Q, C: S.course, t: best.t }; break; } }   // [] = 순서대로는 안 나뉘면(밤 명소가 돌아오는 날에 걸림 등) 자동으로 나눈다
  }
  S.trip = JSON.parse(best.t); S.course = best.C; S.plan = best.P; S.plan.sig = planSig(); return best.P !== P;
}
const evSaved = () => S.saved.filter(id => PBY[id] && PBY[id].ev && evLive(PBY[id]));
{ const _ge = generatePlan;
  generatePlan = function () {
    let P = _ge.apply(this, arguments); const L = evSaved(); if (!P || !L.length || noDate(S.trip)) return P;
    const miss = X => L.filter(id => evHit(PBY[id], S.trip.start, S.trip.end) && !X.days.some(d => d.r === PBY[id].r && openOn(PBY[id], d.date))).length;
    /* 여러 지역 여행: 행사 날에 그 지역에 있도록 지역 순서를 바꿔 본다 */
    const R = [...new Set(P.days.map(d => d.r))]; let m = miss(P);
    if (m && !S.orderManual && R.length > 1 && R.length < 5) { const o = S.order; for (const pm of permutations(R.length)) { S.order = pm.map(k => R[k]); S.orderManual = true; let Q = null; try { Q = _ge.apply(this, arguments); } finally { S.order = o; S.orderManual = false; } const k = Q ? miss(Q) : 99; if (k < m) { m = k; P = Q; if (!k) break; } } P.sig = planSig(); }
    L.forEach(id => evPut(P, id)); return P; }; }
/* 방금 행사를 담기 전까지 일정이 담은 곳과 맞았는지. 맞았으면 다시 짜지 않고 그 일정에 넣는다(손으로 바꾼 순서를 지킨다) */
function evFresh(id) { if (!S.plan || S.plan.fixed) return false; const sv = S.saved, o = S.order.slice(); try { S.saved = sv.filter(x => x !== id); savedRegions(); return S.plan.sig === planSig(); } finally { S.saved = sv; S.order = o; savedRegions(); } }
function evInto(id) { const ds = tripDates(); if (S.plan.days.length !== ds.length || !S.plan.days.some(d => d.r === PBY[id].r)) { S.plan = generatePlan(); return; } S.plan.days.forEach((d, i) => { d.date = ds[i]; }); delete S.plan.evTight; evPut(S.plan, id); S.plan.sig = planSig(); evRoom(id); }
/* 추천 코스·테마에 행사가 들어 있고 날짜를 안 정했으면 행사 날짜로 */
function evAlign() {
  if (!noDate(S.trip) || !S.plan) return; const p = S.saved.map(id => PBY[id]).find(x => x && evLive(x)); if (!p) return;
  evMove(p); S.plan = generatePlan(); persist(); renderAll(); setTimeout(() => toast(evw().set(evMD(S.trip.start))), 0);
}
/* 행사를 먼저 담고 추천 코스를 담으면 같은 지역 행사를 새 여행에 함께 넣는다. 행사만 담아 둔 여행이면 따로 남기지 않는다. 이미 짠 여행의 행사는 옮기지 않는다 */
function evCarry(rs, key, fn) {
  const L = S.plan || S.co ? [] : evSaved().filter(id => rs.includes(PBY[id].r)); if (!L.length) return fn();
  const had = tripList().some(t => t.id !== tripId() && t.course && (t.course.key === key || t.course.story === key)), only = !had && S.saved.length === L.length, sv = S.saved, od = S.order, t0 = tripId();
  if (only) { S.saved = []; S.order = []; }
  const o = fn(); if (!S.plan || (only ? !S.saved.length : tripId() === t0)) { if (only && !S.saved.length) { S.saved = sv; S.order = od; } return o; }
  if (S.plan.fixed) return o;
  const add = L.filter(id => !isSaved(id)); if (!add.length) return o; S.saved = S.saved.concat(add); savedRegions();
  const p = PBY[add[0]], n = S.plan.days.length; if (noDate(S.trip) || !add.every(id => evHit(PBY[id], S.trip.start, S.trip.end)) || (evKp(p) && n > 1 && S.trip.end === p.ev.s && !S.trip.pick)) evMove(p);
  if (S.course && S.course.exact) S.course = Object.assign({}, S.course, { shut: true });
  const ds = tripDates(); if (ds.length === n) { S.plan.days.forEach((d, i) => { d.date = ds[i]; }); delete S.plan.evTight; add.forEach(id => evPut(S.plan, id)); S.plan.sig = planSig(); evRoom(add[0]); } else S.plan = generatePlan();
  persist(); renderAll(); setTimeout(() => toast(evw().with(add.length > 1 ? add.length : pn(add[0]))), 0); return o;
}
{ const _lc = loadCourse; loadCourse = function (v) { const a = arguments; return evCarry([String(v).split(':')[0]], v, () => { const o = _lc.apply(this, a); evAlign(); return o; }); };
  const _tt = v3TakeTheme; v3TakeTheme = function (x) { if (x && x.days) x = Object.assign({}, x, { days: x.days.map(d => d.filter ? d.filter(i => !(PBY[i] && PBY[i].ev && !evLive(PBY[i]))) : d) });
    return evCarry(x && x.days ? [...new Set(x.days.flat().map(i => PBY[i] && PBY[i].r).filter(Boolean))] : [], x && x.id, () => { const o = _tt.call(this, x); evAlign(); return o; }); };
  const _at = ACT.v3Take; ACT.v3Take = function () { const a = arguments; return evCarry(S.aiRes && S.aiRes.o ? [S.aiRes.o.r] : [], '-', () => _at.apply(this, a)); };
  const _pd = placeDetail2; placeDetail2 = function (id) { return PBY[id] && PBY[id].ev ? evDetail(id) : _pd.apply(this, arguments); }; }
/* 여행 날짜와 안 맞아 못 넣은 행사: 플래너에 까닭과 '행사 날짜로' 단추 */
function evMissBox(P) { if (!P || P.fixed || S.co) return ''; const w = evw();
  return evSaved().filter(id => !P.days.some(d => d.stops.some(x => x.id === id))).slice(0, 2).map(id => `<div class="v3-fit ev-miss"><span class="t">${esc(w.miss(pn(id), evDates(PBY[id])))}</span><button type="button" class="g" data-act="evDate" data-v="${id}">${esc(w.move)}</button></div>`).join(''); }
ACT.evDate = id => { evMove(PBY[id]); S.plan = generatePlan(); S.ui.day = Math.max(0, S.plan.days.findIndex(d => d.stops.some(x => x.id === id))); persist(); renderAll(); toast(evw().set(evMD(S.trip.start))); };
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

/* ---------- 2026-12-24 K41 다가오는 행사 (대표 승인 시안): 테마 화면 위쪽에 한 줄(12-25), 누르면 달력 ----------
   날짜가 정해진 행사만. 여는 중인 것은 끝나는 날이 가까운 순, 나머지는 시작하는 날 순 */
const EU = { all: 0, m: '', d: '', x: 0, g: '', from: null, pos: null };
const EU_T = { ko: { h: '다가오는 행사', ln: n => `행사 ${n}`, fs: '축제', pv: '이전 달', nx: '다음 달', none: '이 달에는 날짜가 정해진 행사가 없어요', on: ['진행', '중'], m: m => `${m}월`, y: y => `${y}년 `, back: '테마', kp: 'K팝', kph: 'K팝 공연', kpn: '예매와 매진 여부는 공식 예매처에서 확인하세요' }, en: { h: 'Upcoming events', ln: n => `${n} event${n === 1 ? "" : "s"}`, fs: 'Festivals', pv: 'Previous month', nx: 'Next month', none: 'No events with set dates this month', on: ['On', 'now'], m: m => MON[m - 1], y: y => `${y} `, back: 'Themes', kp: 'K-pop', kph: 'K-pop concerts', kpn: 'Check tickets with the official seller' },
  zh: { h: '近期活动', ln: n => `活动 ${n}`, fs: '庆典', pv: '上个月', nx: '下个月', none: '本月暂无已定日期的活动', on: ['进行', '中'], m: m => `${m}月`, y: y => `${y}年 `, back: '主题', kp: 'K-pop', kph: 'K-pop 演出', kpn: '门票请在官方售票处确认' }, ja: { h: 'これからのイベント', ln: n => `イベント ${n}`, fs: '祭り', pv: '前の月', nx: '次の月', none: 'この月は日程が決まったイベントがありません', on: ['開催', '中'], m: m => `${m}月`, y: y => `${y}年 `, back: 'テーマ', kp: 'K-POP', kph: 'K-POP公演', kpn: 'チケットは公式販売元で確認してください' } };
const euT = () => EU_T[S.lang] || EU_T.en, euOn = p => p.ev.s <= evToday();
const euList = g => { const L = EVENTS.filter(p => evLive(p) && (!g || (g === 'kp' ? evKp(p) : isOv(p.r) === (g === 'abr')))); return [L.filter(euOn).sort((a, b) => a.ev.e.localeCompare(b.ev.e)), L.filter(p => !euOn(p)).sort((a, b) => a.ev.s.localeCompare(b.ev.s))]; };
const euRow = p => `<button type="button" class="eu-r" data-act="euOpen" data-v="${p.id}"><i class="eu-o${evKp(p) ? ' kp' : ''}"></i><span class="tx"><b>${esc(pn(p.id))}</b><span>${esc(rn(p.r))} · ${esc(evDates(p))}</span></span>${ICONS.right}</button>`;
/* 2026-12-25 대표: 코스 사이에 끼면 어색해서 위쪽 한 줄로. 여는 중인 것 먼저, 없으면 가장 가까운 것. 누르면 달력 */
function euHome(g) {
  const [A, B] = euList(g), n = A.length + B.length, t = euT(), p = A[0] || B[0]; if (!p) return '';
  const on = euOn(p), d = toDate(p.ev.s), e = toDate(p.ev.e), day = x => `${x.getMonth() + 1}.${x.getDate()}`;
  return `<button type="button" class="eu-l" data-act="euAll" data-v="${g || ''}"><span class="k${on ? ' on' : ''}">${esc(on ? t.on.join(/ko|en/.test(S.lang) ? ' ' : '') : day(d))}</span><span class="tx"><b>${esc(pn(p.id))}</b>${on ? `<small>~${day(e)}</small>` : ''}</span><span class="n">${esc(t.ln(n))} ›</span></button>`;
}
/* 2026-12-25 대표 "행사가 쭉 있으니까 불편하다 달력으로": 달력에서 날짜를 누르면 그날 열리는 행사만 아래에 나온다.
   한 주 넘게 여는 축제는 매일 점을 찍으면 달력이 꽉 차므로 시작하는 날에만 찍고, 그날 목록에서는 짧은 행사 뒤에 놓는다 */
const euLong = p => addDays(p.ev.s, 7) <= p.ev.e, euOnDay = (L, d) => L.filter(p => p.ev.s <= d && p.ev.e >= d), euDot = (L, d) => L.filter(p => euLong(p) ? p.ev.s === d : p.ev.s <= d && p.ev.e >= d);
const euMon = (m, n) => { const y = +m.slice(0, 4), k = +m.slice(5) - 1 + n; return `${y + Math.floor(k / 12)}-${String((k + 12) % 12 + 1).padStart(2, '0')}`; };
const euDays = m => { const n = new Date(+m.slice(0, 4), +m.slice(5), 0).getDate(); return Array.from({ length: n }, (_, i) => `${m}-${String(i + 1).padStart(2, '0')}`); };
/* 그 달에서 처음 보여 줄 날: 오늘 여는 것이 있으면 오늘, 아니면 점이 찍힌 첫날 */
const euFirst = (L, m) => { const t = evToday(), D = euDays(m).filter(d => d >= t); return D[0] === t && euOnDay(L, t).length ? t : D.find(d => euDot(L, d).length) || D.find(d => euOnDay(L, d).length) || ''; };
function euSet(m) { const L = euList(EU.g).flat(), t = evToday().slice(0, 7); EU.x = 0; EU.m = m || t; EU.d = euFirst(L, EU.m); if (!EU.d && !m && L.length) { EU.m = L.map(p => p.ev.s).sort()[0].slice(0, 7); EU.d = euFirst(L, EU.m); } }
function euPage() {
  const t = euT(), L = euList(EU.g).flat(), now = evToday(), N = g => euList(g).flat().length;
  if (!EU.m || EU.m < now.slice(0, 7) || (EU.d && EU.d < now)) euSet();
  const last = euList('').flat().map(p => p.ev.s).sort().pop() || now, D = euDays(EU.m), lab = `${S.lang === 'en' ? '' : t.y(EU.m.slice(0, 4))}${t.m(+EU.m.slice(5))}${S.lang === 'en' ? ' ' + EU.m.slice(0, 4) : ''}`;
  const cell = d => { const x = euOnDay(L, d), o = euDot(L, d), f = o.some(p => !evKp(p)), k = o.some(evKp), w = toDate(d).getDay();
    return `<button type="button" data-act="euDay" data-v="${d}" class="${d === EU.d ? 'on' : ''}${d === now ? ' td' : ''}${w ? '' : ' su'}" aria-pressed="${d === EU.d}" aria-label="${esc(`${evD(d)}, ${t.ln(x.length)}`)}"${d < now || !x.length ? ' disabled' : ''}><span>${+d.slice(8)}</span><em>${d < now ? '' : (f ? '<i class="eu-o"></i>' : '') + (k ? '<i class="eu-o kp"></i>' : '')}</em></button>`; };
  const day = EU.d ? euOnDay(L, EU.d).sort((a, b) => euLong(a) - euLong(b) || a.ev.e.localeCompare(b.ev.e)) : [], cut = !EU.x && day.length > 6 ? 5 : day.length;
  return `<button type="button" class="eu-b" data-act="euBack">${ICONS.left}<span>${esc(t.back)}</span></button><h1 class="v2-h1 sm">${esc(t.h)}</h1>
    <div class="v3-gseg eu-seg" role="tablist" aria-label="${esc(TL().seg.concat(t.kp).join(' · '))}">${[['', 0], ['dom', 1], ['abr', 2], ['kp', 3]].map(([k, i]) => `<button type="button" role="tab" aria-selected="${k === EU.g}" class="${k === EU.g ? 'on' : ''}" data-act="euG" data-v="${k}">${esc(i > 2 ? t.kp : TL().seg[i])} ${N(k)}</button>`).join('')}</div>
    <div class="eu-c"><div class="m"><button type="button" data-act="euMove" data-v="-1" aria-label="${esc(t.pv)}"${EU.m <= now.slice(0, 7) ? ' disabled' : ''}>${ICONS.left}</button><b aria-live="polite">${esc(lab)}</b><button type="button" data-act="euMove" data-v="1" aria-label="${esc(t.nx)}"${EU.m >= last.slice(0, 7) ? ' disabled' : ''}>${ICONS.right}</button></div>
    <div class="g">${T.wd.map((w, i) => `<span class="w${i ? '' : ' su'}">${esc(w)}</span>`).join('')}${'<span></span>'.repeat(toDate(D[0]).getDay())}${D.map(cell).join('')}</div>
    <div class="lg">${EU.g === 'kp' ? '' : `<span><i class="eu-o"></i>${esc(t.fs)}</span>`}<span><i class="eu-o kp"></i>${esc(t.kph)}</span></div></div>
    ${day.length ? `<h2 class="eu-m">${esc(evD(EU.d))} <small>${esc(t.ln(day.length))}</small></h2><div class="eu">${day.slice(0, cut).map(euRow).join('')}</div>${cut < day.length ? `<button type="button" class="eu-x" data-act="euMore">${esc(evw().more(day.length - cut))}</button>` : ''}` : `<p class="eu-n">${esc(t.none)}</p>`}
    <p class="ev-may">${esc(evw().may)}${EU.g === 'kp' ? '<br>' + esc(t.kpn) : ''}</p>`;
}
const euScroll = v => { const i = document.querySelector('.panel-in'); if (!v) return [panel.scrollTop, i ? i.scrollTop : 0, pin.scrollTop]; panel.scrollTop = v[0]; if (i) i.scrollTop = v[1]; pin.scrollTop = v[2]; };
ACT.euAll = g => { EU.home = euScroll(); EU.all = 1; EU.g = g || ''; euSet(); renderPanel(); euScroll([0, 0, 0]); track('klink_event_list', {}); };
ACT.euG = g => { EU.g = g || ''; const m = EU.m; euSet(m); if (!EU.d) euSet(); renderPanel(); };
/* 달력을 누를 때 화면이 위로 튀지 않게 보던 자리를 지킨다 */
const euRe = q => { const v = euScroll(); renderPanel(); euScroll(v); const e = q && document.querySelector(q); if (e && !e.disabled) e.focus({ preventScroll: true }); };
ACT.euMove = n => { euSet(euMon(EU.m, +n)); euRe(`.eu-c [data-act="euMove"][data-v="${n}"]`); };
ACT.euDay = d => { EU.d = d; EU.x = 0; euRe('.eu-c .on'); track('klink_event_day', {}); };
ACT.euMore = () => { EU.x = 1; euRe(); };
ACT.euBack = () => { EU.all = 0; renderPanel(); euScroll(EU.home || [0, 0, 0]); };
ACT.euOpen = id => { EU.from = id; EU.pos = euScroll(); track('klink_event_open', { event: id }); selectPlace(id); };
/* 행사 안내에서 뒤로 → 보던 행사 목록 자리로 */
const euReturn = () => { if (!EU.from || S.ui.tab !== 'map' || S.ui.sel !== EU.from) return false; const v = EU.pos; EU.from = null; S.ui.sel = null; S.ui.tab = 'theme'; persist(); renderAll(); euScroll(v); return true; };
{ const _g = go; go = function (tab) { if (tab === 'theme') EU.all = 0; EU.from = null; return _g.apply(this, arguments); };
  const _u = ACT.unsel; ACT.unsel = function () { return euReturn() ? undefined : _u.apply(this, arguments); }; }
