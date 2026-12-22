"""把生成的圖換進遊戲：python3 build/swap.py 名稱 圖檔 [名稱 圖檔 …]
場景裁成 1200×900；兩扇門 1080×1920；角色（c_ 開頭）裁成 400×400 圓形、圓外透明。
只裁切和縮放，不改圖的內容。"""
import sys, pathlib
from PIL import Image, ImageOps, ImageDraw, ImageFilter
IMG = pathlib.Path(__file__).resolve().parent.parent / 'img'
SIZE = {'doors': (1080, 1920)}
def swap(name, src):
    out = IMG / f'{name}.webp'
    if not out.exists(): sys.exit(f'沒有這個名稱：{name}。可用：' + '、'.join(sorted(p.stem for p in IMG.glob('*.webp'))))
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB'); ch = name.startswith('c_'); want = (400, 400) if ch else SIZE.get(name, (1200, 900))
    ratio = im.width / im.height / (want[0] / want[1])
    im = ImageOps.fit(im, want, Image.LANCZOS, centering=(.5, .35 if ch else .5))
    if ch:
        m = Image.new('L', (1600, 1600), 0); ImageDraw.Draw(m).ellipse((24, 24, 1576, 1576), fill=255); im.putalpha(m.resize(want, Image.LANCZOS))
    im.save(out, quality=86, method=6)
    print(f'{name}: {out.stat().st_size // 1024} KB' + ('' if .87 < ratio < 1.15 else '（比例差很多，裁掉不少，請看一眼）'))
a = sys.argv[1:]
if not a or len(a) % 2: sys.exit(__doc__)
for n, s in zip(a[::2], a[1::2]): swap(n, s)
