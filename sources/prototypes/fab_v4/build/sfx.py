# 遊戲的音效與環境音：全部用數學合成，沒有外部錄音。依據在 realism/evidence_sound.md
# 用法：python3 build/sfx.py（需要 numpy 與 ffmpeg），輸出到 snd/*.mp3
import numpy as np, subprocess, os
SR = 44100; rng = np.random.default_rng(27); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'snd')
tt = lambda T: np.arange(int(SR * T)) / SR

def noise(T, amp):
    """照頻譜形狀做雜訊。整段剛好一圈，頭尾接得起來"""
    n = int(SR * T); f = np.fft.rfftfreq(n, 1 / SR); a = np.array(amp(np.maximum(f, 1))); a[f < 30] = 0
    x = np.fft.irfft(a * np.exp(2j * np.pi * rng.random(len(f))), n); return x / np.sqrt((x ** 2).mean())
lp = lambda f, c, n=2: 1 / (1 + (f / c) ** (2 * n)) ** .5
hp = lambda f, c, n=2: 1 / (1 + (c / f) ** (2 * n)) ** .5
band = lambda f, c, w: np.exp(-.5 * (np.log2(f / c) / w) ** 2)

def hum(T, fs, wob=.12):
    """一組低鳴。頻率取整到一圈剛好整數個週期"""
    t = tt(T); x = 0
    for f, g in fs:
        f = round(f * T) / T; k = rng.integers(1, 4); x = x + g * np.sin(2 * np.pi * f * t + rng.random() * 6.3) * (1 + wob * np.sin(2 * np.pi * k / T * t + rng.random() * 6.3))
    return x / np.sqrt((x ** 2).mean())
def env(T, a, r): t = tt(T); return np.sin(np.clip(t / a, 0, 1) * np.pi / 2) ** 2 * np.sin(np.clip((T - t) / r, 0, 1) * np.pi / 2) ** 2
def put(x, y, at, g=1): i = int(at * SR); y = y[:len(x) - i]; x[i:i + len(y)] += g * y; return x
def tick(T, fs, d, nz=0, c=3000): t = tt(T); return sum(g * np.sin(2 * np.pi * f * t) for f, g in fs) * np.exp(-t / d) + nz * noise(T, lambda f: band(f, c, .7)) * np.exp(-t / (d * .5))
fade = lambda x, a=.004, r=.03: x * env(len(x) / SR + 1e-9, a, r)[:len(x)]

