'use strict';
/* =========================================================
   K링크 리디자인 v2 (2026-12-07 대표 확정안 '최종안' Z1~Z10)
   - 아래 탭 4개: 홈 · 지도 · 일정 · 내 여행 (저장한 곳·준비물은 '내 여행' 안으로)
   - 홈: 큰 제목·검색, 이어서 보기(티켓), 추천 코스, 지역 고르기(국내/해외)
   - 시작 화면(스플래시): 하루 첫 실행에만, 공유 링크·움직임 줄이기면 생략, 누르면 바로 넘김
   - 기존 첫 안내(언어·여행 종류 창)는 쓰지 않는다
   ========================================================= */
const V2T = {
  ko: { home: '홈', map: '지도', plan: '일정', mine: '내 여행', brand: 'K링크', h1: '어디로 떠날까요?', lede: '가고 싶은 곳만 고르면 날짜별 일정을 이어 드려요.',
    ph: '도시나 장소 이름', cont: '이어서 보기 · 여행 계획', left: '출발까지', leftN: n => n > 0 ? `${n}일` : '오늘', during: n => `여행 ${n}일째`, nDays: n => `${n}일`, nPlaces: n => `${n}곳`,
    sec: '지역 고르기', kr: '국내', ov: '해외', all: '전체 보기', allCc: (c, n) => `${c} ${n}개 도시 전체 보기`, unit: '곳', courses: '추천 코스', coursesSub: '여행 가이드 코스를 그대로 일정에 담아요',
    load: '이 코스 담기', note: '', plans: '여행 계획', cur: '작성 중인 여행', noTrip: '아직 고른 곳이 없어요', noTripSub: '지도에서 가고 싶은 곳을 저장하면 여기에 여행 계획이 생겨요.',
    others: n => `여행 목록 ${n}개`, openPlan: '일정 보기', openMap: '지도에서 고르기', seg: ['저장한 곳', '준비물'], tag: '가고 싶은 곳을 일정으로 잇다', site: '어라운드툴', skip: '시작 화면 건너뛰기',
    lang: '언어', date: '여행 날짜', saved: '저장', planned: '일정 있음', prep: (a, b) => `준비물 ${a}/${b}` },
  en: { home: 'Home', map: 'Map', plan: 'Plan', mine: 'My trips', brand: 'K-Link', h1: 'Where to next?', lede: 'Pick the places you like. We line them up into a day-by-day plan.',
    ph: 'City or place name', cont: 'Continue · My trip plan', left: 'Leaving in', leftN: n => n > 0 ? `${n} day${n > 1 ? 's' : ''}` : 'Today', during: n => `Day ${n}`, nDays: n => `${n} day${n > 1 ? 's' : ''}`, nPlaces: n => `${n} place${n > 1 ? 's' : ''}`,
    sec: 'Pick a region', kr: 'Korea', ov: 'Abroad', all: 'See all', allCc: (c, n) => `All ${n} cities in ${c}`, unit: '', courses: 'Suggested routes', coursesSub: 'Add a ready-made route from our travel guides',
    load: 'Add this route', note: 'Place details are written in Korean and translated. Check opening hours before you go.', plans: 'Trip plans', cur: 'Trip in progress', noTrip: 'No places picked yet', noTripSub: 'Save places on the map and your trip plan appears here.',
    others: n => `${n} saved trip${n > 1 ? 's' : ''}`, openPlan: 'View plan', openMap: 'Pick on the map', seg: ['Saved places', 'Packing'], tag: 'Link the places you love into a trip', site: 'AroundTool', skip: 'Skip intro',
    lang: 'Language', date: 'Trip dates', saved: 'Saved', planned: 'Planned', prep: (a, b) => `Packing ${a}/${b}` },
  ja: { home: 'ホーム', map: '地図', plan: '日程', mine: 'マイ旅行', brand: 'Kリンク', h1: 'どこへ行きますか？', lede: '行きたい場所を選ぶだけで、日ごとの旅程につなげます。',
    ph: '都市・スポット名で検索', cont: '続きを見る · 旅行プラン', left: '出発まで', leftN: n => n > 0 ? `あと${n}日` : '今日', during: n => `旅行${n}日目`, nDays: n => `${n}日`, nPlaces: n => `${n}か所`,
    sec: 'エリアを選ぶ', kr: '韓国', ov: '海外', all: 'すべて見る', allCc: (c, n) => `${c}の${n}都市をすべて見る`, unit: 'か所', courses: 'おすすめコース', coursesSub: '旅行ガイドのコースをそのまま日程に入れられます',
    load: 'このコースを入れる', note: 'スポット情報は韓国語の記録を翻訳しています。営業時間はお出かけ前にご確認ください。', plans: '旅行プラン', cur: '作成中の旅行', noTrip: 'まだ選んだ場所がありません', noTripSub: '地図で行きたい場所を保存すると、ここに旅行プランができます。',
    others: n => `旅行リスト ${n}件`, openPlan: '日程を見る', openMap: '地図で選ぶ', seg: ['保存した場所', '持ち物'], tag: '行きたい場所を旅程につなぐ', site: 'AroundTool', skip: 'スキップ',
    lang: '言語', date: '旅行日', saved: '保存', planned: '日程あり', prep: (a, b) => `持ち物 ${a}/${b}` },
  zh: { home: '首页', map: '地图', plan: '行程', mine: '我的旅行', brand: 'K-Link', h1: '想去哪里？', lede: '选好想去的地方，我们按天为你串成行程。',
    ph: '搜索城市或地点', cont: '继续查看 · 我的行程', left: '距出发', leftN: n => n > 0 ? `${n}天` : '今天', during: n => `旅行第${n}天`, nDays: n => `${n}天`, nPlaces: n => `${n}个地点`,
    sec: '选择地区', kr: '韩国', ov: '海外', all: '查看全部', allCc: (c, n) => `查看${c}全部${n}个城市`, unit: '个', courses: '推荐路线', coursesSub: '把旅行指南里的路线直接加入行程',
    load: '加入这条路线', note: '地点信息依据韩语记录翻译，出发前请确认营业时间。', plans: '旅行计划', cur: '正在规划的旅行', noTrip: '还没有选好地点', noTripSub: '在地图上收藏想去的地方，这里就会出现旅行计划。',
    others: n => `旅行列表 ${n}个`, openPlan: '查看行程', openMap: '在地图上选择', seg: ['收藏的地点', '行前清单'], tag: '把想去的地方串成行程', site: 'AroundTool', skip: '跳过',
    lang: '语言', date: '旅行日期', saved: '收藏', planned: '已排行程', prep: (a, b) => `清单 ${a}/${b}` }
};
const VT = () => V2T[S.lang] || V2T.en;
const V2_CODE = { ko: 'KO', en: 'EN', ja: 'JA', zh: '中文' };
const V2_COL = ['#2443E8', '#F08A24', '#12A37A', '#8B5CF6', '#D9466F', '#0E8F8E'];
const V2_PIN = '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M12 23s-7.2-7.2-7.2-12.6a7.2 7.2 0 0114.4 0C19.2 15.8 12 23 12 23z" fill="#fff"/><text x="12" y="13.6" text-anchor="middle" font-size="9.6" font-weight="900" fill="#2443E8" font-family="Pretendard,sans-serif">K</text></svg>';
const V2_IC = {
  home: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 11l8-7 8 7v9a1 1 0 01-1 1h-5v-6h-4v6H5a1 1 0 01-1-1z"/></svg>',
  map: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3z"/><path class="ln" d="M9 3v15M15 6v15"/></svg>',
  plan: '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="6" cy="5" r="2.5"/><circle cx="18" cy="19" r="2.5"/><path class="ln" d="M6 7.5V12a4 4 0 004 4h4a4 4 0 014 4"/></svg>',
  mine: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 7a2 2 0 012-2h14a2 2 0 012 2v3a2 2 0 000 4v3a2 2 0 01-2 2H5a2 2 0 01-2-2v-3a2 2 0 000-4z"/></svg>',
  search: '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>'
};
/* 탭 이름: 기존 I18N 에 홈·내 여행을 더한다 */
Object.keys(I18N).forEach(l => { const v = V2T[l] || V2T.en; Object.assign(I18N[l], { tab_home: v.home, tab_map: v.map, tab_plan: v.plan, tab_mine: v.mine }); });

