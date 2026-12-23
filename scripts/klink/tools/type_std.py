#!/usr/bin/env python3
"""K링크 글자 표준 (2026-12-23 대표: "폰트 스타일·크기 통일, K링크 전체 표준")
크기 5단계 · 굵기 3단계만 쓴다. 새 CSS·JS에 직접 숫자를 쓰면 build.py 가 멈춘다.

  --f1 26px  큰 제목    화면 제목, 큰 금액           굵기 800
  --f2 18px  중간 제목  구역·창·카드 묶음 제목        굵기 800
  --f3 16px  이름       목록 이름, 버튼, 금액, 입력    굵기 600 (본문 문장은 400)
  --f4 14px  본문       설명, 날짜, 칩, 작은 버튼     굵기 400 (누르는 것은 600)
  --f5 12px  작은 글    아래 탭 이름, 배지, 지도 이름표, 사진 출처, 주의 한 줄

  --w1 800 제목 · --w2 600 이름·버튼 · --w3 400 문장
예외(그림처럼 쓰는 것): 인트로 화면(.v2-splash), 기호 아이콘(× › + ‹).

  python3 tools/type_std.py          검사만
  python3 tools/type_std.py --fix    숫자를 가장 가까운 단계로 바꾼다
"""
import re, sys, os, glob
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'src')
SKIP = re.compile(r'splash|\.g-cl b|\.pin\b')
ICON = re.compile(r'\.(p2-x|t2-x|p2-ar|t2-ar|ar|ch|v3-plus|x|t2-pm|hd|r-x)\s*(?:$|,|:)|\.v3-cal \.m button|\.k-guest button|\.k-bud2 \.rows em')
def fs(v, clamp=False):
    v = float(v)
    return 'var(--f1)' if v >= 23 else 'var(--f2)' if v >= 18 else 'var(--f3)' if v >= 15 else 'var(--f4)' if v >= 12.5 else 'var(--f5)'
def fw(v):
    v = int(v); return 'var(--w1)' if v >= 800 else 'var(--w2)' if v >= 600 else 'var(--w3)'
def rules(css):
    """(선택자, 시작, 끝) — 주석을 지운 같은 길이 문자열에서 찾는다"""
    c = re.sub(r'/\*.*?\*/', lambda m: ' ' * len(m.group(0)), css, flags=re.S)
    return [(m.group(1).strip(), m.start(2), m.end(2)) for m in re.finditer(r'([^{}]+)\{([^{}]*)\}', c)]
BAD = re.compile(r'font-size:\s*(?!var\(--f|inherit|0\b)([^;}!]+)|font-weight:\s*(?!var\(--w|inherit)([^;}!]+)')
def fix_decl(d, sel):
    icon = bool(ICON.search(sel))
    if not icon:
        d = re.sub(r'font-size:\s*([\d.]+)px', lambda m: 'font-size:' + fs(m.group(1)), d)
        d = re.sub(r'font-size:\s*[\d.]*rem', 'font-size:var(--f4)', d)
        d = re.sub(r'font-size:\s*clamp\([^)]*?([\d.]+)px\)', lambda m: 'font-size:' + fs(m.group(1)), d)
    d = re.sub(r'font-weight:\s*(\d{3})', lambda m: 'font-weight:' + fw(m.group(1)), d)
    if not icon: d = re.sub(r'letter-spacing:\s*-?\.?\d*\.?\d+(?:px|em)(!important)?;?', '', d)
    return d
def main(fix):
    bad = []
    for f in ('style.css', 'v2.css'):
        p = os.path.join(SRC, f); s = open(p, encoding='utf-8').read(); out, last = [], 0
        for sel, a, b in rules(s):
            d = s[a:b]
            if SKIP.search(sel) or sel.startswith(':root'): continue
            if fix: out += [s[last:a], fix_decl(d, sel)]; last = b
            elif not ICON.search(sel): bad += [f'{f} {sel[-50:]} {m.group(0)}' for m in BAD.finditer(d)]
        if fix: open(p, 'w', encoding='utf-8').write(''.join(out) + s[last:])
    for p in glob.glob(os.path.join(SRC, '*.js')):
        s = open(p, encoding='utf-8').read(); n = s
        def one(m):
            return m.group(1) + (fs(m.group(2)) if m.group(1).startswith('font-size') else fw(m.group(2)))
        if fix:
            n = re.sub(r'(font-size:)\s*([\d.]+)px', one, n); n = re.sub(r'(font-weight:)\s*(\d{3})', one, n)
            if n != s: open(p, 'w', encoding='utf-8').write(n)
        else: bad += [f'{os.path.basename(p)} {m.group(0)}' for m in re.finditer(r'font-size:\s*[\d.]+px|font-weight:\s*\d{3}', s)]
    return bad
if __name__ == '__main__':
    b = main('--fix' in sys.argv)
    if '--fix' in sys.argv: b = main(False)
    print('글자 표준:', '모두 지킴' if not b else f'{len(b)}곳 어김'); [print(' ', x) for x in b[:40]]; sys.exit(1 if b else 0)
