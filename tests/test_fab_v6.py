"""掌上晶圓廠（V6）：獨立成一頁，題目和 V5 同一份正本。"""
import re
import shutil
import subprocess

import pytest

from foundry import changes, fab_v6
from foundry.model import ROOT

V6 = ROOT / 'sources/prototypes/fab_v6'
CODE = [p for p in V6.rglob('*') if p.suffix in ('.js', '.html', '.css') and 'build' not in p.relative_to(V6).parts]   # build/ 是產圖和走查的工具，不隨遊戲上線
node = pytest.mark.skipif(shutil.which('node') is None, reason='沒有 node')


def test_data_files_match_what_foundry_exports():
    out = fab_v6.files(ROOT)
    assert len(out) == 15
    assert [p.name for p, t in out.items() if p.read_text(encoding='utf-8') != t] == []


def test_nothing_from_the_other_hall_and_nothing_outside_the_folder():
    assert CODE
    for p in CODE:
        t = p.read_text(encoding='utf-8').replace("require('../shared/", '')   # 只有 node 測試會走到，還在同一個資料夾裡
        hit = re.findall(r'量子館|兩館|護照|fab_quantum|LP-QC|"quantum"|qc\.[a-z]\d|\.\./|nous\.fab\.v4|nous\.passport|NOUS Fab V[45]', t)
        assert not hit, (p.name, hit[:5])


def test_every_file_the_page_loads_is_in_the_folder():
    html = (V6 / 'index.html').read_text(encoding='utf-8')
    refs = [r for r in re.findall(r'(?:src|href)="([^"]+)"', html) if not r.startswith('http')]
    assert len(refs) > 25 and [r for r in refs if not (V6 / r).exists()] == []
    js = ''.join(p.read_text(encoding='utf-8') for p in CODE if p.suffix == '.js')
    assert [m for m in set(re.findall(r'(?:img|film|snd)/[\w-]+\.\w+', js)) if not (V6 / m).exists()] == []


def test_test_mode_is_one_removable_file():
    html = (V6 / 'index.html').read_text(encoding='utf-8')
    assert html.count('tester') == 1
    for p in CODE:
        if p.name not in ('tester.js', 'index.html'):
            assert 'NOUS_TESTER' not in p.read_text(encoding='utf-8'), p.name


@node
def test_changing_the_question_bank_updates_both_versions(sandbox_v5):
    from foundry import yamlio
    d = yamlio.read(sandbox_v5 / 'halls/semi/fab/u1.yaml')
    name = next(p['value'] for p in d if 'value' in p)['lps'][0]['name']
    c = changes.propose('semi', 'fab_v4', [{'old': name, 'new': name + '呢'}], '試', root=sandbox_v5)
    out = changes.apply(c, sandbox_v5)
    assert {'sources/prototypes/fab_v4/st/u1.js', 'sources/prototypes/fab_v6/st/u1.js'} <= set(out['files'])


@node
def test_chip_rules():
    r = subprocess.run(['node', '--test', *map(str, sorted((ROOT / 'tests/v6').glob('*.test.js')))], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-3000:]


def test_every_new_picture_has_a_place_a_stand_in_and_a_prompt():
    """新圖一張一格：提示詞清單、遊戲讀的資料檔、資料夾裡真的有的檔，三邊對得上"""
    from foundry import art_v6
    md = (V6 / 'assets-gemini-v6.md').read_text(encoding='utf-8')
    slots = art_v6.slots(ROOT)
    assert len({s['code'] for s in slots}) == len(slots) == len({s['file'] for s in slots})
    for s in slots:
        assert f"### {s['code']}　" in md and s['file'] in md, s
        if s.get('now'):
            assert (V6 / 'img' / f"{s['now']}.webp").exists(), s
    assert (V6 / 'art.data.js').read_text(encoding='utf-8') == art_v6.data_js(ROOT)
    assert not {'gate', 'forge', 'canyon', 'dunes', 'doors'} & {p.stem for p in (V6 / 'img').iterdir()}   # 奇幻城門和石頭爐子，和晶圓廠無關


