#!/usr/bin/env python3
"""查某些鳥出現在哪幾份清單（核對照片的鳥種是否列在那一站的紀錄裡）。
用法：python3 -I find_species.py stats.json 翠鳥 黑喉鴝 ...   （名稱包含關鍵字即可）"""
import json, sys

cls = json.load(open(sys.argv[1], encoding='utf-8'))['checklists']
for kw in sys.argv[2:]:
    hits = [f"{c['date'][5:]} {c['time']} {c['location']} {c['id']}：{x['name']} {x['count']}"
            for c in cls for x in c['list'] if kw in x['name']]
    print(f'== {kw}' + ('' if hits else '：這次的清單都沒有'))
    for h in hits:
        print('  ' + h)
