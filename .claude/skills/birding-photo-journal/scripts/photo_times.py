#!/usr/bin/env python3
"""讀照片 EXIF 的拍攝時間，對應到 eBird 清單（ebird_stats.py 的輸出）。

用法：python3 -I photo_times.py stats.json 照片資料夾 [--tolerance 10] > photos.tsv
每張照片一行：檔名、尺寸、拍攝時間、時區、相機、焦距、有無 GPS、對應結果。
對應結果：
  IN  清單編號 地點          拍攝時間落在該清單的開始到結束（開始＋持續分鐘）之間
  NEAR 清單編號 地點 ±N 分     在清單開始前或結束後 tolerance 分鐘內（預設 10），直接放在那一站
  GAP 前一份 +N 分 / 下一份 -M 分   落在兩份清單之間（要在提問時問使用者放哪一站）
  OUT                          不在行程日期內
照片是使用者給的檔案，請把照片放在自己的資料夾，用 python3 -I 執行。
"""
import argparse, json, os, re, sys
from datetime import datetime, timedelta
from PIL import Image

EXIF_IFD, GPS_IFD = 0x8769, 0x8825


def info(path):
    im = Image.open(path)
    ex = im.getexif()
    sub = ex.get_ifd(EXIF_IFD)
    t = sub.get(0x9003) or ex.get(0x0132)  # DateTimeOriginal，沒有就用 DateTime
    off = sub.get(0x9011, '')
    focal = sub.get(0x920A)
    gps = bool(ex.get_ifd(GPS_IFD))
    when = datetime.strptime(t, '%Y:%m:%d %H:%M:%S') if t else None
    return im.size, when, off, ex.get(0x0110, ''), (f'{float(focal):.0f}mm' if focal else ''), gps


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('stats'); ap.add_argument('folder'); ap.add_argument('--tolerance', type=int, default=10)
    a = ap.parse_args()
    stats, folder, tol = a.stats, a.folder, timedelta(minutes=a.tolerance)
    cls = json.load(open(stats, encoding='utf-8'))['checklists']
    spans = []
    for c in cls:
        s = datetime.strptime(f"{c['date']} {c['time']}", '%Y-%m-%d %H:%M')
        c['location'] = re.sub(r'\s*\([^)]*\)', '', c['location']).strip()
        spans.append((s, s + timedelta(minutes=c['minutes'] or 0), c))
    days = {c['date'] for c in cls}
    print('檔名\t尺寸\t拍攝時間\t時區\t相機\t焦距\tGPS\t對應')
    files = sorted(f for f in os.listdir(folder) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.tif', '.tiff', '.heic')))
    for f in files:
        try:
            size, when, off, model, focal, gps = info(os.path.join(folder, f))
        except Exception as e:  # 讀不到的檔案也列出來
            print(f'{f}\t\t\t\t\t\t\t讀取失敗：{e}')
            continue
        if not when:
            res = '沒有拍攝時間'
        elif when.strftime('%Y-%m-%d') not in days:
            res = 'OUT'
        else:
            hit = [c for s, e, c in spans if s <= when <= e]
            near = [(min(abs(when - s), abs(when - e)), c) for s, e, c in spans if s - tol <= when <= e + tol]
            if hit:
                c = hit[0]
                res = f"IN {c['id']} {c['date'][5:]} {c['time']} {c['location']}"
            elif near:
                d, c = min(near, key=lambda x: x[0])
                res = f"NEAR {c['id']} {c['date'][5:]} {c['time']} {c['location']}（差 {int(d.total_seconds() // 60)} 分）"
            else:
                before = [(when - e, c) for s, e, c in spans if e < when and c['date'] == when.strftime('%Y-%m-%d')]
                after = [(s - when, c) for s, e, c in spans if s > when and c['date'] == when.strftime('%Y-%m-%d')]
                parts = []
                if before:
                    d, c = min(before, key=lambda x: x[0])
                    parts.append(f"{c['location']}（{c['time']}）結束後 {int(d.total_seconds() // 60)} 分")
                if after:
                    d, c = min(after, key=lambda x: x[0])
                    parts.append(f"{c['location']}（{c['time']}）開始前 {int(d.total_seconds() // 60)} 分")
                res = 'GAP ' + '；'.join(parts)
        t = when.strftime('%m-%d %H:%M:%S') if when else ''
        print(f"{f}\t{size[0]}x{size[1]}\t{t}\t{off}\t{model}\t{focal}\t{'有' if gps else '無'}\t{res}")


if __name__ == '__main__':
    main()
