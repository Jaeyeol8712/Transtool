# 화면 만들기: python3 web/build.py → dist/ (이 폴더를 moim 저장소에 그대로 올린다)
import os,json,shutil,re
H=os.path.dirname(os.path.abspath(__file__));D=os.path.join(H,'..','dist');os.makedirs(D,exist_ok=True);R=lambda f:open(os.path.join(H,f),encoding='utf-8').read()
css='''@font-face{font-family:"Pretendard Variable";src:url(/pretendard.woff2) format("woff2");font-weight:45 920;font-display:swap}
*{-webkit-tap-highlight-color:transparent}html,body{margin:0;height:100%;overflow:hidden;background:#DCDCE2;overscroll-behavior:none}
#root{height:100%;display:grid;justify-content:center;grid-template-columns:minmax(0,480px)}
#app{position:relative;height:100dvh;overflow:hidden;overflow:clip;background:#000;color:#111114;font-family:-apple-system,"Apple SD Gothic Neo","Pretendard Variable",Pretendard,"Noto Sans KR",sans-serif;font-size:15px;line-height:22px;letter-spacing:-.015em;word-break:keep-all;-webkit-font-smoothing:antialiased}
button{-webkit-user-select:none;user-select:none;touch-action:manipulation}a{color:#111114}input,textarea{border-radius:0;-webkit-appearance:none;appearance:none}input::placeholder,textarea::placeholder{color:#75757C}
:is(button,a):focus-visible{outline:3px solid #CF3520;outline-offset:2px}input:focus,textarea:focus{outline:0}
.p{transition:transform .18s ease,opacity .18s ease}.p:active{transform:scale(.96);opacity:.75}.r:active{background:#E5E5EA!important}
.wait{animation:w 1.2s ease-in-out infinite alternate}@keyframes w{to{opacity:.5}}
@media(min-width:640px) and (min-height:760px){#root{align-items:center}#app{height:min(100dvh - 48px,900px);border-radius:36px;box-shadow:0 30px 80px rgba(17,17,20,.22)}}
@media(prefers-reduced-motion:reduce){.mv,.p{transition:none!important}.wait{animation:none}}'''
html=f'''<!DOCTYPE html>
<html lang="ko"><head><meta charset="utf-8"><title>모임</title>
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover,interactive-widget=resizes-content">
<meta name="description" content="동네 사람들과 여행, 커피, 책 이야기를 가볍게 나누는 술 없는 모임이에요."><link rel="canonical" href="https://moim.aroundtool.com/">
<meta name="theme-color" content="#F2F2F7"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="모임"><meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta property="og:title" content="모임"><meta property="og:description" content="동네 사람들과 가볍게 이야기하는 술 없는 모임이에요."><meta property="og:url" content="https://moim.aroundtool.com/"><meta property="og:type" content="website">
<link rel="manifest" href="/manifest.webmanifest"><link rel="icon" href="/icon-192.png"><link rel="apple-touch-icon" href="/icon-180.png"><link rel="preconnect" href="https://moim-api.aroundtool.workers.dev" crossorigin>
<style>{css}</style></head><body><div id="root"></div><noscript>모임을 보려면 자바스크립트를 켜 주세요.</noscript><template id="tpl">{R('template.html')}</template>
<script>{R('runtime.js')}
{R('app.js')}</script></body></html>'''
W=lambda f,t:open(os.path.join(D,f),'w',encoding='utf-8').write(t)
W('index.html',html);W('404.html','<!DOCTYPE html><meta charset="utf-8"><title>모임</title><script>location.replace("/")</script><a href="/">모임으로 가기</a>');W('CNAME','moim.aroundtool.com\n');W('.nojekyll','');W('robots.txt','User-agent: *\nAllow: /\nSitemap: https://moim.aroundtool.com/sitemap.xml\n');W('sitemap.xml','<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://moim.aroundtool.com/</loc></url></urlset>')
W('sw.js',"self.addEventListener('install',e=>self.skipWaiting());self.addEventListener('activate',e=>e.waitUntil(clients.claim()));self.addEventListener('fetch',()=>{});\n")
W('manifest.webmanifest',json.dumps({"name":"모임","short_name":"모임","start_url":"/","scope":"/","display":"standalone","background_color":"#F2F2F7","theme_color":"#F2F2F7","lang":"ko","icons":[{"src":"/icon-192.png","sizes":"192x192","type":"image/png"},{"src":"/icon-512.png","sizes":"512x512","type":"image/png","purpose":"any maskable"}]},ensure_ascii=False))
for f in os.listdir(os.path.join(H,'static')): shutil.copy(os.path.join(H,'static',f),D)
# 약관·처리방침: legal/*.md → 읽는 쪽
import html as E
def md(t):
    o=[];L=t.strip().split('\n');i=0;inl=lambda s:re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',E.escape(s))
    while i<len(L):
        l=L[i]
        if l.startswith('|'):
            r=[]; 
            while i<len(L) and L[i].startswith('|'): r.append([c.strip() for c in L[i].strip('|').split('|')]);i+=1
            o.append('<div class="t"><table><tr>'+''.join(f'<th>{inl(c)}</th>' for c in r[0])+'</tr>'+''.join('<tr>'+''.join(f'<td>{inl(c)}</td>' for c in x)+'</tr>' for x in r[2:])+'</table></div>');continue
        m=re.match(r'(#+) (.*)',l)
        if m: n=len(m[1]);o.append(f'<h{n}>{inl(m[2])}</h{n}>')
        elif re.match(r'(- |\d+\. )',l):
            g='ul' if l[0]=='-' else 'ol';r=[]
            while i<len(L) and re.match(r'(- |\d+\. )',L[i]): r.append(re.sub(r'^(- |\d+\. )','',L[i]));i+=1
            o.append(f'<{g}>'+''.join(f'<li>{inl(x)}</li>' for x in r)+f'</{g}>');continue
        elif l.strip(): o.append(f'<p>{inl(l)}</p>')
        i+=1
    return '\n'.join(o)
for f,t in(('terms','모임 이용약관'),('privacy','모임 개인정보처리방침')):
    W(f+'.html',f'<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>{t}</title><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><link rel="icon" href="/icon-192.png"><style>@font-face{{font-family:P;src:url(/pretendard.woff2);font-weight:45 920;font-display:swap}}body{{margin:0 auto;max-width:680px;padding:28px 20px 80px;font:16px/1.65 -apple-system,"Apple SD Gothic Neo",P,sans-serif;color:#111114;word-break:keep-all}}h1{{font-size:26px;letter-spacing:-.03em}}h2{{margin:34px 0 8px;font-size:18px}}p,li{{color:#33333A}}.t{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;font-size:15px}}th,td{{padding:10px 8px;border-bottom:1px solid #DDDDE2;text-align:left;vertical-align:top}}a{{color:#CF3520}}</style></head><body>{md(R("legal/"+f+".md"))}<p><a href="/">모임으로 돌아가기</a></p></body></html>')
print('dist',len(html))
