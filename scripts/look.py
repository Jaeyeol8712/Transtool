# -*- coding: utf-8 -*-
"""2026-12-29 대표 '이것만 개선해서 적용해': 사진·번호·잇는 선(이음선)으로 보여 주는 홈과 여행 글.
모양은 scripts/look/*.css 를 고친다. assets/look-home.css · look-travel.css 는 묶을 때 여기서 만든다.
누르는 곳은 어디서나 같게: 파란 동그라미 화살표, 연파랑 바탕의 파란 글자, 채운 파란 단추 셋 중 하나."""
import glob, hashlib, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
esc = lambda s: html.escape(str(s), quote=True)
# 먼저 바꾸는 여행 글 20개. 1월 11일 검색 점검 뒤에 넓힌다. 뒤는 머리 사진(build.py HEAD_PH 에 있으면 그것)
TRAVEL = {"travel-seoul.html": "seoul-gbg", "travel-busan.html": None, "travel-jeju.html": None, "travel-gyeongju.html": None, "travel-gangneung.html": "k-gn-gyeongpo", "travel-jeonju.html": "k-jn-hanok",
          "travel-tokyo.html": "k-tk-sensoji", "travel-osaka.html": None, "travel-fukuoka.html": "fukuoka-dazaifu", "travel-kyoto.html": "kp-ky-kinkaku", "travel-sapporo.html": "p24-sp-otaru", "travel-okinawa.html": "b-1214s-kouri",
          "travel-yeosu.html": "k-ys-odong", "travel-danang.html": "k-dn-bana", "travel-singapore.html": None, "travel-sokcho.html": None, "travel-taipei.html": "p24-tp-jiufen", "travel-nagoya.html": "p24-ng-castle",
          "travel-kanazawa.html": "t-kanazawa", "travel-bangkok.html": "k-bk-watarun"}
COLOR = ["#1D4ED8", "#FF5500", "#0D1B3E", "#6B8AE8"]
# 동그랗게 자를 때 가운데로 둘 자리
FOCUS = {"k-gj-seokguram": (.5, .42), "k-gj-wolji": (.5, .45), "k-gj-daereung": (.52, .6), "k-gj-bomun": (.45, .5), "k-bs-haeundae": (.62, .5), "k-jn-hanok": (.5, .6)}
# 홈 여행지 사진
TILE = {"seoul": "seoul-gbg", "busan": "k-bs-haeundae", "jeju": "k-jj-seongsan", "gyeongju": "k-gyeongju-woljeonggyo", "gangneung": "k-gn-jeongdongjin", "jeonju": "k-jn-hanok",
        "tokyo": "k-tk-sensoji", "osaka": "osaka-dotonbori", "fukuoka": "fk24-yatai", "kyoto": "kp-ky-kinkaku", "sapporo": "p24-sp-otaru", "okinawa": "b-1214s-kouri"}
HOME = ("gyeongju", 0)      # 홈 맨 위에 보여 주는 코스 (K링크 추천 코스 순서)
sv = lambda d, w=2: f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
IC = {"walk": sv('<circle cx="13" cy="4.5" r="1.6"/><path d="M10 21l2-6 3 2v4M8.5 11.5 10 8l4 1 2 3.5M10 8l-1.5 5.5"/>'), "car": sv('<path d="M5 16v-4l2-5h10l2 5v4"/><path d="M3.5 16h17v2h-17z"/><circle cx="7.5" cy="18.5" r="1.2"/><circle cx="16.5" cy="18.5" r="1.2"/>'),
      "food": sv('<path d="M3.5 11.5h17a8.5 8.5 0 0 1-17 0Z"/><path d="M14 3.5l-3 6M18 3.5l-3 6"/>'), "pin": sv('<path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 1 1 13 0c0 5.4-6.5 11-6.5 11Z"/><circle cx="12" cy="10" r="2.3"/>'), "check": sv('<path d="m5 12.5 4.5 4.5L19 7.5"/>')}
GO = '<i class="go" aria-hidden="true">' + sv('<path d="M9.5 6l6 6-6 6"/>', 3) + "</i>"
_S, _W = {}, {}


