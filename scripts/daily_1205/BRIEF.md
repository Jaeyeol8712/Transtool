# 매일 콘텐츠 작성 브리프 (2026-12-05, 형식은 daily_1204)

aroundtool.com(어라운드툴) 여행·맛집·가이드 글과 K링크(aroundtool.com/klink, 여행 지도) 명소 안내를 쓴다. 저장소: /home/claude/transtool
**지정한 파일 하나만 만든다** (다른 파일·git 건드리지 않음, 빌드 돌리지 않음). 파일 맨 위 docstring에 확인일 2026-12-05, 못 쓴 것·확인 못 한 숫자 메모.

## 형식 예시 (12-02 완성본, 그대로 따라 한다)
- 새 국내 지역(ARTICLES·SPOTS·PLACES·STAYS·META): scripts/daily_1203/jecheon.py, pocheon.py
- 새 해외 지역(CITY_LINES·SPOTS·ARTICLES): scripts/daily_1203/beijing.py, sapa.py (형식 설명: scripts/klink/tools/overseas_data.py 맨 위)
- 기존 지역 글(ARTICLES만): scripts/daily_1203/dom.py, ov.py
- 가이드(GUIDE dict): scripts/daily_1203/kanazawa_guide.py
- 계산기: scripts/calc_1203.py + src/tools/php_manila_budget_calculator.html
- 페이지 생성 방식 참고: scripts/daily_1203/__init__.py

```python
ARTICLES = [ dict(kind="trip"|"season", slug=..., region=..., places=[K링크 장소 id, ...], kw=("키워드", 검색수), name=짧은 이름,
             title=..., desc=..., intro=..., first="먼저 알아둘 것: ...", cards=[(h2, html), ...3~5개], table=([머리], [[...],...]),
             tip=..., faq=[(질문, 답)]*5, sources=[("이름 (확인 2026.12.05)", url), ...]) ]
SPOTS = { 장소id: dict(one=, see=[3개], facts=dict(hours,fee,stay,when,access), tips=[2~3개], src=[(이름,url)], checked="2026-12-05", photo=None) }
PLACES = {}   # 새 국내 지역 담당만
STAYS = []    # 새 국내 지역 담당만
```

## 글 구성 (대표 확정 시안, 바꾸지 않음)
제목+한 줄 소개(intro) → 먼저 알아둘 것(first, 결론 2~3문장) → 카드 3~5개(h2 짧게, 조건은 괄호) → 정리 표 1개(첫 열 짧은 이름, 칸 한두 줄) → 노란 실전 팁(tip 1~2문장) → 자주 묻는 질문 5개 → 근거 자료. 해요체, 짧은 문장. 이모지·색 표현 금지. '비슷한 글' 목록 넣지 않음.
- title: 지정 키워드를 맨 앞에. 띄어쓰기는 자연스럽게("대전맛집" → "대전 맛집"). 사이트 기존 글 제목과 겹치지 않게(`grep -o '<title>[^<]*' /home/claude/transtool/*<지역>*.html` 로 확인).
- desc: 120자 안팎 '~정리했습니다.', 기존 글 설명과 다르게. intro: 한 문장, 핵심어 <b>굵게</b>.
- 카드 HTML은 <p>·<ul><li>·<ol><li>·<b>·<a href="/...">만. 사이트 내부 링크는 실제 있는 파일만(ls로 확인). 같은 지역 기존 글(travel-<지역>.html 등)에 1~2번 링크.
- 해외 지역 글도 kind="trip" (맛집 글이라도 slug travel-<지역>-food), 국내 먹거리 글만 kind="season"(slug season-<영문>).

## K링크 연결 (중요)
- places 에 이 글이 다루는 K링크 장소 id. **그 장소의 K링크 이름(아래 배정표에 적음)을 본문에 정확히 그대로 3번 이상**(제목에 들어가면 더 좋음).

## 사실 확인
- WebFetch·WebSearch로 열리지 않는 페이지를 curl·wget·파이썬 등 다른 방법으로 받지 않는다. 못 연 것은 그대로 두고 보고한다.
- 공식 출처만: 지자체·한국관광공사(visitkorea.or.kr, korean.visitkorea.or.kr, ktriptips.com)·시설 공식 사이트·국가유산청·국립공원공단·코레일·현지 관광청(JNTO·홍콩관광청 discoverhongkong.com·베트남 관광청)·시설 공식·공항 공식. 블로그·여행사 후기 금지(언론은 공식 발표 인용일 때 보조).
- WebSearch로 찾고 필요하면 WebFetch(또는 web-fetch 에이전트)로 열어 숫자 확인. 근거 자료 이름 끝에 "(확인 2026.12.05)".
- 바뀔 수 있는 수치는 '약'·'(2026년 기준)'. 확인 못 한 시간·요금은 '방문 전 확인'. **지어내지 않는다.**
- 가게 이름은 공식 출처(지자체 지정·공식 사이트·관광공사 페이지)가 있을 때만. 후기처럼 쓰지 않음("먹어 보니" 금지). 예약 대행·흥정 문구 금지.
- 해외 요금은 현지 통화 그대로(엔·위안·동·홍콩달러), 환산하지 않음(계산기 예시는 예외).
- 근거가 모자라 글을 못 쓰면 쓰지 말고 보고. 글마다 '기준일·공식 출처 링크·직접 확인한 값' 중 하나 이상 반드시(S1 규칙).

