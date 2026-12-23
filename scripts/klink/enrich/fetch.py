# -*- coding: utf-8 -*-
"""K링크 장소 자료 모으기 (GitHub Actions 에서 실행, 2026-12-23 대표 컨펌 K8·K9)

queue.json 의 장소마다 위키백과(ko·en·ja) 소개, 위키데이터(공식 누리집·연도·높이), OpenStreetMap(여는 시간·요금·누리집),
위키미디어 공용 대표 사진의 저작자·라이선스를 받아 out/result.json 에 적는다. 안내 글은 이 자료를 보고 사람이 다시 쓴다(베끼지 않는다).
사진은 고르기 쉽게 번호 붙은 모음 이미지(out/sheet-*.jpg)로도 만든다.
"""
import difflib, html, io, json, os, re, sys, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

UA = "aroundtool.com place notes (https://www.aroundtool.com/contact.html)"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "..", "..", "_enrich")
os.makedirs(OUT, exist_ok=True)


def get(url, data=None, timeout=60, tries=4):
    for k in range(tries):
        try:
            r = urllib.request.Request(url, data=data, headers={"User-Agent": UA})
            with urllib.request.urlopen(r, timeout=timeout) as f:
                return f.read()
        except Exception as e:
            code = getattr(e, "code", 0)
            if code in (400, 404) or k == tries - 1:
                raise
            time.sleep((5, 15, 40)[min(k, 2)] if code in (429, 503, 504) else 2)


def api(host, **kw):
    kw.update(format="json", formatversion="2")
    return json.loads(get(f"https://{host}/w/api.php?" + urllib.parse.urlencode(kw)))


norm = lambda s: re.sub(r"[^0-9a-z가-힣ぁ-んァ-ヶ一-龥]", "", re.sub(r"\(.*?\)", "", (s or "").lower()))


def like(a, b):
    a, b = norm(a), norm(b)
    if not a or not b:
        return 0
    if a == b:
        return 1
    if a in b or b in a:
        return .82 + .1 * min(len(a), len(b)) / max(len(a), len(b))
    return difflib.SequenceMatcher(None, a, b).ratio()


PROPS = dict(prop="extracts|pageimages|info|pageprops|coordinates", exintro="1", explaintext="1", exlimit="20", piprop="original", inprop="url", pilimit="20", colimit="20", redirects="1")


def wiki(lang, name, lat, lng):
    host, best = f"{lang}.wikipedia.org", None
    pages = []
    try:
        pages += api(host, action="query", generator="geosearch", ggscoord=f"{lat}|{lng}", ggsradius="1500", ggslimit="20", **PROPS).get("query", {}).get("pages", [])
    except Exception:
        pass
    try:
        pages += api(host, action="query", generator="search", gsrsearch=name, gsrlimit="4", **PROPS).get("query", {}).get("pages", [])
    except Exception:
        pass
    for p in pages:
        s = like(p.get("title"), name)
        c = (p.get("coordinates") or [{}])[0]
        if c.get("lat") is not None:
            d = ((c["lat"] - lat) ** 2 + ((c["lon"] - lng) * .8) ** 2) ** .5 * 111
            if d > 12:
                continue
            s += .12 if d < 1.5 else 0
        elif s < .95:
            continue
        if s >= .72 and (best is None or s > best[0]):
            best = (s, p)
    if not best:
        return None
    p = best[1]
    return {"lang": lang, "title": p["title"], "url": p.get("fullurl"), "score": round(best[0], 2), "text": (p.get("extract") or "")[:1100],
            "img": (p.get("original") or {}).get("source"), "q": (p.get("pageprops") or {}).get("wikibase_item")}


def wikidata(q):
    if not q:
        return {}
    d = json.loads(get(f"https://www.wikidata.org/wiki/Special:EntityData/{q}.json"))["entities"]
    c = next(iter(d.values()))["claims"]
    o = {}
    def v(p):
        for x in c.get(p, []):
            s = x.get("mainsnak", {}).get("datavalue", {}).get("value")
            if s is not None:
                return s
    for p, k in (("P856", "site"), ("P18", "img"), ("P1329", "tel")):
        if v(p):
            o[k] = v(p)
    if v("P571"):
        o["since"] = v("P571")["time"][1:5]
    for p, k in (("P2048", "height"), ("P2044", "elev"), ("P2043", "length")):
        if v(p):
            o[k] = v(p)["amount"].lstrip("+")
    return o


