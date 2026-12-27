#!/usr/bin/env python3
"""오늘 구글에 색인 요청할 글 5개 고르기 (2026-12-26 대표 "매일 골라서 줘, 지금 보고판에 주는 건 매일 똑같아").
고르는 법: 요청함에 체크된 글과 최근 21일 안에 이미 드린 글을 빼고, 구글 URL 검사로 상태를 확인한 뒤 두 가지만 드린다(여행 글 먼저).
          A 고친 글인데 구글은 고치기 전 것만 읽은 글 2개 · B 구글이 한 번도 읽지 않은 글 3개 (모자라면 서로 채운다).
          구글이 읽고도 싣지 않았고 그 뒤로 고치지 않은 글은 드리지 않는다. 다시 요청해도 달라질 것이 없다(12-18에 읽힌 계산기들이 그랬다).
쓰기: python3 pick_index.py --sheet 색인요청.json --days days목록.txt --day 2026-12-27 --out picked.json [--repo Jaeyeol8712/Transtool] [--no-ask]
  --days: 일일업무보고판 db_list(collection 'days', as_file true) 로 받은 파일. 이미 드린 주소를 여기서 읽는다.
답: picked.json = {"urls": [...], "names": [...], "kinds": ["고친 글"|"처음 읽힐 글"], "left": 남은 수, "checked": 구글에 확인했는지, "skipped": 요청해도 소용없어 뺀 수}
"""
import argparse, base64, datetime as dt, html, json, os, re, subprocess, sys, tempfile, time

SINCE = '2026-12-26'   # 이날 전 보고판은 날마다 같은 주소라 '드린 것'으로 치지 않는다
W = 'https://www.aroundtool.com/'

DEC = """const c=require('crypto'),fs=require('fs');const [,,a,k]=process.argv;const j=JSON.parse(fs.readFileSync(a));
const key=c.privateDecrypt({key:fs.readFileSync(k),padding:c.constants.RSA_PKCS1_OAEP_PADDING,oaepHash:'sha256'},Buffer.from(j.k,'base64'));
const d=c.createDecipheriv('aes-256-gcm',key,Buffer.from(j.iv,'base64'));d.setAuthTag(Buffer.from(j.t,'base64'));
process.stdout.write(Buffer.concat([d.update(Buffer.from(j.d,'base64')),d.final()]));"""


def run(*c, **k):
    return subprocess.run(c, capture_output=True, text=True, check=True, **k).stdout


def ask(files, repo, kw=()):
    """구글 URL 검사. 답은 이 자리에서 만든 열쇠로만 열린다. 열쇠는 끝나면 지워진다."""
    url = f'https://github.com/{repo}.git'
    tip = lambda: (run('git', 'ls-remote', url, 'gsc-ask').split() or [''])[0]
    with tempfile.TemporaryDirectory() as t:
        k = os.path.join(t, 'k.pem')
        run('openssl', 'genpkey', '-algorithm', 'RSA', '-pkeyopt', 'rsa_keygen_bits:3072', '-out', k)
        der = subprocess.run(['openssl', 'pkey', '-in', k, '-pubout', '-outform', 'DER'], capture_output=True, check=True).stdout
        old = tip()
        run('gh', 'workflow', 'run', 'gsc-ask.yml', '-R', repo, '--ref', 'main', '-f', 'u=' + ','.join(files), '-f', 'kw=' + ','.join(kw), '-f', 'pub=' + base64.b64encode(der).decode())
        for _ in range(84):
            time.sleep(5)
            if tip() not in ('', old):
                break
        else:
            raise RuntimeError('7분 안에 답이 오지 않음')
        g = os.path.join(t, 'g')
        run('git', 'clone', '-q', '--depth', '1', '-b', 'gsc-ask', url, g)
        js = os.path.join(t, 'd.js')
        open(js, 'w').write(DEC)
        return json.loads(run('node', js, os.path.join(g, 'answer.json'), k))['rows']


