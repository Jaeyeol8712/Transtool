#!/usr/bin/env python3
"""내부 기록 시트 ↔ 작업 폴더 (대표 지시 2026-12-23: 중요한 정보는 구글 시트로)

원본은 비공개 구글 시트 '어라운드툴 내부 기록'이다. 기록 탭의 열은 파일 | 구분 | 내용 이고, 한 줄이 기록 한 줄이다.
이 폴더(ops-tools 브랜치)에는 도구만 있다. 되살린 기록은 .gitignore 로 막혀 저장소에 올라가지 않는다.

받기    필요한 탭을 get_values(범위 "'<탭>'!A1:C", _save_result_to_file: true)로 받은 뒤
        python3 도구/sheet_sync.py pull <받은 파일> [<받은 파일> ...]
        → 일지/2026-12-23.md 같은 파일이 이 폴더에 되살아난다. precheck.py 도 이 상태에서 쓴다.
올리기  파일을 평소처럼 고친 뒤
        python3 도구/sheet_sync.py diff
        → append 는 append_values(범위 "'<탭>'!A1:C"), update 는 update_values 로 나온 그대로 올린다.
        올렸으면 그 탭을 다시 받아 pull 한다. 시트에 올라가지 않은 줄이 있으면 pull 이 덮어쓰지 않고 멈춘 뒤 그 줄을 보여 준다.
        (올리지 않고 버릴 때만 pull --force)
탭 보기  python3 도구/sheet_sync.py tabs

지킬 것: 시트에서 줄을 끼우거나 지우거나 정렬하지 않는다(줄 번호가 밀리면 다른 대화의 고침이 엉뚱한 줄에 들어간다).
더할 때는 맨 아래에 더한다. 구분 칸이 맞으면 pull 이 그 소제목 끝에 넣어 준다.
"""
import argparse, difflib, fnmatch, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEAD = ['파일', '구분', '내용']
TABS = [
    ('결정기록', ['결정기록.md']),
    ('할일', ['할일.md']),
    ('검토대장', ['검토대장.md', '도구/precheck_cases.txt']),
    ('업무판', ['UX/*.md']),
    ('브리핑·절차', ['브리핑.md', '절차_*.md']),
    ('일지', ['일지/*.md']),
    ('회의', ['회의/*.md']),
    ('역할', ['역할/*.md']),
    ('SEO자료', ['SEO자료/*.md', '데이터/*.md']),
    ('기획·설계', ['설계/*.md', '사업/*.md', '인스타/*.md', '조사/*.md', '콘텐츠/*.md', '템플릿/*.md', '디자인/*.md']),
]
H = re.compile(r'#{1,6}\s+(.*)')


def tab_of(name):
    for t, pats in TABS:
        if any(fnmatch.fnmatch(name, p) for p in pats):
            return t
    return None


def rows_of(name, text):
    """파일 한 개 → [파일, 구분, 내용] 줄. 빈 줄은 뺀다. 구분은 그 줄이 속한 소제목."""
    out, sec = [], ''
    for l in text.split('\n'):
        l = l.rstrip()
        if not l:
            continue
        m = H.match(l)
        if m:
            sec = re.sub(r'[*`]', '', m.group(1)).strip()[:80]
        out.append([name, sec, l])
    return out


def place(rows):
    """[(행, 구분, 내용)] → 소제목별로 자리를 잡은 [(행, 내용)]. 맨 아래에 더한 줄은 같은 소제목 끝으로 간다."""
    blocks = [['', []]]
    for n, sec, l in rows:
        if H.match(l):
            blocks.append([sec, [(n, l)]])
        elif sec == blocks[-1][0]:
            blocks[-1][1].append((n, l))
        else:
            b = next((b for b in reversed(blocks) if b[0] == sec), blocks[-1])
            b[1].append((n, l))
    return [x for b in blocks for x in b[1]]


def text_of(lines):
    out = []
    for l in lines:
        if out and H.match(l):
            out.append('')
        out.append(l)
    return '\n'.join(out) + '\n'


def values(path):
    raw = open(path, encoding='utf-8').read()
    d = json.loads(raw)
    if isinstance(d, list):
        d = json.loads(d[0]['text'])
    return d.get('range', ''), d.get('values', [])


def on_disk(out, tab):
    """이 폴더에 있는 그 탭의 파일들."""
    names = set()
    for d, ds, fs in os.walk(out):
        ds[:] = [x for x in ds if x != '.git']
        names |= {r for r in (os.path.relpath(os.path.join(d, f), out) for f in fs) if tab_of(r) == tab}
    return names


