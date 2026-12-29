# -*- coding: utf-8 -*-
"""2026-12-29 C20: 위키데이터에 적힌 공식 누리집(P856)과 문 닫음(P3999·P576) 표시를 받아 온다. 깃허브 작업에서만 돈다."""
import json, os, time, urllib.parse, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ.get('WORK', '/tmp/w') + '/out'; os.makedirs(OUT, exist_ok=True)
Q = json.load(open(os.path.join(H, 'wdsite-queue.json'), encoding='utf-8')); ids = sorted(set(Q.values())); W = {}
UA = 'AroundtoolBot/1.0 (https://www.aroundtool.com; trip planner)'
for k in range(0, len(ids), 50):
    u = 'https://www.wikidata.org/w/api.php?' + urllib.parse.urlencode({'action': 'wbgetentities', 'ids': '|'.join(ids[k:k + 50]), 'props': 'claims', 'format': 'json'})
    for t in range(4):
        try: d = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': UA}), timeout=60)); break
        except Exception as e: print(e); time.sleep(8 * (t + 1)); d = {}
    for q, e in (d.get('entities') or {}).items():
        c = e.get('claims') or {}; val = lambda p: [x['mainsnak']['datavalue']['value'] for x in sorted(c.get(p, []), key=lambda x: x.get('rank') != 'preferred') if x.get('rank') != 'deprecated' and 'P582' not in (x.get('qualifiers') or {}) and x.get('mainsnak', {}).get('datavalue')]
        o = {}
        if val('P856'): o['w'] = val('P856')[:3]
        if val('P3999') or val('P576'): o['x'] = 1
        if o: W[q] = o
    time.sleep(1.5)
json.dump({i: W[q] for i, q in Q.items() if q in W}, open(OUT + '/wdsite.json', 'w', encoding='utf-8'), ensure_ascii=False); print(len(W))
