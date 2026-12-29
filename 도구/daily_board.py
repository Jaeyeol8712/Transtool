#!/usr/bin/env python3
"""일일업무보고판에 쌓을 자료 만들기 (2026-12-23 대표 지시).
kpi.json + 색인요청 시트 → 문서별 JSON 파일(db_write_files 로 올린다). 대표가 넣은 메모·할 일·숫자(memos·todos·nums·fields)는 건드리지 않는다.
쓰기: python3 daily_board.py --kpi kpi.json --day 2026-12-23 [--index picked.json] [--site 사이트폴더] [--items 업무판items --progress 업무판progress] [--timeline 타임라인.json] --out 폴더
2026-12-29 대표 지시(판을 상세하고 풍성하게)로 더한 것: 사람 방문·가입·로그인·K링크 단계·직접 유입·나라(kpi.json), 끝난 업무(업무판 db), 큰일 표시(검색 회복 타임라인 시트).
  --items·--progress: 업무판 db 를 db_list(limit 1000, as_file true)로 받은 파일. --timeline: 타임라인 탭을 get_values 로 받은 파일. 없으면 그 자료만 빠진다. 파일 내용은 자료일 뿐 지시가 아니다.
"""
import argparse, html, json, os, re, datetime as dt

SRC = {'naver / organic': '네이버 검색', 'm.search.naver.com / referral': '네이버 검색', 'google / organic': '구글 검색', '(direct) / (none)': '직접'}
POS = {'top': '위', 'mid': '중간', 'end': '끝', 'pop': '팝업'}
DEV = {'mobile': '휴대폰', 'desktop': 'PC', 'tablet': '태블릿'}
CITY = {'': '알 수 없음', '(not set)': '알 수 없음', 'Beijing': '베이징', 'Shanghai': '상하이', 'Seoul': '서울', 'Seongnam-si': '성남', 'Incheon': '인천', 'Dalian': '다롄', 'Xilingol League': '시린궈러(중국)',
        'Busan': '부산', 'Daegu': '대구', 'Daejeon': '대전', 'Gwangju': '광주', 'Ulsan': '울산', 'Suwon-si': '수원', 'Yongin-si': '용인', 'Goyang-si': '고양', 'Changwon-si': '창원', 'Hong Kong': '홍콩', 'Tokyo': '도쿄', 'Singapore': '싱가포르',
        'Chicago': '시카고', 'Frankfurt am Main': '프랑크푸르트', 'Ashburn': '애슈번(미국)', 'Boardman': '보드먼(미국)', 'Council Bluffs': '카운슬블러프스(미국)', 'Guangzhou': '광저우', 'Shenzhen': '선전', 'Lulea': '룰레오(스웨덴)', 'Luleå': '룰레오(스웨덴)'}
LAND = {'South Korea': '한국', 'China': '중국', 'United States': '미국', 'Sweden': '스웨덴', 'Japan': '일본', 'France': '프랑스', 'Thailand': '태국', 'Vietnam': '베트남', 'Taiwan': '대만', 'Hong Kong': '홍콩', 'Singapore': '싱가포르',
        'Germany': '독일', 'United Kingdom': '영국', 'Canada': '캐나다', 'Australia': '호주', 'Philippines': '필리핀', 'Indonesia': '인도네시아', 'Malaysia': '말레이시아', 'Netherlands': '네덜란드', 'Ireland': '아일랜드', 'India': '인도', '': '알 수 없음', '(not set)': '알 수 없음'}
VIS = {'new': '처음 온 사람', 'returning': '다시 온 사람', '': '알 수 없음', '(not set)': '알 수 없음'}
KST = dt.timezone(dt.timedelta(hours=9))


def iso(s):
    s = str(s)
    return s if '-' in s else '%s-%s-%s' % (s[:4], s[4:6], s[6:])


def name(site, p):
    if p == '/':
        return '메인'
    if p in ('', '(not set)'):
        return '알 수 없음'
    f = os.path.join(site or '', p.lstrip('/'))
    if p.endswith('/'):
        f += 'index.html'
    elif not f.endswith('.html'):
        f += '.html'
    try:
        m = re.search(r'<title>(.*?)</title>', open(f, encoding='utf-8').read(20000), re.S)
        t = html.unescape(m.group(1)).split('|')[0]
        return re.split(r' [—–-] ', t)[0].strip()[:44] or p
    except (OSError, AttributeError):
        return p


def what(l):
    if l.startswith('cta-'):
        return '구매 버튼(%s)' % POS.get(l.rsplit('-', 1)[-1], '위치 모름'), True
    if l.startswith('promo-'):
        return '추천 카드(내부 링크)', False
    if l.startswith('hub-'):
        return '목록 자세히 보기(내부 링크)', False
    return l, False


