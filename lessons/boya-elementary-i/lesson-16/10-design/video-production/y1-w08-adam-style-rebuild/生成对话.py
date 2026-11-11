from pathlib import Path
import csv
import re
import sys

import numpy as np
import soundfile as sf

output = Path(__file__).resolve().parent
root = next(p for p in output.parents if (p / 'tools/listening-exam/project_speech.py').exists())
sys.path.insert(0, str(root / 'tools/listening-exam'))
from project_speech import RATE, create_speaker

source = root / 'lessons/boya-elementary-i/lesson-16/10-design/research/y1-w08-animation/v02/剧本.md'
text = source.read_text(encoding='utf-8').split('## 学生')[0]
scenes = re.split(r'^### [^\n]+', text, flags=re.M)[1:]
speaker = create_speaker(.93)
roles = {'小安': 'A', '小林': 'B', '店员': 'C'}
(output / '语音片段').mkdir(exist_ok=True)
samples, rows = [], []

def pause(seconds):
    samples.append(np.zeros(round(seconds * RATE), dtype=np.float32))

def stamp(seconds):
    ms = round(seconds * 1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

for scene_number, scene in enumerate(scenes, 1):
    pause(1.0)
    for prefix, line in re.findall(r'^([^\n]+?)：“([^”]+)”', scene, re.M):
        role = ('小安' if '小林倒茶，小安打开盒子' in prefix else
                next((name for name in roles if prefix.startswith(name)), None))
        if role is None:
            raise ValueError(prefix)
        if rows and role != rows[-1]['角色']:
            pause(.3)
        signal = speaker(line, roles[role])
        number = len(rows) + 1
        sf.write(output / '语音片段' / f'{number:02}.wav', signal, RATE, subtype='PCM_16')
        start = sum(len(x) for x in samples) / RATE
        samples.append(signal)
        end = sum(len(x) for x in samples) / RATE
        rows.append({'序号': number, '场次': scene_number, '角色': role, '台词': line, '开始秒': round(start, 3), '结束秒': round(end, 3)})
        pause(.35)
    pause(1.0)

assert len(rows) == 29
sf.write(output / '对白工作稿.wav', np.concatenate(samples), RATE, subtype='PCM_16')
(output / '对白工作稿.srt').write_text('\n\n'.join(
    f"{r['序号']}\n{stamp(r['开始秒'])} --> {stamp(r['结束秒'])}\n{r['台词']}" for r in rows
) + '\n', encoding='utf-8')
with (output / '对白时间表.csv').open('w', encoding='utf-8-sig', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
print(f"Generated {len(rows)} lines, {sum(len(x) for x in samples) / RATE:.2f} seconds.")
