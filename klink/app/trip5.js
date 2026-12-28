'use strict';
/* =========================================================
   2026-12-29 대표 지시 '지금 당장 할 수 있는 업무 20개' 중 K링크 —
   K111 하루 시간 · K112 걸리는 곳 한 번에 고치기 · K113 사진 넘기며 고르기 · K114 늦어졌어요 ·
   K115 이동수단 견주기 · K116 옆 도시 하루 더 · K117 담는 동안 며칠·얼마
   새로 저장하는 것은 없다(여행 안에 시간·이동수단만 함께 들어간다). 숫자는 모두 지금 일정 계산에서 나온 예상값.
   ========================================================= */
const T5 = {
  ko: { hr: '하루 시간', hrAll: '모든 날', hrOne: d => `${d}일차만`, hrS: '나서는 시각', hrE: '마치는 시각', hrS0: '집에서 나서기', hrE0: '집에 도착', hrFl: '비행기 시각', hrOk: '이 시간으로 하기', hrR: '처음 시간으로', hrFit: '갈 곳이 모두 들어가요', hrBad: n => `${n}곳이 시간에 걸려요`, hrD: '하루 시간을 바꿨어요',
    fx: n => `시간에 걸리는 곳 ${n}`, fxB: '한 번에 고치기', fxH: '이렇게 고칠게요', fxOk: '이대로 고치기', fxD: n => `${n}곳을 고쳤어요`, day: (a, b) => `${a}일차 → ${b}일차`, ord: d => `${d}일차 안에서 순서 바꿈`, alt: '가까운 곳으로 바꿈', out: '일정에서 빼기', left: '그대로 둠 · 확인 필요', over: '하루가 넘쳐요', fxNo: '고칠 자리를 찾지 못했어요',
    sw: '사진 넘기며 고르기', skip: '넘기기', take: '담기', prev: '되돌리기', swEnd: n => n ? `${n}곳을 담았어요` : '담은 곳이 없어요', swMk: '일정 만들기', swMore: '더 고르기', swX: '닫기',
    late: '늦어졌어요', lateH: '남은 일정 다시 맞추기', now: '지금 시각', next: '다음에 갈 곳', drop: '빼기', keep: '넣기', lateOk: '이대로 맞추기', lateD: '남은 일정을 다시 맞췄어요', dropped: '오늘은 못 가요', lateNo: '남은 곳이 없어요',
    mv: '어떻게 다닐까요?', mvA: '지하철·걷기', mvA2: '택시·걷기', mvT: '택시로만', mvO: '내 자동차', mvNow: '지금', mvW: n => `${n}명 약`, mvG: '기름값·주차비 따로', mvC: '요금 확인 필요', mvN: '여행지 안에서 움직이는 시간과 돈이에요. 예상값이라 실제와 다를 수 있어요', mvN2: '오가는 길도 차로 계산해요', mvPick: '이걸로', mvD: k => `${k} 기준으로 바꿨어요`,
    city: '옆 도시까지 하루 더', cityS: '마지막 날 뒤에 하루가 붙어요', cityAdd: '더하기', cityD: r => `${r} 하루를 더했어요`, ab: t => `이동 약 ${t}`, free: '교통비 없음',
    each: v => `1명 약 ${v}`, nofit: n => `${n}곳이 안 들어가요` },
  en: { hr: 'Day hours', hrAll: 'Every day', hrOne: d => `Day ${d} only`, hrS: 'Start', hrE: 'Finish', hrS0: 'Leave home', hrE0: 'Back home', hrFl: 'Flight time', hrOk: 'Use these hours', hrR: 'Reset hours', hrFit: 'Everything fits', hrBad: n => `${n} won't fit`, hrD: 'Hours updated',
    fx: n => `${n} timing issue${n > 1 ? 's' : ''}`, fxB: 'Fix all', fxH: 'Suggested fixes', fxOk: 'Apply fixes', fxD: n => `${n} fixed`, day: (a, b) => `Day ${a} → Day ${b}`, ord: d => `Reordered on day ${d}`, alt: 'Swapped for a nearby place', out: 'Remove from plan', left: 'Unchanged · please check', over: 'Day runs over', fxNo: 'No better spot found',
    sw: 'Pick by photo', skip: 'Skip', take: 'Save', prev: 'Undo', swEnd: n => n ? `${n} saved` : 'Nothing saved', swMk: 'Make plan', swMore: 'Keep picking', swX: 'Close',
    late: 'Running late', lateH: 'Re-time the rest of the day', now: 'Time now', next: 'Next stop', drop: 'Drop', keep: 'Keep', lateOk: 'Apply', lateD: 'Rest of the day re-timed', dropped: 'Not today', lateNo: 'No stops left',
    mv: 'How will you get around?', mvA: 'Subway + walk', mvA2: 'Taxi + walk', mvT: 'Taxi only', mvO: 'My car', mvNow: 'Now', mvW: n => `${n} people ~`, mvG: 'Fuel and parking extra', mvC: 'Check local fares', mvN: 'Time and cost within your destination. Estimates may differ', mvN2: 'Getting there also counted by car', mvPick: 'Use this', mvD: k => `Switched to ${k}`,
    city: 'Add a day in a nearby city', cityS: 'One more day after the last', cityAdd: 'Add', cityD: r => `Added a day in ${r}`, ab: t => `~${t} away`, free: 'No fare',
    each: v => `~${v} each`, nofit: n => `${n} won't fit` },
  zh: { hr: '每日时间', hrAll: '每一天', hrOne: d => `仅第${d}天`, hrS: '出门时间', hrE: '结束时间', hrS0: '从家出发', hrE0: '到家', hrFl: '航班时间', hrOk: '使用此时间', hrR: '恢复默认', hrFit: '全部都能安排', hrBad: n => `${n}处时间冲突`, hrD: '已更改每日时间',
    fx: n => `${n}处时间冲突`, fxB: '一键调整', fxH: '建议这样调整', fxOk: '确认调整', fxD: n => `已调整${n}处`, day: (a, b) => `第${a}天 → 第${b}天`, ord: d => `第${d}天内调整顺序`, alt: '换成附近地点', out: '从行程移除', left: '保持不变 · 需确认', over: '当天超时', fxNo: '没有找到合适的位置',
    sw: '看照片挑选', skip: '跳过', take: '收藏', prev: '撤销', swEnd: n => n ? `已选${n}处` : '还没有选择', swMk: '生成行程', swMore: '继续挑选', swX: '关闭',
    late: '晚了', lateH: '重新安排剩余行程', now: '现在时间', next: '下一站', drop: '移除', keep: '保留', lateOk: '确认', lateD: '已重新安排', dropped: '今天去不了', lateNo: '没有剩余地点',
    mv: '怎么移动？', mvA: '地铁+步行', mvA2: '出租车+步行', mvT: '只坐出租车', mvO: '自驾', mvNow: '当前', mvW: n => `${n}人约`, mvG: '油费·停车费另计', mvC: '需确认当地票价', mvN: '目的地内的移动时间和费用，为预估值', mvN2: '往返路程也按自驾计算', mvPick: '选这个', mvD: k => `已改为${k}`,
    city: '再加一天邻近城市', cityS: '加在最后一天之后', cityAdd: '添加', cityD: r => `已添加${r}一天`, ab: t => `车程约${t}`, free: '无交通费',
    each: v => `每人约${v}`, nofit: n => `${n}处排不下` },
  ja: { hr: '1日の時間', hrAll: 'すべての日', hrOne: d => `${d}日目だけ`, hrS: '出発', hrE: '終わり', hrS0: '家を出る', hrE0: '家に着く', hrFl: '飛行機の時刻', hrOk: 'この時間にする', hrR: '元の時間に戻す', hrFit: 'すべて入ります', hrBad: n => `${n}か所が時間に合いません`, hrD: '1日の時間を変えました',
    fx: n => `時間に合わない所 ${n}`, fxB: 'まとめて直す', fxH: 'このように直します', fxOk: 'この内容で直す', fxD: n => `${n}か所を直しました`, day: (a, b) => `${a}日目 → ${b}日目`, ord: d => `${d}日目の中で順番を変更`, alt: '近くの場所に変更', out: '日程から外す', left: 'そのまま · 要確認', over: '1日に収まりません', fxNo: '合う場所が見つかりません',
    sw: '写真で選ぶ', skip: 'スキップ', take: '追加', prev: '戻す', swEnd: n => n ? `${n}か所を追加しました` : 'まだ選んでいません', swMk: '日程を作る', swMore: '続けて選ぶ', swX: '閉じる',
    late: '遅れています', lateH: '残りの日程を合わせ直す', now: '今の時刻', next: '次に行く所', drop: '外す', keep: '入れる', lateOk: 'この内容にする', lateD: '残りの日程を直しました', dropped: '今日は行けません', lateNo: '残りの場所がありません',
    mv: 'どうやって回りますか？', mvA: '地下鉄+徒歩', mvA2: 'タクシー+徒歩', mvT: 'タクシーだけ', mvO: '自分の車', mvNow: '今', mvW: n => `${n}人で約`, mvG: 'ガソリン・駐車場代は別', mvC: '料金は要確認', mvN: '旅行先での移動時間と費用の予想です。実際と違うことがあります', mvN2: '往復も車で計算します', mvPick: 'これにする', mvD: k => `${k}に変えました`,
    city: '隣の街までもう1日', cityS: '最後の日の後に1日増えます', cityAdd: '追加', cityD: r => `${r}の1日を追加しました`, ab: t => `移動 約${t}`, free: '交通費なし',
    each: v => `1人約${v}`, nofit: n => `${n}か所が入りません` } };
