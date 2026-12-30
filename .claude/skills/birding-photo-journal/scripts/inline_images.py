#!/usr/bin/env python3
"""把 img/ 裡的圖片嵌進 HTML，做成單一檔案（用在只能放一個 HTML 檔的環境，例如 claude.ai 對話裡的 Artifact）。
用法：python3 -I inline_images.py 網頁資料夾/index.html 輸出.html
會把 src="img/x.webp" 換成 data URI，並在頁尾程式前加上 window.IMG（範本的 src() 會先查它）。"""
import base64, os, re, sys

src, out = sys.argv[1:3]
base = os.path.dirname(os.path.abspath(src))
html = open(src, encoding='utf-8').read()
imgs = {}
for f in sorted(os.listdir(os.path.join(base, 'img'))):
    if f.endswith('.webp'):
        imgs[f[:-5]] = 'data:image/webp;base64,' + base64.b64encode(open(os.path.join(base, 'img', f), 'rb').read()).decode()
html = re.sub(r'src="img/([^"]+)\.webp"', lambda m: f'src="{imgs.get(m.group(1), m.group(0)[5:-1])}"', html)
table = '<script>window.IMG={' + ','.join(f'"{k}":"{v}"' for k, v in imgs.items()) + '}</script>\n'
i = html.rfind('<script>')
html = html[:i] + table + html[i:]
open(out, 'w', encoding='utf-8').write(html)
print(out, f'{len(html) / 1e6:.1f} MB', len(imgs), '張圖')