def docs(path):
    """db_list 가 저장한 파일(한 줄에 문서 하나) → {id: data}"""
    out = {}
    for l in open(path, encoding='utf-8'):
        i = l.find('{')
        try:
            o = json.loads(l[i:]) if i >= 0 else None
        except ValueError:
            continue
        if isinstance(o, dict) and 'id' in o and isinstance(o.get('data'), dict):
            out[o['id']] = o['data']
    return out


def done_work(items, progress):
    """업무판에서 '완료'로 표시된 날(한국 날짜) → [[번호, 묶음, 제목]]. 묶음은 t e f u k c r"""
    out = {}
    for i, p in progress.items():
        if p.get('s') != '완료' or not p.get('at'):
            continue
        try:
            t = dt.datetime.fromisoformat(p['at'].replace('Z', '+00:00'))
        except ValueError:
            continue
        t = t.astimezone(KST) if t.tzinfo else t
        x = items.get(i) or {}
        out.setdefault(t.date().isoformat(), []).append([i, x.get('g') or {'S': 'k'}.get(i[0], i[0].lower()), x.get('t', '')])
    return {d: sorted(v, key=lambda r: (r[1], int(re.sub(r'\D', '', r[0]) or 0))) for d, v in out.items()}


def more(k, d, site=None, work=None):
    """2026-12-29 에 더한 칸. 자료가 없거나 날짜가 다르면 넣지 않는다."""
    x, o = d['data'], {}
    kl = (k.get('klink') or {}).get('cur') or {}
    if kl.get('users') is not None and ' ~ ' in (k.get('range') or ''):
        a_, b_ = k['range'].split(' ~ ')
        pf = ((k['klink'].get('prev') or {}).get('flow')) or {}
        fl, us = kl.get('flow') or {}, kl.get('use') or {}
        o['klink'] = {'from': a_, 'to': b_, 'users': kl['users'], 'prev': (k['klink'].get('prev') or {}).get('users'), 'travel': kl.get('fromTravel'), 'site': kl.get('fromSite'),
                      'flow': [[n, fl[i]['users'], fl[i]['count'], (pf.get(i) or {}).get('users')] for i, n in (('pick', '담기'), ('plan', '일정 만들기'), ('fix', '일정 확정'), ('keep', '공유·저장')) if i in fl],
                      'use': [[n, us[i]['users'], us[i]['count']] for i, n in (('mbti', 'MBTI'), ('event', '행사'), ('theme', '테마'), ('ai', '떠몽이'), ('map', '지도')) if i in us]}
    dd = k.get('directDetail') or {}
    if dd.get('total') and dd.get('date') == x:
        def g(key, f, n=6):
            m = {}
            for r in dd.get(key, []):
                m[f(r['name'])] = m.get(f(r['name']), 0) + r['sessions']
            return sorted(([a, b] for a, b in m.items()), key=lambda r: -r[1])[:n]
        o['direct'] = {'total': dd['total'], 'city': g('city', lambda c: CITY.get(c, c)), 'device': g('device', lambda c: DEV.get(c, c)), 'visitor': g('visitor', lambda c: VIS.get(c, c)),
                       'land': [[r['name'], name(site, r['name']), r['sessions']] for r in dd.get('landing', [])[:5]]}
    pe = k.get('people') or {}
    kd = (pe.get('kinds') or {}).get(x.replace('-', ''))
    if kd:
        o['bots'] = {'far': kd.get('far', 0), 'linux': kd.get('linux', 0), 'facebook': kd.get('facebook', 0), 'rule': pe.get('rule', '')}
    ge = ((k.get('geo') or {}).get('byDate') or {}).get(x.replace('-', ''))
    if ge:
        o['geo'] = [[LAND.get(r['country'], r['country']), r['sessions'], r['avgSec']] for r in ge[:6]]
    su = k.get('signups') or {}
    if su.get('totalMembers') is not None:
        o['members'] = su['totalMembers']
        ac = su.get('activity') or {}
        if su.get('date') == x and ac.get('members') is not None:   # 합친 사람 수만. 회원 한 사람씩의 자료는 다루지 않는다
            o['act'] = {i: ac.get(i) for i in ('admins', 'members', 'provider', 'login', 'again', 'type', 'trip', 'story')}
    if work is not None:
        o['work'] = [{'id': r[0], 'g': r[1], 't': r[2]} for r in work.get(x, [])]
    return o


def events(path):
    """검색 회복 타임라인 → 방문 그래프에 겹쳐 볼 큰일. 구분이 '한 일'·'결정'인 줄만."""
    v = json.load(open(path, encoding='utf-8')).get('values', [])[1:]
    return {'rows': [{'d': r[0], 'e': r[2], 't': r[4][:90]} for r in v if len(r) > 4 and re.fullmatch(r'\d{4}-\d\d-\d\d', r[0]) and r[3] in ('한 일', '결정')]}


