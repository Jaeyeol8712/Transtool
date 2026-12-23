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

/* ---------- 장소 추가 창 (2026-12-23 대표: "우리 거에도 없으면? 없는 장소는 추가 요청을 넣거나 네이버에서 찾아서 넣거나") ----------
   ① 그 지역 K링크 장소를 이름으로 찾아 바로 넣기 ② 없으면 지도 서비스에서 찾아 넣기 ③ 그래도 없으면 이름만 넣기 · K링크에 추가 요청 */
const ADD_T = {
  ko: { ph: r => `${r}에서 가고 싶은 곳 이름`, saved: '담아 둔 곳', near: '이날 코스에서 가까운 곳', in: '일정에 있음', none: q => `K링크 목록에 ‘${q}’ 이름은 없어요`, more: '찾는 곳이 없나요?', find: q => `‘${q}’ 지도에서 더 찾기`, busy: '지도에서 찾고 있어요…', res: '지도에서 찾은 곳', zero: '지도에서도 찾지 못했어요. 이름만 넣어 둘 수 있어요.', name: '이름만 넣기', nameS: '위치를 몰라 이동 시간은 계산하지 않아요', req: 'K링크에 추가 요청', reqS: '모이면 다음 업데이트 때 먼저 넣어요', reqOk: '추가 요청을 받았어요. 고마워요!', out: ov => ov ? '구글 지도에서 확인' : '네이버 지도에서 확인', src: v => v === 'osm' ? '장소 정보 © OpenStreetMap 기여자' : v === 'kakao' ? '장소 정보 카카오맵' : '장소 정보 네이버', add: '넣기', map: '지도에서 고르기', many: '오늘은 너무 많이 찾았어요. 내일 다시 해 주세요', fail: '지금은 찾을 수 없어요. 이름만 넣어 둘 수 있어요' },
  en: { ph: r => `Place name in ${r}`, saved: 'Saved places', near: 'Near this day’s route', in: 'In your plan', none: q => `“${q}” is not on K-Link yet`, more: 'Can’t find it?', find: q => `Search the map for “${q}”`, busy: 'Searching the map…', res: 'Found on the map', zero: 'Not found on the map either. You can add just the name.', name: 'Add name only', nameS: 'Travel time is left out', req: 'Request on K-Link', reqS: 'Most-requested places are added first', reqOk: 'Thanks! Request received.', out: ov => ov ? 'Check on Google Maps' : 'Check on Naver Map', src: v => v === 'osm' ? 'Data © OpenStreetMap contributors' : v === 'kakao' ? 'Data: Kakao Map' : 'Data: Naver', add: 'Add', map: 'Pick on map', many: 'Too many searches today', fail: 'Search is unavailable. You can add just the name' },
  zh: { ph: r => `${r}想去的地点名称`, saved: '已收藏', near: '离当天路线近', in: '已在行程中', none: q => `K-Link 暂无“${q}”`, more: '找不到？', find: q => `在地图上搜索“${q}”`, busy: '正在搜索地图…', res: '地图搜索结果', zero: '地图上也没有找到，可以只添加名称。', name: '只添加名称', nameS: '不计算交通时间', req: '申请添加到 K-Link', reqS: '申请多的地点优先添加', reqOk: '已收到申请，谢谢！', out: ov => ov ? '在 Google 地图查看' : '在 Naver 地图查看', src: v => v === 'osm' ? '数据 © OpenStreetMap 贡献者' : v === 'kakao' ? '数据：Kakao 地图' : '数据：Naver', add: '添加', map: '在地图上选', many: '今天搜索次数过多', fail: '暂时无法搜索，可以只添加名称' },
  ja: { ph: r => `${r}で行きたい場所の名前`, saved: '保存した場所', near: 'この日のルートに近い場所', in: '日程にあります', none: q => `「${q}」はK-Linkにまだありません`, more: '見つかりませんか？', find: q => `「${q}」を地図で探す`, busy: '地図で探しています…', res: '地図で見つかった場所', zero: '地図でも見つかりませんでした。名前だけ追加できます。', name: '名前だけ追加', nameS: '移動時間は計算しません', req: 'K-Linkに追加をリクエスト', reqS: 'リクエストが多い場所から追加します', reqOk: 'リクエストを受け付けました！', out: ov => ov ? 'Googleマップで確認' : 'NAVERマップで確認', src: v => v === 'osm' ? 'データ © OpenStreetMap 貢献者' : v === 'kakao' ? 'データ：カカオマップ' : 'データ：NAVER', add: '追加', map: '地図で選ぶ', many: '本日の検索回数を超えました', fail: '今は検索できません。名前だけ追加できます' }
};
function addMine(x, i, r) {   // 목록에 없는 곳을 내 일정에만 넣는다
  const id = 'my_' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
  const rec = { id, r, t: String(x.n).slice(0, 40), a: x.a || '', lat: x.lat, lng: x.lng, loc: x.loc ? 1 : 0, c: x.c === 'food' ? 'food' : '' };
  S.my = Object.assign({}, S.my, { [id]: rec }); myReg({ [id]: rec }); return PBY[id] ? id : null;
}
function addStopModal(i) {
  const day = S.plan.days[i], r = day.r, t = ADD_T[S.lang] || ADD_T.en, ov = isOv(r), nrm = s => String(s).toLowerCase().replace(/[\s·・\-'’()]/g, '');
  const inPlan = () => new Set(S.plan.days.flatMap(d => d.stops.map(s => s.id)).filter(Boolean));
  const here = day.stops.map(s => PBY[s.id]).filter(p => p && !p.noloc), c0 = here.length ? { lat: here.reduce((a, p) => a + p.lat, 0) / here.length, lng: here.reduce((a, p) => a + p.lng, 0) / here.length } : REGIONS[r];
  const km = p => Math.hypot((p.lat - c0.lat) * 111, (p.lng - c0.lng) * 111 * Math.cos(c0.lat * Math.PI / 180));
  const row = p => { const on = inPlan().has(p.id), d = km(p); return `<button class="prow" data-add="${p.id}" ${on ? 'disabled' : ''}>${cicon(p.c)}<span class="tx"><span class="nm">${esc(pn(p.id))}</span><span class="ds">${esc([T.cats[p.c], d < 1 ? Math.round(d * 10) * 100 + 'm' : d.toFixed(d < 10 ? 1 : 0) + 'km'].filter(Boolean).join(' · '))}</span></span>${on ? `<span class="as-in">${esc(t.in)}</span>` : ICONS.plus.replace('<svg ', '<svg width="20" height="20" ')}</button>`; };
  openModal(`<h3>${T.addStopT(i + 1)}</h3>
    <label class="as-q">${ICONS.search || ''}<input id="as-in" type="search" enterkeyhint="search" autocomplete="off" maxlength="40" placeholder="${esc(t.ph(rn(r)))}" aria-label="${esc(t.ph(rn(r)))}"></label>
    <div id="as-list" class="as-list"></div>
    <div class="as-ft"><button class="btn ghost" data-close>${T.close}</button><button class="btn ghost" id="addmap">${ICONS.map}${esc(t.map)}</button></div>`, m => {
    m.classList.add('as-m');
    const inp = $('#as-in', m), box = $('#as-list', m); let found = null;
    const done = id => { if (!id) return; const fresh = S.plan.sig === planSig(); Plan.add(id, i); if (PBY[id].noloc) { const st = S.plan.days[i].stops, k = st.findIndex(s => s.id === id); if (k >= 0) st.push(st.splice(k, 1)[0]); } if (!S.saved.includes(id)) S.saved.push(id); if (fresh) S.plan.sig = planSig(); persist(); closeModal(); toast(T.addedDay(i + 1)); renderPanel(); if (isDesk()) renderStage(); };
    const url = q => ov ? 'https://www.google.com/maps/search/' + encodeURIComponent(rn(r) + ' ' + q) : 'https://map.naver.com/p/search/' + encodeURIComponent(rn(r) + ' ' + q);
    const sec = (h, b) => b ? `<p class="as-h">${esc(h)}</p><div class="list">${b}</div>` : '';
    const draw = () => {
      const v = inp.value.trim(), q = nrm(v), has = inPlan(), all = PLACES.filter(p => p.r === r);
      if (q.length < 1) {
        const sv = [...new Set([...S.plan.unsched.map(u => u.id), ...S.saved])].map(id => PBY[id]).filter(p => p && p.r === r && !has.has(p.id));
        const nr = all.filter(p => !has.has(p.id) && !sv.includes(p) && !p.far).sort((a, b) => km(a) - km(b)).slice(0, sv.length ? 4 : 6);
        box.innerHTML = sec(t.saved, sv.slice(0, 8).map(row).join('')) + sec(t.near, nr.map(row).join(''));
      } else {
        const hit = all.map(p => { const ns = Object.values(p.n).map(nrm); return { p, s: ns.some(n => n === q) ? 3 : ns.some(n => n.startsWith(q)) ? 2 : ns.some(n => n.includes(q)) ? 1 : p.shop && nrm(Object.values(p.d || {}).join('|')).includes(q) ? .5 : 0 }; }).filter(x => x.s).sort((a, b) => b.s - a.s || km(a.p) - km(b.p)).slice(0, 6);
        const f = found && found.q === v ? found : null;
        box.innerHTML = (hit.length ? `<div class="list">${hit.map(x => row(x.p)).join('')}</div>` : v.length > 1 ? `<p class="as-none">${esc(t.none(v))}</p>` : '')
          + (v.length < 2 ? '' : `<p class="as-h">${esc(f && f.items && f.items.length ? t.res : t.more)}</p>`
          + (!f ? `<button class="btn block as-find" data-find>${ICONS.search || ''}${esc(t.find(v))}</button>`
            : f.busy ? `<p class="as-none" role="status">${esc(t.busy)}</p>`
            : f.items.length ? `<div class="list">${f.items.map((x, k) => `<button class="prow" data-ext="${k}">${cicon(x.c === 'food' ? 'food' : 'my')}<span class="tx"><span class="nm">${esc(x.n)}</span><span class="ds">${esc(x.a || '')}</span></span>${ICONS.plus.replace('<svg ', '<svg width="20" height="20" ')}</button>`).join('')}</div><p class="as-src">${esc(t.src(f.via))}</p>`
            : `<p class="as-none">${esc(f.err || t.zero)}</p>`)
          + `<div class="as-2"><button data-name><b>${esc(t.name)}</b><small>${esc(t.nameS)}</small></button><button data-reqs><b>${esc(t.req)}</b><small>${esc(t.reqS)}</small></button></div>
            <a class="as-out" href="${esc(url(v))}" target="_blank" rel="noopener">${esc(t.out(ov))} ↗</a>`);
      }
      $$('[data-add]', box).forEach(b => b.onclick = () => { track('klink_add_stop', { from: q ? 'search' : 'near' }); done(b.dataset.add); });
      const v0 = v, fb = $('[data-find]', box), nb = $('[data-name]', box), rb = $('[data-reqs]', box);
      if (fb) fb.onclick = async () => {
        found = { q: v0, busy: 1, items: [] }; draw(); track('klink_add_find', { region: r });
        let o = { q: v0, items: [] };
        try { const res = await fetch(`${SHARE_API}/places/search?q=${encodeURIComponent(v0)}&area=${encodeURIComponent(rn(r))}&lat=${(+c0.lat).toFixed(3)}&lng=${(+c0.lng).toFixed(3)}${ov ? '&ov=1' : ''}`);
          if (res.status === 429) o.err = t.many; else if (!res.ok) throw new Error(res.status); else { const j = await res.json(); o.items = j.items || []; o.via = j.via; } } catch (e) { o.err = t.fail; }
        found = o; if (document.body.contains(inp)) draw();
      };
      $$('[data-ext]', box).forEach(b => b.onclick = () => { const x = found.items[+b.dataset.ext]; track('klink_add_ext', { region: r }); done(addMine({ ...x, loc: 1 }, i, r)); });
      if (nb) nb.onclick = () => { const at = here[here.length - 1] || REGIONS[r]; track('klink_add_name', { region: r }); done(addMine({ n: v0, lat: at.lat, lng: at.lng, loc: 0 }, i, r)); };
      if (rb) rb.onclick = async () => { rb.disabled = true;
        try { const res = await fetch(SHARE_API + '/requests', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ q: v0, note: '장소 추가 창', region: r, lang: S.lang }) }); if (res.status === 429) { toast(Req.t().many); return; } if (!res.ok) throw new Error(res.status); track('klink_req_send'); toast(t.reqOk); rb.classList.add('ok'); } catch (e) { toast(Req.t().fail); rb.disabled = false; } };
    };
    inp.oninput = draw; inp.onkeydown = e => { if (e.key === 'Enter') { e.preventDefault(); const f = $('[data-find]', box); if (!$('[data-add]:not([disabled])', box) && f) f.click(); } };
    $('#addmap', m).onclick = () => { closeModal(); go('map'); openRegion(r); };
    draw(); if (isDesk()) inp.focus();
  });
}

