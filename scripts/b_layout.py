# -*- coding: utf-8 -*-
"""시안 B(카드형) 레이아웃을 글 페이지에 입힙니다.

- 본문을 소제목(h2) 단위 카드(.b-card)로 나누고 소제목에 번호를 붙입니다.
- 표의 각 칸에 머리글 이름(data-label)을 넣어, 휴대폰에서는 표를 카드처럼 보여 줍니다.
- PC 사이드바 끝에 따라 내려오는 목차(.b-toc)를 넣습니다.
- <body class="b"> 로 표시해 site.css 의 시안 B 스타일을 켭니다.
여러 번 돌려도 결과가 같습니다(이미 나눈 카드는 다시 나누지 않음).
"""
import html
import re
from bs4 import BeautifulSoup, NavigableString, Comment

TOP = "<!-- /at:top -->"
BOT = "<!-- at:bottom -->"
NO_NUM = ("자주 묻는 질문", "명소 안내", "다른 ", "이 글의 기준", "함께 보면", "관련", "출처", "참고 자료")


def _text(el):
    return re.sub(r"\s+", " ", el.get_text(" ", strip=True)).strip()


# 2026-12-23 U1 '표를 표답게': 칸 너비를 내용에 맞게 나눠 휴대폰(360px)에서도 표 그대로 보인다.
# 그래도 안 들어가는 표(낱말이 칸보다 길거나 한 줄이 너무 높아지는 표)만 휴대폰에서 카드로 풀고, PC에서는 늘 표다.
FIT_W, FIT_PAD = 294, 17          # 360px 화면의 표 너비(카드 안쪽), 칸 좌우 여백


# Pretendard 세미볼드 14px 기준 글자 너비
_PX = {**dict.fromkeys("0234569", 8.9), "1": 6.6, "7": 8.0, "8": 8.8, "%": 13, " ": 3.3, "~": 9, "+": 9, "×": 9, "÷": 9, "=": 9, "→": 13, "↔": 18.2, "—": 13.6,
       "–": 6.8, "-": 6.3, "(": 5.2, ")": 5.2, "[": 5.2, "]": 5.2, "/": 5, "?": 7.3, "₩": 12.8, "¥": 7.6, "$": 8.7, "&": 9, "<": 9, ">": 9,
       **dict.fromkeys('ijl', 3.4), **dict.fromkeys('‘’', 3.5), **dict.fromkeys('I', 3.6), **dict.fromkeys('‧', 3.8), **dict.fromkeys('ft', 5.0), **dict.fromkeys('r', 5.3), **dict.fromkeys('“”', 6.6), **dict.fromkeys('•', 6.7), **dict.fromkeys('s', 7.3), **dict.fromkeys('xzJ', 7.5), **dict.fromkeys('kL', 7.6), **dict.fromkeys('acvy', 7.7), **dict.fromkeys('F', 7.8), **dict.fromkeys('e', 7.9), **dict.fromkeys('ouE', 8.1), **dict.fromkeys('hn', 8.2), **dict.fromkeys('gpq', 8.4), **dict.fromkeys('bd', 8.5), **dict.fromkeys('P', 8.6), **dict.fromkeys('RS', 8.7), **dict.fromkeys('BTZ', 8.8), **dict.fromkeys('K', 9.1), **dict.fromkeys('X', 9.3), **dict.fromkeys('Y', 9.4), **dict.fromkeys('ADV', 9.7), **dict.fromkeys('U', 9.9), **dict.fromkeys('CHN', 10.0), **dict.fromkeys('G', 10.1), **dict.fromkeys('OQ', 10.4), **dict.fromkeys('w', 11.3), **dict.fromkeys('…', 11.4), **dict.fromkeys('m', 12.1), **dict.fromkeys('M', 12.2), **dict.fromkeys('W', 13.6), **dict.fromkeys('℃', 15.9), **dict.fromkeys('㎡', 17.7), **dict.fromkeys('㎥', 17.9)}


def _px(s, k=1.0):
    """14px 글자의 너비(k=글자 비율)."""
    w = 0
    for ch in s:
        w += _PX.get(ch) or (12.2 if ord(ch) >= 0x1100 else 4 if ch in ".,:;'|!·°" else 6)
    return w * k