/* 글꼴: 한국어·영어 Pretendard, 일본어 Pretendard JP, 중국어는 기기 기본 */
loadFonts = function () {
  if (S.lang === 'ja' && !document.getElementById('f-ja')) { const l = document.createElement('link'); l.id = 'f-ja'; l.rel = 'stylesheet'; l.href = 'https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/variable/pretendardvariable-jp-dynamic-subset.min.css'; document.head.appendChild(l); }
};

/* ---------- 홈 ---------- */
const v2Count = r => PLACES.filter(p => p.r === r).length;
function v2Ticket() {
  const t = VT();
  if (!S.saved.length) return '';
  const rs = tripOrder().filter(Boolean), ds = tripDates(), n = S.saved.filter(id => PBY[id]).length;
  const name = rs.slice(0, 2).map(rn).join(' · ') + (rs.length > 2 ? ` +${rs.length - 2}` : '');
  let a = t.left, b = '';
  const tt = typeof tripToday === 'function' ? tripToday() : null;
  if (tt && tt.during != null) { a = ''; b = t.during(tt.during + 1); }
  else { const left = Math.round((new Date(ds[0] + 'T00:00') - new Date(ymd(new Date()) + 'T00:00')) / 864e5); if (left >= 0) b = t.leftN(left); else { a = ''; b = ''; } }
  return `<button class="v2-ticket" data-act="v2go" data-v="${S.plan ? 'plan' : 'mine'}">
    <span class="tx"><small>${esc(t.cont)}</small><b>${esc(name)} · ${esc(t.nDays(ds.length))} · ${esc(t.nPlaces(n))}</b></span>
    ${b ? `<span class="cut" aria-hidden="true"></span><span class="dd"><small>${esc(a)}</small><b>${esc(b)}</b></span>` : ''}</button>`;
}
function v2Cell(r, i) {
  const t = VT(), n = v2Count(r);
  return `<button class="v2-cell" data-act="v2region" data-v="${r}"><i style="--c:${V2_COL[i % V2_COL.length]}"></i><b>${esc(rn(r))}</b><small>${n}${esc(t.unit ? t.unit : '')}</small></button>`;
}
function v2Regions() {
  const t = VT(), ov = S.ui.scope === 'ov';
  const tg = `<div class="v2-seg" role="group" aria-label="${esc(t.sec)}"><button data-act="v2scope" data-v="kr" aria-pressed="${!ov}" class="${!ov ? 'on' : ''}">${esc(t.kr)}</button><button data-act="v2scope" data-v="ov" aria-pressed="${ov}" class="${ov ? 'on' : ''}">${esc(t.ov)}</button></div>`;
  let body = '';
  if (!ov) {
    const rs = Object.keys(REGIONS).filter(r => !isOv(r));
    body = `<div class="v2-grid">${rs.slice(0, 9).map(v2Cell).join('')}<button class="v2-cell all" data-act="v2all" data-v="kr">${esc(t.all)}</button></div>`;
  } else {
    const ccs = (OVD.order || []).filter(cc => Object.keys(REGIONS).some(r => isOv(r) && REGIONS[r].cc === cc));
    const cur = ccs.includes(S.ui.v2cc) ? S.ui.v2cc : ccs[0];
    const cities = Object.keys(REGIONS).filter(r => isOv(r) && REGIONS[r].cc === cur);
    body = `<div class="v2-chips" role="group">${ccs.map(cc => { const k = Object.keys(REGIONS).filter(r => isOv(r) && REGIONS[r].cc === cc).length;
      return `<button data-act="v2cc" data-v="${cc}" aria-pressed="${cc === cur}" class="${cc === cur ? 'on' : ''}">${esc(countryName(cc))} <span>${k}</span></button>`; }).join('')}</div>
      <div class="v2-grid">${cities.slice(0, 8).map(v2Cell).join('')}</div>
      ${cities.length > 8 ? `<button class="v2-more" data-act="v2all" data-v="ov">${esc(t.allCc(countryName(cur), cities.length))}</button>` : ''}`;
  }
  return `<section class="v2-sec" aria-labelledby="v2-rh"><div class="v2-sh"><h2 id="v2-rh">${esc(t.sec)}</h2>${tg}</div>${body}${t.note ? `<p class="v2-note">${esc(t.note)}</p>` : ''}</section>`;
}
function v2Courses() {
  const t = VT(), out = [];
  const rs = Object.keys(REGIONS).filter(r => (S.ui.scope === 'ov') === isOv(r));
  for (const r of rs) {
    const cs = ((aroundRegion(r) || {}).courses || []).filter(c => c.days.some(d => d.ids.some(id => PBY[id])));
    cs.forEach((c, k) => out.push({ r, k, c }));
    if (out.length >= 8) break;
  }
  if (!out.length) return '';
  return `<section class="v2-sec" aria-labelledby="v2-ch"><div class="v2-sh"><h2 id="v2-ch">${esc(t.courses)}</h2></div><p class="v2-sub">${esc(t.coursesSub)}</p>
    <div class="v2-crs">${out.map(({ r, k, c }) => { const days = c.days.filter(d => d.ids.some(id => PBY[id]));
      return `<article class="v2-crs-c"><small>${esc(rn(r))}</small><b lang="ko">${esc(c.t.replace(/\s*—.*$/, ''))}</b>
        <ol class="v2-line">${days.slice(0, 4).map((d, i) => `<li style="--c:${V2_COL[i % V2_COL.length]}"><i></i><span>${esc(d.ids.filter(id => PBY[id]).slice(0, 2).map(pn).join(' · '))}</span></li>`).join('')}</ol>
        <button class="v2-btn sm" data-act="loadCourse" data-v="${r}:${k}">${esc(t.load)}</button></article>`; }).join('')}</div></section>`;
}
function panelHome() {
  const t = VT(), ds = tripDates();
  return `<div class="v2-home">
    <header class="v2-hd"><span class="v2-brand"><span class="mk">${V2_PIN}</span>${esc(t.brand)}</span><span class="sp"></span>
      <button class="v2-chip" data-act="v2lang" aria-label="${esc(t.lang)}">${V2_CODE[S.lang] || 'EN'}</button>
      <button class="v2-chip" data-act="v2date" aria-label="${esc(t.date)}">${esc(T.mdShort(toDate(ds[0])))} – ${esc(T.mdShort(toDate(ds[ds.length - 1])))}</button></header>
    <h1 class="v2-h1">${esc(t.h1)}</h1><p class="v2-lede">${esc(t.lede)}</p>
    <label class="v2-search">${V2_IC.search}<span class="vh">${esc(t.ph)}</span><input id="v2q" type="search" placeholder="${esc(t.ph)}" autocomplete="off" enterkeyhint="search"></label>
    ${v2Ticket()}${v2Regions()}${v2Courses()}<a class="v2-back" href="/">← ${esc(t.site)}</a></div>`;
}