/* ---------- 1인 예상 경비 (2026-12-05): 국내 일정의 입장료·식사·현지 교통 합계(숙박·왕복 교통 제외) ---------- */
const COST_T = {
  ko: { t: '1인 예상 경비', sub: '입장료·식사·현지 교통 기준, 숙박·왕복 교통 제외 · 실제와 다를 수 있어요', ov: '해외 일정은 현지 물가가 달라 합계를 내지 않아요.', fx: '환율 계산기로 경비 잡기', calc: '여행 경비 계산기' },
  en: { t: 'Estimated cost per person', sub: 'Tickets, meals and local transport; excludes stays and round trip · rough estimate', ov: 'Overseas plans are not totaled because local prices vary.', fx: 'Exchange rate calculator', calc: 'Trip budget calculator' },
  zh: { t: '人均预计花费', sub: '门票·餐饮·当地交通，不含住宿与往返交通 · 仅供参考', ov: '海外行程因当地物价不同不计算合计。', fx: '汇率计算器', calc: '旅行预算计算器' },
  ja: { t: '1人あたりの予想費用', sub: '入場料・食事・現地交通、宿泊・往復交通は除く · 目安です', ov: '海外の日程は現地の物価が違うため合計を出しません。', fx: '為替計算機', calc: '旅行費用計算機' }
};
function costLine(P, totals) {
  const t = COST_T[S.lang] || COST_T.en, ov = P.days.some(d => isOv(d.r));
  const a = (u, l) => `<a href="${u}" target="_blank" rel="noopener" style="font-weight:var(--w2)">${esc(l)} ›</a>`;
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
