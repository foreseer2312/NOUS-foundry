"""把生成的圖換進遊戲：python3 build/swap.py 名稱 圖檔 [名稱 圖檔 …]
場景裁成 1600×1200；兩扇門與開場影片的第一張圖 1080×1920；放大手機的三連圖 2400×1600（三欄等寬）；角色（c_ 開頭）800×800，畫面會自己裁圓。原圖比較小就不放大。
表情圖（三欄兩列）寫成 'c_名字*'，會切成六格：平常、開心、生氣、緊張、溫柔、驚訝。
新的名稱（story.js 的 SOON 那幾個、目前由程式畫的 book dust grain、c_名字_心情）換好之後會自動加進 story.js 的 ART，遊戲就會改用新圖。
只裁切和縮放，不改圖的內容。"""
import re, sys, pathlib
from PIL import Image, ImageOps
IMG = pathlib.Path(__file__).resolve().parent.parent / 'img'
STORY = IMG.parent / 'story.js'
NEW = IMG.parent / 'art-new.js'   # 第三案的圖，開關獨立成一個小檔
CASE3 = ('parcel', 'lab3', 'oven', 'csam', 'lid', 'form', 'dusk', 'kid')
SIZE = {'doors': (1080, 1920), 'film_a': (1080, 1920), 'film_b': (1080, 1920), 'zoom': (2400, 1600)}
MOOD = ['', '_happy', '_mad', '_tense', '_soft', '_wow']
def swap(name, src, box=None):
    out = IMG / f'{name}.webp'
    s = STORY.read_text(); soon = re.search(r'const SOON = new Set\(\[(.*?)\]\)', s).group(1); new = f"'{name}'" in soon or name in ('book', 'dust', 'grain') or re.fullmatch(r'c_[a-z]+_[a-z]+', name)
    if not out.exists() and not new: sys.exit(f'沒有這個名稱：{name}。可用：' + '、'.join(sorted(p.stem for p in IMG.glob('*.webp'))))
    im = ImageOps.exif_transpose(Image.open(src)).convert('RGB'); ch = name.startswith('c_'); want = (800, 800) if ch else SIZE.get(name, (1600, 1200))
    if box: im = im.crop([round(v * (im.width / 3, im.height / 2)[i % 2]) for i, v in enumerate(box)])
    ratio = im.width / im.height / (want[0] / want[1])
    k = min(1, max(im.width / want[0], im.height / want[1])); want = (round(want[0] * k), round(want[1] * k))
    im = ImageOps.fit(im, want, Image.LANCZOS, centering=(.5, .35 if ch else .5))
    im.save(out, quality=86, method=6)
    if name in CASE3:
        t = NEW.read_text(); m = re.search(r'const NEW_ART = \[(.*?)\]', t)
        if f"'{name}'" not in m.group(1): NEW.write_text(t[:m.start(1)] + ', '.join(filter(None, [m.group(1), f"'{name}'"])) + t[m.end(1):])
    elif new and f"'{name}'" not in (art := re.search(r'const ART = new Set\(\[(.*?)\]\)', s)).group(1):
        STORY.write_text(s[:art.start(1)] + ', '.join(filter(None, [art.group(1), f"'{name}'"])) + s[art.end(1):])
    print(f'{name}: {out.stat().st_size // 1024} KB' + ('' if .87 < ratio < 1.15 else '（比例差很多，裁掉不少，請看一眼）'))
a = sys.argv[1:]
if not a or len(a) % 2: sys.exit(__doc__)
for n, s in zip(a[::2], a[1::2]):
    if n.endswith('*'): [swap(n[:-1] + m, s, (i % 3, i // 3, i % 3 + 1, i // 3 + 1)) for i, m in enumerate(MOOD)]
    else: swap(n, s)
