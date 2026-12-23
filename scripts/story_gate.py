# -*- coding: utf-8 -*-
"""이야기 발행 검사 (2026-12-23 대표: "여행 이야기 발행 전에 K링크 해당 코스 없으면 넣고 글이 발행되는 구조로").
공개 글은 코스의 모든 장소가 K링크(places.json)에 있어야 올라간다. 하나라도 없으면 그 글만 보류한다.
직접 실행: python3 scripts/story_gate.py  → 보류 글이 있으면 이유를 찍고 종료 코드 1"""
import glob, json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def places():
    return {p["id"]: p for f in ("places.json", "shops.json") for p in json.load(open(os.path.join(ROOT, "scripts/klink/build", f), encoding="utf-8"))}


def problems(d, P):
    k = d.get("klink") or {}
    days, picks, out = k.get("days") or [], k.get("picks") or [], []
    for m in k.get("missing") or []:
        out.append(f"K링크에 없는 장소: {m[0]}")
    if not days and not picks:
        out.append("K링크 코스(klink.days)가 비어 있음")
    if any(not x for x in days):
        out.append("장소가 없는 날이 있음")
    for i in [i for x in days for i in x]:
        if i not in P:
            out.append(f"K링크에 없는 장소 id: {i}")
        elif P[i]["r"] != k.get("region"):
            out.append(f"지역이 다른 장소: {i}")
    for rg, i in picks:
        if i not in P or P[i]["r"] != rg:
            out.append(f"K링크에 없는 장소 id: {i}")
    if days and k.get("nights") is not None and len(days) != k["nights"] + 1:
        out.append(f"{k['nights']}박인데 코스는 {len(days)}일")
    return out


def held():
    P, out = places(), {}
    for fn in sorted(glob.glob(os.path.join(ROOT, "scripts/story_admin/*.json"))):
        d = json.load(open(fn, encoding="utf-8"))
        if d.get("skip") or d.get("status", "public") != "public":
            continue
        b = problems(d, P)
        if b:
            out[d["slug"]] = b
    return out


if __name__ == "__main__":
    H = held()
    for s, b in H.items():
        print(f"보류 {s}: " + " / ".join(b))
    print("발행 검사:", f"보류 {len(H)}편" if H else "모두 통과")
    sys.exit(1 if H else 0)