## SPOTS (명소 안내, K링크 장소 화면)
- one 두 문장 이내, see 정확히 3개, facts 5개(hours·fee·stay·when·access), tips 2~3개(구체적인 한 문장: 휴무·붐비는 시간 피하기·표 사는 법·동선·현금/카드 등. 빈말 금지), src 1~3개 공식, checked="2026-12-05", photo=None.

## 새 국내 지역 담당만: PLACES·STAYS·META
- PLACES = { id: dict(ko=("이름","한 줄 설명 20자 안팎"), en=("Name","one-line"), zh=("名称","说明"), ja=("名前","説明"), lat=, lng=, o=[여는 시각, 닫는 시각](24시간제 소수, 상시 [0,24]), cost=성인 요금(원, 무료 0), closed=[쉬는 요일 0=일~6=토], best="am"|"day"|"eve"|"night"|"any", meal=None|"any", h=머무는 시간, cat="palace"|"nature"|"food"|"shop"|"night"|"fun"|"cafe", st="도로명 주소") }
- 좌표는 공식 주소/시설 기준 소수 4자리. id는 지정 접두어.
- STAYS = [ (id, lat, lng, ["ko 권역 이름","zh","en","ja"], ["ko 한 줄 설명","zh","en","ja"]) ] 2곳 (숙소 권역: 역·터미널 주변 등, 상호 아님).
- META = daily_1203/jecheon.py 의 META 와 같은 키(center, fromSeoul, main, rail, stays, zones, tag, kostat_code). zones 는 PLACES 를 3~4 권역으로.
- 장소 이름은 흔한 낱말 하나(시장·해변·케이블카·전망대)만으로 짓지 말고 지역명이나 고유한 부분을 포함.
## 새 해외 지역 담당만: CITY_LINES·SPOTS
- daily_1203/beijing.py 의 CITY_LINES 형식(C·A·S 2개·Z·P 6~8개). SPOTS 는 P 의 모든 id.

## 끝나면
`python3 -c "import ast;ast.parse(open('파일').read())"` 통과 확인. 마지막 답변 3~8줄: 쓴 글/장소 수·제목, 못 쓴 것과 이유, 확인이 애매한 숫자.



## 12-04 추가 품질 기준 (대표 12-03: 양보다 질, 하루 글 5개)
- 글마다 공식 출처 3개 이상, 정리 표 1개 이상, 그 지역만의 구체 정보(이동 시간·요금·운영 시간·기준일)를 넣는다. 다른 지역 글에 이름만 바꿔 넣을 수 있는 일반론 문단 금지.
- 근거가 부족하면 억지로 채우지 말고 보고한다.
- 사진은 총괄이 따로 붙인다(넣지 않는다).
- 배정표 밖 파일·git·빌드는 건드리지 않는다.

## 2026-12-05 품질 기준 (이전 안내와 다르면 이것이 우선)
- 글 1개의 본문(intro·first·cards·table·tip·faq의 보이는 글자, 근거 목록 제외)은 **4,000자 이상** (HTML 태그 빼고 공백 포함). 카드 5개를 권장. 채우기용 문장·같은 말 반복 금지. 다른 지역 글에 이름만 바꿔 넣을 수 있는 일반론 문단 금지.
- 공식 출처 3개 이상, 정리 표 1개 이상, 그 지역만의 구체 정보(이동 시간·요금·운영 시간·기준일).
- 확인 못 한 내용으로 분량을 늘리지 않는다. 공식 확인분만으로 4,000자가 안 되면 있는 만큼만 쓰고 이유를 보고한다.
- 사진은 총괄이 붙인다. 자기 글에 맞는 사진이 무엇인지만 보고한다.
- 사이트에 이미 있는 글과 같은 주제·같은 문단 금지. 제목·설명은 기존 글과 다르게.
- 지정한 파일 외에는 만들거나 고치지 않는다. git·빌드 금지. WebFetch로 안 열리는 주소를 curl 등으로 받지 않는다.

