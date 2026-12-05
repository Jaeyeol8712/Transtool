'use strict';
/* ---------- 쓰기 편하게 (2026-12-05 대표 승인 1~5번) ----------
   ③ 빈 화면에서 '추천 코스로 바로 시작'  ④ 지도에서 3곳 이상 저장하면 'n곳으로 일정 만들기' 고정 버튼
   ⑤ 지역 지도·안내를 받는 동안 '불러오는 중…' 표시  (① 기기 자동 저장·② 기본 날짜는 core.js) */
const UX_T = {
  ko: { quick: '추천 코스로 바로 시작', quickSub: '인기 여행지의 코스를 한 번에 담아요', loading: '불러오는 중…', resumed: n => `저장해 둔 ${n}곳을 이어서 보여 드려요`, make: n => `${n}곳으로 일정 만들기`, view: '내 일정 보기' },
  en: { quick: 'Start with a ready-made route', quickSub: 'Load a popular route in one tap', loading: 'Loading…', resumed: n => `Picking up where you left off (${n} places)`, make: n => `Plan my trip with ${n} places`, view: 'See my plan' },
  zh: { quick: '用推荐路线快速开始', quickSub: '一键载入热门目的地路线', loading: '加载中…', resumed: n => `已恢复您保存的 ${n} 个地点`, make: n => `用 ${n} 个地点生成行程`, view: '查看我的行程' },
  ja: { quick: 'おすすめコースですぐ始める', quickSub: '人気の旅行先のコースをまとめて入れます', loading: '読み込み中…', resumed: n => `保存した${n}か所を続きから表示します`, make: n => `${n}か所で日程を作る`, view: '日程を見る' }
};
const KL_UX = () => UX_T[S.lang] || UX_T.en;
const QUICK = { kr: ['seoul', 'busan', 'jeju', 'gyeongju'], ov: ['tokyo', 'osaka', 'fukuoka', 'danang'], visit: ['seoul', 'busan', 'jeju', 'gyeongju'] };

function quickStart() {
  const t = KL_UX(), rs = (QUICK[tripKind()] || QUICK.kr).filter(r => REGIONS[r]);
  if (!rs.length) return '';
  return `<div class="k-quick"><b>${esc(t.quick)}</b><small>${esc(t.quickSub)}</small><div class="k-quick-rs">${rs.map(r => `<button class="btn ghost sm" data-act="quickCourse" data-v="${r}">${esc(rn(r))}</button>`).join('')}</div></div>`;
}
ACT.quickCourse = r => {
  const cs = ((aroundRegion(r) || {}).courses || []).filter(c => c.days.some(d => d.ids.some(id => PBY[id])));
  track('klink_quick', { region: r });
  if (cs.length) loadCourse(`${r}:0`); else { go('map'); openRegion(r); }
};

/* ③ 빈 화면에 덧붙이기 */
{
  const _ps = panelSaved, _pp = panelPlan;
  panelSaved = function () { const h = _ps.apply(this, arguments); return S.saved.length ? h : h + quickStart(); };
  panelPlan = function () { const h = _pp.apply(this, arguments); return S.saved.length ? h : h + quickStart(); };
}
/* ④ 지도 탭 고정 버튼 */
{
  const _pm = panelMap;
  panelMap = function () {
    const h = _pm.apply(this, arguments), n = S.saved.length;
    if (n < 3 || S.ui.sel) return h;
    const fresh = S.plan && S.plan.sig === planSig(), t = KL_UX();
    return h + `<div class="stickycta k-mapcta"><button class="btn block" data-act="${fresh ? 'toPlanTab' : 'genPlan'}">${ICONS.magic}${esc(fresh ? t.view : t.make(n))}</button></div>`;
  };
}
/* ⑤ 불러오는 중 표시 (150ms 넘게 걸릴 때만) */
{
  let pending = 0, tm = null;
  const el = () => { let e = document.getElementById('k-load'); if (!e) { e = document.createElement('div'); e.id = 'k-load'; e.className = 'k-load'; e.setAttribute('role', 'status'); document.body.appendChild(e); } return e; };
  const on = () => { pending++; if (pending === 1) tm = setTimeout(() => { const e = el(); e.textContent = KL_UX().loading; e.classList.add('on'); }, 150); };
  const off = () => { pending = Math.max(0, pending - 1); if (!pending) { clearTimeout(tm); const e = document.getElementById('k-load'); if (e) e.classList.remove('on'); } };
  const track_ = fn => function () { const pr = fn.apply(this, arguments); if (pr && pr.then) { on(); pr.then(off, off); } return pr; };
  loadSpots = track_(loadSpots);
  loadGeo = track_(loadGeo);
}
