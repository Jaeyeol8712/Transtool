'use strict';
/* 2026-12-23 대표 컨펌 K12·K13·K15: 장소 요금 한 줄, 조건으로 고르기, 외국어 화면의 사실 번역 */
const KOFF = () => S.lang !== 'ko';
const DT_L = {
  ko: { fee: '입장료', price: '가격', stay: '머무는 시간', when: '추천 시간', tips: '즐기는 꿀팁', near: '주변 추천 여행지', km: d => `약\u00a0${d}km`, free: '무료', any: '언제나', am: '오전', eve: '해 질 무렵', night: '밤', none: '조건에 맞는 곳이 없어요' },
  en: { fee: 'Admission', price: 'Price', stay: 'Time needed', when: 'Best time', tips: 'Good to know', near: 'Nearby', km: d => `about\u00a0${d}km`, free: 'Free', any: 'Any time', am: 'Morning', eve: 'Around sunset', night: 'Night', none: 'No places match' },
  zh: { fee: '门票', price: '价格', stay: '停留时间', when: '推荐时间', tips: '实用提示', near: '附近景点', km: d => `约\u00a0${d}km`, free: '免费', any: '随时', am: '上午', eve: '日落时分', night: '夜晚', none: '没有符合条件的地点' },
  ja: { fee: '入場料', price: '料金', stay: '所要時間', when: 'おすすめの時間', tips: '楽しむコツ', near: '近くのスポット', km: d => `約\u00a0${d}km`, free: '無料', any: 'いつでも', am: '午前', eve: '日没ごろ', night: '夜', none: '条件に合う場所がありません' }
};
const DL = () => DT_L[S.lang] || DT_L.en;
const FACT_CHECK = { en: 'Check before you go', zh: '请在出发前确认', ja: '訪問前に確認' };
/* 예산 화면 말 */
const BT_L = {
  ko: { cats: null, over: v => `${v} 넘어요`, left: '남은 돈', overT: '예산보다', chg: '예산 바꾸기', set: '예산 정하기', of: (b, u, d) => `예산 ${b} 중 약 ${u}${d ? ` · 하루 ${d}씩 남아요` : ''}`, est: n => `${n}명 예상 경비`, about: v => `약 ${v}`, none: '아직 비어 있어요', one: (v, m) => `1인 ${m ? '경비 ' : ''}${v}`, add: '+ 넣기', far: '오가는 교통', blank: n => `${n}개 비어 있음`, addE: '+ 경비 추가', all: n => `전체 항목 ${n}개`, warn: '예상값이라 실제와 다를 수 있어요', more: '자세히', unk: n => `${n}곳은 요금 모름` },
  en: { cats: { move: 'Transport', food: 'Food', cafe: 'Coffee & snacks', ticket: 'Admission', stay: 'Stay', shop: 'Shopping', etc: 'Other' }, over: v => `${v} over`, left: 'Left', overT: 'Over budget', chg: 'Change budget', set: 'Set budget', of: (b, u, d) => `About ${u} of ${b}${d ? ` · ${d} left per day` : ''}`, est: n => `Estimate for ${n}`, about: v => `~${v}`, none: 'Nothing yet', one: v => `${v} each`, add: '+ Add', far: 'Getting there', blank: n => `${n} empty`, addE: '+ Add expense', all: n => `All ${n} items`, warn: 'Estimates may differ from actual costs', more: 'Details', unk: n => `${n} unknown` },
  zh: { cats: { move: '交通', food: '餐饮', cafe: '咖啡·小吃', ticket: '门票', stay: '住宿', shop: '购物', etc: '其他' }, over: v => `超出 ${v}`, left: '剩余', overT: '超出预算', chg: '更改预算', set: '设置预算', of: (b, u, d) => `预算 ${b}，已用约 ${u}${d ? ` · 每天剩 ${d}` : ''}`, est: n => `${n}人预计费用`, about: v => `约 ${v}`, none: '还没有内容', one: v => `每人 ${v}`, add: '+ 填写', far: '往返交通', blank: n => `${n}项未填`, addE: '+ 添加费用', all: n => `全部 ${n} 项`, warn: '为预估值，可能与实际不同', more: '详情', unk: n => `${n}处费用未知` },
  ja: { cats: { move: '交通', food: '食費', cafe: 'カフェ・軽食', ticket: '入場料', stay: '宿', shop: '買い物', etc: 'その他' }, over: v => `${v} 超過`, left: '残り', overT: '予算オーバー', chg: '予算を変更', set: '予算を決める', of: (b, u, d) => `予算 ${b} のうち約 ${u}${d ? ` · 1日 ${d} 残り` : ''}`, est: n => `${n}人の予想費用`, about: v => `約 ${v}`, none: 'まだありません', one: v => `1人 ${v}`, add: '+ 入力', far: '往復の交通', blank: n => `${n}件 未入力`, addE: '+ 費用を追加', all: n => `全 ${n} 件`, warn: '予想値のため実際と異なる場合があります', more: '詳しく', unk: n => `${n}か所は料金不明` }
};
const XT_L = {
  ko: { eT: '항목 고치기', aT: '항목 추가', eS: '일정으로 미리 넣은 예상 금액이에요. 실제 쓴 금액으로 고쳐 주세요.', aS: '교통비·식비·커피처럼 쓸 돈이나 쓴 돈을 적어요', ph: '금액 (비워 둬도 돼요)', won: '원', clr: '지우기', when: '언제', whole: '여행 전체 (예: 왕복 교통)', what: '내용', wph: '예: KTX 왕복, 황리단길 카페', sv: '고친 내용 저장', ad: '추가', del: '이 항목 지우기', big: '금액이 너무 커요', need: '금액이나 내용을 넣어 주세요', okE: '고쳤어요', okA: '추가했어요', okD: '지웠어요', lT: '여행 경비 항목', lS: '눌러서 금액을 고치거나 지워요', tot: (v, n, o) => `모두 약 ${v}원${n > 1 ? ` · ${n}명이 나누면 1인 약 ${o}원` : ''}`, w0: '여행 전체', fix: '고침', self: '금액 직접 입력', est: '예상', put: '금액 넣기', no: '항목 없음', plus: '+ 추가', back: '지운 예상 항목 되살리기' },
  en: { eT: 'Edit expense', aT: 'Add expense', eS: 'This is an estimate from your plan. Replace it with what you actually spend.', aS: 'Note what you will spend or have spent', ph: 'Amount (optional)', won: 'KRW', clr: 'Clear', when: 'When', whole: 'Whole trip', what: 'Note', wph: 'e.g. train tickets', sv: 'Save', ad: 'Add', del: 'Delete this item', big: 'Amount is too large', need: 'Enter an amount or a note', okE: 'Saved', okA: 'Added', okD: 'Deleted', lT: 'Expenses', lS: 'Tap an item to edit or delete', tot: (v, n, o) => `Total ~₩${v}${n > 1 ? ` · ~₩${o} each` : ''}`, w0: 'Whole trip', fix: 'edited', self: 'enter amount', est: 'estimate', put: 'Add amount', no: 'No items', plus: '+ Add', back: 'Restore deleted estimates' },
  zh: { eT: '修改费用', aT: '添加费用', eS: '这是根据行程预填的金额，请改为实际花费。', aS: '记录要花或已花的费用', ph: '金额（可留空）', won: '韩元', clr: '清除', when: '日期', whole: '整个行程', what: '内容', wph: '例：往返车票', sv: '保存', ad: '添加', del: '删除此项', big: '金额过大', need: '请输入金额或内容', okE: '已保存', okA: '已添加', okD: '已删除', lT: '旅行费用', lS: '点击可修改或删除', tot: (v, n, o) => `共约 ₩${v}${n > 1 ? ` · 每人约 ₩${o}` : ''}`, w0: '整个行程', fix: '已修改', self: '请输入金额', est: '预估', put: '填写金额', no: '暂无', plus: '+ 添加', back: '恢复已删除的预估项' },
  ja: { eT: '費用を直す', aT: '費用を追加', eS: '日程から入れた予想額です。実際の金額に直してください。', aS: '使う予定・使った費用を入れます', ph: '金額（空欄でも可）', won: 'ウォン', clr: '消去', when: 'いつ', whole: '旅行全体', what: '内容', wph: '例：往復の切符', sv: '保存', ad: '追加', del: 'この項目を削除', big: '金額が大きすぎます', need: '金額か内容を入れてください', okE: '保存しました', okA: '追加しました', okD: '削除しました', lT: '旅行の費用', lS: 'タップして直す・消す', tot: (v, n, o) => `合計 約₩${v}${n > 1 ? ` · 1人 約₩${o}` : ''}`, w0: '旅行全体', fix: '修正済み', self: '金額を入力', est: '予想', put: '金額を入れる', no: '項目なし', plus: '+ 追加', back: '消した予想項目を戻す' }
};
const XT = () => XT_L[S.lang] || XT_L.en;
const BT = () => BT_L[S.lang] || BT_L.en, catL = k => (BT().cats && BT().cats[k]) || (EXP_CATS.find(x => x[0] === k) || ['', '기타'])[1];
/* 자주 나오는 말을 긴 것부터 바꾼다. 하나라도 한국어가 남으면 옮기지 않고 짧은 안내로 바꾼다(잘못 옮기지 않게) */
const FACT_W = [
  ['언제나 · 비 오는 날에도 좋음', 'Any time, good on rainy days', '随时，雨天也合适', 'いつでも（雨の日も可）'], ['비 오는 날에도 좋음', 'good on rainy days', '雨天也合适', '雨の日も可'],
  ['유료 (방문 전 확인)', 'Paid (check before you go)', '收费（请提前确认）', '有料（訪問前に確認）'], ['방문 전 공식 안내 확인', 'Check official info first', '请查看官方信息', '公式案内を確認'], ['방문 전 확인', 'Check before you go', '请提前确认', '訪問前に確認'],
  ['상시 개방', 'Open 24 hours', '全天开放', '常時開放'], ['연중무휴', 'open every day', '全年无休', '年中無休'], ['입장 마감', 'last entry', '最晚入场', '最終入場'],
  ['가게마다 다름', 'Varies by shop', '各店不同', '店により異なる'], ['점포마다 다름', 'Varies by shop', '各店不同', '店により異なる'], ['시설마다 다름', 'Varies by facility', '各设施不同', '施設により異なる'],
  ['섬 입장 무료', 'Island free', '上岛免费', '島への入場無料'], ['여객선 별도', 'ferry extra', '船票另计', '船代別'], ['배 요금 별도', 'ferry extra', '船票另计', '船代別'], ['입장 무료', 'Free entry', '免费入场', '入場無料'], ['둘러보기 무료', 'Free to look around', '免费参观', '見学無料'], ['거리 무료', 'Free', '免费', '無料'], ['해변 무료', 'Free', '免费', '無料'], ['참배 무료', 'Free', '免费参拜', '参拝無料'], ['경내 무료', 'Grounds free', '院内免费', '境内無料'], ['통행 무료', 'Free', '免费', '無料'],
  ['주차 무료', 'free parking', '免费停车', '駐車無料'], ['주차 가능', 'parking available', '可停车', '駐車可'], ['주차 별도', 'parking extra', '停车另计', '駐車別'], ['음식값 별도', 'food extra', '餐饮另计', '飲食代別'], ['식사비 별도', 'food extra', '餐饮另计', '飲食代別'], ['물건값 별도', 'shopping extra', '购物另计', '買い物代別'], ['체험비 별도', 'activities extra', '体验另计', '体験料別'], ['먹거리 값 별도', 'food extra', '餐饮另计', '飲食代別'], ['먹거리 비용 별도', 'food extra', '餐饮另计', '飲食代別'],
  ['이른 아침', 'early morning', '清晨', '早朝'], ['오전 일찍', 'early morning', '清晨', '午前の早い時間'], ['해 질 무렵', 'around sunset', '日落时分', '日没ごろ'], ['해 질 녘', 'around sunset', '日落时分', '日没ごろ'], ['해 뜰 무렵', 'around sunrise', '日出时分', '日の出ごろ'], ['해 진 뒤', 'after dark', '天黑后', '日没後'], ['비 오는 날', 'rainy days', '雨天', '雨の日'], ['맑은 날', 'clear days', '晴天', '晴れた日'], ['맑은 낮', 'clear daytime', '晴朗白天', '晴れた昼'], ['언제든', 'any time', '随时', 'いつでも'], ['언제나', 'any time', '随时', 'いつでも'],
  ['평일', 'weekdays', '平日', '平日'], ['주말', 'weekends', '周末', '週末'], ['오전', 'morning', '上午', '午前'], ['오후', 'afternoon', '下午', '午後'], ['아침', 'morning', '早晨', '朝'], ['점심', 'lunchtime', '午餐时间', '昼食どき'], ['저녁', 'evening', '傍晚', '夕方'], ['야경', 'night view', '夜景', '夜景'], ['또는', 'or', '或', 'または'],
  ['반나절', 'half a day', '半天', '半日'], ['하루', 'a full day', '一整天', '1日'], ['봄', 'spring', '春季', '春'], ['여름', 'summer', '夏季', '夏'], ['가을', 'autumn', '秋季', '秋'], ['겨울', 'winter', '冬季', '冬'], ['건기', 'dry season', '旱季', '乾季'], ['설경', 'snow', '雪景', '雪景色'],
  ['어른', 'adult', '成人', '大人'], ['성인', 'adult', '成人', '大人'], ['대인', 'adult', '成人', '大人'], ['일반', 'adult', '成人', '一般'], ['청소년', 'teen', '青少年', '中高生'], ['어린이', 'child', '儿童', '子ども'], ['왕복', 'round trip', '往返', '往復'], ['편도', 'one way', '单程', '片道'], ['무료', 'Free', '免费', '無料'], ['유료', 'Paid', '收费', '有料'], ['상시', 'Always open', '全天', '常時'], ['낮', 'daytime', '白天', '昼'], ['밤', 'night', '夜晚', '夜']
];
const MON_EN = ['', 'Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
const FREE_RX = /^(?:입장 |해변 (?:이용 )?|거리 |절터 |경내 |관람 |둘러보기 |참배 |통행 |산책 |골목 산책 |공원 |외관 |전시 |상설전시 )?무료|^입장료 없음/;
function factTr(v, kind) {
  let s = String(v || '').trim(); if (!KOFF() || !/[가-힣]/.test(s)) return s;
  const L = S.lang, j = { en: 1, zh: 2, ja: 3 }[L] || 1;
  if (kind === 'fee') s = s.replace(/\s*\([^)]*기준\)/g, '');
  s = s.replace(/약 ?(\d)/g, (_, d) => (j === 1 ? '~' : j === 2 ? '约' : '約') + d)
    .replace(/([\d,]+)원/g, (_, n) => j === 1 ? '₩' + n : n + (j === 2 ? '韩元' : 'ウォン')).replace(/([\d,]+)엔/g, (_, n) => j === 1 ? '¥' + n : n + (j === 2 ? '日元' : '円')).replace(/([\d,]+)페소/g, (_, n) => '₱' + n).replace(/([\d,]+)(?:밧|바트)/g, (_, n) => '฿' + n)
    .replace(/(\d+(?:\.\d+)?)시간 (\d+)분/g, (_, h, m) => j === 1 ? `${h} hr ${m} min` : j === 2 ? `${h}小时${m}分钟` : `${h}時間${m}分`).replace(/(\d+(?:\.\d+)?)시간/g, (_, h) => j === 1 ? `${h} hr` : h + (j === 2 ? '小时' : '時間')).replace(/(\d+)분/g, (_, m) => j === 1 ? `${m} min` : m + (j === 2 ? '分钟' : '分'))
    .replace(/(\d+)~(\d+)월/g, (_, a, b) => j === 1 ? MON_EN[a] + '–' + MON_EN[b] : `${a}~${b}月`)
    .replace(/((?:월|화|수|목|금|토|일)요일)(?:·|, )?/g, (m, d) => { const k = '월화수목금토일'.indexOf(d[0]); return (j === 1 ? ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'][k] : j === 2 ? '周' + '一二三四五六日'[k] : '月火水木金土日'[k] + '曜') + (m.length > 3 ? ', ' : ''); }).replace(/,? 휴무|,? 휴관/g, j === 1 ? ' closed' : j === 2 ? '休息' : '休み');
  FACT_W.forEach(w => { if (s.includes(w[0])) s = s.split(w[0]).join(w[j]); });
  if (!/[가-힣]/.test(s)) return j === 1 ? s.charAt(0).toUpperCase() + s.slice(1) : s;
  if (kind === 'stay') return '';
  if (kind === 'fee' && FREE_RX.test(v) && !/별도|유료/.test(v)) return DL().free;
  return FACT_CHECK[L] || FACT_CHECK.en;
}
/* 2026-12-24 맛집 영업시간: '월~금 11:00~15:00 · 일 휴무' 꼴만 옮긴다. 한국어가 남으면 짧은 안내로 */
function shopHours(p) {
  const h = String((((spotOf(p.id).s || {}).facts || {}).hours) || ''); if (!h) return !SPOT_DONE[p.r] ? '' : S.lang === 'ko' ? '영업시간 확인 필요' : FACT_CHECK[S.lang] || FACT_CHECK.en;
  if (!KOFF()) return h;
  const j = { en: 0, zh: 1, ja: 2 }[S.lang] || 0, D7 = [['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'], ['周日', '周一', '周二', '周三', '周四', '周五', '周六'], ['日', '月', '火', '水', '木', '金', '土']][j];
  const W = [['첫째·셋째 월요일', '1st & 3rd Mon', '第一、三个周一', '第1・3月曜'], ['첫째 월요일', '1st Mon', '第一个周一', '第1月曜'], ['매일', 'Daily', '每天', '毎日'], ['쉬는 시간', 'break', '休息', '休憩'], ['24시간', '24 hours', '24小时', '24時間'], [' 휴무', ' closed', ' 休息', ' 休み']];
  let s = h.replace(/ \((?:첫째 주|쉬는 날)[^)]*\)/g, ''); W.forEach(w => { s = s.split(w[0]).join(w[j + 1]); });
  s = s.replace(/(\d\d:\d\d)까지/g, (_, t) => j === 0 ? 'until ' + t : j === 1 ? '至' + t : t + 'まで').replace(/[일월화수목금토](?=[~·, ]|$)/g, d => D7['일월화수목금토'.indexOf(d)]);
  return /[가-힣]/.test(s) ? FACT_CHECK[S.lang] || FACT_CHECK.en : s;
}
/* 요금: 공식 안내 글 → 확인된 값 → 모르면 빈칸. est(확인 전)인데 0원이면 무료가 아니라 '모름'이다 */
function feeOf(p) {
  const sp = spotOf(p.id).s, f = sp && sp.facts && sp.facts.fee;
  const unk = f && !FREE_RX.test(f) && /^확인 필요|방문 전 확인|안내 없음|표기 없음/.test(f), v = f && !unk ? f : p.fee || f;   /* 2026-12-24 K43: 명소 안내에 요금이 없으면 따로 확인한 요금(places.json fee)을 쓴다 */
  if (v) { const free = FREE_RX.test(v); return { free, known: free || v === p.fee || !unk, t: v }; }
  if (p.cost > 0) return { free: false, known: true, t: `약 ${p.cost.toLocaleString()}원` };
  if (p.cost === 0 && !p.est) return { free: true, known: true, t: '무료' };
  return { free: false, known: false, t: '' };
}
const FEE_RX = /(?:(어른|성인|일반|대인)[^\d,·]{0,8}?)?((?:RM|NT\$|HK\$|S\$|MOP|PHP|USD|₱|\$) ?\d[\d,]*|\d[\d,]*(?:원|엔|페소|밧|바트|위안|동(?=[\s·,(]|$)|루피아|킵|달러|유로|링깃))/;
const feeShort = p => { if (p.my || ['food', 'cafe', 'shop'].includes(p.c)) return ''; const f = feeOf(p); if (!f.known) return ''; if (f.free) return DL().free;
  const m = FEE_RX.exec(String(f.t).replace(/\([^)]*\)/g, '')); if (!m) return '';
  const t = `${m[1] ? m[1] + ' ' : ''}${/약 ?$/.test(m.input.slice(0, m.index + m[0].length - m[2].length)) ? '약 ' : ''}${m[2].trim().replace(/,$/, '')}`, o = KOFF() ? factTr(t, 'fee') : t; return o.length > 18 || o === FACT_CHECK[S.lang] ? '' : o.replace(/ /g, '\u00a0'); };
/* 조건: 무료(확인된 곳만) · 비 오는 날(실내) · 밤 */
const INDOOR = /박물관|미술관|기념관|과학관|아쿠아|수족관|도서관|체험관|문학관|역사관|문화관|전시관|전시장|홍보관|뮤지엄|갤러리|백화점|쇼핑몰|이온몰|면세|실내|온천|스파|찜질|지하상가|극장|공연장|동굴|온실|키즈|천문|스타필드|코엑스|돈키호테|신세계|현대 ?서울|터미널 21|센트럴월드|몰$| 몰 /;
const COND = {
  free: p => !['food', 'cafe', 'shop'].includes(p.c) && feeOf(p).free,
  rain: p => p.c === 'cafe' || INDOOR.test((p.n && p.n.ko) || '') || /비 오는 날/.test(((spotOf(p.id).s || {}).facts || {}).when || ''),
  night: p => p.c === 'night' || p.best === 'night' || p.best === 'eve' || /야시장|야경/.test((p.n && p.n.ko) || '')
};
const condList = () => Array.isArray(S.ui.cond) ? S.ui.cond.filter(k => COND[k]) : [];
const condOk = p => condList().every(k => COND[k](p));
/* 2026-12-25 대표 '누구나 알 수 있는 5개 정도, 6개는 넘기지 말자': 목록과 지도가 같은 여섯 개를 쓴다. 종류 8가지는 볼거리·맛집 둘로 묶었다 */
const isEat = p => p.c === 'food' || p.c === 'cafe', fltKind = () => ['see', 'eat'].includes(S.ui.filter) ? S.ui.filter : 'all';
const kindOk = p => { const f = fltKind(); return f === 'all' || (f === 'eat') === isEat(p); };
const PICK6_T = { ko: ['전체', '볼거리', '맛집', '무료', '비 오는 날', '밤에 좋은 곳'], en: ['All', 'Sights', 'Food', 'Free', 'Rainy day', 'Night'], zh: ['全部', '景点', '美食', '免费', '雨天', '夜晚'], ja: ['すべて', '見どころ', 'グルメ', '無料', '雨の日', '夜'] };
const pick6On = k => k === 'all' ? fltKind() === 'all' && !condList().length : COND[k] ? condList().includes(k) : fltKind() === k;
function pick6(base) { const t = PICK6_T[S.lang] || PICK6_T.en;
  return ['all', 'see', 'eat', 'free', 'rain', 'night'].map((k, i) => ({ k, t: t[i], n: base.filter(COND[k] || (p => k === 'all' || (k === 'eat') === isEat(p))).length, on: pick6On(k) })).filter(x => x.n || x.on); }
ACT.pick6 = k => {
  const was = pick6On(k), base = PLACES.filter(p => p.r === S.ui.r && (S.ui.lvl !== 'district' || p.dist === S.ui.d));
  if (k === 'all') { S.ui.filter = 'all'; S.ui.cond = []; }
  else if (COND[k]) { S.ui.cond = was ? condList().filter(x => x !== k) : condList().concat(k); if (!was && !base.some(p => kindOk(p) && condOk(p))) { S.ui.filter = 'all'; S.ui.cond = [k]; } }
  else { S.ui.filter = was ? 'all' : k; if (!was && !base.some(p => kindOk(p) && condOk(p))) S.ui.cond = []; }   /* 함께 고르면 남는 곳이 없을 때는 방금 고른 것만 남긴다 */
  persist(); renderPanel(); Map2D.refresh({ filter: S.ui.filter }); $$('#ovl .legend button').forEach(b => b.classList.toggle('on', pick6On(b.dataset.c))); track('klink_pick', { pick: k });
};
/* 작은 사진 (없으면 종류 아이콘) */
const smallPh = src => /^\/assets\/photos\/[\w.-]+\.jpg$/.test(src || '') ? src.replace('/assets/photos/', '/assets/photos/s/') : src;
const rowPh = p => { const ph = (spotOf(p.id).s || {}).photo; return ph ? `<span class="k-rph">${cicon(p.c)}<img src="${esc(smallPh(ph.src))}" alt="" width="52" height="52" loading="lazy" decoding="async" onerror="this.remove()"></span>` : cicon(p.c); };
/* ---------- 12-24 '확인한 날' (대표 '적용해'): 시간과 요금을 둘 다 아는 곳에만 붙인다. 하나라도 '확인 필요'거나 출처가 위키백과뿐이면 붙이지 않는다 ---------- */
const factVague = s => /확인/.test(s) && !/\d/.test(s.replace(/\([^)]*\)/g, ''));
/* 12-25 K67 (대표 '모두 적용'): 일정의 장소마다 사진과 '✓ 여는 시간'. 확인한 곳에만 ✓를 붙이고, 자료를 받기 전에는 비워 둔다 */
const okNow = id => !!PBY[id] && (!!SPOT_DONE[PBY[id].r] || !(window.__SPOTREG__ || []).includes(PBY[id].r)) && factOk(id);
const okTxt = id => { const p = PBY[id], pad = v => v.length < 5 ? '0' + v : v, f = String(((spotOf(id).s || {}).facts || {}).hours || ''), one = /^(\d{1,2}:\d{2})\s*[~–-]\s*(\d{1,2}:\d{2})$/.exec(f.trim());
  if (one) return `${pad(one[1])}–${pad(one[2])}`;
  const h = F.hours(p), tm = (f.match(/\d{1,2}:\d{2}/g) || []).map(pad), my = (h.match(/\d{1,2}:\d{2}/g) || []).map(pad);   // 확인한 안내의 시간과 어긋나면 시간을 적지 않는다
  return h === T.localCheck || (tm.length && (!my.length || !my.every(v => tm.includes(v)))) ? ({ ko: '시간·요금 확인됨', en: 'Hours and fees checked', zh: '时间·门票已确认', ja: '時間・料金を確認済み' }[S.lang] || 'Checked') : h; };
const entPh = p => { const ph = (spotOf(p.id).s || {}).photo; return `<button type="button" class="k-eph" data-act="openPlace" data-v="${p.id}" tabindex="-1" aria-hidden="true">${catIcon(p.c)}${ph ? `<img src="${esc(smallPh(ph.src))}" alt="" width="72" height="72" loading="lazy" decoding="async" draggable="false" onerror="this.remove()">` : ''}</button>`; };
const hoursKnown = p => { const h = String(((spotOf(p.id).s || {}).facts || {}).hours || ''); return h ? !factVague(h) && (/\d/.test(h) || /상시|24시간|언제나|연중|자유|제한 없|일출|해 뜨|해 진|저녁|마다|점포별/.test(h)) : !p.est && !p.hx; };
const feeKnown = p => { if (['food', 'cafe', 'shop'].includes(p.c)) return true; const f = feeOf(p); return f.known && (f.free || !factVague(String(f.t)) && /\d|무료|마다|별도|없음/.test(f.t)); };
const factSrc = s => ((s && s.src) || []).find(x => !/위키|wiki/i.test(x[0] + x[1]));
function factOk(id) { const p = PBY[id], s = spotOf(id).s; return !!p && !(isOv(p.r) ? 0 : p.est) && hoursKnown(p) && feeKnown(p) && !(s && s.facts && s.facts.hours && !factSrc(s)); }
const CHK_IC = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><circle cx="12" cy="12" r="11" fill="currentColor"/><path d="M7 12.5l3.3 3.3L17 9" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
function checkedLine(id) {
  const s = spotOf(id).s, m = /^(\d{4})-(\d\d)-(\d\d)/.exec((s && s.checked) || ''), src = factSrc(s);
  if (!m || !src || !s.facts.hours || !factOk(id)) return '';
  const y = +m[1] === new Date().getFullYear() ? 0 : +m[1], mo = +m[2], d = +m[3], en = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][mo - 1];
  let t = { en: `Checked ${en} ${d}${y ? `, ${y}` : ''}`, zh: `${y ? `${y}年` : ''}${mo}月${d}日确认`, ja: `${y ? `${y}年` : ''}${mo}月${d}日に確認` }[S.lang];
  if (S.lang === 'ko') { let n = /ktriptips/.test(src[1]) ? '한국관광공사 자료' : src[0].split(' — ')[0].replace(/\s*\([^)]*\)/g, '').trim(); if (!/(안내|자료|공식|누리집)$/.test(n)) n += ' 안내'; t = `${y ? `${y}년 ` : ''}${mo}월 ${d}일 확인 · ${n}`; }
  return `<p class="p2-chk">${CHK_IC}<span>${esc(t || `Checked ${en} ${d}`)}</span></p>`;
}