## 배정 — 파일은 scripts/daily_1205/ 안
| 파일 | 내용 |
|---|---|
| asan.py | 새 국내 지역 아산 (region id asan, 장소 접두어 as_, kostat_code 34040). PLACES 7~8곳: as_oncheon(온양온천 일대 — 이름은 '온양온천 족욕장'처럼 공식 확인되는 구체 시설명), as_hyeonchungsa(아산 현충사), as_oeam(외암민속마을), as_gongseri(공세리성당), as_sinjeong(신정호), as_ginkgo(아산 은행나무길), as_museum(온양민속박물관), +지중해마을 as_jijunghae 또는 온양온천시장 as_market 중 공식 확인되는 곳. STAYS 2, META, SPOTS(모든 장소) + ARTICLES 1: kind "trip", slug travel-asan-onyang-oncheon, region asan, kw ("온양온천", 53060), 제목은 '온양온천'으로 시작. 온양온천 중심: 수도권 전철 1호선·장항선으로 가는 시간, 온양온천역 주변 대중탕·온천 시설(공식 출처가 있는 곳만 이름), 족욕장 위치·운영(겨울 중단 여부 꼭 확인), 온천 수질·역사, 온천 뒤 반나절 동선(전통시장·현충사·외암마을 요금·시간·휴무), 겨울 주의. 기존 travel-asan.html(아산 여행 코스)과 겹치지 않게 쓰고 링크 |
| udon.py | 기존 지역 다카마쓰 (region takamatsu). ARTICLES 1: kind "trip", slug travel-takamatsu-udon, kw ("다카마쓰우동", 2340), 제목은 '다카마쓰 우동'으로 시작. 사누키 우동: 정의·특징(가가와현 공식·일본 농림수산성 향토요리), 주문법(가케·붓카케·가마아게·가마타마 차이), 셀프 식당 순서, 일반 점·셀프·제면소 방식, 우동 택시·우동 버스 등 공식 확인되는 것(요금·시간), 다카마쓰역·상점가·리쓰린 공원 동선, 공항에서 시내 가는 시간·요금, 겨울·연말연시 주의. 가게 이름·가격은 가가와현 관광 공식(my-kagawa.jp)·JNTO·시설 공식에 있는 것만. K링크의 다카마쓰 장소(scripts/klink/tools/overseas_data.py 의 takamatsu, tm_ 접두어)를 places 에 넣고 이름을 3번 이상. 기존 travel-takamatsu.html·travel-takamatsu-ritsurin.html 링크, 내용 겹치지 않게. SPOTS 등 다른 변수 필요 없음 |
| ../calc_1205.py + ../../src/tools/macau_pataca_budget_calculator.html | 계산기 slug macau_pataca_budget_calculator, 제목 '마카오 환율 계산기'로 시작 (kw 마카오환율 26,200). 파타카(MOP) → 원 환산 + 마카오 여행 경비(인원·박수·마카오타워·성 바울 성당 유적/박물관·페리(홍콩↔마카오) 등 유료 항목·숙박·식비·교통·카드 수수료). 형식은 scripts/calc_1204.py 와 src/tools/cny_beijing_budget_calculator.html 을 그대로 따른다(add(...) 인자 같음, D="2026-12-05"). 요금은 마카오 관광청(macaotourism.gov.mo)·마카오타워·터보젯/코타이워터젯·마카오 버스·마카오 금융관리국(AMCM, 파타카-홍콩달러 고정 연동) 등 공식에서 확인, 환율은 오늘 기준 은행/공식 고시값과 기준일(원문을 못 열면 출처를 분명히). 홍콩달러 사용 관행·공항에서 시내 무료 셔틀 등 마카오만의 구체 정보. K링크 마카오 장소(overseas_data.py 의 macau, mc_ 접두어) 링크를 /klink/#id 형식으로 3곳 이상, 기존 travel-macau.html·travel-macau-egg-tart.html·exchange_rate_calculator.html 링크. 본문(body)에 표 2~3개와 설명을 충실히(보이는 글자 answer+body+faq 4,000자 이상). body 안에 사진 자리 표시 <!--PHOTO1--> <!--PHOTO2--> <!--PHOTO3--> <!--PHOTO4--> 를 h2 사이사이에 하나씩 넣는다(총괄이 사진으로 바꿈). FAQ 5개, 근거 자료 3개 이상. 예시 값(value 속성)은 위젯 JS를 node로 돌려 손 계산과 일치 확인하고, 마지막 답변에 예시 결과 문자열을 적는다. calc_content.py 의 import 는 총괄이 추가 |
