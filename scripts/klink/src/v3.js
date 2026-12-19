/* ================================================================
   2026-12-19 대표 지시: K링크 5탭 개편
   홈(떠몽이 AI 검색) · 지도(그대로) · 테마(이야기 '최근 인기 여행지') · 플래너(동선·경비·준비물·확정) · 마이 여행
   - 홈: "여행코스 떠몽이에게 물어보세요" + 입력창 하나. MBTI 없으면 떠몽이 머리에 '+'와 "간단하게 여행 MBTI를 넣어보세요.", 있으면 "INFJ 떠몽이"
   - 질문하면 바로 일정으로 넘기지 않고 '코스 카드'(날짜별 동선·이유) → [이대로 플래너에 담기] [다시 추천]
   - 테마: klink/themes.json(빌드 때 scripts/story_admin 에서 만듦) → 코스 담기 / 여행일기 보기(같은 탭, ?from=klink)
   - 이야기 글의 'K링크로 이 코스 가져오기' → /klink/#story=<id>
   - 인트로: 이 기기에서 처음 한 번만. 사이트 안에서 넘어오거나 #story 로 오면 안 나옴
   - 화면만 바뀜: 페이지 제목·주소·정적 h1(K링크 — 여행 일정 플래너)은 그대로
   ================================================================ */
const V3T = {
  ko: { home: '홈', map: '지도', theme: '테마', plan: '플래너', mine: '마이 여행' },
  en: { home: 'Home', map: 'Map', theme: 'Themes', plan: 'Planner', mine: 'My trips' },
  zh: { home: '首页', map: '地图', theme: '主题', plan: '行程', mine: '我的旅行' },
  ja: { home: 'ホーム', map: '地図', theme: 'テーマ', plan: 'プランナー', mine: 'マイ旅行' }
};
Object.keys(I18N).forEach(l => { const v = V3T[l] || V3T.en; Object.assign(I18N[l], { tab_home: v.home, tab_map: v.map, tab_theme: v.theme, tab_plan: v.plan, tab_mine: v.mine }); });
V2_IC.theme = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><rect x="3.5" y="3.5" width="7" height="7" rx="2"/><rect x="13.5" y="3.5" width="7" height="7" rx="2"/><rect x="3.5" y="13.5" width="7" height="7" rx="2"/><rect x="13.5" y="13.5" width="7" height="7" rx="2"/></svg>';

