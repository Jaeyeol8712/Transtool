# -*- coding: utf-8 -*-
"""2026-12-29 대표 컨펌 R31: 같은 지역 말이 겹치는 글에서 그 지역 대표 글로 가는 본문 한 줄.
대표 글은 travel-<지역>.html 하나다. 맛집·제철·추천·입국 글이 그 글로 이어지게 해 검색어 하나에 우리 글끼리 다투지 않게 한다.
제목·주소·h1·글 삭제는 건드리지 않는다. 이미 본문에서 대표 글로 가는 글은 넣지 않는다."""
import glob, html, json, os, re
BLK = re.compile(r'<!-- at:main -->.*?<!-- /at:main -->\n?', re.S)
MORE = {'guide-singapore-sg-arrival-card.html': 'singapore', 'guide-kanazawa-from-tokyo.html': 'kanazawa'}
SKIP = re.compile(r'^(travel|story|mbti|index|k-)')


def run(root, write):
    rd = lambda f: open(os.path.join(root, f), encoding='utf-8').read()
    N = [(r['name'], r['id']) for r in json.loads(rd('scripts/klink/build/regions.json')) if os.path.exists(os.path.join(root, 'travel-' + r['id'] + '.html'))]
    n = {}
    for p in sorted(glob.glob(os.path.join(root, '*.html'))):
        f = os.path.basename(p)
        if SKIP.match(f): continue
        s = rd(f)
        if re.search(r'<meta[^>]+robots[^>]+noindex', s): continue
        t = html.unescape((re.search(r'<title>(.*?)</title>', s, re.S) or [0, ''])[1]); w = re.findall(r'[가-힣]+', t)[:3]
        got = MORE.get(f) or next((i for x in w for nm, i in N if not f.startswith(('guide-', 'shop-')) and not f.endswith('_calculator.html') and x in (nm, nm + '시', nm + '군')), None)
        u = BLK.sub('', s)
        if got:
            nm = next(a for a, b in N if b == got); m = re.search(r'<(?:main|article)[^>]*>(.*)</(?:main|article)>', u, re.S); b = re.sub(r'<!-- at:(\w+) -->.*?<!-- /at:\1 -->|<nav.*?</nav>|<aside.*?</aside>', '', m.group(1) if m else u, flags=re.S)
            b = '\n'.join(re.findall(r'<p[ >].*?</p>', b, re.S))
            a = re.search(r'<div class="at-answer[^"]*"[^>]*>.*?</div>', u, re.S)
            if f'/travel-{got}.html' not in b and a:
                u = u[:a.end()] + f'<!-- at:main --><p class="mn-l">{nm}에서 하루 일정을 짜려면 <a href="/travel-{got}.html">{nm} 여행 코스</a>를 보세요.</p><!-- /at:main -->' + u[a.end():]; n.setdefault(nm, []).append(f)
        if u != s: write(f, u)
    return n
