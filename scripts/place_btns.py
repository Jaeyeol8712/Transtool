# -*- coding: utf-8 -*-
"""2026-12-23 대표 컨펌 U5: 전화번호는 누르면 걸리고, 가게는 누르면 지도가 열린다.

- 맛집 기록의 가게마다 이름·위치 줄 아래에 '지도에서 보기'·'전화하기' 버튼
- 글 속 '가게 이름 (주소, …)' 뒤에는 작은 '지도' 단추, 전화번호는 어디에 있든 누르면 걸리게
- 여러 번 돌려도 결과가 같다(먼저 걷어 내고 다시 넣는다)
"""
import re
from urllib.parse import quote
from bs4 import Comment, NavigableString

TEL = re.compile(r"(?<![\d-])((?:02|0[3-6][1-5]|0[17]0|080|050\d)-\d{3,4}-\d{4}|1[568]\d{2}-\d{4})(?![\d-])")
ADDR = re.compile(r"^\s*\(([^()<]*?(?:로|길)\s?\d[^()]*)\)")
CITY = re.compile(r"^(?:서울|부산|대구|인천|광주|대전|울산|세종|경기|강원|충북|충남|전북|전남|경북|경남|제주)?\s*[가-힣]{1,4}(?:시|군|구)(?:\s[가-힣]{1,4}구)?(?=\s|$)")


def _map(q):
    return "https://map.naver.com/p/search/" + quote(q)


def _tag(soup, name, cls, **kw):
    t = soup.new_tag(name)
    t["class"] = [cls]
    for k, v in kw.items():
        t[k.rstrip("_")] = v
    return t


def clean(soup):
    for c in list(soup.find_all(string=lambda x: isinstance(x, Comment) and x.strip() in ("at:auto", "/at:auto"))):
        n = c.find_next_sibling()
        p = c.find_previous_sibling()
        if (n is not None and "at-acts" in (n.get("class") or [])) or (p is not None and "at-acts" in (p.get("class") or [])):
            c.extract()
    for x in soup.find_all("p", class_="at-acts"):
        x.decompose()
    # 2026-12-29 R35 '걸어서 갈 볼거리' 줄(at:walk)이 단추와 끝 표시 사이에 끼어, 만들 때마다 끝 표시(/at:auto)가 하나씩 늘던 것. 줄은 지우지 않는다
    op = 0
    for c in list(soup.find_all(string=lambda x: isinstance(x, Comment) and x.strip() in ("at:auto", "/at:auto"))):
        if c.strip() == "at:auto":
            op += 1
        elif op:
            op -= 1
        else:
            c.extract()      # 짝이 없는 끝 표시
    for x in soup.find_all("a", class_="at-mapi"):
        x.decompose()
    for x in soup.find_all("a", class_="at-tel"):
        x.unwrap()
    soup.smooth()


def run(soup, city="", klink=None):
    """city: 글 속 가게를 지도에서 찾을 때 앞에 붙일 지역 이름(아산·부산 …)
    klink: 가게 이름 → K링크 장소 id (2026-12-24 대표 지시: 맛집들도 K링크에 들어가게)"""
    clean(soup)
    # 1) 맛집 기록의 가게
    for meta in soup.find_all("p", class_="meta"):
        h = meta.find_previous_sibling("h2")
        if h is None or meta.find_parent(class_="wrap") is None:
            continue
        name = re.sub(r"\s+", " ", (h.find(class_="b-ht") or h).get_text(" ", strip=True)).strip()
        txt = meta.get_text(" ", strip=True)
        first = meta.find("span")
        m = CITY.match(first.get_text(" ", strip=True)) if first else None
        q = ((m.group(0) if m else city) + " " + re.sub(r"\s*\(.*?\)", "", name)).strip()
        box = _tag(soup, "p", "at-acts")
        a = _tag(soup, "a", "at-mapb", href=_map(q), target="_blank", rel="noopener nofollow")
        a.string = "지도에서 보기"
        a["data-nx"] = "map"
        box.append(a)
        t = TEL.search(txt)
        if t:
            b = _tag(soup, "a", "at-telb", href="tel:" + t.group(1).replace("-", ""))
            b.string = "전화하기"
            b["data-nx"] = "tel"
            box.append(b)
        k = klink(re.sub(r"\s+", "", (h.find(class_="b-ht") or h).get_text())) if klink else None
        if k:
            c = _tag(soup, "a", "at-klb", href="/klink/#" + k)
            c.string = "K링크에서 보기"
            c["data-nx"] = "klink"
            box.append(c)
        meta.insert_after(Comment(" at:auto "))
        meta.next_sibling.insert_after(box)
        box.insert_after(Comment(" /at:auto "))
    # 2) 글 속 '가게 이름 (주소 …)'
    for b in soup.find_all(["b", "strong"]):
        nx = b.next_sibling
        if not isinstance(nx, NavigableString) or isinstance(nx, Comment) or b.find_parent(["a", "td", "th", "h1", "h2", "h3"]):
            continue
        m = ADDR.match(str(nx))
        if not m or len(b.get_text()) > 24:
            continue
        a = _tag(soup, "a", "at-mapi", href=_map((city + " " + re.sub(r"\s*\(.*?\)", "", b.get_text(" ", strip=True))).strip()), target="_blank", rel="noopener nofollow")
        a["aria-label"] = b.get_text(" ", strip=True) + " 지도에서 보기"
        a["data-nx"] = "map"
        b.insert_after(a)


_SKIP = {"a", "script", "style", "button", "h1", "h2", "h3", "title", "textarea"}


def tel(s, foreign=False):
    """본문의 전화번호를 누르면 걸리게 (맨 마지막에 한 번: 명소 안내처럼 나중에 끼워 넣는 묶음까지)."""
    a, b = s.find("<!-- /at:top -->"), s.find("<!-- at:bottom -->")
    if a < 0 or b < a or not TEL.search(s[a:b]):
        return s
    out, skip = [], []
    for x in re.split(r"(<!--.*?-->|<[^>]+>)", s[a:b], flags=re.S):
        if x.startswith("<"):
            m = re.match(r"<(/?)([a-zA-Z0-9]+)", x)
            if m and m.group(2).lower() in _SKIP:
                if m.group(1):
                    if skip:
                        skip.pop()
                elif not x.endswith("/>"):
                    skip.append(1)
        elif not skip and x:
            x = TEL.sub(lambda m: m.group(1) if foreign and m.group(1)[0] != "1" else
                        f'<a class="at-tel" data-nx="tel" href="tel:{m.group(1).replace("-", "")}">{m.group(1)}</a>', x)
        out.append(x)
    return s[:a] + "".join(out) + s[b:]
