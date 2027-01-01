#!/usr/bin/env python3
"""일일업무보고판의 두 사이트 탭에 더할 자료 만들기 (2027-01-01 대표 지시). 두 사이트 자료는 섞지 않는다.
쓰기: python3 daily_extra.py --site <어라운드툴 main> --gsc <seo-report 의 gsc-latest.json> --blog <픽 감별사 main> --pick <pickgam-report 의 latest.json> --out <폴더>
나오는 줄: 'set 경로 파일'. 어라운드툴 = meta/pubs, meta/queries / 픽 감별사 = pick_days/<날짜>, pick_pubs/<slug>
"""
import argparse, glob, html, json, os, re

CAT = {'electronics': '전자제품', 'health': '건강', 'travel': '여행', 'living': '생활용품'}


def site_pubs(site):
    rows = []
    for f in glob.glob(os.path.join(site, '*.html')):
        s = open(f, encoding='utf-8').read()
        m = re.search(r'"datePublished":\s*"(\d{4}-\d\d-\d\d)', s)
        t = re.search(r'<title>(.*?)</title>', s, re.S)
        if not m or not t or re.search(r'<meta name="robots" content="noindex', s):
            continue
        b = os.path.basename(f)
        c = '추천' if b.startswith('shop-') else '여행' if b.startswith('travel-') else '계산기' if 'calculator' in b else '가이드'
        rows.append({'date': m.group(1), 'title': html.unescape(t.group(1)).split('|')[0].strip()[:80], 'cat': c, 'p': '/' + b})
    rows.sort(key=lambda r: (r['date'], r['p']), reverse=True)
    return {'rows': rows[:60]}


def queries(path):
    g = json.load(open(path, encoding='utf-8'))
    q = sorted(g['queries'], key=lambda r: -r['impressions'])[:30]
    return {'from': g['range']['startDate'], 'to': g['range']['endDate'],
            'rows': [{'q': r['query'], 'c': r['clicks'], 'i': r['impressions'], 'pos': r['position']} for r in q]}


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    for k in ('site', 'gsc', 'blog', 'pick'):
        a.add_argument('--' + k)
    a.add_argument('--out', required=True)
    a = a.parse_args()
    os.makedirs(a.out, exist_ok=True)
    out = []
    if a.site:
        out.append(('meta/pubs', site_pubs(a.site)))
    if a.gsc:
        out.append(('meta/queries', queries(a.gsc)))
    if a.pick:
        d = json.load(open(a.pick, encoding='utf-8'))
        out.append(('pick_days/' + d['day'], d))
    if a.blog:
        for f in sorted(glob.glob(os.path.join(a.blog, 'posts', '[!_]*.json'))):
            p = json.load(open(f, encoding='utf-8'))
            out.append(('pick_pubs/' + p['slug'], {'date': p['date'], 'title': p['title'], 'cat': CAT.get(p['category'], p['category']), 'layout': p.get('layout', '')}))
    for path, data in out:
        f = os.path.abspath(os.path.join(a.out, path.replace('/', '_') + '.json'))
        json.dump(data, open(f, 'w', encoding='utf-8'), ensure_ascii=False)
        print('set', path, f)
