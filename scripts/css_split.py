# -*- coding: utf-8 -*-
"""2026-12-28 대표 컨펌 U27: 글 여는 양 줄이기. assets/site.css(모든 화면의 모양)에서 쪽 종류마다 쓰는 규칙만 골라 assets/css/<종류>.css 를 만든다.
고칠 때는 늘 assets/site.css 만 고친다. 여기서 만든 파일은 묶을 때마다 새로 만들어진다.
고르는 법: 규칙의 class·id 가 그 종류의 어느 글에도, 화면을 바꾸는 js 에도 없을 때만 뺀다. 조금이라도 모르면 남긴다. 순서는 그대로다."""
import glob, hashlib, os, re

KINDS = [('travel', r'travel-'), ('guide', r'guide[-_]'), ('shop', r'shop-'), ('calc', r'[a-z0-9_]+_(calculator|converter|counter|checker|generator|planner|teller|unse|bigyeol_2027)\.html$'), ('food', r'(season|seoul|jeju|jeonnam|gangnam|haeundae|yongsan|yeonsu|sokcho|gwangju|daejeon|jongno|mapo|seongdong|yeongdeungpo|seocho)(-|\.)|(bapjip|cafe|gogi|gukmul-myeon|hambak|iguk|sul-anju)\.html$')]


def kind(f):
    return next((k for k, r in KINDS if re.match(r, f)), 'page')


def blocks(s):
    """[(머리, 몸 또는 None)] 로 나눈다. 따옴표·괄호·주석 안의 중괄호는 세지 않는다"""
    out, i, n, st = [], 0, len(s), 0
    while i < n:
        c = s[i]
        if s.startswith('/*', i): j = s.find('*/', i); i = n if j < 0 else j + 2; continue
        if c in '"\'':
            j = i + 1
            while j < n and s[j] != c: j += 2 if s[j] == '\\' else 1
            i = j + 1; continue
        if c == ';': out.append((s[st:i + 1], None)); st = i + 1
        elif c == '{':
            d, j = 1, i + 1
            while j < n and d:
                if s.startswith('/*', j): j = s.find('*/', j) + 2; continue
                if s[j] in '"\'':
                    q = s[j]; j += 1
                    while j < n and s[j] != q: j += 2 if s[j] == '\\' else 1
                elif s[j] == '{': d += 1
                elif s[j] == '}': d -= 1
                j += 1
            out.append((s[st:i], s[i + 1:j - 1])); st = i = j; continue
        i += 1
    return out


def split_sel(h):
    o, d, st = [], 0, 0
    for i, c in enumerate(h):
        if c in '([': d += 1
        elif c in ')]': d -= 1
        elif c == ',' and not d: o.append(h[st:i]); st = i + 1
    return o + [h[st:]]


def used(sel, tok):
    s = re.sub(r'/\*.*?\*/', '', sel, flags=re.S); s = re.sub(r'\[[^\]]*\]', '', s)
    while True:   # :is(...)·:where(...)·:not(...)·:has(...) 안은 어느 하나만 맞아도 되므로 보지 않는다(남기는 쪽)
        t = re.sub(r':[\w-]+\([^()]*\)', '', s)
        if t == s: break
        s = t
    return all(x in tok for x in re.findall(r'[.#](-?[A-Za-z_][\w-]*)', s))


def purge(css, tok):
    o = []
    for h, b in blocks(css):
        t = re.sub(r'/\*.*?\*/', '', h, flags=re.S).strip()
        if b is None: o.append(t); continue
        if t.startswith('@'):
            if re.match(r'@(media|supports|layer|container)', t):
                x = purge(b, tok)
                if x: o.append(t + '{' + x + '}')
            else: o.append(t + '{' + b + '}')
            continue
        keep = [x.strip() for x in split_sel(t) if used(x, tok)]
        if keep: o.append(','.join(keep) + '{' + re.sub(r'/\*.*?\*/', '', b, flags=re.S).strip() + '}')
    return ''.join(o)


def run(root):
    css = open(os.path.join(root, 'assets/site.css'), encoding='utf-8').read()
    js = ' '.join(open(f, encoding='utf-8').read() for f in glob.glob(os.path.join(root, 'assets/*.js')))
    base = set(re.findall(r'[A-Za-z_][\w-]*', js)); pages, toks = {}, {}
    for p in glob.glob(os.path.join(root, '*.html')):
        h = open(p, encoding='utf-8').read(); f = os.path.basename(p)
        if not re.search(r'<link rel="stylesheet" href="/assets/(?:site|css/\w+)\.css', h): continue
        k = kind(f); pages.setdefault(k, []).append((p, h)); t = toks.setdefault(k, set(base))
        for x in re.findall(r'\b(?:class|id)="([^"]*)"', h): t.update(x.split())
        for x in re.findall(r'<script(?![^>]*(?:src|ld\+json))[^>]*>(.*?)</script>', h, re.S): t.update(re.findall(r'[A-Za-z_][\w-]*', x))
    os.makedirs(os.path.join(root, 'assets/css'), exist_ok=True); size = {}
    for k, L in pages.items():
        out = '/* scripts/css_split.py 가 assets/site.css 에서 만든다. 여기를 고치지 않는다 */\n' + purge(css, toks[k]); v = hashlib.md5(out.encode()).hexdigest()[:8]; size[k] = len(out.encode())
        open(os.path.join(root, f'assets/css/{k}.css'), 'w', encoding='utf-8').write(out)
        for p, h in L:
            n = re.sub(r'(<link rel="stylesheet" href=")/assets/(?:site|css/\w+)\.css(?:\?v=\w+)?"', rf'\1/assets/css/{k}.css?v={v}"', h)
            if n != h: open(p, 'w', encoding='utf-8').write(n)
    return size, len(css.encode())


if __name__ == '__main__':
    print(run(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')))
