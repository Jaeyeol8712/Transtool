import urllib.request,urllib.parse,re,os
os.makedirs('out',exist_ok=True)
def g(u):
    try:
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'aroundtool-klink-check/1.0 (+https://www.aroundtool.com)'}),timeout=30);return str(r.status)+' '+r.geturl()+'\n'+r.read().decode('utf8','replace')
    except Exception as e: return 'ERR '+str(e)
B='https://www.ktriptips.com'
open('out/robots.txt','w').write(g(B+'/robots.txt'))
open('out/detail.html','w').write(g(B+'/kor/tourspot/126472'))
q=urllib.parse.quote('비자림')
for i,u in enumerate([B+'/kor/search',B+'/kor/search?s_ci=C&s_q='+q,B+'/kor/search?q='+q,B+'/kor/search?keyword='+q]):
    open(f'out/s{i}.html','w').write(g(u))