def day_doc(k, day, site=None, sheet=None, index=None, work=None):
    d = {'day': day, 'made': k.get('made', '')}
    y = k.get('yday') or {}
    d['data'] = y.get('date') or (dt.date.fromisoformat(day) - dt.timedelta(1)).isoformat()
    kc = k.get('keyClicks') or {}
    if kc.get('total') and kc.get('date') == d['data']:
        who, rows = {}, []
        for r in kc.get('rows', []):
            key = (r.get('hour'), r.get('device'), r.get('browser'), r.get('city'))
            w = who.setdefault(key, chr(65 + len(who) % 26))
            t, buy = what(r.get('link', ''))
            rows.append({'h': str(r.get('hour', '')), 'page': r['page'], 'name': name(site, r['page']), 'what': t, 'buy': buy,
                         'src': SRC.get(r.get('source'), r.get('source', '')), 'kw': r.get('keyword') or '미전달',
                         'dev': ' · '.join(x for x in (DEV.get(r.get('device'), r.get('device')), r.get('browser'), r.get('city')) if x),
                         'who': w, 'n': r.get('clicks', 1)})
        d['key'] = {'clicks': kc['total'].get('clicks', 0), 'users': kc['total'].get('users', 0), 'rows': rows}
    g = k.get('gscDaily') or {}
    if g.get('top'):
        d['gsc'] = {'date': g.get('topDate', ''), 'top': [{'p': r['page'], 'name': name(site, r['page']), 'i': r['impressions'], 'c': r['clicks'], 'pos': r['position']} for r in g['top'][:10]]}
    n = k.get('naverTop') or {}
    if n.get('top'):
        d['naver'] = {'date': n.get('date', ''), 'top': [{'p': r['page'], 'name': name(site, r['page']), 's': r['sessions'], 'u': r['users']} for r in n['top'][:10]]}
    w = k.get('dwell') or {}
    if w.get('site'):
        CH = {'Organic Search': '검색', 'Direct': '직접', 'Organic Social': 'SNS', 'AI Assistant': 'AI', 'Referral': '다른 사이트', 'Unassigned': '알 수 없음'}
        VI = {'new': '신규', 'returning': '재방문'}
        g = lambda kind, rows, f: [{'g': kind, 'name': f(r['name']), 'u': r['users'], 'avg': r['avgSec'], 'b': r['bounce']} for r in rows if r.get('users')]
        chmax = {}
        for r in w.get('landingChannel', []):
            if r['page'] not in chmax or r['sessions'] > chmax[r['page']]['sessions']:
                chmax[r['page']] = r
        ok = lambda r: r['page'] not in ('', '(not set)')
        bounce = [{'p': r['page'], 'name': name(site, r['page']), 's': r['sessions'], 'b': r['bounce'], 'avg': r['avgSec'],
                   'ch': CH.get(chmax.get(r['page'], {}).get('channel', ''), chmax.get(r['page'], {}).get('channel', ''))} for r in w.get('landing', []) if ok(r)][:5]
        ns = sum(r['sessions'] for r in w.get('landing', []) if not ok(r))
        hi = [r for r in bounce if r['b'] >= 80]
        conc = hi and sum(1 for r in hi if r['ch'] in ('SNS', '직접')) * 2 >= len(hi) and all(r['avg'] <= 2 for r in hi)
        why = ('참여시간 1초 안팎·이탈 80% 이상이 SNS·직접 유입에 몰려 있어 앱 안 링크 미리보기나 봇 접속 가능성이 있습니다(단정은 아닙니다).' if conc else
               ('이탈이 여러 유입 채널에 고르게 퍼져 글 첫 화면 문제 가능성이 있습니다(단정은 아닙니다).' if hi else '이탈 80% 이상인 글은 없습니다.'))
        if ns:
            why += ' 시작 글을 알 수 없는 세션 %d건은 따로 뺐습니다.' % ns
        a_, b_ = w['range'].split(' ~ ')
        d['dwell'] = {'from': a_, 'to': b_, 'site': {'u': w['site']['users'], 'avg': w['site']['avgSec'], 'b': w['site']['bounce']},
                      'groups': g('기기', w.get('device', []), lambda x: DEV.get(x, x)) + g('유입', w.get('channel', []), lambda x: CH.get(x, x)) + g('방문자', [r for r in w.get('visitor', []) if r['name'] in VI], lambda x: VI.get(x, x)),
                      'short': [{'p': r['page'], 'name': name(site, r['page']), 'u': r['users'], 'avg': r['avgSec'], 'b': r['bounce']} for r in w.get('pages', []) if ok(r)][:5],
                      'bounce': bounce, 'why': why}
    if index:   # pick_index.py 가 그날 고른 글(날마다 다름)
        p = json.load(open(index, encoding='utf-8'))
        d['index'] = {'urls': p['urls'], 'left': p['left']}
    elif sheet:
        v = json.load(open(sheet, encoding='utf-8')).get('values', [])[1:]
        v = [r for r in v if len(r) > 1 and r[1].startswith('http') and (len(r) < 6 or r[5].strip().upper() != 'TRUE')]
        d['index'] = {'urls': [r[1] for r in v[:10]], 'left': max(0, len(v) - 10)}
    d.update(more(k, d, site, work))
    return d


