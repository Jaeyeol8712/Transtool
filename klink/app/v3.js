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
  ko: { home: '홈', map: '지도', theme: '테마', plan: '일정 짜기', mine: '마이 여행' },
  en: { home: 'Home', map: 'Map', theme: 'Themes', plan: 'Planner', mine: 'My trips' },
  zh: { home: '首页', map: '地图', theme: '主题', plan: '行程', mine: '我的旅行' },
  ja: { home: 'ホーム', map: '地図', theme: 'テーマ', plan: 'プランナー', mine: 'マイ旅行' }
};
Object.keys(I18N).forEach(l => { const v = V3T[l] || V3T.en; Object.assign(I18N[l], { tab_home: v.home, tab_map: v.map, tab_theme: v.theme, tab_plan: v.plan, tab_mine: v.mine }); });
V2_IC.plan = '<svg class="o" viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15.5" rx="2.5"/><path d="M3.5 10h17M8 3v4M16 3v4"/></svg>';
V2_IC.mine = '<svg class="o" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4.5 20.5a7.5 7.5 0 0115 0"/></svg>';
V2_IC.theme = '<svg class="o" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"><rect x="3.5" y="3.5" width="7" height="7" rx="2"/><rect x="13.5" y="3.5" width="7" height="7" rx="2"/><rect x="3.5" y="13.5" width="7" height="7" rx="2"/><rect x="13.5" y="13.5" width="7" height="7" rx="2"/></svg>';

