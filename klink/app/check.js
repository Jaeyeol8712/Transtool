'use strict';
/* =========================================================
   2026-12-27 대표 컨펌 K72·K73·K74·K76 — '그대로 가도 되는 여행 일정'
   K72 확인 끝난 코스 모아 보기(테마) · K73 짜 둔 일정 붙여 넣어 확인 · K74 떠나기 전 확인 · K76 비 오는 날로 바꾸기
   확인 여부는 facts.js factOk 하나로만 정한다. 모르는 것은 '확인 필요'로 두고 지어내지 않는다.
   ========================================================= */
const CK_T = {
  ko: { all: '확인 끝난 코스', sub: '모든 곳의 시간·요금을 확인했어요', n: n => `${n}개`, back: '테마로', seg: ['전체', '국내', '해외'], load: '불러오는 중…', none: '아직 없어요',
    rain: '비 오는 날로 바꾸기', rained: n => `${n}곳을 실내로 바꿨어요`, rainNo: '가까운 실내 장소를 찾지 못했어요', rainIn: '이미 실내 위주예요',
    pre: '떠나기 전 확인', preH: '떠나기 전에 볼 것', preOk: '모두 확인된 곳이에요', preS: '시간은 바뀔 수 있어요. 가기 전에 한 번 더 보세요', off: d => `${d}에 쉬어요`, hrs: '여는 시간 확인 필요', fee: '요금 확인 필요', rsv: '예약하고 가는 곳', src: '공식 안내', see: '보기' },
  en: { all: 'Fully checked routes', sub: 'Hours and fees checked for every stop', n: n => `${n}`, back: 'Themes', seg: ['All', 'Korea', 'Overseas'], load: 'Loading…', none: 'Nothing here yet',
    rain: 'Switch to rainy day', rained: n => `Moved ${n} stop(s) indoors`, rainNo: 'No indoor place found nearby', rainIn: 'Already mostly indoors',
    pre: 'Before you go', preH: 'Check before you go', preOk: 'Every stop is checked', preS: 'Hours can change. Please check once more before you go', off: d => `Closed on ${d}`, hrs: 'Check opening hours', fee: 'Check the fee', rsv: 'Reservation needed', src: 'Official info', see: 'View' },
  zh: { all: '已全部确认的路线', sub: '所有地点的时间和门票均已确认', n: n => `${n}条`, back: '主题', seg: ['全部', '韩国', '海外'], load: '加载中…', none: '暂无内容',
    rain: '改为雨天行程', rained: n => `已将${n}处换成室内`, rainNo: '附近没有合适的室内地点', rainIn: '已经以室内为主',
    pre: '出发前确认', preH: '出发前请确认', preOk: '所有地点均已确认', preS: '时间可能变动，出发前请再确认一次', off: d => `${d}休息`, hrs: '请确认开放时间', fee: '请确认费用', rsv: '需要预约', src: '官方信息', see: '查看' },
  ja: { all: '確認済みコース', sub: 'すべての場所の時間・料金を確認済み', n: n => `${n}件`, back: 'テーマへ', seg: ['すべて', '韓国', '海外'], load: '読み込み中…', none: 'まだありません',
    rain: '雨の日に変える', rained: n => `${n}か所を屋内に変えました`, rainNo: '近くに屋内の場所が見つかりません', rainIn: 'すでに屋内が中心です',
    pre: '出発前の確認', preH: '出発前に見ること', preOk: 'すべて確認済みです', preS: '時間は変わることがあります。出発前にもう一度ご確認ください', off: d => `${d}は休み`, hrs: '営業時間の確認が必要', fee: '料金の確認が必要', rsv: '予約が必要', src: '公式案内', see: '見る' } };
const ckT = () => CK_T[S.lang] || CK_T.en;