/* ---------- 내 여행 ---------- */
function panelMine() {
  const t = VT(), seg = S.ui.mineSeg === 'prep' ? 1 : 0;
  const rs = tripOrder().filter(Boolean), ds = tripDates(), n = S.saved.filter(id => PBY[id]).length;
  let card;
  if (!n) card = `<div class="v2-plan empty"><b>${esc(t.noTrip)}</b><p>${esc(t.noTripSub)}</p><button class="v2-btn" data-act="v2go" data-v="map">${esc(t.openMap)}</button></div>`;
  else {
    const name = rs.slice(0, 3).map(rn).join(' · ');
    card = `<div class="v2-plan"><small>${esc(t.cur)}</small><b>${esc(name)}</b>
      <p>${esc(F.date(ds[0]))} – ${esc(F.date(ds[ds.length - 1]))} · ${esc(t.nDays(ds.length))} · ${esc(t.nPlaces(n))}${S.plan ? ' · ' + esc(t.planned) : ''}</p>
      ${v2Prep()}<div class="row"><button class="v2-btn" data-act="v2go" data-v="plan">${esc(t.openPlan)}</button><button class="v2-btn ghost" data-act="v2go" data-v="map">${esc(t.openMap)}</button></div></div>`;
  }
  const others = typeof tripCount === 'function' ? tripCount() - 1 : 0;
  const inner = seg ? panelPrep() : panelSaved();
  return `<div class="v2-mine"><h1 class="v2-h1 sm">${esc(t.mine)}</h1>
    <section class="v2-sec" aria-label="${esc(t.plans)}"><div class="v2-sh"><h2>${esc(t.plans)}</h2>${others > 0 ? `<button class="v2-link" data-act="trips">${esc(t.others(others + 1))}</button>` : ''}</div>${card}</section>
    <div class="v2-seg wide" role="tablist">${t.seg.map((s, i) => `<button role="tab" aria-selected="${i === seg}" class="${i === seg ? 'on' : ''}" data-act="v2seg" data-v="${i ? 'prep' : 'saved'}">${esc(s)}${i === 0 && S.saved.length ? ` <span>${S.saved.length}</span>` : ''}</button>`).join('')}</div>
    <div class="v2-mine-in">${inner}</div>
    <div class="v2-reset"><button class="v2-link danger" data-act="v2reset">${esc((RESET_T[S.lang] || RESET_T.en).btn)}</button><small>${esc((RESET_T[S.lang] || RESET_T.en).sub)}</small></div></div>`;
}
/* 2026-12-12 대표: 여행 기록 모두 지우기 — 이 기기에 저장된 K링크 기록(저장한 곳·일정·여행 목록·준비물)을 지워 처음 상태로 */
const RESET_T = {
  ko: { btn: '여행 기록 모두 지우기', sub: '저장한 곳·일정·여행 목록·준비물 체크를 이 기기에서 지우고 처음 상태로 돌아가요.', q: '이 기기의 K링크 여행 기록을 모두 지울까요?\n저장한 곳, 일정, 여행 목록, 준비물 체크가 사라지고 되돌릴 수 없어요.', done: '기록을 지웠어요' },
  en: { btn: 'Clear all trip data', sub: 'Removes saved places, plans, trip list and packing checks from this device.', q: 'Clear all K-Link trip data on this device?\nSaved places, plans, trip list and packing checks will be removed. This can’t be undone.', done: 'Trip data cleared' },
  ja: { btn: '旅行の記録をすべて消す', sub: '保存した場所・日程・旅行リスト・持ち物チェックをこの端末から消して最初の状態に戻します。', q: 'この端末のKリンクの旅行記録をすべて消しますか?\n保存した場所、日程、旅行リスト、持ち物チェックが消え、元に戻せません。', done: '記録を消しました' },
  zh: { btn: '清除全部旅行记录', sub: '从此设备删除已保存的地点、行程、旅行列表和行李清单，回到初始状态。', q: '要清除此设备上的全部K-Link旅行记录吗?\n已保存的地点、行程、旅行列表和行李清单将被删除，且无法恢复。', done: '记录已清除' }
};
ACT.v2reset = () => {
  const t = RESET_T[S.lang] || RESET_T.en;
  if (!confirm(t.q)) return;
  track('klink_reset', {});
  clearTimeout(saveT); saveT = null;
  try { localStorage.removeItem(KEY3); sessionStorage.removeItem(KEY3); localStorage.removeItem(KEY); localStorage.removeItem('klink-splash'); sessionStorage.setItem('klink-reset', '1'); } catch (e) {}
  if (MEMBER) { LEAVING_OK = true; kToken().then(t => t && fetch(K_API + '/klink/state', { method: 'DELETE', keepalive: true, headers: { Authorization: 'Bearer ' + t } })).catch(() => {}).then(() => location.replace(location.pathname)); return; }   // 2026-12-14 계정 기록도 지움
  LEAVING_OK = true;
  location.replace(location.pathname);
};

