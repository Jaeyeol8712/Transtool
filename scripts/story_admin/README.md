# 운영자 추천 이야기 (최근 인기 여행지)

- 파일 하나 = 글 하나. main 에 푸시하면 '운영자 추천 이야기 올리기' 워크플로가 '어라운드툴 운영자' 이름으로 /story/ 에 올린다(같은 slug → 같은 글을 고침).
- 필드: slug · rank(네이버 검색수 순위) · keywords · title(60자) · region(K링크 지역 id 또는 null) · photos(최대 5, 위키미디어 공용 사진) · body(첫 줄 '※ 최근 인기 여행지 · … 직접 다녀온 후기가 아니에요')
- **klink**: K링크 AI(/ai/course·/ai/ask)가 나중에 근거로 쓸 구조화 정보. region·nights·days(날짜별 K링크 장소 id) 또는 picks([지역, 장소 id]), tags. 장소 id 는 scripts/klink/build/places.json 의 id.
- 사실은 어라운드툴 가이드에서 공식 출처로 확인한 내용만, 본문 끝에 출처·확인일·사진 저작자.
- /story/ 는 noindex. 검색 반영은 대표가 정한다.
