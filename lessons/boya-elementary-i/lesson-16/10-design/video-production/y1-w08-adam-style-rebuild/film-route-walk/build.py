from pathlib import Path
import csv, json

p = Path(__file__).resolve().parent
rows = list(csv.DictReader((p.parent / '对白时间表.csv').open(encoding='utf-8-sig', newline='')))
for r in rows:
    r['开始秒'] = float(r['开始秒'])
    r['结束秒'] = float(r['结束秒'])
    r['场次'] = int(r['场次'])
    r['序号'] = int(r['序号'])
(p / 'cues.js').write_text('window.CUES='+json.dumps(rows,ensure_ascii=False)+';', encoding='utf-8')
