# -*- coding: utf-8 -*-
"""맛집 → K링크 (2026-12-24 대표 지시: 맛집들도 K링크에 들어가게).
usage: python3 scripts/klink/tools/shops.py          shops_data.py → build/shops.json
       python3 scripts/klink/tools/shops.py check    맛집 글에는 있는데 K링크에 없는 가게 보기
places.json 과 따로 두는 까닭: 여행 글의 코스·경비·장소 수는 places.json 으로 만든다. 가게 이름(미진·안암·할매집처럼 짧은 말)이
엉뚱한 글에 붙거나 여행 글이 바뀌지 않게, 가게는 자기 맛집 글하고만 잇는다."""
import glob, html, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE))); OUT = os.path.join(os.path.dirname(HERE), "build", "shops.json")
sys.path.insert(0, HERE)
from shops_data import DISH, ROWS
FOOD_REGION = {"sokcho": "gangwon", "boseong": "jeonnam"}   # K링크 지역 → 맛집 지역(다를 때만)
BADGE = {"b26": ("2026 미쉐린 빕 구르망", "Michelin Bib Gourmand 2026", "2026米其林必比登推介", "2026ミシュラン・ビブグルマン"), "b": ("미쉐린 빕 구르망", "Michelin Bib Gourmand", "米其林必比登推介", "ミシュラン・ビブグルマン"),
         "s1": ("2026 미쉐린 1스타", "Michelin one star 2026", "2026米其林一星", "2026ミシュラン1つ星"), "old": ("백년가게", "Government-listed heritage shop", "百年老店", "百年店")}
MICH = "https://guide.michelin.com/kr/ko/seoul-capital-area/kr-seoul/restaurant/"
T = lambda s: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()
# 팁은 사실만: 순위·평점·후기 말, 쉬는 날·영업시간을 되풀이하는 말은 뺀다
TIP_NO = re.compile(r"★|다이닝코드|후기|단골|평이|평도|기록|휴무|영업시간|언급|피하|아쉬우면|무난|안전|방식입니다|순서를 권|조합|낫습니다|좋습니다$|할인|점심만 영업|엽니다|대기|붐|쉬는 시간|매장이 있|일정에 따라|깔끔|빠듯|웨이팅|여유롭|회전")


def entries():
    """맛집 글의 가게: (파일, 자리, 이름, 팁)"""
    for f in sorted(glob.glob(os.path.join(ROOT, "*.html"))):
        s = open(f, encoding="utf-8").read()
        if 'class="entry' not in s:
            continue
        for aid, a in re.findall(r'<article class="entry[^"]*"(?: id="([^"]*)")?[^>]*>(.*?)</article>', s, re.S):
            n, m = re.search(r"<h2[^>]*>(.*?)</h2>", a, re.S), re.search(r'<p class="meta">(.*?)</p>', a, re.S)
            if n and m:
                tips = re.search(r'<ul class="tips">(.*?)</ul>', a, re.S)
                yield os.path.basename(f), aid, T(n.group(1)), [T(x) for x in re.findall(r"<li[^>]*>(.*?)</li>", tips.group(1), re.S)] if tips else [], T(m.group(1))


def main():
    E, out, seen = {}, [], set()
    for f, aid, n, tips, meta in entries():
        E.setdefault(n, []).append((f, aid, tips))
    for line in ROWS.strip().split("\n"):
        c = [x.strip() for x in line.split("|")]
        i, ko, en, r, cat, ll, ad, dish, hours, o, closed, price, flag, src, names = c
        assert i not in seen, i
        seen.add(i); fl = flag.split(); D = DISH[dish]; B = next((BADGE[x] for x in fl if x in BADGE), None)
        lat, lng = [float(x) for x in ll.rstrip("~?").split(",")]
        o_ = o
        o = [float(x) for x in o.split(",")] if o else [11.0, 20.0]
        nm = [x for x in (names or ko).split(";")]
        miss = [x for x in nm if x not in E]
        if miss:
            print("글에서 이름을 못 찾음:", i, miss)
        tips = [t for x in nm for e in E.get(x, []) for t in e[2] if not TIP_NO.search(t)]
        cost, fee = (int(price.split(";")[0]), price.split(";")[1]) if price else (None, "")
        meal = None if cat == "cafe" else "lunch" if o[1] <= 16 and o[0] < 13 else "dinner" if o[0] >= 15 else "any"
        p = {"id": i, "c": cat, "r": r, "cost": cost, "rsv": bool({"rsv", "s1"} & set(fl)), "closed": [int(x) for x in closed.split(",")] if closed else [], "prem": "s1" in fl, "st": ad,
             "n": {"ko": ko, "en": en, "zh": en, "ja": en}, "d": {k: D[j] + (f" · {B[j]}" if B else "") for j, k in enumerate(("ko", "en", "zh", "ja"))},
             "lat": lat, "lng": lng, "o": o, "best": "any", "meal": meal, "h": 2.0 if "s1" in fl else 1.0, "shop": 1}
        if not hours or not o_:
            p["est"] = 1
        if {"pz", "s1"} & set(fl):
            p["pz"] = 1
        if ll.endswith("?"):
            p["na"] = 1   # 지도 자리를 모름: 핀 없음, 거리 없음
            if not ll.endswith("??"):
                p["lo"] = 1   # 주소도 모름: 동네까지만
        if ll.endswith("~") or ll.endswith("??"):
            p["ax"] = 1   # 같은 길 건물 번호로 잡은 근처 위치: 길찾기는 주소로
        S = []
        for x in src.split():
            S.append([f"미쉐린 가이드 — {ko}", MICH + x[2:]] if x.startswith("m:") else [f"K-TRIP TIPS(한국관광공사 자료) — {ko}", "https://www.ktriptips.com/kor/" + ("tourspot/" if x[0] == "t" else "food/") + x[1:]])
        p["_"] = {"names": nm, "food": FOOD_REGION.get(r, r), "hours": hours, "fee": fee, "tips": list(dict.fromkeys(tips))[:2], "src": S, "checked": "2026-11-03" if src.startswith("m:") else "2026-12-24"}
        out.append(p)
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    import collections
    print("K링크 맛집", len(out), dict(collections.Counter(p["r"] for p in out)), "· 영업시간 모름", sum("est" in p for p in out), "· 값 모름", sum(p["cost"] is None for p in out))


def check():
    have = {n for p in json.load(open(OUT, encoding="utf-8")) for n in p["_"]["names"]}
    L = {}
    for f, aid, n, tips, meta in entries():
        if n not in have:
            L.setdefault(n, (f, meta[:70]))
    for n, (f, m) in L.items():
        print(f"{n} | {f} | {m}")
    print(len(L), "곳이 맛집 글에만 있음(위치를 확인하면 shops_data.py 에 한 줄 추가)")


if __name__ == "__main__":
    check() if sys.argv[1:] == ["check"] else main()
