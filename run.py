# 2026-12-24 광주 장소 사진 후보: 위키미디어 공용(CC0·PD·CC BY·BY-SA)만, 이름 검색 + 좌표 둘레 350m
import subprocess,sys;subprocess.run([sys.executable,'-m','pip','install','-q','--break-system-packages','--target','/tmp/pl','pillow']);sys.path.insert(0,'/tmp/pl')
import json,os,time,urllib.parse
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
import photos_lib as L
os.makedirs('out/gjphoto',exist_ok=True);R=json.load(open('photo_q.json'))
try: F=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',26)
except Exception: F=ImageFont.load_default()
def geo(la,lo):
    q=urllib.parse.urlencode({'action':'query','format':'json','generator':'geosearch','ggsnamespace':6,'ggscoord':f'{la}|{lo}','ggsradius':350,'ggslimit':20,'prop':'imageinfo','iiprop':'url|size|extmetadata|mime','iiurlwidth':320})
    out=[]
    for pg in json.loads(L.get(L.COMMONS+'?'+q)).get('query',{}).get('pages',{}).values():
        ii=(pg.get('imageinfo') or [{}])[0];md=ii.get('extmetadata',{});lic=L._lic(md.get('LicenseShortName',{}).get('value'))
        if not lic or ii.get('mime')!='image/jpeg' or (ii.get('width') or 0)<900: continue
        a=L.re.sub(r'<[^>]+>','',md.get('Artist',{}).get('value','')).strip() or '작가 미상'
        out.append({'id':f"commons:{pg['pageid']}",'title':pg['title'].replace('File:',''),'url':ii['url'],'thumb':ii.get('thumburl'),'creator':a[:80],'creator_url':None,'license':lic[0],'license_version':lic[1],'license_url':lic[2],'foreign_landing_url':ii.get('descriptionurl'),'source':'wikimedia','width':ii['width'],'height':ii['height'],'geo':1})
    return out
for i,la,lo,qs in R:
    seen,P=set(),[]
    def add(rs):
        for r in rs:
            if r['id'] not in seen: seen.add(r['id']);P.append(r)
    for q in qs:
        for k in range(3):
            try: add(L.search_commons(q,8));break
            except Exception as e: print(i,q,str(e)[:60]);time.sleep(5)
        time.sleep(.6)
    P=P[:14]
    try: add(geo(la,lo))
    except Exception as e: print('geo',i,e)
    P=P[:20]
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
