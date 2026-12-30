"""회원 여행 이야기 페이지(story/index.html)를 scripts/story_page.html 틀로 만든다 (2026-12-07).
지역 목록은 klink/around.json + overseas_data.py, GA 태그를 넣는다. 실행: python3 scripts/build_story.py"""
import json, os, re
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
d = json.load(open(os.path.join(R, "klink/around.json"), encoding="utf-8"))["regions"]
ov = set(re.findall(r"^C (\w+) ", open(os.path.join(R, "scripts/klink/tools/overseas_data.py"), encoding="utf-8").read(), re.M))
reg = {"dom": [[k, v["name"]] for k, v in d.items() if k not in ov], "abr": [[k, v["name"]] for k, v in d.items() if k in ov]}
t = open(os.path.join(R, "scripts/story_page.html"), encoding="utf-8").read()
t = t.replace("/*REGIONS*/{}", json.dumps(reg, ensure_ascii=False))
# 2026-12-25 목록을 바로 보여 주기: 올라간 추천 코스를 최신순으로 쪽 안에 담는다. 새 글이 아직 여기 없어도 서버에서 받아 채우므로 빠지지 않는다
import glob, subprocess, sys
sys.path.insert(0, os.path.join(R, "scripts"))
from thumbs import thumb
_th = {x["slug"]: x for x in json.load(open(os.path.join(R, "klink/themes.json"), encoding="utf-8"))["items"]}
_W, _sn = "https://www.aroundtool.com", []
for fn in glob.glob(os.path.join(R, "scripts/story_admin/*.json")):
    s = json.load(open(fn, encoding="utf-8")); x = _th.get(s["slug"])
    if not x or s.get("skip") or s.get("status", "public") != "public":
        continue
    g = subprocess.run(["git", "log", "--diff-filter=A", "--format=%ct", "--", os.path.relpath(fn, R)], cwd=R, capture_output=True, text=True).stdout.split()
    ph = (s.get("photos") or [""])[0]
    o = {"id": x["id"], "title": s["title"][:60], "region": s.get("region"), "photo": ph, "tags": x.get("tags") or [], "nights": x.get("nights")}
    if ph.startswith(_W + "/assets/photos/"):
        o["th"] = thumb(ph[len(_W):])
    _sn.append(((int(g[-1]) if g else 1 << 40, s["slug"]), o))
_sn = [o for _, o in sorted(_sn, key=lambda y: y[0], reverse=True)]
t = t.replace("/*SNAP*/[]", json.dumps(_sn, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/"))
print("목록 담음", len(_sn))
_ga = lambda x: x.replace('<link rel="icon"', '<script async src="https://www.googletagmanager.com/gtag/js?id=G-2LK65NYW74"></script>\n'
              "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-2LK65NYW74');</script>\n"
              '<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-P78J66BB"></script>\n'
              "<script>window.dataLayer=window.dataLayer||[];dataLayer.push({'gtm.start':new Date().getTime(),event:'gtm.js'});</script>\n"
              '<link rel="icon"', 1)
t = _ga(t)
# 2026-12-22 위쪽 메뉴는 다른 카테고리와 같은 것을 쓴다: travel.html 의 헤더 + site.css 에서 헤더 규칙만 골라 넣음(다른 규칙은 섞이지 않게)
_tv = open(os.path.join(R, "travel.html"), encoding="utf-8").read()
_h = re.search(r'<header class="at-header".*?</header>', _tv, re.S).group(0)
_h = _h.replace(' is-on"', '"').replace(' aria-current="page"', '').replace('class="g-story"', 'class="g-story is-on" aria-current="page"')
_h = re.sub(r'<div class="at-auth" id="at-auth">.*?</div>', '<div class="at-auth"><div id="who" class="who"></div></div>', _h, flags=re.S)
_h += '\n<nav class="at-crumb" aria-label="현재 위치"><ol><li><a href="/">홈</a></li><li><span aria-current="page">이야기</span></li></ol></nav>'
_ok = re.compile(r"\.at-(header|logo|gnb|search|auth|in|sr|crumb)\b")
def _pick(c):
    out, i = [], 0
    while True:
        a = c.find("{", i)
        if a < 0: break
        d, j = 1, a + 1
        while d and j < len(c):
            d += {"{": 1, "}": -1}.get(c[j], 0); j += 1
        sel, body = c[i:a].split(";")[-1].strip(), c[a + 1:j - 1]
        if sel.startswith("@media"):
            x = _pick(body)
            if x and "print" not in sel: out.append(sel + "{" + x + "}")
        elif sel == ":root" and "--at-" in body: out.append(":root{" + body + "}")
        elif not sel.startswith("@"):
            k = [y.strip() for y in re.split(r",(?![^(]*\))", sel) if _ok.search(y) and "footer" not in y and not re.search(r"body\.\w", y)]
            if k: out.append(",".join(k) + "{" + body + "}")
        i = j
    return "".join(out)
_css = re.sub(r"/\*.*?\*/", "", open(os.path.join(R, "assets/site.css"), encoding="utf-8").read(), flags=re.S)
t = t.replace("<!--AT_HEADER-->", _h).replace("/*AT_HEADER_CSS*/", _pick(_css))
os.makedirs(os.path.join(R, "story"), exist_ok=True)
open(os.path.join(R, "story/index.html"), "w", encoding="utf-8").write(t)
print("story/index.html", len(t))
# 2026-12-30 모임은 moim.aroundtool.com 별도 사이트. 옛 주소 /moim/ 은 새 주소로 보내기만 한다
os.makedirs(os.path.join(R, "moim"), exist_ok=True)
open(os.path.join(R, "moim/index.html"), "w", encoding="utf-8").write('<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>모임으로 이동 | 어라운드툴</title><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url=https://moim.aroundtool.com/"><meta name="viewport" content="width=device-width,initial-scale=1"></head><body><h1>모임으로 이동</h1><p><a href="https://moim.aroundtool.com/">moim.aroundtool.com 으로 가기</a></p></body></html>\n')
# 마이페이지 '저장한 K링크'용 장소 이름표 (id → [이름, 지역])
_k = open(os.path.join(R, "klink/app/data.js"), encoding="utf-8").read()
_m = re.search(r'__PLACES__\s*=\s*(\[.*?\]);\s*(?:window|</script>|$)', _k, re.S)
if _m:
    _P = json.loads(_m.group(1))
    json.dump({p["id"]: [p["n"].get("ko") or p["n"].get("en"), p["r"]] for p in _P}, open(os.path.join(R, "story/places.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("story/places.json", len(_P))
