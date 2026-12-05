# -*- coding: utf-8 -*-
"""사이트 내부 링크·이미지 점검 (2026-12-05). 모든 .html 의 href/src 중 aroundtool.com 내부 주소가 실제 파일로 있는지 본다.
사용: python3 scripts/linkcheck.py  → linkcheck.json (끊긴 링크: 주소 → 그 링크가 있는 페이지 목록)"""
import os, re, json, glob, html
from urllib.parse import urlparse, unquote
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
pages = [p for p in glob.glob('*.html') + glob.glob('*/index.html') + glob.glob('*/*.html') if not p.startswith(('node_modules', 'src/', 'scripts/'))]
attr = re.compile(r'''(?:href|src|content)\s*=\s*["']([^"'#]+)''', re.I)
srcset = re.compile(r'''srcset\s*=\s*["']([^"']+)''', re.I)
broken = {}
def exists(path):
    path = unquote(path.split('?')[0])
    if path.endswith('/'): path += 'index.html'
    f = path.lstrip('/')
    if not f: return True
    return os.path.exists(f) or os.path.exists(f + '.html') or os.path.exists(os.path.join(f, 'index.html'))
for pg in pages:
    s = open(pg, encoding='utf-8', errors='ignore').read()
    s = re.sub(r'(?s)<script\b[^>]*>.*?</script>', '', s)   # 스크립트 안 문자열은 제외(K링크 데이터 등)
    urls = attr.findall(s) + [u.strip().split(' ')[0] for m in srcset.findall(s) for u in m.split(',')]
    base = os.path.dirname(pg)
    for u in urls:
        u = html.unescape(u.strip()); u = re.sub(r'^\d+;\s*url=', '', u, flags=re.I)   # meta refresh
        if not u or u.startswith(('mailto:', 'tel:', 'javascript:', 'data:', '{', '$')): continue
        if u.startswith('http'):
            pu = urlparse(u)
            if pu.netloc not in ('www.aroundtool.com', 'aroundtool.com'): continue
            path = pu.path
        elif u.startswith('//'): continue
        elif u.startswith('/'): path = u
        else:
            if not re.search(r'\.(html|png|jpe?g|webp|svg|css|js|json|ico|xml|txt)$', u.split('?')[0], re.I): continue
            path = '/' + os.path.normpath(os.path.join(base, u)).replace('\\', '/')
        if path.startswith(('/cdn-cgi', '/klink/?')): continue
        if not exists(path): broken.setdefault(path, set()).add(pg)
out = {p: sorted(v)[:10] + ([f'...외 {len(v) - 10}곳'] if len(v) > 10 else []) for p, v in sorted(broken.items(), key=lambda x: -len(x[1]))}
json.dump({'pages': len(pages), 'broken': len(out), 'list': out}, open('/tmp/linkcheck.json', 'w'), ensure_ascii=False, indent=1)
print('pages', len(pages), 'broken targets', len(out))
for p, v in list(out.items())[:40]: print(len(broken[p]), p, '←', v[:2])