def given(path, day):
    """보고판 days 문서에서 최근 21일 안에 드린 주소"""
    out, lo = set(), max(SINCE, (dt.date.fromisoformat(day) - dt.timedelta(21)).isoformat())
    for line in open(path, encoding='utf-8'):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        v = d.get('data', d) if isinstance(d, dict) else {}
        if isinstance(v, dict) and lo <= str(v.get('day', '')) < day:
            out |= set((v.get('index') or {}).get('urls', []))
    return out


def title(site, f):
    try:
        m = re.search(r'<title>(.*?)</title>', open(os.path.join(site, f), encoding='utf-8').read(20000), re.S)
        return html.unescape(m.group(1)).split('|')[0].strip()
    except (OSError, AttributeError, TypeError):
        return f


def main():
    a = argparse.ArgumentParser()
    a.add_argument('--sheet', required=True); a.add_argument('--days'); a.add_argument('--day', required=True)
    a.add_argument('--out', required=True); a.add_argument('--site', default=''); a.add_argument('--n', type=int, default=5)
    a.add_argument('--repo', default='Jaeyeol8712/Transtool'); a.add_argument('--no-ask', action='store_true')
    a = a.parse_args()
    v = json.load(open(a.sheet, encoding='utf-8')).get('values', [])[1:]
    done = given(a.days, a.day) if a.days else set()
    rows, seen = [], set()
    ticked = {r[1] for r in v if len(r) > 5 and r[5].strip().upper() == 'TRUE'}
    boost = {}
    for r in v:   # 같은 글을 여러 번 고쳤으면 마지막 날
        if len(r) > 3 and re.match(r"'?\d{4}-\d\d-\d\d", r[3]):
            boost[r[1]] = max(boost.get(r[1], ''), r[3].strip("' ")[:10])
    for i, r in enumerate(v):
        if len(r) < 3 or not r[1].startswith(W) or r[1] in ticked | done | seen:
            continue
        seen.add(r[1])
        f = r[1][len(W):]
        if a.site and (not os.path.exists(os.path.join(a.site, f)) or re.search(r'name="(?:robots|googlebot)"[^>]*noindex', open(os.path.join(a.site, f), encoding='utf-8').read(9000))):
            continue
        rows.append({'f': f, 'boost': boost.get(r[1], ''), 'k': (0 if f.startswith('travel-') else 2 if f.startswith('shop-') else 1, i)})
    rows.sort(key=lambda x: x['k'])
    st, checked = {}, False
    if rows and not a.no_ask:
        try:
            st = ask([x['f'] for x in rows[:160]], a.repo)
            checked = sum(1 for s in st.values() if 'v' in s) * 2 > len(st)
            err = [s['error'] for s in st.values() if 'error' in s]
            if err:
                print('못 받은 것', len(err), err[0], file=sys.stderr)
        except Exception as e:   # 구글에 못 물어도 날마다 다른 주소는 드린다
            print('구글 확인 실패:', str(e)[:200], file=sys.stderr)

    def kind(x):
        s = st.get(x['f']) or {}
        if 'v' not in s:   # 구글에 못 물은 글은 보강일로만 나눈다
            return 'A' if x['boost'] else 'B'
        if not s['c']:
            return 'B'
        if s['v'] == 'PASS':   # 이미 실린 글은 건드리지 않는다. 11-11 뒤에 다시 읽힌 글은 거의 다 빠졌다(12-26 확인)
            return ''
        return 'A' if x['boost'] > s['c'] else ''
    A = [x for x in rows if kind(x) == 'A']
    if checked:   # 아직 안 실린 글 먼저, 이미 실렸고 고친 내용만 모르는 글은 뒤로
        A.sort(key=lambda x: ((st.get(x['f']) or {}).get('v') == 'PASS', x['k']))
    B = [x for x in rows if kind(x) == 'B']
    na = min(len(A), max(2, a.n - len(B)))
    ok = A + B
    p = A[:na] + B[:a.n - na]
    r = {'urls': [W + x['f'] for x in p], 'names': [title(a.site, x['f']) for x in p], 'kinds': ['고친 글' if x in A else '처음 읽힐 글' for x in p], 'left': len(ok) - len(p), 'checked': checked, 'skipped': len(rows) - len(ok)}
    json.dump(r, open(a.out, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(st, open(a.out + '.state', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(r, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()
