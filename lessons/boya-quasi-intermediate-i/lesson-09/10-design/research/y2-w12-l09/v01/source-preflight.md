# 二年级 W12 第9课来源预检

状态：研究准备；尚未完成本次真实 ChatGPT 研究，未编写新活动、学生稿、教师稿或 OpenSlide。范围：2026-fall，LT_01／LT_02／LT_03，`boya-quasi-intermediate-i:lesson-09`，`y2-w12-l09`。

## 本次读取的依据

- 排课依据：`course/offerings/2026-fall/博雅汉语听说准中级加速篇一/2026-fall-排课基线与第7课整理-20261102.md`。W12安排第9课《北方菜和南方菜》；学校期中考试周未定。200分钟仅为四节预算，须核实实际可用课时。
- 教材结构：`lessons/boya-quasi-intermediate-i/lesson-09/00-source/canonical-source.json`，SHA-256 `c928011dfed526c506af0c73ab0dd420bb0eba07f43938f179c08743c60b0da1`。包含词语、词语理解、句子听辨、三段短文、常用表达和综合练习；不得把旧PPT内容倒推为本次新活动依据。
- 原教材：`textbooks/boya-quasi-intermediate-i/source/raw/博雅汉语听说-准中级加速篇I.pdf`；教材印刷页与PDF页关系见canonical的 `page_map`。
- 配套听力文本及参考答案：`textbooks/boya-quasi-intermediate-i/source/raw/博雅汉语听说-准中级加速篇I-听力文本及参考答案.pdf`；页码定位和不确定项保留在canonical，不擅自补开放题答案。
- 本地音频：`textbooks/boya-quasi-intermediate-i/source/audio/lesson-09/`，本次确认六个MP3文件存在；本次未人工试听或重跑音频解码，文件存在不代表语义或教室播放验收。

## 当前来源状态与存储差异

canonical内历史 `review.status` 为 `source_audit_in_progress`。同时 `course/lesson-registry.json` 的教材级 `completion_record` 记载Adam于2026-09-08确认全12课来源包、完成版PPTX和review完成。对应完成确认文件在本工作树缺失，本次按项目规则用 `git show vinh-uni-main:course/textbook-completion-confirmation-2026-09-08.md` 只读查看；其中本课canonical绑定哈希与当前文件相符。因此保留历史来源完成确认，不以旧字段倒推为用户尚未确认，也不把来源确认当成新活动批准。

canonical原有未结说明仍可用于定位复核边界：
- 六段音频文件存在、bytes、SHA-256、ffprobe 时长和解码已核对；教师逐段播放、语义听核和课堂设备播放尚未完成。
- 扫描教材 PDF 无可用文字层；最终来源批准需由 Adam 对视觉转录、教材页码和答案证据确认。
- source-inventory 的答案 PDF 页码字段与本次视觉渲染的印刷页脚存在偏移（见 page_map.answer_visual_locator），需确认编号口径。
- 开放式口语、综合表格与拓展练习没有唯一标准答案，不补写答案。

`docs/workflow/canonical-workflow-contract.md`及`docs/workflow/boya-textbook-source-database.md`要求多课工作先有全教材单一SQLite主库及资料库审核。已在当前教材树含忽略文件清单中检查，未找到 `source/derived/teaching-materials-database.sqlite`、其他sqlite/sqlite3/db文件或派生资料库证据；lesson registry也未给本教材登记source_database。现有JSON及历史完成记录不能自行伪称SQLite审核。完成确认的边界也写明：“新 textbook 的 review/research workflow 仍作为下一本教材的 preparation workflow，独立处理。”这与现行通用资料库要求存在适用范围及存储差异，应先核对流程适用性；不能据此推翻已确认教材或擅自要求重新批准。本次不建平行主库、不转换来源、不改历史批准。无论此差异如何处理，新课堂活动仍必须先有本次真实ChatGPT研究。

## 待执行

`prompt.md`仅为待提交提示，不是实际会话证据。真实ChatGPT入口可用后，提交提示、保存原始提示全文、完整回复与实际会话链接，逐条核对外部来源，再写活动改写对照、完整学生/教师审阅包及coverage_check，最后运行classroom-research门禁。没有完整回复时不创建captured研究记录，不得把本预检标成研究通过。

本次只核对现存来源与约束，未重新视觉核对扫描页、试听音轨或开展课堂试教。原生可编辑、拖动与保存重开属于内容批准后的生产验收，不属于本包完成状态。
