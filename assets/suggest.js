/* 2026-12-23 대표 컨펌 F2: 검색창에 몇 글자만 쳐도 맞는 글이 바로 나온다. 검색창을 누를 때 처음 한 번만 받는다.
   초성(ㅇㅅㅋ)과 붙여 쓴 말도 알아듣는다. */
(function () {
  'use strict';
  var L = null, CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ';
  var norm = function (s) { return String(s).toLowerCase().replace(/[^0-9a-zㄱ-ㅎ가-힣]/g, ''); };
  var cho = function (s) { return s.replace(/[가-힣]/g, function (c) { return CHO[Math.floor((c.charCodeAt(0) - 0xAC00) / 588)]; }); };
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); };
  var load = function () {
    if (load.p) return load.p;
    return (load.p = fetch('/assets/suggest.json').then(function (r) { return r.json(); }).then(function (a) { L = a.map(function (x) { var n = norm(x[0]); return { t: x[0], u: x[1], s: x[2], n: n, c: cho(n) }; }); }).catch(function () { L = []; }));
  };
  var find = function (q) {
    var n = norm(q), only = /^[ㄱ-ㅎ]{2,}$/.test(n), o = [];
    if (!n || !L) return o;
    var w = q.trim().split(/\s+/).map(norm).filter(Boolean);
    L.forEach(function (x, i) {
      var k = only ? x.c.indexOf(n) : x.n.indexOf(n), s = -1;
      if (k === 0) s = 3; else if (k > 0) s = 2; else if (!only && w.length > 1 && w.every(function (y) { return x.n.indexOf(y) >= 0; })) s = 1.5;
      if (k > 0 && !only && x.t.toLowerCase().indexOf(q.trim().toLowerCase()) < 0 && !/\s/.test(q.trim()) && q.length < 4) s = -1;   /* '다낭' ≠ 밤바다 낭만 */
      if (s === 3 && x.s === '여행' && /^\/travel-[a-z]+\.html$/.test(x.u) && n.length > 1) s = 3.6;   /* 12-24 F16: 지역 여행 글을 먼저 */
      if (s > 0) o.push({ x: x, s: s + (x.s === 'K링크' ? -.6 : 0) - Math.min(.5, x.n.length / 60) - i / 4000 });
    });
    return o.sort(function (a, b) { return b.s - a.s; }).slice(0, 7).map(function (y) { return y.x; });
  };
  /* 2026-12-28 대표 컨펌 F37: 돈 바꾸기·평수·퍼센트·몇 주차·근·체감온도·날짜는 치는 순간 답한다. 계산기와 같은 식을 쓴다 */
  var CUR = [['JPY', '엔화?|円|yen|jpy', '엔', 9.4], ['USD', '달러|불|\\$|usd|dollar', '달러', 1400], ['EUR', '유로|€|eur', '유로', 1600], ['CNY', '위안화?|cny|rmb', '위안', 195], ['VND', '동|vnd', '동', .055], ['THB', '바트|thb', '바트', 41], ['TWD', '대만 ?달러|twd|nt\\$', '대만달러', 45], ['GBP', '파운드|gbp|£', '파운드', 1850]], FX = null, fxAt = '';
  var fx = function (cb) { if (fx.p) return; fx.p = fetch('https://open.er-api.com/v6/latest/KRW').then(function (r) { return r.json(); }).then(function (d) { if (d.result !== 'success') throw 0; FX = d.rates; var t = new Date(d.time_last_update_unix * 1000); fxAt = (t.getMonth() + 1) + '.' + t.getDate() + ' 기준'; cb(); }).catch(function () {}); };
  var n2 = function (x, d) { return (+x.toFixed(d == null ? 2 : d)).toLocaleString('ko-KR', { maximumFractionDigits: 4 }); };
  var kor = function (s) { s = s.replace(/,/g, ''); var m = /^(\d+(?:\.\d+)?)\s*(억|만|천|백)?(?:\s*(\d+(?:\.\d+)?)\s*(만|천)?)?$/.exec(s.trim()), U = { 억: 1e8, 만: 1e4, 천: 1e3, 백: 100 }; return m ? +m[1] * (U[m[2]] || 1) + (m[3] ? +m[3] * (U[m[4]] || 1) : 0) : NaN; };
  var iso = function (d) { var t = new Date(d); t.setUTCDate(t.getUTCDate() - (t.getUTCDay() + 6) % 7 + 3); var y = t.getUTCFullYear(), a = new Date(Date.UTC(y, 0, 4)); return [y, 1 + Math.round(((t - a) / 864e5 - 3 + (a.getUTCDay() + 6) % 7) / 7)]; };
  var answer = function (q, cb) {
    q = q.trim(); if (!/\d|주차/.test(q) || q.length > 30) return null; var m, i, N = '([\\d,.]+\\s*(?:억|만|천|백)?(?:\\s*[\\d,.]+\\s*(?:만|천)?)?)', K = new Date(Date.now() + 9 * 36e5), T0 = Date.UTC(K.getUTCFullYear(), K.getUTCMonth(), K.getUTCDate());
    if ((m = /^(\d+(?:\.\d+)?)\s*평(?:형|은|이|수)?(?:\s*(?:몇|제곱).*)?$/.exec(q))) return [n2(+m[1] * 400 / 121) + '㎡', m[1] + '평', '/pyeong_calculator.html', '평수 계산기'];
    if ((m = /^(\d+(?:\.\d+)?)\s*(?:㎡|m2|제곱미터|제곱|헤베)(?:\s*몇\s*평.*)?$/i.exec(q))) return [n2(+m[1] * 121 / 400) + '평', m[1] + '㎡', '/pyeong_calculator.html', '평수 계산기'];
    if ((m = /^([\d,.]+\s*(?:억|만|천)?)\s*원?의?\s*(\d+(?:\.\d+)?)\s*(?:%|퍼센트|프로)$/.exec(q)) && kor(m[1]) > 0) return [n2(kor(m[1]) * m[2] / 100), n2(kor(m[1])) + '의 ' + m[2] + '%', '/percent_calculator.html', '퍼센트 계산기'];
    if ((m = /^(\d+(?:\.\d+)?)\s*근(?:\s*몇.*)?$/.exec(q))) return [n2(m[1] * .6) + 'kg', '고기 ' + m[1] + '근 (1근 600g) · 채소는 1근 400g이라 ' + n2(m[1] * .4) + 'kg', '/unit_converter.html', '단위 변환기'];
    if ((m = /^(?:영하|-)\s*(\d+)\s*도?\s*(?:에\s*)?(?:바람|풍속)\s*(\d+(?:\.\d+)?)/.exec(q))) { var t = -m[1], v = m[2] * 3.6, w = v >= 4.8 ? 13.12 + .6215 * t - 11.37 * Math.pow(v, .16) + .3965 * t * Math.pow(v, .16) : t; return ['체감 약 ' + (w < 0 ? '−' : '') + n2(Math.abs(w), 0) + '℃', '영하 ' + m[1] + '℃ · 바람 ' + m[2] + 'm/s', '/wind_chill_calculator.html', '체감온도 계산기']; }
    if (/^(?:오늘|이번 ?주|지금)?\s*(?:은|는)?\s*몇\s*주차\??$/.test(q)) { var z = iso(T0); return [z[0] + '년 ' + z[1] + '주차', '오늘 · 월요일 시작(ISO) 기준', '/week_number_calculator.html', '몇 주차 계산기']; }
    if ((m = /^(?:(20\d\d)\s*[년.\-\/]\s*)?(\d{1,2})\s*[월.\-\/]\s*(\d{1,2})\s*일?(?:까지|은|는|디데이|d-?day)?(?:\s*(?:며칠|몇\s*일|몇\s*주차).*)?$/i.exec(q)) && +m[2] <= 12 && +m[3] <= 31 && m[2] > 0 && m[3] > 0) { var y = +m[1] || K.getUTCFullYear(), dd = Date.UTC(y, m[2] - 1, m[3]); if (!m[1] && dd < T0) dd = Date.UTC(++y, m[2] - 1, m[3]); if (new Date(dd).getUTCDate() !== +m[3]) return null; if (/주차/.test(q)) { var a = iso(dd); return [a[0] + '년 ' + a[1] + '주차', y + '.' + m[2] + '.' + m[3], '/week_number_calculator.html', '몇 주차 계산기']; } var g = Math.round((dd - T0) / 864e5); return [g > 0 ? g + '일 남음' : g ? -g + '일 지남' : '오늘', y + '년 ' + m[2] + '월 ' + m[3] + '일 (' + '일월화수목금토'[new Date(dd).getUTCDay()] + ')', '/date_calculator.html', '날짜 계산기']; }
    for (i = 0; i < CUR.length; i++) { m = new RegExp('^(?:' + (/\$|€|£/.test(CUR[i][1]) ? '[$€£]?' : '') + '\\s*)' + N + '\\s*(?:' + CUR[i][1] + ')(?:\\s*(?:원화|환율|얼마|한국돈).*)?$', 'i').exec(q); var A = m && kor(m[1]); if (A > 0 && !(CUR[i][0] === 'VND' && A < 1000)) { fx(cb); var R = FX && FX[CUR[i][0]] ? 1 / FX[CUR[i][0]] : CUR[i][3]; return ['약 ' + n2(A * R, 0) + '원', n2(A) + CUR[i][2] + ' · ' + (fxAt || '참고값이라 지금 환율과 달라요'), '/exchange_rate_calculator.html', '환율 계산기']; } }
    if ((m = /^연봉\s*([\d,.]+\s*(?:억|만|천)?(?:\s*[\d,.]+\s*(?:만|천)?)?)\s*(?:만)?\s*원?(?:\s*(?:실수령|세후).*)?$/.exec(q))) return ['실수령액 계산하기', '연봉 ' + m[1], '/salary_calculator.html', '연봉 계산기'];
    return null;
  };
  var setup = function (inp) {
    if (inp._sg) return; inp._sg = 1;
    var form = inp.form; if (!form) return;
    var box = document.createElement('ul'), at = -1, id = 'at-sg-' + Math.random().toString(36).slice(2, 7);
    box.className = 'at-sg'; box.id = id; box.setAttribute('role', 'listbox'); box.hidden = true; form.appendChild(box); form.classList.add('has-sg');
    inp.setAttribute('role', 'combobox'); inp.setAttribute('aria-autocomplete', 'list'); inp.setAttribute('aria-controls', id); inp.setAttribute('aria-expanded', 'false'); inp.setAttribute('autocomplete', 'off');
    var close = function () { box.hidden = true; at = -1; inp.setAttribute('aria-expanded', 'false'); inp.removeAttribute('aria-activedescendant'); };
    var draw = function () {
      var q = inp.value.trim(), A = answer(q, function () { if (document.activeElement === inp) draw(); }), r = find(q).slice(0, A ? 4 : 7); at = -1;
      if (!r.length && !A) { close(); return; }
      var re = null; try { re = new RegExp('(' + q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/\s+/g, '\\s*') + ')', 'i'); } catch (e) {}
      box.innerHTML = (A ? '<li role="option" id="' + id + 'a" class="ans"><a href="' + A[2] + '" tabindex="-1"><span><small>' + esc(A[1]) + '</small><b>' + esc(A[0]) + '</b></span><small>' + esc(A[3]) + ' ›</small></a></li>' : '') + r.map(function (x, i) { return '<li role="option" id="' + id + i + '"><a href="' + esc(x.u) + '" tabindex="-1"><span>' + (re ? esc(x.t).replace(re, '<b>$1</b>') : esc(x.t)) + '</span><small>' + esc(x.s) + '</small></a></li>'; }).join('');
      box.hidden = false; inp.setAttribute('aria-expanded', 'true');
    };
    var go = function () { load().then(function () { if (document.activeElement === inp) draw(); }); };
    inp.addEventListener('input', go); inp.addEventListener('focus', function () { if (inp.value.trim()) go(); else load(); });
    inp.addEventListener('keydown', function (e) {
      var a = box.children;
      if (e.key === 'Escape') { close(); return; }
      if (box.hidden || e.isComposing) return;
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault(); at = (at + (e.key === 'ArrowDown' ? 1 : -1) + a.length + (at < 0 && e.key === 'ArrowUp' ? 1 : 0)) % a.length;
        [].forEach.call(a, function (x, i) { x.classList.toggle('on', i === at); x.setAttribute('aria-selected', i === at); }); inp.setAttribute('aria-activedescendant', a[at].id);
      } else if (e.key === 'Enter' && at >= 0) { e.preventDefault(); a[at].firstChild.click(); }
    });
    box.addEventListener('mousedown', function (e) { e.preventDefault(); });
    box.addEventListener('click', function (e) { var a = e.target.closest('a'); if (a && window.gtag) gtag('event', 'search_suggest', { search_term: inp.value.trim().slice(0, 40), link_url: a.getAttribute('href') }); });
    inp.addEventListener('blur', function () { setTimeout(close, 120); });
    if (document.activeElement === inp) { if (inp.value.trim()) go(); else load(); }
  };
  window.atSuggest = setup;
  [].forEach.call(document.querySelectorAll('input[name="q"][type="search"]'), setup);
})();
