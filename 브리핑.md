# 이 브랜치는 2026-12-23에 멈췄습니다

**운영 기록은 비공개 구글 시트 '어라운드툴 내부 기록'으로 옮겼습니다.** (대표 지시 2026-12-23 22:29)
https://docs.google.com/spreadsheets/d/1sVt-K3cWtslIg8ywOWfJelRmKAXGAegt9Rq-nZHakE4/edit

이 저장소는 누구나 볼 수 있습니다. **여기에 기록을 다시 올리지 마세요.** 일지·결정기록·할일·검토대장은 모두 시트에 적습니다.

## 남은 것
매일 도는 예약은 2026-12-24부터 모두 시트에서 읽고 적습니다. 이 브랜치에는 매일 유입 보고가 쓰는 도구(`도구/daily_board.py`)만 남아 있습니다.

## 기록을 읽고 적는 법
1. 도구 받기: `git clone --depth 1 -b ops-tools https://github.com/Jaeyeol8712/Transtool.git ops` (사이트 폴더 `transtool` 옆에)
2. 구글 시트 `get_values`(`_save_result_to_file: true`)로 필요한 탭을 받는다. 범위는 `'<탭>'!A1:C`.
   진행 전 검토에 쓰는 탭: 결정기록, 할일, 검토대장, 업무판, 일지, 기획·설계, 브리핑·절차
3. `python3 도구/sheet_sync.py pull <받은 파일들>` → 전과 같은 파일이 되살아난다. `도구/precheck.py` 도 그대로 쓴다.
4. 파일을 고친 뒤 `python3 도구/sheet_sync.py diff` → 나온 append 는 `append_values`, update 는 `update_values` 로 시트에 올린다.

rebase 하다가 이 파일들과 부딪히면: 내가 새로 쓴 줄만 시트 맨 아래에 더하고, 이 브랜치에는 올리지 않는다.