/* ---------- 인트로(A안) ---------- */
function v3Splash() {
  /* 2026-12-19 14:08 대표: 그날 처음 열었을 때, 또는 창을 닫고 다시 왔을 때(새 세션) 나온다. 이야기에서 '가져오기'로 온 때와 같은 창 안에서 오갈 때는 안 나옴 */
  try {
    if (/^#(story=|exp:|now$|saved$)/.test(location.hash) || /[?&](from|co)=/.test(location.search)) return false;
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
    if (tab === 'prep') { S.ui.planSeg = 'prep'; tab = 'plan'; track('klink_prep'); }
    if (tab !== 'mine') S.ui.fixTop = false;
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
      <div class="v3-av"><img src="/klink/img/ttmong.webp?v=4" alt="떠몽이" width="92" height="92" decoding="async">${t ? '' : '<button type="button" class="v3-plus" data-act="mbtiPick" aria-label="여행 MBTI 넣기">+</button>'}</div>
      ${t ? `<button type="button" class="v3-mb" data-act="mbtiMenu">${esc(t.mbti)} 떠몽이</button>` : '<button type="button" class="v3-mbt" data-act="mbtiPick">간단하게 여행 MBTI를 넣어보세요.</button>'}
      <h1 class="v3-h1">여행코스<br>떠몽이에게 물어보세요</h1></div>`;
    const body = S.aiRes ? v3Result() : `<form class="v3-ask" onsubmit="event.preventDefault();ACT.aiAsk()">
      <label for="ai-q" class="vh">떠몽이에게 물어볼 여행</label>
      <input id="ai-q" type="text" maxlength="100" autocomplete="off" enterkeyhint="send" placeholder="예: 주말에 혼자 바다여행 가기 좋은 곳" value="${esc(S.ui.aiQ || '')}">
      ${typeof hdBox === 'function' ? hdBox() : ''}
      <button type="submit" class="v3-go">${S.ui.aiFail ? '다시 묻기' : '떠몽이에게 코스 받기'}</button></form>
      ${S.ui.aiFail || S.ui.aiQ ? '' : `<div class="v3-eg" role="group" aria-label="이렇게 물어보세요">${AI_EG.map((x, i) => `<button type="button" data-act="aiEg" data-v="${i}">${esc(x)}</button>`).join('')}</div>`}
      ${S.ui.aiFail ? '<div class="v3-fail" role="alert"><b>떠몽이가 지금 답하지 못했어요</b><div><button type="button" class="btn ghost" data-act="v2go" data-v="map">지도에서 고르기</button><button type="button" class="btn ghost" data-act="v3Hot">인기 코스 보기</button></div></div>' : ''}
      <p class="v3-hint"${S.ui.aiFail ? ' hidden' : ''}><button type="button" data-act="v3Hot">${t ? `${esc(t.mbti)} 성향과 ` : ''}최근 인기 코스를 참고해요 <i aria-hidden="true">›</i></button>${AI_LOG_ON ? '<br>물어본 말은 이름 없이 저장해 추천을 다듬는 데 써요' : ''}</p>`;
    const pk = S.aiRes || S.ui.aiFail ? '' : '<button type="button" class="pk-go" data-act="pasteOpen"><span>짜 둔 일정이 있나요?</span><b>붙여 넣고 확인하기 ›</b></button>';   /* 12-27 K73 */
    const cont = !S.aiRes && S.plan ? `<button type="button" class="v3-cont" data-act="toPlanTab"><span>이어서 보기</span><b>${esc([...new Set(S.plan.days.map(d => rn(d.r)))].join(' · '))} ${esc(nn(S.plan.days.length))}</b><i aria-hidden="true">›</i></button>` : '';
    return `<div class="v3-home">${head}${hero}${body}${cont}${pk}</div>`;
  };
}
/* 2026-12-25 K56 (대표 '좋아 바꾸고'): 무엇을 물을지 모르는 분을 위한 예시 — 누르면 바로 물어본다 */
const AI_EG = ['부모님과 온천 1박 2일', '혼자 가는 겨울 바다', '아이와 비 오는 날'];
ACT.aiEg = i => { const el = document.getElementById('ai-q'); if (!el || !AI_EG[+i]) return; el.value = AI_EG[+i]; track('klink_ai_example', { n: +i + 1 }); ACT.aiAsk(); };
ACT.v3Hot = () => { S.ui.aiFail = 0; S.ui.themeQ = ''; S.ui.themeTag = ''; S.ui.themeG = ''; S.ui.themeP = 1; S.ui.themeSel = null; go('theme'); };   /* 12-24 K33 */
function v3Result() {
  const R = S.aiRes, o = R.o, ids = o.days.flat(), ph = ids.map(id => spotOf(id).s && spotOf(id).s.photo).find(Boolean);
  const n = o.days.length, ds = tripDates();
  return `<section class="v3-res" aria-label="떠몽이 추천 코스">
    <p class="v3-q">“${esc(R.q || '')}”</p>
    <div class="v3-card">${ph ? `<div class="ph" style="background-image:url('${esc(ph.src)}')"><span class="bdg">떠몽이(A.I) 추천</span></div>` : '<div class="ph none"><span class="bdg">떠몽이(A.I) 추천</span></div>'}
      <div class="tx"><b class="tt">${esc(rn(o.r))} ${esc(F.nights(n))}</b>
      <p class="mt">${noDate(S.trip) ? '' : `${esc(T.mdShort(toDate(ds[0])))} – ${esc(T.mdShort(toDate(addDays(ds[0], n - 1))))} · `}${S.trip.people}명</p>
      <ol class="dl">${o.days.map((d, k) => `<li><b>${k + 1}일</b>${d.length ? d.map(id => esc(pn(id))).join(' → ') : '자유 일정'}</li>`).join('')}</ol>
      ${R.why ? `<p class="why"><span class="ai-b sm">AI</span>${esc(R.why)}</p>` : ''}
      <p class="est">날짜·인원은 담은 뒤 바꿀 수 있어요</p></div></div>
    <div class="v3-acts"><button type="button" class="btn ghost" data-act="v3Retry">다시 추천</button><button type="button" class="btn" data-act="v3Take">이대로 일정에 담기</button></div>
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
  ACT.v3Take = () => { const R = S.aiRes; if (!R) return; S.aiRes = null; S.ui.planSeg = 'route'; _lmp3(R.o); if (S.course) { S.course.ai = true; persist(); renderPanel(); } aiLogTake(); track('klink_ai_take', { region: R.o.r }); };
  const _toast3 = toast; toast = function () { if (window.__v3mute && Date.now() - window.__v3mute < 200) return; return _toast3.apply(this, arguments); };
  ACT.v3Retry = () => { S.aiRes = null; renderPanel(); setTimeout(() => { const el = document.getElementById('ai-q'); if (el) el.focus(); }, 50); };
}

/* ---------- 테마 ---------- */
let THEMES = null, THEMES_P = null;
let THEMES_RAW = [];
function v3ThemeSet() { THEMES = THEMES_RAW.filter(x => x.days && x.days.length ? x.days.flat().every(id => PBY[id]) : true); }
function loadThemes() {
  if (THEMES) return Promise.resolve(THEMES);
  if (!THEMES_P) THEMES_P = fetch('/klink/themes.json', { cache: 'no-cache' }).then(r => r.ok ? r.json() : { items: [] }).then(j => { THEMES_RAW = j.items || []; v3ThemeSet(); /* 해외 장소는 늦게 오므로 온 뒤 다시 거른다 — 전에는 도쿄·오사카 글이 빠졌음(12-22) */
    return new Promise(ok => { let d = 0; const fin = () => { if (!d) { d = 1; ok(THEMES); } }; if (typeof OV_READY !== 'undefined' && !OV_READY && typeof ovLoad === 'function') { ovLoad(() => { v3ThemeSet(); fin(); if (S.ui.tab === 'theme') renderPanel(); }); setTimeout(fin, 4000); } else fin(); }); }).catch(() => (THEMES = []));
  return THEMES_P;
}
/* 2026-12-23 대표: "여기에 검색창 있는 게 낫지 않을까, 계속 늘어날 텐데" — 지역·나라·장소·테마·제목을 한 칸에서 찾는다. 낱말을 띄어 쓰면 모두 맞는 것만 */
const v3Nrm = t => String(t).toLowerCase().replace(/[\s·・,\-'’()]/g, '');
function v3ThemeHit(x, q) {
  const ws = String(q || '').trim().split(/\s+/).map(v3Nrm).filter(Boolean); if (!ws.length) return 2;
  if (!x._h) { const rs = [x.region, ...(x.picks || []).map(p => p[0])].filter(Boolean), ids = [...(x.days || []).flat(), ...(x.picks || []).map(p => p[1])];
    const mine = (x.tags || []).join(' ') + ' ' + x.title;
    x._h = v3Nrm([x.title, x.sub, (x.tags || []).join('|'), rs.map(r => REGIONS[r] ? REGIONS[r].t.join('|') + '|' + (isOv(r) ? countryName(REGIONS[r].cc) + '|해외' : '국내|한국') : r).join('|'), V3_FIND.concat(V3_THM).filter(y => y[1].test(mine)).map(y => y[0]).join('|')].join('|'));
    x._p = v3Nrm(ids.map(id => PBY[id] ? Object.values(PBY[id].n).join('|') + '|' + pn(id) : '').join('|')); }
  return ws.every(w => x._h.includes(w)) ? 2 : ws.every(w => x._h.includes(w) || x._p.includes(w)) ? 1 : 0;   // 제목·지역·테마가 맞으면 먼저, 코스 속 장소만 맞으면 그다음
}
const TH_L = {
  ko: { h: '테마로 떠나기', load: '불러오는 중…', seg: ['전체', '국내', '해외'], all: '모두', hot: '최근 인기', bdg: '최근 인기 여행지', take: '＋ 코스 담기', diary: '코스 자세히 보기 ›', other: n => `다른 코스 ${n}개`, found: n => `찾은 다른 코스 ${n}개`, ph: '지역·장소·테마로 찾기', no: '아직 이 테마 글이 없어요', noQ: q => `‘${q}’ 코스는 아직 없어요`, noS: '떠몽이에게 물어보면 K링크 장소로 코스를 짜 드려요.', ask: '떠몽이에게 물어보기', map: r => `${r} 지도 보기` },
  en: { h: 'Trips by theme', load: 'Loading…', seg: ['All', 'Korea', 'Overseas'], all: 'All', hot: 'Popular', bdg: 'Popular now', take: '+ Add this route', other: n => `${n} more routes`, found: n => `${n} more matches`, ph: 'Search by region or place', no: 'Nothing here yet', noQ: q => `No route for “${q}” yet`, noS: 'Try the map to pick places yourself.', map: r => `Open ${r} map`, tag: { '바다': 'Sea', '밤·노을': 'Night & sunset', '먹거리': 'Food', '역사': 'History', '겨울': 'Winter' }, multi: 'Winter spots in Korea' },
  zh: { h: '按主题出发', load: '加载中…', seg: ['全部', '韩国', '海外'], all: '全部', hot: '近期热门', bdg: '近期热门', take: '+ 加入路线', other: n => `其他路线 ${n} 条`, found: n => `其他结果 ${n} 条`, ph: '按地区或地点搜索', no: '暂无内容', noQ: q => `暂无“${q}”路线`, noS: '可以在地图上自己挑选地点。', map: r => `查看${r}地图`, tag: { '바다': '海边', '밤·노을': '夜景·日落', '먹거리': '美食', '역사': '历史', '겨울': '冬季' }, multi: '韩国冬季景点' },
  ja: { h: 'テーマで旅する', load: '読み込み中…', seg: ['すべて', '韓国', '海外'], all: 'すべて', hot: '最近人気', bdg: '最近人気の旅先', take: '+ コースを入れる', other: n => `ほかのコース ${n}件`, found: n => `ほかの結果 ${n}件`, ph: '地域・場所で探す', no: 'まだありません', noQ: q => `「${q}」のコースはまだありません`, noS: '地図から場所を選んでみましょう。', map: r => `${r}の地図を見る`, tag: { '바다': '海', '밤·노을': '夜景・夕日', '먹거리': 'グルメ', '역사': '歴史', '겨울': '冬' }, multi: '韓国の冬の旅先' } };
const TL = () => TH_L[S.lang] || TH_L.en;
/* 글 제목은 한국어라, 외국어 화면은 지역·일수·장소 이름으로 제목을 만든다 */
const thT = x => S.lang === 'ko' ? x.title : x.region ? `${rn(x.region)} ${F.nights((x.days || []).length || (x.nights || 0) + 1)}` : TL().multi;
const thS = x => S.lang === 'ko' ? (x.sub || '') : (x.days ? x.days.flat() : (x.picks || []).map(q => q[1])).filter(id => PBY[id]).slice(0, 3).map(pn).join(' · ');
function panelTheme(part) {
  const head = (typeof v2Head === 'function' ? v2Head() : '');
  if (!part && typeof EU !== 'undefined' && EU.all) return `<div class="v3-theme">${head}${euPage()}</div>`;   // 12-24 K41 다가오는 행사 모두 보기
  if (!part && CK.on) return `<div class="v3-theme">${head}${ckPage()}</div>`;   // 12-27 K72 확인 끝난 코스
  if (!THEMES) { loadThemes().then(() => { if (S.ui.tab === 'theme') renderPanel(); }); return `<div class="v3-theme">${head}<h1 class="v2-h1 sm">${esc(TL().h)}</h1><p class="v3-load">${esc(TL().load)}</p></div>`; }
  /* 2026-12-22 대표: 인기 카드 하나는 크게, 그 아래는 늘어지지 않게 — 전체·국내·해외 + 테마로 나누고 작은 사진 타일 6개씩 */
  const side = x => x.region ? (isOv(x.region) ? 'abr' : 'dom') : (/국내/.test(x.title) ? 'dom' : '');
  const q = String(S.ui.themeQ || '').trim(), found = THEMES.map(x => [v3ThemeHit(x, q), x]).filter(z => z[0]).sort((a, b) => b[0] - a[0]).map(z => z[1]);
  let g = ['dom', 'abr'].includes(S.ui.themeG) ? S.ui.themeG : ''; if (q && g && !found.some(x => side(x) === g)) g = '';   // 고른 탭에 없으면 전체에서 보여 준다
  const base = found.filter(x => !g || side(x) === g);
  const inT = (x, k) => { const m = V3_THM.find(y => y[0] === k); return !!m && m[1].test((x.tags || []).join(' ') + ' ' + x.title); };
  const tags = V3_THM.map(y => y[0]).filter(k => base.some(x => inT(x, k))), cur = tags.includes(S.ui.themeTag) ? S.ui.themeTag : '';
  const list = base.filter(x => !cur || inT(x, cur));
  const seg = `<div class="v3-gseg" role="tablist" aria-label="${esc(TL().seg.join(' · '))}">${[['', TL().seg[0]], ['dom', TL().seg[1]], ['abr', TL().seg[2]]].map(([k, n]) => `<button type="button" role="tab" aria-selected="${k === g}" class="${k === g ? 'on' : ''}" data-act="v3ThemeG" data-v="${k}">${n} ${found.filter(x => !k || side(x) === k).length}</button>`).join('')}</div>`;
  const chips = `<div class="v3-chips" role="group" aria-label="${esc(TL().h)}">${['', ...tags].map(k => `<button type="button" aria-pressed="${k === cur}" class="${k === cur ? 'on' : ''}" data-act="v3Tag" data-v="${esc(k)}">${esc(k ? (TL().tag || {})[k] || k : q ? TL().all : TL().hot)}</button>`).join('')}</div>`;
  const line = x => x.days && x.days.length ? x.days.map((d, k) => `<span><b>${S.lang === 'ko' ? `${k + 1}일` : esc(T.day(k + 1))}</b><em>${esc(d.map(pn).join(' → '))}</em></span>`).join('') : `<span><em>${esc((x.picks || []).map(([r, id]) => PBY[id] ? `${rn(r)} ${pn(id)}` : rn(r)).join(' · '))}</em></span>`;
  const top = list.find(x => x.id === S.ui.themeSel) || list[0], rest = list.filter(x => x !== top);
  const card = x => `<article class="v3-tc" id="v3-top">
    <div class="ph" style="${x.photo ? `background-image:url('${esc(x.photo)}')` : ''}" role="img" aria-label="${esc(thT(x))}"><span class="bdg">${esc(TL().bdg)}</span></div>
    <div class="tx"><h2>${esc(thT(x))}</h2>${thS(x) ? `<p class="sub">${esc(thS(x))}</p>` : ''}<p class="ln dl">${line(x)}</p>
    <div class="ac">${x.days && x.days.length ? `<button type="button" class="btn" data-act="v3ThemeTake" data-v="${x.id}">${esc(TL().take)}</button>` : ''}${TL().diary ? `<a class="btn ghost" href="/story/?id=${encodeURIComponent(x.id)}&amp;from=klink">${esc(TL().diary)}</a>` : ''}</div></div></article>`;
  const P = Math.max(1, Math.ceil(rest.length / 6)), p = Math.min(P, Math.max(1, S.ui.themeP || 1));
  const short = x => { if (S.lang !== 'ko') return thT(x); const t = x.title.replace(/\s*여행\s*코스\s*추천\s*$/, '').replace(/\s*추천\s*$/, ''), n = x.nights, m = /\d+박 ?\d+일/.exec(x.sub || '');   // 글에 적힌 일수(예: 다낭 3박 5일)가 먼저
    return /박|겨울 여행지/.test(t) ? t : m ? `${t} ${m[0]}` : n != null ? `${t} ${n ? `${n}박 ${n + 1}일` : '하루'}` : t; };
  const tile = x => `<button type="button" class="v3-tile" data-act="v3ThemeSel" data-v="${x.id}"><span class="ph" style="${x.photo ? `background-image:url('${esc(x.photo)}')` : ''}"></span><b>${esc(short(x))}</b><small>${esc(thS(x))}</small></button>`;
  const a0 = Math.max(1, Math.min(p - 2, P - 4)), nums = []; for (let i = a0; i <= Math.min(P, a0 + 4); i++) nums.push(i);
  const pager = P > 1 ? `<nav class="v3-pg" aria-label="쪽 이동"><button type="button" data-act="v3ThemeP" data-v="${p - 1}" aria-label="이전 쪽" ${p <= 1 ? 'disabled' : ''}>‹</button>${nums.map(i => `<button type="button" data-act="v3ThemeP" data-v="${i}" class="${i === p ? 'on' : ''}" ${i === p ? 'aria-current="page"' : ''}>${i}</button>`).join('')}<button type="button" data-act="v3ThemeP" data-v="${p + 1}" aria-label="다음 쪽" ${p >= P ? 'disabled' : ''}>›</button></nav>` : '';
  const rg = q && !top ? REGION_IDS.find(r => REGIONS[r] && REGIONS[r].t.some(n => v3Nrm(n) === v3Nrm(q))) : null;
  const none = q ? `<div class="v3-tno"><b>${esc(TL().noQ(q))}</b><p>${esc(TL().noS)}</p>${TL().ask ? `<button type="button" class="btn" data-act="v3ThemeAsk">${esc(TL().ask)}</button>` : ''}${rg ? `<button type="button" class="btn ghost" data-act="region" data-v="${rg}">${esc(TL().map(rn(rg)))}</button>` : ''}</div>` : `<p class="v3-load">${esc(TL().no)}</p>`;
  const body = `${seg}${top ? chips : ''}${!q && !cur && typeof euHome === 'function' ? euHome(g) : ''}${!q && !cur ? ckHome(g) : ''}
    ${top ? card(top) : none}
    ${rest.length ? `<h2 class="v3-h2">${esc(q ? TL().found(rest.length) : TL().other(rest.length))}</h2><div class="v3-tiles">${rest.slice((p - 1) * 6, p * 6).map(tile).join('')}</div>${pager}` : ''}`;
  if (part) return body;
  return `<div class="v3-theme">${head}<h1 class="v2-h1 sm">${esc(TL().h)}</h1>
    <label class="v3-tq">${ICONS.search}<input id="thq" type="search" enterkeyhint="search" autocomplete="off" maxlength="40" placeholder="${esc(TL().ph)}" aria-label="${esc(TL().ph)}" value="${esc(S.ui.themeQ || '')}"></label>
    <div id="v3-tres">${body}</div>
    ${S.lang === 'ko' ? `<p class="v3-src">운영자가 공식 관광 안내를 바탕으로 고른 추천 코스예요. 직접 다녀온 후기가 아니에요.</p>` : ''}</div>`;
}
/* 이야기 목록(scripts/story_page.html THM)과 같은 묶음 — 바꿀 때 함께 */
const V3_THM = [['바다', /바다|해변|해안|섬|오동도|갯배|동해/], ['밤·노을', /야경|밤바다|야시장|해돋이|일출|노을|일몰|선셋/], ['먹거리', /시장|먹거리|제철|과메기|커피/], ['역사', /궁궐|한옥|신라|역사|근대|아사쿠사|호이안/], ['겨울', /겨울|감귤|연말/]];   /* 2026-12-25 대표 '응': 최근 인기까지 여섯 개 */
/* 버튼에서 뺀 말도 검색으로는 찾는다 */
const V3_FIND = [['섬', V3_THM[0][1]], ['야경', /야경|밤바다|야시장/], ['해돋이|일몰', /해돋이|일출|노을|일몰/], ['시장', V3_THM[2][1]], ['한옥', V3_THM[3][1]], ['뚜벅이|기차여행|대중교통|차 없이|car free|无需开车|車なし', /KTX|ITX|지하철|도보|고속버스/], ['드라이브|자동차|by car|自驾|ドライブ', /렌터카|드라이브/]];
ACT.v3Tag = v => { S.ui.themeTag = v || ''; S.ui.themeP = 1; S.ui.themeSel = null; renderPanel(); };
ACT.v3ThemeG = v => { S.ui.themeG = v || ''; S.ui.themeP = 1; S.ui.themeSel = null; renderPanel(); };
/* 글자를 칠 때는 검색 칸을 그대로 두고 아래만 바꾼다(한글 조합이 끊기지 않게) */
{ let tm = null; document.addEventListener('input', e => { if (!e.target || e.target.id !== 'thq') return; S.ui.themeQ = e.target.value; S.ui.themeP = 1; S.ui.themeSel = null; const b = document.getElementById('v3-tres'); if (b && THEMES) { b.innerHTML = panelTheme(true); bindPanel(); } clearTimeout(tm); tm = setTimeout(() => { persist(); if (S.ui.themeQ.trim().length > 1) track('klink_theme_search', { n: b ? b.querySelectorAll('.v3-tile, .v3-tc').length : 0 }); }, 900); });
  document.addEventListener('keydown', e => { if (e.target && e.target.id === 'thq' && e.key === 'Enter' && !e.isComposing) e.target.blur(); }); }
ACT.v3ThemeAsk = () => { S.ui.aiQ = String(S.ui.themeQ || '').trim(); S.ui.themeQ = ''; S.aiRes = null; go('home'); setTimeout(() => { const el = document.getElementById('ai-q'); if (el) { el.value = S.ui.aiQ; el.focus(); } }, 80); };
ACT.v3ThemeP = v => { S.ui.themeP = +v; renderPanel(); };
ACT.v3ThemeSel = id => { S.ui.themeSel = id; renderPanel(); const e = document.getElementById('v3-top'); if (e) e.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion:reduce)').matches ? 'auto' : 'smooth' }); track('klink_theme_view', { story: id }); };
/* 2026-12-22 대표: '코스 담기'는 글에 적힌 코스 그대로 — 전에는 자동 일정기가 순서를 다시 짜며 한라산·독일마을 등을 빼거나 글에 없는 곳을 넣었음.
   날짜를 바꿔도 유지. 뺀 곳은 빠지고, 더한 곳은 가장 가벼운 날 끝에. 일수나 지역이 바뀌면 자동 일정기로 돌아간다 */
{ const _gp = generatePlan;
  generatePlan = function () {
    const P = _gp.apply(this, arguments), C = S.course;
    if (!P || !C || !C.exact || C.days.length !== P.days.length || P.days.some(d => d.r !== C.r)) return P;
    const shut = C.shut ? P.unsched.filter(u => u.why === 'closed' || (u.why === 'season' && PBY[u.id] && PBY[u.id].ev)) : [], off = new Set(shut.map(u => u.id));   // shut: 추천 코스(12-24)는 그날 쉬는 곳을 넣지 않고 알린다
    const D = C.days.map(d => d.filter(id => S.saved.includes(id) && PBY[id] && !off.has(id))), has = new Set(D.flat());
    if (!has.size) return P;
    S.saved.forEach(id => { if (!has.has(id) && !off.has(id) && PBY[id] && PBY[id].r === C.r) D.reduce((a, d) => d.length < a.length ? d : a).push(id); });
    P.days.forEach((d, i) => { let m = 0; d.stops = D[i].map(id => isFood(PBY[id]) ? { k: 'meal', id, slot: PBY[id].meal === 'dinner' || m++ ? 'dinner' : 'lunch' } : { k: 'place', id }); });
    P.unsched = shut; return P;
  }; }
function v3TakeTheme(x, fromStory) {
  if (!x || !x.days || !x.days.length) return false;
  S.ui.planSeg = 'route'; S.aiRes = null;
  loadMbtiPlan({ r: x.region, mbti: 'THEME', ppl: S.trip.people, days: x.days });
  if (S.course) { S.course.exact = true; S.plan = generatePlan(); persist(); renderAll(); }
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

/* ---------- 2026-12-23 L2: 일수 맞추기 — 담은 곳과 오가는 길 시간으로 며칠이 맞는지 일정기를 실제로 돌려 본다 (집에서 출발하는 국내 여행만) ----------
   · 날짜를 직접 고르지 않았으면(기본 주말 그대로) 다 들어가는 가장 짧은 일수로 잡는다. 집↔여행지 왕복이 4시간을 넘으면 당일치기로는 잡지 않는다.
   · 추천 코스가 그 일수에 다 안 들어가면 코스 순서를 지킨 채 날을 나눠 최대 이틀까지 늘린다.
   · 날짜를 직접 고른 여행은 바꾸지 않고 플래너에서 '늘리기·줄이기'만 권한다. */
const V3_WHY = ['full', 'meals', 'nodays'];
const v3LeftN = P => P ? P.unsched.filter(u => PBY[u.id] && V3_WHY.includes(u.why)).length : 99;
const v3HomeTrip = () => { const a = tripAir(); return !!a.home && !a.ov; };
const v3Crs = () => { const c = S.course; return c && c.days && c.days.length && !c.exact && S.saved.length && S.saved.every(id => PBY[id].r === c.r) ? c : null; };
function v3MinDays() {
  const a = tripAir(), R = tripOrder(), f = (c, r) => AIRPORTS[c].r === r ? 0 : airportLeg(c, REGIONS[r], r).min;
  const away = R.length ? f(a.arr, R[0]) + f(a.dep, R[R.length - 1]) : 0;
  return Math.max(1, R.length, away >= 240 ? 2 : 1);
}
function v3Try(n, course) { const e0 = S.trip.end, c0 = S.course; try { S.trip.end = addDays(S.trip.start, n - 1); if (course) S.course = course; return generatePlan(); } finally { S.trip.end = e0; S.course = c0; } }
function v3CourseOn(n) {   // 코스 순서를 지키며 n일로 나누기: 가장 많이 들어가는 자리에서 하루씩 나눈다
  const c = v3Crs(); if (!c || n <= c.days.length) return null;
  let days = c.days, best = null;
  while (days.length < n) { let b = null;
    days.forEach((d, i) => { for (let k = 1; k < d.length; k++) { const nd = [...days.slice(0, i), d.slice(0, k), d.slice(k), ...days.slice(i + 1)], P = v3Try(nd.length, Object.assign({}, c, { days: nd })), s = v3LeftN(P) * 100 + Math.max(...nd.map(x => x.length)); if (!b || s < b.s) b = { s, days: nd, P }; } });
    if (!b) return null; best = b; days = b.days; }
  return { n, days, P: best.P, left: v3LeftN(best.P) };
}
function v3Grow() {   // 하루·이틀 늘리면 더 들어가는지
  if (!S.plan || !v3HomeTrip()) return null;
  const cur = S.plan.days.length, l0 = v3LeftN(S.plan); if (!l0) return null; let best = null;
  for (let n = cur + 1; n <= Math.min(14, cur + 2); n++) { const P = v3Crs() && n > v3Crs().days.length ? null : v3Try(n), g = P ? { n, P, left: v3LeftN(P) } : v3CourseOn(n) || (Q => ({ n, P: Q, left: v3LeftN(Q) }))(v3Try(n));
    if (g.left < (best ? best.left : l0)) best = g; if (best && !best.left) break; }
  return best;
}
function v3Shrink() {   // 거의 빈 날이 있고 더 짧아도 다 들어가면
  if (!S.plan || !v3HomeTrip() || v3Crs() || (S.course && S.course.exact) || v3LeftN(S.plan) || S.plan.unsched.length) return null;
  const cur = S.plan.days.length; if (!S.plan.days.some(d => d.stops.filter(x => x.id && isSaved(x.id)).length <= 1)) return null;
  for (let n = v3MinDays(); n < cur; n++) { const P = v3Try(n); if (!v3LeftN(P) && !P.unsched.length) return { n, P, left: 0 }; }
  return null;
}
function v3CourseFit() { const g = S.order.length === 1 && v3Crs() ? v3Grow() : null; if (!g || !g.days) return 0; S.trip.end = addDays(S.trip.start, g.n - 1); S.course = Object.assign({}, S.course, { days: g.days }); S.plan = g.P; return g.n; }
function v3AutoDays() {
  if (!S.saved.length || !v3HomeTrip() || (S.course && S.course.days && S.saved.some(id => PBY[id].r === S.course.r))) return 0;
  const t = S.trip, d = DEFAULT().trip; if (!t.auto && (t.pick || t.start !== d.start || t.end !== d.end)) return 0;
  const cur = tripDates().length; let best = null;
  for (let n = v3MinDays(); n <= 7; n++) { const P = v3Try(n), l = v3LeftN(P) + P.unsched.filter(u => u.why === 'meals').length * .5 + P.days.filter(x => !x.stops.some(y => y.id && isSaved(y.id))).length;   // 못 넣은 곳 + 담은 곳이 하나도 없는 날 (12-24 담은 맛집이 빠지는 것보다는 하루 늘리는 쪽으로)
    if (!best || l < best.l) best = { n, l }; if (!l) break; }
  if (!best) return 0; t.end = addDays(t.start, best.n - 1); t.auto = 1; return best.n !== cur ? best.n : 0;
}
let V3_FIT = { k: '', v: null };
function v3FitBox() {
  if (S.lang !== 'ko' || !S.plan || S.plan.fixed) return '';
  const uns = S.plan.unsched.filter(u => PBY[u.id]).length, k = planSig() + v3Sig() + uns;
  if (V3_FIT.k !== k) { let v = null; try { v = v3Grow() || v3Shrink(); } catch (e) { console.error(e); } V3_FIT = { k, v }; }
  const g = V3_FIT.v, up = g && g.n > S.plan.days.length;
  if (uns) return `<div class="v3-fit"><button type="button" class="t" data-act="v3Detail">일정에 못 넣은 곳 ${uns}곳 ›</button>${up ? `<button type="button" class="g" data-act="v3FitDo">${esc(F.nights(g.n))}로 늘리기</button>` : ''}</div>`;
  if (g && !up && S.ui.fitNo !== S.tripId + ':' + S.plan.days.length) return `<div class="v3-fit ok"><span class="t">${esc(F.nights(g.n))}${g.n <= 1 ? '로도' : '이면'} 충분해요</span><button type="button" class="g" data-act="v3FitDo">줄이기</button><button type="button" class="x" data-act="v3FitNo" aria-label="이대로 두기">×</button></div>`;
  return '';
}
ACT.v3FitNo = () => { S.ui.fitNo = tripId() + ':' + S.plan.days.length; persist(); renderPanel(); };
ACT.v3FitDo = () => { const g = V3_FIT.v; if (!g || !S.plan) return;
  const stops = P => JSON.stringify(P.days.map(d => d.stops.map(x => x.id))); if (stops(generatePlan()) !== stops(S.plan) && !confirm('날짜 수를 바꾸면 직접 바꾼 순서가 자동 일정으로 돌아가요. 계속할까요?')) return;
  S.trip.end = addDays(S.trip.start, g.n - 1); if (g.days) S.course = Object.assign({}, S.course, { days: g.days }); S.plan = g.P; S.ui.day = 0; persist(); renderAll();
  toast(g.left ? `${F.nights(g.n)}로 바꿨어요 · 아직 ${g.left}곳이 남았어요` : `${F.nights(g.n)}로 바꾸고 모두 넣었어요`); track('klink_days_fit', { days: g.n }); };
/* 여행 정보에서 날짜·출발 시간·속도를 바꾸면 일정도 따라간다: 일수가 같으면 날짜만 옮기고(순서 유지), 다르면 다시 짠다 */
function v3Redate(was) {
  if (!S.plan || !S.saved.length) return ''; const t = S.trip, n = tripDates().length, ko = S.lang === 'ko';
  const same = (() => { try { const a = JSON.parse(S.plan.sig), b = JSON.parse(planSig()); return [4, 5, 6, 7, 8].every(i => a[i] === b[i]); } catch (e) { return false; } })() && n === S.plan.days.length;   /* 속도·출발역·시각 */
  if (same && was.start === t.start) return '';
  if (same) { const ds = tripDates(); S.plan.days.forEach((d, i) => { d.date = ds[i]; }); S.plan.sig = planSig(); return ko ? '날짜를 바꿨어요 · 순서는 그대로예요' : ''; }
  const g = v3CourseOn(n); if (g) { S.course = Object.assign({}, S.course, { days: g.days }); S.plan = g.P; } else S.plan = generatePlan();
  S.ui.day = 0; return ko ? `${F.nights(n)}에 맞춰 일정을 다시 짰어요` : '';
}

/* ---------- 플래너: 동선 · 경비 · 준비물, 일정 확정 (화면은 아래 v3 플래너) ---------- */
function v3Prep() { try { const it = chkItems(), d = chkState().done; return [it.filter(x => d[x.k]).length, it.length]; } catch (e) { return [0, 0]; } }
ACT.v3Seg = v => { if (v === 'prep' && S.ui.planSeg !== 'prep') track('klink_prep'); /* 12-23: 준비물 탭은 go('prep')를 안 거쳐 집계가 빠져 있었음 */ S.ui.planSeg = v; persist(); renderPanel(); const p = document.getElementById('pin'); if (p) p.scrollTop = 0; };
/* 2026-12-19 대표: 임시저장 · 확정 → 마이 여행으로, 새 플래너를 여러 개 */
const v3Sig = () => { try { return JSON.stringify([S.trip && S.trip.start, S.plan.days.map(d => [d.date, d.stops.map(x => x.id)])]); } catch (e) { return ''; } };
const v3Name = () => { const R = S.plan ? [...new Set(S.plan.days.map(d => d.r))] : tripOrder().filter(Boolean); return `${R.slice(0, 3).map(rn).join(' · ')} ${S.plan ? nn(S.plan.days.length) : ''}`.trim(); };
ACT.v3Save = () => { if (!S.plan) return; S.plan.savedAt = Date.now(); persist(); renderPanel(); toast(S.lang === 'ko' ? '임시저장했어요 · 마이 여행에서 이어서 볼 수 있어요' : 'Saved as draft'); track('klink_plan_save'); };
ACT.v3Fix = () => { if (!S.plan) return; if (noDate(S.trip)) { const fn = S.plan.days.length; openTrip('fix'); setTimeout(() => { window.__v3fixAfter = fn; }, 10); return; } S.plan.fixed = true; S.plan.fixSig = v3Sig(); S.plan.savedAt = Date.now(); S.ui.justFixed = v3Name(); S.ui.fixTop = true; S.ui.calM = null; persist(); track('klink_plan_fix'); go('mine'); const p = document.getElementById('pin'); if (p) p.scrollTop = 0; };
ACT.v3Unfix = () => { if (!S.plan) return; S.plan.fixed = false; persist(); renderPanel(); toast(S.lang === 'ko' ? '이제 일정을 고칠 수 있어요' : 'Back to draft'); };
{ const _per = persist; persist = function () { try { if (S.plan && S.plan.fixed && S.plan.fixSig && v3Sig() !== S.plan.fixSig) S.plan.fixed = false; } catch (e) {} return _per.apply(this, arguments); }; }
/* 새 여행: 지금 여행은 마이 여행에 남기고 빈 플래너로. 비회원은 이 탭에서 5개까지(12-14 결정대로 탭을 닫으면 사라짐), 회원은 10개 */
{ const _tn = ACT.tripNew; ACT.tripNew = () => { if (!MEMBER && (S.saved.length || S.plan) && tripList().filter(t => t.id !== tripId()).length >= 4) { V3_AGAIN = () => ACT.tripNew(); v3Full(); V3_AGAIN = null; return; }
  _tn(); S.ui.planSeg = 'route'; go('plan'); }; }
ACT.v3Open = id => { if (id === tripId()) { go('plan'); return; } ACT.tripOpen(id); };
/* 12-23 S6: 확정한 여행 카드에서 바로 준비물·공유 */
ACT.v3TripPrep = id => { if (id !== tripId()) ACT.tripOpen(id); if (id === tripId()) go('prep'); };
ACT.v3TripShare = (id, el) => { if (id !== tripId()) { ACT.tripOpen(id); if (id === tripId()) ACT.shareTrip(null, null); return; } ACT.shareTrip(null, el); };
/* 2026-12-23 대표 컨펌 K7: 확정한 여행을 휴대폰 달력에. 날짜마다 하루 일정 하나(시간은 바뀔 수 있어 순서만 적는다) */
function calDays() {
  return (S.plan ? S.plan.days : []).map((d, i) => ({ date: d.date, title: `${rn(d.r)} ${i + 1}일차`, names: d.stops.map(x => x.id ? pn(x.id) : '').filter(Boolean) }));
}
function calIcs(days, name) {
  const e = s => String(s).replace(/([\\,;])/g, '\\$1').replace(/\n/g, '\\n'), ymd = s => s.replace(/-/g, '');
  const fold = l => { const enc = new TextEncoder(); let o = '', n = 0; for (const c of l) { const b = enc.encode(c).length; if (n + b > 73) { o += '\r\n '; n = 1; } o += c; n += b; } return o; };
  const now = new Date().toISOString().replace(/[-:]|\.\d+/g, '');
  return ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//aroundtool//K-Link//KO', 'CALSCALE:GREGORIAN', 'METHOD:PUBLISH', 'X-WR-CALNAME:' + e(name),
    ...days.flatMap((d, i) => ['BEGIN:VEVENT', `UID:${tripId()}-${i + 1}@aroundtool.com`, 'DTSTAMP:' + now, 'DTSTART;VALUE=DATE:' + ymd(d.date), 'DTEND;VALUE=DATE:' + ymd(addDays(d.date, 1)),
      'SUMMARY:' + e(d.title + (d.names.length ? ' · ' + d.names[0] + (d.names.length > 1 ? ` 외 ${d.names.length - 1}곳` : '') : '')), 'DESCRIPTION:' + e(d.names.map((n, k) => `${k + 1}. ${n}`).join('\n') + '\n\nK링크에서 보기 https://www.aroundtool.com/klink/'), 'TRANSP:TRANSPARENT', 'END:VEVENT']),
    'END:VCALENDAR'].map(fold).join('\r\n') + '\r\n';
}
ACT.v3TripCal = id => {
  if (id !== tripId()) ACT.tripOpen(id);
  const days = calDays(); if (!days.length) return;
  const name = v3Name(), end = addDays(days[days.length - 1].date, 1);
  const g = 'https://calendar.google.com/calendar/render?action=TEMPLATE&text=' + encodeURIComponent(name) + '&dates=' + days[0].date.replace(/-/g, '') + '/' + end.replace(/-/g, '') +
    '&details=' + encodeURIComponent(days.map((d, i) => `${i + 1}일차 ${d.names.join(' → ')}`).join('\n') + '\n\nhttps://www.aroundtool.com/klink/').slice(0, 1500);
  openModal(`<h3>달력에 넣기</h3><p class="k-cal-s">${esc(name)} · ${esc(F.date(days[0].date))} – ${esc(F.date(days[days.length - 1].date))}</p>
    <button type="button" class="btn block" id="k-cal-f">휴대폰 달력에 넣기</button><a class="btn block ghost" href="${esc(g)}" target="_blank" rel="noopener" id="k-cal-g">구글 캘린더에 넣기</a>`, m => {
    m.querySelector('#k-cal-f').onclick = () => {
      const b = new Blob([calIcs(days, name)], { type: 'text/calendar;charset=utf-8' }), f = name.replace(/[^0-9A-Za-z가-힣 ]/g, '') + '.ics', a = document.createElement('a');
      a.href = URL.createObjectURL(b); a.download = f; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 60000);
      track('klink_calendar', { kind: 'ics' }); closeModal(); toast('받은 파일을 누르면 달력에 들어가요'); };
    m.querySelector('#k-cal-g').onclick = () => { track('klink_calendar', { kind: 'google' }); setTimeout(closeModal, 200); };
  });
};
ACT.v3Cal = v => { S.ui.calM = v3CalM() + (+v); renderPanel(); };
/* 12-25 K52: 달력은 가장 가까운 여행이 있는 달부터 보인다(확정하고 나면 '이 달에는 여행이 없어요'가 나오던 것). 화살표로 넘긴 뒤에는 그 달 그대로 */
function v3CalM() { if (S.ui.calM != null) return S.ui.calM; const t0 = ymd(new Date()), L = [{ trip: S.trip, plan: S.plan, saved: S.saved }, ...tripList().filter(x => x.id !== tripId())].filter(x => x.trip && !noDate(x.trip) && (x.plan || (x.saved || []).length) && x.trip.end >= t0).map(x => x.trip.start).sort();
  if (!L.length || L[0] <= t0) return 0; const a = toDate(L[0]), b = new Date(); return (a.getFullYear() - b.getFullYear()) * 12 + a.getMonth() - b.getMonth(); }
ACT.v3CalView = v => { S.ui.myView = v; persist(); renderPanel(); };

/* ---------- 위쪽 줄(모든 K링크 화면 같은 자리): 로고 › K링크 · 로그인/닉네임 · 언어 (2026-12-19 대표) ---------- */
const K3_LOGIN = { ko: '로그인 · 가입', en: 'Log in', zh: '登录', ja: 'ログイン' };   /* 12-29 좁은 화면에서 로고 옆 글자와 붙던 것 */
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

/* ---------- 마이 여행 (시안 ⑤): 다가오는 여행 · 지난 여행 · 이용 내역 ---------- */
{
  const _ms3 = ACT.mySeg;
  ACT.mySeg = v => { if (v === 'prep') { S.ui.planSeg = 'prep'; go('plan'); return; } return _ms3(v); };
  const _v2seg = ACT.v2seg;
  ACT.v2seg = v => { if (v === 'prep') { S.ui.planSeg = 'prep'; go('plan'); return; } return _v2seg(v); };
  const _pm3 = panelMine;
  panelMine = function () {
    if (S.lang !== 'ko') return _pm3.apply(this, arguments);
    const t = myMbti(), m = MYT(), ds = tripDates(), ids = S.saved.filter(id => PBY[id]), n = ids.length, [a, b] = v3Prep();
    const tt = typeof tripToday === 'function' ? tripToday() : null, ended = !!(tt && tt.ended);
    const name = v3Name() || '이름 없는 여행';
    const ph = ids.map(id => spotOf(id).s && spotOf(id).s.photo).find(Boolean);
    const acct = MEMBER ? (() => { const me = myMe() || {}; return `<a class="my-acct" href="/story/?me=1">${me.pic ? `<img src="${esc(me.pic)}" alt="">` : `<span class="av">${esc(String(me.name || '·').slice(0, 1))}</span>`}<span class="tx"><b>${esc(me.name || '마이 여행')}</b><small>${V2_CLOUD}${esc(m.synced)}</small></span><span class="go">${esc(m.mypage)} ›</span></a>`; })() : '';
    const today = ymd(new Date()), cur = (n || S.plan) ? Object.assign(tripSnap(), { cur: true }) : null;
    const all = tripList().filter(x => x.id !== tripId() && ((x.saved || []).length || x.plan));
    const trips = (cur ? [cur] : []).concat(all), st = x => x.plan && x.plan.fixed ? 'fix' : 'tmp';
    const past = trips.filter(x => x.trip && !noDate(x.trip) && x.trip.end < today), fut = trips.filter(x => !past.includes(x));
    const nm = x => { if (x.cur) return name; const L = tripLabel(x); return `${L.name}${x.plan ? ' ' + nn(x.plan.days.length, x.trip) : ''}`; };
    const phOf = x => { const id = (x.saved || []).find(i => PBY[i] && spotOf(i).s && spotOf(i).s.photo); return id ? spotOf(id).s.photo.src : ''; };
    const dleft = x => x.trip ? Math.round((toDate(x.trip.start) - toDate(today)) / 864e5) : null;
    const card = x => { const d = noDate(x.trip) ? null : dleft(x), f = st(x) === 'fix', ph = phOf(x), pk = x.cur ? `준비물 ${a}/${b}` : '';
      const bd = (d != null && d >= 0 ? `D-${d === 0 ? 'DAY' : d} · ` : d != null && x.trip.end >= today ? '여행 중 · ' : '') + (f ? '정한 일정' : '짜는 중');
      const ask = S.ui.delAsk === x.id;
      return `<div class="v3-tw${f ? ' has-ac' : ''}"><button type="button" class="v3-trip" data-act="v3Open" data-v="${esc(x.id)}"><span class="ph" style="${ph ? `background-image:url('${esc(ph)}')` : ''}"></span><span class="tx"><span class="bd ${f ? '' : 'tmp'}">${esc(bd)}</span><b>${esc(nm(x))}</b><small>${x.trip ? (noDate(x.trip) ? '날짜 안 정함' : esc(F.date(x.trip.start)) + ' – ' + esc(F.date(x.trip.end))) : ''}${pk ? `<i class="pk">${esc(pk)}</i>` : ''}</small></span><span class="go">›</span></button><button type="button" class="v3-del${ask ? ' ask' : ''}" data-act="v3Del" data-v="${esc(x.id)}" aria-label="${esc(nm(x))} 삭제">${ask ? '정말 삭제' : '삭제'}</button>${f ? `<div class="v3-tac"><button type="button" class="btn" data-act="v3Open" data-v="${esc(x.id)}">일정 보기</button><button type="button" class="btn ghost" data-act="v3TripPrep" data-v="${esc(x.id)}">준비물</button><button type="button" class="btn ghost" data-act="v3TripCal" data-v="${esc(x.id)}">달력에 넣기</button><button type="button" class="btn ghost" data-act="v3TripShare" data-v="${esc(x.id)}">공유</button><button type="button" class="btn ghost ck-w" data-act="preGo" data-v="${esc(x.id)}">${esc(ckT().pre)}</button></div>` : ''}</div>`; };
    /* 여행 달력 */
    const base = new Date(); base.setDate(1); base.setMonth(base.getMonth() + v3CalM());
    const Y = base.getFullYear(), M = base.getMonth(), first = new Date(Y, M, 1).getDay(), days = new Date(Y, M + 1, 0).getDate();
    const cells = []; for (let k = 0; k < 42; k++) { const dt = new Date(Y, M, 1 - first + k); cells.push(dt); if (k >= 34 && dt.getMonth() !== M && dt.getDay() === 6) break; }
    const hit = dk => trips.filter(x => x.trip && !noDate(x.trip) && x.trip.start <= dk && dk <= x.trip.end);
    const grid = cells.map(dt => { const dk = ymd(dt), hs = hit(dk), out = dt.getMonth() !== M;
      return `<div class="d${out ? ' x' : ''}${dt.getDay() === 0 ? ' su' : ''}${dk === today ? ' td' : ''}"><span>${dt.getDate()}</span>${hs.slice(0, 2).map((x, j) => `<i class="bd ${st(x)}${dk === x.trip.start || dt.getDay() === 0 ? ' s' : ''}${dk === x.trip.end || dt.getDay() === 6 ? ' e' : ''}" style="bottom:${3 + j * 9}px" data-act="v3Open" data-v="${esc(x.id)}"></i>`).join('')}</div>`; }).join('');
    const inMonth = trips.filter(x => x.trip && !noDate(x.trip) && x.trip.start.slice(0, 7) <= `${Y}-${String(M + 1).padStart(2, '0')}` && x.trip.end.slice(0, 7) >= `${Y}-${String(M + 1).padStart(2, '0')}`);
    const cal = `<div class="v3-cal"><div class="m"><button type="button" data-act="v3Cal" data-v="-1" aria-label="이전 달">‹</button><b>${Y}년 ${M + 1}월</b><button type="button" data-act="v3Cal" data-v="1" aria-label="다음 달">›</button></div>
      <div class="g">${['일', '월', '화', '수', '목', '금', '토'].map((w, j) => `<div class="w${j ? '' : ' su'}">${w}</div>`).join('')}${grid}</div>
      ${inMonth.length ? `<div class="lg">${inMonth.map(x => `<button type="button" class="${st(x)}" data-act="v3Open" data-v="${esc(x.id)}">${esc(nm(x).split(' ')[0])} · ${st(x) === 'fix' ? '정한 일정' : '짜는 중'}</button>`).join('')}</div>` : '<p class="v3-none">이 달에는 여행이 없어요</p>'}</div>`;
    const just = S.ui.justFixed ? `<div class="v3-done">✓ <span><b>${esc(S.ui.justFixed)}</b> 일정을 정했어요</span></div>` : ''; S.ui.justFixed = null;
    const tiles = `<section class="v3-use" aria-label="이용 내역"><h2>이용 내역</h2><div class="g">
      ${t ? `<button type="button" data-act="mbtiMenu"><b>${esc(t.mbti)}</b><span>여행 성향</span></button>` : '<button type="button" data-act="mbtiPick"><b>＋</b><span>여행 성향 넣기</span></button>'}
      <div><b>${AI_N()}회</b><span>떠몽이 코스</span></div><div><b>${trips.length}개</b><span>여행</span></div></div></section>`;
    const calH = `<h2 class="v3-h2">여행 달력</h2>${cal}`;   /* 확정 직후에는 달력보다 방금 확정한 여행(준비물·공유)을 먼저 */
    return `<div class="v2-mine v3-mine"><h1 class="v2-h1 sm">마이 여행</h1>${just}${acct}
      ${S.ui.fixTop ? '' : calH}
      <h2 class="v3-h2">다가오는 여행</h2>${fut.length ? fut.slice(0, 5).map(card).join('') : `<div class="v3-empty"><b>아직 다가오는 여행이 없어요</b><p>떠몽이에게 물어보거나 테마에서 코스를 담아 보세요.</p></div>`}
      <button type="button" class="v3-newtrip" data-act="myNew">＋ 새 여행 만들기</button>${S.ui.fixTop ? calH : ''}
      ${past.length ? `<h2 class="v3-h2">지난 여행</h2>${past.slice(0, 5).map(x => `<button type="button" class="v3-row" data-act="v3Open" data-v="${esc(x.id)}"><span>${esc(nm(x))} · ${esc(F.date(x.trip.start))}</span><i>다시 보기 ›</i></button>`).join('')}` : ''}
      ${MEMBER || !hintOnce('mine') ? '' : '<p class="v3-note">로그인하지 않으면 여행은 이 창에서만 보관돼요(5개까지). 로그인하면 어디서든 이어 볼 수 있어요.</p>'}
      ${tiles}
      <div class="v2-reset"><button class="v2-link danger" data-act="v2reset">${esc((RESET_T[S.lang] || RESET_T.en).btn)}</button><small>${esc((RESET_T[S.lang] || RESET_T.en).sub)}</small></div></div>`;
  };
}

/* ---------- 플래너 동선 (시안 ④): 제목·D-day, 날짜 카드(펼친 날은 장소 목록), 아래 [공유][일정 확정하기] ---------- */
ACT.v3Day = v => { S.ui.day = +v; S.ui.dayOpen = true; S.ui.dayX = ''; persist(); renderPanel(); if (isDesk()) renderStage();
  const c = pin.querySelector('section.v3-day.on'); if (c) { const r = c.getBoundingClientRect(), b = pin.getBoundingClientRect(), scr = pin.scrollHeight > pin.clientHeight + 4 ? pin : pin.closest('.panel') || pin; if (r.top < b.top || r.top > b.top + b.height * .6) scr.scrollTop += r.top - Math.max(b.top, 0) - 12; } };
ACT.v3Detail = () => { const e = pin.querySelector('#k-uns'); if (e) e.scrollIntoView({ block: 'center', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); };
/* 2026-12-23 대표 컨펌 T7: 날짜 카드와 시간표를 한 화면으로. 카드 아래 버튼은 그 자리에서 지도·길찾기 앱·더 보기를 연다 */
ACT.v3X = v => { S.ui.dayX = S.ui.dayX === v ? '' : v; renderPanel(); };
ACT.goSend = () => { S.ui.planSeg = 'route'; S.ui.dayX = 'send'; renderPanel(); setTimeout(() => { const b = pin.querySelector('.k-send'); if (b) b.scrollIntoView({ block: 'center', behavior: 'smooth' }); }, 60); };
/* 2026-12-23 대표 컨펌 T8: 작은 안내 글은 처음 한 번만. 본 안내는 이 기기에만 표시해 둔다 */
const HINT_NOW = {};
function hintOnce(k) {
  if (HINT_NOW[k]) return Date.now() - HINT_NOW[k] < 6000; let m = {}; try { m = JSON.parse(localStorage.getItem('klink-hint') || '{}') || {}; } catch (e) {}
  if (m[k]) { HINT_NOW[k] = 1; return false; } HINT_NOW[k] = Date.now(); m[k] = 1; try { localStorage.setItem('klink-hint', JSON.stringify(m)); } catch (e) {} return true; }
const PSW = () => ({ ko: ['정한 일정', MEMBER ? '자동 저장됨' : '이 창에 저장됨', '공유', '수정하기', '', '이 일정으로 정하기', ''], en: ['Confirmed', 'Draft', 'Share', 'Edit', 'Save draft', 'Confirm plan', 'Drafts save automatically'], zh: ['已确定', '草稿', '分享', '修改', '保存草稿', '确定行程', '草稿会自动保存'], ja: ['確定', '下書き', '共有', '編集', '下書き保存', '日程を確定', '下書きは自動で保存されます'] }[S.lang] || ['Confirmed', 'Draft', 'Share', 'Edit', 'Save draft', 'Confirm plan', 'Drafts save automatically']);
function v3Route() {
  const P = S.plan, ds = P.days, n = ds.length, i = clamp(S.ui.day, 0, n - 1), R = [...new Set(ds.map(d => d.r))];
  const dd = Math.round((toDate(ds[0].date) - toDate(ymd(new Date()))) / 864e5), [a, b] = v3Prep();
  const ko = S.lang === 'ko';
  /* 2026-12-29 대표 '사진 참고 오류': 날짜 줄과 상태 글이 겹치던 것. 제목 아래 한 줄에 차례로 놓아 겹칠 수 없게 하고, 저장 안내는 맨 아래 한 곳에서만 말한다 */
  const dl = dd >= 0 && !noDate(S.trip) ? (dd === 0 ? 'D-DAY' : 'D-' + dd) : '', tag = [P.fixed ? PSW()[0] : '', dl].filter(Boolean).join(' · ');
  const head = `<div class="v3-phd"><h1>${esc(R.map(rn).join(' · '))} ${esc(nn(n))}</h1><div class="ph-r"><button type="button" class="v3-when" data-act="trip" aria-label="${esc({ ko: '날짜·인원 바꾸기', zh: '更改日期和人数', ja: '日付・人数を変更' }[S.lang] || 'Change dates and people')}"><span>${noDate(S.trip) ? `<b>${esc(ND_T()[0])}</b>` : esc([...new Set([ds[0].date, ds[n - 1].date])].map(d => T.mdShort(toDate(d))).join(' – '))} · ${esc(T.ppl ? T.ppl(S.trip.people) : S.trip.people)}</span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20h4L19 9l-4-4L4 16z"/></svg></button>${tag ? `<span class="dd${P.fixed ? ' on' : ''}">${esc(tag)}</span>` : ''}</div></div>`;
  const uv = (() => { try { return budgetCalc(P).used || 0; } catch (e) { return 0; } })(), wan = String(Math.round(uv / 1000) / 10), bu = !uv ? '' : ' ' + (ko ? manShort(uv) : S.lang === 'zh' || S.lang === 'ja' ? `₩${wan}万` : uv >= 1e6 ? `₩${(uv / 1e6).toFixed(2)}M` : `₩${Math.round(uv / 1000)}K`);   /* 2026-12-29 합계는 탭 이름에 한 번만 */
  const L = { ko: ['일정', `경비${bu}`, `준비물 ${a}/${b}`], en: ['Route', `Budget${bu}`, `Packing ${a}/${b}`], zh: ['路线', `费用${bu}`, `清单 ${a}/${b}`], ja: ['ルート', `費用${bu}`, `持ち物 ${a}/${b}`] }[S.lang] || ['Route', `Budget${bu}`, `Packing ${a}/${b}`];
  const bar = `<div class="v3-pseg" role="tablist">${['route', 'cost', 'prep'].map((k, j) => `<button type="button" role="tab" aria-selected="${k === (S.ui.planSeg || 'route')}" class="${k === (S.ui.planSeg || 'route') ? 'on' : ''}" data-act="v3Seg" data-v="${k}">${esc(L[j])}</button>`).join('')}</div>`;
  return { head, bar, i };
}
{
  const _pp4 = panelPlan;   /* 12-24 K17: 담지 않았는데 자동으로 넣은 식당에는 '추천 식당' 표시를 남긴다(12-23 글자 줄이기 때 뺐던 것) */
  panelPlan = function () {
    if (!S.plan) { if (S.lang !== 'ko' || S.saved.length) return _pp4.apply(this, arguments);
      const others = tripList().filter(x => x.id !== tripId() && ((x.saved || []).length || x.plan));
      return `<div class="v3-plan v3-new"><h1 class="h1">새 여행</h1><p class="v3-sub">언제, 어디로 갈까요?</p>
        <div class="v3-start"><span class="ic">${V2_IC.plan}</span><b>어떻게 시작할까요?</b><p>떠몽이에게 묻거나, 지도·테마에서 장소를 담으면<br>일정에 들어가요.</p>
        <button type="button" class="btn v3-blue" data-act="v2go" data-v="home">떠몽이에게 코스 받기</button><button type="button" class="btn ghost" data-act="v2go" data-v="map">지도에서 담기</button>
        <div class="chips">${['seoul', 'busan', 'jeju', 'gyeongju'].filter(r => typeof rn === 'function' && PLACES.some(p => p.r === r)).map(r => `<button type="button" data-act="region" data-v="${r}">${esc(rn(r))}</button>`).join('')}</div></div>
        ${others.length ? `<button type="button" class="v3-row" data-act="v2go" data-v="mine"><span><b>지금 짜는 여행</b> · ${others.slice(0, 2).map(x => { const L = tripLabel(x); return esc(L.name + (x.plan ? ' ' + nn(x.plan.days.length, x.trip) : '')) + ' · ' + (x.plan && x.plan.fixed ? '정한 일정' : '짜는 중'); }).join(' / ')}</span><i>${others.length}개 ›</i></button>` : ''}</div>`; }
    const seg = ['route', 'cost', 'prep'].includes(S.ui.planSeg) ? S.ui.planSeg : 'route';
    const { head, bar, i } = v3Route(), P = S.plan, ko = S.lang === 'ko', R1 = new Set(P.days.map(d => d.r)).size;
    if (seg === 'cost') return `<div class="v3-plan">${head}${bar}${budgetBox(P)}${passBox(P)}</div>`;
    if (seg === 'prep') return `<div class="v3-plan">${head}${bar}<div class="v3-prep">${panelPrep()}</div></div>`;
    /* 시간표·교통편·숙소는 원래 화면에서 만든 것을 가져와 한 화면에 다시 놓는다 */
    const wasO = S.ui.dayOpen; S.ui.dayOpen = true; const tp = document.createElement('template'); try { tp.innerHTML = _pp4.apply(this, arguments); } finally { S.ui.dayOpen = wasO; }
    const old = tp.content, cut = q => { const e = old.querySelector(q); if (!e) return ''; e.remove(); return e.outerHTML; }, all = q => [...old.querySelectorAll(q)].map(e => e.outerHTML).join('');
    const tlEl = old.querySelector('.tl');
    if (tlEl) tlEl.querySelectorAll('.ent').forEach(e => { const tm = (e.querySelector('.tm') || {}).textContent; e.querySelectorAll('.pill').forEach(x => { if (x.textContent.trim() === (tm || '').trim()) x.remove(); }); const g = e.querySelector('.tags'); if (g && !g.children.length) g.remove();
      const op = e.querySelector('[data-act="openPlace"]'), my = op && PBY[op.dataset.v]; const cb = op ? coTag(op.dataset.v) : ''; if (cb) e.querySelector('.nm').insertAdjacentHTML('beforeend', cb);
      if (my && my.my && (my.noloc || !S.co)) e.querySelector('.nm').insertAdjacentHTML('beforeend', `<span class="v3-my">${my.noloc ? (ko ? '위치 미정' : 'No location') : (ko ? '내가 넣음' : 'Added')}</span>`); });
    const tl = tlEl ? tlEl.outerHTML : '', send = cut('.k-send,.k-gsend'), uns = P.unsched.filter(u => PBY[u.id]);
    const W = { ko: ['장소 더하기', '지도', '길찾기 앱', '더 보기', '이 날 순서 자동으로', '이 날 경비 추가', '숙소', '일정에 못 넣은 곳', '이동'], en: ['Add a place', 'Map', 'Map app', 'More', 'Auto-order this day', 'Add expense', 'Stay', 'Not scheduled', 'Moving'], zh: ['添加地点', '地图', '导航应用', '更多', '自动排序当天', '添加当天费用', '住宿', '未排入行程', '交通'], ja: ['場所を追加', '地図', '地図アプリ', 'その他', 'この日の順番を自動で', 'この日の費用を追加', '宿', '日程に入らなかった場所', '移動'] }[S.lang] || ['Add a place', 'Map', 'Map app', 'More', 'Auto-order this day', 'Add expense', 'Stay', 'Not scheduled', 'Moving'];
    const X = S.ui.dayX || '', xb = (k, t) => `<button type="button" class="btn ghost sm" data-act="v3X" data-v="${k}" aria-expanded="${X === k}">${esc(t)}</button>`;
    const cards = P.days.map((d, k) => {
      const c = `--c:${LINE[k % LINE.length]};--lc:${LINE[k % LINE.length]}`, tt = noDate(S.trip) ? (ko ? `${k + 1}일차` : esc(T.day(k + 1))) : `${ko ? `${k + 1}일` : esc(T.day(k + 1))} · ${esc(F.date(d.date))}`;
      if (k !== i) { const stops = d.stops.filter(q => q.id && PBY[q.id]);
        return `<button type="button" class="v3-day" data-act="v3Day" data-v="${k}" style="${c}" aria-expanded="false"><b>${tt}</b><span>${esc(stops.slice(0, 2).map(q => pn(q.id)).join(' → ') || (ko ? '자유 일정' : 'Free'))}${stops.length > 2 ? ' …' : ''} ›</span></button>`; }
      const sc = scheduleDay(P, k), m = daySpend(P, k), sub = [sc.inMin ? `${W[8]} ${F.dur(sc.inMin)}` : '', m ? (ko ? '하루 경비 약 ' + manShort(m).replace(/만$/, '만원') : '~' + manShort(m)) : '', R1 > 1 ? rn(d.r) : ''].filter(Boolean).join(' · ');
      return `<section class="v3-day on" style="${c}"><div class="h"><b>${tt}</b>${sub ? `<small>${esc(sub)}</small>` : ''}</div>${v3Holi(d)}
        ${tl || `<p class="v3-none">${ko ? '아직 장소가 없어요' : 'No places yet'}</p>`}
        <button type="button" class="v3-add" data-act="addStop" data-v="${k}">＋ ${esc(W[0])}</button>
        <div class="v3-xb">${isDesk() ? '' : xb('map', W[1])}${send ? xb('send', W[2]) : ''}${xb('more', W[3])}</div>
        ${X === 'map' && !isDesk() ? '<div class="routebox inline" id="rbox"></div>' : X === 'send' ? send : X === 'more' ? `<div class="v3-xm"><button type="button" data-act="optDay" data-v="${k}">${esc(W[4])}</button><button type="button" data-act="expDay" data-v="${k}">${esc(W[5])}</button><button type="button" data-act="rainDay" data-v="${k}">${esc(ckT().rain)}</button><button type="button" data-act="spOpen" data-v="${k}">${esc(spT().m)}</button></div>` : ''}</section>`;
    }).join('');
    const unsH = uns.length ? `<div class="sec" id="k-uns"><h3>${esc(W[7])}</h3></div>${[...old.querySelectorAll('.list')].filter(e => e.querySelector('[data-act="placeUns"],.prow')).map(e => e.outerHTML).join('')}` : '';
    const ban = all('.banner'), rt = R1 > 1 ? cut('.k-sum .route') : '';
    const extra = `<div class="v3-ex">${cut('.k-trd')}<div class="sec"><h3>${esc(W[6])}</h3></div>${cut('.k-stays')}${cut('.k-stayallow')}</div>`;
    const PT = PL_T[S.lang] || PL_T.ko, next = `<div class="k-nexts"><button type="button" data-act="shareSheet">${ICONS.copy}<span>${esc(PT.share)}</span></button></div>`;
    const ai = S.course && S.course.ai && S.aiFor ? `<p class="v3-ai"><span class="ai-b sm">AI</span>${ko ? '떠몽이(A.I)가 고른 코스' : 'Picked by AI'}${S.aiFor.mbti ? ` · ${esc(S.aiFor.mbti)}` : ''}${S.aiFor.wish ? ` · '${esc(S.aiFor.wish)}'` : ''}</p>` : '';
    const dock = P.fixed ? `<div class="v3-dock"><button type="button" class="btn ghost" data-act="shareTrip">${esc(PSW()[2])}</button><button type="button" class="btn ghost" data-act="v3Unfix">${esc(PSW()[3])}</button></div>`
      : `<div class="v3-dock one"><button type="button" class="btn v3-fixbtn" data-act="v3Fix">${esc(PSW()[5])}</button></div>`;
    return `<div class="v3-plan">${head}${bar}${coBar()}${ban}${ai}${rt}${evMissBox(P)}${v3FitBox()}${cards}${unsH}${v3AskAgain(P)}${budgetFold(P)}${extra}${next}${guestLine() || (P.fixed ? '' : `<p class="k-saved">${ICONS.check}${esc(ko ? PSW()[1] : PSW()[6])}</p>`)}${dock}</div>`;
  };
}

/* 12-24 K49: 국내 여행에 설날·추석이 끼면 그날 한 줄. 곳마다 쉬는지는 확인하지 못했으니 쉰다고 단정하지 않는다. 날짜: 관공서 공휴일(해마다 더한다) */
const HOLI = { '2027-02-07': 0, '2027-09-15': 1 };
function v3Holi(d) { const h = noDate(S.trip) || isOv(d.r) ? undefined : HOLI[d.date]; if (h === undefined) return '';
  const N = { ko: ['설날', '추석'], en: ['Seollal (Lunar New Year)', 'Chuseok'], zh: ['春节', '中秋节'], ja: ['旧正月（ソルラル）', '秋夕（チュソク）'] }[S.lang] || ['Seollal', 'Chuseok'], n = N[h];
  return `<p class="v3-holi">${esc({ ko: `${n}에는 쉬는 곳이 있으니 확인하세요`, en: `Some places close on ${n}. Please check first.`, zh: `${n}当天部分场所休息，请先确认`, ja: `${n}は休みの所があります。事前にご確認ください` }[S.lang] || `Some places close on ${n}. Please check first.`)}</p>`; }

/* 12-24 지역 화면의 '떠몽이 맞춤'이 여기로: 추천 코스를 먼저 보고, 취향에 안 맞으면 떠몽이가 다시 짠다 */
/* 12-25 K61 (대표 '진행해'): '떠몽이가 다시 짜기'와 '자동으로 다시 나누기'를 '일정 다시 짜기' 하나로. 누르면 둘 중에 고른다. 떠몽이를 쓸 수 없는 때(외국어·여러 지역·정한 일정·같이 고치는 중)는 바로 날짜 나누기 */
const RE_T = { ko: '일정 다시 짜기', en: 'Rebuild the plan', zh: '重新安排行程', ja: '日程を作り直す' };
const v3AiOk = P => { const r = P.days[0] && P.days[0].r; return S.lang !== 'ko' || P.fixed || S.co || !r || P.days.some(d => d.r !== r) ? '' : r; };
function v3AskAgain(P) { const ai = v3AiOk(P);
  return `<button type="button" class="v3-re" data-act="${ai ? 'reSheet' : 'replanAsk'}">${ai ? '<img src="/klink/img/ttmong.webp?v=4" alt="" width="40" height="40" loading="lazy">' : ICONS.magic}<span><b>${esc(RE_T[S.lang] || RE_T.en)}</b></span>${ICONS.right}</button>`; }
ACT.reSheet = () => { const r = S.plan && v3AiOk(S.plan); if (!r) { ACT.replanAsk(); return; }
  openModal(`<h2 class="co-h">${RE_T.ko}</h2><div class="k-ss"><button type="button" data-k="ai"><img src="/klink/img/ttmong.webp?v=4" alt="" width="36" height="36"><span>떠몽이에게 맡기기<small>취향을 고르면 새 코스로 짜요</small></span></button><button type="button" data-k="day">${ICONS.magic}<span>담은 곳은 그대로, 날짜만 나누기<small>직접 바꾼 순서는 처음대로 돌아가요</small></span></button></div><button type="button" class="btn block ghost" data-close>${esc(T.close)}</button>`, m => {
    $$('.k-ss button', m).forEach(x => x.onclick = () => { const k = x.dataset.k; track('klink_replan', { how: k }); closeModal(); if (k === 'ai') { setTimeout(() => ACT.aiCourseAsk(r), 0); return; } const back = undoSnap(); ACT.genPlan(); undoBar('날짜를 다시 나눴어요', back); }); }); };

/* 새 코스는 늘 새 여행으로 (12-19 확정한 여행 → 12-22 임시저장 여행도): 전에는 담아 둔 여행과 한 일정으로 섞였음. 지금 여행은 마이 여행에 남는다 */
if (!TRIP_KEYS.includes('course')) TRIP_KEYS.push('course');
/* 12-24 K24: 여행이 꽉 찼을 때 그 자리에서 지울 여행을 고른다. 지우면 하려던 담기를 이어서 한다 */
let V3_AGAIN = null;
function v3Full() {
  const again = V3_AGAIN, k = { ko: [MEMBER ? '여행이 10개 찼어요' : '여행이 5개 찼어요', '지울 여행을 하나 고르면 이어서 담아요', '지우기', '정말 지우기', '로그인하면 10개까지 보관해요', '로그인'], en: ['Your trips are full', 'Pick one to delete and we will continue', 'Delete', 'Really delete', 'Sign in to keep up to 10', 'Sign in'], zh: ['行程已满', '选择一个删除后继续', '删除', '确认删除', '登录后可保存 10 个', '登录'], ja: ['旅行がいっぱいです', '1つ選んで削除すると続けます', '削除', '本当に削除', 'ログインすると10件まで保存', 'ログイン'] }[S.lang] || ['Your trips are full', 'Pick one to delete and we will continue', 'Delete', 'Really delete', 'Sign in to keep up to 10', 'Sign in'];
  const L = tripList().filter(t => t.id !== tripId() && ((t.saved || []).length || t.plan));
  openModal(`<h3>${esc(k[0])}</h3><p class="lead">${esc(k[1])}</p><div class="v3-full">${L.map(t => { const x = tripLabel(t); return `<div class="r"><span class="tx"><b>${esc(x.name)}${t.plan ? ' ' + esc(nn(t.plan.days.length, t.trip)) : ''}</b><small>${noDate(t.trip) ? esc(ND_T()[1]) : esc(x.date)}</small></span><button type="button" class="btn sm ghost" data-kill="${esc(t.id)}">${esc(k[2])}</button></div>`; }).join('')}</div>${MEMBER ? '' : `<p class="v3-fulln">${esc(k[4])} · <a href="/story/?login=1" data-guest-login>${esc(k[5])}</a></p>`}`, m => {
    $$('[data-kill]', m).forEach(b => b.onclick = () => { if (!b.classList.contains('ask')) { $$('[data-kill]', m).forEach(x => { x.classList.remove('ask'); x.textContent = k[2]; }); b.classList.add('ask'); b.textContent = k[3]; return; }
      S.trips = tripList().filter(t => t.id !== b.dataset.kill); persist(); closeModal(); if (again) again(); else renderAll(); }); });
  track('klink_trip_full');
}
function v3Fresh(old) {
  if (!S.saved.length && !S.plan) return 1;
  const full = () => { v3Full(); return 0; };
  if (!MEMBER && tripList().filter(t => t.id !== tripId()).length >= 4) return full();
  const now = JSON.parse(JSON.stringify(S.trip)); if (old) S.trip = old;
  if (!tripStash()) { S.trip = now; return full(); }
  const base = DEFAULT(); TRIP_KEYS.forEach(k => { S[k] = base[k] !== undefined ? base[k] : (k === 'orderManual' ? false : undefined); });
  S.trip = now; lateOff(S.trip); S.course = null; S.check = undefined; S.tripId = null; tripId(); S.ui.day = 0; S.ui.sel = null; return 2; }
const v3Kept = r => { if (r === 2 && S.lang === 'ko') setTimeout(() => toast('새 여행으로 담았어요 · 전에 짜던 여행은 마이 여행에 있어요'), 0); };
{ const _aq = ACT.aiAsk; ACT.aiAsk = function () { window.__v3trip0 = JSON.parse(JSON.stringify(S.trip)); return _aq.apply(this, arguments); };
  const _t = ACT.v3Take; ACT.v3Take = function () { if (!S.aiRes) return; const t0 = window.__v3trip0; V3_AGAIN = () => { window.__v3trip0 = t0; ACT.v3Take(); }; const r = v3Fresh(t0); V3_AGAIN = null; window.__v3trip0 = null; if (!r) return; const o = _t.apply(this, arguments); v3Kept(r); return o; };
  const _tt = v3TakeTheme; v3TakeTheme = function (x) {
    if (!x || !x.days || !x.days.length) return false;
    if (S.plan && S.course && S.course.story === x.id) { S.ui.planSeg = 'route'; go('plan'); return true; }
    const had = tripList().find(t => t.id !== tripId() && t.course && t.course.story === x.id); if (had) { ACT.tripOpen(had.id); return true; }
    V3_AGAIN = () => v3TakeTheme(x); const r = v3Fresh(); V3_AGAIN = null; if (!r) return true;
    const o = _tt.apply(this, arguments); if (S.course) { S.course.story = x.id; persist(); } v3Kept(r); return o; }; }

/* 2026-12-23 S9: 지역 화면 '추천 코스 담기'·'추천 코스로 시작'도 테마·떠몽이 코스처럼 늘 새 여행으로. 같은 코스를 이미 담았으면 그 여행을 연다 */
{ const _lc = loadCourse; loadCourse = function (v) {
  if (S.plan && S.course && S.course.key === v) { S.ui.planSeg = 'route'; go('plan'); return; }
  const had = tripList().find(t => t.id !== tripId() && t.course && t.course.key === v); if (had) { ACT.tripOpen(had.id); return; }
  const [cr, ck] = String(v).split(':');   // 없는 코스면 빈 여행을 만들지 않는다
  if (!((aroundRegion(cr) || {}).courses || []).filter(c => c.days.some(d => d.ids.some(id => PBY[id])))[+ck]) return;
  V3_AGAIN = () => loadCourse(v); const r = v3Fresh(); V3_AGAIN = null; if (!r) return;
  const o = _lc.apply(this, arguments); if (S.course) { S.course.key = v; persist(); } v3Kept(r); return o; }; }

/* 여행 지우기 (12-22): 두 번 눌러야 지워진다. 로그인 없이는 5개까지라 정리할 길이 필요 */
ACT.v3Del = id => {
  if (S.ui.delAsk !== id) { S.ui.delAsk = id; renderPanel(); clearTimeout(ACT.v3Del.t); ACT.v3Del.t = setTimeout(() => { if (S.ui.delAsk === id) { S.ui.delAsk = null; if (S.ui.tab === 'mine') renderPanel(); } }, 4000); return; }
  S.ui.delAsk = null; S.trips = tripList().filter(t => t.id !== id);
  if (id === tripId()) { const base = DEFAULT(); TRIP_KEYS.forEach(k => { S[k] = base[k] !== undefined ? base[k] : (k === 'orderManual' ? false : undefined); }); S.course = null; S.check = undefined; S.tripId = null; tripId(); S.ui.day = 0; S.ui.sel = null; }
  persist(); renderAll(); toast('여행을 지웠어요'); };

/* 2026-12-24 해외를 보다가 국내 곳만 담으면(또는 반대) 여행 종류를 담은 곳에 맞춘다. 전에는 국내 일정이 '인천공항 도착 · 입국 심사'로 짜였다. 섞어 담은 여행과 방한 여행(visit)은 그대로 */
{ const _gk = generatePlan;
  generatePlan = function () {
    const n = S.saved.length, o = S.saved.filter(id => PBY[id] && isOv(PBY[id].r)).length, k = !n ? '' : !o ? 'kr' : o === n ? 'ov' : '';
    if (k && S.lang === 'ko' && S.trip.kind && S.trip.kind !== 'visit' && S.trip.kind !== k) { S.trip.kind = k; setKindTimes(S.trip, k); }
    return _gk.apply(this, arguments); }; }

/* 12-25 K64: 링크·이미지·글자 복사를 '공유하기' 한곳에 */
const SS_T = { ko: ['공유하기', '링크 보내기', '이미지로 저장', '글자로 복사'], en: ['Share', 'Send a link', 'Save as image', 'Copy as text'], zh: ['分享', '发送链接', '保存为图片', '复制文字'], ja: ['共有', 'リンクを送る', '画像で保存', '文字でコピー'] };
ACT.shareSheet = () => { const t = SS_T[S.lang] || SS_T.en, b = (k, ic, l) => `<button type="button" data-k="${k}">${ic}<span>${esc(l)}</span></button>`;
  openModal(`<h2 class="co-h">${esc(t[0])}</h2><div class="k-ss">${b('link', ICONS.chat || ICONS.copy, t[1])}${b('img', ICONS.cal || '', t[2])}${b('txt', ICONS.copy, t[3])}</div><button type="button" class="btn block ghost" data-close>${esc(T.close)}</button>`, m => {
    $$('.k-ss button', m).forEach(x => x.onclick = () => { const k = x.dataset.k; track('klink_share_sheet', { how: k }); if (k === 'link') { ACT.shareTrip(null, x); return; } closeModal(); if (k === 'img') ACT.planImage(); else ACT.copyTxt(); }); }); };
