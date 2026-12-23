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
for r,city,n,al in json.load(open('queue2.json')):
    rec={'r':r,'n':n};cand=[];allc=[]
    for key,pgn in [(k,p) for k in al for p in (1,2)]:
        s=g(B+'/kor/search?s_ci=I&s_K='+urllib.parse.quote(key)+('&page=2&s_p=2' if pgn==2 else ''));time.sleep(.6)
        for m in re.finditer(r'<a class="content_box" href="(/kor/(\w+)/(\d+))" title="([^"]*)">(.*?)</a>',s,re.S):
            t=html.unescape(m[4]);ar=re.sub(r'\s+',' ',txt(m[5]))
            if m[2] in('course','food','stay','festival'): continue
            allc.append(t+' '+ar[:60]) if N(key) in N(t) else 0
            if '#'+city not in ar: continue
            a,b=N(t),N(key);sc=3 if a==b or a==N(n) or a.startswith(b) else 2 if b in a else 1 if a in b and len(a)>2 else 0
            if sc: cand.append((sc,-len(a),m[1],t))
        if cand: break
    if cand:
        cand.sort(reverse=True);c=cand[0];s=g(B+c[2]);time.sleep(.6);t=txt(s)
        co=re.search(r'(3[3-8]\.\d{4,})\D{1,60}(12[4-9]\.\d{4,}|13[01]\.\d{4,})',s);co2=re.search(r'(12[4-9]\.\d{4,}|13[01]\.\d{4,})\D{1,60}(3[3-8]\.\d{4,})',s)
        ll=(float(co[1]),float(co[2])) if co else (float(co2[2]),float(co2[1])) if co2 else None
        ad=re.search(r'\|주소\|([^|]+)',t);i=t.find('|소개정보|');j=t.find('|공통정보|')
        rec.update(t=c[3],u=B+c[2],alt=[x[3] for x in cand[1:4]],ll=ll,ad=ad and ad[1],ov=t[max(0,i-900):i][-900:],info=t[i+6:j][:900],mod=(re.search(r'최종수정일\|([\d-]+)',t) or [0,0])[1])
    rec['all']=allc[:8]
    out['kr'].append(rec);json.dump(out,open('out/r2.json','w'),ensure_ascii=False)
