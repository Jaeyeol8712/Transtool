# -*- coding: utf-8 -*-
"""2026-12-23 대표 컨펌 F7: 목록의 작은 사진은 작은 파일로. /assets/photos/x.jpg → /assets/photos/t/x.jpg (가로 360px)
Pillow 가 없거나 만들지 못하면 원본 주소를 그대로 돌려준다."""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W = 360


def thumb(src):
    if not src or not src.startswith("/assets/photos/") or src.startswith("/assets/photos/t/"):
        return src
    name = os.path.splitext(os.path.basename(src))[0]
    a, out = os.path.join(ROOT, src.lstrip("/")), f"/assets/photos/t/{name}.jpg"
    b = os.path.join(ROOT, out.lstrip("/"))
    if os.path.exists(b) and os.path.exists(a) and os.path.getmtime(b) >= os.path.getmtime(a) - 1:
        return out
    if os.path.exists(b) and not os.path.exists(a):
        return src
    try:
        from PIL import Image
        os.makedirs(os.path.dirname(b), exist_ok=True)
        with Image.open(a) as im:
            im = im.convert("RGB")
            if im.width > W:
                im = im.resize((W, max(1, round(im.height * W / im.width))), Image.LANCZOS)
            im.save(b, quality=76, optimize=True, progressive=True)
        return out
    except Exception:
        return src


def head(src, w=720):
    """2026-12-25 F28: 여행 글 첫 화면 사진. /assets/head/x.webp (가로 720px). 공유 그림·목록 사진 고르기에 섞이지 않게 폴더를 따로 둔다"""
    name = os.path.splitext(os.path.basename(src))[0]
    a, out = os.path.join(ROOT, src.lstrip("/")), f"/assets/head/{name}.webp"
    b = os.path.join(ROOT, out.lstrip("/"))
    if os.path.exists(b):
        return out
    try:
        from PIL import Image
        os.makedirs(os.path.dirname(b), exist_ok=True)
        with Image.open(a) as im:
            im = im.convert("RGB")
            if im.width > w:
                im = im.resize((w, max(1, round(im.height * w / im.width))), Image.LANCZOS)
            im.save(b, 'WEBP', quality=60, method=6)
        return out
    except Exception:
        return src