/* ---------- 인트로(A안) ---------- */
function v3Splash() {
  /* 2026-12-19 14:08 대표: 그날 처음 열었을 때, 또는 창을 닫고 다시 왔을 때(새 세션) 나온다. 이야기에서 '가져오기'로 온 때와 같은 창 안에서 오갈 때는 안 나옴 */
  try {
    if (/^#story=/.test(location.hash) || /[?&]from=/.test(location.search)) return false;
    const today = ymd(new Date()), seen = sessionStorage.getItem('klink-ses');
    sessionStorage.setItem('klink-ses', '1');
    if (seen && localStorage.getItem('klink-splash') === today) return false;
  } catch (e) {}
  return true;
}
/* 인트로가 끝날 때 떠몽이가 작아지며 홈의 떠몽이 자리로 들어간다 (움직임 줄이기면 그냥 사라짐) */
(function () {
  const mo = new MutationObserver(() => {
    const sp = document.querySelector('.v2-splash.out:not([data-v3])'); if (!sp) return;
    sp.setAttribute('data-v3', '1');
    const src = sp.querySelector('.mbg img'), dst = document.querySelector('.v3-av img');
    if (!src || !dst || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const a = src.getBoundingClientRect(), b = dst.getBoundingClientRect();
    if (!a.width || !b.width) return;
    const size = Math.min(a.width, a.height), cx = a.left + a.width / 2, cy = a.top + a.height * 0.38;
    const c = document.createElement('img'); c.src = src.currentSrc || src.src; c.alt = ''; c.className = 'v3-fly';
    Object.assign(c.style, { left: (cx - size / 2) + 'px', top: (cy - size / 2) + 'px', width: size + 'px', height: size + 'px', borderRadius: '24%' });
    document.body.appendChild(c); dst.style.visibility = 'hidden';
    requestAnimationFrame(() => requestAnimationFrame(() => {
      Object.assign(c.style, { left: b.left + 'px', top: b.top + 'px', width: b.width + 'px', height: b.height + 'px', borderRadius: '50%' });
    }));
    const end = () => { dst.style.visibility = ''; c.remove(); };
    c.addEventListener('transitionend', e => { if (e.propertyName === 'width') end(); }); setTimeout(end, 1200);
  });
  mo.observe(document.body, { subtree: true, attributes: true, attributeFilter: ['class'], childList: true });
})();

/* ---------- 탭 이동: 옛 이름 정리 ---------- */
{
  const _go3 = go;
  go = function (tab) {
    if (tab === 'prep') { S.ui.planSeg = 'prep'; tab = 'plan'; }
    return _go3.call(this, tab);
  };
}
if (S.ui.tab === 'mine' && S.ui.mineSeg === 'prep') { S.ui.mineSeg = null; S.ui.planSeg = 'prep'; S.ui.tab = 'plan'; }

/* ---------- 홈 ---------- */
const AI_N = () => { try { return +localStorage.getItem('klink-ai-n') || 0; } catch (e) { return 0; } };
{
  const _home3 = panelHome;
  panelHome = function () {
    if (S.lang !== 'ko') return _home3.apply(this, arguments);
    const t = myMbti(), head = (typeof v2Head === 'function' ? v2Head() : '');
    const hero = `<div class="v3-hero">
      <div class="v3-av"><img src="/klink/img/ttmong.webp?v=4" alt="떠몽이" width="92" height="92" decoding="async">${t ? '' : '<a class="v3-plus" href="/mbti-travel-test.html" aria-label="여행 MBTI 넣기">+</a>'}</div>
      ${t ? `<button type="button" class="v3-mb" data-act="mbtiMenu">${esc(t.mbti)} 떠몽이</button>` : '<a class="v3-mbt" href="/mbti-travel-test.html">간단하게 여행 MBTI를 넣어보세요.</a>'}
      <h1 class="v3-h1">여행코스<br>떠몽이에게 물어보세요</h1></div>`;
    const body = S.aiRes ? v3Result() : `<form class="v3-ask" onsubmit="event.preventDefault();ACT.aiAsk()">
      <label for="ai-q" class="vh">떠몽이에게 물어볼 여행</label>
      <input id="ai-q" type="text" maxlength="100" autocomplete="off" enterkeyhint="send" placeholder="예: 주말에 혼자 바다여행 가기 좋은 곳" value="${esc(S.ui.aiQ || '')}">
      <button type="submit" class="v3-go">떠몽이에게 코스 받기</button></form>
      <p class="v3-hint">${t ? `${esc(t.mbti)} 성향과 ` : ''}최근 인기 코스를 참고해요</p>`;
    const cont = !S.aiRes && S.plan ? `<button type="button" class="v3-cont" data-act="toPlanTab"><span>이어서 보기</span><b>${esc([...new Set(S.plan.days.map(d => rn(d.r)))].join(' · '))} ${esc(F.nights(S.plan.days.length))}</b><i aria-hidden="true">›</i></button>` : '';
    return `<div class="v3-home">${head}${hero}${body}${cont}</div>`;
  };
}
function v3Result() {
  const R = S.aiRes, o = R.o, ids = o.days.flat(), ph = ids.map(id => spotOf(id).s && spotOf(id).s.photo).find(Boolean);
  const n = o.days.length, ds = tripDates();
  return `<section class="v3-res" aria-label="떠몽이 추천 코스">
    <p class="v3-q">“${esc(R.q || '')}”</p>
    <div class="v3-card">${ph ? `<div class="ph" style="background-image:url('${esc(ph.src)}')"><span class="bdg">떠몽이(A.I) 추천</span></div>` : '<div class="ph none"><span class="bdg">떠몽이(A.I) 추천</span></div>'}
      <div class="tx"><b class="tt">${esc(rn(o.r))} ${esc(F.nights(n))}</b>
      <p class="mt">${esc(T.mdShort(toDate(ds[0])))} – ${esc(T.mdShort(toDate(addDays(ds[0], n - 1))))} · ${S.trip.people}명</p>
      <ol class="dl">${o.days.map((d, k) => `<li><b>${k + 1}일</b>${d.length ? d.map(id => esc(pn(id))).join(' → ') : '자유 일정'}</li>`).join('')}</ol>
      ${R.why ? `<p class="why"><span class="ai-b sm">AI</span>${esc(R.why)}</p>` : ''}
      <p class="est">날짜·인원은 플래너에서 바꿀 수 있어요</p></div></div>
    <div class="v3-acts"><button type="button" class="btn ghost" data-act="v3Retry">다시 추천</button><button type="button" class="btn" data-act="v3Take">이대로 플래너에 담기</button></div>
  </section>`;
}
{
  const _ask3 = ACT.aiAsk;
  ACT.aiAsk = async () => {
    const el = document.getElementById('ai-q'); S.ui.aiQ = el ? el.value.trim() : '';
    window.__v3askAt = Date.now();
    try { localStorage.setItem('klink-ai-n', String(AI_N() + 1)); } catch (e) {}
    return _ask3();
  };
  const _lmp3 = loadMbtiPlan;
  loadMbtiPlan = function (o) {
    if (window.__v3askAt && Date.now() - window.__v3askAt < 90000 && S.ui.tab === 'home' && S.lang === 'ko') {
      window.__v3askAt = 0; S.aiRes = { o, q: S.ui.aiQ, why: S.aiAskWhy || '', ai: o.mbti !== 'THEME' };
      /* 원래 흐름(aiCourse)이 바로 뒤에 S.course.ai·알림을 건드리므로 잠깐 빈 자리를 주고 되돌린다 */
      const prev = S.course; S.course = {}; window.__v3mute = Date.now();
      setTimeout(() => { S.course = prev; persist(); renderPanel(); }, 0);
      track('klink_ai_card', { region: o.r });
      return;
    }
    return _lmp3.apply(this, arguments);
  };
  ACT.v3Take = () => { const R = S.aiRes; if (!R) return; S.aiRes = null; S.ui.planSeg = 'route'; _lmp3(R.o); if (S.course) { S.course.ai = true; persist(); renderPanel(); } track('klink_ai_take', { region: R.o.r }); };
  const _toast3 = toast; toast = function () { if (window.__v3mute && Date.now() - window.__v3mute < 200) return; return _toast3.apply(this, arguments); };
  ACT.v3Retry = () => { S.aiRes = null; renderPanel(); setTimeout(() => { const el = document.getElementById('ai-q'); if (el) el.focus(); }, 50); };
}

/* ---------- 테마 ---------- */
let THEMES = null, THEMES_P = null;
function loadThemes() {
  if (THEMES) return Promise.resolve(THEMES);
  if (!THEMES_P) THEMES_P = fetch('/klink/themes.json', { cache: 'no-cache' }).then(r => r.ok ? r.json() : { items: [] }).then(j => (THEMES = (j.items || []).filter(x => x.days ? x.days.flat().every(id => PBY[id]) : true))).catch(() => (THEMES = []));
  return THEMES_P;
}
function panelTheme() {
  const head = (typeof v2Head === 'function' ? v2Head() : '');
  if (!THEMES) { loadThemes().then(() => { if (S.ui.tab === 'theme') renderPanel(); }); return `<div class="v3-theme">${head}<h1 class="v2-h1 sm">테마로 떠나기</h1><p class="v3-load">불러오는 중…</p></div>`; }
  const cnt = {}; THEMES.forEach(x => (x.tags || []).forEach(g => { cnt[g] = (cnt[g] || 0) + 1; }));
  const tags = Object.keys(cnt).filter(g => cnt[g] >= 2).sort((a, b) => cnt[b] - cnt[a]).slice(0, 6), cur = tags.includes(S.ui.themeTag) ? S.ui.themeTag : '';
  const list = THEMES.filter(x => !cur || (x.tags || []).includes(cur));
  const chips = `<div class="v3-chips" role="tablist">${['', ...tags].map(g => `<button type="button" role="tab" aria-selected="${g === cur}" class="${g === cur ? 'on' : ''}" data-act="v3Tag" data-v="${esc(g)}">${esc(g || '최근 인기')}</button>`).join('')}</div>`;
  const line = x => x.days ? x.days.map((d, k) => `${k + 1}일 ${d.map(pn).join(' → ')}`).join(' · ') : (x.picks || []).map(([r, id]) => PBY[id] ? `${rn(r)} ${pn(id)}` : rn(r)).join(' · ');
  const card = (x, i) => `<article class="v3-tc ${i ? 'sm' : ''}">
    <div class="ph" style="${x.photo ? `background-image:url('${esc(x.photo)}')` : ''}" role="img" aria-label="${esc(x.title)}"><span class="bdg">최근 인기 여행지</span></div>
    <div class="tx"><h2>${esc(x.title)}</h2>${x.sub ? `<p class="sub">${esc(x.sub)}</p>` : ''}<p class="ln">${esc(line(x))}</p>
    <div class="ac">${x.days ? `<button type="button" class="btn" data-act="v3ThemeTake" data-v="${x.id}">＋ 코스 담기</button>` : ''}<a class="btn ghost" href="/story/?id=${encodeURIComponent(x.id)}&amp;from=klink">여행일기 보기 ›</a></div></div></article>`;
  return `<div class="v3-theme">${head}<h1 class="v2-h1 sm">테마로 떠나기</h1>${chips}
    ${list.length ? list.map(card).join('') : '<p class="v3-load">아직 이 테마 글이 없어요</p>'}
    <p class="v3-src">어라운드툴 '여행 이야기'의 최근 인기 여행지 글이에요. 운영자가 공식 관광 안내를 바탕으로 고른 추천 코스이고, 직접 다녀온 후기가 아니에요.</p></div>`;
}
ACT.v3Tag = v => { S.ui.themeTag = v || ''; renderPanel(); };
function v3TakeTheme(x, fromStory) {
  if (!x || !x.days) return false;
  S.ui.planSeg = 'route'; S.aiRes = null;
  loadMbtiPlan({ r: x.region, mbti: 'THEME', ppl: S.trip.people, days: x.days });
  track('klink_theme_take', { story: x.id, from: fromStory ? 'story' : 'theme' });
  if (fromStory) setTimeout(() => { toast('날짜를 고르면 일정이 그 날짜로 바뀌어요'); try { openTrip(); } catch (e) {} }, 400);
  return true;
}
ACT.v3ThemeTake = id => loadThemes().then(L => v3TakeTheme(L.find(x => x.id === id)));

/* 이야기 글 → K링크 (#story=<id>), 돌아가기(#theme) */
function v3Hash() {
  const h = location.hash || '';
  const m = /^#story=([A-Za-z0-9]{8})/.exec(h);
  if (m) {
    history.replaceState(null, '', location.pathname + location.search);
    loadThemes().then(L => { const x = L.find(y => y.id === m[1]); if (!v3TakeTheme(x, true)) { go('theme'); toast('이 글의 코스를 찾지 못했어요. 테마에서 골라 주세요'); } });
    return;
  }
  if (h === '#theme') { history.replaceState(null, '', location.pathname + location.search); go('theme'); }
}
window.addEventListener('hashchange', v3Hash);
setTimeout(v3Hash, 0);

/* ---------- 플래너: 동선 · 경비 · 준비물, 일정 확정 ---------- */
function v3Prep() { try { const it = chkItems(), d = chkState().done; return [it.filter(x => d[x.k]).length, it.length]; } catch (e) { return [0, 0]; } }
{
  const _pp3 = panelPlan;
  panelPlan = function () {
    const h = _pp3.apply(this, arguments);
    if (!S.plan) return h;
    const seg = ['route', 'cost', 'prep'].includes(S.ui.planSeg) ? S.ui.planSeg : 'route', [a, b] = v3Prep();
    const L = { ko: ['동선', '경비', `준비물 ${a}/${b}`], en: ['Route', 'Budget', `Packing ${a}/${b}`], zh: ['路线', '费用', `清单 ${a}/${b}`], ja: ['ルート', '費用', `持ち物 ${a}/${b}`] }[S.lang] || ['Route', 'Budget', `Packing ${a}/${b}`];
    const bar = `<div class="v3-pseg" role="tablist">${['route', 'cost', 'prep'].map((k, i) => `<button type="button" role="tab" aria-selected="${k === seg}" class="${k === seg ? 'on' : ''}" data-act="v3Seg" data-v="${k}">${esc(L[i])}</button>`).join('')}</div>`;
    const cut = h.indexOf('</h1></div></div>');
    if (cut < 0) return h;
    const at = cut + '</h1></div></div>'.length, top = h.slice(0, at);
    if (seg === 'route') {
      const P = S.plan, dd = Math.round((toDate(P.days[0].date) - toDate(ymd(new Date()))) / 864e5);
      const fix = S.lang !== 'ko' ? '' : P.fixed
        ? `<div class="v3-fix on"><span><b>일정 확정</b>${dd > 0 ? ` · D-${dd}` : dd === 0 ? ' · 오늘 출발' : ''}</span><button type="button" class="btn ghost sm" data-act="v3Unfix">수정하기</button></div>`
        : `<div class="v3-fix"><span>마음에 들면 확정해 두세요. D-day와 준비물이 따라와요.</span><button type="button" class="btn sm" data-act="v3Fix">일정 확정하기</button></div>`;
      return top + bar + fix + h.slice(at);
    }
    if (seg === 'cost') return top + bar + `</section>${budgetBox(S.plan)}<p class="v3-src">예상값이라 실제와 다를 수 있어요.</p>`;
    return top + bar + `</section><div class="v3-prep">${panelPrep()}</div>`;
  };
}
ACT.v3Seg = v => { S.ui.planSeg = v; persist(); renderPanel(); const p = document.getElementById('pin'); if (p) p.scrollTop = 0; };
ACT.v3Fix = () => { if (!S.plan) return; S.plan.fixed = true; persist(); renderPanel(); toast('일정을 확정했어요'); track('klink_plan_fix'); };
ACT.v3Unfix = () => { if (!S.plan) return; S.plan.fixed = false; persist(); renderPanel(); };

/* ---------- 마이 여행: 준비물은 플래너로, 이용 내역 ---------- */
{
  const _ms3 = ACT.mySeg;
  ACT.mySeg = v => { if (v === 'prep') { S.ui.planSeg = 'prep'; go('plan'); return; } return _ms3(v); };
  const _v2seg = ACT.v2seg;
  ACT.v2seg = v => { if (v === 'prep') { S.ui.planSeg = 'prep'; go('plan'); return; } return _v2seg(v); };
  const _pm3 = panelMine;
  panelMine = function () {
    const h = _pm3.apply(this, arguments);
    if (S.lang !== 'ko') return h;
    const t = myMbti(), trips = (typeof tripOrder === 'function' ? tripOrder().length : 0);
    const tiles = `<section class="v3-use" aria-label="이용 내역"><h2>이용 내역</h2><div class="g">
      ${t ? `<button type="button" data-act="mbtiMenu"><b>${esc(t.mbti)}</b><span>여행 성향</span></button>` : '<a href="/mbti-travel-test.html"><b>없음</b><span>여행 성향 넣기</span></a>'}
      <div><b>${AI_N()}회</b><span>떠몽이 코스</span></div>
      <div><b>${S.saved.length}곳</b><span>담은 장소</span></div></div></section>`;
    return h.replace(/<\/div>\s*$/, tiles + '</div>');
  };
}

/* ---------- 위쪽 줄(모든 K링크 화면 같은 자리): 로고 › K링크 · 로그인/닉네임 · 언어 (2026-12-19 대표) ---------- */
const K3_LOGIN = { ko: '로그인 · 가입', en: 'Log in · Sign up', zh: '登录 · 注册', ja: 'ログイン · 登録' };
function k3Top() {
  const kl = document.getElementById('k3kl'); if (kl) kl.textContent = (VT().brand || T.brand);
  const ac = document.getElementById('k3acct');
  if (ac) {
    const me = MEMBER ? (myMe() || {}) : null;
    ac.innerHTML = me
      ? `<a class="k3-me" href="/story/?me=1" aria-label="마이페이지">${me.pic ? `<img src="${esc(me.pic)}" alt="">` : `<span class="av">${esc(String(me.name || '·').slice(0, 1))}</span>`}<span class="nm">${esc(me.name || (V3T[S.lang] || V3T.en).mine)}</span></a>`
      : `<a class="k3-login" href="/story/?login=1" data-guest-login>${esc(K3_LOGIN[S.lang] || K3_LOGIN.en)}</a>`;
  }
  const lb = document.getElementById('k3lang');
  if (lb) { lb.textContent = V2_CODE[S.lang] || 'EN'; lb.onclick = () => ACT.v2lang(null, lb); }
}
{ const _rc5 = renderChrome; renderChrome = function () { const r = _rc5.apply(this, arguments); try { k3Top(); } catch (e) {} return r; }; }
