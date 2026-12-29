# -*- coding: utf-8 -*-
"""C12 (2026-12-28 대표 컨펌) 화면에 보이는 '운영 시간'(명소 안내 facts.hours)을 일정 계산이 쓰는 값으로 옮긴다.

- 전에는 화면의 시간과 일정이 쓰는 시간(places.json o)이 따로여서, 타이베이 101 이 화면에는 10~21시인데 일정은 24시간으로 계산했다.
- 뜻이 분명한 것만 옮긴다. '거리는 상시, 시설은 …', '가게마다 다름', '방문 전 확인'으로 시작하는 것은 그대로 둔다(모르면 바꾸지 않는다).
- o 여는 시간 [연, 닫] · hs 달마다 다른 시간 [[달들], 연, 닫] · closed 쉬는 요일(0=일 … 6=토).
- 평일과 주말이 다르면 둘 다 여는 시간만 쓴다(헛걸음하지 않게).
쓰는 법: python3 scripts/klink/tools/hours_sync.py  → 바뀌는 곳을 보여 준다(파일은 안 바꾼다). 묶을 때 tools/build.py 가 apply 를 부른다."""
import json, os, re, sys

SKIP = re.compile(r'상시|24시간|언제나|자유롭|자유 관람|가게마다|가게별|점포|매장마다|시설마다|시설별|곳마다|구간마다|거리는|골목|해변|노점|무렵|부터 밤|일출|일몰|해 뜰|해 질|해 진|달마다|전시마다|공연|회차|예\)|2019|2020|2021|2022|방문자 센터|부분|일부|유람선|크루즈|페리|첫배|막배|판매|시작')
LEAD = re.compile(r'^(?:매일|평일|주말|연중무휴|비수기|성수기|동절기|하절기|동계|하계|춘계|추계|겨울|여름|봄|가을|입산|입장|당일|유료 구역|경구|경내|본당|관람|개방|운영|약|평균|대부분|정상 영업|[월화수목금토일](?:요일)?(?:[~·,][월화수목금토일](?:요일)?)*|\d{1,2}(?:[~·,]\d{1,2})*월(?:[·,]\d{1,2}(?:~\d{1,2})?월)*|\([^)]*\)|[\s·,:])*$')
T = r'(\d{1,2}):(\d\d)'
WD = '일월화수목금토'
SEASON = {'동절기': None, '하절기': None}

# 안내 글에 여러 시설·달마다 다른 시간이 함께 있어 사람이 읽고 정한 곳 (모두 그 장소의 facts.hours 에 적힌 값. 글이 바뀌면 여기도 본다)
MANUAL = {
    'jeju_saryeoni_forest_path': {'o': [9, 13], 'hs': [[[4, 5, 6, 7, 8, 9], 9, 15]]},   # 겨울 12:00, 여름 14:00 뒤 입산 통제 → 그 전에 들어가 걷는다
    '리쓰린 공원': {'o': [7, 17]}, '만좌모': {'o': [8, 19], 'hs': [[[3, 4, 5, 6, 7, 8, 9, 10], 8, 20]]}, '도쿄도청 전망실': {'o': [9.5, 22]},
    '모이와산 로프웨이': {'o': [11, 22], 'hs': [[[4, 5, 6, 7, 8, 9, 10, 11], 10.5, 22]]}, '하코다테산 로프웨이': {'o': [10, 21]}, '나바나노사토': {'o': [10, 21]},
    '사피섬': {'o': [8, 16]}, '마누칸섬': {'o': [8, 16]}, '마나가하섬': {'o': [9, 16]}, '마카오 타워': {'o': [10, 20]}, '마리나베이샌즈': {'o': [9.5, 22]},
    '페트로나스 트윈타워·KLCC 공원': {'o': [9, 21]}, '이나사야마 전망대': {'o': [9, 22]}, '메이지 신궁': {'o': [0, 24], 'hs': [[[11, 12, 1], 6.67, 16]]},
    '피크트램·빅토리아 피크': {'o': [7.5, 23]}, '일월담': {'o': [9, 17]}, '가든스 바이 더 베이': {'o': [9, 21]}, '이쓰쿠시마 신사': {'o': [6.5, 17.5], 'hs': [[[12], 6.5, 17], [[3, 4, 5, 6, 7, 8, 9], 6.5, 18]]},
}

PART = {'니혼다이라', '시즈오카역 주변·슨푸성 공원', '조후 성하마을', '울산 대왕암공원'}   # 딸린 시설만 쉬고 둘레는 늘 열려 있는 곳


