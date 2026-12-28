# -*- coding: utf-8 -*-
"""F41 담아 둔 글로 일정 만들기: 글 → K링크 지역과 장소. klink/from.json {글: [지역, [장소 id, ...]]}. 묶기 맨 끝에 돌고 글(html)은 바꾸지 않는다."""
import glob, html, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.path.join(ROOT, 'scripts/klink/build')
N = lambda s: re.sub(r'[^0-9a-z가-힣]', '', s.lower())


def run():
    L = lambda f: json.load(open(os.path.join(B, f), encoding='utf-8'))
    reg = {r['id']: r['name'] for r in L('regions.json')}; P = L('places.json')
    by = {}
    for p in P: by.setdefault(p['r'], []).append(p)
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
        slug = os.path.basename(f)[:-5]
        if not re.match(r'(travel|season|guide)-', slug): continue
        t = open(f, encoding='utf-8').read(); m = re.search(r'href="/klink/#course-([a-z_]+)-0"[^>]*data-klink-kind="(\w+)"', t)
        r = m[1] if m else next((x for x in slug.split('-')[1:] if x in reg), None)
        if not r or r not in reg or (slug.startswith('guide-') and not m): continue
        full = bool(re.search(r'href="/klink/#course-[a-z_]+-0"[^>]*data-klink-kind="(?:course|preview)"', t)); ids = []
        if not full and not slug.startswith('guide-'):
            h = N(html.unescape(re.sub('<[^>]+>', '', (re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S) or ['', ''])[1])))
            for p in by.get(r, []):
                a = re.sub(r'\(.*?\)', '', p['n']['ko']).replace(reg[r], ''); k = N(a) if len(N(a)) > 1 else N(p['n']['ko']); w = N((a.split() or [''])[0])
                if len(k) > 1 and (k in h or (len(w) > 2 and w in h)): ids.append(p['id'])
        out[slug] = [r, ids[:4]] if ids else [r]
    p = os.path.join(ROOT, 'klink/from.json'); s = json.dumps(out, ensure_ascii=False, separators=(',', ':'))
    if not os.path.exists(p) or open(p, encoding='utf-8').read() != s: open(p, 'w', encoding='utf-8').write(s)
    return len(out), sum(len(v) > 1 for v in out.values()), len(s)


if __name__ == '__main__': print('글과 K링크', run())
