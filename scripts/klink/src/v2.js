'use strict';
/* =========================================================
   K링크 리디자인 v2 (2026-12-07 대표 확정안 '최종안' Z1~Z10)
   - 아래 탭 4개: 홈 · 지도 · 일정 · 내 여행 (담은 곳·준비물은 '내 여행' 안으로)
   - 홈: 큰 제목·검색, 이어서 보기(티켓), 추천 코스, 지역 고르기(국내/해외)
   - 시작 화면(스플래시): 하루 첫 실행에만, 공유 링크·움직임 줄이기면 생략, 누르면 바로 넘김
   - 기존 첫 안내(언어·여행 종류 창)는 쓰지 않는다
   ========================================================= */
const V2T = {
  ko: { home: '홈', map: '지도', plan: '일정', mine: '내 여행', brand: 'K링크', h1: '어디로 떠날까요?', lede: '가고 싶은 곳만 고르면 날짜별 일정을 이어 드려요.',
    ph: '도시나 장소 이름', cont: '이어서 보기 · 여행 계획', left: '출발까지', leftN: n => n > 0 ? `${n}일` : '오늘', during: n => `여행 ${n}일째`, nDays: n => `${n}일`, nPlaces: n => `${n}곳`,
    sec: '지역 고르기', kr: '국내', ov: '해외', all: '전체 보기', allCc: (c, n) => `${c} ${n}개 도시 전체 보기`, unit: '곳', courses: '추천 코스', coursesSub: '여행 가이드 코스를 그대로 일정에 담아요',
    load: '이 코스 담기', note: '', plans: '여행 계획', cur: '작성 중인 여행', noTrip: '아직 고른 곳이 없어요', noTripSub: '지도에서 가고 싶은 곳을 담으면 여기에 여행 계획이 생겨요.',
    others: n => `여행 목록 ${n}개`, openPlan: '일정 보기', openMap: '지도에서 고르기', seg: ['담은 곳', '준비물'], tag: '가고 싶은 곳을 일정으로 잇다', site: '어라운드툴', skip: '시작 화면 건너뛰기',
    lang: '언어', date: '여행 날짜', saved: '담은 곳', planned: '일정 있음', prep: (a, b) => `준비물 ${a}/${b}` },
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
const V2_COL = ['#2443E8', '#F08A24', '#12A37A', '#0D1B3E', '#D9466F', '#0E8F8E'];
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
      return `<article class="v2-crs-c"><small>${esc(rn(r))}</small>${S.lang !== 'ko' && /^(\d박 ?\d일|당일|하루)/.test(c.t) ? `<b>${esc(F.nights(crsDays(c).length))}</b>` : `<b lang="ko">${esc(c.t.replace(/\s*—.*$/, ''))}</b>`}
        <ol class="v2-line">${days.slice(0, 4).map((d, i) => `<li style="--c:${V2_COL[i % V2_COL.length]}"><i></i><span>${esc(d.ids.filter(id => PBY[id]).slice(0, 2).map(pn).join(' · '))}</span></li>`).join('')}</ol>
        <button class="v2-btn sm" data-act="loadCourse" data-v="${r}:${k}">${esc(t.load)}</button></article>`; }).join('')}</div></section>`;
}
function panelHome() {
  const t = VT(), ds = tripDates();
  return `<div class="v2-home">
    <header class="v2-hd"><a class="v2-brand" href="/" aria-label="어라운드툴 홈으로"><img class="v2-logo" src="/assets/brand/aroundtool-logo.webp" alt="어라운드툴" width="83" height="26"></a><span class="v3-crumb" aria-hidden="true">›</span><b class="v3-kl">K링크</b><span class="sp"></span>
      <button class="v2-chip" data-act="v2lang" aria-label="${esc(t.lang)}">${V2_CODE[S.lang] || 'EN'}</button>
      ${mbtiChip()}<button class="v2-chip" data-act="v2date" aria-label="${esc(t.date)}">${noDate(S.trip) ? esc(ND_T()[0]) : `${esc(T.mdShort(toDate(ds[0])))} – ${esc(T.mdShort(toDate(ds[ds.length - 1])))}`}</button></header>
    <h1 class="v2-h1">${esc(t.h1)}</h1><p class="v2-lede">${esc(t.lede)}</p>
    ${aiHomeCard()}
    <label class="v2-search">${V2_IC.search}<span class="vh">${esc(t.ph)}</span><input id="v2q" type="search" placeholder="${esc(t.ph)}" autocomplete="off" enterkeyhint="search"></label>
    ${v2Ticket()}${v2Regions()}${v2Courses()}<a class="v2-back" href="/">← ${esc(t.site)}</a></div>`;
}

/* ---------- 내 여행 ---------- */
/* 2026-12-14 대표 확인 샘플: 여행 카드 하나(담은 곳 → 일정 → 준비물), '이어서 하기' 버튼 하나, 회원/비회원 차이(맨 위 계정 줄·여러 여행 보관은 회원),
   여행이 끝나면 '어라운드툴에 후기 남기기' — 일정을 틀에 넣은 후기 초안을 여행 이야기 쓰기로 넘긴다. 앱으로 옮길 때도 이 세 덩어리(계정·지금 여행·여행 목록)를 그대로 쓴다. */
const MY_T = {
  ko: { gH: '이 여행은 이 창에만 있어요', gS: '로그인하면 저장되고, 휴대폰·PC 어디서든 이어서 볼 수 있어요', kakao: '카카오', google: 'Google', mH: '나의 여행', synced: '계정에 저장됨', mypage: '마이페이지',
    saved: '담은 곳', plan: '일정', prep: '준비물', planDone: n => `${n}일 완성`, planNo: '아직', go: { plan: '이어서 하기 · 일정 만들기', prep: '이어서 하기 · 준비물 챙기기', view: '일정 보기', today: '오늘 일정 보기' },
    ended: '다녀온 여행', endedSub: '여행은 어땠나요? 다녀온 곳을 넣은 틀로 후기를 쉽게 쓸 수 있어요', review: '어라운드툴에 후기 남기기', again: '같은 곳으로 새 여행', replay: '일정 다시 보기',
    trips: n => `내 여행 ${n}개`, newTrip: '+ 새 여행', lock: '여러 여행 보관 · 지난 여행 기록은 회원 전용이에요', lockQ: '여러 여행 보관은 회원 전용이에요. 로그인하면 여행을 계속 저장할 수 있어요.',
    draftQ: '쓰던 후기가 있어요. 이 여행 후기 틀로 바꿀까요?', rvT: (name, nt) => `${name} ${nt} 여행 후기` },
  en: { gH: 'This trip lives only in this tab', gS: 'Sign in to save it and continue on any phone or PC', kakao: 'Kakao', google: 'Google', mH: 'My trips', synced: 'Saved to your account', mypage: 'My page',
    saved: 'Saved', plan: 'Plan', prep: 'Packing', planDone: n => `${n} days ready`, planNo: 'Not yet', go: { plan: 'Continue · Make a plan', prep: 'Continue · Packing list', view: 'View plan', today: "Today's plan" },
    ended: 'Past trip', endedSub: 'How was it? Write a review with your route already filled in', review: 'Write a review on AroundTool', again: 'New trip, same places', replay: 'See the plan',
    trips: n => `${n} trips`, newTrip: '+ New trip', lock: 'Keeping several trips and past trips is for members', lockQ: 'Keeping several trips is for members. Sign in to keep your trips.',
    draftQ: 'You have an unfinished review. Replace it with this trip?', rvT: (name, nt) => `${name} ${nt} trip review` },
  zh: { gH: '此行程只保存在当前页面', gS: '登录后可保存，并在手机、电脑上继续查看', kakao: 'Kakao', google: 'Google', mH: '我的旅行', synced: '已保存到账号', mypage: '我的页面',
    saved: '收藏', plan: '行程', prep: '行前清单', planDone: n => `${n} 天已完成`, planNo: '还没有', go: { plan: '继续 · 生成行程', prep: '继续 · 准备物品', view: '查看行程', today: '查看今天行程' },
    ended: '已完成的旅行', endedSub: '旅行怎么样？已为你填好路线，轻松写游记', review: '在 AroundTool 写游记', again: '同样地点新建旅行', replay: '再看行程',
    trips: n => `我的旅行 ${n} 个`, newTrip: '+ 新旅行', lock: '保存多个旅行和历史记录仅限会员', lockQ: '保存多个旅行仅限会员。登录后可持续保存。',
    draftQ: '有未完成的游记。要换成这次旅行的模板吗？', rvT: (name, nt) => `${name} ${nt} 游记` },
  ja: { gH: 'この旅行はこのタブにだけあります', gS: 'ログインすると保存され、スマホ・PCどこでも続きを見られます', kakao: 'Kakao', google: 'Google', mH: 'わたしの旅行', synced: 'アカウントに保存済み', mypage: 'マイページ',
    saved: '保存', plan: '日程', prep: '持ち物', planDone: n => `${n}日 完成`, planNo: 'まだ', go: { plan: '続ける · 日程を作る', prep: '続ける · 持ち物を確認', view: '日程を見る', today: '今日の日程' },
    ended: '行ってきた旅行', endedSub: 'いかがでしたか？行った場所を入れた形で口コミを簡単に書けます', review: 'AroundToolに口コミを書く', again: '同じ場所で新しい旅行', replay: '日程をもう一度見る',
    trips: n => `わたしの旅行 ${n}件`, newTrip: '+ 新しい旅行', lock: '複数の旅行の保存・過去の旅行は会員限定です', lockQ: '複数の旅行の保存は会員限定です。ログインすると旅行を保存できます。',
    draftQ: '書きかけの口コミがあります。この旅行の形に置き換えますか？', rvT: (name, nt) => `${name} ${nt}の旅の口コミ` }
};
const MYT = () => MY_T[S.lang] || MY_T.ko;
function myMe() { try { return JSON.parse(localStorage.getItem('at_story_me') || 'null'); } catch (e) { return null; } }
function panelMine() {
  const t = VT(), m = MYT(), seg = S.ui.mineSeg || null;
  const rs = tripOrder().filter(Boolean), ds = tripDates(), n = S.saved.filter(id => PBY[id]).length;
  const login = p => `<a class="my-lg ${p}" href="/story/?login=1" data-guest-login>${p === 'k' ? esc(m.kakao) : V2_G + esc(m.google)}</a>`;
  const acct = MEMBER ? (() => { const me = myMe() || {}; return `<a class="my-acct" href="/story/?me=1">${me.pic ? `<img src="${esc(me.pic)}" alt="">` : `<span class="av">${esc(String(me.name || '·').slice(0, 1))}</span>`}<span class="tx"><b>${esc(me.name || m.mH)}</b><small>${V2_CLOUD}${esc(m.synced)}</small></span><span class="go">${esc(m.mypage)} ›</span></a>`; })()
    : '';   // 2026-12-19 대표: 큰 로그인 상자 대신 위쪽 줄의 작은 '로그인 · 가입'
  let card;
  if (!n) card = `<div class="v2-plan empty"><b>${esc(t.noTrip)}</b><p>${esc(t.noTripSub)}</p><button class="v2-btn" data-act="v2go" data-v="map">${esc(t.openMap)}</button></div>`;
  else {
    const tt = typeof tripToday === 'function' ? tripToday() : null, ended = !!(tt && tt.ended), nt = F.nights(ds.length);
    const name = rs.slice(0, 3).map(rn).join('·') + (rs.length > 3 ? ` +${rs.length - 3}` : '');
    let pd = { n: 0, all: 0 }; try { const it = chkItems(), d = chkState().done; pd = { n: it.filter(x => d[x.k]).length, all: it.length }; } catch (e) {}
    const badge = ended ? `<span class="my-badge end">${esc(m.ended)}</span>` : tt && tt.during != null ? `<span class="k-dd on">${esc(EX().during(tt.during + 1))}</span>` : tt && tt.left != null ? `<span class="k-dd">${esc(EX().dday(tt.left))}</span>` : '';
    const steps = [['saved', m.saved, T.spots ? T.spots(n) : `${n}`, '', true], ['plan', m.plan, S.plan ? m.planDone(S.plan.days.length) : m.planNo, '', !!S.plan], ['prep', m.prep, `${pd.n}/${pd.all}`, '', pd.all && pd.n === pd.all]];
    const stepsHtml = MEMBER ? `<div class="my-tiles">${steps.map(([k, l, v]) => `<button data-act="mySeg" data-v="${k}" class="${seg === k ? 'on' : ''}"><b>${esc(v)}</b><small>${esc(l)}</small></button>`).join('')}</div>`
      : `<div class="my-steps">${steps.map(([k, l, v, sub, ok]) => `<button data-act="mySeg" data-v="${k}" class="${seg === k ? 'on' : ''}"><span class="ck ${ok ? 'ok' : ''}">${ok ? '✓' : ''}</span><span class="l">${esc(l)}</span><span class="v">${esc(v)} ›</span></button>`).join('')}</div>`;
    const next = !S.plan ? ['plan', m.go.plan] : tt && tt.during != null ? ['today', m.go.today] : pd.all && pd.n < pd.all ? ['prep', m.go.prep] : ['view', m.go.view];
    const cta = ended ? `<p class="my-endsub">${esc(m.endedSub)}</p><button class="v2-btn my-cta" data-act="myReview">${V2_PEN}${esc(m.review)}</button>
        <div class="my-links"><button data-act="v2go" data-v="plan">${esc(m.replay)} ›</button><button data-act="myAgain">${esc(m.again)} ›</button></div>`
      : `<button class="v2-btn my-cta" data-act="myNext" data-v="${next[0]}">${esc(next[1])}</button>`;
    card = `<div class="v2-plan my-card"><div class="my-top">${badge}<span>${esc(F.date(ds[0]))} – ${esc(F.date(ds[ds.length - 1]))}</span></div><b class="my-name">${esc(name)} ${esc(nt)}</b>${ended ? '' : stepsHtml}${cta}</div>`;
  }
  const inner = seg === 'prep' ? panelPrep() : seg === 'saved' ? panelSaved() : '';
  const others = tripList().filter(x => x.id !== tripId() && ((x.saved || []).length || x.plan));
  const list = MEMBER ? `<section class="my-list"><div class="h"><b>${esc(m.trips(others.length + (n ? 1 : 0)))}</b><button data-act="myNew">${esc(m.newTrip)}</button></div>
      ${others.slice(0, 4).map(x => { const L = tripLabel(x), past = x.trip && x.trip.end < ymd(new Date()); return `<button class="row ${past ? 'past' : ''}" data-act="trips"><span>${esc(L.name)}</span><small>${esc(L.date)}</small></button>`; }).join('')}</section>`
    : `<button class="my-lock" data-act="myLock">${V2_LOCK}${esc(m.lock)}</button>`;
  return `<div class="v2-mine"><h1 class="v2-h1 sm">${esc(t.mine)}</h1>${!n && !MEMBER ? card + acct : acct + card}${inner ? `<div class="v2-mine-in">${inner}</div>` : ''}${list}
    <div class="v2-reset"><button class="v2-link danger" data-act="v2reset">${esc((RESET_T[S.lang] || RESET_T.en).btn)}</button><small>${esc((RESET_T[S.lang] || RESET_T.en).sub)}</small></div></div>`;
}
const V2_G = '<svg viewBox="0 0 48 48" width="16" height="16" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.5 0 6.6 1.2 9.1 3.6l6.8-6.8C35.8 2.4 30.3 0 24 0 14.6 0 6.6 5.4 2.7 13.3l7.9 6.1C12.5 13.6 17.8 9.5 24 9.5z"/><path fill="#4285F4" d="M46.5 24.5c0-1.6-.1-3.1-.4-4.5H24v9h12.7c-.6 3-2.3 5.5-4.8 7.2l7.7 6c4.5-4.2 6.9-10.3 6.9-17.7z"/><path fill="#FBBC05" d="M10.6 28.6c-.5-1.4-.8-3-.8-4.6s.3-3.2.8-4.6l-7.9-6.1C1 16.6 0 20.2 0 24s1 7.4 2.7 10.7l7.9-6.1z"/><path fill="#34A853" d="M24 48c6.5 0 11.9-2.1 15.9-5.8l-7.7-6c-2.2 1.5-5 2.3-8.2 2.3-6.2 0-11.5-4.1-13.4-9.9l-7.9 6.1C6.6 42.6 14.6 48 24 48z"/></svg>';
const V2_CLOUD = '<svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M7 18a5 5 0 1 1 .9-9.9A6 6 0 0 1 19 10a4 4 0 0 1 0 8z"/><path d="m9.5 13.5 2 2 3.5-3.5"/></svg>';
const V2_LOCK = '<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/></svg>';
const V2_PEN = '<svg viewBox="0 0 24 24" width="17" height="17" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 20h4L19 9l-4-4L4 16z"/><path d="m14 6 4 4"/></svg>';
ACT.mySeg = v => { S.ui.mineSeg = S.ui.mineSeg === v ? null : v; if (v === 'plan') { S.ui.mineSeg = null; go('plan'); return; } persist(); renderPanel(); };
ACT.myNext = v => { if (v === 'plan') { if (!S.plan) ACT.genPlan(); go('plan'); } else if (v === 'prep') { S.ui.mineSeg = 'prep'; persist(); renderPanel(); }
  else { if (v === 'today') { const tt = tripToday(); if (tt && tt.during != null) { S.ui.day = tt.during; S.ui.dayOpen = true; } } go('plan'); } track('klink_my_next', { a: v }); };
ACT.myLock = () => { toast(MYT().lockQ); track('klink_my_lock', {}); };
ACT.myNew = () => { if (ACT.tripNew) ACT.tripNew(); };
ACT.myAgain = () => { const [a] = nextWeekend(), n = S.trip ? Math.max(0, Math.round((new Date(S.trip.end) - new Date(S.trip.start)) / 864e5)) : 2, e = new Date(a); e.setDate(e.getDate() + n);
  if (typeof tripStash === 'function') { const keep = tripSnap(); tripList().unshift(Object.assign(keep, { id: 't' + Date.now().toString(36) + 'p' })); }
  S.trip.start = a; S.trip.end = ymd(e); S.plan = null; S.tripId = null; persist(); track('klink_my_again', {}); go('saved'); };
/* 후기 틀: 제목·지역·날짜별 다녀온 곳을 채우고, 느낀 점을 적을 자리를 나눠 둔다. 여행 이야기 쓰기의 초안(story_draft)으로 넘긴다. */
/* 2026-12-14 대표: 후기에는 실제로 간 곳만 — 고르는 창에서 날짜별 장소를 체크(담은 곳은 미리 체크, K링크가 끼워 넣은 식사 장소 등은 비워 둠) */
const RV_T = {
  ko: { h: '후기에 넣을 곳 고르기', sub: '실제로 다녀온 곳만 체크해 주세요. 나중에 글에서 고칠 수도 있어요.', go: n => `고른 ${n}곳으로 후기 쓰기`, none: '간 곳 없이 쓰기', free: '(다녀온 곳을 직접 적어 주세요)' },
  en: { h: 'Pick places for your review', sub: 'Check only the places you actually visited. You can edit later.', go: n => `Write with ${n} places`, none: 'Write without places', free: '(write the places you visited)' },
  zh: { h: '选择要写进游记的地点', sub: '只勾选实际去过的地点，之后也可以修改。', go: n => `用 ${n} 个地点写游记`, none: '不选地点直接写', free: '（请自行填写去过的地点）' },
  ja: { h: '口コミに入れる場所を選ぶ', sub: '実際に行った場所だけチェックしてください。あとで直せます。', go: n => `${n}か所で口コミを書く`, none: '場所なしで書く', free: '（行った場所を書いてください）' }
};
function reviewDays() { const P = S.plan; if (!P) return [];
  return P.days.map((d, k) => ({ k, date: d.date, r: d.r, ids: [...new Set(scheduleDay(P, k).rows.map(o => o.e && o.e.id && PBY[o.e.id] ? o.e.id : null).filter(Boolean))] })); }
const krName = r => (REGIONS[r] && REGIONS[r].t ? REGIONS[r].t[0] : rn(r));
function reviewWrite(pick) {
  const m = MYT(), rt = RV_T[S.lang] || RV_T.ko, ds = tripDates(), rs = tripOrder().filter(Boolean), days = reviewDays(), lines = [];
  if (days.length) days.forEach(d => { const ids = d.ids.filter(id => pick.has(id)); lines.push(`${d.k + 1}일차 · ${F.date(d.date)} · ${krName(d.r)}: ${ids.length ? ids.map(id => PBY[id].n.ko).join(' → ') : rt.free}`); });
  else { const ids = S.saved.filter(id => PBY[id] && pick.has(id)); lines.push(ids.length ? ids.map(id => PBY[id].n.ko).join(', ') : rt.free); }
  const usedR = rs.filter(r => days.length ? days.some(d => d.r === r && d.ids.some(id => pick.has(id))) : true), R2 = usedR.length ? usedR : rs;
  const body = ['■ 다녀온 코스 (K링크 일정에서 불러왔어요)', ...lines, '', '■ 가장 좋았던 곳과 이유', '', '', '■ 아쉬웠던 점', '', '', '■ 다음에 가는 사람에게 팁 (이동·시간·비용)', '', ''].join('\n');
  const draft = { t: m.rvT(R2.slice(0, 3).map(krName).join('·'), F.nights(ds.length)).replace(/\s+/g, ' ').slice(0, 60), r: R2[0] || '', b: body, from: 'klink' };
  try { const old = JSON.parse(localStorage.getItem('story_draft') || 'null');
    if (old && old.b && old.b.trim() && old.from !== 'klink' && !confirm(m.draftQ)) return;
    localStorage.setItem('story_draft', JSON.stringify(draft)); } catch (e) {}
  track('klink_review_start', { member: MEMBER, n: pick.size });
  LEAVING_OK = true; location.href = '/story/?write=1';
}
ACT.myReview = () => {
  const rt = RV_T[S.lang] || RV_T.ko, days = reviewDays(), saved = new Set(S.saved);
  const groups = days.length ? days : [{ k: -1, ids: S.saved.filter(id => PBY[id]) }];
  openModal(`<h2 class="h2" style="margin-bottom:4px">${esc(rt.h)}</h2><p class="lead" style="margin-bottom:12px">${esc(rt.sub)}</p>
    <div class="rv-pick">${groups.map(g => `${g.k >= 0 ? `<div class="rv-day">${esc(T.day(g.k + 1))} · ${esc(F.date(g.date))} · ${esc(rn(g.r))}</div>` : ''}${g.ids.map(id => `<label class="rv-row"><input type="checkbox" value="${id}" ${saved.has(id) ? 'checked' : ''}><span>${esc(pn(id))}</span></label>`).join('')}`).join('')}</div>
    <button class="btn block" style="margin-top:14px" data-rv="go"></button>`, md => {
    const box = () => [...md.querySelectorAll('.rv-row input')], btn = md.querySelector('[data-rv="go"]');
    const sync = () => { const n = box().filter(x => x.checked).length; btn.textContent = n ? rt.go(n) : rt.none; };
    box().forEach(x => x.onchange = sync); sync();
    btn.onclick = () => { const pick = new Set(box().filter(x => x.checked).map(x => x.value)); closeModal(); reviewWrite(pick); };
  });
};
/* 2026-12-12 대표: 여행 기록 모두 지우기 — 이 기기에 저장된 K링크 기록(담은 곳·일정·여행 목록·준비물)을 지워 처음 상태로 */
const RESET_T = {
  ko: { btn: '여행 기록 모두 지우기', sub: '담은 곳·일정·여행 목록·준비물 체크를 이 기기에서 지우고 처음 상태로 돌아가요.', q: '이 기기의 K링크 여행 기록을 모두 지울까요?\n담은 곳, 일정, 여행 목록, 준비물 체크가 사라지고 되돌릴 수 없어요.', done: '기록을 지웠어요' },
  en: { btn: 'Clear all trip data', sub: 'Removes saved places, plans, trip list and packing checks from this device.', q: 'Clear all K-Link trip data on this device?\nSaved places, plans, trip list and packing checks will be removed. This can’t be undone.', done: 'Trip data cleared' },
  ja: { btn: '旅行の記録をすべて消す', sub: '保存した場所・日程・旅行リスト・持ち物チェックをこの端末から消して最初の状態に戻します。', q: 'この端末のKリンクの旅行記録をすべて消しますか?\n保存した場所、日程、旅行リスト、持ち物チェックが消え、元に戻せません。', done: '記録を消しました' },
  zh: { btn: '清除全部旅行记录', sub: '从此设备删除已保存的地点、行程、旅行列表和行李清单，回到初始状态。', q: '要清除此设备上的全部K-Link旅行记录吗?\n已保存的地点、行程、旅行列表和行李清单将被删除，且无法恢复。', done: '记录已清除' }
};
ACT.v2reset = () => {
  const t = RESET_T[S.lang] || RESET_T.en;
  if (!confirm(t.q)) return;
  track('klink_reset', {});
  clearTimeout(saveT); saveT = null;
  try { localStorage.removeItem(KEY3); sessionStorage.removeItem(KEY3); localStorage.removeItem(KEY); localStorage.removeItem('klink-splash'); localStorage.removeItem('klink-co'); localStorage.removeItem('klink-co-name'); sessionStorage.setItem('klink-reset', '1'); } catch (e) {}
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
/* 2026-12-14 대표: K링크 시작 화면에 캐릭터 '떠몽이'(하늘색 구름) — 날아 들어와 인사 */
const MONG_T = { ko: '떠몽이랑 같이 떠나 볼까요?', en: "Let's go with Ttomong!", zh: '和小云一起出发吧！', ja: 'トモンと一緒に出かけよう！' };
function v2Splash() {
  /* 2026-12-14 대표: K링크를 열 때마다 무조건 시작 화면(저장한 여행이 있어도, 바로 가기 주소로 와도). 누르면 바로 넘어감. 움직임 줄이기 설정이면 움직임만 없이 보여 준다 */
  try { localStorage.setItem('klink-splash', ymd(new Date())); } catch (e) {}
  const t = VT(), el = document.createElement('button');
  el.className = 'v2-splash'; el.type = 'button'; el.setAttribute('aria-label', t.skip);
  el.innerHTML = `<span class="all"><span class="box"><span class="ring"></span><svg class="pin" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 23s-7.2-7.2-7.2-12.6a7.2 7.2 0 0114.4 0C19.2 15.8 12 23 12 23z" fill="#2443E8"/><text class="k" x="12" y="13.6" text-anchor="middle" font-family="Pretendard,sans-serif" font-size="9.6" font-weight="900" fill="#fff">K</text></svg></span>
    <span class="word">${esc(t.brand)}</span><span class="tag">${esc(t.tag)}</span>
    </span><span class="site">${esc(t.site)}</span>`;
  el.classList.add('mongv'); el.insertAdjacentHTML('afterbegin', `<span class="mblur" aria-hidden="true" style="background-image:url(/klink/img/ttmong.webp?v=4)"></span><span class="mbg" aria-hidden="true"><img src="/klink/img/ttmong.webp?v=4" alt="" decoding="async"></span><span class="say">${esc(MONG_T[S.lang] || MONG_T.ko)}</span>`);
  const done = () => { if (!el.isConnected) return; el.classList.add('out'); setTimeout(() => el.remove(), 300); };
  el.onclick = done; document.body.appendChild(el);
  // 2026-12-19 대표 '15% 줄여': (2350→1950, 1950→1660, 애니 1.85s→1.57s, 사라짐 0.3초 포함 4.6초→3.9초)
  // 2026-12-13 대표: 등장(약 1.85초) → 0.5초 멈춤 → 문구가 '국내·해외 여행지·명소 수'로 바뀜(데이터에서 바로 셈 → 장소가 늘면 자동 반영) → 읽을 시간 뒤 사라짐
  // 2026-12-14: 해외 장소는 따로 받으므로(places-ov.json) 받은 뒤에 센다 — 먼저 세면 '해외 총 0곳'으로 보였음
  const tg = el.querySelector('.tag');
  if (tg) {
    setTimeout(() => { if (!el.isConnected) return;
      const show = () => { if (!el.isConnected) return; const st = v2SplashStats(); if (!st) { done(); return; }
        tg.classList.add('swap'); setTimeout(() => { tg.innerHTML = st; tg.classList.remove('swap'); tg.classList.add('stats'); }, 150); setTimeout(done, 1660); };
      if (typeof OV_READY !== 'undefined' && !OV_READY) { let fired = false; const go = () => { if (!fired) { fired = true; show(); } }; ovLoad(go); setTimeout(() => { if (!fired) { fired = true; done(); } }, 2500); }
      else show();
    }, 1950);
  } else setTimeout(done, 1950);
  track('klink_splash');
}
function v2SplashStats() {
  try {
    const n = { kr: [0, 0], ov: [0, 0] };
    Object.keys(REGIONS).forEach(r => { n[isOv(r) ? 'ov' : 'kr'][0]++; });
    PLACES.forEach(p => { if (REGIONS[p.r] && !p.shop) n[isOv(p.r) ? 'ov' : 'kr'][1]++; });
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
  return `<header class="v2-hd v2-hd-sm"><a class="v2-brand" href="/" aria-label="어라운드툴 홈으로"><img class="v2-logo" src="/assets/brand/aroundtool-logo.webp" alt="어라운드툴" width="83" height="26"></a><span class="v3-crumb" aria-hidden="true">›</span><b class="v3-kl">K링크</b><span class="sp"></span>
    <button class="v2-chip" data-act="v2lang" aria-label="${esc(t.lang)}">${V2_CODE[S.lang] || 'EN'}</button>
    ${mbtiChip()}<button class="v2-chip" data-act="v2date" aria-label="${esc(t.date)}">${noDate(S.trip) ? esc(ND_T()[0]) : `${esc(T.mdShort(toDate(ds[0])))} – ${esc(T.mdShort(toDate(ds[ds.length - 1])))}`}</button></header>`;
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

/* 2026-12-19 대표(사용성 1번): 휴대폰 화면 아래 '담은 곳 N · 일정 만들기' 바 — 홈·지도에서 늘 보이게 (장소 상세·일정·내 여행에서는 숨김) */
{
  const TR = { ko: { n: n => `담은 곳 ${n}`, make: '일정 만들기', view: '일정 보기', more: n => ` 외 ${n}` }, en: { n: n => `${n} saved`, make: 'Make plan', view: 'See plan', more: n => ` +${n}` },
    zh: { n: n => `已选 ${n} 处`, make: '生成行程', view: '查看行程', more: n => ` 等${n}处` }, ja: { n: n => `${n}か所`, make: '日程を作る', view: '日程を見る', more: n => ` ほか${n}` } };
  const trayUpdate = () => {
    const main = document.querySelector('.main'); if (!main) return;
    let el = document.getElementById('k-tray');
    const n = S.saved.length, cont = S.lang === 'ko' && S.plan && !S.aiRes && S.plan.sig === planSig();   /* 12-24 K50: 홈에 '이어서 보기'가 있으면 같은 곳으로 가는 바는 숨긴다 */
    const show = n > 0 && !isDesk() && ((S.ui.tab === 'home' && !cont) || (S.ui.tab === 'map' && !S.ui.sel && !mvMap()));
    app && app.classList.toggle('has-tray', show);
    if (!show) { if (el) el.hidden = true; return; }
    if (!el) { el = document.createElement('div'); el.id = 'k-tray'; el.className = 'k-tray'; main.appendChild(el); }
    const t = TR[S.lang] || TR.en, fresh = S.plan && S.plan.sig === planSig();
    const rs = [...new Set(S.saved.map(id => PBY[id] && PBY[id].r).filter(Boolean))];
    const nm = S.saved.map(id => PBY[id] ? pn(id) : '').filter(Boolean), two = nm.slice(0, 2).join(' · '), k = two.length > 13 ? 1 : 2, names = nm.slice(0, k).join(' · ') + (n > k ? t.more(n - k) : '');   /* 12-29 긴 이름 둘이면 하나만: '…'로 잘리던 것 */
    el.hidden = false;
    el.innerHTML = `<div class="tx"><b>${esc(rs.slice(0, 2).map(rn).join(' · '))}${rs.length ? ' · ' : ''}${esc(t.n(n))}</b><small>${esc(names)}</small></div><button type="button" class="go">${esc(fresh ? t.view : t.make)}</button>`;
    el.querySelector('.go').onclick = () => { if (fresh) go('plan'); else ACT.genPlan(); };
  };
  const _rc2 = renderChrome; renderChrome = function () { const r = _rc2.apply(this, arguments); try { trayUpdate(); } catch (e) {} return r; };
  const _rp2 = renderPanel; renderPanel = function () { const r = _rp2.apply(this, arguments); try { trayUpdate(); } catch (e) {} return r; };
  window.addEventListener('resize', () => { try { trayUpdate(); } catch (e) {} });
}

/* 2026-12-19 대표(3단계): PC 넓은 화면(1280px~)은 목록 · 지도 · 내 일정 3단 — 담는 순간 오른쪽 일정이 늘어나는 게 보이게 */
{
  const ST = { ko: { h: '내 일정', empty: '아직 담은 곳이 없어요', emptyS: '왼쪽 목록이나 지도에서 마음에 드는 곳을 담아 보세요', quick: '추천 코스로 시작', n: n => `담은 곳 ${n}`, make: '일정 만들기', view: '일정 자세히 보기', prep: '떠나기 전 준비 · 공유', days: '날짜별', free: '아직 비어 있어요', stale: '담은 곳이 바뀌었어요 · 다시 짜기', est: '예상값이라 실제와 다를 수 있어요', saved: '담은 곳', more: n => `외 ${n}곳` },
    en: { h: 'My trip', empty: 'Nothing saved yet', emptyS: 'Add places from the list or the map', quick: 'Start with a route', n: n => `${n} saved`, make: 'Make plan', view: 'Open plan', prep: 'Before you go · Share', days: 'By day', free: 'Empty', stale: 'Saved places changed · Re-plan', est: 'Estimates may differ', saved: 'Saved', more: n => `+${n}` } };
  const sideHtml = () => {
    const t = ST[S.lang] || ST.en, n = S.saved.filter(id => PBY[id]).length, ds = tripDates();
    const head = `<div class="ks-hd"><div>${noDate(S.trip) ? '' : `<small>${esc(T.mdShort(toDate(ds[0])))} – ${esc(T.mdShort(toDate(ds[ds.length - 1])))}</small>`}<h2>${esc(t.h)}</h2>${n && !(S.plan && S.plan.sig === planSig()) ? '<small class="t5-pk"></small>' : ''}</div>${n ? `<span class="ks-n">${esc(t.n(n))}</span>` : ''}</div>`;
    if (!n) return head + `<div class="ks-empty"><b>${esc(t.empty)}</b><p>${esc(t.emptyS)}</p>${S.ui.tab === 'map' ? '' : `<button class="btn soft" data-act="toMap">${esc(t.quick)}</button>`}</div>`;
    const P = S.plan, fresh = P && P.sig === planSig();
    let body = '';
    if (P) {
      body = `<div class="ks-days">${P.days.map((d, k) => { const ids = [...new Set(scheduleDay(P, k).rows.map(o => o.e && o.e.id && PBY[o.e.id] ? o.e.id : null).filter(Boolean))];
        return `<button class="ks-day" data-act="ksDay" data-v="${k}" style="--c:${LINE[k % LINE.length]}"><span class="i">${k + 1}</span><span class="tx"><b>${esc(noDate(S.trip) ? T.day(k + 1) : F.date(d.date))} · ${esc(rn(d.r))}</b><small>${ids.length ? ids.map(pn).map(esc).join(' → ') : esc(t.free)}</small></span></button>`; }).join('')}</div>`;
      if (!fresh) body += `<button class="ks-stale" data-act="genPlan">${esc(t.stale)}</button>`;
      try { const b = budgetCalc(P); if (b.used || estOn(P)) body += `<p class="ks-bud"><b>${ppl()}명 예상 경비 약 ${esc(manShort(b.used))}</b><small>${esc(S.lang === 'ko' ? budNote(P) : t.est)}</small></p>`; } catch (e) {}
    } else {
      const ids = S.saved.filter(id => PBY[id]);
      body = `<div class="ks-saved">${ids.slice(0, 6).map(id => `<button class="ks-pl" data-act="ksPlace" data-v="${id}">${cicon(PBY[id].c, 'sm')}<span>${esc(pn(id))}</span></button>`).join('')}${ids.length > 6 ? `<small>${esc(t.more(ids.length - 6))}</small>` : ''}</div>`;
    }
    const acts = P && fresh ? `<button class="btn block" data-act="toPlanTab">${esc(t.view)}</button><button class="btn ghost block" data-act="toPrep">${esc(t.prep)}</button>` : `<button class="btn block ks-make" data-act="genPlan">${esc(t.make)}</button>`;
    return head + body + `<div class="ks-acts">${acts}</div>`;
  };
  const sideUpdate = () => {
    const main = document.querySelector('.main'); if (!main) return;
    let el = document.getElementById('k-side');
    if (!el) { el = document.createElement('aside'); el.id = 'k-side'; el.className = 'k-side'; el.setAttribute('aria-label', (ST[S.lang] || ST.en).h); main.appendChild(el); }
    /* 2026-12-23 대표 컨펌 T10: 플래너에서는 왼쪽과 같은 일정이라 비운다(지도가 넓어진다) */
    const no = S.ui.tab === 'plan' && !!S.plan, was = app.classList.contains('no-side'); app.classList.toggle('no-side', no); if (no !== was) setTimeout(() => { try { window.dispatchEvent(new Event('resize')); } catch (e) {} }, 30);
    if (no || !matchMedia('(min-width:1280px)').matches) { el.innerHTML = ''; return; }
    el.innerHTML = sideHtml();
    el.querySelectorAll('[data-act]').forEach(b => b.onclick = ev => { ev.stopPropagation(); ACT[b.dataset.act] && ACT[b.dataset.act](b.dataset.v, b, ev); });
  };
  ACT.ksDay = v => { S.ui.day = +v; S.ui.dayOpen = true; persist(); go('plan'); };
  ACT.ksPlace = v => { const p = PBY[v]; if (!p) return; S.ui.tab = 'map'; S.ui.r = p.r; S.ui.lvl = 'region'; S.ui.sel = v; persist(); renderAll(); };
  const _rc3 = renderChrome; renderChrome = function () { const r = _rc3.apply(this, arguments); try { sideUpdate(); } catch (e) {} return r; };
  const _rp3 = renderPanel; renderPanel = function () { const r = _rp3.apply(this, arguments); try { sideUpdate(); } catch (e) {} return r; };
  let wasWide = matchMedia('(min-width:1280px)').matches;
  window.addEventListener('resize', () => { const w = matchMedia('(min-width:1280px)').matches; if (w !== wasWide) { wasWide = w; try { sideUpdate(); } catch (e) {} } });
}

/* 2026-12-19 대표: PC 지도 탭 목록 위 검색 — 지역 이름이면 지역으로, 장소면 장소로 */
{
  const nrm = s => String(s).toLowerCase().replace(/[\s·・\-'’]/g, '');
  const run = v => {
    const box = document.getElementById('psres'); if (!box) return;
    const q = nrm(v.trim()); if (!q) { box.hidden = true; box.innerHTML = ''; return; }
    const regs = REGION_IDS.filter(r => REGIONS[r] && nrm([rn(r), ...(REGIONS[r].t || [])].join('|')).includes(q)).slice(0, 4);
    const hits = PLACES.concat(evFind()).map(p => ({ p, s: nrm(Object.values(p.n).join('|') + '|' + (PLACE_ALIAS[p.id] || '')).includes(q) ? 2 : p.shop && nrm(Object.values(p.d || {}).join('|')).includes(q) ? 1.5 : nrm([...REGIONS[p.r].t, DISTRICTS[p.dist] ? DISTRICTS[p.dist].n.join('') : ''].join('|')).includes(q) ? 1 : 0 })).filter(x => x.s).sort((a, b) => b.s - a.s).slice(0, 8);
    box.hidden = false;
    box.innerHTML = (regs.map(r => `<button class="prow" data-preg="${r}"><span class="k-pin">${ICONS.pin}</span><span class="tx"><span class="nm">${esc(rn(r))}</span><span class="ds">${esc(isOv(r) ? countryName(REGIONS[r].cc) : T.korea)}</span></span></button>`).join('')
      + hits.map(({ p }) => `<button class="prow" data-phit="${p.id}">${cicon(p.c, 'sm')}<span class="tx"><span class="nm">${esc(pn(p.id))}</span><span class="ds">${esc(rn(p.r))} · ${esc(p.ev ? evDates(p) : p.shop ? pd(p.id) : dn(p.dist))}</span></span></button>`).join(''))
      || `<div class="empty" style="padding:14px">${esc(T.noResult(v.trim()))}</div>`;
    box.querySelectorAll('[data-preg]').forEach(b => b.onclick = () => openRegion(b.dataset.preg));
    box.querySelectorAll('[data-phit]').forEach(b => b.onclick = () => selectPlace(b.dataset.phit));
  };
  document.addEventListener('input', e => { if (e.target && e.target.id === 'pq') run(e.target.value); });
  document.addEventListener('keydown', e => { if (e.target && e.target.id === 'pq' && e.key === 'Enter') { const f = document.querySelector('#psres [data-preg], #psres [data-phit]'); if (f) f.click(); } });
}
{ const _rc4 = renderChrome; renderChrome = function () { const r = _rc4.apply(this, arguments); try { app.classList.toggle('lvl-korea', S.ui.tab === 'map' && S.ui.lvl === 'korea' && !S.ui.sel); } catch (e) {} return r; }; }
