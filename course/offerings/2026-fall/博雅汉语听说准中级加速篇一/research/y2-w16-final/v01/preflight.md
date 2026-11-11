> 当前进展：2026-11-05已恢复ChatGPT访问并完成真实研究，见capture-evidence.json与research-record.json；研究后的内容候选见../../../reviewed/y2-w16-final-v01-review/。以下是访问恢复前的研究准备记录，浏览器阻断已解除；课程级门禁、来源主库和班级实际执行条件仍未解决。

# W16期末整合表现：研究前核对

状态：研究准备；尚未完成ChatGPT研究、活动方案或逐页审阅稿。更新日期：2026-11-05。

## 身份与范围

- offering_id：`2026-fall`
- textbook_id：`boya-quasi-intermediate-i`
- class_scope：`LT_01/LT_02/LT_03`
- artifact_id：`y2-w16-final`
- lesson_keys：`[]`。这是课程层级的期末整合表现，不是教材第13课，也未声明以第12课代替课程身份。
- 基线：W16为12/21–12/27；4节，每节50分钟，净教学200分钟。学校期中考试周未定，期末安排须依各班实际完成范围和可用课时核对。

## 已读取的课程要求

当前本地`semester-teacher-manual.docx`的评量部分规定：期末整合表现使用新听力、综合互动、2–3分钟个人口语和追问回应。口语观察维度是任务完成、可理解度与必要准确度、互动与修补、内容组织与情境适切度。开放题用教师示例／评分面向，不将示例写成唯一标准答案。学习档案保存预习证据、听力记录、互动观察、口语样本、反馈及重做版本。

手册的建议成绩比例为形成性表现30%、阶段听说检核20%、期末整合表现30%、档案与预习20%；这些是建议，尚不能当作院系正式评分规定。阶段检核须在期中后依实际已教内容安排，不能沿用旧概览中的固定第11周。

W16历史概览列出四节的功能：新听力理解、综合互动、个人成段表现、反馈重做与档案。它只提供课程背景，不替代本轮真实研究、具体学生材料或内容批准。本checkout缺少`semester-overview.md`，已通过`git show vinh-uni-main:course/offerings/2026-fall/博雅汉语听说准中级加速篇一/semester-overview.md`只读核对；当前本地教师手册与11月2日基线优先。

## 阻断与可继续范围

1. 主agent报告浏览器实际返回：`Local browser use is disabled in Work settings`；原生App接口返回：`The Mac is locked and automatic unlock could not unlock it.` 本包没有捕获任何研究会话、回复或链接。`chatgpt-prompt.txt`只是待发送提示，不能作为已完成研究证据。
2. 全册来源资料库是逐课审阅稿之前的要求。准中级I的唯一SQLite主库及整库教师审核状态仍待定位核实；这是可用性／审核证据未确认，不能据此否定已有教材来源或既有批准。
3. 当前`check_classroom_research`要求安全且非空的`textbook:lesson`键、研究记录位于覆盖课次的`10-design`、记录覆盖该课。`classroom-native`也要求实际lesson_key及该课批准记录。本课程级`lesson_keys=[]`和本目录不能通过这些课次接口；后续需在课程级门禁支持确定后再提交相应记录。没有伪造lesson13、借用第12课批准或修改门禁。
4. 主agent本轮native可用性检查为`inputs-and-runtime-present`，`production_authorized=false`；该结果不代表本包通过研究、内容批准或原生制作门禁。

恢复真实ChatGPT访问后，先发送已核对提示，保存实际完整回复和真实会话链接，再核对外部来源与班级完成范围。随后才能编写活动方案及学生文案。课程级门禁适配和资料库状态仍须另行解决。当前没有生成`research-record.json`，也没有宣称已提交内容审阅。

## 核对依据

- `course/offerings/2026-fall/offering.json`：W16身份、日期、课时、lesson_keys。
- `course/offerings/2026-fall/博雅汉语听说准中级加速篇一/2026-fall-排课基线与第7课整理-20261102.md`：W09–W16当前顺序、考试改期条件。
- 同目录`semester-teacher-manual.docx`：当前课程评量和记录要求，已直接读取DOCX正文。
- `docs/workflow/boya-textbook-source-database.md`：全册来源主库与整库审阅要求。
- `docs/workflow/classroom-chatgpt-research-gate.md`、`scripts/classroom_research_gate.py`及`scripts/production_gate.py`：真实研究与门禁身份边界。

已从教师执行与不含聊天背景的读者两种角度复读：本页明确区分既有课程要求、未解决证据及下一步；没有学生任务或答案。未进行真实读者测试。
