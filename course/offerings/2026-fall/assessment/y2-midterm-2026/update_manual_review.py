from pathlib import Path
from docx import Document
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

root = Path('/Users/ssyan110/Development/vinh-uni-teaching-assistant').resolve()
source = root / 'course/offerings/2026-fall/博雅汉语听说准中级加速篇一/semester-teacher-manual.docx'
target = root / 'course/offerings/2026-fall/assessment/y2-midterm-2026/二年级学期教师手册-期中调整审阅稿.docx'
assert source.resolve().is_relative_to(root) and target.resolve().is_relative_to(root)
assert source.is_file() and not target.exists()
doc = Document(source)
assert len(doc.paragraphs) == 94 and len(doc.tables) == 45

def replace_paragraph(p, value):
    assert p.runs
    p.runs[0].text = value
    for run in p.runs[1:]:
        run.text = ''
    run = p.runs[0]
    run.font.name = 'Times New Roman'
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor.from_string('17324D')
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is not None:
        rfonts.set(qn('w:eastAsia'), 'KaiTi')

def cell(table, row, col, value):
    c = doc.tables[table].cell(row, col)
    replace_paragraph(c.paragraphs[0], value)
    for p in c.paragraphs[1:]:
        for r in p.runs:
            r.text = ''

assert '第10周' in doc.paragraphs[51].text and '第11周' in doc.paragraphs[54].text
replace_paragraph(doc.paragraphs[2], '2026年秋季学期整学期教学计划与教案｜期中调整审阅稿')
replace_paragraph(doc.paragraphs[49], doc.paragraphs[49].text + ' 结合实际进度说明期中考试形式，安排同形式练习。')
replace_paragraph(doc.paragraphs[51], '第10周｜第6课《大岛参加了学校的合唱团》＋期中考试｜11/09–11/15')
replace_paragraph(doc.paragraphs[52], '本周安排第6课活动80分钟、期中听力35分钟、个人口语85分钟；为时间预算，须核对实际完成情况并补足第6课未完成的实体教学与教材练习。考试范围为考前实际教过的第1–6课内容。')
replace_paragraph(doc.paragraphs[54], '第11周｜拟补第6课余项＋第7课《小张热爱登山》＋第8课《孙子和〈孙子兵法〉》｜11/16–11/22')
replace_paragraph(doc.paragraphs[55], '第7、8课及第6课余项的内容量、教材练习和实体课时尚须核算。下表保留原第8课单课活动作为备课参考，四节时间不可直接视为本周最终安排；须据实际情况调整后续周次或确认补课。')

cell(8, 10, 2, '第6课《大岛参加了学校的合唱团》＋期中听力、口语考试（时间待试跑）')
cell(8, 10, 3, '第6课听力记录、双人交流、个人介绍与重说；期中听力答题和个人口语表现。记录教材待补练习。')
cell(8, 10, 4, '打开教材P51–P58；听6-1至6-6；记录参加团队、时间、人物和安排；准备一次集体活动经历或愿望。')
cell(8, 11, 2, '拟补第6课余项＋第7课《小张热爱登山》＋第8课《孙子和〈孙子兵法〉》；时间待核算')
cell(8, 11, 3, '第6课待补内容；第7课个人听力记录、互动与个人说明；第8课文化材料主旨、细节、案例讨论和个人报告。完成量待核算。')
cell(8, 11, 4, '打开教材P59–P67、P68–P76；听7-1至7-6、8-1至8-6；准备一个户外活动问题，并标记一个文化材料讨论问题。')
cell(23, 0, 0, '课前学习：打开教材P51–P58；听6-1至6-6；记录参加团队、时间、人物和安排；准备一次集体活动经历或愿望。提前说明期中考试形式和已教范围。')
rows = [
 ['第1节','0–50分钟','第6课：预习回收与听力，开始口语活动','0–10分钟两人交流爱好；10–40分钟先看题、抓关键词，再听、记录、回答和核对；40–50分钟开始两人采访。','预习回收；个人听力记录；采访记录。'],
 ['第2节','50–100分钟','第6课口语活动、反馈；开始听力考试','50–70分钟完成采访并各自介绍同伴；70–80分钟短修补并重说，记录待补练习；80–100分钟发题、说明并开始听力考试。','个人介绍与重说；教材待补记录；听力答题。'],
 ['第3节','100–150分钟','完成听力考试；开始个人口语考试','100–115分钟完成听力、收卷；115–150分钟轮流口语考试。下一位在独立准备区提前准备。','听力答卷；已考学生的口语记录。'],
 ['第4节','150–200分钟','继续个人口语考试','按名单继续抽题、准备和作答；教师逐人记录评分。准备区须保证题目和回答不被候考学生听见或看见。','其余学生的个人口语记录；缺考记录。'],
]
for i, row in enumerate(rows, 1):
    for j, value in enumerate(row): cell(24, i, j, value)
cell(25, 0, 0, '课前学习：打开教材P59–P67、P68–P76；听7-1至7-6、8-1至8-6；准备一个户外活动问题，标记一个文化材料讨论问题。课堂活动与时间分配待核算。')
cell(26, 0, 1, '原单课参考时间（待重排）')
for i in range(1, 5): cell(26, i, 1, '待核算')
cell(26, 4, 2, '策略案例报告与反馈（原计划参考）')
cell(26, 4, 3, '根据调整后的课时安排报告与反馈；阶段检核和期中考试的关系须核对学校与课程要求。')
cell(37, 6, 1, '大岛参加了学校的合唱团')
cell(37, 6, 4, '第10周；余项待补')
cell(37, 7, 4, '拟第11周；待核算')
cell(37, 8, 4, '拟第11周；待核算')
cell(38, 2, 2, '原计划第11周随第8课完成听力、双人互动、个人说明和一次重做；与本次期中考试及调整后课时的关系待核对。第14周项目反馈中针对性补强。')
cell(41, 5, 1, '课前核对页码、音频和材料；课后检查学生证据；期中考试与第11周阶段检核的关系及课时待核对；第14周嵌入项目反馈，第15周嵌入彩排与补做，第16周依据 Can-Do 证据完成整合评价。')

doc.save(target)
check = Document(target)
assert len(check.paragraphs) == 94 and len(check.tables) == 45
assert '第6课《大岛' in check.paragraphs[51].text
assert '第7课' not in check.tables[8].cell(10, 2).text
assert '尚须核算' in check.paragraphs[55].text
assert '听力考试' in check.tables[24].cell(3, 2).text
print(target)