S = {}
# ── 環境音（可循環）──
S['amb_fab'] = .92 * noise(16, lambda f: f ** -.55 * hp(f, 90) * lp(f, 900, 1) * lp(f, 5000)) + .30 * hum(16, [(118, 1.25), (236, .85), (354, .4), (472, .22), (590, .15)])
S['amb_grow'] = .70 * noise(16, lambda f: f ** -.5 * hp(f, 150) * lp(f, 900, 1) * lp(f, 3000)) + .55 * hum(16, [(120, .45), (240, .8), (360, .8), (480, .6), (600, .5), (720, .35)], .06)
w = noise(20, lambda f: band(f, 330, 1.0) * lp(f, 1500)); t = tt(20); S['amb_wind'] = w * (.62 + .22 * np.sin(2 * np.pi * t / 20 * 2) + .14 * np.sin(2 * np.pi * t / 20 * 3 + 1.7) + .08 * np.sin(2 * np.pi * t / 20 * 7 + .4))
# ── 擬真音效 ──
S['m3'] = (.8 * noise(7, lambda f: f ** -.5 * hp(f, 120) * lp(f, 1600, 1) * lp(f, 6000)) + .75 * hum(7, [(150, 1), (300, .9), (452, .5), (600, .35), (903, .15)], .03)) * env(7, .9, 1.6)      # 平穩、沒有節拍、沒有雜音
t = tt(3.2); jets = noise(3.2, lambda f: band(f, 1700, 1.25) * hp(f, 250)); turb = np.interp(t, np.linspace(0, 3.2, 40), 1 + .13 * rng.normal(size=40)); shape = np.clip(t / .25, 0, 1) ** 1.5 * np.clip((2.3 - t) / .45, 0, 1) ** 1.5
S['blow'] = put(jets * turb * shape + .25 * noise(3.2, lambda f: f ** -.6 * lp(f, 400)) * shape, tick(.12, [(210, 1), (520, .5), (1310, .25)], .018, .5, 2200), 2.75, .55)      # 噴嘴強風→停→門鎖鬆開；沒有警報
t = tt(3.4); up = np.clip((t - .12) / 1.2, 0, 1); S['fire'] = put(hum(3.4, [(120, .45), (240, .8), (360, .8), (480, .65), (600, .55), (720, .4)], .02) * up * env(3.4, .05, 1.1) * .6 + .35 * noise(3.4, lambda f: f ** -.5 * hp(f, 150) * lp(f, 900, 1) * lp(f, 3000)) * up * env(3.4, .05, 1.1), tick(.14, [(160, 1), (410, .5), (980, .3)], .022, .5, 1800), .02, .9)      # 開關→電熱的低鳴慢慢上來；沒有火焰。放了區熔爐才播
t = tt(.95); trem = .5 + .5 * np.sign(np.sin(2 * np.pi * 16 * t)); trem = np.convolve(trem, np.ones(220) / 220, 'same'); r1 = (np.sin(2 * np.pi * 850 * t) * trem + np.sin(2 * np.pi * 1060 * t) * (1 - trem)) * env(.95, .01, .06); x = np.zeros(int(SR * 2.9)); put(x, r1, .02); S['ring'] = put(x, r1, 1.75)
t = tt(1.1); sc = noise(1.1, lambda f: band(f, 2300, .9)) * (1 + .35 * np.interp(t, np.linspace(0, 1.1, 90), rng.normal(size=90))); S['stone'] = (sc + .5 * noise(1.1, lambda f: band(f, 420, .6))) * env(1.1, .18, .35)
t = tt(1.3); glide = 300 + 40 * np.sin(np.pi * np.clip(t / 1.1, 0, 1)); ph = 2 * np.pi * np.cumsum(glide) / SR; S['print'] = (.15 * np.sin(ph) + .05 * np.sin(2 * ph) + .8 * noise(1.3, lambda f: band(f, 700, 1.1))) * env(1.3, .22, .5)      # 平順的移動聲，不是一發一發
# ── 介面音效（不代表真實物件）──
S['dial'] = tick(.09, [(1250, .6), (2480, .35), (430, .5)], .010, .35, 3500)
x = np.zeros(int(SR * .42)); put(x, noise(.22, lambda f: band(f, 3400, .8)) * env(.22, .05, .12), 0, .5); S['card'] = put(x, tick(.12, [(330, 1), (640, .3)], .02, .4, 1500), .2, .8)
S['stamp'] = tick(.4, [(110, .8), (196, .8), (330, .5), (560, .25)], .06, .6, 900)
bell = lambda f, T, d: sum(g * np.sin(2 * np.pi * f * k * tt(T)) * np.exp(-tt(T) / (d / k ** .7)) for k, g in ((1, 1), (2, .28), (3, .10))) * np.clip(tt(T) / .006, 0, 1)
x = np.zeros(int(SR * .8)); put(x, bell(587.3, .7, .16), 0, .8); S['ok'] = put(x, bell(880, .65, .2), .1)
S['hint'] = bell(392, .5, .14) * .9 + 0
# 響度：環境音最低，擬真音效居中，介面音效短而輕（dBFS，方均根取最響的 0.4 秒）
LV = dict(amb_fab=-31, amb_grow=-34, amb_wind=-31, m3=-24, blow=-23, fire=-24, ring=-26, stone=-28, print=-27, dial=-30, card=-28, stamp=-23, ok=-25, hint=-28)
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k, x in S.items():
        amb = k.startswith('amb')
        if not amb: x = fade(x, .003, .04)
        w = min(int(.4 * SR), len(x)); c = np.cumsum(np.r_[0, x ** 2]); x = x / np.sqrt(((c[w:] - c[:-w]) / w).max()) * 10 ** (LV[k] / 20); x *= min(1, 10 ** (-10 / 20) / np.abs(x).max())      # 尖峰不超過 -10 dBFS，不嚇人
        if amb: p = int(.25 * SR); x = np.r_[x[-p:], x, x[:p]]      # 前後各多接 0.25 秒，程式在中間循環，避開 mp3 的補白
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-b:a', '128k' if amb else '64k', '-map_metadata', '-1', f'{OUT}/{k}.mp3'], input=x.astype('<f4').tobytes(), check=True)
        print(f'{k:9s} {len(x) / SR:5.2f}s peak {20 * np.log10(np.abs(x).max()):.1f} dBFS')
