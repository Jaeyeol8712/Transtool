# K링크 장소 늘리기 (대표 지시 2026-12-12: 지역은 그대로, 지역마다 최소 10곳, 국내·해외)

## 원칙
- 새 지역·새 주소 없음. 장소 데이터만 늘린다(SEO 영향 없음). 기존 글 제목·주소·본문은 건드리지 않는다.
- 장소 출처: ① 그 지역 어라운드툴 여행 가이드에 나온 곳 → ② 공식 관광 안내(한국관광공사·지자체·각국 관광청)로 확인되는 이름난 장소. 가게(식당) 이름은 넣지 않는다 — 맛집은 시장·먹자골목·음식 거리 단위로.
- 설명은 '무엇인지'만 짧게(사실 확인된 것). 운영 시간·요금은 est=1(화면 '현지 확인', 비용 합계 제외).
- 좌표는 반드시 OSM 점검: 0.3km 넘게 차이 나고 OSM 이름이 맞으면 OSM 좌표로 바꾼다. 못 찾거나 엉뚱한 곳이면 다른 검색어로 다시, 그래도 없으면 그 장소는 뺀다.

## 순서 (Transtool 저장소)
1. 장소 수 확인: build/places.json 에서 10곳 미만 지역을 적은 순으로 고른다(하루 5지역).
2. scripts/klink/tools/places_more.py 의 KR(국내)·OV(해외) 에 줄 추가. 형식은 파일 머리말. 해외는 기존 구역(Z) id에 붙인다. 새 구역이 꼭 필요하면 NEW_ZONES.
3. scripts/klink/geo/queue.json 에 새 장소만 [{id,q,alt,lat,lng}] → 커밋·푸시 → gh api -X POST repos/Jaeyeol8712/Transtool/actions/workflows/klink-geo.yml/dispatches -f ref=main → 약 1~2분 뒤 klink-geo 브랜치 result.json 확인 → 좌표 고침.
4. python3 scripts/klink/tools/add_more.py (국내 places.json·해외 overseas_data.py 반영, 여러 번 돌려도 같음)
5. 해외를 넣었으면: npm i @geo-maps/earth-lands-250m (없으면) → python3 scripts/klink/tools/build_overseas.py <map.geo.json> --keep-world (약 12초, 구역 경계 갱신)
6. python3 scripts/build.py → python3 scripts/klink/tools/build.py scripts/klink klink/index.html klink/around.json → python3 scripts/title_guard.py
7. git diff 로 K링크 밖 글이 바뀌었는지 확인. season-tongyeong-gul.html 이 FAQ 스키마 1개 늘어나면 되돌린다(빌드와 직접 수정본 차이, 별도 수정 대기).
8. 커밋·푸시. 일지에 지역별 전후 장소 수.

## 진행
- 1차 2026-12-12: 전주 5→11, 여수 6→11, 순천 6→10, 강릉 7→10, 세부 3→10, 시즈오카 4→10, 클락 4→11, 사이판 4→10 (+44, f0e407fd).
- 2차 2026-12-12: 국내 25지역 +52곳(922c4040). OSM에서 못 찾은 12곳은 뺌. 장소 합계 739.
- 대표 지시(12-12 11:57~58): 지역별 '10곳 채우기'는 여기까지(해외 나머지 중단). 다음은 지역마다 맛집·쇼핑을 풍성하게(큰 도시 맛집 8+·쇼핑 5+, 나머지 맛집 4+·쇼핑 2+). 맛집은 가게가 아니라 시장·먹자골목·음식 거리 단위.