const t5 = () => T5[S.lang] || T5.en;
const t5Won = v => S.lang === 'ko' ? manShort(v).replace(/만$/, '만원') : manShort(v);
const t5Edit = () => S.plan && !S.plan.fixed && S.plan.days && S.plan.days.length;
const t5Copy = x => JSON.parse(JSON.stringify(x));
/* 여행 정보까지 함께 되돌린다 */
function t5Undo() { const back = undoSnap(), tr = t5Copy(S.trip); return () => { S.trip = tr; back(); }; }

/* ---------- 시간에 걸리는 곳 찾기 (K111·K112·K114가 함께 쓴다) ---------- */
const FX_BAD = ['closed', 'shut', 'late', 'season'];
const fxFlag = o => (o.flags || []).find(f => FX_BAD.includes(f[0]));
function fxIssues(P) { const out = [];
  P.days.forEach((d, i) => { if (!d.stops.length) return; const c = dayOver(P, i), L = c.sc.rows.filter(o => o.e.id && PBY[o.e.id] && fxFlag(o)); L.forEach(o => out.push({ i, id: o.e.id, k: fxFlag(o)[0] })); if (c.over && !L.length) out.push({ i, id: null, k: 'over' }); });
  return out; }
const fxDayBad = (P, i) => { const c = dayOver(P, i); return c.sc.rows.filter(o => o.e.id && fxFlag(o)).length + (c.over ? 1 : 0); };
/* 하루가 넘칠 때 옮길 곳: 대표 장소가 아니고 길을 가장 많이 돌아가는 곳부터 */
function fxWorst(P, i) { const st = P.days[i].stops, stay = STAY_BY[P.stays[P.days[i].r]];
  return st.map((x, si) => ({ x, si })).filter(o => o.x.k === 'place' && o.x.at == null).map(o => { const a = locAt(st, o.si - 1, stay, -1), b = locAt(st, o.si + 1, stay, 1); return { si: o.si, v: (TOP.has(o.x.id) ? -1000 : 0) + detour(a, b, PBY[o.x.id], P.days[i].r) + PBY[o.x.id].h * 30 }; }).sort((a, b) => b.v - a.v)[0]; }
