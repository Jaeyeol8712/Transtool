"""계산기 칸에 입히는 겉틀 (2026-12-30 대표 18:47 '이런 느낌으로 전체 변경, 계산기 부분만').
src/tools/*.html 은 그대로 두고, 빌드할 때 결과를 맨 위로, '이름 + 칸'을 한 줄로, 칸이 적으면 숫자판을 붙인다.
모양은 assets/site.css 의 .cu, 움직임은 assets/calc-ui.js. 글(이름·안내)은 하나도 바꾸지 않는다. 퍼가기(embed/)에는 입히지 않는다."""
import re
from bs4 import BeautifulSoup, NavigableString, Tag

DEC = re.compile(r"%|율|kg|㎏|cm|㎝|km|㎞|㎡|평|리터|\bL\b|\(L|mm|\(g|\(m\)|kWh|배|시간|도\b|℃|학점|환율|퍼센트")
TXT = {"character_counter", "spacing_checker", "spell_checker", "qr_generator", "lotto_generator", "job_fortune_teller", "sinnyeon_unse", "tojeong_bigyeol_2027", "holiday_leave_planner", "exchange_rate_calculator", "unit_converter", "percent_calculator", "pyeong_calculator"}


def px(t, size):
    """글자 폭 어림"""
    return sum(.95 if ord(c) > 0x2E80 else .32 if c in " .,:()" else .6 for c in t) * size


def keypad(labels):
    won = any(re.search(r"(?:^|[\s(,·])(?:만 ?)?원(?=[),]|$)", t) for t in labels)
    dec = any(DEC.search(t) for t in labels)
    side = ("+1만", "man") if won else ("00", "00") if dec else ("이전", "prev")
    k = [("7",), ("8",), ("9",), ("지우기", "clr", "o"), ("4",), ("5",), ("6",), (*side, "o"), ("1",), ("2",), ("3",),
         ("다음" if len(labels) > 1 else "계산", "next", "g"), (".", ".") if dec else ("00",), ("0",), ("⌫", "del")]
    name = {"del": "한 글자 지우기", ".": "소수점", "man": "1만 더하기"}
    b = "".join(f'<button type="button" data-k="{(x[1] if len(x) > 1 else x[0])}"' + (f' class="{x[2]}"' if len(x) > 2 else "") +
                (f' aria-label="{name[x[1]]}"' if len(x) > 1 and x[1] in name else "") + f">{x[0]}</button>" for x in k)
    return f'<div class="cu-k" role="group" aria-label="숫자판">{b}</div>'


def dress(slug, tool):
    """(클래스, 새 HTML)"""
    o = BeautifulSoup(tool, "html.parser")
    res = next((c for c in o.children if isinstance(c, Tag) and "result" in (c.get("class") or [])), None)
    if slug in TXT or res is None:
        return "cu cu-x", tool
    # 이름 + 칸 → 한 줄
    for lab in o.find_all("label"):
        el = lab.find_next_sibling()
        if not el or el.name not in ("input", "select") or not lab.get("for") or el.get("id") != lab["for"] or el.get("type") in ("checkbox", "radio", "hidden"):
            continue
        n = lab.next_sibling
        while isinstance(n, NavigableString) and not n.strip():
            n = n.next_sibling
        if n is not el:
            continue
        t = lab.get_text(" ", strip=True)
        opts = [x.get_text(strip=True) for x in el.find_all("option")] if el.name == "select" else []
        seg = 2 <= len(opts) <= 3 and sum(map(len, opts)) <= 15 and max(map(len, opts)) <= 6 and not el.get("onchange") and not el.get("multiple")
        won = re.search(r"(?:^|[\s(,·])(?:만 ?)?원(?=[),]|$)", t)
        body = max([px(x, 20) for x in opts] or [0]) + 22 if opts else px(el.get("placeholder") or "", 16)   # 360px 폭 휴대폰에서 이름과 칸이 한 줄에 들어가나
        lab_w = min(px(t, 16), 175)
        wide = len(t) > 14 or lab_w + 22 + 28 + body + (44 if "만" in t and won else 24 if won else 0) > 290
        long = body + 40 > 285
        first = next((x.get_text(strip=True) for x in el.find_all('option') if x.has_attr('selected')), opts[0] if opts else '')
        two = bool(opts) and not seg and px(first, 15) + 48 > 310   # 처음 보이는 이름이 길면 두 줄 자리를 미리 비운다(움직임은 calc-ui.js)
        row = o.new_tag("div", attrs={"class": "cu-r" + (" cu-w" if wide or seg else "") + (" cu-g" if seg else "") + (" cu-l" if long and not seg else "") + (" cu-t2" if two else "")})
        lab.insert_before(row)
        row.append(lab.extract()); row.append(el.extract())
        if seg:
            s = o.new_tag("div", attrs={"class": "cu-s", "data-for": el["id"], "aria-hidden": "true"})
            on = next((i for i, x in enumerate(el.find_all("option")) if x.has_attr("selected")), 0)
            for i, x in enumerate(opts):
                b = o.new_tag("button", attrs={"type": "button", "tabindex": "-1", **({"class": "on"} if i == on else {})}); b.string = x; s.append(b)
            row.append(s)
    inp = [x for x in o.find_all("input")]
    btn = [x for x in o.find_all("button") if not x.find_parent(class_="cu-s")]
    rows = [r for r in o.select(".cu-r") if r.find("input")]
    keys = 1 <= len(inp) <= 4 and all(x.get("type") == "number" for x in inp) and len(rows) == len(inp) and len(btn) == 1 and len(o.find_all("select")) <= 2 and not o.find("textarea")
    labels = [r.label.get_text(" ", strip=True) for r in rows]
    scripts = "".join(str(x.extract()) for x in o.find_all("script"))
    r = str(res.extract())
    rest = str(o).strip()
    return "cu" + (" cu-n" if keys else ""), f'<div class="cu-d">{r}</div>\n<div class="cu-f">\n{rest}\n</div>\n' + (keypad(labels) + "\n" if keys else "") + scripts
