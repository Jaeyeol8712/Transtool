#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""진행 전 검토: 새 지시를 과거 기록과 대조한다. (대표 지시 2026-12-23)

team-ops 폴더에서
  python3 도구/precheck.py check "지시 내용" --also "비슷한 말, 다른 이름"
  python3 도구/precheck.py add X "무엇" "지금 기준" "이유·근거(날짜)" "찾는 말, 낱말+낱말"
  python3 도구/precheck.py again P03 "2026-12-24 무슨 일이 있었나"
  python3 도구/precheck.py test

check 에 --sheet <업무지시 탭을 get_values 로 받은 파일> 을 붙이면 지시 타임라인까지 찾는다.
종류: X 하지 않기로 한 일 · H 보류 · R 지금 규칙 · P 문제였던 일 · A 예약이 하는 일 · Q 여쭌 일
도구는 후보만 찾는다. 판정은 절차_사전검토.md 대로 읽고 한다.
"""
import argparse, contextlib, glob, io, json, math, os, re, subprocess, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER = os.path.join(ROOT, '검토대장.md')
CASES = os.path.join(ROOT, '도구', 'precheck_cases.txt')
MUST = os.path.join(ROOT, 'UX', '대표방향_필수기준.md')   # 2026-12-25 대표: 지시마다 반드시 본다
KIND = {'X': '⛔ 하지 않기로 한 일', 'H': '⏸ 보류 중', 'Q': '💬 전에 여쭌 일', 'P': '⚠️ 문제였던 일',
        'A': '⏰ 예약이 하는 일', 'R': '📏 지금 규칙'}
ORDER = 'XHQPAR'
SAME = [('케이링크', 'k링크'), ('k링크', 'klk'), ('klink', 'klk'),   # '링크'에 K링크가 헛걸리지 않게
        ('스레드', '쓰레드'), ('threads', '쓰레드'), ('인스타그램', '인스타'),
        ('타이틀', '제목'), ('엠비티아이', 'mbti'), ('유알엘', 'url'), ('팝업창', '팝업'), ('구글시트', '시트'), ('먹거리', '맛집'),
        ('글자', 'gja'), ('글씨', 'gsi'), ('글꼴', 'gkk'), ('댓글', 'dgl'), ('한글', 'hgl')]   # '글'에 헛걸리지 않게


# ───────── 글자 다루기
def norm(s, keep=False):
    """띄어쓰기·기호를 없앤 글자. keep=True 면 원문 위치표도 준다."""
    s = unicodedata.normalize('NFC', s).lower()
    out, pos = [], []
    for i, c in enumerate(s):
        if c == '\n' or re.match(r'[0-9a-z가-힣]', c):
            out.append(c); pos.append(i)
    t = ''.join(out)
    if keep:
        return t, pos
    for a, b in SAME:
        t = t.replace(a, b)
    return t


JOSA = sorted('에서는 에서도 으로는 으로도 이라고 이라는 까지는 부터는 에게는 에서 으로 까지 부터 에게 한테 이랑 하고 이나 라고 라는 '
              '처럼 보다 마다 대로 만큼 밖에 은 는 이 가 을 를 에 의 와 과 도 로 만 요 랑'.split(), key=len, reverse=True)
STOP = set('좀 그 이 저 것 거 수 더 잘 다 다시 지금 오늘 내일 이번 우리 모두 전부 전체 하나 하나만 때 및 또 그리고 그냥 바로 먼저 앞으로 '
           '계속 새로 새 어라운드툴 사이트 홈페이지 관련 부분 내용 정도 같은 같이 어떻게 이거 저거 그거 있는 없는 하는 되는 해서 하면 '
           '나오게 되게 있게 하게 수도 있도록 하도록 이걸 그걸 저걸 여기 거기 저기 이번엔 나중 원래 예전 하고 해도'.split())
OPEN = re.compile(r'\[ \]|진행 전|진행 예정|대기 \|')
DONE = re.compile(r'\[x\]|완료|적용|반영|배포|올림|고침|추가함|했음|끝')
WRITE = re.compile(r'새로|새글|써줘|써주|쓰자|써봐|써볼|작성|만들|추가|올려|올리')
ACT = re.compile(r'^(해줘|해주|해봐|하자|할게|해야|바꿔|바꾸|바꿀|변경|넣|빼|만들|올려|올리|올릴|고쳐|고치|줄여|줄이|늘려|늘리|켜|꺼|끄|시작|진행|'
                 r'맞추|맞춰|맞게|합치|합쳐|나누|나눠|통일|적용|추가|삭제|지워|지우|보여|보이|알려|확인|정리|필요|싶|부탁|써줘|써주|작성|수정|개선|검토|찾아|돌려|실행|반영|옮겨|옮기)')


ONE = set('글표색탭칸줄곳것수때날말앞뒤위옆안밖판창팁앱웹값집길개편건장쪽번명둘셋두세')      # 조사를 떼면 한 글자만 남는 말: 찾는 말로 쓰지 않는다


def words(q, docs=()):
    """지시에서 찾을 낱말. '인트로'처럼 조사로 끝나 보이는 이름은 기록에서 이름으로 쓰였으면 그대로 둔다."""
    out = []
    q = re.sub(r'https?://\S+|naver\.me/\S+', ' ', unicodedata.normalize('NFC', q))
    for tok in re.split(r'[^0-9A-Za-z가-힣]+', q):
        t = tok.lower()
        for j in JOSA:
            if t.endswith(j) and len(t) > len(j):
                stem = t[:-len(j)]
                if len(stem) == 1:
                    t = '' if stem in ONE else t
                elif len(j) > 1 or j in '에를을' or sum(1 for d in docs if re.search(f' {norm(t)}(?:는|은|가|이|를|을|의) ', d['w'] + ' ')) < 2:
                    t = stem
                break
        t = norm(t)
        if len(t) < 2 or t in STOP or t in out:
            continue
        out.append(t)
    return out


# ───────── 대장
def ledger():
    rows = []
    if os.path.exists(LEDGER):
        for n, l in enumerate(open(LEDGER, encoding='utf-8'), 1):
            m = re.match(r'- ([XHRPAQ]\d{2,}) \| (.+)', l.rstrip('\n'))
            if m:
                f = [x.strip() for x in m.group(2).split(' | ')]
                rows.append({'id': m.group(1), 'line': n, 'f': f, 'ok': len(f) == 4,
                             'keys': [k.strip() for k in f[-1].split(',') if k.strip()]})
    return rows


def view(q):
    """찾는 말과 견줄 두 모양: 붙여 쓴 글(#개 = 숫자+개), 낱말 첫머리를 아는 글"""
    unit = ''.join('\n#' + u for u in re.findall(r'\d+\s*(개|편|건|곳|쪽|장|번)', q))
    toks = ' '.join(norm(t) for t in re.split(r'[^0-9A-Za-z가-힣]+', unicodedata.normalize('NFC', q)) if t)
    return norm(q) + unit, ' ' + toks


def hit_keys(keys, v):
    """낱말 = 들어 있으면, 낱말+낱말 = 둘 다, ^낱말 = 낱말 첫머리일 때만, #개 = 숫자와 함께, -낱말 = 없을 때만"""
    def has(p):
        p = p.strip()
        if p[:1] == '-':
            return norm(p[1:]) not in v[0]
        if p[:1] == '^':
            return ' ' + norm(p[1:]) in v[1]
        if p[:1] == '#':
            return '#' + norm(p[1:]) in v[0]
        return bool(norm(p)) and norm(p) in v[0]
    return [k for k in keys if all(has(p) for p in k.split('+'))]


# ───────── 기록 모으기
def day(s, base=''):
    m = re.match(r'(?:\[.?\]\s*)?\(?(1[0-2])-(\d\d)\b', s)
    if m:
        return f'2026-{m.group(1)}-{m.group(2)}'
    m = re.search(r'(20\d\d-\d\d-\d\d)', s)
    if m:
        return m.group(1)
    m = re.search(r'(?:^|[(\[|\s])(1[0-2])[-/](\d\d)(?=[\s)\],|:·]|$)', s[:60])
    return f'2026-{m.group(1)}-{m.group(2)}' if m else base


def md_lines(path, fixed=False):
    """fixed=True 면 날짜는 늘 파일 이름의 날짜(일지)"""
    base = day(os.path.basename(path))
    for l in open(path, encoding='utf-8', errors='replace'):
        l = l.rstrip('\n')
        if l.startswith('#'):
            base = base if fixed else day(l, base)
            if not re.match(r'^#+ \S.{12,}', l):
                continue
        t = re.sub(r'^\s*(?:[-*|#]+\s*)+', '', l).strip()
        if len(t) < 8 or re.fullmatch(r'[-|: ]+', t):
            continue
        yield (base if fixed else day(t, base)), t


def starts(t):
    return ' ' + ' '.join(norm(x) for x in re.split(r'[^0-9A-Za-z가-힣]+', unicodedata.normalize('NFC', t)) if x)


def records(sheet=None):
    docs = []

    def put(src, d, t):
        docs.append({'src': src, 'd': d, 't': t, 'n': norm(t), 'w': starts(t)})
    for name, src in (('결정기록.md', '결정기록'), ('할일.md', '할일')):
        p = os.path.join(ROOT, name)
        if os.path.exists(p):
            for d, t in md_lines(p):
                put(src, d, t)
    for p in sorted(glob.glob(os.path.join(ROOT, '일지', '*.md'))):
        for d, t in md_lines(p, True):
            if not re.search(r'applying|중복 작업 없이|중복 실행', t):
                put('일지', d, t)
    for sub, src in (('UX', '업무판·개선기록'), ('콘텐츠', '콘텐츠 표'), ('설계', '설계')):
        for p in sorted(glob.glob(os.path.join(ROOT, sub, '*.md'))):
            for d, t in md_lines(p):
                put(src, d, t)
    if sheet:
        raw = open(sheet, encoding='utf-8').read()
        m = re.search(r'\{.*\}', raw, re.S)
        for r in json.loads(m.group(0) if m else raw).get('values', [])[1:]:
            if len(r) >= 3:
                put('업무지시', str(r[0])[:10], ' · '.join(str(x) for x in r[1:] if x))
    return docs


def site_file(rel):
    """사이트(main) 파일 읽기: 옆 폴더에 있으면 그것, 없으면 origin/main 에서."""
    for base in (os.environ.get('SITE', ''), os.path.join(ROOT, '..', 'transtool'), os.path.join(ROOT, '..', 'Transtool')):
        p = os.path.join(base, rel) if base else ''
        if p and os.path.exists(p):
            return open(p, encoding='utf-8', errors='replace').read()
    for ref in ('origin/main', 'FETCH_HEAD'):
        r = subprocess.run(['git', '-C', ROOT, 'show', f'{ref}:{rel}'], capture_output=True)
        if r.returncode == 0:
            return r.stdout.decode('utf-8', 'replace')
    return ''


# ───────── 비슷한 정도
def scorer(qw, docs):
    N = len(docs) or 1
    w = {}
    for t in qw:
        df = sum(1 for d in docs if ' ' + t in d['w']) or sum(1 for d in docs if t in d['n'])
        w[t] = math.log(1 + N / (1 + df)) * (0.35 if ACT.match(t) else 1.0)
    tot = sum(w.values()) or 1

    def score(d):
        s, got = 0, []
        for t in qw:
            if ' ' + t in d['w']:
                s += w[t]; got.append(t)
            elif t in d['n']:
                s += w[t] * .6; got.append(t)
            elif len(t) >= 4 and t[:-1] in d['n']:
                s += w[t] * .8; got.append(t[:-1])
            elif len(t) >= 4 and t[:len(t) // 2] in d['n'] and t[len(t) // 2:] in d['n']:
                s += w[t] * .7; got += [t[:len(t) // 2], t[len(t) // 2:]]
        return s / tot, got
    return score


def snip(text, got, width=150):
    """걸린 낱말이 가장 많이 모인 곳을 잘라 보여 준다."""
    if len(text) <= width:
        return text
    n, pos = norm(text, True)
    at = sorted(pos[m.start()] for t in got for m in re.finditer(re.escape(t), n))
    if not at:
        return text[:width] + '…'
    best = max(at, key=lambda a: (sum(1 for x in at if a <= x < a + width - 20), -a))
    a = max(0, best - 20)
    return ('…' if a else '') + text[a:a + width].strip() + ('…' if a + width < len(text) else '')


def ranked(docs, score, low, cap):
    r = []
    for d in docs:
        c, got = score(d)
        if c >= low:
            long = max(0, len(d['n']) - 200) / 400
            r.append((c / (1 + .12 * long) + (.04 if d.get('d', '') >= '2026-12' else 0), d, got))
    r.sort(key=lambda x: (-x[0], x[1].get('d', '')))
    seen, out = set(), []
    for s, d, got in r:
        k = d['n'][:60]
        if k not in seen:
            seen.add(k); out.append((s, d, got))
        if len(out) == cap:
            break
    return out


# ───────── 검토
def check(q, also='', sheet=None, quiet=False, shown=None, ends=None):
    v = view(q + '\n' + also.replace(',', '\n'))
    rows = ledger()
    hits = []
    for r in rows:
        got = hit_keys(r['keys'], v)
        if got:
            hits.append((r, got))
    hits.sort(key=lambda x: (ORDER.index(x[0]['id'][0]), -len(x[1])))
    if quiet:
        return [r['id'] for r, _ in hits]

    docs = records(sheet)
    main, more = words(q, docs), words(also, docs)
    qw = main + [t for t in more if t not in main]
    low = .5 if len(qw) <= 4 else .42
    score = scorer(main or qw, docs)
    recs = ranked(docs, score, low, 60)
    if more:                                      # 비슷한 말로도 한 번 더
        s2 = scorer(more, docs)
        have = {id(d) for _, d, _ in recs}
        recs += [x for x in ranked(docs, s2, .6, 12) if id(x[1]) not in have]

    print(f'지시: {q}')
    print(f'찾은 말: {" · ".join(qw).replace("klk", "k링크") or "(없음)"}   (대장 {len(rows)}줄 · 기록 {len(docs)}줄{" · 업무지시 시트 포함" if sheet else ""})')
    if hits:
        print('\n■ 대장에 걸린 것')
        for r, got in hits:
            f = r['f'] + [''] * 4
            print(f"{KIND[r['id'][0]]} {r['id']} {f[0]}\n   → {f[1]}\n   ({f[2]})  걸린 말: {', '.join(got)}")
    about = [t for t in main if not ACT.match(t)]
    topic = scorer(about or qw, docs)
    df = {t: sum(1 for d in docs if ' ' + t in d['w']) for t in about}
    # 드문 이름(지역·제품)이 나온 기록은 점수가 낮아도 보여 준다. 두 글자 말은 아주 드물 때만(메일·서류 같은 흔한 말로 엉뚱한 줄이 나오지 않게)
    rare = sorted((t for t in about if 0 < df[t] <= max(12, len(docs) // 100) and (len(t) >= 3 or df[t] <= 6)), key=lambda t: df[t])[:2]
    have = {id(x[1]) for x in recs}
    for t in rare:
        more_ = [(topic(d)[0], d, [t]) for d in docs if ' ' + t in d['w'] and id(d) not in have]
        more_.sort(key=lambda x: (OPEN.search(x[1]['t']) is None, -x[0], -int((x[1]['d'] or '0').replace('-', ''))))
        for x in more_[:3]:
            have.add(id(x[1])); recs.append(x)
    ended = [x for x in recs if len(about) > 1 and x[1]['src'] != '설계' and not OPEN.search(x[1]['t']) and DONE.search(x[1]['t']) and topic(x[1])[0] >= .75]
    if ends is not None:
        ends += [d['t'] for _, d, _ in ended]
    wait = [x for x in recs if x[1]['src'] == '할일' and OPEN.search(x[1]['t']) and re.search(r'대표 (?:확인|컨펌)', x[1]['t'])
            and (topic(x[1])[0] >= .5 or any(' ' + t in x[1]['w'] for t in rare))]
    groups = (('■ 예전 지시·결정', ('결정기록', '업무지시'), 5), ('■ 한 일·업무판', ('일지', '업무판·개선기록', '콘텐츠 표', '설계'), 5),
              ('■ 할 일에 남은 것', ('할일',), 2))
    for title, srcs, cap in groups:
        g = [x for x in recs if x[1]['src'] in srcs][:cap]
        if shown is not None:
            shown += [d['t'] for _, d, _ in g]
        if g:
            print(f'\n{title}')
            for s, d, got in g:
                print(f"{d['d'] or '날짜 없음'} [{d['src']}] {snip(d['t'], got)}")
    same = pages(q, qw)
    k = {r['id'][0] for r, _ in hits}
    tip = []
    if k & {'X', 'H'}:
        tip.append('멈추고 여쭙기 후보: 하지 않기로 했거나 보류한 일이 걸렸습니다. 그 결정을 알고 바꾸시는 말이면 알리고 진행합니다.')
    if same:
        tip.append('같은 주제의 글이나 링크가 이미 있습니다. 새로 쓰기보다 그 글을 보강할지 여쭙습니다.')
    if ended:
        d = ended[0][1]
        tip.append(f"이미 끝난 일과 비슷합니다({d['d']} {d['src']}). 같은 일이면 다시 하지 않고 여쭙습니다.")
    if wait:
        tip.append(f"대표 확인을 기다리는 할 일과 이어집니다({wait[0][1]['d']}). 같이 알립니다.")
    if k & {'Q', 'P', 'A'}:
        tip.append('전에 여쭌 답·문제였던 일·예약과 겹치는지 읽어 봅니다. 겹치는 몫은 빼고 진행하고 한 줄로 알립니다.')
    if not tip:
        tip.append('지금 규칙대로 진행합니다.' if k else '걸리는 것이 없습니다. 바로 진행합니다.')
    tip = '\n'.join('- ' + t for t in tip)
    print(f'\n■ 판정 도우미\n{tip}')
    must()
    return [r['id'] for r, _ in hits]


def must():
    """지시가 무엇이든 대표 방향 필수 기준을 끝에 보여 준다"""
    print('\n■ 반드시 지킬 것 (시작 전에 한 번, 끝내기 전에 한 번)')
    if os.path.exists(MUST):
        print('\n'.join(l for l in open(MUST, encoding='utf-8').read().split('\n') if l.strip() and not l.startswith('#')))
    else:
        print("⛔ 기준 파일이 없습니다. 내부 기록 시트의 '업무판' 탭을 받아 sheet_sync.py pull 을 한 뒤 다시 돌립니다. 읽기 전에는 시작하지 않습니다.")


def pages(q, qw):
    """이미 있는 글·같은 제휴 링크. 새로 쓰라는 지시와 겹치면 True"""
    out, same = [], False
    links = set(re.findall(r'naver\.me/\w+', q))
    if links:
        for rel in ('scripts/connect_posts.py', 'scripts/posts_1031.py', 'scripts/posts_1103.py', 'scripts/posts_1119.py',
                    'scripts/posts_1126.py', 'scripts/posts_1204.py'):
            s = site_file(rel)
            for l in links:
                for m in re.finditer(re.escape(l), s):
                    sl = re.findall(r'"slug":\s*"([^"]+)"|\(\s*"([a-z0-9-]{6,})"', s[:m.start()])
                    same = True
                    out.append(f'같은 제휴 링크 {l} 로 쓴 글이 있음: shop-{next((x for x in sl[-1] if x), "?") if sl else "?"} ({rel})')
    raw = site_file('assets/search-index.json')
    if raw:
        idx = json.loads(raw)
        gone = json.loads(site_file('scripts/retire.json') or '{}')
        docs = [{'n': norm(x['t']), 'b': norm(x['t'] + x['d']), 'x': x} for x in idx if x['u'] != '/']
        topic = [t for t in qw if not ACT.match(t)]
        N = len(docs)
        w = {t: math.log(1 + N / (1 + sum(1 for d in docs if t in d['b']))) for t in topic}
        tot = sum(w.values()) or 1
        r = []
        for d in docs:
            a = sum(w[t] for t in topic if t in d['n']) / tot
            b = sum(w[t] for t in topic if t in d['b']) / tot
            if a >= .34 and a * .7 + b * .3 >= .5:
                r.append((a * .7 + b * .3, d['x']))
        r.sort(key=lambda x: -x[0])
        same = same or bool(r and r[0][0] >= .75 and WRITE.search(q.replace(' ', '')) and re.search(r'글|계산기|가이드|코스|페이지', q))
        for _, x in r[:5]:
            out.append(f"{x['s']} | {x['t']} | {x['u']}{' (정리됨, 검색 제외)' if x['u'].strip('/') in gone else ''}")
    if out:
        print('\n■ 이미 있는 글')
        print('\n'.join(out))
    return same


# ───────── 기록하기
def save(lines):
    open(LEDGER, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')


def add(kind, what, rule, why, keys):
    vals = [x.replace(' | ', ' / ').replace('\n', ' ').strip() for x in (what, rule, why, keys)]
    if kind not in KIND or not all(vals):
        sys.exit('종류는 X H R P A Q 중 하나, 네 칸을 모두 적어야 합니다.')
    lines = open(LEDGER, encoding='utf-8').read().rstrip('\n').split('\n')
    nums = [int(m.group(1)) for l in lines for m in [re.match(rf'- {kind}(\d+) \|', l)] if m]
    new = f'- {kind}{(max(nums) + 1 if nums else 1):02d} | ' + ' | '.join(vals)
    at = max((i for i, l in enumerate(lines) if re.match(rf'- {kind}\d+ \|', l)), default=None)
    if at is None:
        at = next(i for i, l in enumerate(lines) if l.startswith(f'## {kind} '))
    lines.insert(at + 1, new)
    save(lines)
    print('적었습니다:', new)


def again(rid, what):
    lines = open(LEDGER, encoding='utf-8').read().rstrip('\n').split('\n')
    for i, l in enumerate(lines):
        if l.startswith(f'- {rid} | '):
            f = l.split(' | ')
            n = re.search(r'되풀이 (\d+)번', f[3])
            f[3] = (re.sub(r'되풀이 \d+번', f'되풀이 {int(n.group(1)) + 1}번', f[3]) if n else f[3] + ' · 되풀이 1번') + \
                ' · ' + what.replace(' | ', ' / ').replace('\n', ' ').strip()
            lines[i] = ' | '.join(f)
            save(lines)
            print('적었습니다:', lines[i])
            return
    sys.exit(f'{rid} 줄이 없습니다.')


def test():
    bad = 0
    rows = ledger()
    ids = [r['id'] for r in rows]
    for r in rows:
        if not r['ok'] or len(r['keys']) < 2:
            bad += 1; print(f"✗ 대장 {r['line']}째 줄 형식: {r['id']} (칸 {len(r['f'])}개, 찾는 말 {len(r['keys'])}개)")
    for i in {x for x in ids if ids.count(x) > 1}:
        bad += 1; print('✗ 번호가 겹침:', i)
    n = ok = 0
    for l in open(CASES, encoding='utf-8'):
        l = l.strip()
        if not l or l.startswith('#'):
            continue
        q, want = [x.strip() for x in l.rsplit('|', 1)]
        q, _, also = q.partition(' // ')
        got = check(q, also, quiet=True)
        n += 1
        if want.startswith(('기록=', '끝=')):       # 기록=: 기록에서 찾아야 하는 것 · 끝=: 이미 끝난 일로 알려야 하는 것
            kind, _, text = want.partition('=')
            shown, ends = [], []
            with contextlib.redirect_stdout(io.StringIO()):
                check(q, also, shown=shown, ends=ends)
            hit = any(text in t for t in (shown if kind == '기록' else ends))
            ok += hit; bad += not hit
            if not hit:
                print(f'✗ {q}\n   ' + ('기록에서' if kind == '기록' else '끝난 일로') + f' "{text}" 을(를) 찾지 못함')
            continue
        miss = [] if want == '없음' else [w for w in re.split(r'[,\s]+', want) if w not in got]
        extra = [g for g in got if g[0] in 'XH'] if want == '없음' else []
        if miss or extra:
            bad += 1; print(f'✗ {q}\n   기대 {want} · 나온 것 {" ".join(got) or "없음"}')
        else:
            ok += 1
    print(f'사례 {ok}/{n} 통과 · 대장 {len(rows)}줄 · 문제 {bad}건')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    p = sub.add_parser('check'); p.add_argument('q'); p.add_argument('--also', nargs='+', action='extend', default=[]); p.add_argument('--sheet')
    p = sub.add_parser('add'); [p.add_argument(x) for x in ('kind', 'what', 'rule', 'why', 'keys')]
    p = sub.add_parser('again'); p.add_argument('id'); p.add_argument('what')
    sub.add_parser('test')
    a = ap.parse_args()
    if a.cmd == 'check':
        check(a.q, ', '.join(a.also), a.sheet)
    elif a.cmd == 'add':
        add(a.kind, a.what, a.rule, a.why, a.keys)
    elif a.cmd == 'again':
        again(a.id, a.what)
    else:
        test()
