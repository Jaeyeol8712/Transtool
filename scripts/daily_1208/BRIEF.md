# 매일 콘텐츠 작성 브리프 (2026-12-08)

aroundtool.com(어라운드툴) 여행·맛집·가이드 글과 K링크(aroundtool.com/klink, 여행 지도) 명소 안내를 쓴다. 저장소: /home/claude/transtool
**지정한 파일 하나만 만든다** (다른 파일·git 건드리지 않음, 빌드 돌리지 않음). 파일 맨 위 docstring에 확인일 2026-12-08, 못 쓴 것·확인 못 한 숫자 메모.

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
             tip=..., faq=[(질문, 답)]*5, sources=[("이름 (확인 2026.12.08)", url), ...]) ]
SPOTS = { 장소id: dict(one=, see=[3개], facts=dict(hours,fee,stay,when,access), tips=[2~3개], src=[(이름,url)], checked="2026-12-08", photo=None) }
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
- WebSearch로 찾고 필요하면 WebFetch(또는 web-fetch 에이전트)로 열어 숫자 확인. 근거 자료 이름 끝에 "(확인 2026.12.08)".
- 바뀔 수 있는 수치는 '약'·'(2026년 기준)'. 확인 못 한 시간·요금은 '방문 전 확인'. **지어내지 않는다.**
- 가게 이름은 공식 출처(지자체 지정·공식 사이트·관광공사 페이지)가 있을 때만. 후기처럼 쓰지 않음("먹어 보니" 금지). 예약 대행·흥정 문구 금지.
- 해외 요금은 현지 통화 그대로(엔·위안·동·홍콩달러), 환산하지 않음(계산기 예시는 예외).
- 근거가 모자라 글을 못 쓰면 쓰지 말고 보고. 글마다 '기준일·공식 출처 링크·직접 확인한 값' 중 하나 이상 반드시(S1 규칙).

## SPOTS (명소 안내, K링크 장소 화면)
- one 두 문장 이내, see 정확히 3개, facts 5개(hours·fee·stay·when·access), tips 2~3개(구체적인 한 문장: 휴무·붐비는 시간 피하기·표 사는 법·동선·현금/카드 등. 빈말 금지), src 1~3개 공식, checked="2026-12-08", photo=None.

## 새 국내 지역 담당만: PLACES·STAYS·META
- PLACES = { id: dict(ko=("이름","한 줄 설명 20자 안팎"), en=("Name","one-line"), zh=("名称","说明"), ja=("名前","説明"), lat=, lng=, o=[여는 시각, 닫는 시각](24시간제 소수, 상시 [0,24]), cost=성인 요금(원, 무료 0), closed=[쉬는 요일 0=일~6=토], best="am"|"day"|"eve"|"night"|"any", meal=None|"any", h=머무는 시간, cat="palace"|"nature"|"food"|"shop"|"night"|"fun"|"cafe", st="도로명 주소") }
- 좌표는 공식 주소/시설 기준 소수 4자리. id는 지정 접두어.
- STAYS = [ (id, lat, lng, ["ko 권역 이름","zh","en","ja"], ["ko 한 줄 설명","zh","en","ja"]) ] 2곳 (숙소 권역: 역·터미널 주변 등, 상호 아님).
- META = daily_1203/jecheon.py 의 META 와 같은 키(center, fromSeoul, main, rail, stays, zones, tag, kostat_code). zones 는 PLACES 를 3~4 권역으로.
- 장소 이름은 흔한 낱말 하나(시장·해변·케이블카·전망대)만으로 짓지 말고 지역명이나 고유한 부분을 포함.
## 새 해외 지역 담당만: CITY_LINES·SPOTS
- 최신 예시는 scripts/daily_1206/miyazaki.py. daily_1203/beijing.py 의 CITY_LINES 형식(C·A·S 2개·Z·P 6~8개). SPOTS 는 P 의 모든 id.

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

