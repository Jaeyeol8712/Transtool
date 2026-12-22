# 매일 콘텐츠 작성 브리프 (2026-12-03, 형식은 daily_1202)

aroundtool.com(어라운드툴) 여행·맛집·가이드 글과 K링크(aroundtool.com/klink, 여행 지도) 명소 안내를 쓴다. 저장소: /home/claude/transtool
**지정한 파일 하나만 만든다** (다른 파일·git 건드리지 않음, 빌드 돌리지 않음). 파일 맨 위 docstring에 확인일 2026-12-03, 못 쓴 것·확인 못 한 숫자 메모.

## 형식 예시 (12-02 완성본, 그대로 따라 한다)
- 새 국내 지역(ARTICLES·SPOTS·PLACES·STAYS·META): scripts/daily_1202/suncheon.py, suwon.py
- 새 해외 지역(CITY_LINES·SPOTS·ARTICLES): scripts/daily_1202/yufuin.py, samui.py (형식 설명: scripts/klink/tools/overseas_data.py 맨 위)
- 기존 지역 글(ARTICLES만): scripts/daily_1202/dom.py, ov.py
- 가이드(GUIDE dict): scripts/daily_1202/yufuin_guide.py, guam_guide.py
- 계산기: scripts/calc_1202.py + src/tools/gapyeong_ticket_combo_calculator.html, sgd_singapore_budget_calculator.html
- 페이지 생성 방식 참고: scripts/daily_1202/__init__.py

```python
ARTICLES = [ dict(kind="trip"|"season", slug=..., region=..., places=[K링크 장소 id, ...], kw=("키워드", 검색수), name=짧은 이름,
             title=..., desc=..., intro=..., first="먼저 알아둘 것: ...", cards=[(h2, html), ...3~5개], table=([머리], [[...],...]),
             tip=..., faq=[(질문, 답)]*5, sources=[("이름 (확인 2026.12.03)", url), ...]) ]
SPOTS = { 장소id: dict(one=, see=[3개], facts=dict(hours,fee,stay,when,access), tips=[2~3개], src=[(이름,url)], checked="2026-12-03", photo=None) }
PLACES = {}   # 새 국내 지역 담당만
STAYS = []    # 새 국내 지역 담당만
```

## 글 구성 (대표 확정 시안, 바꾸지 않음)
제목+한 줄 소개(intro) → 먼저 알아둘 것(first, 결론 2~3문장) → 카드 3~5개(h2 짧게, 조건은 괄호) → 정리 표 1개(첫 열 짧은 이름, 칸 한두 줄) → 노란 실전 팁(tip 1~2문장) → 자주 묻는 질문 5개 → 근거 자료. 요약형(휴대폰 한 화면 반~두 화면), 해요체, 짧은 문장. 이모지·색 표현 금지. '비슷한 글' 목록 넣지 않음.
- title: 지정 키워드를 맨 앞에. 띄어쓰기는 자연스럽게("대전맛집" → "대전 맛집"). 사이트 기존 글 제목과 겹치지 않게(`grep -o '<title>[^<]*' /home/claude/transtool/*<지역>*.html` 로 확인).
- desc: 120자 안팎 '~정리했습니다.', 기존 글 설명과 다르게. intro: 한 문장, 핵심어 <b>굵게</b>.
- 카드 HTML은 <p>·<ul><li>·<ol><li>·<b>·<a href="/...">만. 사이트 내부 링크는 실제 있는 파일만(ls로 확인). 같은 지역 기존 글(travel-<지역>.html 등)에 1~2번 링크.
- 해외 지역 글도 kind="trip" (맛집 글이라도 slug travel-<지역>-food), 국내 먹거리 글만 kind="season"(slug season-<영문>).

## K링크 연결 (중요)
- places 에 이 글이 다루는 K링크 장소 id. **그 장소의 K링크 이름(아래 배정표에 적음)을 본문에 정확히 그대로 3번 이상**(제목에 들어가면 더 좋음).