def photo(pid):
    if not _S:
        for f in glob.glob(os.path.join(ROOT, "klink/spots/*.json")): _S.update(json.load(open(f, encoding="utf-8")))
    p = ((_S.get(pid) or {}).get("s") or {}).get("photo")
    n = p and os.path.splitext(os.path.basename(p["src"]))[0]
    return (n, p) if n and os.path.exists(os.path.join(ROOT, f"assets/photos/{n}.jpg")) else (None, None)


def square(n, size=300):
    """가운데를 정사각형으로 자른 작은 사진. 이미 있으면 그대로 쓴다"""
    out = f"/assets/look/{n}-{size}.webp"; b = os.path.join(ROOT, out.lstrip("/"))
    if not os.path.exists(b):
        from PIL import Image
        os.makedirs(os.path.dirname(b), exist_ok=True); fx, fy = FOCUS.get(n, (.5, .5))
        with Image.open(os.path.join(ROOT, f"assets/photos/{n}.jpg")) as im:
            im = im.convert("RGB"); m = min(im.size); x = min(max(int(im.width * fx - m / 2), 0), im.width - m); y = min(max(int(im.height * fy - m / 2), 0), im.height - m)
            im.crop((x, y, x + m, y + m)).resize((size, size), Image.LANCZOS).save(b, "WEBP", quality=78, method=6)
    return out


def hop(rid, a, b, big):
    if rid not in _W:
        import way_table
        _W[rid] = way_table.Way(ROOT, rid, big) if os.path.exists(os.path.join(ROOT, f"klink/way/{rid}.json")) else None
    return _W[rid] and _W[rid].cell(a, b)


def split(ids):
    """한 줄에 세 곳까지. 네 곳은 둘씩, 다섯 곳은 셋과 둘"""
    n, o = len(ids), []
    while ids:
        k = 3 if len(ids) not in (2, 4) else 2
        o.append(ids[:k]); ids = ids[k:]
    return o


def pic(pl, size=300, eager=False):
    n, _ = photo(pl["id"])
    if not n: return f'<i class="no">{IC["food" if pl["c"] == "food" else "pin"]}</i>'
    return f'<img src="{square(n, size)}" alt="{esc(pl["n"]["ko"])}" width="96" height="96" decoding="async"{"" if eager else " loading=" + chr(34) + "lazy" + chr(34)}>'


def day(rid, pls, no, big, tap=False, unsure=(), eager=False, flip=False):
    """하루. no 는 며칠째(1부터). tap 이면 장소마다 누를 수 있다(글 속 장소 카드)"""
    out, num, prev = f'<div class="rt-day d{(no - 1) % 4 + 1}"><p class="rt-d">{no}일차</p>', 0, None
    for r, row in enumerate(split(pls)):
        n = len(row); up = flip != bool(r % 2); ys = [0] if n == 1 else [(8 if (i % 2 == 0) != up else -8) for i in range(n)]
        hs = [hop(rid, prev["id"], row[0]["id"], big) if prev else None] + [hop(rid, a["id"], b["id"], big) for a, b in zip(row, row[1:])]
        pt = [(0, 50)] + [((i + .5) / n * 1000, 50 + y) for i, y in enumerate(ys)] + [(1000, 50)]; seg = hp = li = ""
        for q, ((a, b), (x, y)) in enumerate(zip(pt, pt[1:])):      # 걷기는 점선, 차는 실선
            m = (a + x) / 2; h = hs[q] if q < len(hs) else None
            seg += f'<path{" class=" + chr(34) + "w" + chr(34) if h and h[0] == "w" else ""} d="M{a:.0f} {b:.0f}C{m:.0f} {b:.0f} {m:.0f} {y:.0f} {x:.0f} {y:.0f}"/>'
            if h and (q or n < 3): hp += f'<i class="rt-hop" style="left:{(q / n if q else .125 / n) * 100:.2f}%"><span>{IC["walk" if h[0] == "w" else "car"]}{h[1]}분</span></i>'
        for i, (pl, y) in enumerate(zip(row, ys)):
            num += 1; nm = esc(pl["n"]["ko"]); t = f' class="kx-s" data-p="{esc(pl["id"])}"' if tap else ""
            li += (f'<li style="--y:{y}px"><span{t}><i class="rt-ph">{pic(pl, eager=eager)}<b>{num}</b>{GO if tap else ""}</i><span class="rt-nm">{nm}</span></span>' + ('<small class="rt-q">확인 필요</small>' if pl["id"] in unsure else "") + "</li>")
        out += f'<div class="rt-w" style="--n:{n}"><svg class="rt-ln" viewBox="0 0 1000 100" preserveAspectRatio="none" aria-hidden="true">{seg}</svg>{hp}<ol class="rt-st">{li}</ol></div>'; prev = row[-1]
    return out + "</div>"