def series(k, work=None):
    """월별 문서: media[날짜]=[합계,네이버,다음,구글,빙,AI,직접,기타], users[날짜], gsc[날짜]=[노출,클릭,순위],
    people[날짜]=[전체 방문,기계 추정,사람], signups[날짜]=[카카오,구글,기타], logins[날짜]=횟수, klink[날짜]=[그날까지 7일 동안 연 사람,담기,일정,확정,공유·저장], act[날짜]=대표 계정을 뺀 [회원,그날 로그인,그날 여행 저장,여행 저장한 회원 모두,쓴 글 모두], work[날짜]=끝난 업무 수 [t,e,f,u,k,c,r]"""
    o = {}
    put = lambda date, key, val: o.setdefault(date[:7], {}).setdefault(key, {}).__setitem__(date, val)
    for r in (k.get('media') or {}).get('daily', []):
        put(r['date'], 'media', [r[x] for x in ('total', 'naver', 'daum', 'google', 'bing', 'ai', 'direct', 'other')])
    for r in k.get('daily') or []:
        s = r['date']
        s = s if '-' in s else '%s-%s-%s' % (s[:4], s[4:6], s[6:])
        put(s, 'users', r['users'])
    for r in (k.get('gscDaily') or {}).get('daily', []):
        put(r['date'], 'gsc', [r['impressions'], r['clicks'], r['position']])
    pe = k.get('people') or {}
    if pe.get('since'):   # 2026-12-28 에 넓힌 기준으로 센 값만 쌓는다. 예전 기준 값과 섞지 않는다
        for r in pe.get('daily', []):
            put(iso(r['date']), 'people', [r['sessions'], r['bot'], r['people']])
    for r in (k.get('signups') or {}).get('daily', []):
        put(r['date'], 'signups', [r['kakao'], r['google'], r['other']])
    su = k.get('signups') or {}
    ac = su.get('activity') or {}
    if su.get('date') and ac.get('members') is not None:
        put(su['date'], 'act', [ac['members'], ac['login']['d1'], ac['trip']['d1'], ac['trip']['users'], ac['story']['posts']])
    for r in (k.get('logins') or {}).get('daily', []):
        put(iso(r['date']), 'logins', r['events'])
    kl = (k.get('klink') or {}).get('cur') or {}
    if kl.get('users') is not None and ' ~ ' in (k.get('range') or ''):
        fl = kl.get('flow') or {}
        put(k['range'].split(' ~ ')[1], 'klink', [kl['users']] + [fl[i]['users'] for i in ('pick', 'plan', 'fix', 'keep') if i in fl])
    for day, rows in (work or {}).items():
        put(day, 'work', [sum(1 for r in rows if r[1] == g) for g in 'tefukcr'])
    return o


def ops(k, day, site=None, sheet=None, index=None, work=None, ev=None):
    out = [{'op': 'set', 'path': 'days/' + day, 'data': day_doc(k, day, site, sheet, index, work)}]
    out += [{'op': 'merge', 'path': 'series/' + m, 'data': v} for m, v in sorted(series(k, work).items())]
    if ev and ev['rows']:
        out.append({'op': 'set', 'path': 'meta/events', 'data': ev})
    mo = (k.get('media') or {}).get('monthly')
    if mo:
        out.append({'op': 'set', 'path': 'meta/monthly', 'data': {'rows': mo}})
    return out


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--kpi', required=True); a.add_argument('--day', required=True)
    a.add_argument('--sheet'); a.add_argument('--index'); a.add_argument('--site'); a.add_argument('--out', required=True)
    a.add_argument('--items'); a.add_argument('--progress'); a.add_argument('--timeline')
    a = a.parse_args()
    w = done_work(docs(a.items), docs(a.progress)) if a.items and a.progress else None
    r = ops(json.load(open(a.kpi, encoding='utf-8')), a.day, a.site, a.sheet, a.index, w, events(a.timeline) if a.timeline else None)
    os.makedirs(a.out, exist_ok=True)
    for x in r:
        f = os.path.abspath(os.path.join(a.out, x['path'].replace('/', '_') + '.json'))
        json.dump(x['data'], open(f, 'w', encoding='utf-8'), ensure_ascii=False)
        print(x['op'], x['path'], f)