function fxAlt(P, i, si) { const was = S.plan; S.plan = P; try { return altOf(i, si); } catch (e) { return []; } finally { S.plan = was; } }
function fxPlan(P0) { const P = t5Copy(P0), log = [], skip = new Set();
  for (let g = 0; g < 24; g++) { const x = fxIssues(P).find(y => !skip.has(y.i + ':' + y.id) && !P.days[y.i].sp); if (!x) break;
    const d = P.days[x.i], w = x.id ? null : fxWorst(P, x.i), si = x.id ? d.stops.findIndex(s => s.id === x.id) : w ? w.si : -1; if (si < 0) { skip.add(x.i + ':' + x.id); continue; }
    const s = d.stops[si], p = PBY[s.id], base = fxDayBad(P, x.i); let done = false;
    /* 1 그날 안에서 순서만 바꿔 본다 */
    if (['shut', 'late', 'over'].includes(x.k)) { const keep = d.stops.slice(); for (let k = 0; k < keep.length && !done; k++) { if (k === si) continue; const c = keep.slice(); c.splice(si, 1); c.splice(k, 0, s); d.stops = c; if (!fxDayBad(P, x.i)) { done = true; log.push({ t: 'ord', id: s.id, i: x.i, k: x.k }); } } if (!done) d.stops = keep; }
    /* 2 같은 지역의 다른 날로 */
    if (!done && s.at == null) { const J = P.days.map((q, j) => j).filter(j => j !== x.i && P.days[j].r === d.r && !P.days[j].sp && openOn(p, P.days[j].date)).sort((a, b) => P.days[a].stops.length - P.days[b].stops.length); d.stops.splice(si, 1);
      for (const j of J) { const st = P.days[j].stops, b0 = fxDayBad(P, j); for (const at of new Set([bestInsertAt(P, j, s.id), 0, st.length])) { st.splice(at, 0, s); if (fxDayBad(P, j) <= b0 && !dayOver(P, j).sc.rows.some(o => o.e.id === s.id && fxFlag(o))) { done = true; log.push({ t: 'day', id: s.id, i: x.i, j, k: x.k }); break; } st.splice(at, 1); } if (done) break; }
      if (!done) d.stops.splice(si, 0, s); }
    /* 3 가까운 비슷한 곳으로 */
    if (!done && x.k !== 'over' && s.at == null) for (const q of fxAlt(P, x.i, si)) { const was = s.id; s.id = q.p.id; if (fxDayBad(P, x.i) < base) { done = true; log.push({ t: 'alt', id: was, to: q.p.id, i: x.i, k: x.k }); break; } s.id = was; }
    /* 4 하루가 넘치면 빼고, 나머지는 그대로 두고 알린다 */
    if (!done && x.k === 'over') { d.stops.splice(si, 1); P.unsched = P.unsched.filter(u => u.id !== s.id).concat({ id: s.id, why: 'full' }); log.push({ t: 'out', id: s.id, i: x.i, k: x.k }); done = true; }
    if (!done) { skip.add(x.i + ':' + x.id); log.push({ t: 'left', id: s.id, i: x.i, k: x.k }); } }
  return { P, log }; }
const fxWhy = k => ({ closed: T.fClosed, shut: T.fShut, late: T.fLate, season: T.fSeasonOff }[k] || t5().over);
ACT.fxAll = async () => { const P = S.plan, t = t5(); if (!t5Edit()) return; try { await loadSpots([...new Set(P.days.map(d => d.r))]); } catch (e) {}
  const { P: Q, log } = fxPlan(P), ok = log.filter(x => x.t !== 'left'); track('klink_fix_all', { n: ok.length, left: log.length - ok.length });
  const say = x => x.t === 'day' ? t.day(x.i + 1, x.j + 1) : x.t === 'ord' ? t.ord(x.i + 1) : x.t === 'alt' ? pn(x.to) : t[x.t];
  openModal(`<h3>${esc(ok.length ? t.fxH : t.fxNo)}</h3><ul class="t5-l">${log.map(x => `<li class="${x.t}">${ltPh(x.id, 48)}${x.t === 'alt' ? `<em class="ar">→</em>${ltPh(x.to, 48)}` : ''}<span><b>${esc(pn(x.id))}</b><small>${esc(fxWhy(x.k))}</small></span><i>${esc(say(x))}</i></li>`).join('')}</ul>${ok.length ? `<button type="button" class="btn block" id="fx-ok">${esc(t.fxOk)}</button>` : ''}<button type="button" class="btn block ghost" data-close>${esc(T.close)}</button>`, m => {
    const b = $('#fx-ok', m); if (b) b.onclick = () => { const back = t5Undo(); log.filter(x => x.t === 'alt').forEach(x => { S.saved = S.saved.map(y => y === x.id ? x.to : y); if (!S.saved.includes(x.to)) S.saved.push(x.to); }); S.course = null; S.plan = Q; Q.sig = planSig(); persist(); closeModal(); reDraw(); undoBar(t.fxD(ok.length), back); }; }); };

/* ---------- K111 하루 나서는 시각 · 마치는 시각 ---------- */
const hrTx = v => spHm(v);
function hrNow(P, i) { const h = hrOf(i) || [PACE[S.trip.pace].start, PACE[S.trip.pace].end], d = P.days[i]; return [d.first ? S.trip.arrT : h[0], d.last ? S.trip.depT : h[1]]; }
/* 정한 시간을 여행에 넣는다. all: 모든 날, 아니면 그날만 */
function hrSet(P, i, all, s, e) { const d = P.days[i], fresh = P.sig === planSig(), pc = PACE[S.trip.pace];
  if (all) { S.trip.hr = [s, e]; delete S.trip.hd; }
  else { const o = hrOf(i) || [pc.start, pc.end], n = o.slice(); if (d.first) S.trip.arrT = s; else n[0] = s; if (d.last) S.trip.depT = e; else n[1] = e; if (n[0] !== o[0] || n[1] !== o[1]) S.trip.hd = Object.assign({}, S.trip.hd, { [i]: n }); }
  P.days.forEach((q, k) => { if (!all && k !== i) return; const h = hrOf(k); if (h && h[1] < 19 && !q.last) q.stops = q.stops.filter(x => !(x.k === 'meal' && x.slot === 'dinner' && (x.sug || !x.id))); });
  if (fresh) P.sig = planSig(); }
