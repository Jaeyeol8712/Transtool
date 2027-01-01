/* 2026-12-23 대표 컨펌 U2 검색: 띄어쓰기·오타를 알아듣고, 이야기와 K링크 장소도 함께 찾는다. search.html 에서만 받는다. */
(function () {
  'use strict';
  var box = document.getElementById('at-search-results'); if (!box) return;
  var info = document.getElementById('at-search-info'), tabs = document.getElementById('at-search-tabs'), field = document.getElementById('at-search-page-q');
  var q = (new URLSearchParams(location.search).get('q') || '').trim().slice(0, 60);
  if (field) field.value = q;
  [].forEach.call(document.querySelectorAll('.at-search input[name="q"]'), function (i) { i.value = q; });
  var popq = document.getElementById('at-popq');
  if (!q) {                                          /* 2026-12-23 T5: 최근 찾은 말 + 많이 찾는 말 */
    var rec = []; try { rec = JSON.parse(localStorage.getItem('at_q') || '[]').slice(0, 5); } catch (e) {}
    if (popq && rec.length) { var r0 = document.createElement('div'); r0.className = 'at-popq'; r0.innerHTML = '<p>최근 찾은 말</p>'; rec.forEach(function (w) { var a = document.createElement('a'); a.href = '/search.html?q=' + encodeURIComponent(w); a.textContent = w; r0.appendChild(a); }); popq.parentNode.insertBefore(r0, popq); }
    return;
  }
  if (popq) popq.hidden = true;
  /* 2027-01-01 U34: 찾은 글이 있던 말만 '최근 찾은 말'에 남긴다(결과가 나온 뒤 아래에서 부른다) */
  var saveQ = function () { if (Date.now() >= Date.UTC(2026, 11, 29, 15)) try { var rq = JSON.parse(localStorage.getItem('at_q') || '[]').filter(function (w) { return w !== q; }); rq.unshift(q); localStorage.setItem('at_q', JSON.stringify(rq.slice(0, 8))); } catch (e) {} };

  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };
  var norm = function (s) { return String(s).toLowerCase().replace(/[^0-9a-z가-힣]/g, ''); };
  var CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ', JUNG = 'ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ', JONG = ' ㄱㄲㄳㄴㄵㄶㄷㄹㄺㄻㄼㄽㄾㄿㅀㅁㅂㅄㅅㅆㅇㅈㅊㅋㅌㅍㅎ';
  var jamo = function (s) { var o = ''; for (var i = 0; i < s.length; i++) { var c = s.charCodeAt(i) - 0xAC00; if (c < 0 || c > 11171) { o += s[i]; continue; } o += CHO[Math.floor(c / 588)] + JUNG[Math.floor(c % 588 / 28)] + (c % 28 ? JONG[c % 28] : ''); } return o; };
  /* 한글 자판을 영어로 둔 채 친 말: dhtkzk → 오사카 */
  var hangul = function (s) {
    var K = { r: 'ㄱ', R: 'ㄲ', s: 'ㄴ', e: 'ㄷ', E: 'ㄸ', f: 'ㄹ', a: 'ㅁ', q: 'ㅂ', Q: 'ㅃ', t: 'ㅅ', T: 'ㅆ', d: 'ㅇ', w: 'ㅈ', W: 'ㅉ', c: 'ㅊ', z: 'ㅋ', x: 'ㅌ', v: 'ㅍ', g: 'ㅎ', k: 'ㅏ', o: 'ㅐ', i: 'ㅑ', O: 'ㅒ', j: 'ㅓ', p: 'ㅔ', u: 'ㅕ', P: 'ㅖ', h: 'ㅗ', y: 'ㅛ', n: 'ㅜ', b: 'ㅠ', m: 'ㅡ', l: 'ㅣ' };
    var J2 = { 'ㅗㅏ': 'ㅘ', 'ㅗㅐ': 'ㅙ', 'ㅗㅣ': 'ㅚ', 'ㅜㅓ': 'ㅝ', 'ㅜㅔ': 'ㅞ', 'ㅜㅣ': 'ㅟ', 'ㅡㅣ': 'ㅢ' }, T2 = { 'ㄱㅅ': 'ㄳ', 'ㄴㅈ': 'ㄵ', 'ㄴㅎ': 'ㄶ', 'ㄹㄱ': 'ㄺ', 'ㄹㅁ': 'ㄻ', 'ㄹㅂ': 'ㄼ', 'ㅂㅅ': 'ㅄ' };
    var a = s.split('').map(function (c) { return K[c] || K[c.toLowerCase()] || c; }), o = '', i = 0, V = function (c) { return c && JUNG.indexOf(c) >= 0; }, C = function (c) { return c && CHO.indexOf(c) >= 0; };
    while (i < a.length) {
      if (C(a[i]) && V(a[i + 1])) {
        var c = a[i], v = a[i + 1], t = ''; i += 2;
        if (V(a[i]) && J2[v + a[i]]) { v = J2[v + a[i]]; i++; }
        if (C(a[i]) && !V(a[i + 1]) && JONG.indexOf(a[i]) > 0) { t = a[i]; i++; if (C(a[i]) && !V(a[i + 1]) && T2[t + a[i]]) { t = T2[t + a[i]]; i++; } }
        o += String.fromCharCode(0xAC00 + CHO.indexOf(c) * 588 + JUNG.indexOf(v) * 28 + (t ? JONG.indexOf(t) : 0));
      } else o += a[i++];
    }
    return o;
  };
  /* 자모 단위로 몇 글자 다른지 */
  var dist = function (a, b, max) {
    if (Math.abs(a.length - b.length) > max) return max + 1;
    var p = [], i, j; for (j = 0; j <= b.length; j++) p[j] = j;
    for (i = 1; i <= a.length; i++) { var d = p[0], low = p[0] = i; for (j = 1; j <= b.length; j++) { var t = p[j]; p[j] = Math.min(p[j] + 1, p[j - 1] + 1, d + (a[i - 1] === b[j - 1] ? 0 : 1)); d = t; if (p[j] < low) low = p[j]; } if (low > max) return max + 1; }
    return p[b.length];
  };
  var low = function (s) { return String(s).toLowerCase(); };
  /* 2026-12-24 F17: 사람들이 부르는 이름 → 사이트에 있는 이름. n 이 있으면 따로 쓴 글이 없어 가까운 곳을 보여 준다 */
  var NICK = [[/^(남산|서울|엔서울|n서울)타워$/, '남산서울타워'], [/^(롯데타워|서울스카이|시그니엘)$/, '롯데월드타워'], [/^(usj|유니버설(스튜디오)?(재팬|오사카)?|오사카유니버설(스튜디오)?)$/, '유니버설 스튜디오 재팬', '오사카'], [/^(도쿄디즈니(랜드|씨)?|디즈니(랜드|씨))$/, '도쿄 디즈니리조트', '도쿄'], [/^(대구|83)타워$/, '이월드'], [/^광화문(광장)?$/, '경복궁'], [/^(63빌딩|63스퀘어)$/, '여의도', '서울'], [/^(에버랜드|캐리비안베이)$/, '', '수원']];
  /* 같은 뜻으로 쓰는 말: 어느 쪽으로 쳐도 둘 다 찾는다 */
  var SAME = [['렌트카', '렌터카'], ['까페', '카페'], ['후쿠오까', '후쿠오카'], ['오사까', '오사카'], ['교오토', '교토'], ['동경', '도쿄'], ['싱가폴', '싱가포르'], ['푸켓', '푸껫'], ['북해도', '홋카이도', '삿포로'], ['대만', '타이완', '타이베이'], ['장가계', '장자제'],
    ['청도맥주', '칭다오'], ['복비', '중개보수'], ['월급', '실수령'], ['최저시급', '최저임금'], ['시급', '최저임금'], ['디데이', '날짜계산'], ['떡볶기', '떡볶이'], ['여비', '경비'], ['비용', '경비'], ['가볼만한곳', '명소'], ['볼거리', '명소'], ['놀거리', '명소'], ['숙소', '호텔'], ['환전', '환율'], ['먹거리', '맛집'], ['공휴일', '연휴'], ['행사', '축제'], ['콘서트', '공연'], ['k팝', 'kpop', '케이팝'], ['띄어쓰기', '맞춤법'], ['글자수', '글자수세기'], ['몸무게', 'bmi'], ['비만도', 'bmi'], ['로또', '복권'], ['캐리어', '수하물'], ['짐', '수하물'], ['짐싸기', '수하물'], ['와이파이', '로밍', '유심'], ['포켓와이파이', '로밍', '유심'], ['살빼기', '다이어트', '체지방', '칼로리']];   /* 12-25 F24 */
  var ALT = {}; SAME.forEach(function (g) { g.forEach(function (w) { ALT[w] = (ALT[w] || [w]).concat(g.filter(function (x) { return x !== w && x.length > 1; })); }); });
  var TAIL = ['가볼만한곳', '계산기', '계산', '여행', '맛집', '코스', '날씨', '경비', '일정', '명소', '숙소', '호텔', '렌터카', '렌트카', '공항', '먹거리', '카페', '추천', '요금', '입장료', '가격', '야경', '시장', '축제', '행사', '콘서트', '공연', '지도', '비용', '후기', '볼거리', '놀거리'];
  var WEAK = { '추천': 1, '정리': 1, '후기': 1, '가격': 1, '비용': 1, '여행': 1, '맛집': 1, '계산기': 1, '계산': 1, '코스': 1, '일정': 1, '방법': 1, '국내': 1, '해외': 1 };

  var get = function (u) { return fetch(u).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; }); };
  Promise.all([get('/assets/search-index.json'), get('/assets/search-places.json')]).then(function (R) {
    var items = R[0], PL = R[1] || {};
    if (!items) { info.textContent = '검색을 불러오지 못했어요. 잠시 뒤 다시 해 주세요.'; return; }
    var reg = {}, docs = [], day = new Date(Date.now() + 324e5).toISOString().slice(0, 10), EV = {};
    items = items.filter(function (it) { if (it.s === '행사·공연') EV[it.u] = 1; return !it.e || it.e >= day; });   /* 12-24 F21: 끝난 행사는 뺀다 */
    items.forEach(function (it) { if (it.r) reg[it.r] = it.n; });
    items.forEach(function (it) { docs.push({ t: it.t, u: it.u, d: it.d || '', s: it.s, h: it.h, ev: it.s === '행사·공연' ? it.b || '9' : 0, a: norm(it.t), b: norm(it.t + ' ' + it.k + ' ' + (it.d || '')), w: low(it.t + ' ' + it.k + ' ' + (it.d || '')) }); });
    Object.keys(PL).forEach(function (id) { if (EV['/klink/#' + id]) return; var x = PL[id], n = reg[x[1]] || ''; docs.push({ t: x[0], u: '/klink/#' + id, d: n ? n + ' · K링크 지도에서 보기' : 'K링크 지도에서 보기', s: 'K링크 장소', a: norm(x[0]), b: norm(x[0] + ' ' + n), w: low(x[0] + ' ' + n), p: 1, r: x[1] }); });
    /* 낱말 모음(오타 찾기·붙여 쓴 말 나누기) */
    var W = {};
    items.forEach(function (it) { (it.t + ' ' + it.k).split(/[^0-9A-Za-z가-힣]+/).forEach(function (w) { w = norm(w); if (w.length > 1) W[w] = (W[w] || 0) + 1; }); });
    Object.keys(reg).forEach(function (r) { W[norm(reg[r])] = 999; });
    TAIL.forEach(function (w) { W[w] = 999; });
    /* 12-25 F26: 한 글자 말('짐'·'눈')은 낱말이 같은 글이 있으면 그 글만 찾는다('짐바란'에 걸리지 않게). 그런 글이 없으면 전처럼 찾는다 */
    var one = {}, words = function (d) { return d._w || (d._w = ' ' + d.w.replace(/[^0-9a-z가-힣]+/g, ' ') + ' '); }, JOSA = /^(을|를|이|가|은|는|에|의|과|와|도|로)$/;
    var isOne = function (d, t) { var x = words(d), i = -1; while ((i = x.indexOf(' ' + t, i + 1)) >= 0) { if (x[i + 2] === ' ' || (JOSA.test(x[i + 2]) && x[i + 3] === ' ')) return true; } return !!TAIL1[t] && TAIL1[t].test(' ' + low(d.t).replace(/[^0-9a-z가-힣]+/g, ' ') + ' '); };
    var TAIL1 = { '섬': /[가-힣]섬 /, '빵': /[가-힣]빵 /, '산': /[가-힣]{2}산 / };   /* 남이섬·소금빵·유달산은 끝 글자가 그 말이라 함께 찾는다(부산·군산은 아님) */
    var skip = function (d, t) { if (t.length !== 1) return false; if (one[t] == null) one[t] = ALT[t] ? 2 : docs.some(function (q) { return isOne(q, t); }) ? 1 : 0; return one[t] === 1 && !isOne(d, t); };
    var at = function (x, t) { var a = ALT[t]; if (a && t.length === 1) a = a.slice(1); if (!a) return x.indexOf(t); for (var i = 0; i < a.length; i++) { var k = x.indexOf(a[i]); if (k >= 0) return k; } return -1; };
    var DF = {}, df = function (t) { if (DF[t] == null) DF[t] = docs.reduce(function (n, d) { return n + (!skip(d, t) && at(d.b, t) >= 0 ? 1 : 0); }, 0); return DF[t]; };
    var RN = {}; Object.keys(reg).forEach(function (r) { RN[norm(reg[r])] = r; });

    var split = function (w) {                         /* 오사카여행 → 오사카 + 여행 */
      if (w.length < 3) return [w];
      for (var i = 0; i < TAIL.length; i++) { var t = TAIL[i]; if (w.length > t.length + 1 && w.slice(-t.length) === t) return split(w.slice(0, -t.length)).concat(t); }
      var m = /^(.{2,}?)(\d박\d일|\d일)$/.exec(w); if (m) return split(m[1]).concat(m[2]);
      if (!df(w)) for (var k = w.length - 1; k > 1; k--) { var h = w.slice(0, k), z = w.slice(k); if (W[h] && (z.length < 2 || df(z))) return z.length < 2 ? [h] : [h].concat(split(z)); }
      return [w];
    };
    var fixed = null;
    var fix = function (w) {                           /* 환률 → 환율 */
      if (df(w) || w.length < 2) return w;
      var j = jamo(w), max = j.length >= 9 ? 2 : j.length >= 5 ? 1 : 0, best = null, bd = max + 1, bn = 0; if (!max) return w;
      Object.keys(W).forEach(function (v) { var d = dist(j, jamo(v), max); if (d < bd || (d === bd && d <= max && W[v] > bn)) { bd = d; best = v; bn = W[v]; } });
      if (best) { fixed = true; return best; } return w;
    };
    var parse = function (s) {
      var out = [];
      s.split(/\s+/).forEach(function (w) { w = norm(w); if (!w) return; split(w).forEach(function (x) { if (/[도시군구]$/.test(x) && RN[x.slice(0, -1)]) x = x.slice(0, -1); x = fix(x); if (out.indexOf(x) < 0) out.push(x); }); });
      return out;
    };
    /* 2026-12-23 F3: '아이랑', '부모님 여행'처럼 평소 말은 주제로 바꿔 찾는다(제주 아이랑 → 제주 + 아이) */
    var TH = [['day', /당일 ?치기|당일 ?(?=여행|코스|일정)/], ['ski', /스키(?!야)장?|스노 ?보드/], ['kid', /아이들?(?:이랑|랑|하고|와)?|애들?(?:이랑|랑|하고)|어린이|유아|가족/], ['par', /부모님|엄마|아빠|효도|어르신/], ['free', /무료|공짜/], ['rain', /비 ?오는 ?날|비올 ?때|실내/], ['snow', /눈 ?썰매장?|썰매장?|눈 ?놀이/], ['lny', /설날|설 ?연휴|구정|명절/], ['date', /데이트|커플|연인|남친|여친/], ['solo', /혼자|나 ?홀로|혼여|혼행/], ['sun', /해돋이|해맞이|일출/], ['win', /(?:겨울|(?:^|[^0-9])(?:12|1|2)월(?:에|달)?) ?(?=여행|코스|가볼|갈|놀)/], ['spr', /(?:봄|(?:^|[^0-9])[345]월(?:에)?) ?(?=여행|코스|가볼|갈|놀)/], ['sum', /(?:여름|(?:^|[^0-9])[678]월(?:에)?) ?(?=여행|코스|가볼|갈|놀)/], ['aut', /(?:가을|(?:^|[^0-9])(?:9|10|11)월(?:에)?) ?(?=여행|코스|가볼|갈|놀)/]];
    var theme = null, rest = q;
    TH.some(function (x) { if (x[1].test(q)) { theme = x[0]; rest = q.replace(x[1], ' '); return true; } return false; });
    if (theme) { rest = rest.replace(/갈 ?만한 ?곳|가볼 ?만한 ?곳|갈만한데|여행지|여행|곳|추천|코스|장소|국내|해외/g, ' ').replace(/\s+/g, ' ').trim(); if (/^[은는이가을를에서로의과와랑]$/.test(rest)) rest = ''; }
    var src = theme && rest ? rest : q, near = '', nick = '';
    NICK.some(function (x) { if (x[0].test(norm(q))) { nick = x[1] || x[2]; near = x[1] ? '' : x[2]; src = nick; return true; } return false; });
    if (/^[A-Za-z\s]+$/.test(q) && !df(norm(q))) { var h = hangul(q); if (/^[가-힣\s]+$/.test(h)) { src = h; fixed = true; } }
    /* '강릉 1박2일'처럼 숫자로 시작하는 말은 앞뒤 띄어쓰기를 가리지 않는다 */
    var terms = ALT[norm(src)] ? [norm(src)] : parse(src.replace(/(\d)\s*박\s*(\d)\s*일/g, '$1박$2일'));   /* '살 빼기'처럼 띄어 써도 한 낱말로 */
    if (!terms.length) { info.textContent = '찾을 말을 다시 넣어 주세요.'; return; }
    var N = docs.length, wt = {}; terms.forEach(function (t) { var n = df(t); wt[t] = (n ? Math.log(N / n) + .5 : 0) * (WEAK[t] || /^\d박|^\d일$/.test(t) ? .35 : RN[t] ? 1.5 : 1); });
    var main = terms.filter(function (t) { return wt[t] && RN[t]; })[0] || terms.filter(function (t) { return wt[t] && !WEAK[t] && !/^\d/.test(t); }).sort(function (a, b) { return wt[b] - wt[a]; })[0] || terms.filter(function (t) { return wt[t]; })[0];
    var full = norm(terms.join('')), evq = terms.some(function (t) { return /축제|행사|콘서트|공연|k팝|kpop|케이팝/.test(t); });
    var score = function (d) {
      if (!main || skip(d, main) || at(d.b, main) < 0) return 0;
      if (RN[main] && !(ALT[main] || [main]).some(function (w) { return d.w.indexOf(w) >= 0; })) return 0;   /* '다낭'이 '밤바다 낭만포차'에 걸리지 않게 */
      var s = 0; terms.forEach(function (t) { if (skip(d, t)) return; var i = at(d.a, t); if (i >= 0) s += wt[t] * (i === 0 ? 3.4 : 3); else if (at(d.b, t) >= 0) s += wt[t]; });
      if (d.a === full || d.a === main) s += 6; else if (d.a.indexOf(full) >= 0) s += 3;
      if (d.p) s *= .8;
      if (d.ev) s = evq ? s + 3 + (terms.every(function (t) { return at(d.b, t) >= 0; }) ? 12 : 0) : s * .5;   /* 행사를 찾을 때만 앞에 */
      if (d.ev && d.ev !== '9') s += Math.max(0, .9 - (Date.parse(d.ev) - Date.parse(day)) / 864e5 / 400);   /* 가까운 행사부터 */
      if (terms.length === 1 && RN[main] && d.u === '/travel-' + RN[main] + '.html') s += 30;   /* F16: 지역 이름만 넣으면 그 지역 여행 글이 맨 위 */
      return s;
    };
    var hits = docs.map(function (d) { return { d: d, s: score(d) }; }).filter(function (x) { return x.s > 0; });
    if (theme) {
      var HV = function (d) { return d.h ? d.h[theme] || (theme === 'par' && d.s === '여행' && (d.h.spa || /케이블카/.test(d.t)) ? 1 : theme === 'kid' && d.h.snow ? 1 : 0) : 0; };   /* 부모님: 온천·케이블카 / 아이: 눈썰매 */
      var th = docs.filter(function (d) { return HV(d) && (!rest || score(d) > 0); }).map(function (d) { return { d: d, s: (d.s === '여행' ? 40 : 20) + HV(d) + (rest ? score(d) : 0) }; });
      if (th.length) { var had = {}; th.forEach(function (x) { had[x.d.u] = 1; }); hits = th.concat(rest || th.length < 8 || theme === 'snow' || theme === 'sun' ? hits.filter(function (x) { return !had[x.d.u]; }).map(function (x) { return { d: x.d, s: Math.min(x.s, 15) }; }) : []); fixed = null; }
    }
    hits.sort(function (a, b) { return b.s - a.s || a.d.a.length - b.d.a.length; });

    var mk = function (t) {
      var words = src.split(/\s+/).concat(terms).filter(function (w) { return w.length > 1; }).sort(function (a, b) { return b.length - a.length; }), o = esc(t);
      if (!words.length) return o;
      return o.replace(new RegExp('(' + words.map(function (w) { return esc(w).replace(/[.*+?^${}()|[\]\\]/g, '\\$&').split('').join('\\s?').replace(/\\\\s\?/g, '\\'); }).join('|') + ')', 'gi'), '<mark>$1</mark>');
    };
    var NAME = { '생활툴': '계산기', '추천 모음': '추천' }, ORDER = ['여행', '행사·공연', '맛집', '계산기', '가이드', 'K링크 장소', '이야기', '추천'], cur = '전체', lim = 20;
    var kind = function (d) { return NAME[d.s] || d.s; };
    var draw = function () {
      var C = {}; hits.forEach(function (x) { var k = kind(x.d); C[k] = (C[k] || 0) + 1; });
      var show = hits.filter(function (x) { return cur === '전체' || kind(x.d) === cur; }), pc = 0;
      if (cur === '전체') show = show.filter(function (x) { return !x.d.p || ++pc <= 6; });     /* 장소는 6곳만 먼저, 나머지는 장소 칩에서 */
      info.innerHTML = '<b>' + esc(nick || (fixed ? terms.join(' ') : q)) + '</b> ' + hits.length.toLocaleString() + '건' + (near ? ' <span class="fx">‘' + esc(q) + '’ 글은 없어 가까운 ' + esc(near) + '을 보여 드려요</span>' : fixed || nick ? ' <span class="fx">‘' + esc(q) + '’ 검색 결과</span>' : '');
      if (tabs) { var ks = ORDER.filter(function (k) { return C[k]; }); tabs.innerHTML = ks.length > 1 ? ['전체'].concat(ks).map(function (k) { return '<button type="button" data-k="' + k + '" aria-pressed="' + (k === cur) + '">' + k + (k === '전체' ? '' : ' <i>' + C[k].toLocaleString() + '</i>') + '</button>'; }).join('') : ''; }
      if (!hits.length) { box.innerHTML = '<li class="at-empty"><b>찾은 글이 없어요</b><span>다른 말로 찾거나 아래에서 골라 보세요</span><span class="tr all"><a href="/tools.html">계산기 모두 보기</a><a href="/etc.html">가이드 모두 보기</a></span><span class="tr">' + ['오사카 여행', '환율', '부산 맛집', '연봉 실수령액'].map(function (w) { return '<a href="/search.html?q=' + encodeURIComponent(w) + '">' + w + '</a>'; }).join('') + '</span></li>'; return; }
      box.innerHTML = show.slice(0, lim).map(function (x) { return '<li><a href="' + esc(x.d.u) + '"><span class="u">' + esc(kind(x.d)) + '</span><b>' + mk(x.d.t) + '</b>' + (x.d.d ? '<small>' + mk(x.d.d) + '</small>' : '') + '</a>' + (x.hd ? '<p class="hd">' + x.hd.map(function (h) { return '<a href="' + esc(x.d.u + (h[0] ? '#' + h[0] : '#h=' + encodeURIComponent(h[1]))) + '"><span>' + mk(h[1]) + '</span></a>'; }).join('') + '</p>' : '') + '</li>'; }).join('') +
        (show.length > lim ? '<li class="more"><button type="button" data-more>' + (show.length - lim).toLocaleString() + '건 더 보기</button></li>' : '');
    };
    if (tabs) tabs.addEventListener('click', function (e) { var b = e.target.closest('button'); if (b) { cur = b.getAttribute('data-k'); lim = 20; draw(); } });
    box.addEventListener('click', function (e) { if (e.target.closest('[data-more]')) { lim += 30; draw(); } });
    draw();
    if (hits.length) saveQ();
    if (window.gtag) gtag('event', 'site_search', { search_term: q, results: hits.length, fixed: fixed ? 1 : 0 });

    /* 2026-12-28 F42 글 속 그 자리로: 지역 이름 말고 찾는 말이 더 있을 때만 소제목 자료를 받는다 */
    var SYN = [['주차', '주차장'], ['요금', '입장료', '가격', '비용', '이용료', '얼마인', '얼마예', '얼마나들', '경비', '예산'], ['시간', '시간표', '운영시간', '영업시간'], ['교통', '가는법', '가는길', '버스', '뚜벅이', '이동'], ['예약', '예매'], ['쉬는날', '휴무', '휴관']], GEN = /^(여행|맛집|추천|정리|후기|국내|해외|방법|계산기|계산|곳|\d박\d일|\d일)$/;
    var want = []; terms.concat(src.split(/\s+/).map(norm)).forEach(function (t) { if (t.length > 1 && !RN[t] && !GEN.test(t) && want.indexOf(t) < 0 && !terms.some(function (z) { return z !== t && t.indexOf(z) >= 0 && terms.length > 1; })) want.push(t); });
    if (want.length) get('/assets/search-heads.json').then(function (HD) { if (!HD) return; var forms = function (t) { var g = SYN.filter(function (x) { return x.indexOf(t) >= 0; })[0]; return (g || []).concat(ALT[t] || [t]); }, wv = function (t) { return wt[t] || 1.5; }, inHits = {}, n = 0;
      var find = function (d) { var L = HD[d.u], miss = want.filter(function (t) { return !forms(t).some(function (z) { return d.a.indexOf(z) >= 0; }); }), best = [], top = 0; if (!L || !miss.length) return null; L.forEach(function (h) { var k = norm(h[1]), got = miss.filter(function (t) { return forms(t).some(function (z) { return k.indexOf(z) >= 0; }); }), exact = got.filter(function (t) { return k.indexOf(t) >= 0; }).length, v = got.length * 2 + exact; if (!got.length) return; if (v > top) { top = v; best = []; } if (v === top && best.length < 2) best.push(h); }); return best.length ? [best, top] : null; };
      hits.forEach(function (x) { inHits[x.d.u] = 1; if (x.d.p) return; var f = find(x.d); if (f) { x.hd = f[0]; x.s += Math.min(4, f[1]) * .6; n++; } });
      if (main && !RN[main] && !theme) docs.forEach(function (d) { if (d.p || d.ev || inHits[d.u] || !HD[d.u]) return; var L = HD[d.u].filter(function (h) { return norm(h[1]).indexOf(main) >= 0; }); if (L.length) { hits.push({ d: d, s: wv(main) * .9, hd: L.slice(0, 2) }); n++; } });
      if (n) { hits.sort(function (a, b) { return b.s - a.s || a.d.a.length - b.d.a.length; }); draw(); if (window.gtag) gtag('event', 'search_heads', { n: n }); } });

    /* 이야기: 공개된 글만, 뒤에서 받아 붙인다 */
    var API = 'https://aroundtool-api.aroundtool.workers.dev/stories', seen = 0, st = [];
    (function more(before) {
      get(API + (before ? '?before=' + encodeURIComponent(before) : '')).then(function (j) {
        var a = (j && j.data) || []; st = st.concat(a);
        if (a.length === 20 && ++seen < 5) return more(a[19].created_at);
        var add = st.map(function (x) { return { t: x.title, u: '/story/?id=' + x.id, d: '', s: '이야기', a: norm(x.title), b: norm(x.title + ' ' + (reg[x.region] || '')), w: low(x.title + ' ' + (reg[x.region] || '')) }; })
          .map(function (d) { return { d: d, s: score(d) * .9 }; }).filter(function (x) { return x.s > 0; });
        if (add.length) { hits = hits.concat(add).sort(function (a, b) { return b.s - a.s; }); draw(); }
      });
    })('');
  });
})();
