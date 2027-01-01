"""剪開場影片：python build/intro.py 輸出資料夾。
產出 intro.mp4（遊戲用，沒有字也沒有聲音，字幕和音樂由遊戲放）、intro.webp（第一格）。
要換鏡頭，只改 SHOTS：每一格是（檔名, 從第幾秒, 取幾秒, 播多久, 起點框, 終點框）。圖片的前兩個時間不用。
框是（中心 x, 中心 y, 放大倍數），0 到 1，倍數 1 是剛好填滿直式畫面。"""
import subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image

V6 = Path(__file__).resolve().parent.parent
W, H, FPS, FADE = 720, 1280, 24, 6      # 鏡頭之間交疊 6 格，約四分之一秒
SHOTS = [
    # 開場的謎題：這三樣有什麼一樣？N38 到 N40（螢光棒、交通卡、狗狗）到了，就換掉這三格，秒數不變，TALK 前三句跟著改
    ('use_fly', 0, 3, 1.5, (.60, .5, 1.0), (.58, .46, 1.1)),                # 會飛的計程車
    ('use_robot', 2, 3, 1.5, (.60, .5, 1.0), (.60, .46, 1.12)),             # 機器人
    ('use_moon', 0, 4, 2.5, (.37, .5, 1.0), (.37, .52, 1.14)),              # 月球車
    ('film_c', 2.5, 5.5, 4.3, (.5, .5, 1.0), (.5, .5, 1.0)),                # 打開來 → 晶片 → 細線
    ('dusk', 0, 0, 1.6, (.62, .5, 1.1), (.60, .45, 1.0)),                   # 廠區外面
    ('ship', 0, 1.2, 1.5, (.5, .5, 1.0), (.5, .5, 1.1)),                    # 走道、天車
    ('p_dev', 1, 1.5, 1.3, (.48, .5, 1.0), (.48, .5, 1.1)),                 # 晶圓轉動
    ('p_expo', 0, .9, 1.2, (.5, .5, 1.0), (.5, .5, 1.06)),                  # 曝光
    ('test', 0, 0, 1.9, (.27, .5, 1.0), (.235, .36, 1.55)),                 # 螢幕上紅了一片
    ('film_b', 3, 2.2, 2.0, (.42, .42, 1.25), (.41, .38, 1.5)),             # 抬頭看你
    ('sem', 0, 0, 2.0, (.5, .5, 1.0), (.5, .45, 1.14)),                     # 找線索
    ('p_etch', 1, 1, .95, (.5, .5, 1.0), (.5, .5, 1.05)),                   # 親手做
    ('p_pack', .6, 2.2, 1.35, (.52, .5, 1.0), (.56, .5, 1.05)),
    ('in_chip', 0, 0, 1.5, (.55, .62, 1.05), (.55, .70, 1.3)),
    ('in_cab', 0, 0, 2.1, (.22, .30, 1.6), (.24, .42, 1.12)),                  # 帶走證明
    ('hub_explore', 0, 3, 3.0, (.5, .5, 1.0), (.5, .5, 1.0)),               # 最後一格＝首頁轉盤的那張卡
]


def frames(name, a, take, n):
    """這一格要用的原始畫面：影片照時間取樣，圖片就是同一張"""
    clip = V6 / f'film/{name}.mp4'
    if not take:
        return [Image.open(V6 / f'img/{name}.webp').convert('RGB')] * n
    w, h = map(int, subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', str(clip)], capture_output=True, text=True, check=True).stdout.strip().split(','))
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(a), '-i', str(clip), '-t', str(take), '-r', str(FPS), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    f = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    return [Image.fromarray(f[min(len(f) - 1, round(i * (len(f) - 1) / max(1, n - 1)))]) for i in range(n)]


def shot(name, a, take, sec, p, q):
    n = round(sec * FPS)
    for i, im in enumerate(frames(name, a, take, n)):
        t = i / max(1, n - 1)
        x, y, z = (u + (v - u) * t for u, v in zip(p, q))
        k = min(im.width / W, im.height / H) / z
        w, h = W * k, H * k
        left, top = min(max(x * im.width - w / 2, 0), im.width - w), min(max(y * im.height - h / 2, 0), im.height - h)
        yield np.asarray(im.resize((W, H), Image.LANCZOS, box=(left, top, left + w, top + h)), np.float32)


def main(out):
    out = Path(out)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-crf', '27', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(out / 'intro.mp4')], stdin=subprocess.PIPE)
    tail, at, n = [], 0, 0
    for s in SHOTS:
        f = list(shot(*s))
        print(f'{n / FPS:5.2f} 秒　{s[0]}')
        for i, t in enumerate(tail):
            m = (i + 1) / (len(tail) + 1)
            f[i] = t * (1 - m) + f[i] * m
        last = s is SHOTS[-1]
        body, tail = (f, []) if last else (f[:-FADE], f[-FADE:])
        if not n:
            Image.fromarray(body[0].round().astype(np.uint8)).save(out / 'intro.webp', quality=82)
        for x in body:
            enc.stdin.write(x.round().astype(np.uint8).tobytes())
            n += 1
    enc.stdin.close()
    enc.wait()
    print(f'{n / FPS:5.2f} 秒　結束')
    return enc.returncode


if __name__ == '__main__':
    sys.exit(main(sys.argv[1]))