/* ---------- K72 확인 끝난 코스 (목록은 묶을 때 만든 klink/checked.json) ---------- */
const CK = { L: null, P: null, on: false, g: '', p: 1 };
function ckLoad() { if (!CK.P) CK.P = fetch('/klink/checked.json', { cache: 'no-cache' }).then(r => r.ok ? r.json() : { items: [] }).then(j => { CK.L = j.items || []; }).catch(() => { CK.L = []; }); return CK.P; }
const ckOf = g => (CK.L || []).filter(x => REGIONS[x.r] && x.d.flat().every(id => PBY[id]) && (!g || (g === 'abr') === isOv(x.r)));
function ckHome(g) {
  if (!CK.L) { ckLoad().then(() => { if (S.ui.tab === 'theme') renderPanel(); }); return ''; }
  const n = ckOf(g).length; return n ? `<button type="button" class="eu-l ck-l" data-act="ckAll" data-v="${g || ''}"><span class="k">${ICONS.check}</span><span class="tx"><b>${esc(ckT().all)}</b></span><span class="n">${esc(ckT().n(n))} ›</span></button>` : '';
}
function ckPage() {
  const t = ckT(), L = ckOf(CK.g), P = Math.max(1, Math.ceil(L.length / 6)), p = Math.min(P, CK.p);
  const tile = x => { const ph = regionCover(x.r); return `<button type="button" class="v3-tile" data-act="ckGo" data-v="${x.r}:${x.k}"><span class="ph" style="${ph ? `background-image:url('${esc(smallPh(ph.src))}')` : ''}"></span><b>${esc(rn(x.r))} ${esc(nn(x.d.length))}</b><small>${esc(x.d.flat().slice(0, 3).map(pn).join(' · '))}</small></button>`; };
  return `<button type="button" class="eu-b" data-act="ckBack">‹ ${esc(t.back)}</button><h1 class="v2-h1 sm">${esc(t.all)}</h1><p class="v3-sub">${esc(t.sub)}</p>
    <div class="v3-gseg" role="tablist">${['', 'dom', 'abr'].map((k, i) => `<button type="button" role="tab" aria-selected="${k === CK.g}" class="${k === CK.g ? 'on' : ''}" data-act="ckG" data-v="${k}">${t.seg[i]} ${ckOf(k).length}</button>`).join('')}</div>
    ${L.length ? `<div class="v3-tiles">${L.slice((p - 1) * 6, p * 6).map(tile).join('')}</div>` : `<p class="v3-load">${esc(t.none)}</p>`}
    ${P > 1 ? `<nav class="v3-pg"><button type="button" data-act="ckP" data-v="${p - 1}" aria-label="‹" ${p <= 1 ? 'disabled' : ''}>‹</button>${Array.from({ length: P }, (_, i) => i + 1).filter(i => i > p - 3 && i < p + 3).map(i => `<button type="button" data-act="ckP" data-v="${i}" class="${i === p ? 'on' : ''}">${i}</button>`).join('')}<button type="button" data-act="ckP" data-v="${p + 1}" aria-label="›" ${p >= P ? 'disabled' : ''}>›</button></nav>` : ''}`;
}
const ckTop = () => { renderPanel(); const p = document.getElementById('pin'); if (p) p.scrollTop = 0; };
Object.assign(ACT, {
  ckAll: g => { CK.on = true; CK.g = g || ''; CK.p = 1; track('klink_checked', { a: 'open' }); ckTop(); },
  ckBack: () => { CK.on = false; ckTop(); }, ckG: g => { CK.g = g; CK.p = 1; renderPanel(); }, ckP: n => { CK.p = +n; ckTop(); },
  ckGo: v => { const r = v.split(':')[0], go_ = () => { const k = v3Fresh(); if (!k) return; const w = tripKind(), n = isOv(r) ? 'ov' : w === 'visit' ? 'visit' : 'kr'; if (w !== n) { S.trip.kind = n; setKindTimes(S.trip, n); } CK.on = false; track('klink_checked', { a: 'take', region: r }); loadCourse(v); v3Kept(k); }; isOv(r) && !OV_READY ? ovLoad(go_) : go_(); } });

/* ---------- K76 비 오는 날: 그날의 바깥 장소를 가까운 실내로 (되돌리기 있음) ---------- */
ACT.rainDay = v => {
  const i = +v, d = S.plan.days[i], t = ckT(), back = undoSnap(), used = new Set(S.plan.days.flatMap(x => x.stops.map(s => s.id)).filter(Boolean));
  const out = d.stops.filter(s => s.id && s.k === 'place' && PBY[s.id] && !PBY[s.id].my && !PBY[s.id].ev && !COND.rain(PBY[s.id]));
  if (!out.length) { toast(t.rainIn); return; }
  const C = PLACES.filter(p => p.r === d.r && !p.ev && !p.far && !isFood(p) && !used.has(p.id) && COND.rain(p) && openOn(p, d.date) && p.best !== 'night'); let n = 0;
  out.forEach(s => { const a = PBY[s.id], b = C.filter(p => !used.has(p.id) && hav(a, p) < 12).map(p => [hav(a, p) + (p.c === 'cafe' ? 4 : 0) - (factOk(p.id) ? 2 : 0), p]).sort((x, y) => x[0] - y[0])[0]; if (!b) return;
    used.add(b[1].id); S.saved = S.saved.map(id => id === s.id ? b[1].id : id); if (!S.saved.includes(b[1].id)) S.saved.push(b[1].id); s.id = b[1].id; n++; });
  if (!n) { toast(t.rainNo); return; }
  S.course = null; S.plan.sig = planSig(); persist(); track('klink_rain', { n }); renderPanel(); if (isDesk()) renderStage(); undoBar(t.rained(n), back);
};

