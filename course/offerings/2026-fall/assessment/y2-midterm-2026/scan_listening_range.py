#!/usr/bin/env python3
"""Conservative lexical triage; never establishes a student's taught scope."""
import csv
import re
import subprocess
import sys
from pathlib import Path

root = Path('/Users/ssyan110/Development/vinh-uni-teaching-assistant')
output = root/'course/offerings/2026-fall/assessment/y2-midterm-2026/tocfl-a3-50-review/qa/50题词语自动初查.md'
src = root/'lessons/boya-elementary-i/lesson-15/10-design/assessment/w07-l04-l15-20261022/source/A3-listen.pdf'
vocab = root/'.agent/runs/next-semester-pilot-repair-20261027/staging/vocabulary-before-repair/csv/vocabulary_occurrences.csv'
specs = root/'.agent/runs'
sys.path.insert(0, str(root/'.agent/runs/w04-kokoro-samples-20261010/kokoro-env/lib/python3.12/site-packages'))
import jieba
jieba.dt.tmp_dir = str(output.parent)
jieba.setLogLevel(40)
raw = subprocess.check_output(['pdftotext','-layout',str(src),'-']).decode('utf8')
swift = 'import Foundation; let s=String(data:FileHandle.standardInput.readDataToEndOfFile(),encoding:.utf8)!; print(s.applyingTransform(StringTransform("Traditional-Simplified"),reverse:false) ?? s)'
text = subprocess.check_output(['swift','-e',swift], input=raw.encode('utf8')).decode('utf8')
matches = list(re.finditer(r'(?m)^\s*(\d{1,2})[.．]\s',text))
assert [int(x.group(1)) for x in matches] == list(range(1,51)), [x.group(1) for x in matches]
v = {}
with vocab.open(encoding='utf-8-sig',newline='') as f:
 for row in csv.DictReader(f):
  word=row['word'].strip()
  if word:
   v.setdefault(word,set()).add(f"{row['volume']}L{row['lesson_number']}")
for word in v: jieba.add_word(word, freq=100000)
quasi=[]
for n in range(1,7):
 f=specs/f'finalized-l{n:02}-g1-full/compiled/lesson-spec.lock.json'
 quasi.append(f.read_text(encoding='utf8') if f.exists() else '')
lines=['# A3 50题听力文本词语自动初查','','供教师筛查；仅对官方文字稿分词检索，未校对音频、图片、书面选项、真实教学或掌握。字词切分、OCR、语义和词库缺漏都会造成误差；未命中不等于未学，单字或词语命中也不代表同义项已教。教材主题不作为准入条件。','','初级 I–II 使用修复前词语出现表；准中级 L1–6 使用历史课件 JSON 字符串检索，不代表当前课件或已学事实。','', '| 题号 | 初级词库命中（课次） | 准中级历史课件含该词（课次） | 其他分词（需人工判断） |','|---:|---|---|---|']
stop={'提问','先生','小姐','什么','怎么','哪里','这个','那个','没有','一个','我们','他们','你们','自己','可以','这样','时候','因为','所以','是不是','现在','已经','真的','还是','还有','如果','可是','好不好','对不起','没问题','请问','很好','今天','明天','昨天','以后','以前','再见','不好意思','不要','知道','觉得','可能','所以','比较','为什么','这些','那些','这样','那个','这位','这儿','他们','一次','一下','第一','第二','第三','第四','部分','回答','问答','理解','对话','以下','谢谢','老师','学生','朋友','先生','这位'}
for i,m in enumerate(matches):
 n=int(m.group(1)); chunk=text[m.end():matches[i+1].start() if i<49 else len(text)]
 chunk=re.sub(r'(?m)^(男|女\s*\d?|提问)\s*[:：]?',' ',chunk)
 tokens=[]
 for token in jieba.lcut(chunk):
  token=token.strip()
  if not re.fullmatch(r'[\u3400-\u9fff]{2,}',token) or token in stop or token in tokens: continue
  tokens.append(token)
 found=[f'{w}({"/".join(sorted(v[w]))})' for w in tokens if w in v]
 second=[f'{w}(L{"/".join(str(k+1) for k,s in enumerate(quasi) if w in s)})' for w in tokens if w not in v and any(w in s for s in quasi)]
 other=[w for w in tokens if w not in v and not any(w in s for s in quasi)]
 lines.append(f'| {n} | {"、".join(found) or "—"} | {"、".join(second) or "—"} | {"、".join(other) or "—"} |')
output.write_text('\n'.join(lines)+'\n',encoding='utf8')
print(f'Wrote {output}, {len(matches)} questions')