def osm(p):
    q = f'[out:json][timeout:25];nwr(around:350,{p["lat"]},{p["lng"]})[name][~"^(tourism|historic|leisure|amenity|shop|natural|man_made|building)$"~"."];out tags 80;'
    try:
        els = json.loads(get("https://overpass-api.de/api/interpreter", data=urllib.parse.urlencode({"data": q}).encode(), timeout=60))["elements"]
    except Exception as e:
        return {"err": str(e)[:60]}
    best = None
    for e in els:
        t = e.get("tags", {})
        s = max(like(t.get(k), p.get(l)) for k, l in (("name:ko", "ko"), ("name", "ko"), ("name:en", "en"), ("name", "en"), ("name:ja", "ja"), ("name", "ja"), ("name:zh", "zh"), ("name", "zh")))
        if s >= .8 and (best is None or s > best[0]):
            best = (s, t)
    if not best:
        return {}
    t = best[1]
    return {k: t[k] for k in ("name", "opening_hours", "fee", "charge", "website", "phone", "tourism", "historic", "wheelchair", "start_date") if t.get(k)}


def commons(img):
    if not img:
        return None
    name = urllib.parse.unquote(img.split("/")[-1]) if img.startswith("http") else img
    if "/thumb/" in img:
        name = urllib.parse.unquote(img.split("/")[-2])
    try:
        pg = api("commons.wikimedia.org", action="query", titles="File:" + name, prop="imageinfo", iiprop="url|size|extmetadata|mime", iiurlwidth="480")["query"]["pages"][0]
        i = pg["imageinfo"][0]
    except Exception:
        return None
    m = {k: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", str(v.get("value", ""))))).strip() for k, v in i.get("extmetadata", {}).items()}
    return {"title": name, "url": i["url"], "page": i["descriptionurl"], "thumb": i.get("thumburl"), "w": i["width"], "h": i["height"], "mime": i["mime"],
            "lic": m.get("LicenseShortName"), "lic_url": m.get("LicenseUrl"), "by": m.get("Artist", "")[:120], "desc": m.get("ImageDescription", "")[:160]}


def one(p):
    r = {"id": p["id"]}
    for lang, key in [("ko", "ko")] + ([("ja", "ja")] if p.get("cc") == "jp" else []) + [("en", "en")] + ([("zh", "zh")] if p.get("cc") in ("cn", "tw", "hk", "mo") else []):
        try:
            w = wiki(lang, p.get(key) or p["ko"], p["lat"], p["lng"])
            if w:
                r[lang] = w
        except Exception as e:
            r["e_" + lang] = str(e)[:80]
    q = next((r[l]["q"] for l in ("ko", "en", "ja", "zh") if r.get(l) and r[l].get("q")), None)
    try:
        r["wd"] = wikidata(q)
    except Exception:
        r["wd"] = {}
    img = r["wd"].get("img") or next((r[l]["img"] for l in ("ko", "en", "ja", "zh") if r.get(l) and r[l].get("img")), None)
    r["photo"] = commons(img)
    return r


def sheets(rows):
    from PIL import Image, ImageDraw
    good = [r for r in rows if r.get("photo") and r["photo"].get("thumb") and re.search(r"CC0|Public domain|CC BY|CC BY-SA|PD", r["photo"].get("lic") or "") and "NC" not in (r["photo"].get("lic") or "") and min(r["photo"]["w"], r["photo"]["h"]) >= 600 and r["photo"]["mime"] in ("image/jpeg", "image/png")]
    cells = []
    for r in good:
        try:
            im = Image.open(io.BytesIO(get(r["photo"]["thumb"]))).convert("RGB"); im.thumbnail((300, 200)); cells.append((r["id"], im))
        except Exception:
            pass
    for n in range(0, len(cells), 48):
        s = Image.new("RGB", (8 * 306, 6 * 226), "white"); d = ImageDraw.Draw(s)
        for k, (i, im) in enumerate(cells[n:n + 48]):
            x, y = (k % 8) * 306, (k // 8) * 226
            s.paste(im, (x, y + 18)); d.text((x + 2, y + 3), i, fill="black")
        s.save(os.path.join(OUT, f"sheet-{n // 48 + 1:02d}.jpg"), quality=72)
    return len(cells)


if __name__ == "__main__":
    Q = json.load(open(os.path.join(HERE, "queue.json"), encoding="utf-8"))
    t0 = time.time()
    with ThreadPoolExecutor(5) as ex:
        rows = list(ex.map(one, Q))
    print("위키", round(time.time() - t0), "초", sum(1 for r in rows if any(r.get(l) for l in ("ko", "en", "ja", "zh"))), "/", len(rows), flush=True)
    json.dump(rows, open(os.path.join(OUT, "result.json"), "w", encoding="utf-8"), ensure_ascii=False)
    for p, r in zip(Q, rows):
        if time.time() - t0 > 2400:
            break
        r["osm"] = osm(p); time.sleep(.6)
    print("OSM", sum(1 for r in rows if (r.get("osm") or {}).get("opening_hours")), flush=True)
    json.dump(rows, open(os.path.join(OUT, "result.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print("사진 후보", sheets(rows))