/* ---------- 동작 ---------- */
Object.assign(ACT, {
  v2go: v => go(v),
  v2region: v => { go('map'); openRegion(v); },
  v2all: v => { go('map'); openKorea(v); },
  v2scope: v => { S.ui.scope = v; if (S.trip.kind !== 'visit') { S.trip.kind = v; setKindTimes(S.trip, v); } persist(); renderPanel(); renderChrome(); if (isDesk()) renderStage(); },
  v2cc: v => { S.ui.v2cc = v; persist(); renderPanel(); },
  v2seg: v => { S.ui.mineSeg = v; persist(); renderPanel(); },
  v2date: () => openTrip(),
  v2lang: (v, el) => openMenu(el, LANGS.map(([k, n]) => ({ icon: k === S.lang ? 'check' : 'globe', label: n, fn: () => { if (k !== S.lang) { setLang(k); renderAll(true); } } })))
});
/* 홈 검색: 입력하면 지도 탭의 검색으로 넘긴다 */
const _bindPanelV2 = bindPanel;
bindPanel = function () {
  _bindPanelV2.apply(this, arguments);
  const q = document.getElementById('v2q');
  if (q) {
    const pass = () => { const v = q.value; go('map'); if (S.ui.lvl !== 'korea') openKorea(); setTimeout(() => { const m = document.getElementById('q'); if (m) { m.value = v; S.ui.q = v; showSearch(v); m.focus(); } }, 80); };
    q.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); pass(); } });
    q.addEventListener('input', () => { if (q.value.trim().length >= 1) { clearTimeout(q._t); q._t = setTimeout(pass, 450); } });
  }
};
/* 옛 탭 이름(저장·준비)은 '내 여행' 안으로 */
{
  const _goV2 = go;
  go = function (tab) {
    if (tab === 'saved' || tab === 'prep') { S.ui.mineSeg = tab; tab = 'mine'; }
    return _goV2.call(this, tab);
  };
}
if (S.ui.tab === 'saved' || S.ui.tab === 'prep') { S.ui.mineSeg = S.ui.tab; S.ui.tab = 'mine'; }

