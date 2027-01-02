"""掌上晶圓廠的新圖和影片。正本 art.yaml 一格一筆，由它產生提示詞清單（給 Gemini）和遊戲讀的 art.data.js。

python -m foundry.art_v6            重新產生兩個檔
python -m foundry.art_v6 資料夾      把資料夾裡檔名開頭是編號的圖和影片（N1.png、V3 展示廳.mp4）放進遊戲，再重新產生
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
PAGE = Path('sources/prototypes/fab_v6')
STYLE = '''畫風：擬真的寫實水彩插畫。只參考「場景風格參考-新版」的畫法、筆觸和顏色，不要照抄裡面的東西。機器、工具和人的比例都要寫實，細的深墨藍色鋼筆線稿，透明水彩層層暈染，看得到水痕和米色水彩紙紋理，光影自然，看得出金屬、玻璃和塑膠的材質。不要卡通、不要粗黑線、不要扁平色塊、不要 3D 或照片感、不要奇幻或科幻造型。
畫面填滿到邊，不留白框。畫面裡不要有任何文字、數字、標誌、簽名或浮水印；螢幕和紙張上只能有看不清楚的線條。
用你能輸出的最高解析度，線條乾淨、細節精緻。'''
CUT = STYLE.replace('，看得到水痕和米色水彩紙紋理', '').replace('畫面填滿到邊，不留白框。', '')
MOVE = '''附圖是第一格。請讓附圖的畫面動起來，水彩畫風、角度、人和東西都維持附圖的樣子，不要出現新的東西。
{cam}動作要慢、穩，像真的機台和真的人，不要誇張的特效。{end}
不要有任何文字、數字、標誌或浮水印。不要有聲音、音樂或說話。長度 8 秒。'''


def move(s: dict) -> str:
    """鏡頭動不動、頭尾要不要接起來，照那一段的需要寫，不寫「除外」"""
    m = MOVE if '第一格' in s['attach'] else MOVE.replace(MOVE.split('\n')[0], '附圖只告訴你畫法、筆觸和顏色，不是第一格，不要照抄裡面的東西。畫面照上面寫的畫，擬真的寫實水彩，不要卡通、不要照片感。')
    return m.format(cam='' if '鏡頭' in s['prompt'] else '鏡頭完全固定不動。', end='\n最後一格要回到和第一格一樣的畫面，才能一直重複播放。' if s['slot'].startswith('hub_') else '')


HEAD = '''# 掌上晶圓廠 V6：新圖和影片的提示詞（給 Gemini）

一共 {n} 張圖、{v} 段影片。場景全部是**擬真的寫實水彩**。角色大頭照維持原本的 Q 版，不用重生。

這份由 `art.yaml` 產生，要改請改那一份。

## 怎麼用

1. 開一個新對話，先貼下面的開場白。圖和影片分開，各開一個對話。
2. 一次貼一個灰框，附上粗體寫的圖。「場景風格參考-新版」和「C1 的成品」是之前用過的那兩張。
3. 影片要等同一格的圖生好，再拿那張圖當第一格。
4. 尺寸選最高的，下載原始大小，不要用螢幕截圖。
5. **檔名開頭寫編號就好**，例如 `N1.png`、`V3.mp4`。比例、大小、格式不用自己調。

## 怎麼放進遊戲

把檔案直接傳給 Claude，或放進雲端硬碟的「V6素材」資料夾，說「把新圖放進去」。Claude 會先看過，再用這一行放好：

```bash
python -m foundry.art_v6 放圖的資料夾
```

每一格都寫了「放在哪裡」和「檔名」。那一行會把圖裁好、改成那個檔名、放到 `sources/prototypes/fab_v6/` 底下，再告訴遊戲換圖。只把檔案丟進資料夾，遊戲不會換。還沒生的格子，遊戲會先用現有的圖，或先不顯示，不會壞掉。

## 先生哪些

| 順序 | 編號 | 是什麼 |
|---|---|---|
{order}

## 現有的圖，哪些留、哪些換

- **留著用**：主線三個案子、九個工作站、曝光機特展的水彩場景。內容和畫風都對，不用重生。
- **已經拿掉**：奇幻城門、石頭爐子、峽谷、沙丘、兩扇門。那是很早以前的版本，和晶圓廠無關。
- **一定要換**：三個入口和第二層的四張。內容要能一眼看出「點進去會做什麼」，現在是暫時借用別的圖。
- **程式畫的，不用生**：晶圓側面圖、滑桿、刻度、晶圓上的好壞顆。數字要準，交給程式畫。

---

### 開場白（圖）

```text
你是一本半導體職場書的水彩插畫師。附圖「場景風格參考-新版」只告訴你畫法和顏色，不要照抄裡面的東西。這本書給高中生和大學生看，每一張的機台、尺寸、工具、穿戴和動作，都要像真實的半導體工作現場。我寫的規則請嚴格照做，沒寫到的東西不要自己加。
我會一次給你一張圖的描述。請直接生成圖片，一次一張，生成後等我回覆。畫面裡不要有任何文字、數字、標誌或浮水印。
看懂就回「好」。
```
'''
REDO = '''# 掌上晶圓廠 V6：要重生的圖和影片（給 Gemini）

這裡只有剪接和文字都修不好、要重新生成的。整個遊戲的圖和影片都對照過來源，這是全部。換上新的之前，遊戲都能正常玩。

{list}

## 怎麼用

1. 開一個新對話，先貼開場白。
2. 圖和影片分開，各開一個對話。**先做圖，再做影片**，有幾段影片要拿新圖當第一格。
3. 一次貼一個灰框，附上寫的那張圖。重生圖的時候不要附舊的那張，免得把錯的地方帶過去。
4. 同一格可以生兩三次，照「生好先看」挑一個。整段都要對，中間錯一秒也不行。
5. 檔名開頭寫編號就好，例如 `V12.mp4`、`N21.png`。下載原始大小。
6. 直接傳給 Claude，說「換上重生的」。做好幾格就先傳幾格。

### 開場白（圖）

```text
你是一本半導體職場書的水彩插畫師。附圖「場景風格參考-新版」只告訴你畫法和顏色，不要照抄裡面的東西。這本書給高中生和大學生看，每一張的機台、尺寸、工具、穿戴和動作，都要像真實的半導體工作現場。
我會寫清楚每樣東西的數量、大小和位置，請嚴格照做，沒寫到的東西不要自己加。畫面裡不要有任何文字、數字、標誌或浮水印。
一次一張，生成後等我回覆。看懂就回「好」。
```

### 開場白（影片）

```text
你是半導體設備教學片的水彩動畫師。我會一次給你一張圖和一段動作。除非我另外寫明，附圖就是第一格，畫風、角度、零件的數量和位置都要和附圖一樣。
動作只能照我寫的做，一次只有一樣東西在動。沒寫到的零件全部不動、不變形、不增加、不消失。整段是一個鏡頭，不切換、不推近。
我會說明哪些東西從頭到尾不能變，這比動作好不好看更重要。
看懂就回「好」。
```

## 放進遊戲時（給 Claude 看）

新影片放進去以前，先抽畫面看過，再把 `art.yaml` 那一格的 `cut` 照新影片重新訂，刪掉 `redo`。現在的 `cut` 是替舊影片剪的，直接套會剪錯。
'''
TOUR = '''# 晶片背後的工程師：工程師定妝照，和缺的製程圖（給 Gemini）

晶圓展示廳新的一區「晶片背後的工程師」要用。一共 {n} 張圖、{v} 段影片。新圖到之前，頁面先用現有的圖，不會壞。

## 怎麼用

1. 開一個新對話，先貼開場白，附上「場景風格參考-新版」。圖和影片分開，各開一個對話。
2. **先生 N41**。滿意了，後面十一張定妝照都附上它，人站的位置和大小才會一致。
3. 一次貼一個灰框，照「生好先看」挑。同一格可以生兩三次。
4. 檔名開頭寫編號，例如 `N41.png`、`V34.mp4`，下載原始大小，放進雲端「_交接」或「V6素材」。
5. 順序：先做定妝照，再做製程的圖和影片，最後才是會動的定妝照，有空再做。

### 開場白（圖）

```text
你是一本半導體職場書的水彩插畫師。附圖「場景風格參考-新版」只告訴你畫法和顏色，不要照抄裡面的東西。這本書給高中生、大學生和家長看，介紹十二種真實的工程師：他們穿什麼、拿什麼、在哪裡上班。人是真實比例的成年人，穿戴、工具和機台都要像真的工作現場。
我會寫清楚每樣東西的樣子和位置，請嚴格照做，沒寫到的東西不要自己加。畫面裡不要有任何文字、數字、標誌或浮水印。
一次一張，生成後等我回覆。看懂就回「好」。
```

### 開場白（影片）

```text
你是半導體設備教學片的水彩動畫師。我會一次給你一張圖和一段動作。除非我另外寫明，附圖就是第一格，畫風、角度、東西的數量和位置都要和附圖一樣。
動作只能照我寫的做。沒寫到的東西全部不動、不變形、不增加、不消失。整段是一個鏡頭，不切換、不推近。
看懂就回「好」。
```
'''
ROUND = {1: '第一輪：入口和五種用途', 2: '第二輪：我的晶片的每一道', 3: '第三輪：設備介紹', 4: '第四輪：開場影片的生活畫面', 5: '第五輪：晶片背後的工程師，工程師定妝照和缺的製程', 6: '第六輪：晶片背後的工程師，定妝照動起來（有空再做）'}


def slots(root: Path = ROOT) -> list[dict]:
    return yaml.safe_load((root / PAGE / 'art.yaml').read_text(encoding='utf-8'))


def ratio(s: dict) -> str:
    return {(900, 1600): '直式 9:16', (900, 1200): '直式 3:4', (720, 960): '直式 3:4', (1200, 900): '橫式 4:3', (800, 600): '橫式 4:3', (1200, 675): '橫式 16:9', (800, 800): '正方形 1:1', (720, 1280): '直式 9:16', (1280, 720): '橫式 16:9'}[s['w'], s['h']]


def data_js(root: Path = ROOT) -> str:
    """每一格現在該用哪個檔：img 圖（沒有就是空的）、clip 影片、own 是不是新圖已經到了"""
    out: dict[str, dict] = {}
    for s in slots(root):
        d, have = out.setdefault(s['slot'], {'img': '', 'clip': '', 'own': 0}), (root / PAGE / s['file']).exists()
        if s['code'][0] == 'V':
            d['clip'] = s['file'] if have else ''
        else:
            d['img'], d['own'] = (s['file'], 1) if have else (f"img/{s['now']}.webp" if s.get('now') else '', 0)
    return '/* 由 art.yaml 產生（python -m foundry.art_v6），不要手改 */\nconst ARTS = ' + json.dumps(out, ensure_ascii=False, indent=1) + ';\n'


def block(s: dict) -> str:
    """一格的說明和可以整段複製的提示詞"""
    kind = '段影片' if s['code'][0] == 'V' else '張場景圖'
    body = f"請生成一{kind}，{ratio(s)}。\n" + (f"場景：{s['zone']}\n" if s['zone'] else '') + ('動作：' if s['code'][0] == 'V' else '畫面：') + s['prompt'] + '\n' + (move(s) if s['code'][0] == 'V' else CUT if s['w'] == s['h'] else STYLE)
    why = f"- **現在哪裡不對**：{s['redo']['why']}\n" if s.get('redo') else ''
    return f"### {s['code']}　{s['name']}\n\n{why}- **放在哪裡**：{s['where'].rstrip('。')}\n- **檔名**：`{s['file']}`\n- **附圖**：{s['attach']}\n\n```text\n{body}\n```\n\n生好先看：{s['check']}\n"


def redo_md(root: Path = ROOT) -> str:
    """只列要重生的，照要緊的程度排"""
    ss = [s for s in slots(root) if s.get('redo')]
    row = lambda s: f"| {s['code']} | {'圖' if s['code'][0] == 'N' else '影片'} | {s['name']} | {s['redo']['why']} |"
    out = [REDO.replace('{list}', f'一共 {len(ss)} 格。\n\n| 編號 | 種類 | 是哪一格 | 哪裡不對 |\n|---|---|---|---|\n' + '\n'.join(row(s) for n in (1, 2, 3) for s in ss if s['redo']['prio'] == n))]
    for n, title in ((1, '一、先重生：會教錯'), (2, '二、有空再換：遊戲裡先用剪接或圖說頂著'), (3, '三、設備介紹的圖：那一頁上線前換好就行')):
        out += [f'---\n\n## {title}\n'] + [block(s) for s in ss if s['redo']['prio'] == n]
    return '\n'.join(out)


def md(root: Path = ROOT) -> str:
    ss = slots(root)
    pic, mov = [s for s in ss if s['code'][0] == 'N'], [s for s in ss if s['code'][0] == 'V']
    code = lambda g: '、'.join(s['code'] for s in g)
    order = '\n'.join(f"| {p} | {code([s for s in ss if s['prio'] == p])} | {ROUND[p].split('：')[1]} |" for p in ROUND)
    out = [HEAD.format(n=len(pic), v=len(mov), order=order)]
    for group, title in ((pic, '圖'), (mov, '影片')):
        out.append(f'---\n\n## {title}（{len(group)}）\n')
        for p in ROUND:
            g = [s for s in group if s['prio'] == p]
            if g:
                out.append(f'**{ROUND[p]}**\n')
            for s in g:
                out.append(block(s))
    return '\n'.join(out)


def tour_md(root: Path = ROOT) -> str:
    """晶片背後的工程師要生的，單獨一份"""
    ss = [s for s in slots(root) if s['prio'] in (5, 6)]
    parts = [('一、工程師定妝照', [s for s in ss if s['code'][0] == 'N' and s['slot'].startswith('e_')]), ('二、製程的圖', [s for s in ss if s['code'][0] == 'N' and not s['slot'].startswith('e_')]),
             ('三、製程的影片', [s for s in ss if s['code'][0] == 'V' and s['prio'] == 5]), ('四、定妝照動起來（有空再做）', [s for s in ss if s['prio'] == 6])]
    out = [TOUR.format(n=sum(s['code'][0] == 'N' for s in ss), v=sum(s['code'][0] == 'V' for s in ss))]
    for title, g in parts:
        out += [f'---\n\n## {title}（{len(g)}）\n'] + [block(s) for s in g]
    return '\n'.join(out)


def build(root: Path = ROOT) -> None:
    (root / PAGE / 'art.data.js').write_text(data_js(root), encoding='utf-8')
    (root / PAGE / 'assets-gemini-v6.md').write_text(md(root), encoding='utf-8')
    (root / PAGE / 'assets-gemini-v6-fix.md').write_text(redo_md(root), encoding='utf-8')
    (root / PAGE / 'assets-gemini-v6-tour.md').write_text(tour_md(root), encoding='utf-8')


def cutout(im):
    """單獨一個東西的圖要疊在別的畫面上：把連到四角的白底變透明，裁到剛好，補成正方形"""
    from PIL import Image, ImageChops, ImageDraw, ImageFilter
    im, key = im.convert('RGB'), (255, 0, 255)
    m, w, h = im.copy(), *im.size
    for p in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        ImageDraw.floodfill(m, p, key, thresh=36)
    a = ImageChops.difference(m, Image.new('RGB', im.size, key)).convert('L').point(lambda v: 255 if v else 0).filter(ImageFilter.MinFilter(3))
    im.putalpha(a.filter(ImageFilter.GaussianBlur(.8)))
    im = im.crop(a.filter(ImageFilter.MedianFilter(5)).getbbox())
    out = Image.new('RGBA', (max(im.size) + 8,) * 2)
    out.paste(im, ((out.width - im.width) // 2, (out.height - im.height) // 2))
    return out


def put(root: Path, src: Path) -> tuple[list[str], list[str]]:
    """放圖：裁成那一格的比例、縮到那一格的大小。回傳（放好的編號, 認不得的檔名）"""
    from PIL import Image, ImageOps
    by, done, unknown = {s['code']: s for s in slots(root)}, [], []
    for f in sorted(p for p in Path(src).iterdir() if p.is_file()):
        m = re.match(r'[NV]\d+(?!\d)', f.name.upper())
        s, film = by.get(m[0]) if m else None, f.suffix.lower() in ('.mp4', '.mov', '.webm')
        if not s or film != (s['code'][0] == 'V'):
            unknown.append(f.name)
            continue
        to = root / PAGE / s['file']
        if film:
            c = s.get('cut')   # 只留看得到的那一段：從哪一秒到哪一秒、加快幾倍、要不要倒著接回來、尾巴疊回開頭幾秒、哪一塊要糊掉
            cut = f"trim={c['from']}:{c['to']},setpts=(PTS-STARTPTS)/{c.get('speed', 1)}," if c else ''
            if c and c.get('back'):
                cut += 'split[a][b];[b]reverse[r];[a][r]concat,'
            if c and c.get('fade'):
                d = c['fade']
                cut += f"fps=24,split[a][b];[a]trim=start={d},setpts=PTS-STARTPTS[m];[b]trim=end={d},setpts=PTS-STARTPTS[h];[m][h]xfade=duration={d}:offset={c['to'] - c['from'] - 2 * d:.3f},"
            size = f"{cut}scale={s['w']}:{s['h']}:force_original_aspect_ratio=increase,crop={s['w']}:{s['h']},fps=24"
            if c and c.get('blur'):
                x, y, w, h = c['blur']
                size += f',split[p][q];[q]crop={w}:{h}:{x}:{y},gblur=sigma=2.5[t];[p][t]overlay={x}:{y}'
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(f), '-an', '-vf', size, '-c:v', 'libx264', '-crf', '28', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(to)], check=True)
        else:
            im = Image.open(f)
            ImageOps.fit(cutout(im) if s['w'] == s['h'] else im.convert('RGB'), (s['w'], s['h'])).save(to, quality=82)
        done.append(s['code'])
    build(root)
    return done, unknown


if __name__ == '__main__':
    if len(sys.argv) > 1:
        ok, no = put(ROOT, Path(sys.argv[1]))
        print('放好了：' + ('、'.join(ok) or '沒有') + ('\n認不得：' + '、'.join(no) if no else ''))
    else:
        build()