def _lines(txt, room, z=1.0):
    n = 0
    for part in txt.split("\n"):
        x, k = 0, 1
        for word in part.split():
            p = _px(word, z)
            if x and x + 3.6 + p > room:
                k, x = k + 1, 0
            x += p + (3.6 if x else 0)
            if x > room:                       # 칸보다 긴 낱말
                k += int(x // room)
                x = x % room
        n += k
    return max(n, 1)


# 줄바꿈 자리: 1단계는 '(' 앞과 '·' '/' 뒤, 2단계는 '~' '+' 뒤까지
_BRK = {1: r"(?<=[^\s(])(?=\()|(?<=[·/])(?=\S)", 2: r"(?<=[^\s(])(?=\()|(?<=[·/~+])(?=\S)|(?<=\d-)(?=\d)"}


def _words(s, brk):
    return re.sub(_BRK[brk], " ", s) if brk else s


def fit_cols(t, z=1.0, pad=FIT_PAD, brk=0):
    """(표 그대로 되는지, 칸 너비 %, 가장 높은 줄, 평균 줄 수). 칸 합치기가 있는 표는 None."""
    rows = []
    for tr in t.find_all("tr"):
        cs = tr.find_all(["th", "td"], recursive=False)
        if any(int(c.get("colspan") or 1) > 1 or int(c.get("rowspan") or 1) > 1 for c in cs):
            return None
        rows.append(["\n".join(re.sub(r"\s+", " ", _words(x, brk)).strip() for x in _br_text(c).split("\n")).strip() for c in cs])
    rows = [r for r in rows if r]
    n = len(rows[0]) if rows else 0
    if n < 2 or any(len(r) != n for r in rows):
        return None
    need = [max(max((_px(w, z) for w in r[i].split()), default=0) for r in rows) + pad for i in range(n)]
    need = [max(x, 34) for x in need]
    full = [max(max(_px(p, z) for p in r[i].split("\n")) for r in rows) + pad for i in range(n)]
    ok = sum(need) <= FIT_W
    w = need[:] if ok else [x * FIT_W / sum(need) for x in need]
    left = FIT_W - sum(w)
    while left >= 4:                            # 남는 너비는 줄이 가장 많이 줄어드는 칸에
        def cost(ws):                            # 줄이 가장 높은 칸 + 짧은 글('연 700만 원')이 세 줄로 쪼개지는 칸 (2026-12-23 F10)
            c = 0
            for r in rows:
                L = [_lines(r[i], ws[i] - pad, z) for i in range(n)]
                c += max(L) ** 2 + sum(3 * (L[i] - 2) for i in range(n) if L[i] > 2 and len(r[i]) <= 15)
            return c
        base, best, bi = cost(w), None, None
        for i in range(n):
            for step in (8, 24, 48):
                if step > left or w[i] >= full[i]:
                    continue
                ws = w[:]
                ws[i] += step
                g = (base - cost(ws)) / step
                if g > 0 and (best is None or g > best):
                    best, bi, bs = g, i, step
        if bi is None:
            break
        w[bi] += bs
        left -= bs
    tot = sum(w) + max(left, 0)
    share = max(left, 0) / n
    w = [x + share for x in w]
    hs = [max(_lines(r[i], w[i] - pad, z) for i in range(n)) for r in rows]
    av = sum(hs) / len(hs)
    if n > 2 and (max(hs) > 6 or av > 3.6):
        ok = False
    if n == 2:
        ok = True
    pc = [round(x / tot * 100, 1) for x in w]
    pc[-1] = round(100 - sum(pc[:-1]), 1)
    return ok, pc, max(hs), av


def _br_text(c):
    return "".join("\n" if getattr(x, "name", None) == "br" else str(x) if isinstance(x, NavigableString) and not isinstance(x, Comment) else "" for x in c.descendants)


def _wbr(t, brk=1):
    """칸 안 글의 '(' 앞과 '·' '/' 뒤에 줄바꿈 자리를 넣는다(글자는 그대로)."""
    for x in list(t.find_all(string=True)):
        if isinstance(x, Comment) or not re.search(_BRK[brk], x):
            continue
        # 전화번호는 가운데서 끊지 않는다 (2026-12-23)
        tel = re.sub(r"\b0\d{1,2}-\d{3,4}-\d{4}\b", lambda m: m.group(0).replace("-", "\ue000"), str(x))
        parts = [q.replace("\ue000", "-") for q in re.split(_BRK[brk], tel)]
        new = []
        for k, q in enumerate(parts):
            if k:
                w = BeautifulSoup('<wbr class="b-w"/>', "html.parser").wbr
                new.append(w.extract())
            new.append(NavigableString(q))
        for q in new:
            x.insert_before(q)
        x.extract()


def _js_filled(t):
    """계산 결과처럼 화면에서 내용이 바뀌는 표: 너비를 미리 정하지 않는다."""
    if t.find(lambda x: x.name in ("tbody", "td", "tr", "span", "b", "strong") and x.get("id")):
        return True
    return not (t.find("tbody") or t).find("td")


def _label_tables(root, blog=False):
    for t in root.find_all("table"):
        if t.find_parent(class_="wt"): continue      # 2026-12-29 R33 이동 시간표는 휴대폰에서도 표 그대로
        for g in t.find_all("colgroup", class_="b-cg"):
            g.decompose()
        cls = [c for c in (t.get("class") or []) if c not in ("b-stack", "b-stack2", "b-tight", "b-tiny", "b-auto", "b-h2", "b-txt")]
        head = t.find("thead")
        hr = head.find("tr") if head else None
        names = [_text(c) for c in hr.find_all(["th", "td"])] if hr else []
        fit = None if _js_filled(t) or t.find("colgroup") else fit_cols(t)
        stack, size = False, ""
        for w in t.find_all("wbr", class_="b-w"):
            w.decompose()
        t.smooth()
        if fit:
            if not fit[0]:
                for z, pad, brk, nm in ((1, FIT_PAD, 1, ""), (13 / 14, 11, 0, "b-tight"), (13 / 14, 11, 1, "b-tight"), (12 / 14, 7, 1, "b-tiny"),
                                        (13 / 14, 11, 2, "b-tight"), (12 / 14, 7, 2, "b-tiny")):
                    if nm == "b-tiny" and len(names) < 4:      # 12px는 칸이 많은 표에만
                        continue
                    f2 = fit_cols(t, z, pad, brk)
                    if f2 and f2[0]:
                        fit, size = f2, nm
                        if brk:
                            _wbr(t, brk)
                        break
            stack = not fit[0] and len(names) > 2
            g = BeautifulSoup("<colgroup class=\"b-cg\">" + "".join(f'<col style="width:{x:g}%">' for x in fit[1]) + "</colgroup>", "html.parser").colgroup
            if t.caption:
                t.caption.insert_after(g)
            else:
                t.insert(0, g)
        elif len(names) >= 2:
            if _js_filled(t):                               # 화면에서 채우는 숫자표: 작은 글자로 표 그대로(칸 너비는 브라우저가)
                size = "b-tiny b-auto" if len(names) >= 4 else ""
                if len(names) > 1 and names[1] == "월 세전":      # 연봉표: 휴대폰에서는 연봉÷12인 '월 세전' 칸을 접어 한 화면에
                    size += " b-h2"
                if size and head:
                    _wbr(head, 2)
            else:
                stack = len(names) >= 4
        tdlong = max((len(_text(c)) for c in t.find_all("td")), default=0)
        cls += (["b-stack"] if stack else []) + size.split() + (["b-txt"] if tdlong > 14 else [])
        if cls:
            t["class"] = cls
        elif t.has_attr("class"):
            del t["class"]
        if len(names) < 2:
            continue
        for tr in (t.find("tbody") or t).find_all("tr", recursive=False):
            for i, c in enumerate(tr.find_all(["th", "td"], recursive=False)):
                if c.name == "td" and i < len(names) and names[i] and not c.get("data-label"):
                    c["data-label"] = names[i]


def _number(h2, n):
    if h2.find(class_="b-num"):
        return
    span = BeautifulSoup(f'<span class="b-num" aria-hidden="true">{n}</span>', "html.parser").span
    h2.insert(0, span)


def _group(soup, root, number=True):
    """root 바로 아래 자식들을 h2 기준으로 카드에 담습니다."""
    kids = [c for c in list(root.children) if not (isinstance(c, NavigableString) and not isinstance(c, Comment) and not c.strip())]
    cards, cur = [], None
    for c in kids:
        name = getattr(c, "name", None)
        # 요약 상자는 카드 밖에 따로 둡니다
        cls = (c.get("class") or []) if name else []
        if name and ("at-answer" in cls or "vx-hero" in cls):
            cards.append(("solo", c))
            cur = None
            continue
        if name == "section" and "vx-sec" in cls:
            t = c.find("p", class_="vx-title")
            if t is not None:
                t.name = "h2"
        if name == "details" and "at-embed-f" in cls:      # 2026-12-23 T3: 앞 카드(함께 보면 좋은 …)와 따로 둔다
            cur = [c]
            cards.append(("card", cur))
            continue
        starts = name == "h2" or (name == "section" and "vx-sec" in cls and c.find("h2", class_="vx-title") is not None)
        if starts or cur is None:
            cur = []
            cards.append(("card", cur))
        cur.append(c)
    for c in kids:
        c.extract()
    n = 0
    for kind, item in cards:
        if kind == "solo":
            item["class"] = (item.get("class") or []) + ["b-sum"]
            root.append(item)
            continue
        sec = soup.new_tag("section")
        sec["class"] = ["b-card"]
        if not any(getattr(x, "name", None) for x in item):
            for x in item:
                root.append(x)
            continue
        h2 = next((x for x in item if getattr(x, "name", None) == "h2"), None)
        if h2 is None:
            h2 = next((x.find("h2", class_="vx-title") for x in item if getattr(x, "name", None) == "section" and x.find("h2", class_="vx-title")), None)
        if h2 is not None:
            title = _text(h2)
            if number and not any(k in title for k in NO_NUM):
                n += 1
                _number(h2, n)
            sec["id"] = f"b-s{len(root.find_all('section', class_='b-card', recursive=False)) + 1}"
        for x in item:
            sec.append(x)
        root.append(sec)


def _mark_blocks(root):
    """이미 블록으로 나뉜 맛집 페이지: 바로 아래 블록에 카드 표시만."""
    i = 0
    for c in root.find_all(recursive=False):
        if c.name in ("div", "section", "article", "aside", "details", "figure"):
            cls = c.get("class") or []
            if "b-card" not in cls:
                c["class"] = cls + ["b-card"]
            if not c.get("id") and c.find("h2"):
                i += 1
                c["id"] = f"b-s{i}"


def _toc(root):
    out = []
    for sec in root.find_all(class_="b-card"):
        h2 = sec.find("h2")
        if not h2 or not sec.get("id"):
            continue
        ht = h2.find(class_="b-ht")
        if ht is not None:
            t = "".join(x for x in ht.find_all(string=True, recursive=False)).strip() or ht.get_text(" ", strip=True)
        else:
            t = h2.get_text(" ", strip=True)
            num = h2.find(class_="b-num")
            if num:
                t = t[len(num.get_text()):].strip()
        if re.search(r"관련 가이드|함께 보면 좋은|함께 보기|다른 계산기", t) and not root.find(class_="vx-hero"):      # 화면에서 빼는 목록 카드(hub_v2)는 목차에도 넣지 않는다
            continue
        out.append((sec["id"], re.sub(r"\s+", " ", t)))
    return out


_HSPLIT = re.compile(r"^(.{4,}?)\s*(?:\(([^()]{2,})\)|\s[—–]\s(.{2,}))\s*$")
_OPS = re.compile(r"\s+([×÷+−\-])\s+")
_PAREN = re.compile(r"([가-힣%])\((?=[가-힣])")


def _tidy_heads(soup):
    """소제목: 괄호·줄표 뒤 설명은 작은 둘째 줄로, 번호 옆 글자는 한 덩어리로."""
    for h in soup.find_all("h2"):
        if h.find(class_="b-ht"):
            continue
        num = h.find(class_="b-num")
        if num is not None:
            num.extract()
        kids = list(h.contents)
        only_text = all(isinstance(k, NavigableString) for k in kids)
        span = soup.new_tag("span")
        span["class"] = ["b-ht"]
        text = re.sub(r"\s+", " ", h.get_text()).strip()
        m = _HSPLIT.match(text) if only_text else None
        for k in kids:
            k.extract()
        if m:
            span.append(m.group(1).strip())
            sub = soup.new_tag("span")
            sub["class"] = ["b-hsub"]
            sub.append((m.group(2) or m.group(3)).strip())
            span.append(sub)
        else:
            for k in kids:
                span.append(k)
        if num is not None:
            h.append(num)
        h.append(span)


def _tidy_formula(soup):
    """계산식: 줄마다 이름과 식을 나누고, 식은 연산자 앞뒤에서 줄이 바뀌지 않게."""
    for f in soup.find_all(class_="at-formula"):
        if f.find(class_="f-row"):
            continue
        lines, cur = [], []
        for k in list(f.contents):
            if getattr(k, "name", None) == "br":
                lines.append(cur)
                cur = []
            else:
                cur.append(k)
        lines.append(cur)
        for k in list(f.contents):
            k.extract()
        split = []
        for ln in lines:
            if ln and all(isinstance(k, NavigableString) for k in ln):
                txt = re.sub(r"\s+", " ", "".join(str(k) for k in ln)).strip()
                parts = [x for x in re.split(r"\s·\s", txt) if x]
                if len(parts) > 1 and all("=" in x for x in parts):
                    split.extend([[NavigableString(x)] for x in parts])
                    continue
            split.append(ln)
        lines = split
        for ln in lines:
            ln = [k for k in ln if not (isinstance(k, NavigableString) and not k.strip())]
            if not ln:
                continue
            row = soup.new_tag("div")
            row["class"] = ["f-row"]
            if getattr(ln[0], "name", None) == "small":
                row["class"] = ["f-row", "f-note"]
            label = None
            if getattr(ln[0], "name", None) == "b":
                label = ln.pop(0)
            elif all(isinstance(k, NavigableString) for k in ln):
                txt = re.sub(r"\s+", " ", "".join(str(k) for k in ln)).strip()
                if ":" in txt.split("=")[0]:
                    k_, v_ = txt.split(":", 1)
                elif "=" in txt:
                    k_, v_ = txt.split("=", 1)
                    v_ = "= " + v_.strip()
                else:
                    k_, v_ = "", txt
                ln = [NavigableString(v_.strip())]
                if k_.strip():
                    label = soup.new_tag("b")
                    label.append(k_.strip())
            if label is not None:
                ks = soup.new_tag("span")
                ks["class"] = ["f-k"]
                ks.append(label.get_text())
                row.append(ks)
            vs = soup.new_tag("span")
            vs["class"] = ["f-v"]
            for k in ln:
                if isinstance(k, NavigableString):
                    k = NavigableString(_OPS.sub(lambda m: "\u00a0" + m.group(1) + "\u00a0", str(k)).strip(" "))
                vs.append(k)
            row.append(vs)
            f.append(row)


_FIXES = [
    (_PAREN, r"\1 ("),                                   # 375,000원(이자만) → 375,000원 (이자만)
    (re.compile(r"(\d)박(\d)일"), r"\1박 \2일"),          # 2박3일 → 2박 3일
    (re.compile(r"(\d)(만|천|억)원"), r"\1\2 원"),          # 200만원 → 200만 원
    (re.compile(r"(\d)(만|억)(\d)"), r"\1\2 \3"),          # 1억5천 → 1억 5천
]


def _tidy_text(soup):
    """띄어쓰기 맞춤법: 괄호 앞, 'N박 N일', 'N만 원' 등."""
    for t in soup.find_all(string=True):
        if isinstance(t, Comment) or t.parent is None or t.parent.name in ("script", "style", "code", "textarea", "pre"):
            continue
        new = str(t)
        for rx, rep in _FIXES:
            new = rx.sub(rep, new)
        if new != str(t):
            t.replace_with(NavigableString(new))


def tidy_spacing(s):
    """모든 페이지 본문(상단·하단 공통 영역 제외)에 띄어쓰기 정리를 적용합니다."""
    if TOP not in s or BOT not in s:
        return s
    a = s.index(TOP) + len(TOP)
    b = s.index(BOT, a)
    region = s[a:b]
    if not any(rx.search(region) for rx, _ in _FIXES):
        return s
    soup = BeautifulSoup(region, "html.parser")
    _tidy_text(soup)
    return s[:a] + str(soup) + s[b:]


def _chips(soup, toc):
    """블로그형: 요약 상자 바로 아래 목차 칩(휴대폰에서 가로로 밀어 보기)."""
    for old in soup.find_all("nav", class_="b-chips"):
        old.decompose()
    if len(toc) < 3:
        return
    li = "".join(f'<a href="#{i}">{html.escape(t)}</a>' for i, t in toc)
    nav = BeautifulSoup(f'<nav class="b-chips" aria-label="이 글의 목차">{li}</nav>', "html.parser").nav
    anchor = soup.find(class_="b-sum")
    if anchor is not None:
        anchor.insert_after(nav)
    else:
        first = soup.find(class_="b-card")
        if first is not None:
            first.insert_before(nav)


def tables_only(s):
    """카드형이 아닌 쪽(연수구 등): 표의 칸 너비만 맞춘다."""
    a, b = s.find(TOP), s.find(BOT)
    if a < 0 or b < a:
        return s
    a += len(TOP)
    soup = BeautifulSoup(s[a:b], "html.parser")
    _label_tables(soup)
    return s[:a] + str(soup) + s[b:]


def apply(s, blog=False, post=None, chips=False):
    if TOP not in s or BOT not in s:
        return s
    a = s.index(TOP) + len(TOP)
    b = s.index(BOT, a)
    region = s[a:b]
    soup = BeautifulSoup(region, "html.parser")
    for sec in soup.find_all("section", class_="b-card"):
        if not sec.find(True):
            sec.unwrap()
    root = soup
    prose = soup.find(class_="at-prose")
    if prose is not None and not prose.find(class_="b-card", recursive=False):
        _group(soup, prose)
    for m in soup.find_all("main"):
        if m.find(class_="at-prose") is not None or m.find("main") is not None:
            continue
        if not m.find(class_="b-card"):
            if m.find("h2", recursive=False):
                _group(soup, m)
            else:
                _mark_blocks(m)
    _tidy_text(soup)                 # 2026-12-23 F10: 띄어쓰기를 먼저 맞추고 칸 너비를 잰다('375,000원(이자만)'을 한 낱말로 재던 문제)
    _label_tables(soup, blog)
    _tidy_heads(soup)
    _tidy_formula(soup)
    _tidy_text(soup)
    toc = _toc(root)
    if blog or (chips and len(toc) >= 4):      # 2026-12-23 F1: 긴 글 모두에 목차 칩
        _chips(soup, toc)
    else:
        for old in soup.find_all("nav", class_="b-chips"):
            old.decompose()
    if post:
        post(soup)
    region = str(soup)
    s = s[:a] + region + s[b:]
    # 사이드바 끝 목차 (PC)
    s = re.sub(r'\s*<section class="at-box b-toc".*?</section><!-- /b-toc -->', "", s, flags=re.S)
    if len(toc) >= 3:
        li = "".join(f'<li><a href="#{i}">{html.escape(t)}</a></li>' for i, t in toc)
        box = f'<section class="at-box b-toc" aria-label="목차"><div class="at-box-head"><p>이 글의 목차</p></div><ol>{li}</ol></section><!-- /b-toc -->'
        k = s.find('<aside class="at-side"')
        if k >= 0:
            e = s.find(">", k) + 1               # 2026-12-23 F11: PC 옆 칸은 목차가 먼저
            s = s[:e] + "\n" + box + s[e:]
    if '<body class="b"' not in s:
        s = re.sub(r"<body(?![^>]*class=)([^>]*)>", r'<body class="b"\1>', s, count=1)
    return s