/* ---------- 시작 화면 ---------- */
function v2Splash() {
  if (/[?&]trip=/.test(location.search) || location.hash.length > 1) return;
  if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const day = ymd(new Date());
  try { if (localStorage.getItem('klink-splash') === day) return; localStorage.setItem('klink-splash', day); } catch (e) { return; }
  const t = VT(), el = document.createElement('button');
  el.className = 'v2-splash'; el.type = 'button'; el.setAttribute('aria-label', t.skip);
  el.innerHTML = `<span class="all"><span class="box"><span class="ring"></span><svg class="pin" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 23s-7.2-7.2-7.2-12.6a7.2 7.2 0 0114.4 0C19.2 15.8 12 23 12 23z" fill="#2443E8"/><text class="k" x="12" y="13.6" text-anchor="middle" font-family="Pretendard,sans-serif" font-size="9.6" font-weight="900" fill="#fff">K</text></svg></span>
    <span class="word">${esc(t.brand)}</span><span class="tag">${esc(t.tag)}</span></span><span class="site">${esc(t.site)}</span>`;
  const done = () => { if (!el.isConnected) return; el.classList.add('out'); setTimeout(() => el.remove(), 300); };
  el.onclick = done; document.body.appendChild(el);
  // 2026-12-13 대표: 등장(약 1.85초) → 0.5초 멈춤 → 문구가 '국내·해외 여행지·명소 수'로 바뀜(데이터에서 바로 셈 → 장소가 늘면 자동 반영) → 읽을 시간 뒤 사라짐
  // 2026-12-14: 해외 장소는 따로 받으므로(places-ov.json) 받은 뒤에 센다 — 먼저 세면 '해외 총 0곳'으로 보였음
  const tg = el.querySelector('.tag');
  if (tg) {
    setTimeout(() => { if (!el.isConnected) return;
      const show = () => { if (!el.isConnected) return; const st = v2SplashStats(); if (!st) { done(); return; }
        tg.classList.add('swap'); setTimeout(() => { tg.innerHTML = st; tg.classList.remove('swap'); tg.classList.add('stats'); }, 180); setTimeout(done, 1950); };
      if (typeof OV_READY !== 'undefined' && !OV_READY) { let fired = false; const go = () => { if (!fired) { fired = true; show(); } }; ovLoad(go); setTimeout(() => { if (!fired) { fired = true; done(); } }, 2500); }
      else show();
    }, 2350);
  } else setTimeout(done, 2350);
  track('klink_splash');
}
function v2SplashStats() {
  try {
    const n = { kr: [0, 0], ov: [0, 0] };
    Object.keys(REGIONS).forEach(r => { n[isOv(r) ? 'ov' : 'kr'][0]++; });
    PLACES.forEach(p => { if (REGIONS[p.r]) n[isOv(p.r) ? 'ov' : 'kr'][1]++; });
    const f = x => x.toLocaleString();
    const L = {
      ko: (a, b) => [`국내 <b>${f(a[0])}</b>곳 여행지 추천, 총 <b>${f(a[1])}</b>곳 명소 추천`, `해외 <b>${f(b[0])}</b>곳 여행지 추천, 총 <b>${f(b[1])}</b>곳 명소 추천`],
      en: (a, b) => [`Korea: <b>${f(a[0])}</b> destinations, <b>${f(a[1])}</b> spots`, `Abroad: <b>${f(b[0])}</b> destinations, <b>${f(b[1])}</b> spots`],
      ja: (a, b) => [`国内 <b>${f(a[0])}</b>か所の旅行先、計 <b>${f(a[1])}</b>か所の名所`, `海外 <b>${f(b[0])}</b>か所の旅行先、計 <b>${f(b[1])}</b>か所の名所`],
      zh: (a, b) => [`国内 <b>${f(a[0])}</b> 个目的地，共 <b>${f(a[1])}</b> 个景点`, `海外 <b>${f(b[0])}</b> 个目的地，共 <b>${f(b[1])}</b> 个景点`]
    };
    return (L[S.lang] || L.en)(n.kr, n.ov).map(x => `<span>${x}</span>`).join('');
  } catch (e) { return ''; }
}
/* 처음 쓰는 사람: 언어로 여행 종류를 정하고 바로 홈 */
function v2First() {
  if (S.seenIntro) return;
  S.seenIntro = true;
  const k = S.lang === 'ko' ? (S.ui.scope === 'ov' ? 'ov' : 'kr') : 'visit';
  S.trip.kind = k; setKindTimes(S.trip, k);
  if (!S.ui.tab || S.ui.tab === 'map' && S.ui.lvl === 'korea') S.ui.tab = 'home';
  persist();
}
/* 언어 버튼 표기: KO / EN / JA / 中文 (대표 지시 2026-12-05) */
try { LANGS.forEach(x => { if (V2_CODE[x[0]]) x[2] = V2_CODE[x[0]]; }); } catch (e) {}

