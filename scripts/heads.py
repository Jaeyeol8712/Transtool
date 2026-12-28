# -*- coding: utf-8 -*-
"""F42 글 속 소제목 → assets/search-heads.json {주소: [[자리(없으면 0), 소제목], ...]}. 자리가 없으면 글 쪽의 site.js 가 #h=소제목 으로 찾아 펼친다. 찾기 쪽(search.html)에서 필요할 때만 받는다. 글(html)은 바꾸지 않는다. 묶기 맨 끝에 돈다."""
import html, json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = re.compile(r'^(근거 자료|출처|자주 묻는 질문|이 글의 기준|함께 보면 좋은 글|이어서 보기|관련 글|참고 자료|마무리|한눈에 보기|먼저 알아둘 것|이 글의 목차|사용 방법|계산 방법|더 알아보기|다른 |내 블로그에|머무는 시간·요금)')


def text(s):
    s = re.sub(r'<span[^>]*class="b-num"[^>]*>.*?</span>|<span[^>]*aria-hidden="true"[^>]*>.*?</span>|<svg.*?</svg>', '', s, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).strip()


def heads(t):
    m = re.search(r'<main\b.*?</main>', t, re.S); t = m.group() if m else t
    t = re.split(r'<section class="(?:nx-end|at-related|at-box)', t)[0]
    t = re.sub(r'<(script|style|nav)\b.*?</\1>', '', t, flags=re.S); out, seen, sec = [], set(), ''
    for m in re.finditer(r'<(section|h2|h3|summary)\b([^>]*)>', t):
        tag, i = m[1], re.search(r'\bid="([\w-]+)"', m[2])
        if tag == 'section': sec = i[1] if i else ''; continue
        e = t.find(f'</{tag}>', m.end()); raw = t[m.end():e] if e > 0 else ''; x = text(raw)
        if not 1 < len(x) <= 60 or '<h3' in raw or SKIP.match(x): continue
        own = i[1] if i else sec if tag == 'h2' else ''
        if tag == 'h2': out = [y for y in out if y[1] != x or y[0]]; sec = ''
        if x in seen and not own: continue
        seen.add(x); out.append([own, x] if own else [0, x])
    return out[:40]


def run():
    I = json.load(open(os.path.join(ROOT, 'assets/search-index.json'), encoding='utf-8')); R = {}
    for it in I:
        u = it['u']; f = os.path.join(ROOT, u.lstrip('/'))
        if not re.fullmatch(r'/[\w-]+\.html', u) or not os.path.exists(f): continue
        h = heads(open(f, encoding='utf-8').read())
        if h: R[u] = h
    p = os.path.join(ROOT, 'assets/search-heads.json'); s = json.dumps(R, ensure_ascii=False, separators=(',', ':'))
    if not os.path.exists(p) or open(p, encoding='utf-8').read() != s: open(p, 'w', encoding='utf-8').write(s)
    return len(R), sum(map(len, R.values())), len(s.encode())


if __name__ == '__main__': print('소제목', run())
