# 初级起步篇 I 教材来源数据库

数据库文件：teaching-materials-database.sqlite  
教材：boya-elementary-i（25课）  
版本：0.1.0

这份 SQLite 数据库把项目内已有的词汇、语法、日常用语和句子参考表，与全书 249 页 OCR 文本放在一起供备课检索和来源核对。其中 226 页已对应到课次；另有 23 页前置或附录页没有 lesson_key。构建时只读取项目内文件，没有重新打开项目外的原始 PDF。

## 先看来源状态

OCR 是扫描页的机器识别文本，可能有错字、漏字或顺序问题。数据库保留原有状态，不会把 OCR、语法候选或越南文翻译标成已核准内容。制作学生材料前，仍须回到教材页和对应课次来源记录核对。

印刷页码和扫描 PDF 页码分开保存。第 12 课印刷 P98 在扫描文件第 118 页；数据库依项目页码证据把它归到第 12 课。第 2 课的 lesson_index.source_pdf_start_page 保留了旧值 18；课程页码证据和第 2 课来源包都标为 17。使用逐页对应关系时，应查 page_print_references 和课次来源，不要依赖这个起始页字段。词语出现表中的 source_printed_page 也与课次页码不符，不要直接用来制作投影片页码。

## 表

- lesson_index：25 课的原始课名、供新材料使用的课名、教材印刷起始页、扫描页起点及来源状态。第 13 课的原始课名漏了“的”，数据库另存项目已确认的完整课名。
- source_pages：249 页 OCR 原文、项目内 OCR 文件路径、SHA-256、课次归属和归属依据；226 页连到课次，23 页前置或附录页没有 lesson_key。PPT 页码不从扫描 PDF 页号推算。
- page_print_references：项目审计中已经记录的扫描页、印刷页和内容标题对应关系；这不是逐页完整页码表。
- lesson_source_status：每课 canonical source、音频 manifest、项目内音频文件数和现有参考表记录数。
- quality_findings：已知数据缺口和使用时的处理要求。
- vocabulary_master、vocabulary_occurrences、grammar、grammar_source_patterns、grammar_legacy_candidates、expressions、reference_sentences、translations_vi：从现有 CSV 导入的《初级起步篇 I》记录。原字段与状态保留；词语出现表和句子表另加 lesson_key，便于按课连接。
- metadata、source_inputs：数据库版本、来源文件和输入哈希。

示例查询：

    SELECT source_pdf_page, ocr_text
    FROM source_pages
    WHERE lesson_key = 'boya-elementary-i:lesson-12'
    ORDER BY source_pdf_page;

    SELECT word, pinyin, part_of_speech, meaning_vi, source_status
    FROM vocabulary_occurrences
    WHERE lesson_key = 'boya-elementary-i:lesson-04'
    ORDER BY CAST(item_order AS INTEGER);

## 当前已知限制

- 第 1–4 课有课次来源包，但都没有人工批准：第 1–3 课状态为草稿，第 4 课是已核对视觉来源的草稿。第 5–25 课尚无各自的 canonical source。
- 项目内出版社音频目前只有第 1 课的 9 个文件。其他课 OCR 中出现的音轨编号不证明音频文件已取得或已核对。
- 越南文词义仍是翻译草稿；语法条目也需要人工复核。
- 第 4 课词语表漏了“叫”；第 6、8、13、17、20 课的重点句没有完整进入 reference_sentences.csv。对应 OCR 扫描页为 52、68、119、160、190；第 8、20 课标题被 OCR 误识别。添加句子前须回教材页核对。
- 课文、对话和练习目前以分页 OCR 保存，尚未逐项拆成已核对的内容记录。
- source_inputs 登记的 13 个输入文件哈希一致，但没有逐项登记课次来源 JSON、音频 manifest 和音频文件；这些文件变更时，数据库输入清单不会自动提示过期。

## 重建

在项目根目录运行：

    python3 scripts/build_boya_elementary_i_teaching_database.py

数据库已存在时，只有明确加上 --replace 才会原子替换：

    python3 scripts/build_boya_elementary_i_teaching_database.py --replace
