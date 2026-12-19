# -*- coding: utf-8 -*-
"""2026-12-19 대표: K링크 '테마' 탭 · 이야기→K링크 가져오기 · 떠몽이 AI 참고 코스용 데이터.
scripts/story_admin/*.json (이야기 '최근 인기 여행지') → klink/themes.json"""
import glob, hashlib, json, os, re, string
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AL = string.ascii_letters + string.digits


def sid(slug):
    n = int(hashlib.sha256(("story-admin:" + slug).encode()).hexdigest(), 16)
    return "".join(AL[(n >> (6 * i)) % len(AL)] for i in range(8))


def main():
    out = []
    for fn in sorted(glob.glob(os.path.join(ROOT, "scripts/story_admin/*.json"))):
        d = json.load(open(fn, encoding="utf-8"))
        if d.get("skip") or d.get("status", "public") != "public":
            continue
        k = d.get("klink") or {}
        out.append({"id": sid(d["slug"]), "slug": d["slug"], "rank": d.get("rank", 99), "title": d["title"].split(" — ")[0],
                    "sub": d["title"].split(" — ")[1] if " — " in d["title"] else "", "region": d.get("region"),
                    "photo": ((d.get("photos") or [None])[0] or "").replace("https://www.aroundtool.com", "") or None, "nights": k.get("nights"), "days": k.get("days"), "picks": k.get("picks"),
                    "tags": k.get("tags", [])})
    out.sort(key=lambda x: (x["rank"], x["slug"]))
    p = os.path.join(ROOT, "klink/themes.json")
    s = json.dumps({"v": 1, "items": out}, ensure_ascii=False, separators=(",", ":"))
    old = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
    if s != old:
        open(p, "w", encoding="utf-8").write(s)
    print("klink/themes.json", len(out))


if __name__ == "__main__":
    main()
