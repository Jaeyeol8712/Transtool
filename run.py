# 2026-12-24 광주 장소 사진 후보: 위키미디어 공용(CC0·PD·CC BY·BY-SA)만, 이름 검색 + 좌표 둘레 350m
import subprocess,sys;subprocess.run([sys.executable,'-m','pip','install','-q','--break-system-packages','--target','/tmp/pl','pillow']);sys.path.insert(0,'/tmp/pl')
import json,os,time,urllib.parse
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
import photos_lib as L
import shutil;shutil.rmtree('out/gjphoto',ignore_errors=True);os.makedirs('out/gjphoto');R=json.load(open('photo_q.json'))
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
except Exception: F=ImageFont.load_default()
def geo(la,lo,rad=350):
    q=urllib.parse.urlencode({'action':'query','format':'json','generator':'geosearch','ggsnamespace':6,'ggscoord':f'{la}|{lo}','ggsradius':rad,'ggslimit':20,'prop':'imageinfo','iiprop':'url|size|extmetadata|mime','iiurlwidth':320})
    out=[]
    for pg in json.loads(L.get(L.COMMONS+'?'+q)).get('query',{}).get('pages',{}).values():
        ii=(pg.get('imageinfo') or [{}])[0];md=ii.get('extmetadata',{});lic=L._lic(md.get('LicenseShortName',{}).get('value'))
        if not lic or ii.get('mime')!='image/jpeg' or (ii.get('width') or 0)<900: continue
        a=L.re.sub(r'<[^>]+>','',md.get('Artist',{}).get('value','')).strip() or '작가 미상'
        out.append({'id':f"commons:{pg['pageid']}",'title':pg['title'].replace('File:',''),'url':ii['url'],'thumb':ii.get('thumburl'),'creator':a[:80],'creator_url':None,'license':lic[0],'license_version':lic[1],'license_url':lic[2],'foreign_landing_url':ii.get('descriptionurl'),'source':'wikimedia','width':ii['width'],'height':ii['height'],'geo':1})
    return out
FAR={'gwangju_'+x for x in ('lake','hwanbyeok','woljeong','uijae','science','zoo','family','tower','penguin','songjeong','lift','folk')}
def info(pages):
    out=[]
    for pg in sorted(pages,key=lambda x:x.get('index',0)):
        ii=(pg.get('imageinfo') or [{}])[0];md=ii.get('extmetadata',{});lic=L._lic(md.get('LicenseShortName',{}).get('value'))
        if not lic or ii.get('mime')!='image/jpeg' or (ii.get('width') or 0)<800: continue
        a=L.re.sub(r'<[^>]+>','',md.get('Artist',{}).get('value','')).strip() or '작가 미상'
        out.append({'id':f"commons:{pg['pageid']}",'title':pg['title'].replace('File:',''),'url':ii['url'],'thumb':ii.get('thumburl'),'creator':a[:80],'creator_url':None,'license':lic[0],'license_version':lic[1],'license_url':lic[2],'foreign_landing_url':ii.get('descriptionurl'),'source':'wikimedia','width':ii['width'],'height':ii['height']})
    return out
PR={'prop':'imageinfo','iiprop':'url|size|extmetadata|mime','iiurlwidth':320,'action':'query','format':'json'}
A=lambda **k:json.loads(L.get(L.COMMONS+'?'+urllib.parse.urlencode({**PR,**k}))).get('query',{})
def hits(q): return info(A(generator='search',gsrnamespace=6,gsrsearch=q,gsrlimit=15).get('pages',{}).values())
def cat(q):
    c=[x['title'] for x in json.loads(L.get(L.COMMONS+'?'+urllib.parse.urlencode({'action':'query','format':'json','list':'search','srnamespace':14,'srsearch':q,'srlimit':4})))['query']['search']]
    if c: print('    ',c)
    out=[]
    for t in c[:3]:
        if any(w in t for w in ('Gwangju','광주','Mudeung','Hwanbyeok','Uchi','Wolbong')): out+=info(A(generator='categorymembers',gcmtitle=t,gcmtype='file',gcmlimit=20).get('pages',{}).values())
    return out
for i,la,lo,qs in R:
    seen,P=set(),[]
    def add(rs):
        for r in rs:
            if r['id'] not in seen: seen.add(r['id']);P.append(r)
    for q in qs:
        for fn,nm in ((lambda:hits(q),'commons'),(lambda:cat(q),'cat'),*(((lambda:L._search(q,8),'openverse'),) if q==qs[0] or q==qs[-1] else ())):
            try: x=fn(); add(x); print('  ',i[8:],q,nm,len(x))
            except Exception as e: print('  ',i[8:],q,nm,'ERR',str(e)[:80])
            time.sleep(1.2)
    P=P[:22]
    try: add(geo(la,lo,1000 if i in FAR else 350))
    except Exception as e: print('geo',i,e)
    P=P[:30]
    def dl(r):
        try: return L.load_img(r['thumb'] or r['url'],320),r
        except Exception as e: return None
    X=[x for x in ThreadPoolExecutor(4).map(dl,P) if x]
    print(i,len(P),len(X))
    if not X: continue
    S=Image.new('RGB',(1300,(len(X)+4)//5*200),'white');d=ImageDraw.Draw(S)
    for n,(t,_) in enumerate(X):
        t.thumbnail((252,192));x,y=n%5*260+4,n//5*200+4;S.paste(t,(x,y));d.rectangle((x,y,x+44,y+32),fill='black');d.text((x+5,y+2),str(n+1),font=F,fill='yellow')
    S.save(f'out/gjphoto/{i}.jpg',quality=78);json.dump([r for _,r in X],open(f'out/gjphoto/{i}.json','w'),ensure_ascii=False,indent=1)
# 이름을 바꿔 한 번 더
