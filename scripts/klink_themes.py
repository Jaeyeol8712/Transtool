# -*- coding: utf-8 -*-
"""2026-12-19 대표: K링크 '테마' 탭 · 이야기→K링크 가져오기 · 떠몽이 AI 참고 코스용 데이터.
scripts/story_admin/*.json (이야기 '최근 인기 여행지') → klink/themes.json"""
import glob, hashlib, json, os, re, string
from story_gate import held
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AL = string.ascii_letters + string.digits


def sid(slug):
    n = int(hashlib.sha256(("story-admin:" + slug).encode()).hexdigest(), 16)
    return "".join(AL[(n >> (6 * i)) % len(AL)] for i in range(8))


def main():
    out, hold = [], held()   # 보류 글은 테마에도 넣지 않는다
    for fn in sorted(glob.glob(os.path.join(ROOT, "scripts/story_admin/*.json"))):
        d = json.load(open(fn, encoding="utf-8"))
        if d.get("skip") or d.get("status", "public") != "public" or d["slug"] in hold:
            continue
        k = d.get("klink") or {}
        out.append({"id": sid(d["slug"]), "slug": d["slug"], "rank": d.get("rank", 99), "title": d["title"].split(" — ")[0],
                    "sub": d["title"].split(" — ")[1] if " — " in d["title"] else "", "region": d.get("region"),
                    "photo": ((d.get("photos") or [None])[0] or "").replace("https://www.aroundtool.com", "") or None, "nights": k.get("nights"), "days": k.get("days"), "picks": k.get("picks"),
                    "tags": k.get("tags", [])})
    out.sort(key=lambda x: (x["rank"], x["slug"]))
    # 순환 구조(2026-12-19 대표): 이야기 코스에 나오지만 K링크에 아직 없는 장소 → 할 일 목록
    try:
        known = {p["id"] for f in ("places.json", "shops.json") for p in json.load(open(os.path.join(ROOT, "scripts/klink/build", f), encoding="utf-8"))}
    except Exception:
        known = set()
    todo = []
    for fn in sorted(glob.glob(os.path.join(ROOT, "scripts/story_admin/*.json"))):
        d = json.load(open(fn, encoding="utf-8")); k = d.get("klink") or {}
        for nm, rg in k.get("missing", []):
            todo.append({"story": d["slug"], "name": nm, "region": rg})
        bad = [i for day in (k.get("days") or []) for i in day if known and i not in known]
        for i in bad:
            todo.append({"story": d["slug"], "name": i, "region": d.get("region"), "note": "klink.days 의 id 가 K링크에 없음"})
    json.dump({"note": "이야기 코스에 나오지만 K링크에 없는 장소. scripts/story_admin/README.md '순환 구조' 순서로 K링크에 넣고, 그 글의 klink.days 에 넣은 뒤 missing 에서 뺀다.", "items": todo},
              open(os.path.join(ROOT, "scripts/klink/build/theme_missing.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("K링크에 없는 장소", len(todo))
    p = os.path.join(ROOT, "klink/themes.json")
    s = json.dumps({"v": 1, "items": out}, ensure_ascii=False, separators=(",", ":"))
    old = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
    if s != old:
        open(p, "w", encoding="utf-8").write(s)
    print("klink/themes.json", len(out))


if __name__ == "__main__":
    main()