def test_new_pictures_go_in_by_code(tmp_path):
    """檔名開頭是編號就放得進去：裁成那一格的比例、存成那個檔名；認不得的列出來，不動"""
    from PIL import Image
    from foundry import art_v6
    root = tmp_path / 'r'
    page = root / 'sources/prototypes/fab_v6'
    (page / 'img').mkdir(parents=True)
    (page / 'film').mkdir()
    shutil.copy(V6 / 'art.yaml', page / 'art.yaml')
    src = tmp_path / 'in'
    src.mkdir()
    Image.new('RGB', (1000, 1000), 'red').save(src / 'N1 故事模式.png')
    Image.new('RGB', (1000, 1000), 'red').save(src / 'n10.jpg')
    Image.new('RGB', (10, 10)).save(src / 'IMG_01.png')
    done, unknown = art_v6.put(root, src)
    s = {x['code']: x for x in art_v6.slots(root)}
    assert sorted(done) == ['N1', 'N10'] and unknown == ['IMG_01.png']
    for c in done:
        i = Image.open(page / s[c]['file'])
        assert abs(i.width / i.height - s[c]['w'] / s[c]['h']) < .01
    assert f"{s['N1']['file']}" in (page / 'art.data.js').read_text(encoding='utf-8')


def test_single_objects_lose_their_white_background(tmp_path):
    """晶圓盒、晶圓會疊在別的畫面上，方形的圖要去背，而且東西要填滿那一格"""
    pytest.importorskip('PIL')
    from PIL import Image, ImageDraw
    from foundry import art_v6
    root, src = tmp_path / 'r', tmp_path / 'in'
    (root / art_v6.PAGE / 'img').mkdir(parents=True)
    src.mkdir()
    (root / art_v6.PAGE / 'art.yaml').write_text((V6 / 'art.yaml').read_text(encoding='utf-8'), encoding='utf-8')
    im = Image.new('RGB', (1000, 1000), (253, 252, 250))
    d = ImageDraw.Draw(im)
    d.rectangle((300, 300, 700, 700), fill=(40, 50, 60))
    d.rectangle((450, 450, 550, 550), fill='white')
    im.save(src / 'N29.png')
    art_v6.put(root, src)
    for f in (root / art_v6.PAGE / 'img/foup.webp', V6 / 'img/foup.webp', V6 / 'img/wafer.webp'):
        a = Image.open(f).convert('RGBA').getchannel('A')
        w, h = a.size
        assert [a.getpixel(p) for p in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3))] == [0] * 4, f
        assert a.getpixel((w // 2, h // 2)) == 255, '東西裡面的白色要留著'
        box = a.point(lambda v: 255 * (v > 128)).getbbox()
        assert max(box[2] - box[0], box[3] - box[1]) > .93 * w, f


@pytest.mark.skipif(not (shutil.which('ffmpeg') and shutil.which('ffprobe')), reason='沒有 ffmpeg')
def test_films_play_at_24_frames_a_second(tmp_path):
    """生成的影片會標成每秒 1000 格；照著轉，手機要多解碼四十倍的畫面"""
    from foundry import art_v6
    root, src = tmp_path / 'r', tmp_path / 'in'
    (root / art_v6.PAGE / 'film').mkdir(parents=True)
    src.mkdir()
    (root / art_v6.PAGE / 'art.yaml').write_text((V6 / 'art.yaml').read_text(encoding='utf-8'), encoding='utf-8')
    subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc=s=160x90:r=1000:d=0.5', str(src / 'V4.mp4')], check=True)
    art_v6.put(root, src)
    for f in (root / art_v6.PAGE / 'film/use_fly.mp4', V6 / 'film/hub_story.mp4', V6 / 'film/hub_explore.mp4'):
        r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=r_frame_rate', '-of', 'csv=p=0', str(f)], capture_output=True, text=True, check=True)
        assert r.stdout.strip() == '24/1', f


def seconds(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)], capture_output=True, text=True, check=True).stdout)


