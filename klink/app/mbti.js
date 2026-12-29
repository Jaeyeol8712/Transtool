/* 2026-12-18 대표 지시: MBTI 여행 성향 테스트(/mbti-travel-test.html)와 K링크 연결.
   테스트 결과(회원은 계정 at_story_me.travel, 비회원은 이 기기 at_mbti)를 읽어 국내 지역 장소를 성향 순서로 보여 주고, 성향 맞춤 코스를 바로 짠다.
   유형·가중치는 테스트 페이지 TYPES 와 같다(바꾸면 둘 다 고친다). */
const MBTI_T = {
  ANJ: { name: '정상 정복 떠몽이', pace: 5, w: { nature: 3, night: 1.2, fun: 1.4, palace: 1, food: 1, cafe: .6, shop: .5 } },
  ANF: { name: '바람 따라 탐험가 떠몽이', pace: 5, w: { nature: 3, fun: 1.6, night: 1, food: 1.2, cafe: .8, palace: .7, shop: .5 } },
  ACJ: { name: '도시 정복 플래너 떠몽이', pace: 5, w: { palace: 3, night: 1.8, shop: 1.4, fun: 1.4, food: 1.2, cafe: .7, nature: .6 } },
  ACF: { name: '골목 탐험가 떠몽이', pace: 4, w: { shop: 2.6, food: 1.8, night: 1.6, palace: 1.2, cafe: 1.2, fun: 1, nature: .6 } },
  RNJ: { name: '숲속 산책러 떠몽이', pace: 3, w: { nature: 3, cafe: 1.8, palace: 1.2, food: 1, night: .5, shop: .4, fun: .4 } },
  RNF: { name: '바다멍 떠몽이', pace: 3, w: { nature: 2.8, cafe: 2.4, food: 1.2, night: 1, fun: .5, palace: .5, shop: .5 } },
  RCJ: { name: '감성 카페 큐레이터 떠몽이', pace: 3, w: { cafe: 3, palace: 2, shop: 1.2, food: 1.2, night: 1, nature: .8, fun: .4 } },
  RCF: { name: '느긋한 미식가 떠몽이', pace: 3, w: { food: 3, night: 1.6, shop: 1.4, cafe: 1.4, palace: .8, nature: .7, fun: .6 } }
};
function myMbti() {
  let v = null;
  try { const m = JSON.parse(localStorage.getItem('at_story_me') || 'null'); if (m && m.travel && m.travel.mbti) v = m.travel; } catch (e) {}
  if (!v) try { v = JSON.parse(localStorage.getItem('at_mbti') || 'null'); } catch (e) {}
  if (!v || !/^[EI][SN][TF][JP]$/.test(v.mbti || '')) return null;
  const id = (v.mbti[0] === 'E' ? 'A' : 'R') + (v.mbti[1] === 'S' ? 'C' : 'N') + (v.mbti[3] === 'J' ? 'J' : 'F');
  const t = Object.assign({ mbti: v.mbti, id, crowd: v.mbti[0] === 'E' ? 'hot' : 'quiet', night: null }, MBTI_T[id]);
  /* 2026-12-23 답 12개로 만든 세부 값(이 기기의 테스트 결과와 MBTI 가 같을 때만): 같은 유형이라도 코스가 달라진다 */
  let p = v.p; if (!p) try { const d = JSON.parse(localStorage.getItem('at_mbti') || 'null'); if (d && d.mbti === v.mbti) p = d.p; } catch (e) {}
  if (p && p.w) { if (p.pace >= 3 && p.pace <= 5) t.pace = p.pace; if (['hot', 'quiet', 'mix'].includes(p.crowd)) t.crowd = p.crowd; t.night = p.night ? 1 : 0; t.w = Object.assign({}, t.w); for (const k in t.w) if (p.w[k] > 0 && p.w[k] < 9) t.w[k] = +p.w[k]; t.deep = 1; }
  return t;
}
const mbPace = t => !t ? 'normal' : t.deep ? { 3: 'relax', 4: 'normal', 5: 'full' }[t.pace] : t.mbti[3] === 'J' ? 'normal' : 'relax';
const mbLine = t => `하루 ${t.pace}곳 · ${{ hot: '활기찬 곳', quiet: '한적한 곳', mix: '활기·한적 반반' }[t.crowd]}${t.night == null ? '' : t.night ? ' · 야경 한 곳' : ' · 밤엔 일찍 쉬기'}`;
const mbtiOn = r => S.lang === 'ko' && r ? myMbti() : null;   // 한국어 화면에서 (2026-12-18 해외도)
const mbtiW = (t, p) => (t.w[p.c] || .5) - (p.far ? .8 : 0);
/* 위쪽 칩: 내 여행 성향(있을 때만). 누르면 테스트 결과 다시 보기 */
function mbtiChip() { if (S.lang !== 'ko') return ''; const t = myMbti(); return t ? `<button class="v2-chip mb-chip" data-act="mbtiMenu" aria-label="내 여행 성향 ${esc(t.mbti)} · 바꾸기">${esc(t.mbti)}</button>` : `<a class="v2-chip mb-chip off" href="/mbti-travel-test.html" aria-label="MBTI 여행 성향 테스트">MBTI ＋</a>`; }
/* 내 여행 성향: 다시 테스트 / 지우기 (회원은 계정에서도 지움) */
ACT.mbtiMenu = () => {
  const t = myMbti(); if (!t) { location.href = '/mbti-travel-test.html'; return; }
  openModal(`<img class="mb-m-i" src="/assets/mong/${t.id.toLowerCase()}.webp" alt="${esc(t.name)}" width="132" height="132"><p class="mb-m-k">${esc(t.mbti)}</p><h3 style="margin:0 0 4px;text-align:center">${esc(t.name)}</h3><p style="margin:0 0 14px;text-align:center;font-size:var(--f3);color:#4b5563;text-wrap:balance">${esc(mbLine(t))}</p><a class="btn block" href="/mbti-travel-test.html" style="text-decoration:none">다시 테스트</a><button class="btn block ghost" style="margin-top:8px" id="mb-del">지우기</button><button class="btn block ghost" style="margin-top:8px" data-close>닫기</button>`, m => {
    $('#mb-del', m).onclick = () => { mbtiClear(); closeModal(); renderChrome(); renderPanel(); toast('여행 성향을 지웠어요'); };
  });
};
/* 12-24 K36: ＋ 를 누르면 K링크 안에서 네 글자를 고른다. 모르면 12문항 테스트로. 저장은 테스트와 같은 at_mbti (이 기기에만) */
ACT.mbtiPick = () => {
  const P = [['E', '밖에서 힘이 나요', 'I', '쉬어야 힘이 나요'], ['S', '눈에 보이는 것', 'N', '분위기와 상상'], ['T', '따져 보고 결정', 'F', '마음 가는 대로'], ['J', '계획대로', 'P', '그때그때']], v = ['', '', '', ''];
  openModal(`<h3>여행 MBTI 고르기</h3><div class="mb-pk">${P.map((p, i) => `<div role="group">${[0, 2].map(k => `<button type="button" data-i="${i}" data-c="${p[k]}" aria-pressed="false"><b>${p[k]}</b><small>${p[k + 1]}</small></button>`).join('')}</div>`).join('')}</div>
    <button type="button" class="btn block" id="mb-ok" disabled>네 가지를 골라 주세요</button><a class="btn block ghost" href="/mbti-travel-test.html" style="margin-top:8px;text-decoration:none">잘 모르겠어요 · 12문항 테스트</a><p class="mb-pkn">공식 MBTI 검사 아님</p>`, m => {
    const ok = $('#mb-ok', m);
    $$('.mb-pk button', m).forEach(b => b.onclick = () => { v[+b.dataset.i] = b.dataset.c; $$(`.mb-pk [data-i="${b.dataset.i}"]`, m).forEach(x => x.setAttribute('aria-pressed', x === b)); const d = v.every(Boolean); ok.disabled = !d; ok.textContent = d ? `${v.join('')} 떠몽이로 시작하기` : '네 가지를 골라 주세요'; });
    ok.onclick = () => { const mb = v.join(''), id = (v[0] === 'E' ? 'A' : 'R') + (v[1] === 'S' ? 'C' : 'N') + (v[3] === 'J' ? 'J' : 'F'); try { localStorage.setItem('at_mbti', JSON.stringify({ mbti: mb, type: id, at: new Date().toISOString() })); } catch (e) {} closeModal(); renderChrome(); renderPanel(); toast(`${mb} 성향으로 코스를 골라 드려요`); track('klink_mbti_pick', { mbti: mb }); };
  });
};
function mbtiClear() {
  try { localStorage.removeItem('at_mbti'); } catch (e) {}
  let a = null; try { const m = JSON.parse(localStorage.getItem('at_story_me') || 'null'); if (m) { m.travel = null; localStorage.setItem('at_story_me', JSON.stringify(m)); } a = JSON.parse(localStorage.getItem('at_story_auth') || 'null'); } catch (e) {}
  if (a && a.access_token) fetch(AI_API + '/me/travel-type', { method: 'DELETE', headers: { Authorization: 'Bearer ' + a.access_token } }).catch(() => {});
  track('klink_mbti_clear', {});
}
/* 홈: '가고 싶은 여행지를 AI에게 물어보고 추천 받으세요' — 질문 → AI가 K링크 지역 하나와 날짜·기간·인원을 뽑음 → 그 지역 AI 맞춤 코스(성향 = MBTI 테스트 결과) */
function aiHomeCard() {
  /* 2026-12-19 대표: 홈 첫 화면의 주인공은 떠몽이(A.I) — 파란 카드, 성향 반영 표시, 예시 질문, 날짜·인원 */
  if (S.lang !== 'ko') return '';
  const t = myMbti(), ds = tripDates();
  const ex = ['부모님과 2박', '비 오는 날', '조용한 바다'];
  return `<section class="ai-ask ai2" aria-labelledby="ai-ask-h">
    <div class="ai2-hd"><img class="ai2-av" src="/klink/img/ttmong.webp" alt="떠몽이" width="56" height="56" loading="lazy">
      <div class="ai2-tt"><div class="ai2-tag"><span class="ai-b">AI</span>${t ? `<button class="ai-ask-mb" data-act="mbtiMenu"><b>${esc(t.mbti)}</b> 성향 반영 중</button>` : '<a href="/mbti-travel-test.html">MBTI 성향 넣으면 더 잘 맞아요 ›</a>'}</div>
      <p class="ai-ask-h" id="ai-ask-h">떠몽이(A.I)에게 여행을 물어보세요</p></div></div>
    <form class="ai-ask-in" onsubmit="event.preventDefault();ACT.aiAsk()"><input id="ai-q" type="text" maxlength="100" autocomplete="off" enterkeyhint="send" placeholder="예: 주말에 바다 보며 쉬기" aria-label="떠몽이(A.I)에게 여행 물어보기"><button type="submit">코스 받기</button></form>
    <div class="ai2-ex">${ex.map(x => `<button type="button" data-act="aiEx" data-v="${esc(x)}">${esc(x)}</button>`).join('')}</div>
    <div class="ai2-opt"><button type="button" data-act="v2date">${ICONS.cal}${esc(T.mdShort(toDate(ds[0])))} – ${esc(T.mdShort(toDate(ds[ds.length - 1])))}</button><button type="button" data-act="trip">${esc(S.trip.people || 2)}명</button></div></section>`;
}
ACT.aiEx = v => { const el = document.getElementById('ai-q'); if (el) { el.value = v; } ACT.aiAsk(); };
ACT.aiAsk = async () => {
  const el = document.getElementById('ai-q'), q = el ? el.value.trim() : '';
  if (q.length < 2) { if (el) el.focus(); toast('가고 싶은 곳이나 하고 싶은 것을 적어 주세요'); return; }
  const t = myMbti(), regs = REGION_IDS.filter(r => REGIONS[r]).map(r => [r, rn(r), isOv(r) ? countryName(REGIONS[r].cc) : '한국']);
  S.ui.aiFail = 0; toast('떠몽이(A.I)가 질문을 읽고 있어요…'); track('klink_ai_ask', { mbti: t ? t.mbti : '' });
  let j = null;
  try { const res = await fetch(AI_API + '/ai/ask', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ q, mbti: t ? t.mbti : '', today: ymd(new Date()), regions: regs }) }); j = res.ok ? await res.json() : null; } catch (e) {}
  if (!j || !REGIONS[j.region]) { aiLog({ q, src: 'fail' }); if (askRule(q)) return; S.ui.aiFail = 1; $$('.toast').forEach(x => x.remove()); renderPanel(); return; }
  const RD = askRead(q); { const f = askFix(q, j.region); if (f !== j.region) { j.region = f; j.why = ''; } }   /* 2026-12-29 K134 빼 달라는 곳·출발지·거리는 우리가 한 번 더 본다 */
  const r = j.region, ov = isOv(r);
  // 날짜: 질문에 있으면 그대로, 기간만 있으면 지금 시작일에 맞춰, 없으면 지금 K링크 날짜 그대로(위쪽 날짜 칩에서 바꿀 수 있음)
  const hd = S.ui.hd;   /* 12-28 대표: 첫 화면에서 고른 날짜가 있으면 그 날짜로 */
  if (hd) { S.trip.start = hd.s; S.trip.end = hd.e; S.trip.nd = 0; S.trip.pick = 1; }
  else if (j.start) { S.trip.start = j.start; S.trip.nd = 0; }
  const len = tripDates().length - 1;
  { const nq = nightsOf(q); if (nq != null) j.nights = nq; }   /* K99 */
  if (!hd && (j.start || j.nights != null)) S.trip.end = addDays(S.trip.start, j.nights != null ? Math.min(6, j.nights) : Math.min(6, Math.max(0, len)));
  if (j.people || RD.people) S.trip.people = RD.people || j.people;
  if (!ov && RD.home) { S.trip.arr = RD.home; S.trip.dep = RD.home; } if (RD.noCar || RD.rail) S.trip.car = 0; else if (!ov && RD.car) S.trip.car = 1; if (RD.easy) S.trip.easy = 1; if (RD.won) S.trip.money = RD.won;
  S.trip.kind = ov ? 'ov' : 'kr'; setKindTimes(S.trip, S.trip.kind); S.ui.scope = ov ? 'ov' : 'kr';
  const A = { pace: RD.pace || mbPace(t), crowd: RD.quiet ? 'quiet' : t ? t.crowd : 'mix', comp: j.comp || '', wish: j.wish || q.slice(0, 60), q };
  S.aiAsk = A; S.aiAskWhy = j.why || askSay(RD, r);
  const go2 = () => aiCourse(r, A);
  if (ov) ovLoad(go2); else go2();   // ovLoad 는 이미 받아 둔 상태면 바로 go2 를 부른다. 두 번 부르면 카드 없이 플래너로 들어가 버림(12-23 고침)
};
ACT.aiPickRegion = () => {
  const ov = S.ui.scope === 'ov', rs = (ov ? OV_IDS : REGION_IDS.filter(r => !isOv(r))).filter(r => PLACES.some(p => p.r === r));
  const top = (ov ? ['tokyo', 'osaka', 'fukuoka', 'danang', 'bangkok', 'taipei'] : ['jeju', 'busan', 'seoul', 'gangneung', 'gyeongju', 'yeosu']).filter(r => rs.includes(r));
  openModal(`<h3 style="margin:0 0 10px">어디로 갈까요?</h3><div class="ai-pick">${[...top, ...rs.filter(r => !top.includes(r)).sort((a, b) => rn(a).localeCompare(rn(b), 'ko'))].map(r => `<button data-r="${r}">${esc(rn(r))}</button>`).join('')}</div><button class="btn block ghost" style="margin-top:12px" data-close>닫기</button>`, m => {
    $$('.ai-pick button', m).forEach(b => b.onclick = () => { closeModal(); ACT.aiCourseAsk(b.dataset.r); });
  });
};
/* 지역 화면: 기존 '추천 코스 바로 담기' 옆 'AI 맞춤 코스' — 어라운드툴 장소·소개 + 내 성향 + (선택) 하고 싶은 것 */
function mbtiCourseBtn(r) { return ''; }
function aiCourseBtn(r) { return S.lang === 'ko' && r ? `<button class="btn block rh-ai" data-act="aiCourseAsk" data-v="${r}"><span class="ai-b">AI</span>AI 맞춤 코스 받기</button>` : ''; }
const AI_API = 'https://aroundtool-api.aroundtool.workers.dev';
/* 2026-12-23 대표: 떠몽이에게 물은 말 → 보여 준 코스 → 담았는지를 쌓는다(이름·계정·MBTI 는 보내지 않음). 실패해도 화면에는 영향 없음 */
const AI_LOG_ON = Date.now() >= Date.parse('2026-12-30T00:00:00+09:00');   // 개인정보처리방침 7일 전 공지(12-23) → 12-30 시행
let AI_LOG = null;
function aiLog(o) {
  if (!AI_LOG_ON) return;
  AI_LOG = fetch(AI_API + '/ai/log', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(o) }).then(r => r.ok ? r.json() : null).then(j => j && j.id).catch(() => null);
}
function aiLogTake() { const p = AI_LOG; AI_LOG = null; if (p) p.then(id => { if (id) fetch(AI_API + '/ai/log/take', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ id }), keepalive: true }).catch(() => {}); }); }
ACT.aiCourseAsk = r => {
  const t = myMbti(), tags = ['바다 보며 쉬기', '맛집 위주', '덜 걷기', '사진 명소', '비 오는 날'];
  // 성향은 기본값(프리셋)일 뿐: E/I → 분위기, J/P → 일정 밀도. 이용자가 바꾸면 그 선택이 우선
  const A = S.aiAsk || {}, pace = A.pace || mbPace(t), crowd = A.crowd || (t ? t.crowd : 'mix'), comp = A.comp || '';
  const seg = (k, v, opts) => `<div class="ai-seg" data-k="${k}">${opts.map(([x, l]) => `<button type="button" data-v="${x}" class="${x === v ? 'on' : ''}">${l}</button>`).join('')}</div>`;
  openModal(`<h3 style="margin:0 0 4px">${esc(rn(r))} AI 맞춤 코스</h3><p style="margin:0 0 10px;color:#4b5563;font-size:var(--f4);text-wrap:balance">어라운드툴 장소 정보${t ? `와 내 성향(${esc(t.mbti)})` : ''}을 보고 떠몽이(A.I)가 골라요</p>
    ${t ? `<p class="ai-pre"><span class="ai-b sm">${esc(t.mbti)}</span>성향으로 미리 맞춰 뒀어요 · 바꿀 수 있어요</p>` : `<p class="ai-pre">내 여행 성향을 알면 더 잘 골라요 · <a href="/mbti-travel-test.html">12문항 테스트</a></p>`}
    <label class="ai-l">일정</label>${seg('pace', pace, [['relax', '여유롭게'], ['normal', '보통'], ['full', '알차게']])}
    <label class="ai-l">분위기</label>${seg('crowd', crowd, [['quiet', '한적한 곳'], ['mix', '반반'], ['hot', '활기찬 곳']])}
    <label class="ai-l">누구랑 <small>(선택)</small></label>${seg('comp', comp, [['solo', '혼자'], ['friend', '친구'], ['couple', '연인'], ['family', '가족'], ['kids', '아이랑']])}
    <label class="ai-l">하고 싶은 것 <small>(선택)</small></label><input class="txtin" id="ai-wish" maxlength="60" placeholder="예: 바다 보면서 쉬고 싶어요" value="${esc(A.wish || '')}" style="width:100%;font-size:var(--f3)">
    <div class="ai-tags">${tags.map(x => `<button type="button" data-t="${esc(x)}">${esc(x)}</button>`).join('')}</div>
    <button class="btn block" id="ai-go" style="margin-top:14px"><span class="ai-b">AI</span>코스 받기</button><button class="btn block ghost" style="margin-top:8px" data-close>닫기</button>`, m => {
    const st = { pace, crowd, comp };
    $$('.ai-seg', m).forEach(g => g.onclick = e => { const b = e.target.closest('button'); if (!b) return; const k = g.dataset.k; st[k] = st[k] === b.dataset.v && k === 'comp' ? '' : b.dataset.v; $$('button', g).forEach(x => x.classList.toggle('on', x.dataset.v === st[k])); });
    $$('.ai-tags button', m).forEach(b => b.onclick = () => { const i = $('#ai-wish', m); i.value = (i.value ? i.value + ', ' : '') + b.dataset.t; });
    $('#ai-go', m).onclick = () => { S.aiAsk = { ...st, wish: $('#ai-wish', m).value.trim() }; closeModal(); aiCourse(r, S.aiAsk); };
  });
};
/* 날마다 실제로 넣을 수 있는 장소 수: 규칙 코스를 넉넉히 넣어 K링크 일정 엔진을 한 번 돌려 보고(도착·출발·이동 시간 반영) 원래 상태로 되돌린다 */
function aiDayCaps(r, nd, per) {
  const keep = { saved: S.saved.slice(), order: S.order.slice(), course: S.course, plan: S.plan, end: S.trip.end };
  try {
    const sights = PLACES.filter(p => p.r === r && p.c !== 'food' && !p.shop && !p.far), days = [];
    for (let d = 0; d < nd; d++) days.push(sights.slice(d * 6, d * 6 + 6).map(p => p.id));
    const ids = days.flat(); if (!ids.length) return null;
    S.saved = [...S.saved.filter(id => PBY[id].r !== r), ...ids]; savedRegions();
    if (S.order.length === 1) S.trip.end = addDays(S.trip.start, nd - 1);
    S.course = { r, days }; const P = generatePlan();
    return P.days.filter(d => d.r === r).slice(0, nd).map(d => Math.max(1, Math.min(per, d.stops.filter(x => x.k === 'place').length)));
  } catch (e) { return null; }
  finally { S.saved = keep.saved; S.order = keep.order; S.course = keep.course; S.plan = keep.plan; S.trip.end = keep.end; }
}
/* 2026-12-25 계획 2단계 '떠몽이가 확인한 장소를 먼저 고르게': 바라는 말에 맞는 곳 → 시간·요금을 확인한 곳 → 나머지 순으로 보낸다.
   확인한 곳이 넉넉하면(필요한 수의 두 배) 확인하지 못한 곳은 6곳까지만 섞는다. 바라는 말에 맞는 곳은 확인 전이어도 빼지 않는다 */
