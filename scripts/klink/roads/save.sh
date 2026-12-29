#!/bin/bash
# 결과를 klink-data 가지에 더한다: save.sh <폴더> <결과 폴더> <설명>. 강제 덮어쓰기는 하지 않는다.
set -e
ls "$2" > /dev/null 2>&1 || exit 0
T=$(mktemp -d); U=$(git config --get remote.origin.url)
git config --global user.name "github-actions[bot]"; git config --global user.email "41898282+github-actions[bot]@users.noreply.github.com"
A=$(git config --get http.https://github.com/.extraheader || true); G() { git -c http.extraheader="$A" "$@"; }
if G ls-remote --exit-code --heads "$U" klink-data > /dev/null 2>&1; then G clone -q --depth 1 -b klink-data "$U" "$T/r"; else git init -q "$T/r"; git -C "$T/r" checkout -q -b klink-data; git -C "$T/r" remote add origin "$U"; fi
mkdir -p "$T/r/$1"; cp -r "$2"/. "$T/r/$1/"; cd "$T/r"; git add -A; git diff --cached --quiet && exit 0; git commit -qm "$3 [skip ci]"
for i in 1 2 3 4 5 6 7 8 9 10; do G push -q origin HEAD:klink-data && exit 0; sleep $((RANDOM % 12 + 3)); if G ls-remote --exit-code --heads origin klink-data > /dev/null 2>&1; then G fetch -q --depth 50 origin klink-data; git rebase -q FETCH_HEAD || { git rebase --abort || true; git reset -q --soft FETCH_HEAD; git commit -qm "$3 [skip ci]" || true; }; fi; done
exit 1