def test_films_are_cut_to_the_part_the_player_sees(tmp_path):
    """機台只轉一秒，八秒的影片要剪到關鍵動作；生壞的那一段也靠這裡剪掉"""
    from foundry import art_v6
    root, src = tmp_path / 'r', tmp_path / 'in'
    (root / art_v6.PAGE / 'film').mkdir(parents=True)
    src.mkdir()
    (root / art_v6.PAGE / 'art.yaml').write_text((V6 / 'art.yaml').read_text(encoding='utf-8'), encoding='utf-8')
    cuts = {s['code']: s for s in art_v6.slots(ROOT) if s.get('cut')}
    assert {'V9', 'V11'} <= set(cuts)
    for code in ('V2', 'V7', 'V9', 'V15'):   # 接回開頭、糊掉假字、加快、來回播
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc=s=160x90:r=24:d=10', str(src / f'{code}.mp4')], check=True)
    art_v6.put(root, src)
    for code, s in cuts.items():
        c = s['cut']
        want = (c['to'] - c['from']) / c.get('speed', 1) * (2 if c.get('back') else 1) - c.get('fade', 0)
        assert abs(seconds(V6 / s['file']) - want) < .12, code
        if code in ('V2', 'V7', 'V9', 'V15'):
            assert abs(seconds(root / art_v6.PAGE / s['file']) - want) < .12, code


def gray(f, start, n=1):
    """從第幾秒起的 n 格，縮小成灰階"""
    return subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', str(f), '-frames:v', str(n), '-vf', 'scale=72:128,format=gray', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout


def test_wire_saw_shot_in_the_story_film_is_the_new_one():
    """故事 6-2：第 4 到 8 秒是新的切片鏡頭（切縫在下半部），前後兩段和總長不變"""
    film, saw = V6 / 'film/film_f.mp4', V6 / 'film/film_saw.mp4'
    far = lambda a, b: sum(abs(x - y) for x, y in zip(a, b)) / len(a)
    assert abs(seconds(film) - 10.417) < .1
    for t in (4.1, 6, 7.8):
        assert far(gray(film, t), gray(saw, t - 4)) < 4, t
    for t in (3.9, 8.1):
        assert far(gray(film, t), gray(saw, 2)) > 15, t
    story = (V6 / 'story.js').read_text(encoding='utf-8')
    assert '切縫從底部往上長' in story


def test_front_page_films_loop_without_a_jump():
    """首頁三段一直重播，最後一格要接得回第一格；也不能播到頭燈鏡片變白的那一段"""
    from foundry import art_v6
    for k in ('hub_story', 'hub_explore', 'hub_hall'):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(V6 / f'film/{k}.mp4'), '-vf', 'scale=144:256,format=gray', '-f', 'rawvideo', '-'], capture_output=True, check=True).stdout
        n = 144 * 256
        gap = sum(abs(x - y) for x, y in zip(raw[:n], raw[-n:])) / n
        assert gap < 2, f'{k} 接點跳了 {gap:.2f}'
    assert next(s for s in art_v6.slots(ROOT) if s['code'] == 'V1').get('cut', {}).get('from', 0) >= 5, '頭轉過去那段（2.4 到 4.8 秒）頭燈鏡片變白，只播 5.2 秒以後轉回正面的那段'


def test_players_always_see_the_full_product_name():
    """標題、證明、分享圖、回報，玩家看得到的地方都寫全名"""
    seen = 0
    for f in [V6 / 'index.html', *V6.glob('*.js')]:
        for m in re.finditer('掌上晶圓廠', f.read_text(encoding='utf-8')):
            seen += 1
            before = f.read_text(encoding='utf-8')[:m.start()]
            assert re.search(r'NOUS Fab(</span>)?$', before), f'{f.name}：…{before[-30:]}掌上晶圓廠'
    assert seen >= 10


