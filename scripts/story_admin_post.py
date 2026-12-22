# -*- coding: utf-8 -*-
"""운영자 추천 여행 이야기 올리기 (2026-12-19 대표 지시)
scripts/story_admin/*.json 을 '어라운드툴 운영자' 이름으로 stories 표에 넣거나 고친다(같은 slug → 같은 id, 다시 돌려도 한 글).
비밀값: SUPABASE_URL · SUPABASE_SECRET_KEY (GitHub secrets). 공개 로그에는 글 id·결과 코드만 찍는다."""
import glob, hashlib, json, os, string, urllib.request
from story_gate import held

B = os.environ["SUPABASE_URL"].rstrip("/")
B = B[:-len("/rest/v1")] if B.endswith("/rest/v1") else B
K = os.environ["SUPABASE_SECRET_KEY"]
H = {"apikey": K, "Authorization": "Bearer " + K, "Content-Type": "application/json"}
AUTHOR = "어라운드툴 운영자"
AL = string.ascii_letters + string.digits


def req(method, path, body=None, extra=None):
    r = urllib.request.Request(B + path, data=json.dumps(body).encode() if body is not None else None, method=method, headers={**H, **(extra or {})})
    try:
        with urllib.request.urlopen(r, timeout=30) as f:
            return f.status, f.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def sid(slug):
    n = int(hashlib.sha256(("story-admin:" + slug).encode()).hexdigest(), 16)
    return "".join(AL[(n >> (6 * i)) % len(AL)] for i in range(8))


st, raw = req("GET", "/auth/v1/admin/users?page=1&per_page=500")
users = json.loads(raw).get("users", []) if st == 200 else []
admins = sorted([u for u in users if (u.get("app_metadata") or {}).get("story_admin")], key=lambda u: u.get("created_at") or "")
if not admins:
    raise SystemExit("관리자 계정을 찾지 못했어요")
uid = admins[0]["id"]

HOLD = held()   # K링크에 없는 장소가 있는 글은 올리지 않는다(이미 올라간 글은 그대로 두고 고치지 않음)
for fn in sorted(glob.glob("scripts/story_admin/*.json")):
    d = json.load(open(fn, encoding="utf-8"))
    if d.get("skip"):
        continue
    if d["slug"] in HOLD:
        print(f"{d['slug']} → 보류: " + " / ".join(HOLD[d["slug"]]))
        continue
    row = {"id": sid(d["slug"]), "user_id": uid, "author": AUTHOR, "author_pic": None, "title": d["title"][:60], "region": d.get("region"),
           "body": d["body"][:8000], "photos": d.get("photos", [])[:8], "status": d.get("status", "public")}
    st, _ = req("POST", "/rest/v1/stories?on_conflict=id", row, {"Prefer": "resolution=merge-duplicates,return=minimal"})
    print(f"{d['slug']} → https://www.aroundtool.com/story/?id={row['id']} : {st}")
if HOLD:
    raise SystemExit(f"보류 {len(HOLD)}편 — K링크에 장소를 먼저 넣고 다시 올려 주세요")
