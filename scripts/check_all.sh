#!/bin/bash
# 2026-12-28 U24 올리기 전에 이것 하나만 돌린다: 묶기 → 검색 정보 → 화면 시험. '모두 통과'가 나올 때만 올린다.
#   bash scripts/check_all.sh          (묶기 포함)
#   bash scripts/check_all.sh fast     (묶기 빼고 시험만)
# 처음 한 번: npm i -g playwright && npx playwright install chromium
cd "$(dirname "$0")/.." || exit 1
if [ "$1" != fast ]; then
  K="python3 scripts/klink/tools/build.py scripts/klink klink/index.html klink/around.json"
  { $K && BH_KEEP=${BH_KEEP:-1} python3 scripts/build.py && $K; } > /tmp/build.log 2>&1 || { tail -5 /tmp/build.log; echo '✗ 묶기에서 멈춤'; exit 1; }
fi
python3 scripts/title_guard.py > /tmp/guard.log 2>&1 || { cat /tmp/guard.log; echo '✗ 제목·주소가 바뀜'; exit 1; }; tail -2 /tmp/guard.log
python3 scripts/story_gate.py | tail -1 || exit 1
python3 scripts/test/fee_check.py || { echo '✗ 같은 곳의 요금이 서로 다름'; exit 1; }
python3 scripts/test/hours_check.py || { echo '✗ 같은 곳의 여는 시간이 새로 달라짐. 확인한 까닭 있는 차이면 hours_check.py --ok'; exit 1; }
python3 scripts/rates.py --check || { echo '✗ 계산기 기준값이 scripts/rates.json 과 다름'; exit 1; }
node scripts/test/moim_check.mjs || { echo '✗ 모임·같이 고치기 서버: 권한·비공개·저장이 지켜지지 않음. 올리지 않는다'; exit 1; }
PORT=8790; python3 -m http.server $PORT > /dev/null 2>&1 & SRV=$!; trap 'kill $SRV 2>/dev/null' EXIT; sleep 1
export NODE_PATH="${NODE_PATH:-$(npm root -g)}"
BASE=http://localhost:$PORT node scripts/test/smoke.mjs || { echo '✗ 화면 시험에서 틀린 것이 있음. 올리지 않는다'; exit 1; }
BASE=http://localhost:$PORT node scripts/test/ask_check.mjs || { echo '✗ 떠몽이가 알아듣는 말 시험에서 틀림'; exit 1; }
echo '모두 통과'
