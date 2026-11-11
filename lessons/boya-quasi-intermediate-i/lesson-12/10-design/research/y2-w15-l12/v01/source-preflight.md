# W15 第12课研究前核对

状态：来源盘点记录；初始阻断已解除，本轮真实研究与审阅稿现已补齐，见下方更新。

核对时间：2026-11-05T16:56:32.592866+07:00

## 范围与时间

- offering：`2026-fall`；班级：`LT_01/LT_02/LT_03`。
- lesson_key：`boya-quasi-intermediate-i:lesson-12`；课名：《散步》。
- 排课基线：W15，12/14–12/20。本周4节、名义200分钟，同时包含第12课与期末准备／彩排。课程基线没有分别规定分钟数，不能擅自把200分钟全部分给新课，也不能把彩排安排到额外课时；须研究可调整的时间方案并标明假设。
- 当前排课依据：`dashboard/semester-schedules.js` 与 `course/offerings/2026-fall/博雅汉语听说准中级加速篇一/2026-fall-排课基线与第7课整理-20261102.md`；计划不代表课堂已完成或学校考试日期已确认。

## 已查来源

- `lessons/boya-quasi-intermediate-i/lesson-12/00-source/canonical-source.json`：存在，SHA-256 `9a8767c6e2ad68e32f5c8757ea47004f5af3461004cae0bfb47a860f9d328afe`
- `textbooks/boya-quasi-intermediate-i/source/raw/博雅汉语听说-准中级加速篇I.pdf`：存在，SHA-256 `39899d0f400e187f57c16db821f8f4c207f936eae0e4fbfe3cab52c02bfea806`
- `textbooks/boya-quasi-intermediate-i/source/raw/博雅汉语听说-准中级加速篇I-听力文本及参考答案.pdf`：存在，SHA-256 `3c21e1574b0187259769799d183eca78a60a515b5b7fce202eda9e9ade2c20b8`

- 教材印刷P105–P113；教材PDF第118–126页；答案PDF第28–29页。
- 当前canonical-source记录`approved_by_adam`，批准时间`2026-09-04T15:53:03+07:00`。此为历史教材来源状态，不授权本轮新活动。
- 本次读取结构化文本及其页码关系，未重新视觉核对整课扫描页，未试听音频。Audio 12-1至12-6在快照中均为`pending_teacher_playback`；不能把技术解码通过当成人工试听。
- 清单：27个词语；inventory称21项grammar_pattern，但common_expressions实际只有18条。未改写源文件或补造3条，后续需对照教材P108–112核对计数口径。
- 三篇听说材料：公园散步；走大路还是走小路；阳光下的一家人。

## 来源资料库边界

已读`docs/workflow/boya-textbook-source-database.md`。来源审计agent未找到本教材的`source/derived/teaching-materials-database.sqlite`或资料库审核证据。`course/lesson-registry.json`另有2026-09-08全12课历史完成记录；拥有者`course/textbook-completion-confirmation-2026-09-08.md`本地缺失，由审计agent以`git show vinh-uni-main:<path>`只读核对。该历史完成记录明确把新的教材准备流程限定于下一本教材；较新的通用流程要求SQLite主库与整库审核。两者在本套既有教材上的适用范围及存储形式尚待厘清，不能仅凭本地未找到SQLite就要求重新批准历史教材或撤销既有完成状态。本轮实际阻断是无法执行并保存新活动所需的真实ChatGPT研究；目前仅制作研究输入准备，不交付新增活动审核稿。

## 已读同型参考

实际读取准中级4–5课HTML的第2页路线、第3–4页听记／复述、第7页资料选择、第9页完整六格图；初级13–14课第2–4、7、9页作结构对照。参考不移植主题、HSK标签、固定活动数或旧版听后追问。

- `lessons/boya-quasi-intermediate-i/lesson-04/10-design/open-slide-draft/w09-l04-l05/lesson-04-05-实体课.html`
- `lessons/boya-elementary-i/lesson-13/10-design/open-slide-draft/w06-l13-l14/lesson-13-14-实体课.html`
- 初级11–12课参考文件存在，已核实路径；本次未完成其逐页视觉比对，不声称参考视觉验收通过。

## 研究与交付门禁

`prompt.md`只是待提交的实际研究提示稿，尚未提交ChatGPT。当前不能使用ChatGPT网页：父agent观察到浏览器控制不可用且Mac锁定；本agent未另行尝试绕过。没有回复、真实会话链接、研究记录或门禁PASS，禁止代填。

恢复真实ChatGPT会话后，须保存提交的完整提示、完整回复、会话链接、抓取时间，逐项核对引用；完成后才拟定活动与学生文案。提交审核前须通过`classroom-research`，研究包须含coverage_check，绑定完整学生稿、逐课目标和本轮明确用户要求。文案与教师全文、答案、时间、活动链、实际参考页映射须一起核对；看图故事默认单人、完整六格同屏，学生页不放教师答案。

本轮未制作图片、投影片、学生稿或教师活动全文，未变更来源、批准记录、已完成课件或进度。

## 2026-11-05T17:22:03.943342+07:00执行更新

Chrome真实ChatGPT会话已恢复，两课分别提交并保存完成回复。此文件上方关于无法使用ChatGPT的叙述是初始准备时的观察，现不再作为阻断。实际提交文本为chatgpt-prompt.txt（与较长的待提交prompt.md不同），完整回复为chatgpt-response.txt；会话、保存时间与可见全文长度见capture-metadata.json。研究后的学生／教师稿与映射在对应reviewed/y2-w15-l12-v01-review中，尚未批准，不制作视觉稿。