def unsent(out, tab, had, got):
    """이 폴더에서 새로 쓰거나 고쳤는데 방금 받은 시트에는 없는 줄."""
    res = []
    for name in sorted(set(had) | set(got) | on_disk(out, tab)):
        fp = os.path.join(out, name)
        if os.path.exists(fp):
            old, new = ({l for _, l in d.get(name, [])} for d in (had, got))
            res += [(name, r[2]) for r in rows_of(name, open(fp, encoding='utf-8').read()) if r[2] not in old and r[2] not in new]
    return res


def pull(files, out, force=False):
    n, state = 0, {}
    sp = os.path.join(out, '.sheet_state.json')
    old = json.load(open(sp, encoding='utf-8')) if os.path.exists(sp) else {}
    for p in files:
        rng, v = values(p)
        tab = rng.split('!')[0].strip("'")
        if tab not in dict(TABS):
            sys.exit(f'{p}: 기록 탭이 아닙니다 ({tab or "이름 없음"})')
        if not v or [c.strip() for c in v[0][:3]] != HEAD:
            sys.exit(f'{p}: 첫 줄이 {HEAD} 가 아닙니다')
        by = {}
        for i, r in enumerate(v[1:], 2):
            r = [str(c) for c in (r + ['', '', ''])[:3]]
            if r[0] and r[2]:
                if tab_of(r[0]) != tab or r[0].startswith('/') or '..' in r[0].split('/'):
                    sys.exit(f'{tab} 탭 {i}행: 파일 이름이 이 탭에 맞지 않습니다 ({r[0]})')
                by.setdefault(r[0], []).append((i, r[1], r[2]))
        by = {k: place(x) for k, x in by.items()}
        state[tab] = by
    # 모두 확인한 다음에 쓴다(중간에 멈추면 파일과 상태가 어긋난다)
    lost = [] if force else [x for tab, by in state.items() if tab in old for x in unsent(out, tab, old[tab], by)]
    if lost:
        print(f'멈춤: 시트에 아직 올라가지 않은 줄이 {len(lost)}개 있습니다. 파일은 그대로 두었습니다. diff 로 올린 뒤 다시 받으세요.')
        sys.exit('\n'.join(f'  {f}: {l[:120]}' for f, l in lost[:10]))
    for by in state.values():
        for name, ls in by.items():
            fp = os.path.join(out, name)
            os.makedirs(os.path.dirname(fp) or '.', exist_ok=True)
            open(fp, 'w', encoding='utf-8').write(text_of([l for _, l in ls]))
            n += 1
    old.update(state)
    json.dump(old, open(sp, 'w', encoding='utf-8'), ensure_ascii=False)
    print(f'탭 {len(files)}개에서 파일 {n}개를 되살렸습니다: {out}')


def diff(out):
    st = json.load(open(os.path.join(out, '.sheet_state.json'), encoding='utf-8'))
    res = {}
    for tab, had in st.items():
        names = set(had) | on_disk(out, tab)
        add, upd = [], []
        put = lambda i, row: upd.append({'range': f"'{tab}'!A{i}:C{i}", 'values': [row]})
        for name in sorted(names):
            fp, old = os.path.join(out, name), had.get(name, [])
            new = rows_of(name, open(fp, encoding='utf-8').read()) if os.path.exists(fp) else []
            sm = difflib.SequenceMatcher(None, [l for _, l in old], [r[2] for r in new], autojunk=False)
            for op, a, b, c, e in sm.get_opcodes():
                if op == 'equal':
                    continue
                k = min(b - a, e - c)
                for j in range(k):
                    put(old[a + j][0], new[c + j])
                for j in range(k, b - a):
                    put(old[a + j][0], ['', '', ''])
                add += new[c + k:e]
        if add or upd:
            res[tab] = {k: v for k, v in (('append', add), ('update', upd)) if v}
    print(json.dumps(res, ensure_ascii=False, indent=1) if res else '바뀐 줄 없음')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('cmd', choices=['pull', 'diff', 'tabs'])
    ap.add_argument('files', nargs='*')
    ap.add_argument('--out', default=ROOT)
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()
    if a.cmd == 'tabs':
        print('\n'.join(f'{t}: {", ".join(p)}' for t, p in TABS))
    elif a.cmd == 'pull':
        pull(a.files, a.out, a.force)
    else:
        diff(a.out)
