#!/usr/bin/env python3
"""把多張照片排成一張附標籤的總表圖，用來問使用者（鳥種確認、封面候選、裁切預覽）。
用法：python3 -I contact_sheet.py 輸出.jpg 圖1 圖2 ... [--labels A B C ...] [--cols 4] [--width 320]
沒給 --labels 就用檔名。"""
import argparse, os, sys
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _font import font

ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('images', nargs='+')
ap.add_argument('--labels', nargs='*')
ap.add_argument('--cols', type=int, default=4)
ap.add_argument('--width', type=int, default=320)
a = ap.parse_args()
labels = a.labels or [os.path.splitext(os.path.basename(p))[0] for p in a.images]
if len(labels) != len(a.images):
    sys.exit('標籤數量和圖片數量不同')
f = font(20)
tw, th = a.width, round(a.width * 0.72) + 30
rows = (len(a.images) + a.cols - 1) // a.cols
sheet = Image.new('RGB', (a.cols * tw, rows * th), 'white')
d = ImageDraw.Draw(sheet)
for i, (p, lab) in enumerate(zip(a.images, labels)):
    im = Image.open(p).convert('RGB')
    im.thumbnail((tw - 10, th - 36))
    x, y = (i % a.cols) * tw + 5, (i // a.cols) * th + 30
    sheet.paste(im, (x, y))
    d.text((x, y - 27), lab, fill='black', font=f)
sheet.save(a.out, quality=88)
print(a.out, sheet.size)