/* ---------- K74 떠나기 전 확인: 정한 일정에서 모르는 것·쉬는 날·예약만 ---------- */
ACT.preGo = async id => {
  if (id && id !== tripId()) { ACT.tripOpen(id); if (id !== tripId()) return; }
  const P = S.plan, t = ckT(); if (!P) return; try { await loadSpots([...new Set(P.days.map(d => d.r))]); } catch (e) {}
  const seen = new Set(), L = [];
  P.days.forEach((d, i) => d.stops.forEach(s => { const p = s.id && PBY[s.id]; if (!p || p.my || seen.has(p.id)) return; seen.add(p.id); const w = [];
    if (!openOn(p, d.date)) w.push(t.off(F.date(d.date))); if (!hoursKnown(p)) w.push(t.hrs); if (!feeKnown(p)) w.push(t.fee); if (p.bk) w.push(bkTxt(p)); else if (p.rsv) w.push(t.rsv); if (p.tr) w.push(trTxt(p));
    if (w.length) L.push([i, p, w, factSrc(spotOf(p.id).s)]); }));
  track('klink_before', { n: L.length });
  openModal(`<h3>${esc(t.preH)}</h3>${L.length ? `<ul class="ck-pre">${L.map(([i, p, w, sr]) => `<li><span class="tx"><b>${esc(pn(p.id))}</b><small>${esc(T.day(i + 1))} · ${esc(w.join(' · '))}</small></span>${sr ? `<a class="btn sm ghost" href="${esc(sr[1])}" target="_blank" rel="noopener">${esc(t.src)}</a>` : `<button type="button" class="btn sm ghost" data-p="${p.id}">${esc(t.see)}</button>`}</li>`).join('')}</ul>` : `<p class="ck-ok">${CHK_IC}<b>${esc(t.preOk)}</b></p>`}<p class="v3-note">${esc(t.preS)}</p>`,
    m => $$('[data-p]', m).forEach(b => b.onclick = () => { closeModal(); selectPlace(b.dataset.p); }));
};

