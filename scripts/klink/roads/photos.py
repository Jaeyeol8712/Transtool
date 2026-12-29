# -*- coding: utf-8 -*-
"""2026-12-29 C18: 눈으로 보고 고른 사진(photo-queue.json: [[이름, 주소], …])을 가로 800px 로 줄여 klink-data/photos 에 둔다. 깃허브 작업에서만 돈다."""
import io, json, os, subprocess, time, urllib.request
from PIL import Image, ImageOps
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.environ['WORK'] + '/out'; os.makedirs(OUT, exist_ok=True); n = 0
UA = 'AroundtoolPhoto/1.0 (https://www.aroundtool.com/; travel guide)'
have = set(subprocess.run(['git', 'ls-tree', '-r', '--name-only', 'FETCH_HEAD', 'photos'], capture_output=True, text=True).stdout.split())
for name, url in json.load(open(os.path.join(H, 'photo-queue.json'), encoding='utf-8')):
    if f'photos/{name}.jpg' in have: continue
    for k in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=90).read(); im = ImageOps.exif_transpose(Image.open(io.BytesIO(b))).convert('RGB'); im.thumbnail((800, 800), Image.LANCZOS)
            im.save(f'{OUT}/{name}.jpg', quality=74, optimize=True, progressive=True); n += 1; break
        except Exception as e:
            if k == 3: print('실패', name, e, flush=True)
            time.sleep(4 * (k + 1))
    time.sleep(1)
print('저장', n)
