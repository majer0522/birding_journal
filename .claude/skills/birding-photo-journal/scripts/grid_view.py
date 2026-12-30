#!/usr/bin/env python3
"""在照片的某個範圍畫上座標格線（原圖像素座標，紅線每 100、黃線每 50），用來量出鳥的位置再決定裁切框。
用法：python3 -I grid_view.py 輸出.jpg 名稱:原圖路徑[:x:y:寬:高] ...   （不給範圍就是整張）
一次最多建議 6 張，排成兩欄。"""
import os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _font import font

out, items = sys.argv[1], sys.argv[2:]
f, W, tiles = font(14), 620, []
for it in items:
    parts = it.split(':')
    name, path = parts[0], parts[1]
    im = Image.open(path).convert('RGB')
    x, y, w, h = map(int, parts[2:6]) if len(parts) >= 6 else (0, 0, *im.size)
    im = im.crop((x, y, x + w, y + h))
    s = W / w
    im = im.resize((W, round(h * s)))
    d = ImageDraw.Draw(im)
    for gx in range((x // 50 + 1) * 50, x + w, 50):
        X = (gx - x) * s
        d.line([(X, 0), (X, im.height)], fill=(255, 0, 0) if gx % 100 == 0 else (255, 200, 0))
        if gx % 100 == 0:
            d.text((X + 2, 2), str(gx), fill=(255, 0, 0), font=f)
    for gy in range((y // 50 + 1) * 50, y + h, 50):
        Y = (gy - y) * s
        d.line([(0, Y), (W, Y)], fill=(255, 0, 0) if gy % 100 == 0 else (255, 200, 0))
        if gy % 100 == 0:
            d.text((2, Y + 2), str(gy), fill=(255, 0, 0), font=f)
    d.text((4, im.height - 18), name, fill=(255, 255, 255), font=f)
    tiles.append(im)
th = max(t.height for t in tiles)
sheet = Image.new('RGB', (2 * (W + 8), ((len(tiles) + 1) // 2) * (th + 8)), 'white')
for i, t in enumerate(tiles):
    sheet.paste(t, ((i % 2) * (W + 8), (i // 2) * (th + 8)))
sheet.save(out, quality=88)
print(out, sheet.size)
