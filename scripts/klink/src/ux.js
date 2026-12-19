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
    if (!isDesk()) return h;   // 2026-12-19 대표(사용성 1번): 지도 탭 고정 버튼 → 화면 아래 '담은 곳' 바(k-tray)로 바뀜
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

/* ---------- ⑥ 장소 제보 (2026-12-05): 검색에 없으면 '이 장소 추가 요청' → 서버(place_requests) ---------- */
const REQ_T = {
  ko: { btn: '찾는 곳이 없나요? 추가 요청하기', title: '장소 추가 요청', lead: '요청이 모이면 다음 업데이트 때 먼저 넣어요.', q: '장소 이름', note: '메모 (선택, 예: 어느 지역인지)', send: '요청 보내기', done: '요청을 받았어요. 고마워요!', fail: '보내지 못했어요. 잠시 뒤 다시 시도해 주세요.', many: '오늘은 요청을 너무 많이 보냈어요.' },
  en: { btn: "Can't find it? Request this place", title: 'Request a place', lead: 'We add the most-requested places first.', q: 'Place name', note: 'Note (optional, e.g. which city)', send: 'Send request', done: 'Thanks! Request received.', fail: "Couldn't send. Please try again.", many: 'Too many requests today.' },
  zh: { btn: '找不到？申请添加这个地点', title: '申请添加地点', lead: '申请多的地点会优先添加。', q: '地点名称', note: '备注（可选，如所在城市）', send: '提交申请', done: '已收到申请，谢谢！', fail: '提交失败，请稍后再试。', many: '今天提交次数过多。' },
  ja: { btn: '見つからない？追加をリクエスト', title: '場所の追加リクエスト', lead: 'リクエストが多い場所から追加します。', q: '場所の名前', note: 'メモ（任意、例：どの地域か）', send: 'リクエストを送る', done: 'リクエストを受け付けました。ありがとうございます！', fail: '送れませんでした。少し後でお試しください。', many: '今日はリクエストが多すぎます。' }
};
const Req = {
  on: true,    // 2026-12-07 대표가 Supabase place_requests 표 생성·권한 부여, api 시험 통과 후 켬
  t: () => REQ_T[S.lang] || REQ_T.en,
  button: q => `<button class="btn ghost block k-reqbtn" data-req="${esc(q)}">${ICONS.plus || ''}${esc(Req.t().btn)}</button>`,
  open(q) {
    const t = Req.t(); track('klink_req_open');
    openModal(`<h3>${esc(t.title)}</h3><p class="lead" style="margin-top:6px">${esc(t.lead)}</p>
      <label class="k-reql">${esc(t.q)}<input class="txtin" id="rq-q" maxlength="80" value="${esc(q || '')}"></label>
      <label class="k-reql">${esc(t.note)}<input class="txtin" id="rq-n" maxlength="300" value="${esc(S.ui.r ? rn(S.ui.r) : '')}"></label>
      <button class="btn block ink" id="rq-send" style="margin-top:14px">${esc(t.send)}</button>
      <button class="btn block ghost" style="margin-top:8px" data-close>${esc(T.close)}</button>`, m => {
      const btn = $('#rq-send', m);
      btn.onclick = async () => {
        const qq = $('#rq-q', m).value.trim(); if (!qq) { $('#rq-q', m).focus(); return; }
        btn.disabled = true;
        try {
          const r = await fetch(SHARE_API + '/requests', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ q: qq, note: $('#rq-n', m).value, region: S.ui.r || null, lang: S.lang }) });
          if (r.status === 429) { toast(t.many); btn.disabled = false; return; }
          if (!r.ok) throw new Error(r.status);
          track('klink_req_send'); closeModal(); toast(t.done);
        } catch (e) { console.error(e); toast(t.fail); btn.disabled = false; }
      };
    });
  }
};

/* ---------- 1인 예상 경비 (2026-12-05): 국내 일정의 입장료·식사·현지 교통 합계(숙박·왕복 교통 제외) ---------- */
const COST_T = {
  ko: { t: '1인 예상 경비', sub: '입장료·식사·현지 교통 기준, 숙박·왕복 교통 제외 · 실제와 다를 수 있어요', ov: '해외 일정은 현지 물가가 달라 합계를 내지 않아요.', fx: '환율 계산기로 경비 잡기', calc: '여행 경비 계산기' },
  en: { t: 'Estimated cost per person', sub: 'Tickets, meals and local transport; excludes stays and round trip · rough estimate', ov: 'Overseas plans are not totaled because local prices vary.', fx: 'Exchange rate calculator', calc: 'Trip budget calculator' },
  zh: { t: '人均预计花费', sub: '门票·餐饮·当地交通，不含住宿与往返交通 · 仅供参考', ov: '海外行程因当地物价不同不计算合计。', fx: '汇率计算器', calc: '旅行预算计算器' },
  ja: { t: '1人あたりの予想費用', sub: '入場料・食事・現地交通、宿泊・往復交通は除く · 目安です', ov: '海外の日程は現地の物価が違うため合計を出しません。', fx: '為替計算機', calc: '旅行費用計算機' }
};
function costLine(P, totals) {
  const t = COST_T[S.lang] || COST_T.en, ov = P.days.some(d => isOv(d.r));
  const a = (u, l) => `<a href="${u}" target="_blank" rel="noopener" style="font-weight:600">${esc(l)} ›</a>`;
  if (ov) return `<div class="k-cost"><small>${esc(t.ov)}</small> ${a('/exchange_rate_calculator.html', t.fx)}</div>`;
  return `<div class="k-cost"><div class="row" style="justify-content:space-between;align-items:baseline"><b>${esc(t.t)}</b><b class="k-cost-v">${esc(F.money(totals.cost))}</b></div><small>${esc(t.sub)}</small> ${a('/domestic_trip_cost_calculator.html', t.calc)}</div>`;
}

