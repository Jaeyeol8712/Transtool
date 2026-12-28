'use strict';
/* 2026-12-28 U25·U26: assets/site.js 끝의 것과 같다(K링크는 site.js 를 쓰지 않는다) */
(function () {
  var n = 0, seen = {}, ev = function (k, id, v) { if (window.gtag) gtag('event', k, { link_id: id, value: v }); };
  var clean = function (t) { return String(t || '').replace(/https?:\/\/[^\s?#]*\/|[?#]\S*/g, '').replace(/["'`“”‘’][^"'`“”‘’]*["'`“”‘’]/g, '…').replace(/\d{3,}/g, '#').replace(/[가-힣]{2,}/g, '…').slice(0, 80); };
  var bad = function (m, f, l) { var id = clean(m) + ' @' + clean(String(f || '').split('/').pop()) + ':' + (l || 0); if (n > 3 || seen[id] || /Script error|ResizeObserver|adsbygoogle|googletag|clarity|extension:/i.test(m + f)) return; seen[id] = 1; n++; ev('screen_error', id, 1); };
  addEventListener('error', function (e) { if (e.message) bad(e.message, e.filename, e.lineno); }); addEventListener('unhandledrejection', function (e) { var r = e.reason; bad(r && r.message || 'promise', (r && r.stack || '').split('\n')[1] || '', 0); });
  if (!window.PerformanceObserver) return; var lcp = 0, cls = 0, inp = 0, sent = 0, ob = function (t, f, o) { try { new PerformanceObserver(function (l) { l.getEntries().forEach(f); }).observe(Object.assign({ type: t, buffered: true }, o || {})); } catch (e) {} };
  ob('largest-contentful-paint', function (e) { lcp = e.startTime; }); ob('layout-shift', function (e) { if (!e.hadRecentInput) cls += e.value; }); ob('event', function (e) { if (e.interactionId) inp = Math.max(inp, e.duration); }, { durationThreshold: 40 });
  var go = function () { if (sent || document.visibilityState !== 'hidden' || !lcp) return; sent = 1; var g = function (v, a, b) { return v <= a ? 'good' : v <= b ? 'mid' : 'slow'; }; ev('speed_lcp', g(lcp, 2500, 4000), Math.round(lcp)); ev('speed_cls', g(cls, .1, .25), Math.round(cls * 1000)); if (inp) ev('speed_inp', g(inp, 200, 500), Math.round(inp)); };
  document.addEventListener('visibilitychange', go);
})();
