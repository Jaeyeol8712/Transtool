/* 새 계산기 겉틀의 움직임 (2026-12-30): 숫자판, 둘·셋 중 고르기, 맨 위 큰 숫자 크기 맞추기. 계산은 하지 않는다(식은 쪽 안에 그대로) */
(function () {
  var box = document.querySelector('.at-tool.cu'); if (!box) return;
  var all = function (q, e) { return [].slice.call((e || box).querySelectorAll(q)); }, touch = window.matchMedia && matchMedia('(pointer:coarse)').matches;
  var fire = function (el, t) { var e = new Event(t, { bubbles: true }); e.cu = 1; el.dispatchEvent(e); };
  /* 고르기: 원래 목록(select)은 그대로 두고 단추가 대신 고른다. 다른 기능이 값을 바꿔도 단추가 따라간다 */
  all('.cu-s').forEach(function (s) {
    var el = document.getElementById(s.dataset.for), B = all('button', s); if (!el) return;
    var draw = function () { B.forEach(function (b, i) { b.classList.toggle('on', i === el.selectedIndex); }); };
    B.forEach(function (b, i) { b.addEventListener('click', function (e) { e.stopPropagation(); if (el.selectedIndex === i) return; el.selectedIndex = i; fire(el, 'input'); fire(el, 'change'); }); });
    ['value', 'selectedIndex'].forEach(function (k) { var d = Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, k); Object.defineProperty(el, k, { configurable: true, enumerable: true, get: function () { return d.get.call(el); }, set: function (v) { d.set.call(el, v); draw(); } }); });
    el.addEventListener('change', draw); draw();
  });
  /* 맨 위 큰 숫자: 글자가 길면 줄인다 */
  var r = box.querySelector('.cu-d .result');
  if (r) {
    var big = function () { var v = r.querySelector('.result-value'); if (!v) return; var n = 0; v.textContent.trim().split('').forEach(function (c) { n += /[가-힣]/.test(c) ? 1.55 : /[,.]/.test(c) ? .45 : 1; }); r.style.setProperty('--fz', Math.max(20, Math.min(50, Math.floor((r.clientWidth || 300) / Math.max(n, 1) / .6))) + 'px'); };
    new MutationObserver(big).observe(r, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ['class'] }); addEventListener('resize', big); big();
  }
  /* 칸이 많아 결과가 화면 위로 지나갔으면, 계산을 누를 때 결과로 데려간다 */
  box.addEventListener('click', function (e) {
    var b = e.target.closest('.cu-f button'); if (!e.isTrusted || !b || b.closest('.cu-r,.at-ask,.at-prev,.at-uk')) return;
    setTimeout(function () { var d = box.querySelector('.cu-d .result.show'); if (!d || box.querySelector('.at-err')) return; var q = d.getBoundingClientRect(); if (q.top < 50) scrollBy({ top: q.top - 96, behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' }); }, 120);
  });
  var K = box.querySelector('.cu-k'); if (!K) return;
  var F = all('.cu-f .cu-r input'), cur = F[0], dot = false, step = 1e4, unit = 1, next = K.querySelector('[data-k=next]'), man = K.querySelector('[data-k=man]');
  var lab = function (el) { var l = el.closest('.cu-r').querySelector('label'); return l ? l.textContent : ''; };
  var show = function (el) {
    cur = el; dot = false; F.forEach(function (x) { x.closest('.cu-r').classList.toggle('on', x === el); });
    next.textContent = F.indexOf(el) === F.length - 1 ? '계산' : '다음'; if (!man) return;
    man.disabled = !/원/.test(lab(el)); unit = /만 ?원/.test(lab(el)) ? 1e4 : 1;                     /* 큰돈을 넣는 칸은 한 번에 크게 더한다 */
    var ph = (parseFloat(String(el.placeholder || '').replace(/[^\d.]/g, '')) || 0) * unit; step = ph >= 5e7 ? 1e7 : ph >= 5e6 ? 1e6 : 1e4;
    man.textContent = '+' + { 1e7: '1천만', 1e6: '100만', 1e4: '1만' }[step]; man.setAttribute('aria-label', man.textContent.slice(1) + ' 더하기');
  };
  F.forEach(function (x) { if (touch) x.setAttribute('inputmode', 'none'); x.addEventListener('focus', function () { if (touch) x.setAttribute('inputmode', 'none'); show(x); }); });
  K.addEventListener('pointerdown', function (e) { if (e.target.closest('button')) e.preventDefault(); });
  K.addEventListener('mousedown', function (e) { e.preventDefault(); });
  var put = function (v) { cur.value = cur.dataset.uk && /^\d+$/.test(v) ? Number(v).toLocaleString() : v; fire(cur, 'input'); };
  K.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return; e.stopPropagation();
    var k = b.dataset.k, v = String(cur.value || ''), i = F.indexOf(cur); if (!cur.closest('.cu-r.on')) show(cur);
    if (k === 'next') {
      if (i < F.length - 1) { show(F[i + 1]); if (document.activeElement && F.indexOf(document.activeElement) >= 0) cur.focus({ preventScroll: true }); return; }
      var go = all('.cu-f button').filter(function (x) { return !x.closest('.cu-s,.at-ask,.at-prev,.at-uk'); })[0]; if (go) go.click(); return;
    }
    if (k === 'prev') { if (i > 0) show(F[i - 1]); return; }
    if (k === 'clr') { dot = false; put(''); return; }
    if (k === 'del') { if (dot) { dot = false; return; } put(v.slice(0, -1).replace(/\.$/, '')); return; }
    if (k === 'man') { put(String((parseFloat(v) || 0) + step / unit)); return; }
    if (k === '.') { if (v.indexOf('.') < 0) { dot = true; if (!v) put('0'); } return; }
    if (v.replace(/\D/g, '').length + k.length > 13) return;
    if (dot) { v += '.'; dot = false; }
    put((v === '0' ? '' : v) + k === '00' ? '0' : (v === '0' ? '' : v) + k);
  });
  if (window.gtag) K.addEventListener('click', function once() { K.removeEventListener('click', once); gtag('event', 'calc_keypad', { calc: location.pathname }); });
  show(F.filter(function (x) { return !x.value; })[0] || F[0]);
})();