ACT.dayHr = v => { const P = S.plan, i = +v, t = t5(); if (!t5Edit() || !P.days[i]) return; const home = tripAir().home, n = P.days.length; let all = n > 1 && !(S.trip.hd && S.trip.hd[i]), s, e;
  const load = () => { if (all) { const h = S.trip.hr || [PACE[S.trip.pace].start, PACE[S.trip.pace].end]; s = h[0]; e = h[1]; } else [s, e] = hrNow(P, i); }; load();
  const opt = (a, b, st, v) => { const o = []; for (let q = a; q <= b + .01; q += st) o.push(q); if (!o.some(q => Math.abs(q - v) < .01)) o.push(v); return o.sort((x, y) => x - y).map(q => `<option value="${q}"${Math.abs(q - v) < .01 ? ' selected' : ''}>${hrTx(q)}</option>`).join(''); };
  const test = () => { const tr = S.trip; S.trip = t5Copy(tr); const Q = t5Copy(P); try { hrSet(Q, i, all, s, e); return new Set(fxIssues(Q).filter(x => all || x.i === i).map(x => x.i + ':' + x.id)).size; } finally { S.trip = tr; } };
  const draw = m => { const d = P.days[i], f0 = !all && d.first, l0 = !all && d.last, bad = test(), X = q => ((q - 6) / 18 * 100).toFixed(1), fly = !home && (f0 || l0);
    m.innerHTML = `<div class="grab2"></div><button class="t2-x" data-close aria-label="${esc(T.close)}">×</button><h3>${esc(t.hr)}</h3>
      ${n > 1 ? `<div class="v3-gseg" role="group" aria-label="${esc(t.hr)}">${[[1, t.hrAll], [0, t.hrOne(i + 1)]].map(([k, l]) => `<button type="button" data-al="${k}" class="${!!k === all ? 'on' : ''}" aria-pressed="${!!k === all}">${esc(l)}</button>`).join('')}</div>` : ''}
      <div class="t5-day" aria-hidden="true"><i style="left:${X(Math.max(6, s))}%;right:${(100 - X(Math.min(24, e))).toFixed(1)}%"></i><u>6</u><u>12</u><u>18</u><u>24</u></div>
      <div class="t5-hs"><label><span>${esc(f0 ? (home ? t.hrS0 : t.hrFl) : t.hrS)}</span><select id="hr-s"${!home && f0 ? ' disabled' : ''}>${f0 ? opt(5, 15, 1, s) : opt(6, 13, .5, s)}</select></label><label><span>${esc(l0 ? (home ? t.hrE0 : t.hrFl) : t.hrE)}</span><select id="hr-e"${!home && l0 ? ' disabled' : ''}>${l0 ? opt(15, 24, 1, e) : opt(15, 23.5, .5, e)}</select></label></div>
      <p class="t5-ok${bad ? ' bad' : ''}" role="status">${bad ? ICONS.warn : ICONS.check}${esc(bad ? t.hrBad(bad) : t.hrFit)}</p>
      <button type="button" class="btn block" id="hr-ok">${esc(t.hrOk)}</button>${fly ? `<button type="button" class="btn block ghost" data-act="trip">${esc(T.editTrip)}</button>` : ''}${S.trip.hr || S.trip.hd ? `<button type="button" class="btn block ghost" id="hr-r">${esc(t.hrR)}</button>` : ''}`;
    $$('[data-close]', m).forEach(b => b.onclick = closeModal); $$('[data-al]', m).forEach(b => b.onclick = () => { all = b.dataset.al === '1'; load(); draw(m); });
    $('#hr-s', m).onchange = x => { s = +x.target.value; if (e < s + 2) e = Math.min(23.5, s + 2); draw(m); $('#hr-s', m).focus(); }; $('#hr-e', m).onchange = x => { e = +x.target.value; if (s > e - 2) s = Math.max(6, e - 2); draw(m); $('#hr-e', m).focus(); };
    $('#hr-ok', m).onclick = () => { const back = t5Undo(); hrSet(P, i, all, s, e); persist(); closeModal(); reDraw(); track('klink_hours', { all: all ? 1 : 0 }); undoBar(t.hrD, back); };
    const r = $('#hr-r', m); if (r) r.onclick = () => { const back = t5Undo(); delete S.trip.hr; delete S.trip.hd; persist(); closeModal(); reDraw(); undoBar(t.hrD, back); }; };
  openModal('<div></div>', m => { m.classList.add('t5-m'); draw(m); }); };

/* ---------- K114 늦어졌어요: 지금 시각부터 남은 곳을 다시 맞춘다 ---------- */
const lateDay = P => { if (!P || noDate(S.trip)) return -1; const td = ymd(new Date()); return P.days.findIndex(d => d.date === td); };
function latePlan(P0, i, si, now, drop) { const P = t5Copy(P0), d = P.days[i], stay = STAY_BY[P.stays[d.r]]; d.stops = d.stops.filter((s, k) => k < si || !drop.has(k)); const s = d.stops[si]; if (!s) return P;
  const a = locAt(d.stops, si - 1, stay, -1), b = s.id && PBY[s.id], leg = b ? legBetween(a, b, d.r).min / 60 : 0, at = Math.ceil((now + leg) * 12 - .01) / 12; s.at = s.at != null && !s.lt ? Math.max(s.at, at) : at; s.lt = 1; return P; }
