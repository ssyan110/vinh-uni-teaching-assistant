from pathlib import Path
from docx import Document

root = Path('/Users/ssyan110/Development/vinh-uni-teaching-assistant').resolve()
path = root / 'course/offerings/2026-fall/assessment/y2-midterm-2026/二年级学期教师手册-期中调整审阅稿.docx'
assert path.resolve().is_relative_to(root) and path.is_file()
doc = Document(path)
p = doc.paragraphs[52]
assert '考试范围为考前实际教过的第1–6课内容' in p.text
text = ('本周安排第6课活动80分钟、期中听力35分钟、个人口语85分钟；为时间预算，须核对实际完成情况并补足第6课未完成的实体教学与教材练习。'
        '听力覆盖《初级起步篇 I、II》和《准中级加速篇 I》考前实际学过的语言，不限定主题；选用 HSK 或 TOCFL 原题及对应原音。'
        '对话不由教师朗读；独白在没有其他办法时才考虑教师朗读。')
p.runs[0].text = text
for run in p.runs[1:]:
    run.text = ''
doc.save(path)
check = Document(path)
assert len(check.paragraphs) == 94 and len(check.tables) == 45
assert '不限定主题' in check.paragraphs[52].text
assert '对话不由教师朗读' in check.paragraphs[52].text
print('审阅稿范围已更新；结构检查通过。')
