# 어라운드툴 운영 도구

이 브랜치에는 도구만 있습니다. 운영 기록은 비공개 구글 시트 '어라운드툴 내부 기록'(`1sVt-K3cWtslIg8ywOWfJelRmKAXGAegt9Rq-nZHakE4`)에 있고, 권한이 있는 계정만 열 수 있습니다.

1. 이 브랜치를 사이트 폴더(`transtool`) 옆에 받습니다.
   `git clone --depth 1 -b ops-tools https://github.com/Jaeyeol8712/Transtool.git ops`
2. 필요한 기록 탭을 구글 시트 `get_values`(범위 `'<탭>'!A1:C`, `_save_result_to_file: true`)로 받아 되살립니다.
   `python3 도구/sheet_sync.py pull <받은 파일들>` (탭 이름: `python3 도구/sheet_sync.py tabs`)
3. 파일을 고친 뒤 `python3 도구/sheet_sync.py diff` 가 낸 줄을 시트에 올립니다. append 는 `append_values`, update 는 `update_values`.
4. 올린 탭을 다시 받아 `pull` 합니다. 올라가지 않은 줄이 있으면 덮어쓰지 않고 멈춘 뒤 그 줄을 보여 줍니다.

되살린 기록은 `.gitignore` 로 막아 두었습니다. `git add -f` 로 올리지 않습니다.
