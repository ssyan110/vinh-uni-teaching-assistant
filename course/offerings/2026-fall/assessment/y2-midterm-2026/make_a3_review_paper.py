#!/usr/bin/env python3
"""Build review-only paper and answer key from already extracted original A3 assets."""
from pathlib import Path
import json
import re

base = Path('/Users/ssyan110/Development/vinh-uni-teaching-assistant/course/offerings/2026-fall/assessment/y2-midterm-2026').resolve()
pack = base / 'tocfl-a3-50-review'
items = json.loads((pack / 'manifest.json').read_text(encoding='utf8'))['items']
source = (base/'听力50题-官方候选索引-审阅稿.md').read_text(encoding='utf8')
answer = {int(n):a for n,a in re.findall(r'\| A3-(\d+) \| \d+ \| \d+ \| ([A-D])\*? \|',source)}
assert len(items)==50 and len(answer)==50
options = {
41:['晚上可以去哪儿玩','有名的大楼在哪里','这位小姐要去哪儿玩','这附近有什么好吃的东西'],
42:['因为那里的服务很不错','因为那里的菜天天不同','因为小朋友想吃中国菜','因为想让客人吃中国菜'],
43:['要这位先生先排队','要这位先生快去看病','告诉这位先生其他挂号方式','告诉这位先生怎么上网挂号'],
44:['她要搬到附近的郊区','她来帮林太太买东西','她要送礼物给林太太','林太太请她送东西到郊区'],
45:['因为这支手机不贵','因为她想和哥哥一样','因为她喜欢手机里的音乐','因为她哥哥要送她黑色手机'],
46:['要回美国去了','三天前来美国玩儿','想请何小姐跟他一起回去','这三天带着何小姐到处走走'],
47:['她不想送东西给朋友','她不想答应对方的要求','她不想让朋友觉得麻烦','她想知道要帮对方带多少东西'],
48:['这位小姐曾经教过张强','这位小姐很高兴看见张强','张强对这位小姐印象深刻','张强希望能和这位小姐一起上课'],
49:['早点出门比较安全','晚上去爬山很危险','等到星期六再决定','这种季节最好别爬山'],
50:['她的生日快到了','她快要四十岁了','老师的年纪比她大','老师已经四十岁了'],
}
student=['# 二年级期中听力：50题候选卷','', '**教师审阅稿：尚未完成语言范围、图片和听力核验，不可作为正式试卷发放。**','','姓名：________　班级：________　学号：________','','第1—10题：看图片，听问题和三个选项，选择一个答案。','','第11—40题：看每题三张图片，听对话，选择符合对话或问题的图片。','','第41—50题：看四个选项，听对话和问题，选择一个答案。','','每段录音的播放次数和答题时间，以正式试播后确定的考试说明为准。','']
for it in items:
 n=it['number']; student.extend([f'## 第{n}题',''])
 if n<=40:
  student.extend([f'![第{n}题原题图片]({it["picture"]})','','答案： A　B　C',''])
 else:
  student.extend([f'{letter}. {text}' for letter,text in zip('ABCD',options[n])]);student.append('')
teacher=['# 二年级期中听力：50题教师答案候选','', '**仅供审阅：逐题语义、原音完整性、图题、实际已教范围和答案尚未完全核验，不可计分施测。**','','来源为 TOCFL Band A 第三辑模拟题；题目顺序及原音索引保持原卷。第41—50题文字由原题转换为简体，须逐项校对含义和顺序。','','| 题号 | 答案 | 原音 | 题图或原卷 | 特别事项 |','|---:|:---:|---|---|---|']
for it in items:
 n=it['number']; note='官方答案表题号疑似误印，须独立验证' if n==34 else '高语言负荷，优先复核' if n in [18,33,42,43,48,49] else '待核词汇、原音及答案'
 target=it['picture'] or '原题本第16–17页'
 teacher.append(f'| {n} | {answer[n]} | {it["audio"]} | {target} | {note} |')
teacher.extend(['','原始音频未经裁剪：每个文件可能包括重复、题号或等待。不可机械再播两遍，需逐段试听后确定播放方式。原始音频合计34分51秒，未含考试操作，不能确认符合35分钟。',''])
for filename, lines in [('听力50题-学生候选卷.md',student),('听力50题-教师候选答案.md',teacher)]:
 path=pack/filename
 if path.exists(): raise SystemExit(f'Refusing overwrite {path}')
 path.write_text('\n'.join(lines)+'\n',encoding='utf8')
print('Wrote 50-question candidate student paper and teacher key')
