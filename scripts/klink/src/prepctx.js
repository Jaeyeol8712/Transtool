/* ---------- 2026-12-25 대표 "준비물쪽 다 똑같은게 그게 맞아? 국내 해외 지역마다 추천 특산물도 알려주고"
   K58 준비물: 나라(돈·입국 신고·플러그)·달·날수·담은 장소에 따라 바뀐다. 기본 항목의 자리(k0.. o0..)는 그대로 두어 이미 누른 체크가 남는다.
   K59 추천 특산물: klink/specialty.json (만드는 곳 scripts/klink/tools/specialty.py). 근거가 없는 지역은 나오지 않는다. ---------- */
const PX_CC = {   /* 돈 · 입국 신고(어라운드툴 가이드로 확인한 것만) · 콘센트 */
  jp: [{ ko: '엔화', en: 'yen', zh: '日元', ja: '円' }, 'Visit Japan Web', 'A · 100V'],
  tw: [{ ko: '대만달러', en: 'New Taiwan dollars', zh: '新台币', ja: '台湾ドル' }, 'TWAC', 'A · 110V'],
  cn: [{ ko: '위안화', en: 'yuan', zh: '人民币', ja: '人民元' }, '', 'A·I · 220V'],
  hk: [{ ko: '홍콩달러', en: 'Hong Kong dollars', zh: '港币', ja: '香港ドル' }, '', 'G · 220V'],
  mo: [{ ko: '파타카·홍콩달러', en: 'patacas or HK dollars', zh: '澳门元·港币', ja: 'パタカ・香港ドル' }, '', 'G · 220V'],
  vn: [{ ko: '베트남 동', en: 'Vietnamese dong', zh: '越南盾', ja: 'ドン' }, '', 'A·C · 220V'],
  th: [{ ko: '태국 밧', en: 'Thai baht', zh: '泰铢', ja: 'バーツ' }, 'TDAC', 'A·C · 230V'],
  kh: [{ ko: '미국 달러', en: 'US dollars', zh: '美元', ja: '米ドル' }, '', 'A·C·G · 230V'],
  la: [{ ko: '라오스 킵', en: 'Lao kip', zh: '老挝基普', ja: 'キープ' }, '', 'A·C · 230V'],
  ph: [{ ko: '필리핀 페소', en: 'Philippine pesos', zh: '菲律宾比索', ja: 'フィリピンペソ' }, 'eTravel', 'A·B · 220V'],
  sg: [{ ko: '싱가포르달러', en: 'Singapore dollars', zh: '新加坡元', ja: 'シンガポールドル' }, 'SG Arrival Card', 'G · 230V'],
  my: [{ ko: '링깃', en: 'ringgit', zh: '林吉特', ja: 'リンギット' }, 'MDAC', 'G · 240V'],
  id: [{ ko: '루피아', en: 'rupiah', zh: '印尼盾', ja: 'ルピア' }, 'All Indonesia', 'C·F · 230V'],
  gu: [{ ko: '미국 달러', en: 'US dollars', zh: '美元', ja: '米ドル' }, 'ESTA · ETA', 'A·B · 110V'],
  mp: [{ ko: '미국 달러', en: 'US dollars', zh: '美元', ja: '米ドル' }, 'ESTA · ETA', 'A·B · 110V']
};
/* 12-25 K63 나라별 입국 안내 글(있는 나라만, 글이 한국어라 한국어 화면에만) */
const PX_GUIDE = { jp: 'guide-visit-japan-web', tw: 'guide-taiwan-online-arrival-card', cn: 'guide-china-arrival-card', th: 'guide-thailand-digital-arrival-card', sg: 'guide-singapore-sg-arrival-card', my: 'guide-malaysia-mdac', ph: 'guide-philippines-etravel', vn: 'guide-vietnam-evisa', gu: 'guide-us-esta-application', mp: 'guide-saipan-entry' };
const PX_T = {
  ko: { cash: m => `${m} · 해외 결제 카드`, entry: f => `입국 조건 확인 (${f})`, plug: p => `어댑터 (${p.replace(/ · /g, '형 · ')})`, win: '두꺼운 겉옷 · 장갑 · 핫팩', mid: '얇은 겉옷 · 우산', sum: '자외선 차단제 · 우산 · 여벌 옷', cool: '긴팔 겉옷 · 우산', hot: '자외선 차단제 · 모자 · 얇은 겉옷', bug: '모기 기피제', swim: '수영복 · 방수팩', spa: '작은 수건 · 머리끈 (온천)', walk: '미끄럽지 않은 운동화 · 물', ice: '아이젠 · 등산화 (겨울 산길)', ski: '방수 장갑 · 고글', temple: '어깨·무릎 가리는 옷 (사원)', boat: '멀미약 (배)', pass: '여권', kentry: '한국 입국 조건 확인 (K-ETA)', kplug: '어댑터 (C·F형 · 220V)' },
  en: { cash: m => `Cash in ${m} · overseas card`, entry: f => `Entry rules (${f})`, plug: p => `Plug adapter (${p})`, win: 'Heavy coat · gloves · heat packs', mid: 'Light jacket · umbrella', sum: 'Sunscreen · umbrella · spare clothes', cool: 'Long-sleeved jacket · umbrella', hot: 'Sunscreen · hat · light layer', bug: 'Mosquito repellent', swim: 'Swimwear · waterproof pouch', spa: 'Small towel · hair tie (hot spring)', walk: 'Non-slip shoes · water', ice: 'Ice cleats · hiking boots (winter trails)', ski: 'Waterproof gloves · goggles', temple: 'Clothes covering shoulders and knees (temples)', boat: 'Motion sickness medicine (boat)', pass: 'Passport', kentry: 'Korea entry rules (K-ETA)', kplug: 'Plug adapter (C·F · 220V)' },
  zh: { cash: m => `${m} · 境外支付卡`, entry: f => `确认入境条件（${f}）`, plug: p => `转换插头（${p}）`, win: '厚外套 · 手套 · 暖宝宝', mid: '薄外套 · 雨伞', sum: '防晒霜 · 雨伞 · 换洗衣物', cool: '长袖外套 · 雨伞', hot: '防晒霜 · 帽子 · 薄外套', bug: '驱蚊液', swim: '泳衣 · 防水袋', spa: '小毛巾 · 发圈（温泉）', walk: '防滑运动鞋 · 水', ice: '冰爪 · 登山鞋（冬季山路）', ski: '防水手套 · 护目镜', temple: '遮住肩膀和膝盖的衣服（寺庙）', boat: '晕船药（乘船）', pass: '护照', kentry: '确认韩国入境条件（K-ETA）', kplug: '转换插头（C·F · 220V）' },
  ja: { cash: m => `${m}・海外で使えるカード`, entry: f => `入国条件の確認（${f}）`, plug: p => `変換プラグ（${p}）`, win: '厚手の上着・手袋・カイロ', mid: '薄手の上着・傘', sum: '日焼け止め・傘・着替え', cool: '長袖の上着・傘', hot: '日焼け止め・帽子・薄手の上着', bug: '虫よけ', swim: '水着・防水ポーチ', spa: '小さめのタオル・ヘアゴム（温泉）', walk: '滑りにくい靴・水', ice: 'アイゼン・登山靴（冬の山道）', ski: '防水手袋・ゴーグル', temple: '肩と膝が隠れる服（寺院）', boat: '酔い止め（船）', pass: 'パスポート', kentry: '韓国の入国条件の確認（K-ETA）', kplug: '変換プラグ（C・F · 220V）' }
};
const PX_WARM = new Set(['vn', 'th', 'kh', 'la', 'ph', 'sg', 'my', 'id', 'gu', 'mp']), PX_MILD = new Set(['okinawa', 'miyakojima', 'kaohsiung', 'tainan', 'kenting', 'hongkong', 'macau', 'taipei', 'taichung', 'hualien', 'yilan', 'xiamen', 'kunming', 'guilin']), PX_NVN = new Set(['hanoi', 'sapa', 'hagiang', 'hue', 'danang']);
const pxRegs = () => { const R = S.plan ? [...new Set(S.plan.days.map(d => d.r))] : savedRegions(); return R.length ? R : S.ui.r && REGIONS[S.ui.r] ? [S.ui.r] : []; };
function pxSeason(R) {   /* 날짜를 아직 안 정했으면 계절은 말하지 않는다 */
  const ccs = R.map(r => REGIONS[r].cc), warm = ccs.length && ccs.every(c => PX_WARM.has(c)), m = noDate(S.trip) ? 0 : +String(S.plan ? S.plan.days[0].date : S.trip.start).slice(5, 7);
  if (!m) return warm ? 'hot' : '';
  const cold = m === 12 || m <= 2;
  if (cold && R.some(r => PX_NVN.has(r))) return 'cool';
  if (warm) return 'hot';
  if (cold) return R.length && R.every(r => PX_MILD.has(r)) ? 'cool' : 'win';
  return m >= 6 && m <= 9 ? 'sum' : 'mid';
}
function pxItems(base, ov) {
  const x = PX_T[S.lang] || PX_T.en, R = pxRegs(), sea = pxSeason(R), visit = !ov && tripKind() === 'visit';
  const set = (k, t) => { const i = base.find(q => q.k === k); if (i) i.t = t; };
  if (ov) {
    const cs = [...new Set(R.map(r => REGIONS[r].cc).concat(R.length ? [] : tripAir().cc))], cc = cs.map(c => PX_CC[c]).filter(Boolean), one = i => [...new Set(cc.map(c => i ? c[i] : c[0][S.lang] || c[0].en).filter(Boolean))];
    { const G = cs.filter(c => PX_GUIDE[c]), i = base.find(q => q.k === 'o2'); if (i && G.length && S.lang === 'ko') i.u = G.slice(0, 3).map(c => [G.length > 1 ? countryName(c) : '안내 ›', `/${PX_GUIDE[c]}.html`]); }
    if (cc.length) { set('o3', x.cash(one(0).join(' · '))); if (one(1).length) set('o2', x.entry(one(1).join(' · '))); set('o6', x.plug(one(2).join(' / '))); }
  } else {
    if (visit) { set('k0', x.pass); base.splice(1, 0, { k: 'x-kentry', t: x.kentry }, { k: 'x-kplug', t: x.kplug }); }
    if (sea) set('k4', x[sea]);
    if (S.plan && S.plan.days.length === 1) { const i = base.findIndex(q => q.k === 'k3'); if (i >= 0) base.splice(i, 1); }   /* 당일 여행에는 숙소가 없다 */
  }
  const add = [], P = (S.plan ? S.plan.days.flatMap(d => (d.items || []).map(i => i.id)) : S.saved).concat(S.saved).map(id => PBY[id]).filter(Boolean), has = (re, c) => P.some(p => (!c || c.includes(p.c)) && re.test(p.n.ko + ' ' + p.d.ko));
  if (ov && sea) add.push(sea);
  const warmSea = sea === 'hot' || sea === 'sum';
  if (has(/스키|눈썰매/, ['fun', 'nature'])) add.push('ski');
  if (has(/온천|스파/, ['fun', 'nature', 'night'])) add.push('spa');
  if (has(/워터파크|스노클링|호핑|다이빙|물놀이/, ['fun', 'nature']) || (warmSea && has(/해변|해수욕장|비치|바다 수영/, ['nature', 'fun']))) add.push('swim');
  if (has(/등산|트레킹|국립공원|산길|정상|탐방로|둘레길|눈꽃|향적봉|산행/, ['nature'])) add.push(sea === 'win' && !ov ? 'ice' : 'walk');
  if (R.some(r => ['th', 'kh', 'la', 'vn', 'id'].includes(REGIONS[r].cc)) && has(/사원|왓 |파고다/, ['palace'])) add.push('temple');
  if (R.includes('ulleungdo') || has(/여객선|페리|배로|배 타|유람선|호핑/)) add.push('boat');
  if (sea === 'hot') add.push('bug');
  return base.concat([...new Set(add)].slice(0, 5).map(k => ({ k: 'x-' + k, t: x[k] })));
}

