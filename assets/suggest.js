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
  var setup = function (inp) {
    if (inp._sg) return; inp._sg = 1;
    var form = inp.form; if (!form) return;
    var box = document.createElement('ul'), at = -1, id = 'at-sg-' + Math.random().toString(36).slice(2, 7);
    box.className = 'at-sg'; box.id = id; box.setAttribute('role', 'listbox'); box.hidden = true; form.appendChild(box); form.classList.add('has-sg');
    inp.setAttribute('role', 'combobox'); inp.setAttribute('aria-autocomplete', 'list'); inp.setAttribute('aria-controls', id); inp.setAttribute('aria-expanded', 'false'); inp.setAttribute('autocomplete', 'off');
    var close = function () { box.hidden = true; at = -1; inp.setAttribute('aria-expanded', 'false'); inp.removeAttribute('aria-activedescendant'); };
    var draw = function () {
      var q = inp.value.trim(), r = find(q); at = -1;
      if (!r.length) { close(); return; }
      var re = null; try { re = new RegExp('(' + q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/\s+/g, '\\s*') + ')', 'i'); } catch (e) {}
      box.innerHTML = r.map(function (x, i) { return '<li role="option" id="' + id + i + '"><a href="' + esc(x.u) + '" tabindex="-1"><span>' + (re ? esc(x.t).replace(re, '<b>$1</b>') : esc(x.t)) + '</span><small>' + esc(x.s) + '</small></a></li>'; }).join('');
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
        [].forEach.call(a, function (x, i) { x.classList.toggle('on', i === at); x.setAttribute('aria-selected', i === at); }); inp.setAttribute('aria-activedescendant', id + at);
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