def _t(a, b): return int(a) + int(b) / 60


def _months(s):
    """'11~2월' '3~5·9~10월' '1·2·12월' '1·11~12월' → 달 목록"""
    out = set()
    for part in re.split(r'[·,]', s):
        part = part.strip().rstrip('월')
        m = re.fullmatch(r'(\d{1,2})(?:월)?~(\d{1,2})', part)
        if m:
            a, b = int(m[1]), int(m[2])
            if not (1 <= a <= 12 and 1 <= b <= 12): return None
            k = a
            while True:
                out.add(k)
                if k == b: break
                k = k % 12 + 1
        elif re.fullmatch(r'\d{1,2}', part) and 1 <= int(part) <= 12: out.add(int(part))
        else: return None
    return sorted(out)


MSPEC = r'((?:\d{1,2}(?:월)?(?:~\d{1,2})?)(?:[·,]\d{1,2}(?:~\d{1,2})?)*)월(?! ?\d+일)'


def closed_of(h):
    """매주 쉬는 요일만. '첫째·셋째 월요일'처럼 달마다 다른 것, 딸린 시설만 쉬는 것은 넣지 않는다"""
    out = set()
    x = re.sub(r'\((?:공휴일|법정)[^)]*\)', '', h)
    for _ in range(3): x = re.sub(r'(?<![가-힣])([월화수목금토일])([·,]) ?(?=[월화수목금토일](?:요일|[·,]))', r'\1요일\2', x)   # '월·금요일' → '월요일·금요일'
    for m in re.finditer(r'((?:매주 )?(?:[월화수목금토일]요일)(?:[·,] ?(?:[월화수목금토일]요일|\d{1,2}월 \d{1,2}일|설[^,)]{0,8}|추석[^,)]{0,8}|공휴일[^,)]{0,8}))*) ?(?:당일 |연휴 |은 |정기 )?(?:휴무|휴관|휴원|휴장|쉼|쉬는)', x):
        pre = x[:m.start()]
        if re.search(r'(?:첫째|둘째|셋째|넷째|다섯째|마지막(?: 주)?|홀수|짝수|격주)[·,~ ]*(?:주 )?$', pre): continue
        if re.search(r'(?:은|는|관|원|실|방|동|구역|층|월|건물|시설|온실) $', pre) and not re.search(r'[·,] $', pre): continue
        if re.search(r'많음|표기|대부분|안내', x[m.end():m.end() + 6]): continue
        if re.search(r'상시|24시간|거리|골목|야외', h): continue
        if re.search(r'일부 구역|\d월 [월화수목금토일]요일', x[max(0, m.start() - 12):m.end()]): continue
        for d in re.findall(r'([월화수목금토일])요일', m[1]): out.add(WD.index(d))
    return sorted(out) if len(out) <= 3 else []


