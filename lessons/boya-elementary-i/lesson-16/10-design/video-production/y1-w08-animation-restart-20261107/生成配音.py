from pathlib import Path
import csv, re, sys
import numpy as np
import soundfile as sf

out = Path(__file__).resolve().parent
root = next(p for p in out.parents if (p / 'tools/listening-exam/project_speech.py').exists())
sys.path.insert(0, str(root / 'tools/listening-exam'))
from project_speech import RATE, create_speaker

script = (root / 'lessons/boya-elementary-i/lesson-16/10-design/research/y1-w08-animation/v02/剧本.md').read_text().split('## 学生')[0]
scenes = re.split(r'^### [^\n]+', script, flags=re.M)[1:]
speaker = create_speaker(.97)
roles = {'小安': 'A', '小林': 'B', '店员': 'A'}
audio, rows, captions = [], [], []
def silence(seconds):
    audio.append(np.zeros(round(seconds * RATE), dtype=np.float32))
def timestamp(sample):
    ms = round(sample * 1000 / RATE)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
for scene, content in enumerate(scenes, 1):
    silence(1.0)
    for prefix, line in re.findall(r'^([^\n]+?)：“([^”]+)”', content, re.M):
        role = next((r for r in roles if prefix.startswith(r)), None)
        if role is None and '小林倒茶，小安打开盒子' in prefix:
            role = '小安'
        if role is None:
            raise ValueError(prefix)
        if audio and rows and role != rows[-1]['角色']:
            silence(.25)
        signal = speaker(line, roles[role])
        number = len(rows) + 1
        sf.write(out / '配音' / f'{number:02d}.wav', signal, RATE, subtype='PCM_16')
        start = sum(map(len, audio))
        audio.append(signal)
        end = start + len(signal)
        rows.append({'序号': number, '场次': scene, '角色': role, '台词': line, '开始秒': round(start/RATE, 3), '结束秒': round(end/RATE, 3)})
        captions.append(f'{number}\n{timestamp(start)} --> {timestamp(end)}\n{line}')
        silence(.28)
    silence(1.0)
assert len(rows) == 29
sf.write(out / '配音-初版.wav', np.concatenate(audio), RATE, subtype='PCM_16')
(out / '字幕-初版.srt').write_text('\n\n'.join(captions)+'\n')
with (out / '配音时间表.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
