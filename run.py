# K16 같이 고치기: 실제 사이트·실제 서버로 두 사람 시험 (끝나면 시험 일정은 지운다)
import subprocess, sys, os, json, re
subprocess.run([sys.executable,'-m','pip','install','-q','playwright'],check=True); subprocess.run([sys.executable,'-m','playwright','install','--with-deps','chromium','webkit'],check=True,stdout=subprocess.DEVNULL)
import site, importlib; sys.path.append(site.getusersitepackages()); importlib.invalidate_caches()
from playwright.sync_api import sync_playwright
os.makedirs('out',exist_ok=True); R={}; er=[]
PL="S.plan&&S.plan.days.map(d=>d.stops.map(x=>x.id||x.slot).join('/')).join('|')"
with sync_playwright() as pw:
    def mk(eng,url):
        b=getattr(pw,eng).launch(); c=b.new_context(viewport={'width':390,'height':844},locale='ko-KR',is_mobile=True,has_touch=True)
        c.route(re.compile(r'googletagmanager|google-analytics|clarity\.ms|googlesyndication|doubleclick'),lambda r:r.abort())
        p=c.new_page(); p.on('pageerror',lambda e:er.append(eng+' '+str(e)[:200])); p.goto(url,wait_until='domcontentloaded'); p.wait_for_function("typeof PLACES!=='undefined'&&PLACES.length>100&&typeof coOn==='function'",timeout=40000); p.wait_for_timeout(5000); return p
    A=mk('chromium','https://www.aroundtool.com/klink/?cotest=1')
    A.evaluate("()=>{LEAVING_OK=true;Object.defineProperty(navigator,'share',{value:undefined,configurable:true});S.saved=PLACES.filter(x=>x.r==='gyeongju'&&!isFood(x)).slice(0,6).map(x=>x.id);S.order=['gyeongju'];savedRegions();S.plan=generatePlan();S.ui.planSeg='route';persist();go('plan');ACT.shareTrip()}"); A.wait_for_timeout(600)
    A.fill('#co-n','시험1'); A.click('#co-go'); A.wait_for_selector('#sh-url',timeout=15000); u=A.input_value('#sh-url'); A.evaluate('closeModal()')
    try:
        B=mk('webkit',u); B.evaluate('LEAVING_OK=true'); R['제목']=B.inner_text('.co-h'); B.screenshot(path='out/co1.jpg',type='jpeg',quality=60); B.fill('#co-n','시험2'); B.click('#co-go'); B.wait_for_timeout(2500)
        R['막대']=B.inner_text('.co-bar'); R['처음 같음']=A.evaluate(PL)==B.evaluate(PL)
        B.evaluate("()=>{const p=PLACES.find(x=>x.r==='gyeongju'&&!isFood(x)&&!S.saved.includes(x.id)&&!S.plan.days.some(d=>d.stops.some(s=>s.id===x.id)));toggleSave(p.id);Plan.add(p.id,0);renderPanel()}"); B.wait_for_timeout(3500); A.wait_for_timeout(5500)
        R['넣은 뒤 같음']=A.evaluate(PL)==B.evaluate(PL); R['알림']=A.evaluate("(document.querySelector('.co-toast')||{}).innerText||''"); A.screenshot(path='out/co2.jpg',type='jpeg',quality=60)
        A.evaluate("()=>{Plan.remove(0,S.plan.days[0].stops.findIndex(s=>s.k==='place'));renderPanel()}"); B.evaluate("()=>{const d=S.plan.days[S.plan.days.length-1].stops,i=d.findIndex(s=>s.k==='place');Plan.moveTo(S.plan.days.length-1,i,1);renderPanel()}"); A.wait_for_timeout(11000)
        R['동시에 고친 뒤 같음']=A.evaluate(PL)==B.evaluate(PL); R['기록']=A.evaluate("CO.doc.log.length"); A.evaluate('ACT.coLog()'); A.wait_for_timeout(500); A.screenshot(path='out/co3.jpg',type='jpeg',quality=60)
    finally:
        A.evaluate("()=>{closeModal();ACT.coLog()}"); A.wait_for_timeout(400); A.click('#co-end'); A.wait_for_timeout(200); A.click('#co-end'); A.wait_for_timeout(2500); R['끝낸 뒤']=A.evaluate("[!!S.co,!!S.plan]")
    B.wait_for_timeout(6500); R['친구 화면']=B.evaluate("[!!S.co,!!S.plan]"); C=mk('chromium',u); R['끝난 링크 안내']=C.evaluate("(document.querySelector('.co-toast')||{}).innerText||''")
R['오류']=er; json.dump(R,open('out/co.json','w'),ensure_ascii=False,indent=1); print(json.dumps(R,ensure_ascii=False))
