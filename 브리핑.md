# 이 브랜치는 2026-12-23에 멈췄습니다

**운영 기록은 비공개 구글 시트 '어라운드툴 내부 기록'으로 옮겼습니다.** (대표 지시 2026-12-23 22:29)
https://docs.google.com/spreadsheets/d/1sVt-K3cWtslIg8ywOWfJelRmKAXGAegt9Rq-nZHakE4/edit

이 저장소는 누구나 볼 수 있습니다. **여기에 기록을 다시 올리지 마세요.** 일지·결정기록·할일·검토대장은 모두 시트에 적습니다.

## 잠시 남겨 둔 파일
결정기록.md, UX/K링크_개선기록.md, 콘텐츠/이야기_운영자추천.md, 설계/추천_잡지형_고도화.md, 디자인/K링크_사용성_시안_2026-12-19/README.md 는 매일 도는 예약 3개(K링크 점검·여행 이야기·추천 잡지형)가 아직 이 브랜치에서 읽고 적기 때문에 남겨 두었습니다. 예약 지시문을 시트로 바꾸면 지웁니다. 예약이 아닌 대화는 이 파일을 고치지 말고 시트를 씁니다.

## 기록을 읽고 적는 법
1. 도구 받기: `git clone --depth 1 -b ops-tools https://github.com/Jaeyeol8712/Transtool.git ops` (사이트 폴더 `transtool` 옆에)
2. 구글 시트 `get_values`(`_save_result_to_file: true`)로 필요한 탭을 받는다. 범위는 `'<탭>'!A1:C`.
   진행 전 검토에 쓰는 탭: 결정기록, 할일, 검토대장, 업무판, 일지, 기획·설계, 브리핑·절차
3. `python3 도구/sheet_sync.py pull <받은 파일들>` → 전과 같은 파일이 되살아난다. `도구/precheck.py` 도 그대로 쓴다.
4. 파일을 고친 뒤 `python3 도구/sheet_sync.py diff` → 나온 append 는 `append_values`, update 는 `update_values` 로 시트에 올린다.

rebase 하다가 이 파일들과 부딪히면: 내가 새로 쓴 줄만 시트 맨 아래에 더하고, 이 브랜치에는 올리지 않는다.