/* 4. 내 여행 카드: 준비물 진행 막대 */
function v2Prep() {
  try { const it = chkItems(), d = chkState().done, n = it.filter(x => d[x.k]).length, t = VT();
    return `<button class="v2-prep" data-act="v2seg" data-v="prep"><span>${esc(t.prep(n, it.length))}</span><i><b style="width:${it.length ? Math.round(n / it.length * 100) : 0}%"></b></i></button>`; } catch (e) { return ''; }
}
/* 5. 위쪽 막대 통일: 휴대폰에서는 예전 막대를 숨기고, 일정·내 여행 위에 홈과 같은 작은 머리말을 둔다 */
function v2Head() {
  const t = VT(), ds = tripDates();
  return `<header class="v2-hd v2-hd-sm"><a class="v2-brand" href="/" aria-label="어라운드툴 홈으로"><span class="mk">${V2_PIN}</span>${esc(t.brand)}</a><span class="sp"></span>
    <button class="v2-chip" data-act="v2lang" aria-label="${esc(t.lang)}">${V2_CODE[S.lang] || 'EN'}</button>
    <button class="v2-chip" data-act="v2date" aria-label="${esc(t.date)}">${esc(T.mdShort(toDate(ds[0])))} – ${esc(T.mdShort(toDate(ds[ds.length - 1])))}</button></header>`;
}
{
  const _pp = panelPlan, _pm = panelMine;
  panelPlan = function () { return `<div class="v2-top">${v2Head()}</div>` + _pp.apply(this, arguments); };
  panelMine = function () { return _pm.apply(this, arguments).replace('<div class="v2-mine">', `<div class="v2-mine">${v2Head()}`); };
}
/* 3. 일정: 여행 중 오늘 일정에서 지난 곳은 회색 */
{
  const _rp = renderPanel;
  renderPanel = function () { const r = _rp.apply(this, arguments);
    try { if (S.ui.tab === 'plan' && typeof nextStop === 'function') { const ns = nextStop();
      if (ns && ns.day === S.ui.day) { const ents = [...document.querySelectorAll('#pin .tl .ent')]; const nid = ns.o && ns.o.e && ns.o.e.id;
        const at = nid ? ents.findIndex(e => e.querySelector(`[data-v="${nid}"]`)) : ents.length;
        ents.forEach((e, i) => { if (i < at && !e.classList.contains('first')) e.classList.add('v2-past'); });
        if (at >= 0 && ents[at]) ents[at].classList.add('v2-now'); } } } catch (e) {}
    return r; };
}

/* 지운 직후 한 번 알림 */
setTimeout(() => { try { if (sessionStorage.getItem('klink-reset')) { sessionStorage.removeItem('klink-reset'); toast((RESET_T[S.lang] || RESET_T.en).done); } } catch (e) {} }, 2600);