ACT.lateGo = v => { const P = S.plan, i = v === undefined || v === '' ? lateDay(P) : +v, t = t5(), d = P && P.days[i]; if (!t5Edit() || !d) return; const c = new Date(), rows0 = scheduleDay(P, i).rows.filter(o => o.e.si != null); if (!rows0.length) { toast(t.lateNo); return; }
  let now = clamp(Math.ceil((c.getHours() + c.getMinutes() / 60) * 6) / 6, 6, 23), nx = rows0.find(o => o.end > now), si = (nx || rows0[rows0.length - 1]).e.si, drop = new Set(), auto = true;
  const bad = Q => { const x = dayOver(Q, i), L = x.sc.rows.filter(o => o.e.si != null && o.e.si >= si && fxFlag(o)); return { x, L, n: L.length + (x.over ? 1 : 0) }; };
  /* 못 들어가는 곳을 하나씩 뺀다: 문 닫는 곳 → 돌아가는 길이 긴 곳 */
  const trim = () => { drop = new Set(); for (let g = 0; g < 12; g++) { const Q = latePlan(P, i, si, now, drop), b = bad(Q); if (!b.n) break; const left = d.stops.map((s, k) => k).filter(k => k >= si && !drop.has(k)); if (left.length <= 1) break; const L = b.L.map(o => d.stops.findIndex(s => s.id && s.id === o.e.id)).filter(k => left.includes(k)); const pick = L.length ? L[L.length - 1] : left.filter(k => d.stops[k].id && !TOP.has(d.stops[k].id) && d.stops[k].k === 'place').pop(); drop.add(pick == null || pick < 0 ? left[left.length - 1] : pick); } };
  const draw = m => { if (auto) trim(); const Q = latePlan(P, i, si, now, drop), R = scheduleDay(Q, i).rows, y = m.scrollTop, opt = []; for (let q = 6; q <= 23; q += 1 / 6) opt.push(Math.round(q * 6) / 6); let k2 = si;
    const li = d.stops.map((s, k) => { if (k < si) return ''; const off = drop.has(k), o = off ? null : R.find(z => z.e.si === k2); if (!off) k2++; const f = o && fxFlag(o); return `<li class="${off ? 'off' : f ? 'bad' : ''}">${s.id ? ltPh(s.id, 44) : `<i class="lt-ph" style="--s:44px">${ICONS.food2}</i>`}<span><b>${esc(s.id ? pn(s.id) : s.slot === 'dinner' ? T.dinner : T.lunch)}</b><small>${esc(off ? t.dropped : o ? spHm(o.start) + (f ? ' · ' + fxWhy(f[0]) : '') : '')}</small></span><button type="button" data-dr="${k}" aria-pressed="${off}">${esc(off ? t.keep : t.drop)}</button></li>`; }).join('');
    m.innerHTML = `<div class="grab2"></div><button class="t2-x" data-close aria-label="${esc(T.close)}">×</button><h3>${esc(t.lateH)}</h3>
      <div class="t5-hs"><label><span>${esc(t.now)}</span><select id="lt-n">${opt.map(q => `<option value="${q}"${Math.abs(q - now) < .01 ? ' selected' : ''}>${spHm(q)}</option>`).join('')}</select></label><label><span>${esc(t.next)}</span><select id="lt-s">${d.stops.map((s, k) => `<option value="${k}"${k === si ? ' selected' : ''}>${esc(s.id ? pn(s.id) : s.slot === 'dinner' ? T.dinner : T.lunch)}</option>`).join('')}</select></label></div>
      <ul class="t5-l t5-late">${li}</ul><button type="button" class="btn block" id="lt-ok">${esc(t.lateOk)}</button>`; m.scrollTop = y;
    $$('[data-close]', m).forEach(b => b.onclick = closeModal); $('#lt-n', m).onchange = e => { now = +e.target.value; auto = true; draw(m); }; $('#lt-s', m).onchange = e => { si = +e.target.value; auto = true; draw(m); };
    $$('[data-dr]', m).forEach(b => b.onclick = () => { const k = +b.dataset.dr; auto = false; if (drop.has(k)) drop.delete(k); else if (d.stops.filter((s, q) => q >= si && !drop.has(q)).length > 1) drop.add(k); draw(m); });
    $('#lt-ok', m).onclick = () => { const back = t5Undo(), gone = [...drop].map(k => d.stops[k].id).filter(Boolean), Z = latePlan(P, i, si, now, drop); Z.unsched = Z.unsched.filter(u => !gone.includes(u.id)).concat(gone.filter(isSaved).map(id => ({ id, why: 'removed' }))); S.plan = Z; persist(); closeModal(); reDraw(); track('klink_late', { drop: drop.size }); undoBar(t.lateD, back); }; };
  openModal('<div></div>', m => { m.classList.add('t5-m'); draw(m); }); };

