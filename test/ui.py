import subprocess,time,json,urllib.request,datetime,sys
from playwright.sync_api import sync_playwright
from PIL import Image
import atexit
sv=subprocess.Popen(['node','test/dev.mjs'],stdout=subprocess.PIPE);sv.stdout.readline();B='http://localhost:8788';atexit.register(sv.kill);ok=bad=0;errs=[];shots=[]
def T(n,c):
    global ok,bad
    if c: ok+=1
    else: bad+=1;print('실패:',n)
def rq(n,p,b=None):
    r=urllib.request.Request(B+'/api'+p,json.dumps(b).encode() if b else None,{'Content-Type':'application/json','Authorization':'Bearer '+'x'*20+n});
    try: return json.load(urllib.request.urlopen(r))
    except urllib.error.HTTPError as e: return json.load(e)
sql=lambda s:json.load(urllib.request.urlopen(urllib.request.Request(B+'/__sql',s.encode())))
day=lambda n:(datetime.datetime.utcnow()+datetime.timedelta(hours=9,days=n)).strftime('%Y-%m-%d')
J={'age':True,'terms':True,'privacy':True}
rq('boss','/signup',{**J,'name':'짹'})
def meet(**k): return rq('boss','/meets',{'kind':'여행','title':'경주 다녀온 이야기','desc':'경주에서 좋았던 골목과 맛집 이야기를 가볍게 나눠요. 아직 안 가 봤어도 괜찮아요.','area':'성수동','addr':'성수 어느 카페 2층','date':day(3),'time':'14:00','seats':6,'fee':'찻값만 각자','steps':['인사 나누기','좋았던 곳 이야기하기','궁금한 것 묻고 답하기'],**k})['id']
A=meet();meet(kind='커피',title='원두 세 가지 맛보기',date=day(4),time='15:00',area='합정동');meet(kind='운동',title='한강 따라 5km 걷기',date=day(9),time='10:00',area='여의도동')
for n,x in(('p1','느린걸음'),('p2','초록우산')): rq(n,'/signup',{**J,'name':x});rq(n,f'/meets/{A}/join',{'pledged':['dry','tell','care']})
rq('p1',f'/meets/{A}/talk',{'t':'대릉원이요. 아침에 걷고 싶어요.'})
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    def ctx(w=390,h=844): c=b.new_context(viewport={'width':w,'height':h},locale='ko-KR',timezone_id='America/New_York');g=c.new_page();g.set_default_timeout(6000);g.on('pageerror',lambda e:errs.append(str(e)));return g
    g=ctx();W=lambda n=650:g.wait_for_timeout(n)
    def S(n): W();g.screenshot(path=f'/tmp/{n}.png');shots.append(f'/tmp/{n}.png')
    st=lambda:g.inner_text('[role=status]');V=lambda s:g.locator(s).locator('visible=true').count()>0
    def tap(s): g.locator(s).locator('visible=true').first.click();W(450)
    def last(s): g.locator(s).locator('visible=true').last.click();W(450)
    def come(n): g.evaluate("([n])=>{location.hash='access_token='+'x'.repeat(20)+n+'&refresh_token=r&expires_at='+(Date.now()/1e3+9e3)}",[n]);g.reload();W(900)
    g.goto(B);W();S('home');T('목록',V('text=경주 다녀온 이야기') and V('text=원두 세 가지 맛보기'));T('한국 시간으로 보임',V('text=오후 2시부터 4시'))
    tap('button:text-is("커피")');T('주제 고르기',not V('text=경주 다녀온 이야기'));tap('button:text-is("전체")');tap('text=모든 동네');T('동네 고르기',V('button:text-is("합정동")'));S('town');tap('button:text-is("합정동")');T('동네만 보임',V('text=원두 세 가지 맛보기') and not V('text=경주 다녀온 이야기'));tap('button:text-is("합정동")');last('button:text-is("모든 동네")');tap('text=자세히 보기');S('detail');T('주소 숨김',V('text=참석하면 보여요'))
    g.go_back();W();T('뒤로 가기로 창 닫힘',not V('text=참석하기'));tap('text=자세히 보기');last('text=참석하기');T('가입 창',V('text=카카오로 가입하기'))
    g.evaluate("sessionStorage.setItem('moim_next',S.cur.id)");come('new1');T('돌아오면 동의부터',V('text=가입 전에 확인해 주세요'));tap('text=동의하고 계속하기');T('동의 막힘',st()=='모두 확인해 주세요')
    for t in('만 19세 이상이에요','모임 이용약관에 동의해요','개인정보 수집에 동의해요'): tap('text='+t)
    S('agree');tap('text=동의하고 계속하기');g.fill('[aria-label="모임에서 쓸 이름"]','관리자');tap('text=이 이름으로 할게요');T('사칭 막힘','운영자' in st());g.fill('[aria-label="모임에서 쓸 이름"]','바다여행');tap('text=이 이름으로 할게요');T('약속 창',V('text=참석 전에 약속해요'))
    for t in('술은 마시지 않고','못 가면 전날까지','사고 위험을 알고'): tap('text='+t)
    tap('text=약속하고 참석하기');T('참석됨',V('text=참석 취소') and V('text=성수 어느 카페 2층'));S('joined');T('화면 안 밀림',g.evaluate("document.getElementById('app').scrollTop===0&&document.querySelector('#app>div').getBoundingClientRect().height>780&&document.querySelector('[aria-label=\"모임 자세히\"]').getBoundingClientRect().bottom===innerHeight"));tap('text=대화 열기');T('대화방',V('text=대릉원이요'))
    g.fill('[aria-label="메시지"]','저는 동궁과 월지요! https://www.aroundtool.com/klink/?t=abc');tap('[aria-label="보내기"]');T('보냄',V('text=저는 동궁과 월지요'));T('K링크 버튼',V('text=K링크에서 열기'));T('적은 칸 비움',g.input_value('[aria-label="메시지"]')=='');S('chat')
    tap('button:text-is("도움")');S('help');tap('text=술을 권해요');tap('text=운영자에게 알리기');T('신고',st()=='운영자에게 알렸어요');g.go_back();W();T('대화 목록',V('text=참석한 모임의 대화만'));tap('nav >> text=내 모임');S('me');T('참석할 모임',V('text=참석할 모임 1개'))
    tap('text=모임장 신청');g.fill('[aria-label="인스타 아이디"]','sea.trip');tap('text=모임장 안전 수칙을');last('button:text-is("신청하기")');T('두 번 다녀온 뒤 신청','두 번' in st());g.go_back();W()
    sql(f"update moim_meets set starts=now()-interval '4 hours' where id='{A}'");g.reload();W(900);tap('nav >> text=내 모임');last('button:has-text("한마디")');tap('text=좋았어요');g.fill('[aria-label="한마디 평"]','처음 갔는데 편했어요');last('button:text-is("남기기")');T('한마디','남겼어요' in st())
    tap('text=모임 탈퇴');S('ask');tap('text=계속 이용할게요');T('탈퇴 그만두기',V('text=바다여행'))
    h=g;g=ctx();g.goto(B);come('boss');tap('nav >> text=모임');T('운영자 + 버튼',V('[aria-label="모임 열기"]'));tap('[aria-label="모임 열기"]');g.fill('#hn','와인 한잔');g.fill('#hd',day(6));g.fill('#ha','연희동');g.fill('#hp','어느 카페');last('button:text-is("모임 열기")');T('술 막힘','술이' in st());g.fill('#hn','전주, 한옥마을 다음엔 어디');S('host');last('button:text-is("모임 열기")');W(900);T('모임 열림',V('text=전주, 한옥마을 다음엔 어디'))
    tap('nav >> text=내 모임');tap('text=신청과 신고 확인');T('신고 보임',V('text=술을 권해요'));S('admin');tap('button:text-is("바다여행")');T('제재 고르기',V('text=영구 정지'));tap('text=영구 정지');W();T('정지','정지했어요' in st());tap('text=확인 끝내기');T('신고 끝',V('text=확인할 신고가 없어요'));g.go_back();W();tap('text=전주, 한옥마을');S('manage');T('관리',V('text=참석 신청 받기'));tap('[role=switch]');T('모집 멈춤','마쳤어요' in st())
    g=h;g.reload();W(900);tap('nav >> text=내 모임');T('정지 안내',V('text=이유: 신고: 술을 권해요'));S('blocked')
    for w,hh in((360,640),(320,568),(1280,900)):
        g=ctx(w,hh);g.goto(B);W(900);T(f'가로 넘침 {w}',g.evaluate("document.documentElement.scrollWidth<=innerWidth && [...document.querySelectorAll('#app section')].every(e=>e.scrollWidth<=e.clientWidth+1)"))
        if w==1280: S('pc')
        tap('text=자세히 보기');T(f'참석 버튼 보임 {w}',g.locator('text=참석하기').locator('visible=true').last.bounding_box()['y']<hh)
    g=ctx();g.goto(B+'/?m='+A);W(1000);T('공유 주소로 바로 열림',V('text=처음 갔는데 편했어요'));g.goto(B+'/terms.html');T('약관',V('text=제4조 술 없는 모임'));b.close()
sv.kill();T('화면 오류 없음',not errs);print(errs[:3]);print(f'통과 {ok} / 실패 {bad}')
im=[Image.open(x) for x in shots if 'pc' not in x];w=Image.new('RGB',(6*400,-(-len(im)//6)*854),'#777')
for i,x in enumerate(im): w.paste(x,((i%6)*400,(i//6)*854))
w.save('/tmp/all.png')
