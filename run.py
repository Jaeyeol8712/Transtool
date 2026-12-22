import urllib.request,urllib.parse,re,os,json,html,time,math
os.makedirs('out',exist_ok=True)
UA={'User-Agent':'aroundtool-klink-check/1.0 (+https://www.aroundtool.com)'}
def g(u):
    for k in range(3):
        try: return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=30).read().decode('utf8','replace')
        except Exception as e: time.sleep(3*(k+1))
    return ''
Q=json.load(open('queue.json'));B='https://www.ktriptips.com';N=lambda s:re.sub(r'[^0-9A-Za-z가-힣]','',s)
def hav(a,b,c,d): return math.hypot((a-c)*111,(b-d)*111*math.cos(math.radians(a)))
out={'kr':[],'ov':[]}
def txt(s):
    s=re.sub(r'<(script|style).*?</\1>','',s,flags=re.S);s=html.unescape(re.sub(r'<[^>]+>','|',s));return re.sub(r'\s*\|[|\s]*','|',s)
for r,city,n in Q['kr']:
    rec={'r':r,'n':n};cand=[]
    for key in dict.fromkeys([n,n.replace(city+' ',''),n.split(' ')[-1]]):
        s=g(B+'/kor/search?s_ci=I&s_K='+urllib.parse.quote(key));time.sleep(.6)
        for m in re.finditer(r'<a class="content_box" href="(/kor/(\w+)/(\d+))" title="([^"]*)">(.*?)</a>',s,re.S):
            t=html.unescape(m[4]);ar=re.sub(r'\s+',' ',txt(m[5]))
            if m[2] in('course','food','stay','festival','shopping'): continue
            if '#'+city not in ar: continue
            a,b=N(t),N(key);sc=3 if a==b or a==N(n) else 2 if b in a else 1 if a in b and len(a)>2 else 0
            if sc: cand.append((sc,-len(a),m[1],t))
        if cand: break
    if cand:
        cand.sort(reverse=True);c=cand[0];s=g(B+c[2]);time.sleep(.6);t=txt(s)
        co=re.search(r'(3[3-8]\.\d{4,})\D{1,60}(12[4-9]\.\d{4,}|13[01]\.\d{4,})',s);co2=re.search(r'(12[4-9]\.\d{4,}|13[01]\.\d{4,})\D{1,60}(3[3-8]\.\d{4,})',s)
        ll=(float(co[1]),float(co[2])) if co else (float(co2[2]),float(co2[1])) if co2 else None
        ad=re.search(r'\|주소\|([^|]+)',t);i=t.find('|소개정보|');j=t.find('|공통정보|')
        rec.update(t=c[3],u=B+c[2],alt=[x[3] for x in cand[1:4]],ll=ll,ad=ad and ad[1],ov=t[max(0,i-900):i][-900:],info=t[i+6:j][:900],mod=(re.search(r'최종수정일\|([\d-]+)',t) or [0,0])[1])
    out['kr'].append(rec);json.dump(out,open('out/r.json','w'),ensure_ascii=False)
W='https://en.wikipedia.org/w/api.php?format=json&action=query&redirects=1&prop=coordinates|extracts|langlinks&exintro=1&explaintext=1&lllimit=200&'
def nomi(q,c):
    s=g('https://nominatim.openstreetmap.org/search?format=json&limit=5&namedetails=1&accept-language=en&q='+urllib.parse.quote(q));time.sleep(1.2)
    try: L=json.loads(s)
    except: return None
    L=[x for x in L if hav(float(x['lat']),float(x['lon']),*c)<130]
    return L and {'lat':float(L[0]['lat']),'lng':float(L[0]['lon']),'name':L[0]['display_name'][:110],'cls':L[0]['class']+'/'+L[0]['type'],'nd':{k:v for k,v in (L[0].get('namedetails') or {}).items() if k in('name','name:en','name:ko','name:ja','name:zh','name:vi')}} or None
for r,w,k in Q['ov']:
    c=Q['c'][r];rec={'r':r,'w':w,'k':k};pg=None
    for u in (W+'titles='+urllib.parse.quote(w),W+'generator=search&gsrlimit=1&gsrsearch='+urllib.parse.quote(w)):
        try: p=list(json.loads(g(u))['query']['pages'].values())[0]
        except Exception: continue
        time.sleep(.3)
        if 'missing' in p: continue
        co=p.get('coordinates')
        if co and hav(co[0]['lat'],co[0]['lon'],*c)<130: pg=p;break
    if pg: rec.update(wt=pg['title'],ll=[pg['coordinates'][0]['lat'],pg['coordinates'][0]['lon']],ex=pg.get('extract','')[:420],lang={l['lang']:l['*'] for l in pg.get('langlinks',[]) if l['lang'] in('ko','ja','zh','vi')})
    rec['osm']=nomi(w,c) or nomi(k,c)
    out['ov'].append(rec);json.dump(out,open('out/r.json','w'),ensure_ascii=False)
