# 고른 사진의 설명·분류·좌표 확인
import json,urllib.parse,re,photos_meta as L
T=['Yangnim Church.jpg','Observatory in the Sajik Park.jpg','Chungjang-ro.jpg','광주극장.JPG','구 전남도청.jpg','Korea-Gwangju Folk Museum 4650-07.JPG','환벽당.JPG','Gwangju Museum of Art.jpg']
q=urllib.parse.urlencode({'action':'query','format':'json','titles':'|'.join('File:'+t for t in T),'prop':'imageinfo|categories|coordinates','iiprop':'extmetadata','cllimit':200,'colimit':50})
R={}
for pg in json.loads(L.get('https://commons.wikimedia.org/w/api.php?'+q))['query']['pages'].values():
    m=(pg.get('imageinfo') or [{}])[0].get('extmetadata',{})
    R[pg['title']]=dict(d=re.sub(r'<[^>]+>','',m.get('ImageDescription',{}).get('value',''))[:300],date=m.get('DateTimeOriginal',{}).get('value','')[:40],c=[c['title'] for c in pg.get('categories',[])],ll=pg.get('coordinates'))
json.dump(R,open('out/gjmeta.json','w'),ensure_ascii=False,indent=1)
