#!/usr/bin/env python3
"""고친 쪽의 검색용 정보가 그대로인지 본다: python3 도구/seo_same.py <사이트 폴더> [견줄 기준=origin/main]
제목·h1·대표 주소·검색 허용·설명·수정일이 달라졌거나 구조화 데이터가 깨지면 알려 주고 1로 끝난다."""
import json, os, re, subprocess, sys
os.chdir(sys.argv[1]); base = sys.argv[2] if len(sys.argv) > 2 else 'origin/main'
sh = lambda *a: subprocess.run(['git', '-c', 'core.quotepath=off', *a], capture_output=True, text=True).stdout
def pick(t):
    g = lambda p: re.findall(p, t, re.S)
    return {'제목': g(r'<title>(.*?)</title>'), 'h1': [re.sub(r'<[^>]+>', '', x) for x in g(r'<h1[^>]*>(.*?)</h1>')], '대표 주소': g(r'<link rel="canonical"[^>]*>'), '검색 허용': g(r'<meta name="robots"[^>]*>'), '설명': g(r'<meta name="description"[^>]*>'), '수정일': g(r'"dateModified":\s*"[^"]*"')}
F = [f for f in sh('diff', '--name-only', base, '--', '*.html').split('\n') if f]; bad = []
for f in F:
    if not os.path.exists(f): bad.append((f, '삭제됨')); continue
    old = sh('show', f'{base}:{f}'); new = open(f, encoding='utf-8').read()
    if not old: bad.append((f, '새 쪽')); continue
    x, y = pick(old), pick(new); bad += [(f, k, x[k][:1], y[k][:1]) for k in x if x[k] != y[k]]
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', new, re.S):
        try: json.loads(m)
        except ValueError as e: bad.append((f, '구조화 데이터', str(e)))
print(f'바뀐 쪽 {len(F)} · 달라진 검색 정보 {len(bad)}'); [print(' ', *b) for b in bad[:12]]; sys.exit(bool(bad))
