# 博雅汉语听说·初级起步篇 II 集中来源资料库

班级：2027-spring｜一年级下学期全班｜覆盖第 1–18 课  
资料库版本：0.2.0｜建立日期：2026-11-02

## 权威文件

- 唯一结构化主库：[teaching-materials-database.sqlite](teaching-materials-database.sqlite)
- 由主库生成的只读审阅表：[teaching-materials-database-review.xlsx](teaching-materials-database-review.xlsx)
- 建库脚本：`scripts/build_boya_elementary_ii_teaching_database.py`
- QR／音频核对：`scripts/sync_boya_elementary_ii_qr_audio.py`
- 独立复核报告导入：`scripts/import_boya_elementary_ii_audit_reports.py`
- 审阅表导出：`scripts/export_boya_elementary_ii_database_review.py`
- 第 1 课审核稿导出：`scripts/export_boya_elementary_ii_lesson_review.py`
- 详细的未来执行流程：[`docs/workflow/boya-textbook-source-database.md`](../../../../docs/workflow/boya-textbook-source-database.md)

禁止手工把 XLSX 或 staging 中任一课次 JSON 当作另一份主库。修订应进入数据库并保留来源、状态与修订记录，再从 SQLite 重新导出。当前练习规则是学生页只显示教材原标记、印刷页码和适用音轨，不复制完整题目。

## 数据范围

当前 SQLite 包含以下关系：课程／课次索引、来源文档和输入文件哈希、教材与配套册逐页 OCR、扫描页到印刷页映射、词语／专名及逐课出现、越南文候选、例句候选、活动／练习和页码定位、音轨与活动关系、QR 页面和 1:1 音轨对应、听力文本页、参考答案来源页、逐课来源／重点状态、9 份逐两课独立复核报告、1 份第1课教材标记扫描核对报告、质量问题和词语修订历史。

截至 2026-11-03 最近核对：18 课、286 个来源页记录（教材176页＋配套册109页课程OCR＋1页封底）、466 条词语／专名课次记录（463 个词语／专名）、932 条例句候选、177 组活动提取、95 条活动页定位、230 条活动—音轨关联、280 个本地音轨、18 个二维码、280 条二维码—音轨记录、109 页听力文本／答案来源、9 份逐两课独立复核报告及1份第1课扫描核对报告、20 个来源文档、524 个输入文件哈希记录、18 条质量问题、52 条词语修订记录。详细差异见 [`database-crosscheck-2026-11-03.md`](database-crosscheck-2026-11-03.md)；具体查询结果以 SQLite 当前内容为准。

## 状态与未结事项

- 资料库是来源审阅草稿。机器 OCR、越南文释义、例句和活动标记候选均不是教师批准内容。
- 18 课的 109 页听力文本／答案 OCR 已集中导入并由独立复核员逐页对照扫描，OCR 修订建议集中存入主库的 `content_audit_reports`；原始 OCR 仍保留，需教师审核后才可产生核准逐字稿。
- QR 页面和 280 条出版社轨道已成功读取；每条远端状态为 HTTP 200、`audio/mpeg`，远端与本地 Content-Length 一致。此检查不等于字节级相同，也不等于逐轨人工试听或课堂设备播放。
- 22 条音轨的编号未在 OCR 文本找到精确命中，需继续回看教材页图；第1课原先的4条OCR未命中编号已由扫描页核实。本地音频文件存在，且既有全量解码检查通过。
- 配套册 PDF 114 已在来源页库标成出版封底，不计入第18课课程文本／答案页；`answer_label_ocr_hit` 仅为机器 OCR 字样命中，不能代表扫描页答案状态或答案正确性。
- 第2课词语23–26页码已依教材扫描从P13更正为印刷P14，修改历史保留原值和来源核对依据；仍待教师确认。
- 第1课印刷页1–11的活动标记、页码和可见Audio编号已目视对照扫描，SQLite候选字段已修正，活动组仍保持待教师核对。第1课审核稿v02在修正前生成，练习映射已过期；整库审核后应从当前SQLite重新导出，再用于课次内容审阅。
- 第 3、4 课课名由首页 OCR 形成候选，需人工核对。第 16 课教材印刷页 154–155 缺失；现有配套册替代练习只能作为替代材料审核，不能标成原书页内容。
- 18 课的重点／语法综合均标为尚未提取；须等教师确认来源页和听力文本修订后再归纳。
- 第 1 课数据库派生审核稿v02仍在 staging 中保留作历史证据；它不是批准记录或PPT，且当前练习映射已过期。

每次重建／同步后都应更新数据库与只读 XLSX，并将 `PRAGMA integrity_check`、`PRAGMA foreign_key_check`、关键行数、来源哈希、open findings 和音频核验结果记入本目录的 dated crosscheck 记录。
