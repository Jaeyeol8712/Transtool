#!/bin/bash
# 2026-12-28 U29 고장 났을 때 화면만 바로 전으로 되돌린다. 글(html) 보강은 건드리지 않고, 기록을 덮어쓰지 않는다(강제 푸시 없음).
#   bash scripts/rollback.sh              최근에 화면을 바꾼 기록 10개 보기
#   bash scripts/rollback.sh prev         마지막으로 화면을 바꾸기 직전으로
#   bash scripts/rollback.sh <커밋>       그 커밋의 화면으로
# 되돌린 뒤 시험을 돌리고 커밋까지 한다. 올리는 것은 마지막에 나오는 명령으로 한다.
cd "$(dirname "$0")/.." || exit 1
S="klink scripts/klink assets/site.js assets/site.css assets/css assets/calc-plus.js assets/hub-tools.js assets/suggest.js assets/search.js"
L() { git log --format='%h %ad %s' --date=format:'%m-%d %H:%M' -n "$1" -- $S; }
[ -z "$1" ] && { echo '화면을 바꾼 기록 (위가 최근)'; L 10; exit 0; }
[ -n "$(git status --porcelain)" ] && { echo '✗ 저장하지 않은 고침이 있습니다. 먼저 커밋하거나 치워 주세요'; exit 1; }
git pull -q --rebase || exit 1
if [ "$1" = prev ]; then C="$(L 1 | cut -d' ' -f1)^"; else C="$1"; fi
C=$(git rev-parse --verify -q "$C^{commit}") || { echo '✗ 없는 커밋'; exit 1; }
for f in $S; do git rm -rq --cached "$f" 2>/dev/null; rm -rf "$f"; git checkout -q "$C" -- "$f" 2>/dev/null; done
git add -A $S 2>/dev/null; git add -A
git diff --cached --quiet && { echo '바뀐 것이 없습니다'; exit 0; }
echo "되돌림: $(git log -1 --format='%h %s' "$C")"; git diff --cached --stat | tail -1
bash scripts/check_all.sh fast || echo '! 이전 화면도 시험에서 걸린 것이 있습니다. 위 목록을 보고 정하세요'
git commit -qm "화면을 $(git rev-parse --short "$C") 때로 되돌림" && echo '올리기: git push origin HEAD:main'
