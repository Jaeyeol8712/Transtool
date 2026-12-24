"""글(travel-*.html)의 코스에는 있는데 K링크 코스에는 빠진 곳 찾기. 사이트 폴더에서 python3 <ops>/도구/course_gaps.py (끝의 =====첫코스 가 실제로 담기는 코스)"""
import sys,re,json,os,glob
sys.path.insert(0,'scripts'); sys.argv=['x']
import importlib.util
sp=importlib.util.spec_from_file_location('b','scripts/build.py'); b=importlib.util.module_from_spec(sp); sp.loader.exec_module(b)
P,_=b.klink_places(); allP=json.load(open('scripts/klink/build/places.json')); PB={p['id']:p for p in allP}
G=re.compile(r'^(공항|숙소|출발|도착|귀가|귀국|저녁|점심|아침|체크인|체크아웃|쇼핑|조식|휴식|이동|기념품|카페|식사|시내|온천|호텔|리조트)|(공항|역|터미널|항)( 도착| 출발| 이동)?$|공항|^(.*(식사|저녁|점심|아침|체크인|체크아웃|기념품|휴식|출발|도착|귀가|이동|숙박|렌터카))$')
miss=[];tot=0;reg=[]
for f in sorted(glob.glob('travel-*.html')):
    rid=f[7:-5]
    s=open(f).read()
    if '<ul class="days"' not in s: continue
    r=b.klink_region_of(b.PAGES[f]) or b.klink_region_of_detail(f) if f in b.PAGES else None
    if not r: reg.append(f); continue
    cs=b.klink_courses(r,P) if r==rid else None
    if cs is None: continue
    if not cs or cs[0].get('auto'): reg.append(f+' (글 코스가 안 이어져 자동 코스)')
    g=b.guide_parts(f); names={}
    mine=[p for p in P if p['r']==r]
    ids={i for c in cs for d in c['days'] for i in d['ids']}
    for plan,dn,dt,dc in g['days']:
        for tok in re.split(r'[→·,]',dc):
            t=re.sub(r'\([^)]*\)','',tok).strip()
            if not t or G.search(t): continue
            tot+=1; core=re.sub(r'\s*(산책|야경|구경|관람|투어|일몰|일출|체험)$','',t)
            hit=[i for i in ids if i in PB and (core.replace(' ','') in PB[i]['n']['ko'].replace(' ','') or any(k in t for k in b.link_keys(PB[i])+[PB[i]['n']['ko']]) or any(len(w)>=2 and w in PB[i]['n']['ko'] for w in core.split()))]
            if not hit:
                near=[p['n']['ko'] for p in allP if p['r']==r and any(len(w)>=2 and w in p['n']['ko'] for w in core.split())][:3]
                miss.append((r,plan,dn,t,near))
print('코스 낱말',tot,'안 이어진 것',len(miss)); print('지역 없음/자동',reg)
cur=None
for r,pl,dn,t,near in miss: print(r,'|',pl,'|',dn,'|',t,'|',near)
print('=====첫코스')
import collections
allw=collections.defaultdict(list)
for f in sorted(glob.glob('travel-*.html')):
    r=f[7:-5]
    if '<ul class="days"' not in open(f).read() : continue
    cs=b.klink_courses(r,P); 
    if not cs: print(r,'코스 없음'); continue
    c=cs[0]; g=b.guide_parts(f)
    plan=c['t'] if not c.get('auto') else g['days'][0][0]
    out=[]
    for pl,dn,dt,dc in g['days']:
        if pl!=plan: continue
        row=[]
        for tok in re.split(r'[→·,]',dc):
            t=re.sub(r'\([^)]*\)','',tok).strip()
            if not t: continue
            core=re.sub(r'\s*(산책|야경|구경|관람|투어|일몰|일출|체험|노을)$','',t)
            ids=[i for d in c['days'] for i in d['ids'] if i in PB]
            ok=any(core.replace(' ','') in PB[i]['n']['ko'].replace(' ','') or any(k in t for k in b.link_keys(PB[i])+[PB[i]['n']['ko']]) for i in ids)
            row.append(t if ok else ('·'+t if G.search(t) else '[X '+t+']'))
        out.append(dn+': '+' → '.join(row))
    if any('[X' in x for x in out) or c.get('auto'):
        print(f'## {r} {plan}',('자동' if c.get('auto') else '')); print('  글  ',' / '.join(out)); print('  담김',' / '.join(' '.join(PB[i]['n']['ko'] for i in d['ids']) for d in c['days']))
