# -*- coding: utf-8 -*-
"""2026-12-23 대표 컨펌 U3·U4: 글 끝 '이어서 보기'(같은 지역 글 먼저)와 계산기 바로 아래 '함께 쓰는 계산기' 3개.

- 지역은 K링크 지역 id 로 맞춘다. 같은 지역 여행 글 → 같은 지역 맛집 → 그 지역 경비 계산기 → 가까운 지역 순서.
- 화면 밖 자리(예전에 숨긴 목록)는 그대로 두고, 여기서 만드는 묶음만 보인다. 추천 모음 새 글은 이 아래에 남는다.
- <!-- at:auto --> 로 감싸 두면 사이트맵 수정일 계산에서 빠진다(build.body_hash).
"""
import html
import json
import math
import os
import re
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
esc = lambda s: html.escape(str(s), quote=True)

# 파일 이름에 지역 id 가 없는 글 → K링크 지역
SPOT = {"gwangjang-market": "seoul", "namdang": "hongseong", "sorae": "incheon", "moseulpo": "jeju", "gwangcheon": "hongseong", "daebudo": "ansan",
        "gijang": "busan", "haeundae": "busan", "seogwipo": "jeju", "bupyeong-kkangtong": "busan", "tongin": "seoul", "eonyang": "ulsan",
        "mangwon": "seoul", "cheonbuk": "boryeong", "beolgyo": "boseong", "jagalchi": "busan", "namdaemun": "seoul", "masan": "changwon",
        "noryangjin": "seoul", "jumunjin": "gangneung", "gyeongdong": "seoul", "yeonsu": "incheon", "gangnam": "seoul", "yongsan": "seoul",
        "gwangju": "gwangju", "jongno": "seoul", "mapo": "seoul", "seocho": "seoul", "seongdong": "seoul", "yeongdeungpo": "seoul",
        "jeonnam-dongbu": "yeosu", "jeonnam-jungbu": "naju", "jeonnam-seobu": "mokpo", "jeonnam-nambu": "haenam", "nami": "chuncheon", "nami-island": "chuncheon", "eworld": "daegu", "lotteworld": "seoul", "sogeumsan": "wonju",
        "kualalumpur": "kualalumpur", "songdo": "incheon"}

COUNTRY = {"japan": ["osaka", "tokyo", "fukuoka"], "vietnam": ["danang", "nhatrang", "hanoi"], "china": ["qingdao", "shanghai", "beijing"],
           "thailand": ["bangkok", "chiangmai"], "taiwan": ["taipei", "kaohsiung"], "philippines": ["cebu", "manila"]}

# 2026-12-27 업무판 F30: 방문 많은 글의 이어 보기 하나만 연초 글로 바꾼다(칸 수는 그대로). UNTIL 이 지나면 저절로 돌아간다.
SEASON_UNTIL = "2027-02-28"
SEASON_END = {"kerosene_heating_cost_calculator.html": "guide-year-end-tax-schedule.html", "gas_bill_calculator.html": "guide-year-end-tax-schedule.html"}
SEASON_CALC = {"week_number_calculator.html": "guide-holidays-2027.html", "gpa_calculator.html": "holiday_pay_calculator.html"}


# 2026-12-27 F33: 방문이 없고 안쪽 링크도 2개 이하인 글로 가는 길. 이어 보기 마지막 하나만 같은 지역·주제의 그 글로 바꾼다(칸 수 그대로)
BOOST = json.load(open(os.path.join(HERE, "link_boost.json"), encoding="utf-8")) if os.path.exists(os.path.join(HERE, "link_boost.json")) else {}


def season(table, f):
    import datetime
    kst = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=9)).strftime("%Y-%m-%d")
    return table.get(f) if kst <= SEASON_UNTIL else None


