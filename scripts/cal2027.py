# 2027 공휴일 달력 (월력요항 값은 글의 표와 같음)
import calendar,datetime as D
H={'1-1':'신정','2-6':'설 연휴','2-7':'설날','2-8':'설 연휴','2-9':'대체','3-1':'삼일절','5-1':'노동절','5-3':'대체','5-5':'어린이날','5-13':'부처님오신날','6-6':'현충일','7-17':'제헌절','7-19':'대체','8-15':'광복절','8-16':'대체','9-14':'추석 연휴','9-15':'추석','9-16':'추석 연휴','10-3':'개천절','10-4':'대체','10-9':'한글날','10-11':'대체','12-25':'성탄절','12-27':'대체'}

def html():
    o=''
    for m in range(1,13):
        w,n=calendar.monthrange(2027,m);w=(w+1)%7
        g=''.join(f'<i>{x}</i>' for x in '일월화수목금토')+'<span></span>'*w
        L=[]
        for d in range(1,n+1):
            k=H.get(f'{m}-{d}');wd=(w+d-1)%7
            g+=f'<span class="{"yD" if k=="대체" else "yH" if k else "ySun" if wd==0 else "ySat" if wd==6 else ""}">{d}</span>'
            if k:L.append((d,k))
        T=[]
        for d,k in L:
            if T and T[-1][1].split()[0][0]==k[0] and k!='대체' and m in(2,9): T[-1]=(T[-1][0],'설날 연휴' if m==2 else '추석 연휴',d)
            else:T.append((d,k,d))
        t=''.join(f"<li><b>{a}{'~'+str(b) if b!=a else ''}일</b>{'대체공휴일' if k=='대체' else k}</li>" for a,k,b in T)
        o+=f'<div class="m{" on" if m==1 else ""}"><b class="t">{m}월</b><div class="g">{g}</div>{f"<ul>{t}</ul>" if t else ""}</div>'
    return f'<div class="y27n"><button type="button" aria-label="앞 달">‹</button><b>2027년 {1}월</b><button type="button" aria-label="다음 달">›</button></div><div class="y27">'+o+'</div><div class="y27b"><a href="/assets/guide/calendar-2027.png" download="2027 calendar.png">한 해 달력 저장</a><button type="button">인쇄하기</button></div>'