def mini(pls, no, tap=True, unsure=()):
    """셋째 날부터는 한 줄로 접는다. 글이 길어지지 않게"""
    nm = " · ".join((f'<span class="kx-s" data-p="{esc(p["id"])}">{esc(p["n"]["ko"])}</span>' if tap else esc(p["n"]["ko"])) + ("(확인 필요)" if p["id"] in unsure else "") for p in pls)
    return f'<div class="rt-mini d{(no - 1) % 4 + 1}"><p class="rt-d">{no}일차</p><p class="rt-l">{nm}</p><span class="rt-ms" aria-hidden="true">{"".join("<i>" + pic(p) + "</i>" for p in pls[:3])}</span></div>'


def credits(pls):
    seen, o = set(), []
    for p in pls:
        _, m = photo(p["id"])
        if m and m["by"] not in seen: seen.add(m["by"]); o.append(f'<a href="{esc(m["link"])}" rel="nofollow noopener" target="_blank">{esc(m["by"])}</a> ({esc(m["lic"])})' if m.get("link") else f'{esc(m["by"])} ({esc(m["lic"])})')
    return ", ".join(o)


def course(rid, title, days, late, big, good, total, btn, more, extra, region, embed, sketch, event):
    """여행 글의 코스 칸. build.py inject_klink_preview 가 부른다. days [[장소]…], good {id: 확인했는지}"""
    k0 = 2 if late else 1; un = {i for i, v in good.items() if not v} if any(good.values()) else set()
    un = un if len(un) < len(good) else set()
    st = ('<p class="rt-late">1일차 밤 도착</p>' if late else "") + "".join(day(rid, d, i + k0, big, True, un, i == 0, bool(i % 2)) if i < 2 else mini(d, i + k0, True, un) for i, d in enumerate(days))
    n, k = len(good), sum(good.values())
    ok = f'{IC["check"]}{n}곳 모두 시간·요금 확인' if n and n == k else f'{IC["check"]}{n}곳 중 {k}곳 시간·요금 확인' if k else ""
    pls = [p for d in days for p in d]; h2 = title
    cr = credits(pls)
    return (f'<!-- at:kprev --><section class="b-card lk-co kx" id="b-klink"><h2>{h2}</h2><div class="rt lk-rt">{st}</div><div class="lk-in">' + (f'<p class="rt-ok">{ok}</p>' if ok else "") + f'{total}{btn}'
            f'<div class="lk-rows">{more.replace("</details>", sketch + "</details>")}{region}{embed}' + (f'<details class="lk-cr"><summary>사진 출처</summary><p>{cr}</p></details>' if cr else "") + f'</div>{event}</div></section><!-- /at:kprev -->\n')