def parse(h):
    """→ {'o':[a,b], 'hs':[[달…],a,b]…} 또는 None"""
    if not h or re.match(r'\s*(?:방문 전 확인|확인 필요|현지)', h) or SKIP.search(re.sub(r'\([^)]*(?:다를 수|바뀔|확인)[^)]*\)', '', h)): return None
    x = re.sub(r'\([^()]*(?:마감|입장|매표|발권|접수|주문|기준|확인|공휴일|바뀌|변동|변경|다를|통제|상이|같음|무료|휴)[^()]*\)', '', h)
    x = re.sub(r'다음 ?날 ?(\d{1,2}):(\d\d)', lambda m: f'{int(m[1]) + 24}:{m[2]}', x)
    segs = re.split(r'\s*(?:,(?!\d)| · | / |\. |/)\s*', x)
    glob, sea, lasto, first = [], {}, None, True
    curm = None
    for s in segs:
        s = s.strip()
        if not re.search(T, s):
            continue
        if re.search(r'야간|밤 관람|야시장|별빛|마감|까지 입장|매표|첫차|막차|쉬는 시간|브레이크|명절|설|추석|정각|등장|라이트업|1월 1일|12월 31일|온실|전시관은|박물관은|카페|체험', s):
            if first: return None
            continue
        ms = re.search(MSPEC, s); mons = None
        if ms:
            mons = _months(ms[1])
            if mons is None: return None
        elif re.search(r'\d+월 ?\d+일', s): return None
        rng = re.search(T + r'\s*[~–-]\s*' + T, s); til = re.search(T + r'까지', s)
        if rng:
            lead = s[:rng.start()]
            if not LEAD.match(lead): return None if first else ({'x': 1} and None)
            a, b = _t(rng[1], rng[2]), _t(rng[3], rng[4])
            if b <= a: b += 24
            lasto = a
        elif til and lasto is not None:
            if not LEAD.match(s[:til.start()]) and not mons: return None
            a, b = lasto, _t(til[1], til[2])
            if not mons:
                if re.search(r'여름|하절기|하계|성수기|주말|토|일', s): continue   # 더 늦게까지 여는 때: 달을 모르면 짧은 쪽을 쓴다
                return None
        else: continue
        first = False
        if not mons and re.search(r'동절기|하절기|동계|하계|춘계|추계|겨울|여름|비수기|성수기|봄|가을', s): mons = 'q'
        if mons == 'q': glob.append((a, b))
        elif mons:
            for m in mons: sea.setdefault(m, []).append((a, b))
        elif sea and curm and re.search(r'주말|토|일|공휴일', s):   # '11~2월 평일 …, 주말 …' 뒤의 주말 칸
            for m in curm: sea[m].append((a, b))
        else: glob.append((a, b))
        if isinstance(mons, list): curm = mons
    cut = lambda L: (max(a for a, _ in L), min(b for _, b in L))
    if not glob and not sea: return None
    if sea:
        for m in sea:
            a, b = cut(sea[m])
            if b - a < 1: return None
            sea[m] = (a, b)
        if len(sea) < 12:
            if not glob: glob = [cut(list(sea.values()))]
        allv = list(sea.values()) + ([cut(glob)] if len(sea) < 12 else [])
        g = cut(glob) if len(sea) < 12 else cut(allv)
        if g[1] - g[0] < 1: return None
        by = {}
        for m, v in sorted(sea.items()): by.setdefault(v, []).append(m)
        hs = [[ms, round(a, 2), round(b, 2)] for (a, b), ms in by.items() if (a, b) != g]
        return {'o': [round(g[0], 2), round(g[1], 2)], **({'hs': hs} if hs else {})}
    a, b = cut(glob)
    if b - a < 1: return None
    return {'o': [round(a, 2), round(b, 2)]}

NTH = {'첫째': 1, '둘째': 2, '셋째': 3, '넷째': 4, '다섯째': 5, '마지막': 9}


def nth_of(h):
    """'첫째·셋째 월요일 휴무', '매월 마지막 주 월요일 휴무' → [[몇째…], 요일]. 딸린 시설만 쉬는 것은 넣지 않는다"""
    m = re.search(r'(?:매월 |매달 )?((?:첫째|둘째|셋째|넷째|다섯째|마지막)(?: 주)?(?:[·,] ?(?:첫째|둘째|셋째|넷째|다섯째|마지막)(?: 주)?)*) ?([월화수목금토일])요일(?:[^가-힣]|·|1월 1일|설|추석|당일|연휴){0,24}(?:휴무|휴관|휴원|휴장|쉼)', h)
    if not m or re.search(r'\d월 (?:첫째|둘째|셋째|넷째)', h) or re.search(r'출렁다리 매|로프웨이|점검', h[:m.end()]) or re.match(r'\s*(?:공원|거리|골목|야외|상시)', h): return None
    return [sorted({NTH[x] for x in re.findall(r'첫째|둘째|셋째|넷째|다섯째|마지막', m[1])}), WD.index(m[2])]


def dates_of(h):
    """해마다 쉬는 날. n 1월 1일 · s 설날 당일 · S 설 연휴 · c 추석 당일 · C 추석 연휴 · ['12-28','01-01'] 연말연시처럼 날짜가 적힌 것"""
    if re.match(r'\s*(?:공원|거리|골목|광장|야외|해변) ?(?:은 |는 )?(?:연중|상시|24)', h): return None
    out, W = [], r'(?:휴무|휴관|휴원|휴장|휴업|쉼)'
    for seg in re.split(r'(?<!\d)\. | / ', h):
        seg = re.sub(r'\([^)]*\)', '', seg)
        for m in re.finditer(r'([^,/]*?(?:, ?(?=\d{1,2}월 \d|설|추석|공휴일)[^,/]*)*) ?' + W, seg):
            t = m[1]
            if re.search(r'^\s*1월 1일|[·, ]1월 1일|^1/1(?!~)', ' ' + t): out.append('n')
            if re.search(r'설(?:날)?[^가-힣]*(?:·|과|,)? ?추석[^,]*연휴|설 연휴', t): out += ['S', 'C'] if '추석' in t else ['S']
            elif re.search(r'설(?:날)?(?:·|과|,| 당일)', t) and '추석' in t: out += ['s', 'c']
            elif re.search(r'설날|설 당일', t): out.append('s')
        for m in re.finditer(r'(\d{1,2})(?:/|월 ?)(\d{1,2})일?\s*~\s*(?:(\d{1,2})(?:/|월 ?))?(\d{1,2})일? ?(?:정기 |전관 )?' + W, seg):
            a, b, c, d = int(m[1]), int(m[2]), int(m[3] or m[1]), int(m[4])
            if a in (12, 1) and c in (12, 1): out.append([f'{a:02d}-{b:02d}', f'{c:02d}-{d:02d}'])
    u = []
    for x in out:
        if x not in u: u.append(x)
    return u or None


