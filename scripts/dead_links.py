# -*- coding: utf-8 -*-
"""C14 없어진 바깥 링크를 뺀다. 출처 이름은 그대로 두고 '(지금은 없는 쪽)'만 붙인다. scripts/dead_links.json 의 값에 새 주소를 적으면 그 주소로 바꾼다."""
import glob, html, json, os, re


def run(root):
    D = json.load(open(os.path.join(root, 'scripts', 'dead_links.json'), encoding='utf-8'))['url']; n = f = 0
    if not D: return 0, 0
    K = {html.escape(u, quote=False): v for u, v in D.items()} | dict(D)
    rx = re.compile(r'<a\b([^>]*?)href="([^"]+)"([^>]*)>(.*?)</a>', re.S)
    for p in glob.glob(os.path.join(root, '*.html')):
        s = open(p, encoding='utf-8').read()
        if not any(u in s for u in K): continue
        c = [0]

        def sub(m):
            u = m[2].split('#')[0]
            if u not in K: return m[0]
            c[0] += 1
            return f'<a{m[1]}href="{html.escape(K[u])}"{m[3]}>{m[4]}</a>' if K[u] else f'<span class="gone">{m[4]} (지금은 없는 쪽)</span>'
        t = rx.sub(sub, s)
        if c[0]: open(p, 'w', encoding='utf-8').write(t); n += c[0]; f += 1
    return n, f
