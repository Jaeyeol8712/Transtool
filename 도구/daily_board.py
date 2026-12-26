#!/usr/bin/env python3
"""일일업무보고판에 쌓을 자료 만들기 (2026-12-23 대표 지시).
kpi.json + 색인요청 시트 → 문서별 JSON 파일(db_write_files 로 올린다). 대표가 넣은 메모·할 일·숫자(memos·todos·nums·fields)는 건드리지 않는다.
쓰기: python3 daily_board.py --kpi kpi.json --day 2026-12-23 [--index picked.json] [--site 사이트폴더] --out 폴더
"""
import argparse, html, json, os, re, datetime as dt

SRC = {'naver / organic': '네이버 검색', 'm.search.naver.com / referral': '네이버 검색', 'google / organic': '구글 검색', '(direct) / (none)': '직접'}
POS = {'top': '위', 'mid': '중간', 'end': '끝', 'pop': '팝업'}
DEV = {'mobile': '휴대폰', 'desktop': 'PC', 'tablet': '태블릿'}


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


def day_doc(k, day, site=None, sheet=None, index=None):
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
    return d


def series(k):
    """월별 문서: media[날짜]=[합계,네이버,다음,구글,빙,AI,직접,기타], users[날짜], gsc[날짜]=[노출,클릭,순위]"""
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
    return o


def ops(k, day, site=None, sheet=None, index=None):
    out = [{'op': 'set', 'path': 'days/' + day, 'data': day_doc(k, day, site, sheet, index)}]
    out += [{'op': 'merge', 'path': 'series/' + m, 'data': v} for m, v in sorted(series(k).items())]
    mo = (k.get('media') or {}).get('monthly')
    if mo:
        out.append({'op': 'set', 'path': 'meta/monthly', 'data': {'rows': mo}})
    return out


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--kpi', required=True); a.add_argument('--day', required=True)
    a.add_argument('--sheet'); a.add_argument('--index'); a.add_argument('--site'); a.add_argument('--out', required=True)
    a = a.parse_args()
    r = ops(json.load(open(a.kpi, encoding='utf-8')), a.day, a.site, a.sheet, a.index)
    os.makedirs(a.out, exist_ok=True)
    for x in r:
        f = os.path.abspath(os.path.join(a.out, x['path'].replace('/', '_') + '.json'))
        json.dump(x['data'], open(f, 'w', encoding='utf-8'), ensure_ascii=False)
        print(x['op'], x['path'], f)