/* 추천 특산물 */
let SPC = null, SPC_W = null;
function spcLoad() { if (!SPC_W) SPC_W = fetch('/klink/specialty.json?v=' + window.__SPCV__).then(r => r.ok ? r.json() : {}).catch(() => { SPC_W = null; return {}; }).then(j => { if (SPC_W) SPC = j; if (SPC && document.querySelector('.k-chk')) renderPanel(); }); return SPC_W; }
const SPC_T = { ko: ['이 지역 추천 특산물', '현지에서', '고기·햄·생과일은 한국에 가져올 수 없어요.', '반입 금지 품목 보기', '가까운 시장', '담기', '일정에 있음'], en: ['Local specialties', 'Eat there', 'Meat, ham and fresh fruit cannot be brought into Korea.', '', 'Nearby market', 'Add', 'In your plan'], zh: ['当地推荐特产', '当地品尝', '肉类、火腿和新鲜水果不能带入韩国。', '', '附近市场', '加入', '已在行程中'], ja: ['この地域のおすすめ特産品', '現地で', '肉・ハム・生の果物は韓国に持ち込めません。', '', '近くの市場', '追加', '日程にあります'] };
function spcCard() {
  if (!SPC) { spcLoad(); return ''; }
  const R = pxRegs().filter(r => SPC[r]), t = SPC_T[S.lang] || SPC_T.en, li = { ko: 0, en: 1, zh: 2, ja: 3 }[S.lang]; if (!R.length) return '';
  const nm = L => L.map(x => `<i>${esc(x[li == null ? 1 : li])}</i>`).join(', ');
  const inP = new Set(S.plan ? S.plan.days.flatMap(d => d.stops.map(s => s.id)) : S.saved), can = !(S.plan && S.plan.fixed);
  const mk = r => { const p = spcMarket(r); if (!p) return ''; const on = inP.has(p.id);
    return `<div class="k-sp-m"><button type="button" data-act="place" data-v="${p.id}"><small>${esc(t[4])}</small><em>${esc(pn(p.id))}</em></button>${on ? `<span class="on">${ICONS.check}${esc(t[6])}</span>` : can ? `<button type="button" class="add" data-act="spcAdd" data-v="${p.id}">＋ ${esc(t[5])}</button>` : ''}</div>`; };
  return `<div class="sec"><h3>${esc(t[0])}</h3></div><ul class="k-sp">${R.map(r => { const [a, b] = SPC[r]; return `<li><b>${esc(rn(r))}</b><span>${nm(a)}${b.length ? `<small>${esc(t[1])}: ${nm(b)}</small>` : ''}</span></li>${mk(r) ? `<li class="m">${mk(r)}</li>` : ''}`; }).join('')}</ul>${R.some(isOv) ? `<p class="k-sp-w">${esc(t[2])}${t[3] ? ` <a href="/guide-korea-entry-meat-fruit-quarantine.html" target="_blank" rel="noopener">${esc(t[3])}</a>` : ''}</p>` : ''}`;
}
/* 12-25 K62: K링크에 이미 있는 그 지역 시장 한 곳. 그 시장에서 특산물을 판다고는 적지 않는다 */
function spcMarket(r) { const L = PLACES.filter(p => p.r === r && !p.shop && !p.my && !p.na && /시장|장터/.test(p.n.ko) && !/야시장|광장/.test(p.n.ko)); return L.find(p => !p.far && /시장$/.test(p.n.ko) && !/수산/.test(p.n.ko)) || L.find(p => !p.far && !/수산/.test(p.n.ko)) || L.find(p => !p.far) || null; }
ACT.spcAdd = id => { const P = S.plan, r = PBY[id].r; track('klink_spc_market', { region: r });
  if (!P) { if (!S.saved.includes(id)) S.saved.push(id); persist(); toast(PICK_T[S.lang] ? PICK_T[S.lang][1] : 'Saved'); renderPanel(); return; }
  let i = -1; P.days.forEach((d, k) => { if (d.r === r && (i < 0 || openOn(PBY[id], d.date))) i = k; }); if (i < 0) i = P.days.length - 1;   /* 그 지역 마지막 날(쉬는 날이면 앞날) */
  const back = undoSnap(), fresh = P.sig === planSig(); Plan.add(id, i); if (!S.saved.includes(id)) S.saved.push(id); if (fresh) P.sig = planSig(); persist(); renderPanel(); if (isDesk()) renderStage(); undoBar(T.addedDay(i + 1), back); };
/* ui_shell.js 의 길찾기·구역 버튼 */
ACT.navPick = (id, el) => openMenu(el, navUrls(PBY[id]).map(x => ({ icon: 'pin', label: esc(x.l), fn: () => { track('klink_nav', { app: x.k, from: 'dock' }); window.open(x.u, '_blank', 'noopener'); } })));
ACT.zoneAll = r => { S.ui.zAll = r; renderPanel(); };
ACT.zoneRest = r => { S.ui.zx = S.ui.zx === r ? '' : r; renderPanel(); const e = document.querySelector('.k-fchips'); if (S.ui.zx && e && e.previousElementSibling) e.previousElementSibling.scrollIntoView({ block: 'center' }); };