def home(content, pls_days, nm, good, big, PHOTOS, who_of):
    """지금까지의 홈 내용(링크·글자)을 그대로 받아 자리와 모양만 바꾼다"""
    from bs4 import BeautifulSoup
    o = BeautifulSoup(content, "html.parser"); sec = lambda i: o.find(id=i).find_parent("section")
    T = lambda e: esc(e.get_text(strip=True)); rid, k = HOME; al = [p for d in pls_days for p in d]
    K = ('<svg viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="18" fill="#1D4ED8"/><g fill="none" stroke="#fff" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"><path d="M23 15v35M23 33l20-12M23 33l21 13"/></g>'
         '<g fill="#1D4ED8" stroke="#fff" stroke-width="3.5"><circle cx="23" cy="15" r="4.6"/><circle cx="23" cy="33" r="4.6"/><circle cx="43" cy="21" r="4.6"/><circle cx="44" cy="46" r="4.6"/></g></svg>')
    rt = "".join(day(rid, d, i + 1, big, eager=True, flip=bool(i % 2)) for i, d in enumerate(pls_days))
    ok = f'<span class="rt-ok">{IC["check"]}{len(good)}곳 모두 시간·요금 확인</span>' if good and all(good.values()) else ""
    who = []
    def tiles(ul):
        h = ""
        for x in ul.find_all("a"):
            m = re.search(r"travel-([a-z_]+)", x["href"]); n = TILE.get(m.group(1)) if m else None; img = ""
            if n and os.path.exists(os.path.join(ROOT, f"assets/photos/{n}.jpg")):
                img = f'<img src="{square(n, 420)}" alt="" width="140" height="117" loading="lazy" decoding="async">'; w = (PHOTOS.get(n) or {}).get("creator")
                if w and w not in who: who.append(w)
            h += f'<li><a href="{x["href"]}">{img}<b>{T(x)}</b>{GO}</a></li>'
        return h
    trip = "".join(f'<h3>{esc(d.h3.contents[0].strip())} <span>{T(d.h3.span)}</span></h3><ul class="hm-ph">{tiles(d.ul)}</ul>' for d in sec("ah-trip").select(".ah-two > div"))
    row = lambda x, sub="": f'<li{" class=all" if "is-all" in x.get("class", []) else ""}><a href="{x["href"]}">{sub}{GO}</a></li>'
    food = "".join(row(x, f'<b>{T(x.b)}</b>' + (f'<span>{T(x.span)}</span>' if x.span else "")) for x in sec("ah-reg").select("a.ah-reg"))
    calc = "".join(f'<li><a href="{x["href"]}"><i>{x.find("svg")}</i><b>{T(x.b)}</b><span class="pc">{T(x.select_one(".ah-sub"))}</span></a></li>' for x in sec("ah-prep").select("a.ah-tile"))
    more = "".join(row(x, f"<b>{T(x)}</b>") for x in sec("ah-prep").select(".ah-chips a"))
    gd = "".join(row(x, f"<b>{T(x)}</b>") for x in sec("ah-guides").select(".ah-links a")); pick = ""
    for x in sec("ah-picks").select("a.ah-pick"):
        im = x.find("img"); at = " ".join(f'{a}="{esc(v)}"' for a, v in x.attrs.items() if a.startswith("data-") or a == "id"); s = x.select_one(".ah-pick-x")
        pick += f'<li><a href="{x["href"]}" {at}><span class="im"><img src="{im["src"]}" alt="{esc(im["alt"])}" width="{im.get("width", 320)}" height="{im.get("height", 240)}" loading="lazy" decoding="async">{GO}</span><h3>{T(x.h3)}</h3>' + (f'<span class="pc">{T(s)}</span>' if s else "") + "</a></li>"
    def head(i):
        s = sec(i); a = s.select_one(".ah-head a"); n = s.select_one("p.ah-note"); return f'<div class="hm-h"><h2 id="{i}">{T(s.h2)}</h2><a href="{a["href"]}">{T(a)}</a></div>' + (f'<p class="hm-n">{T(n)}</p>' if n else "")
    b = o.select("a.ah-bn"); h1 = o.h1
    return f"""<div class="hm">
<section class="hm-hero" aria-labelledby="ah-h1">
<div class="hm-tx"><p class="hm-br">{K}{T(b[0].b)}</p><h1 id="ah-h1">{h1.decode_contents()}</h1><a class="l-btn" href="{b[0]["href"]}">일정 짜기{GO}</a></div>
<p class="hm-mong"><img src="/assets/mong/acf.webp" alt="지도와 카메라를 든 떠몽이" width="360" height="360" fetchpriority="high">떠몽이(A.I)와 함께</p>
<a class="hm-rt" href="/klink/#course-{rid}-{k}"><span class="hm-ex"><b>{esc(nm)}</b>{ok}</span><div class="rt run">{rt}</div><span class="hm-see">이 코스 보기{GO}</span></a>
<div class="hm-two"><a href="{b[1]["href"]}">{GO}<img src="/klink/img/ttmong.webp" alt="" width="52" height="52"><b>MBTI 여행 성향 테스트</b><small>12문항<em>, 나는 어떤 여행 떠몽이?</em></small></a><a href="{b[2]["href"]}">{GO}<i class="em" aria-hidden="true">🐑</i><b>2027 토정비결</b><small>음력 생일만 넣으면 무료로</small></a></div>
</section>
{sec("ah-now")}
{sec("ah-saved")}
<section class="hm-c" aria-labelledby="ah-trip">{head("ah-trip")}{trip}</section>
<div class="hm-row">
<section class="hm-c" aria-labelledby="ah-reg">{head("ah-reg")}<ul class="hm-li">{food}</ul></section>
<section class="hm-c" aria-labelledby="ah-prep">{head("ah-prep")}<ul class="hm-ic">{calc}</ul><ul class="hm-li">{more}</ul></section>
</div>
<section class="hm-c" aria-labelledby="ah-picks">{head("ah-picks")}<ul class="hm-pk">{pick}</ul></section>
<div class="hm-row">
<section class="hm-c" aria-labelledby="ah-guides">{head("ah-guides")}<ul class="hm-li one">{gd}</ul></section>
<section class="hm-c" aria-labelledby="ah-faq">{head("ah-faq")}{sec("ah-faq").select_one(".at-faq")}</section>
</div>
<details class="hm-cr"><summary>사진 출처</summary><p>코스 사진: {credits(al)}</p><p>여행지 사진: {esc(", ".join(who))}</p></details>
</div>"""


