"""找一個能顯示中文的字型；找不到就用 PIL 內建字型（只適合英數標籤）。"""
import glob
from PIL import ImageFont

CANDIDATES = ['/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc', '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
              '/usr/share/fonts/noto-cjk/NotoSansCJK-Regular.ttc', '/System/Library/Fonts/PingFang.ttc',
              'C:/Windows/Fonts/msjh.ttc']


def font(size):
    for p in CANDIDATES + glob.glob('/usr/share/fonts/**/*CJK*.tt[cf]', recursive=True):
        try:
            return ImageFont.truetype(p, size)
        except OSError:
            continue
    return ImageFont.load_default()