## 배정 — 확인일은 모두 2026-12-08
| 담당 | 파일 | 내용 |
|---|---|---|
| 시모노세키 | scripts/daily_1208/shimonoseki.py | 새 해외 지역 시모노세키(region id "shimonoseki", 일본 cc jp, 장소 접두어 smn_). CITY_LINES(문자열: C·A·S 2개·Z·P 6~8개, 형식은 overseas_data.py 맨 위·daily_1206/miyazaki.py) + SPOTS(P 전부, 꿀팁 2~3개) + GUIDE 1개(dict 형식은 scripts/daily_1206/china_guide.py 의 GUIDE 를 그대로. slug "busan-shimonoseki-ferry"(파일은 guide-busan-shimonoseki-ferry.html), places 키가 있으면 같은 방식). 장소 후보(공식 근거 없는 곳은 빼고 보고, K링크 이름은 이대로): smn_karato=시모노세키 가라토시장, smn_akama=아카마 신궁, smn_kaikyokan=시모노세키 수족관 가이쿄칸, smn_yumetower=가이쿄 유메타워, smn_tunnel=간몬 해저터널 인도, smn_chofu=조후 성하마을, smn_hinoyama=히노야마 공원(공사·폐쇄 여부 확인), smn_ganryu=간류지마. 공항은 기타큐슈(KKJ)·후쿠오카(FUK) 중 공식 접근 시간이 확인되는 것. 가이드 kw ("시모노세키배편", 23890) — 제목은 '시모노세키 배편'으로 시작. 부산–시모노세키 여객선(부관훼리 pukwan.co.kr, 일본 간푸페리 kampuferry.co.jp): 출발·도착 시각, 소요 시간, 객실 등급별 요금(성인·소아, 왕복 할인), 유류할증료·터미널 이용료·일본 출국세 등 추가 비용, 부산항 국제여객터미널 가는 법·수속 마감, 도착 후 시모노세키 국제터미널→시모노세키역→가라토시장, 후쿠오카(고쿠라·하카타) 이동, 휴항·정기 점검, 겨울 결항 주의. 요금·시간은 반드시 선사 공식에서 확인(못 열면 못 쓴 것으로 보고하고, 핵심 시간·요금을 공식으로 하나도 확인 못 하면 글 주제를 '시모노세키 여행'(25430) 또는 '가라토시장'(3750)으로 바꾸고 그 이유를 보고). '부산 후쿠오카 배편'(뉴카멜리아 등)은 다른 항로이니 비교 한 줄만. |
| 다카야마 | scripts/daily_1208/takayama.py | 기존 지역 takayama. ARTICLES 1만. kind "trip", slug travel-takayama-old-town, kw ("다카야마여행", 2650) 제목은 '다카야마 여행'으로 시작. K링크 장소: tky_sanmachi=산마치 옛 거리, tky_jinya=다카야마 진야, tky_morningmarket=미야가와 아침시장, tky_hidanosato=히다 민속촌. 다카야마 시내 하루: 아침시장 시간(계절별)·진야 요금·시간·휴관(연말연시)·히다 민속촌 요금·겨울 라이트업·사루보보 버스 요금, 나고야·도야마에서 JR·고속버스 시간·요금, 겨울 눈·신발. 기존 travel-takayama-shirakawago.html(시라카와고 중심, '다카야마 반나절' 카드 있음)은 링크하고 문단 겹치지 않게, 시라카와고는 한두 문장만. 공식: hida.jp(다카야마시 관광), 기후현 관광, 진야·히다노사토 공식, JR도카이, 노히버스. |
| 아산 | scripts/daily_1208/asan_food.py | 기존 지역 asan. ARTICLES 1만. kind "season", slug season-asan-food, kw ("아산맛집", 35880), 제목은 '아산 맛집'으로 시작. 아산시·충남·관광공사 공식 자료에 근거가 있는 음식·가게만(아산시 지정 맛집·대표음식·모범음식점·백년가게(소상공인시장진흥공단) 등). 지역별(온양온천시장·온양온천역 주변, 외암민속마을, 현충사, 신정호, 공세리) 묶음 표: 가게 이름·주소·대표 메뉴·근거와 기준일, 전철역에서 가는 법. K링크 장소: as_market=온양온천시장, as_oeam=외암민속마을, as_hyeonchungsa=아산 현충사, as_sinjeong=아산 신정호. 기존 travel-asan.html·travel-asan-onyang-oncheon.html 은 링크하고 온천 설명은 겹치지 않게. 공식 근거가 있는 가게가 4곳 미만이면 이 글을 쓰지 말고 대신 같은 파일에 하코다테 맛집 글(region hakodate, kind "trip", slug travel-hakodate-food, kw ("하코다테맛집",1600), 장소 hd_asaichi=하코다테 아침시장, hd_brick=가네모리 붉은벽돌창고, hd_goryokaku=고료카쿠 공원·타워)을 쓰고 이유를 보고. |

모든 담당: git 명령·빌드 금지(총괄이 한다). scripts/daily_1208/__init__.py 도 만들지 않는다(총괄). 끝나면 글자 수를 세어 보고하고, 사진으로 필요한 대상(위키미디어 공용 검색어, 영어·일본어/한국어) 4~6개를 함께 알려 준다.