def run():
    """맨 끝에: 모양 파일을 만들고, 해당하는 쪽에만 붙인다. 몇 번을 돌려도 같다"""
    R = lambda n: open(os.path.join(ROOT, "scripts/look", n), encoding="utf-8").read(); tag = {}
    for k in ("home", "travel"):
        c = "/* scripts/look.py 가 scripts/look/ 에서 만든다. 여기를 고치지 않는다 */\n" + re.sub(r"\n\s*", "\n", re.sub(r"/\*.*?\*/", "", R("route.css") + R(k + ".css"), flags=re.S)).strip() + "\n"
        c = re.sub(r"\n+", "\n", c); open(os.path.join(ROOT, f"assets/look-{k}.css"), "w", encoding="utf-8").write(c)
        tag[k] = f'<link rel="stylesheet" href="/assets/look-{k}.css?v={hashlib.md5(c.encode()).hexdigest()[:8]}">\n'
    n = 0
    for p in [os.path.join(ROOT, "index.html")] + glob.glob(os.path.join(ROOT, "travel-*.html")):
        f = os.path.basename(p); s = open(p, encoding="utf-8").read(); on = f == "index.html" or f in TRAVEL and 'lk-co kx' in s; k = "home" if f == "index.html" else "travel"
        t = re.sub(r'<link rel="stylesheet" href="/assets/look-\w+\.css[^>]*>\n?', "", s); t = re.sub(r'(<body class=")([^"]*)"', lambda m: m.group(1) + " ".join(x for x in m.group(2).split() if not x.startswith("lk-")) + '"', t, count=1).replace('<body class="">', "<body>", 1)
        if on:
            t = t.replace("</head>", tag[k] + "</head>", 1); c = "lk-home" if k == "home" else "lk-art"
            t = re.sub(r"<body(?: class=\"([^\"]*)\")?>", lambda m: f'<body class="{((m.group(1) or "") + " " + c).strip()}">', t, count=1); n += 1
        if t != s: open(p, "w", encoding="utf-8").write(t)
    return n
