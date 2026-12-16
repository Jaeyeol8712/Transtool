"""회원 여행 이야기 페이지(story/index.html)를 scripts/story_page.html 틀로 만든다 (2026-12-07).
지역 목록은 klink/around.json + overseas_data.py, GA 태그를 넣는다. 실행: python3 scripts/build_story.py"""
import json, os, re
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
d = json.load(open(os.path.join(R, "klink/around.json"), encoding="utf-8"))["regions"]
ov = set(re.findall(r"^C (\w+) ", open(os.path.join(R, "scripts/klink/tools/overseas_data.py"), encoding="utf-8").read(), re.M))
reg = {"dom": [[k, v["name"]] for k, v in d.items() if k not in ov], "abr": [[k, v["name"]] for k, v in d.items() if k in ov]}
t = open(os.path.join(R, "scripts/story_page.html"), encoding="utf-8").read()
t = t.replace("/*REGIONS*/{}", json.dumps(reg, ensure_ascii=False))
t = t.replace('<link rel="icon"', '<script async src="https://www.googletagmanager.com/gtag/js?id=G-2LK65NYW74"></script>\n'
              "<script>window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());gtag('config','G-2LK65NYW74');</script>\n"
              '<script async src="https://www.googletagmanager.com/gtm.js?id=GTM-P78J66BB"></script>\n'
              "<script>window.dataLayer=window.dataLayer||[];dataLayer.push({'gtm.start':new Date().getTime(),event:'gtm.js'});</script>\n"
              '<link rel="icon"', 1)
os.makedirs(os.path.join(R, "story"), exist_ok=True)
open(os.path.join(R, "story/index.html"), "w", encoding="utf-8").write(t)
print("story/index.html", len(t))
# 마이페이지 '저장한 K링크'용 장소 이름표 (id → [이름, 지역])
_k = open(os.path.join(R, "klink/index.html"), encoding="utf-8").read()
_m = re.search(r'__PLACES__\s*=\s*(\[.*?\]);\s*(?:window|</script>)', _k, re.S)
if _m:
    _P = json.loads(_m.group(1))
    json.dump({p["id"]: [p["n"].get("ko") or p["n"].get("en"), p["r"]] for p in _P}, open(os.path.join(R, "story/places.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("story/places.json", len(_P))