## 사실 확인
- WebFetch·WebSearch로 열리지 않는 페이지를 curl·wget·파이썬 등 다른 방법으로 받지 않는다. 못 연 것은 그대로 두고 보고한다.
- 공식 출처만: 지자체·한국관광공사(visitkorea.or.kr, korean.visitkorea.or.kr, ktriptips.com)·시설 공식 사이트·국가유산청·국립공원공단·코레일·현지 관광청(JNTO·홍콩관광청 discoverhongkong.com·베트남 관광청)·시설 공식·공항 공식. 블로그·여행사 후기 금지(언론은 공식 발표 인용일 때 보조).
- WebSearch로 찾고 필요하면 WebFetch(또는 web-fetch 에이전트)로 열어 숫자 확인. 근거 자료 이름 끝에 "(확인 2026.12.03)".
- 바뀔 수 있는 수치는 '약'·'(2026년 기준)'. 확인 못 한 시간·요금은 '방문 전 확인'. **지어내지 않는다.**
- 가게 이름은 공식 출처(지자체 지정·공식 사이트·관광공사 페이지)가 있을 때만. 후기처럼 쓰지 않음("먹어 보니" 금지). 예약 대행·흥정 문구 금지.
- 해외 요금은 현지 통화 그대로(엔·위안·동·홍콩달러), 환산하지 않음(계산기 예시는 예외).
- 근거가 모자라 글을 못 쓰면 쓰지 말고 보고. 글마다 '기준일·공식 출처 링크·직접 확인한 값' 중 하나 이상 반드시(S1 규칙).

## SPOTS (명소 안내, K링크 장소 화면)
- one 두 문장 이내, see 정확히 3개, facts 5개(hours·fee·stay·when·access), tips 2~3개(구체적인 한 문장: 휴무·붐비는 시간 피하기·표 사는 법·동선·현금/카드 등. 빈말 금지), src 1~3개 공식, checked="2026-12-03", photo=None.

## 새 국내 지역 담당만: PLACES·STAYS·META
- PLACES = { id: dict(ko=("이름","한 줄 설명 20자 안팎"), en=("Name","one-line"), zh=("名称","说明"), ja=("名前","説明"), lat=, lng=, o=[여는 시각, 닫는 시각](24시간제 소수, 상시 [0,24]), cost=성인 요금(원, 무료 0), closed=[쉬는 요일 0=일~6=토], best="am"|"day"|"eve"|"night"|"any", meal=None|"any", h=머무는 시간, cat="palace"|"nature"|"food"|"shop"|"night"|"fun"|"cafe", st="도로명 주소") }
- 좌표는 공식 주소/시설 기준 소수 4자리. id는 지정 접두어.
- STAYS = [ (id, lat, lng, ["ko 권역 이름","zh","en","ja"], ["ko 한 줄 설명","zh","en","ja"]) ] 2곳 (숙소 권역: 역·터미널 주변 등, 상호 아님).
- META = daejeon.py 의 META 와 같은 키(center, fromSeoul, main, rail, stays, zones, tag, kostat_code). zones 는 PLACES 를 3~4 권역으로.
- 장소 이름은 흔한 낱말 하나(시장·해변·케이블카·전망대)만으로 짓지 말고 지역명이나 고유한 부분을 포함.
## 새 해외 지역 담당만: CITY_LINES·SPOTS
- miyakojima.py 의 CITY_LINES 형식(C·A·S 2개·Z·P 6~8개). SPOTS 는 P 의 모든 id.

## 끝나면
`python3 -c "import ast;ast.parse(open('파일').read())"` 통과 확인. 마지막 답변 3~8줄: 쓴 글/장소 수·제목, 못 쓴 것과 이유, 확인이 애매한 숫자.



