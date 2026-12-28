# -*- coding: utf-8 -*-
"""꿀팁의 짧은 말 (2026-12-28 대표 '글보다 한눈에'). 장소 화면에는 짧은 말이 먼저 보이고, 누르면 원문 전체가 나온다.

쓰는 법(klink/around.json 이 새로 만들어진 뒤에)
  python3 scripts/klink/tools/tips_short.py            짧은 말이 없는 긴 꿀팁을 '장소id|순번|원문' 으로 보여 준다
  python3 scripts/klink/tools/tips_short.py add 파일    '장소id|순번|짧은 말' 줄을 넣는다
쓰는 규칙: 20자 안팎(30자까지), 원문에 있는 사실만, 시간·전화·쉬는 날·경고는 남긴다, '…'로 자르지 않는다.
자료(build/tips_short.json)는 {장소: {원문 표시: 짧은 말}}. 원문이 한 글자라도 바뀌면 표시가 달라져 저절로 빠지고, 화면에는 원문이 그대로 나온다."""
import json, os, re, sys, zlib
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); F = os.path.join(ROOT, 'build', 'tips_short.json')
AROUND = os.path.join(ROOT, '..', '..', 'klink', 'around.json'); LONG = 17
mark = lambda t: format(zlib.crc32(t.encode('utf-8')) & 0xffffffff, '08x')
load = lambda: json.load(open(F, encoding='utf-8')) if os.path.exists(F) else {}


def bad(short, full):
    """짧은 말이 규칙에 맞지 않으면 까닭을 돌려준다"""
    if not short or len(short) > 32: return '길이'
    if '…' in short or '|' in short: return '줄임표'
    n = re.sub(r'[^0-9]+', ' ', full.replace(',', '')).split(); n += [str(int(x) + 12) for x in n if int(x) < 12 and '오후' in full] + [x.lstrip('0') for x in n]
    miss = [x for x in re.sub(r'[^0-9]+', ' ', short.replace(',', '')).split() if x not in n and x != '00' and not ('한 시간' in full and x == '1')]
    return '원문에 없는 숫자 ' + '·'.join(miss) if miss else ''


def save(D, spots):
    out = {}
    for i in sorted(D):
        live = {mark(t) for t in ((spots.get(i) or {}).get('s') or {}).get('tips') or []}
        m = {k: v for k, v in D[i].items() if k in live}
        if m: out[i] = m
    open(F, 'w', encoding='utf-8').write('{\n' + ',\n'.join(json.dumps(i, ensure_ascii=False) + ': ' + json.dumps(m, ensure_ascii=False) for i, m in out.items()) + '\n}\n')
    return out


if __name__ == '__main__':
    S, D = json.load(open(AROUND, encoding='utf-8'))['spots'], load()
    tips = lambda i: ((S.get(i) or {}).get('s') or {}).get('tips') or []
    if sys.argv[1:2] == ['add']:
        E, n = [], 0
        for l in open(sys.argv[2], encoding='utf-8'):
            if not l.strip(): continue
            i, k, s = l.rstrip('\n').split('|', 2); t = tips(i); k = int(k)
            if k >= len(t): E.append(f'{i}|{k}: 없는 꿀팁'); continue
            b = bad(s.strip(), t[k])
            if b: E.append(f'{i}|{k}: {b} → {s} ← {t[k]}'); continue
            D.setdefault(i, {})[mark(t[k])] = s.strip(); n += 1
        if E: raise SystemExit('넣지 않았습니다\n- ' + '\n- '.join(E))
        save(D, S); print('넣은 짧은 말', n)
    left = [(i, k, t) for i in sorted(S) for k, t in enumerate(tips(i)) if len(t) > LONG and mark(t) not in D.get(i, {})]
    print('\n'.join(f'{i}|{k}|{t}' for i, k, t in left)); print('짧은 말이 없는 긴 꿀팁', len(left), '개', file=sys.stderr)
