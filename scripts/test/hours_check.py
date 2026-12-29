# -*- coding: utf-8 -*-
"""2026-12-29 대표 컨펌 C23: 같은 장소의 여는 시간이 글마다, 또 K링크와 다르지 않은지 올리기 전에 견준다.
겨울·여름처럼 까닭이 있어 다른 것은 확인한 뒤 scripts/test/hours_ok.json 에 적어 둔다(--ok 로 지금 상태를 적는다). 새로 달라진 곳이 있으면 1로 끝난다."""
import re,json,glob,collections,os,sys
T=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','');A=json.load(open(T+'klink/around.json'));SP=A['spots'];PL={p['id']:p for p in json.load(open(T+'scripts/klink/build/places.json'))}
names={k:PL[k]['n']['ko'] for k in PL if len(PL[k]['n']['ko'])>=3 and not re.search('시장$|거리$|해변$|해수욕장$|공항',PL[k]['n']['ko'])}
al=collections.defaultdict(list)
for k,n in names.items(): al[n].append(k)
H=re.compile(r'(?<!\d)(\d{1,2}):(\d{2})\s*[~–∼-]\s*(?:다음 ?날 ?|익일 ?)?(\d{1,2}):(\d{2})')
res=collections.defaultdict(lambda:collections.defaultdict(list))
for f in glob.glob(T+'travel-*.html')+glob.glob(T+'season-*.html')+glob.glob(T+'guide-*.html')+glob.glob(T+'*_calculator.html'):
    s=open(f,encoding='utf-8').read();m=re.search(r'<main.*?</main>',s,re.S);t=re.sub(r'<script.*?</script>|<style.*?</style>|<!-- at:auto -->.*?<!-- /at:auto -->','',m.group(0) if m else '',flags=re.S)
    for row in re.findall(r'<tr.*?</tr>|<li.*?</li>|<p.*?</p>|<dd.*?</dd>',t,re.S):
        r=re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',row)).strip()
        if len(r)>300: continue
        hs=H.findall(r)
        if len(hs)!=1 or re.search('조식|체크인|점심시간|브레이크|야간|셔틀|버스|열차|공연|미사|예불|투어|노을|시각',r): continue
        ks=[n for n in al if n in r]; ks=[n for n in ks if not any(n!=q and n in q for q in ks)]
        if len(ks)==1 and len(al[ks[0]])==1: h=hs[0]; res[al[ks[0]][0]]['%d:%s~%d:%s'%(int(h[0]),h[1],int(h[2]),h[3])].append((f[len(T):],r[:150]))
for k in list(names):
    F=((SP.get(k) or {}).get('s') or {}).get('facts') or {}; hs=H.findall(str(F.get('hours') or ''))
    if hs and (k in res): h=hs[0]; res[k]['%d:%s~%d:%s'%(int(h[0]),h[1],int(h[2]),h[3])].append(('K링크',str(F['hours'])[:150]))
bad=[(k,d) for k,d in res.items() if len(d)>1]
OKF=T+'scripts/test/hours_ok.json';OK=json.load(open(OKF,encoding='utf-8')) if os.path.exists(OKF) else {}
if '--ok' in sys.argv: json.dump({k:sorted(d) for k,d in sorted(bad)},open(OKF,'w',encoding='utf-8'),ensure_ascii=False,indent=0); print('확인한 것으로 적음',len(bad)); sys.exit(0)
new=[(k,d) for k,d in bad if set(d)-set(OK.get(k,[]))]
print(f'여는 시간 견주기 {len(res)}곳 · 새로 다름 {len(new)}')
for k,d in new:
    print('  ✗',names[k],k)
    for h,L in d.items(): print('     ',h,'|',' // '.join(a+': '+b for a,b in L[:2])[:240])
sys.exit(1 if new else 0)
