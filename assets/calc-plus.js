/* 2026-12-28 대표 컨펌 E17 결과를 그림으로 · E18 조건 두 가지 견주기 · E19 결과에서 거꾸로 계산.
   한 번 계산한 뒤에 site.js 가 부른다. 계산은 늘 그 쪽에 있는 계산식을 그대로 쓴다. 넣은 값은 이 화면에만 둔다. */
window.atCalcPlus = function (C) {
  'use strict';
  var doc = document, pg = location.pathname.replace(/^\/(embed\/)?|(_calculator)?(\.html)?$/g, ''), $ = function (i) { return doc.getElementById(i); }, v = function (i) { return parseFloat(($(i) || {}).value); };
  var man = function (n) { var a = Math.abs(n), s = n < 0 ? '−' : ''; if (a >= 1e8) return s + (Math.round(a / 1e6) / 100).toLocaleString() + '억'; if (a >= 1e4) return s + Math.round(a / 1e4).toLocaleString() + '만'; return s + Math.round(a).toLocaleString(); };
  var won = function (n) { return Math.round(n).toLocaleString() + '원'; }, ev = function (n, p) { if (window.gtag) gtag('event', n, Object.assign({ calc: location.pathname }, p || {})); };
  var holder = doc.createElement('div'); holder.className = 'cp'; C.tail.insertAdjacentElement('afterend', holder);

  /* ---------- E17 그림: 쌓은 막대 하나. 누르면 그해 금액 ---------- */
  var pay = function (P, m, n, kind) { var b = P, out = [], M = m > 0 ? P * m * Math.pow(1 + m, n) / (Math.pow(1 + m, n) - 1) : P / n; for (var i = 1; i <= n; i++) { var it = b * m, pr = kind === 'lump_sum' ? (i === n ? P : 0) : kind === 'equal_principal' ? P / n : M - it; b -= pr; out.push([pr, it, Math.max(0, b)]); } return out; };
  var years = function (L) { var o = []; L.forEach(function (x, i) { var k = Math.floor(i / 12); o[k] = o[k] || [0, 0, 0]; o[k][0] += x[0]; o[k][1] += x[1]; o[k][2] = x[2]; }); return o; };
  var grow = function (n, f, step) { var o = []; for (var i = step; i <= n; i += step) o.push(f(i)); if (n % step) o.push(f(n)); return o; };
  var stepOf = function (m) { return m <= 24 ? 1 : 12; }, lab = function (m, st) { return st === 1 ? m + '개월' : (m % 12 ? m + '개월' : m / 12 + '년'); };
  var GR = {
    loan: function () { var n = Math.round(v('years') * 12), k = $('method').value; if (!(n > 0) || n > 600) return null; return { t: '해마다 갚는 돈', a: '원금', b: '이자', L: years(pay(v('principal'), v('rate') / 1200, n, k)).map(function (x, i) { return { l: i + 1 + '년째', a: x[0], b: x[1], x: '남은 빚 ' + won(x[2]) }; }) }; },
    car_installment: function () { var n = v('ciN'); return { t: '해마다 갚는 돈', a: '원금', b: '이자', L: years(pay(Math.max(0, v('ciP') - (v('ciD') || 0)), v('ciR') / 1200, n)).map(function (x, i) { return { l: i + 1 + '년째', a: x[0], b: x[1], x: '남은 돈 ' + won(x[2]) }; }) }; },
    jeonse_loan_interest: function () { var y = Math.ceil(v('jlY')), a = v('jlA') * v('jlR') / 100, o = []; for (var i = 1; i <= y && i <= 40; i++) o.push({ l: i + '년째', a: 0, b: a * Math.min(i, v('jlY')), x: '빌린 돈은 그대로 ' + won(v('jlA')) }); return { t: '쌓이는 이자', a: '', b: '이자', L: o }; },
    compound: function () { var p = v('compPrincipal'), r = v('compRate') / 100, n = Math.min(60, parseInt($('compYears').value, 10)); return { t: '불어나는 돈', a: '원금', b: '수익', L: grow(n, function (i) { return { l: i + '년', a: p, b: p * Math.pow(1 + r, i) - p }; }, 1) }; },
    savings: function () { var p = v('monthly'), n = Math.min(600, parseInt($('months').value, 10)), r = v('rate') / 1200, s = $('type').value === 'simple', st = stepOf(n); return { t: '모이는 돈', a: '넣은 돈', b: '이자(세전)', L: grow(n, function (i) { var it = 0; if (s) it = p * i * (i + 1) / 2 * r; else { for (var k = 1; k <= i; k++) it += p * Math.pow(1 + r, k); it -= p * i; } return { l: lab(i, st), a: p * i, b: it }; }, st) }; },
    deposit_interest: function () { var p = v('diP'), r = v('diR') / 100, n = Math.min(600, parseInt($('diN').value, 10)), s = $('diT').value === 'simple', st = stepOf(n); return { t: '불어나는 돈', a: '맡긴 돈', b: '이자(세전)', L: grow(n, function (i) { return { l: lab(i, st), a: p, b: s ? p * r * i / 12 : p * (Math.pow(1 + r / 12, i) - 1) }; }, st) }; },
    savings_goal_monthly: function () { var G = v('sg1'), n = Math.min(600, v('sg2')), r = v('sg3') / 1200, t = parseFloat($('sg4').value), P = G / (n + r * n * (n + 1) / 2 * (1 - t)), st = stepOf(n); return { t: '목표까지 모이는 돈', a: '넣은 돈', b: '이자(세후)', L: grow(n, function (i) { return { l: lab(i, st), a: P * i, b: P * r * i * (i + 1) / 2 * (1 - t) }; }, st) }; }
  };
  var gbox = null, pick = -1;
  function graph() {
    var f = GR[pg]; if (!f) return; var g = null; try { g = f(); } catch (e) {} if (!g || g.L.length < 2 || g.L.some(function (x) { return !isFinite(x.a + x.b); })) { if (gbox) gbox.hidden = true; return; }
    if (!gbox) { gbox = doc.createElement('section'); gbox.className = 'cp-g'; holder.insertAdjacentElement('afterbegin', gbox); ev('calc_graph'); } gbox.hidden = false;
    var L = g.L, W = 640, H = 220, mx = Math.max.apply(null, L.map(function (x) { return x.a + x.b; })) || 1, bw = W / L.length, w = Math.max(2, Math.min(44, bw - Math.max(2, bw * .22))), y = function (n) { return n / mx * (H - 8); }; if (pick < 0 || pick >= L.length) pick = /째$/.test(L[0].l) ? 0 : L.length - 1;
    var bars = L.map(function (x, i) { var X = i * bw + (bw - w) / 2, ha = y(x.a), hb = y(x.b), gap = ha > 3 && hb > 3 ? 2 : 0; return '<g class="' + (i === pick ? 'on' : '') + '"><rect class="h" x="' + (i * bw).toFixed(1) + '" y="0" width="' + bw.toFixed(1) + '" height="' + H + '" data-i="' + i + '"/><rect class="a" x="' + X.toFixed(1) + '" y="' + (H - ha).toFixed(1) + '" width="' + w.toFixed(1) + '" height="' + ha.toFixed(1) + '"/><rect class="b" x="' + X.toFixed(1) + '" y="' + (H - ha - hb).toFixed(1) + '" width="' + w.toFixed(1) + '" height="' + Math.max(0, hb - gap).toFixed(1) + '"/></g>'; }).join('');
    gbox.innerHTML = '<h3>' + g.t + '</h3><p class="lg">' + (g.a ? '<span class="a">' + g.a + '</span>' : '') + '<span class="b">' + g.b + '</span></p><svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="' + g.t + ' 막대 그림. 자세한 값은 아래 표에 있습니다" preserveAspectRatio="none">' + bars + '</svg><p class="ax"><span>' + L[0].l + '</span><span>' + L[L.length - 1].l + '</span></p><input type="range" min="0" max="' + (L.length - 1) + '" value="' + pick + '" aria-label="볼 때 고르기"><p class="rd" role="status"></p><details><summary>표로 보기</summary><table><thead><tr><th scope="col">때</th>' + (g.a ? '<th scope="col">' + g.a + '</th>' : '') + '<th scope="col">' + g.b + '</th></tr></thead><tbody>' + L.map(function (x) { return '<tr><th scope="row">' + x.l + '</th>' + (g.a ? '<td>' + won(x.a) + '</td>' : '') + '<td>' + won(x.b) + '</td></tr>'; }).join('') + '</tbody></table></details>';
    var rd = gbox.querySelector('.rd'), sl = gbox.querySelector('input'), show = function (i) { pick = i; var x = L[i]; sl.value = i; sl.setAttribute('aria-valuetext', x.l); [].forEach.call(gbox.querySelectorAll('svg g'), function (e, k) { e.setAttribute('class', k === i ? 'on' : ''); }); rd.innerHTML = '<b>' + x.l + '</b> ' + (g.a ? g.a + ' ' + man(x.a) + '원 · ' : '') + g.b + ' ' + man(x.b) + '원' + (x.x ? '<small>' + x.x + '</small>' : ''); };
    gbox.querySelector('svg').addEventListener('click', function (e) { var i = e.target.getAttribute('data-i'); if (i != null) show(+i); }); sl.addEventListener('input', function () { show(+sl.value); }); show(pick);
  }

  /* ---------- E18 두 조건: 지금 결과를 붙잡아 두고 바꾼 결과와 차이를 보인다 ---------- */
  var first = null, cbox = null;
  var rows = function () { return C.lines().split('\n').map(function (x) { var i = x.indexOf(':'); return i > 0 ? [x.slice(0, i).trim(), x.slice(i + 1).trim()] : null; }).filter(Boolean).slice(0, C.app ? 1 : 8); };
  var num = function (t) { var m = /^[약\s]*([−\-]?[\d,]+(?:\.\d+)?)\s*(만\s*)?(.*)$/.exec(t); return m ? [parseFloat(m[1].replace(/,/g, '').replace('−', '-')) * (m[2] ? 1e4 : 1), m[3].replace(/\s*\(.*$/, '').trim()] : null; };
  var given = function () { return [].filter.call(C.box.querySelectorAll('input,select'), function (x) { return x.getClientRects().length && x.type !== 'checkbox' && x.type !== 'range' && !x.closest('.cp'); }).map(function (x) { return [C.labelOf(x).replace(/\s*\([^()]*\)\s*$/, ''), x.tagName === 'SELECT' ? x.options[x.selectedIndex].text : x.value, x]; }); };
  var sh = function (t) { var a = num(t); return a && /^원/.test(a[1]) && Math.abs(a[0]) >= 1e8 ? man(a[0]) + '원' : t; };
  function compare() {
    if (!first) return; var now = rows(), g = given(), ch = g.filter(function (x) { var o = first.g.filter(function (y) { return y[2] === x[2]; })[0]; return o && o[1] !== x[1]; }), esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); }, fm = function (x) { return isFinite(x) && x !== '' ? (+x).toLocaleString() : x; };
    if (!cbox) { cbox = doc.createElement('section'); cbox.className = 'cp-c'; holder.appendChild(cbox); }
    cbox.innerHTML = '<h3>두 조건 견주기</h3>' + (ch.length ? '<p>' + ch.map(function (x) { var o = first.g.filter(function (y) { return y[2] === x[2]; })[0]; return esc(x[0]) + ' <b>' + esc(fm(o[1])) + ' → ' + esc(fm(x[1])) + '</b>'; }).join('<br>') + '</p>' : '<p>위에서 값을 바꾸면 차이가 여기에 나와요</p>') + '<table><thead><tr><th scope="col"><span class="at-sr">항목</span></th><th scope="col">처음</th><th scope="col">바꾼 뒤</th></tr></thead><tbody>' + first.r.map(function (x, i) { var y = now[i] && (now[i][0] === x[0] || now.length === first.r.length) ? now[i] : now.filter(function (z) { return z[0] === x[0]; })[0]; if (!y) return ''; var a = num(x[1]), b = num(y[1]), d = a && b && a[1] === b[1] ? b[0] - a[0] : null; return '<tr><th scope="row">' + esc(y[0].replace(/\s*\([^()]*\)$/, '')) + '</th><td>' + esc(sh(x[1])) + '</td><td>' + esc(sh(y[1])) + (d ? '<em>' + (d > 0 ? '+' : '−') + (/^원/.test(a[1]) && Math.abs(d) >= 1e4 ? man(Math.abs(d)) + '원' : (Math.round(Math.abs(d) * 100) / 100).toLocaleString() + a[1]) + '</em>' : '') + '</td></tr>'; }).join('') + '</tbody></table><button type="button">그만 견주기</button>';
    cbox.querySelector('button').addEventListener('click', function () { first = null; cbox.remove(); cbox = null; cmp.hidden = false; cmp.focus(); });
  }
  var cmp = doc.createElement('button'); cmp.type = 'button'; cmp.textContent = '다른 조건과 비교';
  cmp.addEventListener('click', function () { first = { r: rows(), g: given() }; cmp.hidden = true; compare(); ev('calc_compare'); var f = given().filter(function (x) { return x[2].tagName === 'INPUT'; })[0]; cbox.scrollIntoView({ block: 'nearest' }); });
  if (rows().length > 0 && given().length > 0 && !/_vs_|compare/.test(location.pathname)) C.tail.insertBefore(cmp, C.tail.querySelector('small'));

  /* ---------- E19 거꾸로: 그 쪽 계산식을 돌려 맞는 값을 찾는다 ---------- */
  var RV = {
    loan: { q: '달마다 갚을 수 있는 돈', i: 'principal', o: 'monthlyPayment', r: '빌릴 수 있는 돈', hi: 1e11 },
    car_installment: { q: '달마다 낼 수 있는 돈', i: 'ciP', o: 'ciOut', r: '살 수 있는 차값', hi: 1e10 },
    jeonse_loan_interest: { q: '달마다 낼 수 있는 이자', i: 'jlA', o: 'jlOut', r: '빌릴 수 있는 돈', hi: 1e11 },
    compound: { q: '모으고 싶은 돈', i: 'compPrincipal', o: 'compTotal', r: '처음에 넣을 돈', hi: 1e11, up: 1 },
    savings: { q: '만기에 받고 싶은 돈', i: 'monthly', o: 'total', r: '달마다 넣을 돈', hi: 1e10, up: 1 },
    deposit_interest: { q: '받고 싶은 이자(세후)', i: 'diP', o: 'diNet', r: '맡길 돈', hi: 1e12, up: 1 },
    salary: { q: '받고 싶은 달 실수령액', i: 'amt', o: 'net', r: '필요한 급여', hi: 1e5, unit: 1e4, up: 1, inp: 1 }
  }, rv = RV[pg];
  if (rv && $(rv.i) && $(rv.o)) {
    var s = doc.createElement('section'); s.className = 'cp-r'; s.innerHTML = '<h3>거꾸로 계산하기</h3><label for="cp-in">' + rv.q + ' (원)</label><div><input id="cp-in" type="text" inputmode="numeric" autocomplete="off" placeholder="' + (rv.o === 'diNet' ? '1,000,000' : /total|Total/.test(rv.o) ? '50,000,000' : rv.i === 'amt' ? '3,000,000' : '1,000,000') + '"><button type="button">찾기</button></div><p role="status"></p>'; holder.appendChild(s);
    var inp = s.querySelector('input'), msg = s.querySelector('p'), T = $(rv.i), read = function () { return parseFloat($(rv.o).textContent.replace(/[^\d.\-]/g, '')); };
    var set = function (x) { T.value = x; if (rv.inp) T.dispatchEvent(new Event('input', { bubbles: true })); else C.press(C.btns[0]); return read(); };
    inp.addEventListener('input', function (e) { e.stopPropagation(); var n = +inp.value.replace(/\D/g, ''); inp.value = n ? n.toLocaleString() : ''; }); inp.addEventListener('change', function (e) { e.stopPropagation(); });
    var go = function () { var goal = +inp.value.replace(/\D/g, ''); if (!goal) { inp.focus(); return; } var keep = T.value, lo = 0, hi = rv.hi, k, u = rv.unit || 1, x;
      if (!(set(hi) >= goal)) { set(keep); msg.textContent = '이 조건으로는 맞는 값을 찾지 못했어요. 금액을 바꿔 보세요'; return; }
      for (k = 0; k < 60 && hi - lo > (u > 1 ? .5 : 1); k++) { x = (lo + hi) / 2; if (set(x) >= goal) hi = x; else lo = x; }
      var R = u > 1 ? 1 : (rv.up ? (hi >= 1e6 ? 1e4 : 100) : (lo >= 1e6 ? 1e4 : 100)); x = rv.up ? Math.ceil(hi / R) * R : Math.floor(hi / R) * R; if (!(x > 0)) { set(keep); msg.textContent = '금액이 너무 작아 찾지 못했어요'; return; }
      var got = set(x); T.dispatchEvent(new Event('change', { bubbles: true })); T.dispatchEvent(new Event('input', { bubbles: true })); var md = rv.i === 'amt' && doc.querySelector('#mode .on'); msg.innerHTML = '<b>' + rv.r + ' ' + (md ? md.textContent.trim() + ' ' : '') + '약 ' + man(x * u) + '원</b> 위 칸에 넣어 두었어요. 이때 결과는 ' + won(got) + '이에요'; ev('calc_reverse'); graph(); compare(); };
    s.querySelector('button').addEventListener('click', go); inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); go(); } });
  }

  /* 결과가 바뀌면 그림과 견주기도 */
  var tm = 0, upd = function () { clearTimeout(tm); tm = setTimeout(function () { graph(); compare(); if (more) more.upd(); if (next) next.upd(); }, 120); }, more = null, next = null;
  C.out().forEach(function (r) { new MutationObserver(function (l) { if (l.some(function (m) { return !holder.contains(m.target) && !C.tail.contains(m.target); })) upd(); }).observe(r, { childList: true, subtree: true, characterData: true }); });
  graph();
  /* 2026-12-29 E26~E29 밀어 보기·그림 저장·다음 계산기로·표에서 내 값 */
  var ns = doc.createElement('script'); ns.src = '/assets/calc-next.js?v=1229b'; ns.async = true; ns.onload = function () { try { next = window.atCalcNext(C, holder, { ev: ev, man: man }); window.__calcNext = next; } catch (e) { console.error(e); } }; doc.head.appendChild(ns);
  /* 2026-12-28 E20~E24 엑셀·모아 보기·푼 과정·모을 돈: 있는 쪽에서만 받는다 */
  if (C.cost || /^(loan|car_installment|card_installment|savings|compound|deposit_interest|severance|acquisition_tax|kerosene_heating_cost|gas_bill|fuel_economy|electricity_bill|heater_electricity_cost|discount_rate|stock_average_price|jeonwolse_conversion|wind_chill|apartment_fee_per_area|jeonse_loan_interest|savings_goal_monthly|brokerage_fee|percent)$/.test(pg)) { var ms = doc.createElement('script'); ms.src = '/assets/calc-more.js?v=1228'; ms.async = true; ms.onload = function () { try { more = window.atCalcMore(C, holder, { pg: pg, $: $, v: v, won: won, man: man, ev: ev }); window.__calcMore = more; } catch (e) { console.error(e); } }; doc.head.appendChild(ms); }
};
