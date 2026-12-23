"""把生成的圖換進遊戲：python3 build/swap.py 名稱 圖檔 [名稱 圖檔 …]
場景裁成 1200×900；兩扇門與開場影片的第一張圖 1080×1920；放大手機的三連圖 1800×1200（三欄等寬）；角色（c_ 開頭）400×400，畫面會自己裁圓。
新的名稱（story.js 的 SOON 那幾個、c_名字_心情）換好之後會自動加進 story.js 的 ART，遊戲就會改用新圖。
只裁切和縮放，不改圖的內容。"""
import re, sys, pathlib
from PIL import Image, ImageOps
IMG = pathlib.Path(__file__).resolve().parent.parent / 'img'
STORY = IMG.parent / 'story.js'
SIZE = {'doors': (1080, 1920), 'film_a': (1080, 1920), 'film_b': (1080, 1920), 'zoom': (1800, 1200)}
def swap(name, src):
    out = IMG / f'{name}.webp'
    s = STORY.read_text(); soon = re.search(r'const SOON = new Set\(\[(.*?)\]\)', s).group(1); new = f"'{name}'" in soon or re.fullmatch(r'c_[a-z]+_[a-z]+', name)
    if not out.exists() and not new: sys.exit(f'沒有這個名稱：{name}。可用：' + '、'.join(sorted(p.stem for p in IMG.glob('*.webp'))))
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB'); ch = name.startswith('c_'); want = (400, 400) if ch else SIZE.get(name, (1200, 900))
    ratio = im.width / im.height / (want[0] / want[1])
    im = ImageOps.fit(im, want, Image.LANCZOS, centering=(.5, .35 if ch else .5))
    im.save(out, quality=86, method=6)
    if new and f"'{name}'" not in (art := re.search(r'const ART = new Set\(\[(.*?)\]\)', s)).group(1):
        STORY.write_text(s[:art.start(1)] + ', '.join(filter(None, [art.group(1), f"'{name}'"])) + s[art.end(1):])
    print(f'{name}: {out.stat().st_size // 1024} KB' + ('' if .87 < ratio < 1.15 else '（比例差很多，裁掉不少，請看一眼）'))
a = sys.argv[1:]
if not a or len(a) % 2: sys.exit(__doc__)
for n, s in zip(a[::2], a[1::2]): swap(n, s)
