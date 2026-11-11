from pathlib import Path
from docx import Document

root = Path('/Users/ssyan110/Development/vinh-uni-teaching-assistant').resolve()
path = (root / 'course/offerings/2026-fall/assessment/y2-midterm-2026/二年级学期教师手册-期中调整审阅稿.docx').resolve()
assert path.is_relative_to(root) and path.is_file()
doc = Document(path)
paragraph = doc.paragraphs[52]
assert '本周安排第6课活动80分钟、期中听力35分钟、个人口语85分钟' in paragraph.text
paragraph.runs[0].text = (
    '原预算为第6课活动80分钟、期中听力35分钟、个人口语85分钟；下表时序暂定，须以考试完整试跑调整。'
    '现有50题候选音频各播一次约33分22秒，不含发卷、读题、答题、切换和收卷；部分文件可能已有重复，35分钟尚未证实。'
    '若试跑确认200分钟内无法完成，考试当天占用更多时间，第6课未完成的实体教学与教材练习另在后续课堂补足，并重新安排后续课时。'
    '听力覆盖《初级起步篇 I、II》和《准中级加速篇 I》考前实际学过的语言，不限定主题；优先选用 HSK 或 TOCFL 原题及对应原音。'
    '对话不由教师朗读；独白在没有其他办法时才考虑教师朗读。'
)
for run in paragraph.runs[1:]:
    run.text = ''
cell = doc.tables[24].rows[0].cells[1]
assert cell.text == '时间'
cell.paragraphs[0].runs[0].text = '时间（暂定）'
doc.save(path)
check = Document(path)
assert len(check.paragraphs) == 94 and len(check.tables) == 45
assert '约33分22秒' in check.paragraphs[52].text and '后续课堂补足' in check.paragraphs[52].text
assert check.tables[24].rows[0].cells[1].text == '时间（暂定）'
print('Updated review document; structure and timing checks passed.')