/* ---------- K115 이동수단 견주기 ---------- */
function mvOpts(P) { const D = P.days, ov = D.some(d => isOv(d.r)), sub = D.some(d => REGIONS[d.r].sub), car = !ov && tripAir().home && D.every(d => !REGIONS[d.r].fly && d.r !== 'ulleungdo'); return { ov, sub, L: ['auto'].concat(sub ? 'taxi' : [], car ? 'own' : []), now: S.trip.car && car ? 'own' : S.trip.mv === 'taxi' && sub ? 'taxi' : 'auto' }; }
function mvWith(k, fn) { const t0 = S.trip; S.trip = Object.assign({}, t0, { car: k === 'own' ? 1 : 0, mv: k === 'taxi' ? 'taxi' : '' }); try { return fn(); } finally { S.trip = t0; } }
const mvSum = (P, k) => mvWith(k, () => { let min = 0, c = 0; const n = ppl(); P.days.forEach((d, i) => { const sc = scheduleDay(P, i); min += sc.inMin; sc.rows.forEach(o => { const L = o.leg; if (L && !L.far && L.cost) c += L.group ? L.cost : L.cost * n; }); }); return { min, c: Math.round(c / 100) * 100 }; });
/* 견줄 것이 있을 때만(모두 걸어 다니는 날에는 값이 같다) */
const mvDiff = P => { const L = mvOpts(P).L; if (L.length < 2) return false; const a = L.map(k => mvSum(P, k)); return a.some(x => x.min !== a[0].min || x.c !== a[0].c); };
ACT.mvCmp = () => { const P = S.plan, t = t5(); if (!P) return; const O = mvOpts(P), R = O.L.map(k => Object.assign({ k }, mvSum(P, k))), mx = Math.max(1, ...R.map(x => x.min)), nm = k => k === 'own' ? t.mvO : k === 'taxi' ? t.mvT : O.sub ? t.mvA : t.mvA2, ic = { auto: O.sub ? ICONS.subway : ICONS.taxi, taxi: ICONS.taxi, own: LTI.car }; track('klink_mv_cmp', { n: R.length });
  openModal(`<h3>${esc(t.mv)}</h3><div class="t5-mv">${R.map(x => `<button type="button" data-k="${x.k}" aria-pressed="${x.k === O.now}"${x.k === O.now ? ' class="on"' : ''}><i>${ic[x.k]}</i><span><b>${esc(nm(x.k))}${x.k === O.now ? `<em>${esc(t.mvNow)}</em>` : ''}</b><span class="lt-bar"><i style="width:${Math.max(4, Math.round(x.min / mx * 100))}%"></i></span><small><b>${esc(F.dur(x.min))}</b>${esc(O.ov ? t.mvC : x.k === 'own' ? t.mvG : x.c ? `${t.mvW(ppl())} ${t5Won(x.c)}` : t.free)}</small></span></button>`).join('')}</div><p class="v3-note">${esc(t.mvN)}${O.L.includes('own') ? `. ${esc(t.mvN2)}` : ''}</p>`, m => {
    $$('[data-k]', m).forEach(b => b.onclick = () => { const k = b.dataset.k; if (k === O.now || !t5Edit()) { closeModal(); return; } const back = t5Undo(), fresh = P.sig === planSig(); S.trip.car = k === 'own' ? 1 : 0; S.trip.mv = k === 'taxi' ? 'taxi' : ''; if (fresh) P.sig = planSig(); persist(); closeModal(); reDraw(); track('klink_mv', { k }); undoBar(t.mvD(nm(k)), back); }); }); };

/* ---------- K116 옆 도시까지 하루 더 ---------- */
let CITY_C = { k: '', v: [] };
function cityNear(P) { const last = P.days[P.days.length - 1].r, has = new Set(P.days.map(d => d.r)), k = [...has].join() + (AROUND ? 1 : 0) + (S.trip.car ? 1 : 0); if (CITY_C.k === k) return CITY_C.v; if (!AROUND) return [];
  const v = Object.keys(REGIONS).filter(r => !has.has(r) && REGIONS[r].cc === REGIONS[last].cc && isOv(r) === isOv(last)).map(r => ({ r, tr: interRegion(last, r) })).filter(x => x.tr && x.tr.mode !== 'flight' && x.tr.min <= 120).map(x => { const D = ((aroundRegion(x.r) || {}).courses || []).map(crsDays).find(d => d[0] && d[0].filter(id => !PBY[id].ev).length >= 2); return D && Object.assign(x, { ids: D[0].filter(id => !PBY[id].ev).slice(0, 6) }); }).filter(Boolean).sort((a, b) => a.tr.min - b.tr.min || hav(REGIONS[last], REGIONS[a.r]) - hav(REGIONS[last], REGIONS[b.r])).slice(0, 4);
  CITY_C = { k, v }; return v; }
function cityAdd(x) { const P = S.plan, n = P.days.length, last = P.days[n - 1], fresh = P.sig === planSig(); last.last = false; const had = new Set(S.saved); S.trip.end = addDays(S.trip.end, 1); x.ids.forEach(id => { if (!S.saved.includes(id)) S.saved.push(id); }); savedRegions(); S.course = null; S.orderManual = 1; S.order = [...new Set(P.days.map(d => d.r).concat(x.r))].concat(S.order.filter(r => !P.days.some(d => d.r === r) && r !== x.r));
  P.days.push({ date: addDays(last.date, 1), r: x.r, first: false, last: true, transfer: true, stops: x.ids.filter(id => !isFood(PBY[id])).map(id => ({ k: 'place', id })) }); P.stays[x.r] = S.stayOv[x.r] && STAY_BY[S.stayOv[x.r]] ? S.stayOv[x.r] : bestStay(x.r, x.ids, false, true);
  const left = insertMeals(P, [n], x.ids.filter(id => isFood(PBY[id])), new Set(P.days.flatMap(d => d.stops.map(s => s.id)).filter(Boolean))); const gone = left.slice(); { const u = []; fitRegion(P, [n], u); gone.push(...u.map(q => q.id)); } S.saved = S.saved.filter(id => !gone.includes(id) || had.has(id));   /* 하루에 다 안 들어가는 곳은 담지 않는다 */ if (fresh) P.sig = planSig(); S.ui.day = n; }