/* ---------- 다국어 빠진 곳 채우기 (2026-12-05): 영어·중국어·일본어 화면에서 한국어로만 쓰인 고정 문구를 바꾼다.
   장소 안내·글 제목 같은 내용(한국어 데이터)은 그대로 두고, 버튼·제목·단위만 바꾼다. ---------- */
const UI_DICT = {
  '이전': ['Back', '返回', '戻る'], '즐기는 꿀팁': ['Tips', '游玩小贴士', '楽しみ方のコツ'], '무료': ['Free', '免费', '無料'],
  '입장료': ['Admission', '门票', '入場料'], '머무는 시간': ['Time needed', '停留时间', '滞在時間'], '추천 시간': ['Best time', '推荐时间', 'おすすめ時間'],
  '여행지 저장': ['Save place', '收藏地点', '保存する'], '주변 추천 여행지': ['Nearby picks', '附近推荐', '近くのおすすめ'],
  '이 장소가 나오는 글': ['Articles about this place', '相关文章', 'この場所の記事'], '여행': ['Travel', '旅行', '旅行'], '맛집': ['Food', '美食', 'グルメ'],
  '코스': ['Route', '路线', 'コース'], '꿀팁': ['Tip', '贴士', 'コツ'], '어라운드툴에서 보기': ['More on AroundTool', '在 AroundTool 查看', 'AroundToolで見る'],
  '교통편': ['Getting there', '交通', 'アクセス'], '시간은 약, 요금은 예매 사이트 확인': ['Times are approximate; check fares when booking', '时间为大约，票价以订票网站为准', '時間は目安、料金は予約サイトで確認'],
  '도착': ['Arrive', '到达', '到着'], '출국': ['Depart', '出发', '出発'], '귀가': ['Return', '返程', '帰宅'], '숙소': ['Stay', '住宿', '宿泊'],
  '누르면 자세히': ['Tap for details', '点击查看', 'タップで詳細'], '숙소 위치 바꾸기': ['Change stay area', '更换住宿区域', '宿泊エリアを変更'],
  '꼭 확인할 것': ['Must check', '必看', '必ず確認'], '내 여행지': ['My places', '我的目的地', '私の旅行先'], '코레일 예매 ›': ['Korail booking ›', 'Korail 订票 ›', 'KORAIL予約 ›'],
  '어라운드툴': ['AroundTool', 'AroundTool', 'AroundTool'], '지도 앱으로 길찾기': ['Directions', '导航', '道案内'], '장소': ['Places', '地点', 'スポット'], '이동': ['Travel', '移动', '移動'], '지역': ['Regions', '地区', '地域'], '대표 장소': ['Top picks', '精选地点', '代表スポット']
};
const UI_RE = [
  [/^장소 (\d+)곳 더 보기$/, ['$1 more places', '还有 $1 个地点', 'あと$1か所']],
  [/^글 (\d+)개 더 보기$/, ['$1 more articles', '还有 $1 篇文章', '記事をあと$1件']],
  [/^계산기 (\d+)개 더 보기$/, ['$1 more calculators', '还有 $1 个计算器', '計算機をあと$1個']],
  [/^가이드 (\d+)개 더 보기$/, ['$1 more guides', '还有 $1 篇指南', 'ガイドをあと$1件']],
  [/^전체 (.+) · 이동 (.+)$/, ['Total $1 · Travel $2', '共 $1 · 移动 $2', '合計 $1 · 移動 $2']],
  [/(^|\s)약 (?=\d)/g, ['$1~', '$1约', '$1約']], [/(\d+)시간 (\d+)분/g, ['$1h $2m', '$1小时$2分', '$1時間$2分']], [/^(\d+)시간$/, ['$1h', '$1小时', '$1時間']], [/ 숙소 /g, [' stay ', ' 住宿 ', ' 宿泊 ']], [/평균 (\d+)분/g, ['avg $1 min', '平均 $1 分钟', '平均$1分']],
  [/(\d+)박 ·/g, ['$1 nights ·', '$1晚 ·', '$1泊 ·']], [/· ([^·]+?)까지 /g, ['· to $1 ', '· 到 $1 ', '· $1まで ']]
];
function uiTr(root) {
  const k = { en: 0, zh: 1, ja: 2 }[S.lang]; if (k == null || !root) return;
  const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let n; const todo = [];
  while ((n = w.nextNode())) { if (/[가-힣]/.test(n.nodeValue) && !(n.parentElement && n.parentElement.closest('[lang="ko"], .p2-it .tx'))) todo.push(n); }
  for (const t of todo) {
    const raw = t.nodeValue, s = raw.trim(); let v = s;
    if (UI_DICT[s]) v = UI_DICT[s][k];
    else for (const [re, rep] of UI_RE) v = v.replace(re, rep[k]);
    if (v !== s) t.nodeValue = raw.replace(s, v);
  }
}
{
  const _bp = bindPanel; bindPanel = function () { try { uiTr(pin); } catch (e) {} return _bp.apply(this, arguments); };
  const _rc = renderChrome; renderChrome = function () { const r = _rc.apply(this, arguments); try { uiTr(document.querySelector('header, .k-top, #top') || document.body.firstElementChild); } catch (e) {} return r; };
}