def test_redo_list_has_everything_needed_to_make_them_again():
    """要重生的整理成一份：哪裡錯、附哪張圖、整段提示詞"""
    from foundry import art_v6
    t = art_v6.redo_md()
    assert (V6 / 'assets-gemini-v6-fix.md').read_text(encoding='utf-8') == t
    redo = [s for s in art_v6.slots(ROOT) if s.get('redo')]
    for s in redo:
        assert f"{s['code']}　" in t and s['redo']['why'] in t and s['prompt'] in t and s['prompt'] in art_v6.md()
    assert '開場白' in t


def test_tour_pictures_have_their_own_short_list():
    """晶片背後的工程師要生的圖和影片，單獨一份：十二張定妝照都在，每一格都能整段複製"""
    from foundry import art_v6
    t = art_v6.tour_md()
    assert (V6 / 'assets-gemini-v6-tour.md').read_text(encoding='utf-8') == t
    want = [s for s in art_v6.slots(ROOT) if s['prio'] in (5, 6)]
    assert len([s for s in want if s['slot'].startswith('e_') and s['code'][0] == 'N']) == 12
    for s in want:
        assert art_v6.block(s) in t
    assert '開場白' in t and '### N1　' not in t


def test_picture_list_says_how_files_get_in():
    """只把檔案丟進資料夾，遊戲不會換圖；清單要講清楚一定要跑那一行"""
    from foundry import art_v6
    t = art_v6.md()
    assert '遊戲就會換上新的' not in t
    assert '只把檔案丟進資料夾，遊戲不會換' in t


def test_sheet_resistance_questions_stay_where_1200_is_true():
    """遷移率 1,200 只在濃度約 2 × 10¹⁵ 到 3 × 10¹⁶ 說得通（evidence_ask_c.md QC-42、43）；再濃，真的會低很多"""
    import yaml
    b = yaml.safe_load((ROOT / 'halls/semi/modules/MOD-SEMI-0603-SV.yaml').read_text(encoding='utf-8'))['body']
    for k in ('problem', 'problem_easy', 'problem_hard', 'example'):
        v = b[k]['vars']
        n = v['Phi']['value'] / (v['t']['value'] * 1e-4)
        assert 2e15 <= n <= 3e16, f'{k} 濃度 {n:.2g}'
        if 'answer' in b[k]:
            assert abs(b[k]['answer'] * 1.6e-19 * 1200 * v['Phi']['value'] - 1) < .01, k


def test_engineer_questions_follow_what_was_found():
    """31 題查證後的改寫（realism/audit_ask.md）：匯出到遊戲的檔案也要跟著變"""
    t = {f: (V6 / f).read_text(encoding='utf-8') for f in ('mods.data.js', 'items.js', 'st/u1.js', 'st/u3.js', 'st/u4.js', 'st/u6.js', 'st/u7.js', 'st/u8.js', 'st/proof2.js', 'story.js', 'chip.js', 'chip.model.js', 'ops.js')}
    for f, old in [('mods.data.js', '合格的晶粒照常送封裝，把 map'), ('st/u3.js', '助聽器'), ('st/u7.js', '藍牙耳機'), ('st/u7.js', '遙控器'), ('st/proof2.js', '電動車的功率模組：碳化矽晶粒 4'), ('story.js', '用強光'), ('chip.js', '蓋子是關著的')]:
        assert old not in t[f], f'{f} 還寫著 {old}'
    for f, new in [('mods.data.js', '這批先扣住，把 map'), ('st/u4.js', '每次都把打光的角度調到最合適'), ('st/u6.js', '進氣和抽氣的閥都關上'), ('chip.model.js', '20 到 50 奈米'), ('ops.js', '看散射的光找灰塵')]:
        assert new in t[f], f'{f} 少了 {new}'
