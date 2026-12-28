'use strict';
/* ---------- 지도 경계선 나눠 받기 (속도 개선 2단계, 2026-12-05) ----------
   페이지에는 지역의 구역 이름·장소 목록만 넣고, 경계선(munis·neigh·water·구역 g)은 /klink/geo/<지역>.json 을
   그 지역 지도를 처음 그릴 때 받아 GEO.regions 에 채운다. 받기 전 호출은 받은 뒤 마지막 호출만 다시 실행한다. */
const GEO_WAIT = {};
const geoLazy = r => GEO.regions[r] && GEO.regions[r]._lazy;
function loadGeo(rs) {
  const need = [...new Set(rs)].filter(geoLazy);
  return Promise.all(need.map(r => GEO_WAIT[r] || (GEO_WAIT[r] = fetch(`/klink/geo/${r}.json?v=${window.__GEOV__ || 1}`)
    .then(x => { if (!x.ok) throw new Error(x.status); return x.json(); })
    .then(j => { const reg = GEO.regions[r]; reg.munis = j.munis || []; reg.neigh = j.neigh || []; reg.water = j.water || [];
      for (const d of reg.districts) { d.g = (j.dg || {})[d.id] || []; if (DISTRICTS[d.id]) DISTRICTS[d.id].g = d.g; } delete reg._lazy; })
    .catch(e => { delete GEO_WAIT[r]; throw e; }))));
}
(() => {
  let ticket = 0;
  const wrap = (obj, fn, regionsOf) => {
    const orig = obj[fn]; if (typeof orig !== 'function') return;
    obj[fn] = function (...a) {
      const t = ++ticket, rs = regionsOf(...a).filter(geoLazy);
      if (!rs.length) return orig.apply(obj, a);
      loadGeo(rs).then(() => { if (t === ticket) orig.apply(obj, a); }).catch(e => console.error('geo', e));
    };
  };
  for (const M of [MapSVG, MapGL]) {
    wrap(M, 'showRegion', r => [r]);
    wrap(M, 'showRoute', (plan, i) => [plan && plan.days[i] && plan.days[i].r]);
    for (const fn of ['showKorea', 'showWorld']) { const o = M[fn]; if (typeof o === 'function') M[fn] = function (...a) { const t = ++ticket; if (M !== MapSVG || GEO.korea) return o.apply(M, a);
      fetch(`/klink/geo/_base.json?v=${GEO.bv || 1}`).then(x => { if (!x.ok) throw new Error(x.status); return x.json(); }).then(j => { Object.assign(GEO, j); if (t === ticket) o.apply(M, a); }).catch(e => console.error('geo', e)); }; }
  }
})();