const AI_WISH = [[/카페|커피|디저트/, p => p.c === 'cafe'], [/야경|밤|노을/, p => p.c === 'night' || /야경|노을/.test(p.d.ko)], [/쇼핑|기념품/, p => p.c === 'shop'], [/바다|해변|해수욕/, p => /바다|해변|해수욕|해안|비치|섬/.test(p.n.ko + p.d.ko)], [/역사|한옥|유적|궁/, p => p.c === 'palace'], [/아이|체험|놀/, p => p.c === 'fun'], [/자연|숲|산책|공원/, p => p.c === 'nature']];
function aiPool(r, A, t, need, max) {
  const w = String(A.q || A.wish || ''), ws = w.split(/[\s,·]+/).map(x => x.replace(/(에서|이랑|랑|하고|으로|로|을|를|이|가|은|는|에|도|과|와)$/, '')).filter(x => x.length > 1 && !/^(여행|코스|가고|싶어|싶어요|추천|혼자|부모님|아이|친구|\d박|\d일|\d박\d일)$/.test(x) && x !== rn(r));
  const hit = p => ws.some(x => (p.n.ko + ' ' + (p.d.ko || '')).includes(x)) || AI_WISH.some(([re, f]) => re.test(w) && f(p)), like = p => t ? mbtiW(t, p) : 0;
  const RD = askRead(w), no = p => !RD.must.includes(p.id) && RD.notW.some(x => ASK_M[x](p));   /* 2026-12-29 K134 '산 말고'는 산을 보내지 않는다 */
  const L = PLACES.filter(p => p.r === r && (!p.far || RD.must.includes(p.id)) && !p.shop && !no(p)).map((p, i) => ({ p, i, h: hit(p) ? 1 : 0, ok: factOk(p.id) ? 1 : 0, m: like(p) })).sort((a, b) => b.h - a.h || b.ok - a.ok || b.m - a.m || a.i - b.i);
  const few = L.filter(x => x.ok).length >= need * 2; let n = 0;
  return L.filter(x => !few || x.ok || x.h || n++ < 6).slice(0, max).map(x => x.p);
}
async function aiCourse(r, A) {
  const log = src => { const q = A.q || A.wish; if (!q) return; const c = S.aiRes ? S.aiRes.o : S.course; aiLog({ q, region: r, nights: nd - 1, people: +S.trip.people || null, comp: A.comp, wish: A.wish, days: src === 'fail' || !c ? [] : c.days, src, taken: src !== 'fail' && !S.aiRes }); };
  const t = myMbti(), nd = Math.max(1, Math.min(3, tripDates().length || 2));
  /* 2026-12-24 맛집: AI 에게 보내는 40곳 가운데 많아야 8곳. 바라는 것에 적은 음식·가게 이름을 먼저, 나머지는 구역이 겹치지 않게 */
  const shops = (() => { const w = String(A.q || A.wish || ''), L = PLACES.filter(p => p.r === r && p.shop && shopOk(p)), hit = p => [pn(p.id), ...String((p.d && p.d.ko) || '').split(' · ')[0].split(/[·, ()]+/)].some(x => x.length > 1 && w.includes(x)), n = {};
    return L.map(p => ({ p, k: hit(p) ? -1 : (n[p.dist] = (n[p.dist] || 0) + 1) })).sort((a, b) => a.k - b.k).slice(0, 8).map(x => x.p); })();
  try { await loadSpots([r]); } catch (e) {}   // 명소 안내(어라운드툴이 공식 안내로 확인해 쓴 요약)를 AI 근거로
  const per = { relax: 3, normal: 4, full: 5 }[A.pace] || 4, caps = aiDayCaps(r, nd, per);
  const all = [...aiPool(r, A, t, nd * per, 40 - shops.length), ...shops];
  const info = p => { const o = (spotOf(p.id).s || {}).one; return String(o || (p.d && p.d.ko) || '').replace(/\s+/g, ' ').slice(0, 90); };
  toast('떠몽이(A.I)가 어라운드툴 장소를 살펴보고 있어요…'); track('klink_ai_course', { region: r, wish: A.wish ? 1 : 0, mbti: t ? t.mbti : '', pace: A.pace, crowd: A.crowd });
  let j = null;
  try {
    const res = await fetch(AI_API + '/ai/course', { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ region: (isOv(r) ? countryName(REGIONS[r].cc) + ' ' : '') + rn(r), ov: isOv(r) ? 1 : 0, wish: A.wish, mbti: t ? t.mbti : '', night: t && t.night != null ? t.night : undefined, days: nd, caps, pace: A.pace, crowd: A.crowd, comp: A.comp, month: +String(S.trip.start).slice(5, 7) || 0,
        places: all.map(p => [p.id, pn(p.id), p.c, info(p), p.dist ? dn(p.dist) : '']) }) });
    j = res.ok ? await res.json() : null;
  } catch (e) {}
  if (j && j.days && j.days.length) {
    S.aiWhy = {}; j.days.flat().forEach(x => { if (x.why) S.aiWhy[x.id] = x.why; });
    S.aiNote = S.aiAskWhy || j.note || ''; S.aiAskWhy = ''; S.aiFor = { r, wish: A.wish, mbti: t ? t.mbti : '' };
    loadMbtiPlan({ r, mbti: t ? t.mbti : 'AI', ppl: S.trip.people, days: j.days.map(d => d.map(x => x.id)) }); log('ai');
    S.course.ai = true; persist(); renderPanel(); toast('떠몽이(A.I)가 고른 코스로 일정을 짰어요');
  } else if (t) { S.aiWhy = null; S.aiNote = ''; ACT.mbtiCourse(r); log('rule'); toast('AI가 바빠서 내 성향 기준으로 골랐어요'); }
  else { const D = ruleDays(r, nd, per, A.q || A.wish || ''); if (D.length) { S.aiWhy = null; S.aiAskWhy = t4().rest; loadMbtiPlan({ r, mbti: 'THEME', ppl: S.trip.people, days: D }); S.aiAskWhy = ''; log('rule'); } else { log('fail'); toast('AI가 지금 바빠요. 잠시 뒤 다시 눌러 주세요'); } }   /* K100 */
}
ACT.mbtiCourse = r => {
  const t = mbtiOn(r); if (!t) return;
  const nd = Math.max(1, Math.min(3, tripDates().length || 2)), per = Math.max(2, t.pace - 1);
  /* 2026-12-23 답까지 반영: 끌리는 종류를 비율대로 섞고(같은 종류가 이어지면 점수를 깎음), 가까운 곳으로 잇는다. 밤 일정은 답에 따라 첫날 야경 한 곳을 넣거나 모두 뺀다 */
  const nm = p => p.n.ko || '', all = PLACES.filter(p => p.r === r && !p.far && !(t.night === 0 && (p.c === 'night' || /야시장|야경/.test(nm(p)))));
  const used = new Set(), cnt = {}, days = [], km = (a, b) => Math.hypot((a.lat - b.lat) * 111, (a.lng - b.lng) * 111 * Math.cos(a.lat * Math.PI / 180));
  const best = (L, last) => { let b = null, bs = -1; L.forEach((p, k) => { if (used.has(p.id)) return; const v = (factOk(p.id) ? 1.25 : 1) * (t.w[p.c] || .5) * Math.pow(.62, cnt[p.c] || 0) * (last ? Math.exp(-km(last, p) / 14) : 1) - k * 1e-4; if (v > bs) { bs = v; b = p; } }); return b; };
  const take = (day, p) => { used.add(p.id); cnt[p.c] = (cnt[p.c] || 0) + 1; day.push(p); return p; };
  const sights = all.filter(p => p.c !== 'food' && !p.shop && (t.night == null || p.c !== 'night')), foods = all.filter(p => p.c === 'food' && shopOk(p)), nights = all.filter(p => p.c === 'night');
  for (let d = 0; d < nd; d++) {
    const day = []; let last = null;
    while (day.length < per) { const p = best(sights, last); if (!p) break; last = take(day, p); }
    if (!day.length) break;
    const mid = day[Math.ceil(day.length / 2) - 1], f = best(foods, mid); if (f && km(mid, f) < 20) { used.add(f.id); day.splice(Math.ceil(day.length / 2), 0, f); }
    days.push(day);
  }
  if (t.night === 1 && days.length) {   // 야경 한 곳: 마지막 장소에서 가장 가까운 날에
    const o = days.flatMap((day, d) => nights.filter(n => !used.has(n.id)).map(n => [km(day[day.length - 1], n), d, n])).sort((a, b) => a[0] - b[0])[0]; if (o && o[0] < 30) days[o[1]].push(o[2]);
  }
  days.forEach((d, k) => { days[k] = d.map(p => p.id); });
  if (!days.length) return;
  S.aiWhy = null; S.aiNote = ''; loadMbtiPlan({ r, mbti: t.mbti, ppl: S.trip.people, days });
};