## 2026-12-03 배정 (총괄)
모든 파일은 scripts/daily_1203/ 안(계산기만 scripts/calc_1203.py + src/tools). 기존 글 제목·URL과 겹치지 않게 확인(`grep -ho '<title>[^<]*' /home/claude/transtool/*<지역>*.html`). 검색수는 12-03 네이버 조회값.
| 파일 | 담당 | 내용 |
|---|---|---|
| jecheon.py | 새 국내 제천 (id jecheon, 접두어 jc_) | PLACES 6~8(의림지·청풍호반케이블카·청풍문화유산단지·옥순봉 출렁다리·배론성지·제천 중앙시장 등 공식 확인되는 곳)·STAYS 2·META·SPOTS + 글 2: travel-jecheon-attractions (kind trip, kw 제천가볼만한곳 42,480; 의림지 7,200·청풍호반케이블카 5,720), season-jecheon-food (kind season, kw 제천맛집 47,210; 제천 먹거리 단위). 기존 travel-jecheon.html 링크 |
| pocheon.py | 새 국내 포천 (id pocheon, 접두어 pc_) | PLACES 6~8(산정호수·포천아트밸리·허브아일랜드·국립수목원·비둘기낭폭포·한탄강 하늘다리·이동갈비 골목 등)·STAYS 2·META·SPOTS + 글 1: season-pocheon-food (kind season, kw 포천맛집 30,200; 포천이동갈비 18,270). 기존 travel-pocheon.html 링크 |
| beijing.py | 새 해외 베이징 (id beijing, 중국 cn, 접두어 bj_) | CITY_LINES(공항 PEK·PKX, 숙소 권역 S 2, Z, P 6~8: 자금성·천안문광장·천단·이화원·만리장성 팔달령(또는 무톈위)·스차하이 등)·SPOTS + 글 1: travel-beijing-attractions (kind trip, kw 베이징 15,090; 베이징여행 8,110; 예약제·휴관 월요일·여권 지참 등은 공식 확인분만). 기존 guide-china-visa-free-30-days.html 링크 |
| sapa.py | 새 해외 사파 (id sapa, 베트남 vn, 접두어 sa_ — sp_ 는 삿포로가 사용 중) | CITY_LINES(공항 HAN 노이바이, apMin 은 하노이에서 사파까지 이동 분, S 2, Z, P 6~8: 판시판(선월드 케이블카)·깟깟 마을·사파 성당(석조교회)·함롱산·타반 마을·실버 폭포·오꾸이호 고개 등)·SPOTS + GUIDE slug "sapa-from-hanoi" (kw 베트남사파 21,550·하노이사파 1,410; 하노이→사파 버스·야간열차(라오까이) 시간·요금·주의). 기존 guide-vietnam-evisa.html·travel-hanoi.html 링크 |
| dom.py | 기존 국내 (ARTICLES) | travel-cheongju-cheongnamdae (kind trip, region cheongju, kw 청남대 57,910; cj_cheongnamdae '청남대'·cj_munui '청주 문의문화재단지'; 기존 travel-cheongju-attractions.html 링크, 청남대 하나를 깊이: 입장료·휴관·차량 진입·동선), travel-ulsan-taehwagang (kind trip, region ulsan, kw 태화강국가정원 13,660; ul_taehwagang '태화강 국가정원'; 십리대숲·정원 시간·주차·계절), season-paju-food (kind season, region paju, kw 파주맛집 59,070; pj_heyri·pj_imjingak 등 K링크 이름 사용; 장단콩·임진강 장어·참게 등 파주시 공식 확인되는 먹거리만; 기존 travel-paju-attractions.html 링크) |
| ov.py | 기존 해외 (ARTICLES) | travel-dalat-attractions (kind trip, region dalat, kw 베트남달랏 11,500; dl_crazyhouse·dl_datanla·dl_truclam·dl_xuanhuong; 기존 travel-dalat.html 링크), travel-yokohama-attractions (kind trip, region yokohama, kw 요코하마 18,640; yk_cupnoodle·yk_aircabin·yk_akarenga·yk_chinatown; 기존 guide-yokohama-from-tokyo.html 링크), travel-kumamoto-food (kind trip, region kumamoto, kw 구마모토 41,430, 제목은 '구마모토 맛집'으로 시작; 바사시·구마모토 라멘·타이피엔 등 구마모토현/시 관광 공식 확인분; km_josaien·km_arcade; 기존 travel-kumamoto-attractions.html 링크) |
| kanazawa_guide.py | 기존 해외 가이드 | GUIDE slug "kanazawa-from-tokyo" (kw 가나자와 6,290; 도쿄→가나자와 호쿠리쿠 신칸센(시간·요금)·고마쓰공항에서 시내(공항버스 요금)·시내 주유버스 1일권. kz_station·kz_kenrokuen·kz_omicho 이름 3번 이상. 기존 travel-kanazawa.html·guide-visit-japan-web.html 링크) |
| ../calc_1203.py + src/tools 3 | 계산기 | damyang_ticket_family_calculator (kw 담양죽녹원 21,890; 담양 죽녹원 입장료 — 죽녹원·메타세쿼이아길·소쇄원 입장료 인원별 합계 + 교통·식비; dm_juknokwon '죽녹원'·dm_metasequoia '담양 메타세쿼이아길'·dm_soswaewon '소쇄원'), paju_gondola_ticket_calculator (kw 파주곤돌라 890; 파주 임진각 평화곤돌라 요금 인원별 + 제3땅굴(DMZ 평화관광) 요금·교통·식비; pj_gondola '파주 임진각 평화곤돌라'·pj_dmz '파주 DMZ 제3땅굴'; 요금 구조가 불확실하면 공식 곤돌라 사이트로 확인), php_manila_budget_calculator (kw 필리핀환율 118,700; 제목 '필리핀 환율 계산기'로 시작 — 1PHP 원화 + 마닐라 산티아고 요새 입장·교통·숙박·식비 합계; ml_fortsantiago '산티아고 요새'·ml_intramuros '인트라무로스'). 환율은 공식 고시값(기준일), 예시 값은 widget JS를 node로 돌려 손 계산과 일치 확인 |
