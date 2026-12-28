# -*- coding: utf-8 -*-
"""U30 기준값 한곳: scripts/rates.json → 계산기 5개. python3 scripts/rates.py (넣기) · python3 scripts/rates.py --check (어긋난 곳만 보기)"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(os.path.join(ROOT, 'scripts', 'rates.json'), encoding='utf-8')); A, B = R['2026'], R['2027']
g = lambda v: repr(v) if isinstance(v, int) else f'{v:.6f}'.rstrip('0').rstrip('.')
same = lambda k: g(A[k]) if A[k] == B[k] else sys.exit(f'{k} 값이 해마다 달라졌습니다. 이 계산기의 식을 먼저 고쳐야 합니다(four_insurance·bonus_net_pay)')
num = r'[\d.]+'


def rules():
    r = lambda n, y: (r'(var ' + n + r'=\{np:)' + num + r'(, *hi:)' + num + r'(, *ltc:)' + num + r'(, *ei:)' + num + r'(, *npMin:)' + num + r'(, *npMax:)' + num, lambda m: ''.join(m[i] + g(y[k]) for i, k in enumerate(['np', 'hi', 'ltc', 'ei', 'npMin', 'npMax'], 1)))
    return {
        'salary_calculator': [r('R26', A), r('R27', B)],
        'four_insurance_calculator': [(r'(FI_R=\{2026:\{np:)' + num + r'(,lt:)' + num + r'(\},2027:\{np:)' + num + r'(,lt:)' + num, lambda m: m[1] + g(A['np']) + m[2] + g(A['ltc']) + m[3] + g(B['np']) + m[4] + g(B['ltc'])),
                                      (r'(hi=f10\(p\*)' + num, lambda m: m[1] + same('hi')), (r'(ei=f10\(p\*)' + num, lambda m: m[1] + same('ei')), (r'(Math\.max\(p,)' + num + r'(\),)' + num, lambda m: m[1] + same('npMin') + m[2] + same('npMax'))],
        'bonus_net_pay_calculator': [(r'(np=Math\.min\(m,)' + num + r'(\)\*\(BN27\?)' + num + '(:)' + num + r'(\),hi=m\*)' + num, lambda m: m[1] + same('npMax') + m[2] + g(B['np']) + m[3] + g(A['np']) + m[4] + same('hi')),
                                     (r'(hi\*\(BN27\?)' + num + '(:)' + num + r'(\)\+m\*)' + num, lambda m: m[1] + g(B['ltc']) + m[2] + g(A['ltc']) + m[3] + same('ei'))],
        'holiday_pay_calculator': [(r'(MW=MY===2027\?)' + num + '(:)' + num, lambda m: m[1] + g(B['wage']) + m[2] + g(A['wage']))],
        'unemployment_benefit_calculator': [(r'(2026:\{hi:)' + num + '(,lo:)' + num + '(,min:)' + num, lambda m: m[1] + g(A['ubHi']) + m[2] + g(A['ubLo']) + m[3] + g(A['wage'])), (r'(2027:\{hi:)' + num + '(,lo:)' + num + '(,min:)' + num, lambda m: m[1] + g(B['ubHi']) + m[2] + g(B['ubLo']) + m[3] + g(B['wage']))],
    }


def run(check=False):
    bad = []
    q = os.path.join(ROOT, 'assets/calc-more.js'); s = open(q, encoding='utf-8').read()   # E21 퇴사할 때 받을 돈의 하루 상한·하한
    t, n = re.subn(r'(2026: \[)' + num + ', ' + num + r'(\], 2027: \[)' + num + ', ' + num, lambda m: f"{m[1]}{g(A['ubHi'])}, {g(A['ubLo'])}{m[2]}{g(B['ubHi'])}, {g(B['ubLo'])}", s)
    if n != 1: bad.append('calc-more.js: 실업급여 하루 금액 자리를 찾지 못함')
    elif t != s:
        if check: bad.append('calc-more.js: rates.json 과 값이 다름')
        else: open(q, 'w', encoding='utf-8').write(t); print('고침 calc-more.js')
    for f, L in rules().items():
        for p in (f'src/tools/{f}.html', f'{f}.html', f'embed/{f}.html'):
            q = os.path.join(ROOT, p)
            if not os.path.exists(q): continue
            s = t = open(q, encoding='utf-8').read()
            for rx, fn in L:
                t, n = re.subn(rx, fn, t)
                if n < 1: bad.append(f'{p}: 값을 넣을 자리를 찾지 못함 ({rx[:28]}…)')
            if t != s:
                if check: bad.append(f'{p}: rates.json 과 값이 다름')
                else: open(q, 'w', encoding='utf-8').write(t); print('고침', p)
    return bad


if __name__ == '__main__':
    b = run('--check' in sys.argv)
    for x in b: print('✗', x)
    if not b: print('기준값: 계산기와 모두 같음')
    sys.exit(1 if b else 0)