/* ---------- K73 짜 둔 일정 붙여 넣어 확인 (한국어 화면). 붙인 글은 이 화면에서만 읽고 어디에도 보내거나 저장하지 않는다 ---------- */
const pkN = s => String(s).toLowerCase().replace(/[^0-9a-z가-힣ぁ-んァ-ヶ一-龥]/g, '');
let PK_IX = null;
function pkIndex() {
  if (PK_IX && PK_IX.n === PLACES.length) return PK_IX.m; const m = new Map(), put = (k, id) => { k = pkN(k); if (k.length < 2) return; const a = m.get(k) || []; if (!a.includes(id)) a.push(id); m.set(k, a); };
  PLACES.forEach(p => { if (p.ev || p.my) return; const ko = p.n.ko || ''; put(ko, p.id); const bare = ko.replace(/\s*[(（][^)）]*[)）]/g, ''); put(bare, p.id); bare.split(/[·,/]/).forEach(x => { if (pkN(x).length >= 3) put(x, p.id); }); const rk = REGIONS[p.r] && REGIONS[p.r].t[0]; if (rk && bare.startsWith(rk + ' ') && pkN(bare.slice(rk.length)).length >= 3) put(bare.slice(rk.length), p.id); if (p.n.en && pkN(p.n.en).length >= 5) put(p.n.en, p.id); });
  Object.entries(PLACE_ALIAS).forEach(([id, v]) => { if (PBY[id]) v.split(' ').forEach(x => pkN(x).length >= 3 && put(x, id)); }); if (PBY.bs_gwangan) put('광안리', 'bs_gwangan');
  PK_IX = { n: PLACES.length, m }; return m;
}
const PK_DAY = /(?:^|[^0-9])(\d{1,2})\s*일\s*차|day\s*\.?\s*(\d{1,2})|(첫|둘|셋|넷)째\s*날/i;
const PK_SKIP = /^(아침|점심|저녁|식사|조식|중식|석식|간식|숙소|호텔|체크인|체크아웃|휴식|이동|도착|출발|귀가|공항|집|카페|자유시간|자유일정|쇼핑|산책|관광|야경|택시|버스|지하철|기차|ktx|비행기|렌터카|렌트카)$/;
function pkParse(text) {
  const M = pkIndex(), toks = []; let day = 0, seenDay = false;
  String(text).slice(0, 4000).split(/\n/).forEach(line => {
    let s = line.trim(); if (!s) return; const h = PK_DAY.exec(s); if (h) { const n = h[1] || h[2] || { 첫: 1, 둘: 2, 셋: 3, 넷: 4 }[h[3]]; day = Math.max(0, Math.min(13, +n - 1)); seenDay = true; s = s.replace(PK_DAY, ' ').replace(/\(?\d{1,2}[./월]\s*\d{1,2}일?\s*(\([월화수목금토일]\))?\)?/g, ' '); }
    s.split(/→|➜|➡|⇒|>|~>|\||;|,|\/|\s[-–—]\s|•|▶/).forEach(x => { x = x.replace(/(오전|오후)?\s*\d{1,2}\s*(:\d{2}|시(\s*\d{1,2}분|\s*반)?)(\s*[~-]\s*\d{1,2}(:\d{2}|시))?/g, ' ').replace(/^[\s\-–—*·\d.)]+(?=[^\d])/, '').replace(/^(아침|점심|저녁|식사|숙소)\s*[:：]?\s+/, '').replace(/^[\s:：.\-]+|[\s:：.]+$/g, '').trim(); if (x) toks.push({ day, x }); });
  });
  const find = x => { const k = pkN(x); if (M.has(k)) return { ids: M.get(k), len: k.length }; let best = null; for (let L = Math.min(k.length, 20); L >= 3 && !best; L--) for (let a = 0; a + L <= k.length; a++) { const c = M.get(k.slice(a, a + L)); if (c) { best = { ids: c, len: L }; break; } }
    if (!best && k.length >= 3) { const ids = []; M.forEach((v, n) => { if (n.startsWith(k)) v.forEach(i => ids.includes(i) || ids.push(i)); }); if (ids.length && ids.length < 9) best = { ids, len: k.length }; }   /* '광안리' → 광안리해수욕장 */
    return best; };
  const F0 = toks.map(t => Object.assign(t, { f: PK_SKIP.test(pkN(t.x)) ? null : find(t.x), skip: PK_SKIP.test(pkN(t.x)) })), sc = {}, whole = pkN(text);
  F0.forEach(t => { if (t.f) new Set(t.f.ids.map(id => PBY[id].r)).forEach(r => { sc[r] = (sc[r] || 0) + 1 / t.f.ids.length; }); });
  Object.keys(sc).forEach(r => { if (whole.includes(pkN(REGIONS[r].t[0]))) sc[r] += 1.5; }); const top = Object.keys(sc).sort((a, b) => sc[b] - sc[a])[0];
  const days = [], miss = [], got = new Set();
  F0.forEach(t => { if (t.skip) return; const id = t.f && (t.f.ids.find(i => PBY[i].r === top) || (t.f.len >= 4 && t.f.ids.length === 1 ? t.f.ids[0] : null)); if (id) { if (got.has(id)) return; got.add(id); (days[t.day] = days[t.day] || []).push(id); } else if (pkN(t.x).length >= 2 && t.x.length <= 30 && !(REGIONS[top] && pkN(t.x) === pkN(REGIONS[top].t[0])) && !/^\d+박|여행( ?코스| ?일정)?$/.test(t.x)) miss.push(t.x); });
  return { r: top, days: Array.from(days, x => x || []).filter((x, i, a) => x.length || (seenDay && a.slice(i).some(y => y.length))), miss: [...new Set(miss)].slice(0, 12), seenDay };
}
ACT.pasteOpen = () => { track('klink_paste', { a: 'open' });
  openModal(`<h3>짜 둔 일정 확인하기</h3><p class="k-cal-s">일정을 붙여 넣으면 쉬는 날과 여는 시간, 먼 이동을 찾아 드려요</p>
    <textarea class="pk-in" id="pk-in" rows="8" maxlength="4000" aria-label="일정 붙여 넣기" placeholder="1일차 불국사 → 석굴암 → 황리단길&#10;2일차 첨성대 → 국립경주박물관"></textarea>
    <label class="pk-d">가는 날<input type="date" id="pk-d"></label><button type="button" class="btn block" id="pk-ok">확인하기</button><p class="v3-note">붙여 넣은 글은 저장하지 않아요</p><div id="pk-r" aria-live="polite"></div>`, m => {
    $('#pk-ok', m).onclick = () => { const b = $('#pk-ok', m), run = async () => { const R = pkParse($('#pk-in', m).value), box = $('#pk-r', m), d0 = $('#pk-d', m).value; b.disabled = false; b.textContent = '확인하기';
      if (!R.days.flat().length) { box.innerHTML = '<p class="pk-no"><b>아는 장소를 찾지 못했어요</b><br>장소 이름을 한 줄에 하나씩 적어 보세요</p>'; return; }
      const rs = [...new Set(R.days.flat().map(id => PBY[id].r))]; try { await loadSpots(rs); } catch (e) {} let bad = 0, unk = 0;
      const rows = R.days.map((ids, i) => { if (!ids.length) return ''; const date = d0 ? addDays(d0, i) : '';
        return `<li class="pk-day">${i + 1}일차${date ? ` · ${esc(F.date(date))}` : ''}</li>` + ids.map((id, k) => { const p = PBY[id], w = [], q = PBY[ids[k - 1]]; let st = 'ok';
          if (q) { const km = hav(q, p), mi = q.r === p.r ? legBetween(q, p, p.r).min : Math.round(km * .88 + 15); if (mi >= 60) { w.push(`앞 장소에서 약 ${F.dur(mi)}`); st = 'far'; } }
          if (!hoursKnown(p) || !feeKnown(p)) { w.unshift(`${!hoursKnown(p) ? '시간' : ''}${!hoursKnown(p) && !feeKnown(p) ? '·' : ''}${!feeKnown(p) ? '요금' : ''} 확인 필요`); if (st === 'ok') st = 'unk'; } else w.unshift(okTxt(id));
          const c = date ? (dayOff(p, date) ? '이날 쉬어요' : '') : (p.closed || []).length ? F.closed(p) : ''; if (c) { w.unshift(c); if (date) st = 'off'; } if (date && !inSeason(p, date)) { w.unshift('이 시기에는 운영하지 않아요'); st = 'off'; }
          if (st === 'off' || st === 'far') bad++; else if (st === 'unk') unk++;
          return `<li class="${st}"><i aria-hidden="true">${st === 'ok' ? '✓' : st === 'unk' ? '?' : '!'}</i><span><b>${esc(pn(id))}</b><small>${esc(w.join(' · '))}</small></span></li>`; }).join(''); }).join('');
      const n = R.days.flat().length, one = rs.length === 1;
      track('klink_paste', { a: 'check', n, bad }); box.innerHTML = `<p class="pk-sum"><b>${n}곳 가운데 ${bad ? `${bad}곳을 다시 보세요` : unk ? `${unk}곳은 확인이 필요해요` : '걸리는 곳이 없어요'}</b></p><ol class="pk-l">${rows}</ol>${R.miss.length ? `<p class="pk-m"><b>우리가 모르는 곳 ${R.miss.length}곳</b>${esc(R.miss.join(', '))}</p>` : ''}${one ? '<button type="button" class="btn block v3-blue" id="pk-take">이대로 일정에 담기</button>' : ''}`;
      const tk = $('#pk-take', m); if (tk) tk.onclick = () => { const r = rs[0], k = v3Fresh(); if (!k) return; const kd = isOv(r) ? 'ov' : 'kr'; if (tripKind() !== kd) { S.trip.kind = kd; setKindTimes(S.trip, kd); } if (d0) { S.trip.start = d0; S.trip.end = addDays(d0, Math.max(0, R.days.length - 1)); S.trip.pick = 1; } closeModal(); track('klink_paste', { a: 'take' }); loadMbtiPlan({ r, mbti: 'THEME', ppl: S.trip.people, days: R.days.filter(x => x.length) }); v3Kept(k); };
      box.scrollIntoView({ block: 'start', behavior: 'smooth' }); };
      if (!$('#pk-in', m).value.trim()) { $('#pk-in', m).focus(); return; } b.disabled = true; b.textContent = '확인하는 중…'; OV_READY ? run() : ovLoad(run); }; }); };
