/* 작은 화면 엔진: template.html 의 {{이름}}·sc-if·sc-for 를 값으로 채우고, 바뀐 곳만 고친다(움직임이 끊기지 않게). 글은 모두 글자로만 넣는다. */
const TPL = document.getElementById('tpl').content, HOLE = /\{\{\s*([\w.]+)\s*\}\}/g, ONE = /^\{\{\s*([\w.]+)\s*\}\}$/;
const get = (p, s) => p.split('.').reduce((a, k) => (a == null ? a : a[k]), s), fill = (t, s) => t.replace(HOLE, (_, p) => { const v = get(p, s); return v == null ? '' : v; });
function tree(n, s, out) {
  if (n.nodeType === 3) { const t = fill(n.data, s); if (t.trim() || n.data === ' ') out.push({ x: t }); return; }
  if (n.nodeType !== 1) return; const t = n.localName;
  if (t === 'sc-if') { if (get(ONE.exec(n.getAttribute('value'))[1], s)) n.childNodes.forEach(k => tree(k, s, out)); return; }
  if (t === 'sc-for') { const as = n.getAttribute('as'); (get(ONE.exec(n.getAttribute('list'))[1], s) || []).forEach(x => n.childNodes.forEach(k => tree(k, { ...s, [as]: x }, out))); return; }
  const v = { t, ns: n.namespaceURI, a: {}, e: {}, k: [] };
  for (const a of n.attributes) { if (/^on/i.test(a.name)) { const e = a.name.toLowerCase(); v.e[e === 'onchange' ? 'oninput' : e] = get(ONE.exec(a.value)[1], s) || null; } else v.a[a.name] = fill(a.value, s); }
  n.childNodes.forEach(k => tree(k, s, v.k)); out.push(v);
}
function make(v) { if (v.x !== undefined) return document.createTextNode(v.x); const e = document.createElementNS(v.ns, v.t); put(e, v); return e; }
function put(e, v) {
  const old = e._a || {};
  for (const k in v.a) { if (k === 'value' && 'value' in e) { if (e.value !== v.a[k]) e.value = v.a[k]; } else if (old[k] !== v.a[k]) e.setAttribute(k, v.a[k]); }
  for (const k in old) if (!(k in v.a)) e.removeAttribute(k);
  e._a = v.a; for (const k in v.e) e[k] = v.e[k]; for (const k in e._e || {}) if (!(k in v.e)) e[k] = null; e._e = v.e; kids(e, v.k);
}
function kids(p, vs) {
  vs.forEach((v, i) => { const c = p.childNodes[i]; if (!c) p.appendChild(make(v)); else if (v.x !== undefined) { if (c.nodeType === 3) { if (c.data !== v.x) c.data = v.x; } else p.replaceChild(make(v), c); } else if (c.nodeType === 1 && c.localName === v.t) put(c, v); else p.replaceChild(make(v), c); });
  while (p.childNodes.length > vs.length) p.removeChild(p.lastChild);
}
const ROOT = document.getElementById('root'); function paint(s) { const o = []; TPL.childNodes.forEach(k => tree(k, s, o)); kids(ROOT, o); }