def ages_of(f):
    """요금 글에서 어린이·65세 이상 요금(원)만. 모르면 넣지 않는다 → 화면에서 '어른 요금으로 계산'이라고 알린다"""
    if not f or not re.search(r'\d원|무료', f): return None
    o = {}
    x = re.sub(r'\([^)]*기준[^)]*\)', '', f)
    m = re.search(r'(?:어린이|소인|초등학생|아동)[^\d원무]{0,16}?([\d,]{3,7})원', x)
    if m: o['k'] = int(m[1].replace(',', ''))
    m = re.search(r'(?:65세 이상|경로|어르신)[^\d원무]{0,16}?(?:([\d,]{3,7})원|(무료))', x)
    if m: o['s'] = 0 if m[2] else int(m[1].replace(',', ''))
    elif re.search(r'(?:만 ?)?65세 이상[^원.]{0,60}무료', x) and not re.search(r'65세 이상[^원.]{0,60}\d원', x): o['s'] = 0
    return o or None



def apply(P, spots, flags=None):
    n = c = s = 0; flags = flags or {}
    for p in P:
        F = (((spots.get(p['id']) or {}).get('s') or {}).get('facts') or {}); f = F.get('hours') or ''
        for k, v in (flags.get(p['id']) or {}).items(): p[k] = v
        if p.get('ev') or p.get('shop'): continue   # 맛집은 tools/shops.py 가 쉬는 시간까지 따로 다룬다
        if p.get('cost'):
            g = ages_of(F.get('fee') or p.get('fee') or '')
            if g: p['af'] = g
        if not f: continue
        r = MANUAL.get(p['id']) or MANUAL.get(p['n'].get('ko')) or parse(f)
        if r and p.get('o'):
            if abs(r['o'][0] - p['o'][0]) > .02 or abs(r['o'][1] - p['o'][1]) > .02: n += 1
            p['o'] = list(r['o'])
            if r.get('hs'): p['hs'] = r['hs']; s += 1
            # 밤·저녁으로 정해 둔 곳인데 그 전에 닫으면 '아무 때나'로
            if (p.get('best') == 'night' and p['o'][1] < 19.5) or (p.get('best') == 'eve' and p['o'][1] < 17.5): p['best'] = 'any'
        k = closed_of(f)
        if k and not p.get('closed'): p['closed'] = k; c += 1
        if p['n'].get('ko') in PART: continue
        q = nth_of(f)
        if q: p['cn'] = q
        q = dates_of(f)
        if q: p['cx'] = q
    return n, s, c


if __name__ == '__main__':
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
    P = json.load(open(os.path.join(root, 'scripts/klink/build/places.json'), encoding='utf-8'))
    A = {}
    d = os.path.join(root, 'klink/spots')
    for f in os.listdir(d): A.update(json.load(open(os.path.join(d, f), encoding='utf-8')))
    none = []
    for p in P:
        f = (((A.get(p['id']) or {}).get('s') or {}).get('facts') or {}).get('hours') or ''
        if not re.search(T, f): continue
        r, k = MANUAL.get(p['id']) or MANUAL.get(p['n']['ko']) or parse(f), closed_of(f)
        if not r: none.append((p['n']['ko'], p['o'], f)); continue
        if abs(r['o'][0] - p['o'][0]) > .02 or abs(r['o'][1] - p['o'][1]) > .02 or r.get('hs') or (k and not p['closed']):
            print(p['n']['ko'], p.get('best'), p['o'], '→', r['o'], r.get('hs', ''), ('쉼' + str(k)) if k and not p['closed'] else '', '|', f)
    print('그대로 둔 곳', len(none))
    if '-v' in sys.argv:
        for x in none: print('  -', *x)
