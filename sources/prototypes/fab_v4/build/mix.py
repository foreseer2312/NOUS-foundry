"""把生成好的原曲剪成遊戲用的檔案：python3 build/mix.py 原曲資料夾
音樂 −20 LUFS、96 kbps；音效對齊原本合成版的響度。原曲不放進程式庫。"""
import re, subprocess, sys, os
S, O = sys.argv[1], os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'snd')
def ff(*a): return subprocess.run(['ffmpeg', '-hide_banner', '-y', *a], capture_output=True, text=True, check=True).stderr
def lufs(f, af='anull'): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', ff('-i', f, '-af', af + ',ebur128', '-f', 'null', '-'))[-1])
trim = lambda a, b, i=.05, o=1.5: f'atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d={i},afade=t=out:st={b - a - o}:d={o}'
MUS = {  # 遊戲檔名: (原檔, 濾鏡)
    'mus_alarm': ('mus_alarm', trim(0, 63.6)),
    'mus_case2': ('mus_case2', trim(0, 90)),
    'mus_sand': ('mus_sand', trim(0, 90)),
    'mus_base': ('base', trim(3, 60.6, .8)),
    'mus_fan': ('fanfare', trim(0, 9, .02, .5)),
    # 主和弦打開前 1.6 秒開始，停在主和弦上，再接回原曲自己的尾音
    'mus_found': ('mus_found', 'asplit[a][b];[a]' + trim(14.4, 30.6, .3, .01) + '[x];[b]atrim=50.4:55,asetpts=PTS-STARTPTS[y];[x][y]acrossfade=d=1:c1=tri:c2=tri,afade=t=out:st=18.6:d=1.2')}
for n, (src, af) in MUS.items():
    f, t = f'{S}/{src}.mp3', f'{O}/.{n}.wav'; ff('-i', f, '-filter_complex', af, '-ar', '44100', '-ac', '2', t)
    ff('-i', t, '-af', f'volume={-20 - lufs(t):.2f}dB,alimiter=limit=0.89:level=0', '-map_metadata', '-1', '-b:a', '96k', f'{O}/{n}.mp3'); os.remove(t); print(n, lufs(f'{O}/{n}.mp3'))
SFX = {'ok': (['X04'], -22), 'hint': (['X05'], -23.5), 'stamp': (['X03', 'X02'], -22)}  # 結案章＝蓋章，0.35 秒後接「啊哈」
def peak(f):  # 最大的 0.1 秒有多響
    import numpy as np; x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-f', 'f32le', '-ac', '1', '-ar', '44100', '-'], capture_output=True).stdout, '<f4'); return 10 * np.log10(max(np.mean(x[i:i + 4410] ** 2) for i in range(0, max(1, len(x) - 4410), 441)))
for n, (src, db) in SFX.items():
    t = f'{O}/.{n}.wav'; parts = []
    for i, s in enumerate(src): p = f'{O}/.{n}{i}.wav'; ff('-i', f'{S}/{s}.mp3', '-af', f'silenceremove=start_periods=1:start_threshold=-45dB,volume={db - (3 if i else 0) - peak(f"{S}/{s}.mp3"):.2f}dB,adelay={i * 350}', '-ac', '1', '-ar', '44100', p); parts.append(p)
    ff(*sum((['-i', p] for p in parts), []), '-filter_complex', f'amix={len(parts)}:duration=longest:normalize=0,alimiter=limit=0.89:level=0', t)
    ff('-i', t, '-map_metadata', '-1', '-b:a', '64k', f'{O}/{n}.mp3'); [os.remove(p) for p in parts + [t]]; print(n, round(peak(f'{O}/{n}.mp3'), 1))