ACT.cityMore = async () => { const P = S.plan, t = t5(); if (!t5Edit()) return; const L = cityNear(P); if (!L.length) return; track('klink_city', { a: 'open' });
  openModal(`<h3>${esc(t.city)}</h3><p class="k-cal-s">${esc(t.cityS)}</p><div class="list t5-ct">${L.map((x, k) => { const ph = regionCover(x.r); return `<button type="button" class="prow lt-bp" data-k="${k}"><span class="lt-rp"${ph ? ` style="background-image:url('${esc(smallPh(ph.src))}')"` : ''}></span><span class="tx"><span class="nm"><b>${esc(rn(x.r))}</b><em class="lt-km">${esc(t.ab(F.dur(x.tr.ride || x.tr.min)))}</em></span><span class="ds">${esc(x.ids.slice(0, 3).map(pn).join(' · '))}</span></span></button>`; }).join('')}</div>`, m => {
    $$('[data-k]', m).forEach(b => b.onclick = () => { const x = L[+b.dataset.k], back = t5Undo(); cityAdd(x); persist(); closeModal(); renderAll(); track('klink_city', { a: 'add', r: x.r }); undoBar(t.cityD(rn(x.r)), () => { back(); renderAll(true); }); }); }); };

/* ---------- 일정 화면에 붙이기 ---------- */
{ const _p = panelPlan; panelPlan = function () { let h = _p.apply(this, arguments); const P = S.plan; if (!P || !P.days || !/class="v3-day/.test(h)) return h; const t = t5(), i = clamp(S.ui.day, 0, P.days.length - 1), ed = !P.fixed;
    if (ed) { const w = hrNow(P, i); h = h.replace(/(<section class="v3-day on"[^>]*><div class="h"><b>[^<]*<\/b>(?:<small>[^<]*<\/small>)?)/, (z, a) => `${a}<button type="button" class="t5-hr" data-act="dayHr" data-v="${i}" aria-label="${esc(t.hr)}">${ICONS.clock}${hrTx(w[0])} – ${hrTx(w[1])}</button>`); }
    if (mvDiff(P)) h = h.replace(/<ul class="lt-m"><li>([\s\S]*?)<\/li>/, (z, a) => /class="walk"/.test(a) ? z : `<ul class="lt-m"><li class="t5-b"><button type="button" data-act="mvCmp">${a}${ICONS.right}</button></li>`);
    if (ed) { let n = 0; try { n = new Set(fxIssues(P).map(x => x.i + ':' + x.id)).size; } catch (e) { console.error(e); } if (n) h = h.replace(/<(?:button type="button"|section) class="v3-day/, z => `<button type="button" class="t5-fx" data-act="fxAll">${ICONS.warn}<span>${esc(t.fx(n))}</span><b>${esc(t.fxB)}</b></button>${z}`);
      if (lateDay(P) === i && P.days[i].stops.length) h = h.replace('<div class="v3-xb">', `<button type="button" class="t5-lt" data-act="lateGo" data-v="${i}">${ICONS.clock}${esc(t.late)}</button><div class="v3-xb">`);
      if (P.days.length < 14 && !S.co && cityNear(P).length) h = h.replace(/<button type="button" class="v3-re"/, z => `<button type="button" class="v3-re t5-city" data-act="cityMore"><span class="lt-phs" aria-hidden="true">${cityNear(P).slice(0, 3).map(x => { const ph = regionCover(x.r); return `<i class="lt-ph" style="--s:34px">${ph ? `<img src="${esc(smallPh(ph.src))}" alt="" width="34" height="34" loading="lazy" onerror="this.remove()">` : ''}</i>`; }).join('')}</span><span><b>${esc(t.city)}</b></span>${ICONS.right}</button>${z}`); }
    return h; }; }

/* ---------- K113 사진 넘기며 고르기 ---------- */
const swList = r => PLACES.filter(p => p.r === r && !p.na && !p.ev && !p.my && !p.shop && !isSaved(p.id) && (spotOf(p.id).s || {}).photo).sort((a, b) => (TOP.has(b.id) - TOP.has(a.id)) || ((a.far ? 1 : 0) - (b.far ? 1 : 0)) || (hoursKnown(b) - hoursKnown(a))).slice(0, 20);
ACT.swipe = async r => { const t = t5(); try { await loadSpots([r]); } catch (e) {} const L = swList(r); if (!L.length) return; let k = 0; const did = []; track('klink_swipe', { a: 'open', r });
  const face = (p, top) => { const s = spotOf(p.id).s || {}, ph = s.photo, one = S.lang === 'ko' && s.one ? s.one : pd(p.id), hr = okTxt(p.id); return `<div class="t5-card${top ? ' top' : ''}"${top ? '' : ' aria-hidden="true"'}><img src="${esc(ph.src)}" alt="${esc(ph.alt || pn(p.id))}" draggable="false"><small class="cr">${photoCredit(ph)}</small><div class="g"><h3>${esc(pn(p.id))}</h3><p>${esc([T.cats[p.c], feeShort(p), hr && /\d/.test(hr) ? hr : ''].filter(Boolean).join(' · '))}</p>${one ? `<p class="o">${esc(one)}</p>` : ''}</div>${top ? `<b class="st y">${esc(t.take)}</b><b class="st n">${esc(t.skip)}</b>` : ''}</div>`; };
  const act = (m, yes) => { const p = L[k]; if (!p) return; const c = $('.t5-card.top', m); if (yes) { S.saved.push(p.id); savedRegions(); persist(); track('klink_save', { region: r }); } did.push([k, yes]); k++; const quiet = matchMedia('(prefers-reduced-motion: reduce)').matches; if (c && !quiet) { c.classList.add('go'); c.style.transform = `translateX(${yes ? 120 : -120}%) rotate(${yes ? 14 : -14}deg)`; setTimeout(() => draw(m), 190); } else draw(m); };
  const draw = m => { const got = did.filter(x => x[1]).length, end = k >= L.length;
    m.innerHTML = `<div class="grab2"></div><button class="t2-x" data-close aria-label="${esc(T.close)}">×</button><div class="t5-hd"><b>${esc(rn(r))}</b><span>${Math.min(k + 1, L.length)} / ${L.length}</span></div>
      ${end ? `<div class="t5-end"><div class="lt-phs">${did.filter(x => x[1]).slice(0, 6).map(x => ltPh(L[x[0]].id, 56)).join('')}</div><b>${esc(t.swEnd(got))}</b>${S.saved.length ? `<button type="button" class="btn block" id="sw-mk">${esc(t.swMk)}</button>` : ''}<button type="button" class="btn block ghost" data-close>${esc(t.swX)}</button></div>`
      : `<div class="t5-st">${L[k + 1] ? face(L[k + 1]) : ''}${face(L[k], 1)}</div><div class="t5-act"><button type="button" class="n" data-s="0">${ICONS.x}<span>${esc(t.skip)}</span></button><button type="button" class="b" data-s="b"${did.length ? '' : ' disabled'} aria-label="${esc(t.prev)}">${ICONS.reset}</button><button type="button" class="y" data-s="1">${ICONS.heart}<span>${esc(t.take)}${got ? ` ${got}` : ''}</span></button></div>`}`;
    $$('[data-close]', m).forEach(b => b.onclick = () => { closeModal(); renderAll(); }); const mk = $('#sw-mk', m); if (mk) mk.onclick = () => { closeModal(); track('klink_swipe', { a: 'plan', n: got }); ACT.genPlan(); };
    $$('[data-s]', m).forEach(b => b.onclick = () => { if (b.dataset.s !== 'b') { act(m, b.dataset.s === '1'); return; } const x = did.pop(); if (!x) return; k = x[0]; if (x[1]) { S.saved = S.saved.filter(id => id !== L[k].id); savedRegions(); persist(); } draw(m); });
    const c = $('.t5-card.top', m); if (c) { let x0 = null, y0 = 0, dx = 0; c.onpointerdown = e => { if (e.target.closest('a')) return; x0 = e.clientX; y0 = e.clientY; dx = 0; try { c.setPointerCapture(e.pointerId); } catch (z) {} }; c.onpointermove = e => { if (x0 == null) return; dx = e.clientX - x0; if (Math.abs(dx) < 6) return; c.classList.add('drag'); c.style.transform = `translateX(${dx}px) rotate(${dx / 22}deg)`; c.classList.toggle('yy', dx > 40); c.classList.toggle('nn', dx < -40); };
      c.onpointerup = c.onpointercancel = e => { if (x0 == null) return; x0 = null; c.classList.remove('drag'); if (e.type === 'pointerup' && Math.abs(dx) > 80) act(m, dx > 0); else { c.style.transform = ''; c.classList.remove('yy', 'nn'); } }; } };
  openModal('<div></div>', m => { m.classList.add('t5-sw'); draw(m); const sc = m.parentNode; if (sc) sc.addEventListener('click', e => { if (e.target === sc) renderAll(); }); }); };
{ const _m = panelMap0; panelMap0 = function () { const h = _m.apply(this, arguments); if (S.ui.sel || S.ui.lvl !== 'region' || condList().length || fltKind() !== 'all') return h; const r = S.ui.r, L = swList(r); if (L.length < 4) return h; const i = h.lastIndexOf('<div class="sec">'); if (i < 0) return h; const j = h.indexOf('<div class="list"', i);
    if (j < 0) return h; return `${h.slice(0, j)}<button type="button" class="t5-swb" data-act="swipe" data-v="${r}"><span class="lt-phs" aria-hidden="true">${L.slice(0, 3).map(p => ltPh(p.id, 34)).join('')}</span><b>${esc(t5().sw)}</b>${ICONS.right}</button>${h.slice(j)}`; }; }

/* ---------- K117 담는 동안 며칠이면 되는지 · 한 명 얼마쯤인지 ---------- */
let PICK = { k: '', v: null, t: 0 };
const pickKey = () => JSON.stringify([S.saved, S.trip.start, S.trip.end, S.trip.pick, S.trip.nd, S.trip.pace, S.trip.people, S.trip.arr, S.trip.arrT, S.trip.depT, S.trip.car, S.trip.mv, S.trip.hr]);
function pickCalc() { const ids = S.saved.filter(id => PBY[id]); if (!ids.length || ids.length > 40) return null; const cur = tripDates().length, set = !noDate(S.trip) && S.trip.pick; let best = null;
  const at = n => { const P = v3Try(n); if (!P) return null; const l = v3LeftN(P) + P.unsched.filter(u => u.why === 'meals').length * .5; return { n, P, l }; };
  if (set) best = at(cur); else for (let n = v3MinDays(); n <= 7; n++) { const x = at(n); if (x && (!best || x.l < best.l)) best = x; if (best && !best.l) break; }
  if (!best) return null; const c = estOn(best.P) ? autoItems(best.P).reduce((a, x) => a + (x.cat !== 'stay' && x.amt || 0), 0) / ppl() : 0; return { n: best.n, left: set ? Math.ceil(best.l) : 0, c: Math.round(c / 1000) * 1000 }; }
const pickTx = v => { const t = t5(); return v.left ? `${F.nights(v.n)} · ${t.nofit(v.left)}` : [F.nights(v.n), v.c ? t.each(t5Won(v.c)) : ''].filter(Boolean).join(' · '); };
function pickShow() { const L = [...document.querySelectorAll('#k-tray .tx small, .ks-hd .t5-pk')]; if (!L.length) return; const k = pickKey(); if (PICK.k === k) { if (PICK.v) L.forEach(e => { e.textContent = pickTx(PICK.v); e.classList.add('t5-pk'); e.classList.toggle('bad', !!PICK.v.left); }); return; }
  clearTimeout(PICK.t); PICK.t = setTimeout(() => { if (PICK.k === k) return; let v = null; try { v = pickCalc(); } catch (e) { console.error(e); } PICK = { k, v, t: 0 }; if (pickKey() === k) pickShow(); }, 120); }
{ const _c = renderChrome; renderChrome = function () { const r = _c.apply(this, arguments); try { pickShow(); } catch (e) {} return r; }; const _p = renderPanel; renderPanel = function () { const r = _p.apply(this, arguments); try { pickShow(); } catch (e) {} return r; }; }
