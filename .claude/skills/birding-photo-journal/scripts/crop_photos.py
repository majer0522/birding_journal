#!/usr/bin/env python3
"""依裁切設定把原圖存成網頁用的 WebP：只裁切和縮小，不改鳥；不寫入 EXIF（拍攝資訊、相機、GPS 都會移除）。

用法：python3 -I crop_photos.py crops.json 原圖資料夾 輸出資料夾
crops.json 是一個陣列，每筆：
  {"out": "g-kingfisher", "src": "DSC07627.jpg", "box": [x, y, 寬, 高], "max": 720}
  * box 用原圖像素座標（可用 grid_view.py 量）；省略就是整張。寬高比建議 3:2，封面約 2.4:1。
  * max 是輸出最大寬度：行程照 720、明星鳥和動物 960、封面 1560。原本就比較小時保留原尺寸，不放大。
  * "pad": "3:2"（選用）：原圖比例不夠寬、鳥又頂到上下邊時，用左右邊緣的平均顏色把畫布補寬。
    只在左右邊緣是均勻天空時才可以用（邊緣顏色標準差要小於 6，否則中止）。用了要在頁尾註明。
"""
import json, os, sys
from PIL import Image, ImageStat

spec, src_dir, out_dir = sys.argv[1:4]
os.makedirs(out_dir, exist_ok=True)
for it in json.load(open(spec, encoding='utf-8')):
    im = Image.open(os.path.join(src_dir, it['src'])).convert('RGB')
    x, y, w, h = it.get('box') or (0, 0, *im.size)
    if x < 0 or y < 0 or x + w > im.width or y + h > im.height:
        sys.exit(f"{it['out']}：裁切框超出原圖 {im.size}")
    c = im.crop((x, y, x + w, y + h))
    if it.get('pad'):
        rw, rh = map(int, it['pad'].split(':'))
        nw = round(c.height * rw / rh)
        if nw > c.width:
            edges = [ImageStat.Stat(c.crop(b)) for b in ((0, 0, 8, c.height), (c.width - 8, 0, c.width, c.height))]
            if max(max(e.stddev) for e in edges) >= 6:
                sys.exit(f"{it['out']}：左右邊緣不是均勻的背景，不能補寬，請改用其他裁切")
            color = tuple(round(sum(e.mean[i] for e in edges) / 2) for i in range(3))
            canvas = Image.new('RGB', (nw, c.height), color)
            canvas.paste(c, ((nw - c.width) // 2, 0))
            c = canvas
    mx = it.get('max', 720)
    if c.width > mx:
        c = c.resize((mx, round(mx * c.height / c.width)), Image.LANCZOS)
    path = os.path.join(out_dir, it['out'] if it['out'].endswith('.webp') else it['out'] + '.webp')
    c.save(path, 'WEBP', quality=85, method=6)
    chk = Image.open(path)
    assert not chk.getexif() and not chk.info.get('exif'), path
    print(os.path.basename(path), c.size)