class Next:
    def __init__(self, pages, calcs, guide_links, trip_tools, indexable):
        self.P = {f: p for f, p in pages.items() if indexable(p)}
        self.calcs, self.gl, self.tt = calcs, guide_links, trip_tools
        R = json.load(open(os.path.join(HERE, "klink", "build", "regions.json"), encoding="utf-8"))
        self.R = {r["id"]: r for r in (R if isinstance(R, list) else R.values())}
        pts = defaultdict(list)
        self.ids = set()
        for x in json.load(open(os.path.join(HERE, "klink", "build", "places.json"), encoding="utf-8")):
            pts[x["r"]].append((x["lat"], x["lng"]))
            self.ids.add(x["id"])
        self.at = {r: (sorted(a for a, _ in v)[len(v) // 2], sorted(b for _, b in v)[len(v) // 2]) for r, v in pts.items()}
        self.R.setdefault("gwangju", {"id": "gwangju", "name": "광주", "cc": "kr", "off": True})      # K링크에는 아직 없는 지역
        self.at.setdefault("gwangju", (35.16, 126.85))
        self.course = {}
        try:
            A = json.load(open(os.path.join(ROOT, "klink", "around-lite.json"), encoding="utf-8")).get("regions", {})
            for r, a in A.items():
                cs = [c for c in a.get("courses", []) if any(i in self.ids for d in c["days"] for i in d["ids"])]
                if cs:
                    self.course[r] = sum(1 for d in cs[0]["days"] if any(i in self.ids for i in d["ids"]))
        except Exception:
            pass
        self.reg = {f: self.region(f) for f in self.P}
        self.by = defaultdict(list)
        for f, r in self.reg.items():
            if r:
                self.by[r].append(f)
        self._sim_ready = None

    # ── 지역 ──
    def region(self, f):
        k = f[:-5]
        m = re.match(r"(?:travel|season|guide)-(.+)", k)
        toks = [m.group(1)] if m else [k.replace("_", "-")]
        hit = [r for r in self.R if any(c == r or c.startswith(r + "-") for c in toks)]
        if hit:
            return max(hit, key=len)
        hit = [s for s in SPOT if any(c == s or c.startswith(s + "-") for c in toks)]
        if hit:
            r = SPOT[max(hit, key=len)]
            return r if r in self.R else None
        if k.endswith("_calculator"):
            t = set(k.split("_"))
            hit = [r for r in self.R if r in t]
            return max(hit, key=len) if hit else None
        return None

    def near(self, r, n=6):
        if r not in self.at:
            return []
        a, b = self.at[r]
        cc = self.R[r].get("cc")
        d = lambda q: math.hypot(self.at[q][0] - a, (self.at[q][1] - b) * math.cos(math.radians(a)))
        lim = 1.2 if cc == "kr" else 6
        out = [q for q in sorted((q for q in self.at if q != r and self.R[q].get("cc") == cc), key=d) if d(q) < lim][:n]
        if len(out) < 4 and cc != "kr":                       # 같은 나라에 글이 적으면 가까운 다른 나라
            out += [q for q in sorted((q for q in self.at if q != r and q not in out and self.R[q].get("cc") != "kr"), key=d)][:4]
        return out

    # ── 비슷한 글 ──
    def _sim(self):
        if self._sim_ready:
            return self._sim_ready
        def grams(p):
            t = re.sub(r"[^가-힣a-zA-Z0-9 ]", " ", f"{p.get('name','')} {p.get('title','') or ''} {p.get('desc','')[:60] if p.get('desc') else ''}")
            t = re.sub(r"20\d\d년?|계산기|정리|방법|기준|가이드|여행|하는|추천", " ", t)
            return Counter(w[i:i + 2] for w in t.split() for i in range(len(w) - 1))
        G = {f: grams(p) for f, p in self.P.items() if p["section"] in ("guide", "tools")}
        df = Counter(g for c in G.values() for g in c)
        N = len(G)
        V = {}
        for f, c in G.items():
            v = {g: (1 + math.log(n)) * math.log(N / df[g]) for g, n in c.items()}
            z = math.sqrt(sum(x * x for x in v.values())) or 1
            V[f] = {g: x / z for g, x in v.items()}
        self._sim_ready = V
        return V

    def like(self, f, section, n, floor=.12):
        V = self._sim()
        a = V.get(f, {})
        s = [(sum(x * V[q].get(g, 0) for g, x in a.items()), q) for q in V if q != f and self.P[q]["section"] == section]
        return [q for w, q in sorted(s, reverse=True)[:n] if w >= floor]

    # ── 줄 만들기 ──
    def name(self, f):
        p = self.P[f]
        n = p["name"]
        if p["section"] == "tools" and not re.search(r"계산|검사|세기|변환|비교", n):
            n += " 계산기"
        if p["section"] == "guide":
            n = re.split(r" — | \(", p.get("title") or n)[0]
        if p["section"] == "food":
            n = re.sub(r"^제철 (제철 음식·시장 )?", "", n)
            n = re.sub(r"^.* 전에 볼 ", "", n)
        if p["section"] == "gu":
            n = f"{n} 맛집" if "맛집" not in n else n
        return n

    def tag(self, f):
        return {"trip": "여행", "food": "맛집", "gu": "맛집", "tools": "계산기", "guide": "가이드"}.get(self.P[f]["section"], "글")

    def row(self, href, tag, name, k, cls=""):
        return f'<li><a href="{href}" data-nx="{k}"{cls}><span class="nx-t">{esc(tag)}</span><span class="nx-n">{esc(name)}</span></a></li>'

    def picks(self, f, n=4):
        p = self.P[f]
        s, r = p["section"], self.reg.get(f)
        out = []
        def add(xs, k):
            for q in xs:
                if k <= 0 or len(out) >= n:
                    return
                if q != f and q in self.P and q not in out:
                    out.append(q)
                    k -= 1
        if r:
            same = self.by[r]
            trips = sorted((q for q in same if self.P[q]["section"] == "trip"), key=lambda q: (q != f"travel-{r}.html", q))
            foods = sorted((q for q in same if self.P[q]["section"] in ("food", "gu")), key=lambda q: (not q.startswith("season-"), self.P[q]["section"] != "gu", q))
            if p.get("prefix"):
                foods.sort(key=lambda q: self.P[q].get("prefix") != p["prefix"])
            calcs = [q for q in same if self.P[q]["section"] == "tools"]
            guides = [q for q in same if self.P[q]["section"] == "guide"]
            tt = [t + ".html" for t in self.tt.get(f, [])]
            if s == "trip":
                add(trips, 1); add(foods, 1); add(calcs or tt, 1); add(guides, 1); add(trips, 1); add(foods, 1)
            elif s in ("food", "gu"):
                add(trips, 1); add(foods, 2); add([q for q in calcs if "budget" in q], 1); add(trips, 1)
            elif s == "guide":
                add([t + ".html" for t in self.gl.get(f, [])], 1); add(trips, 1); add(calcs, 1); add(guides, 1); add(trips, 1)
            elif s == "tools":
                add(trips, 2); add(foods, 1); add(guides, 1)
            for q in self.near(r):
                add([f"travel-{q}.html"] if s != "food" else [x for x in self.by[q] if x.startswith("season-")] + [f"travel-{q}.html"], 1)
        if s == "food" and len(out) < n:                      # 지역 글이 없는 곳: 다른 제철 음식
            z = sorted(q for q in self.P if q.startswith("season-"))
            i = z.index(f) if f in z else 0
            add(z[i + 1:] + z[:i], n)
        if s == "guide" and not r:                            # 나라 이름이 든 여행 준비 글 → 그 나라 여행 글
            for k, v in COUNTRY.items():
                if f"-{k}-" in f"-{f[6:-5]}-":
                    add([f"travel-{x}.html" for x in v], 2)
        if s == "guide" and len(out) < n:
            gd = (p.get("guide") or {}).get("tools", [])
            add([t + ".html" for t in list(self.gl.get(f, [])) + list(gd)], 2)
            add(self.like(f, "tools", 2), 1)
            add(self.like(f, "guide", 4), 4)
        if s == "tools" and len(out) < n:
            add([g for g, cs in self.gl.items() if f[:-5] in cs], 2)
            add([g for g in self.P if self.P[g]["section"] == "guide" and f[:-5] in ((self.P[g].get("guide") or {}).get("tools") or [])], 2)
            add(self.like(f, "guide", 3), 3)
        z = season(SEASON_END, f) or (BOOST.get(f) if s != "tools" else None)
        if z in self.P and z not in out and out:
            out[-1] = z
        return out

    def end_html(self, f):
        p = self.P.get(f)
        if not p or p["section"] not in ("trip", "food", "gu", "guide", "tools"):
            return ""
        rows = [self.row("/" + q, self.tag(q), self.name(q), "end") for q in self.picks(f)]
        r = self.reg.get(f)
        if r and not self.R[r].get("off"):
            n, nm = self.course.get(r), self.R[r]["name"]
            if n:
                t = f"{nm} {'당일' if n == 1 else f'{n - 1}박 {n}일'} 코스 담기"
                rows.append(self.row(f"/klink/#course-{r}-0", "K링크", t, "klink", ' class="kl"'))
            else:
                rows.append(self.row(f"/klink/#{r}", "K링크", f"{nm} 지도에서 일정 짜기", "klink", ' class="kl"'))
        if len(rows) < 2:
            return ""
        return f'<section class="nx-end" aria-label="이어서 보기"><h2>이어서 보기</h2><ul>{"".join(rows)}</ul></section>'

    def calc_html(self, f, group):
        """계산기 바로 아래: 글쓴이가 정한 관련 계산기 → 같은 지역 → 내용이 비슷한 것 → 같은 묶음."""
        out = []
        r = self.reg.get(f)
        pool = [x + ".html" for x in (self.calcs.get(f[:-5], {}).get("related") or [])]
        pool += [q for q in self.by.get(r, []) if self.P[q]["section"] == "tools"]
        pool += self.like(f, "tools", 6) + [x + ".html" for x in group]
        for q in pool:
            if q != f and q in self.P and q not in out and self.P[q]["section"] == "tools":
                out.append(q)
        z = season(SEASON_CALC, f) or BOOST.get(f)
        if z in self.P and z not in out[:3] and out:
            out[min(len(out), 3) - 1] = z
        if not out:
            return ""
        li = "".join(f'<li><a href="/{q}" data-nx="calc">{esc(self.name(q))}</a></li>' for q in out[:3])
        go = ""                                               # 2026-12-27 F36: 경비를 계산한 도시·날수·인원으로 K링크 일정 만들기(값은 assets/site.js 가 누를 때 채운다)
        gr = "fukuoka" if f == "japan_travel_calculator.html" else r if r and "budget" in f else None
        if gr and not self.R.get(gr, {}).get("off") and self.course.get(gr):
            go = f'<a class="at-klgo" href="/klink/#course-{gr}-0" data-klgo="{gr}" data-track="klink-calc"><span>이 경비로 K링크에서</span><b>{esc(self.R[gr]["name"])} 일정 만들기 ›</b></a>'
        return f'<!-- at:auto -->{go}<nav class="at-calc-next" aria-label="함께 쓰는 계산기"><p>함께 쓰는 계산기</p><ul>{li}</ul></nav><!-- /at:auto -->'


def drop_calc(s):
    s = re.sub(r'<a\b[^>]*class="[^"]*at-klgo[^"]*"[^>]*>.*?</a>', "", s, flags=re.S)
    s = re.sub(r'<nav\b[^>]*class="[^"]*at-calc-next[^"]*"[^>]*>.*?</nav>\n?', "", s, flags=re.S)
    return re.sub(r"<!-- at:auto -->\s*<!-- /at:auto -->\n?", "", s)


def put_calc(s, block):
    """계산 칸 바로 아래에 넣는다(다시 만들 때는 갈아 끼운다)."""
    s = drop_calc(s)
    a, b = s.find("<!-- /at:top -->"), s.find("<!-- at:bottom -->")
    if not block or a < 0 or b < a:
        return s
    body = s[a:b]
    m = re.search(r'<(section|div)\b[^>]*class="(?:[^"]* )?(?:at-tool|app)(?: [^"]*)?"[^>]*>', body)
    if not m:
        return s
    tag, i, dep = m.group(1), m.end(), 1
    for x in re.finditer(rf"<(/?){tag}\b[^>]*>", body[i:]):
        dep += -1 if x.group(1) else 1
        if dep == 0:
            e = i + x.end()
            return s[:a] + body[:e] + "\n" + block + body[e:] + s[b:]
    return s
