# 博雅汉语听说·中级冲刺篇 I：教学素材数据库 Schema 提案

## 1. 适用范围

本 Schema 用于把扫描型教材、音频和每课 QR 资产整理成可审阅的教学素材数据库。它是后续抽取、人工复核、教案和课件生成的 source of truth；CSV 只是便于筛选和审阅的导出视图。

当前阶段只建立数据结构和来源审计，不做逐课 OCR、越南文翻译、教案、课件或 dashboard 更新。所有未从教材页面、文件系统或检测记录直接确认的内容保持 `null`，并登记到 `uncertainty`。

课程范围：`博雅汉语听说·中级冲刺篇 I`，目标为 8 课。课程内容使用简体中文；越南文仅作为独立的教学翻译字段，不能覆盖或改写原文。

## 2. Source of truth 层级

1. **教材页面图像**：原文、课名、栏目、练习和印刷页码的最高来源。
2. **QR 检测记录与二维码 PNG**：QR 的图像、来源 PDF 页、解码 payload 的来源。
3. **项目内 MP3 与下载来源记录**：音频文件、文件名、下载归档和文件存在性。
4. **人工复核结果**：确认 OCR、页码映射、音频对应栏目、答案和越南文翻译。
5. **CSV 视图、教案、课件和 dashboard**：全部是下游派生物，不得反向覆盖上述来源。

原文与教学翻译必须分开保存：

- `raw_source_text`：从教材页面直接看到或 OCR 得到的原文；不润色、不补写。
- `normalized_text`：只在原文已经确认后，保存机器可检索的规范化形式；不得用来替换原文。
- `translation_vi.text`：越南文教学翻译；必须有 `translation_status`。
- `translation_status=verified` 前，不得把译文当作已确认的教材事实。

## 3. 根 JSON 结构

建议的规范 JSON 文件名为 `boya-intermediate-materials.json`：

```json
{
  "schema_version": "boya-teaching-materials-0.1.0",
  "course": {},
  "lessons": [],
  "sections": [],
  "vocabulary": [],
  "grammar_patterns": [],
  "texts_dialogues": [],
  "exercises": [],
  "audio_assets": [],
  "qr_assets": [],
  "page_mappings": [],
  "review_status": [],
  "uncertainties": [],
  "asset_section_links": [],
  "asset_page_links": []
}
```

数组名称保持稳定。对象内不使用含义不清的 `source_page`；页码必须使用 `source_pdf_page` 或 `textbook_printed_page`。

## 4. 共用字段和允许值

### 4.1 共用来源字段

下列字段适用于 vocabulary、grammar_pattern、text/dialogue、exercise，以及需要内容复核的资产记录：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `record_id` | string | 是 | 全局稳定 ID；格式为实体前缀加序号，例如 `V01-001`、`G03-002`。 |
| `course_id` | string | 是 | 外键到 `course.course_id`。 |
| `lesson_id` | string | 是 | 外键到 `lesson.lesson_id`；课程级记录可为 `null`。 |
| `section_id` | string/null | 否 | 外键到 `section.section_id`。无法确认栏目时为 `null`，同时建 uncertainty。 |
| `raw_source_text` | string/null | 是 | 页面原文或 OCR 原样；无法读出时为 `null`，不猜测。 |
| `normalized_text` | string/null | 否 | 已确认原文的检索形式；不能替代 raw source。 |
| `extraction_method` | enum | 是 | `visual_manual_transcription`、`ocr`、`pdf_text_layer`、`filename_observation`、`qr_decode`、`audio_file_inspection`、`unknown`。 |
| `page_mapping_ids` | string[] | 是 | 外键数组到 `page_mapping.page_mapping_id`；没有确认页码时为空数组并建 uncertainty。 |
| `translation_vi` | object/null | 是 | 独立的越南文翻译对象；没有填写时为 `null`。 |
| `review_status` | enum | 是 | `pending_review`、`approved`、`revise`、`rejected`；初次抽取默认 `pending_review`。 |
| `uncertainty_ids` | string[] | 是 | 外键数组到 `uncertainty.uncertainty_id`；无不确定项时为空数组。 |
| `classroom_visibility` | enum | 是 | `student_visible`、`teacher_only`、`optional_student_visible`。 |
| `notes_for_review` | string/null | 否 | 只写给审阅流程的说明，不进入学生课件。 |

### 4.2 越南文翻译对象

```json
{
  "text": "",
  "translation_status": "not_started",
  "translation_source": null,
  "translator_or_reviewer": null,
  "review_note": null
}
```

`translation_status` 允许值：

- `not_started`：尚未翻译。
- `draft`：草稿或机器辅助结果，不能视为确认。
- `teacher_review`：已提交教师审阅，尚未确认。
- `verified`：人工确认可用于教学。
- `rejected`：译文不采用，应保留原因。
- `not_applicable`：该记录不需要越南文翻译。

## 5. 实体定义

### 5.1 `course`

一个教材卷册一条记录。

| 字段 | 类型 | 必填 | 允许值/约束 |
|---|---|---:|---|
| `course_id` | string | 是 | PK；建议 `boya-intermediate-i`。 |
| `title_zh_raw` | string | 是 | 教材封面或版权页原文。 |
| `title_zh_normalized` | string/null | 否 | 已确认的规范名称。 |
| `course_type` | enum | 是 | `regular_listening_speaking`。 |
| `language_variant` | enum | 是 | `simplified_chinese`。 |
| `expected_lesson_count` | integer | 是 | 当前范围为 `8`。 |
| `source_pdf_path` | string | 是 | 相对项目根目录的 PDF 路径。 |
| `audio_root_path` | string | 是 | 相对项目根目录的音频目录。 |
| `qr_root_path` | string | 是 | 相对项目根目录的 QR 目录。 |
| `extraction_status` | enum | 是 | `inventory_only`、`extracting`、`content_extracted`、`review_ready`。当前为 `inventory_only`。 |
| `review_status` | enum | 是 | 使用共用 review status。 |

### 5.2 `lesson`

每课一条记录。`lesson_id` 必须在课程内稳定，不能因 OCR 结果改变。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `lesson_id` | string | 是 | PK；建议 `boya-intermediate-i-lesson-01` 至 `-08`。 |
| `course_id` | string | 是 | FK 到 course。 |
| `lesson_number` | integer | 是 | 1–8；唯一约束为 `(course_id, lesson_number)`。 |
| `title_zh_raw` | string/null | 是 | 页面课名原文；未抽取时为 `null`。 |
| `title_zh_normalized` | string/null | 否 | 确认后才填写。 |
| `source_pdf_page_range` | object/null | 是 | `{ "start": 1, "end": 1 }`；当前只登记 QR 页时不可填成整课范围。 |
| `textbook_printed_page_range` | object/null | 是 | `{ "start": 1, "end": 1 }`；与 PDF 页码独立。 |
| `section_ids` | string[] | 是 | FK 数组到 section。 |
| `audio_asset_ids` | string[] | 是 | FK 数组到 audio_asset。 |
| `qr_asset_ids` | string[] | 是 | FK 数组到 qr_asset。 |
| `review_status` | enum | 是 | 初次为 `pending_review`。 |
| `uncertainty_ids` | string[] | 是 | 课名、范围或映射不确定项。 |

### 5.3 `section`

教材中可识别的栏目或听说任务；不能把后续教学设计活动当成教材 section。

`section_type` 允许值：`lesson_header`、`listening`、`speaking`、`vocabulary`、`grammar`、`dialogue`、`text`、`exercise`、`culture`、`appendix`、`unknown`。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `section_id` | string | 是 | PK；建议 `S01-001`。 |
| `lesson_id` | string | 是 | FK 到 lesson。 |
| `section_order` | integer/null | 是 | 仅在页面顺序确认后填写。 |
| `section_type` | enum | 是 | 允许值见上。 |
| `section_label_raw` | string/null | 是 | 页面栏目标题原文。 |
| `raw_source_text` | string/null | 是 | 该栏目的完整可见原文或 OCR 原样。 |
| `page_mapping_ids` | string[] | 是 | FK 到 page_mapping。 |
| `audio_asset_ids` | string[] | 是 | 只填已确认或待复核关联的音频，不按编号臆测。 |
| `review_status` | enum | 是 | 初次为 `pending_review`。 |
| `uncertainty_ids` | string[] | 是 | 栏目边界不清时必须填写。 |

### 5.4 `vocabulary`

只保存教材中实际出现或列出的词语，不从词典或模型自动扩写。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `vocabulary_id` | string | 是 | PK；例如 `V01-001`。 |
| `lesson_id` | string | 是 | FK 到 lesson。 |
| `section_id` | string/null | 是 | 通常为词语栏目；无法确认时为 `null`。 |
| `raw_source_text` | string/null | 是 | 保留词条、词性、拼音、释义在页面上的原始顺序。 |
| `chinese_simplified` | string/null | 是 | 只有页面确认是简体时才填写。 |
| `pinyin` | string/null | 是 | 页面有拼音且可确认时填写；不自行纠正声调。 |
| `word_type_raw` | string/null | 是 | 页面原词性缩写或原文。 |
| `word_type_vi` | string/null | 否 | 越南文词类标签，需单独审阅。 |
| `translation_vi` | object/null | 是 | 使用 4.2 对象。 |
| `parent_vocabulary_id` | string/null | 否 | 词条含分项词时指向父词；禁止把组成词吞掉。 |
| `example_text_ids` | string[] | 是 | FK 到 text_dialogue；没有教材例句时为空。 |
| `page_mapping_ids` | string[] | 是 | FK 到 page_mapping。 |
| `review_status` | enum | 是 | 初次为 `pending_review`。 |

### 5.5 `grammar_pattern`

保存教材明确出现的句式、语法说明和例句；不在抽取阶段补充教学解释。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `grammar_pattern_id` | string | 是 | PK；例如 `G01-001`。 |
| `lesson_id` | string | 是 | FK 到 lesson。 |
| `section_id` | string/null | 是 | FK 到 section。 |
| `pattern_raw` | string/null | 是 | 页面句式原文。 |
| `explanation_raw` | string/null | 是 | 页面解释原文；没有就为 `null`。 |
| `example_text_ids` | string[] | 是 | FK 到 text_dialogue。 |
| `translation_vi` | object/null | 是 | 翻译与语法教学说明分开；当前阶段可为 `null`。 |
| `page_mapping_ids` | string[] | 是 | FK 到 page_mapping。 |
| `review_status` | enum | 是 | 初次为 `pending_review`。 |
| `uncertainty_ids` | string[] | 是 | OCR、边界或解释不确定项。 |

### 5.6 `text_dialogue`

统一保存课文、对话、听力文本、独白和教材指令；通过 `text_type` 区分，不把听力音频内容当成已确认文字。

`text_type` 允许值：`dialogue`、`monologue`、`reading`、`transcript`、`instruction`、`example`、`unknown`。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `text_dialogue_id` | string | 是 | PK；例如 `T01-001`。 |
| `lesson_id` | string | 是 | FK 到 lesson。 |
| `section_id` | string/null | 是 | FK 到 section。 |
| `text_type` | enum | 是 | 允许值见上。 |
| `sequence` | integer/null | 是 | 段落或说话轮次顺序。 |
| `speaker_label_raw` | string/null | 否 | 页面显示的人名/角色原文。 |
| `raw_source_text` | string/null | 是 | 原文；扫描无法确认时为 `null`。 |
| `chinese_simplified` | string/null | 是 | 已确认的简体正文。 |
| `pinyin` | string/null | 是 | 页面已有或后续人工确认的拼音；不得自动当作教材原文。 |
| `translation_vi` | object/null | 是 | 独立翻译。 |
| `audio_asset_ids` | string[] | 是 | 仅保存已确认或待审关联。 |
| `page_mapping_ids` | string[] | 是 | FK 到 page_mapping。 |
| `review_status` | enum | 是 | 初次为 `pending_review`。 |

### 5.7 `exercise`

保存教材原题和答案状态，不生成新题、不猜答案。

`exercise_type` 允许值：`listening_comprehension`、`speaking_prompt`、`matching`、`multiple_choice`、`fill_blank`、`ordering`、`true_false`、`role_play`、`dictation`、`unknown`。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `exercise_id` | string | 是 | PK；例如 `E01-001`。 |
| `lesson_id` | string | 是 | FK 到 lesson。 |
| `section_id` | string/null | 是 | FK 到 section。 |
| `exercise_order` | integer/null | 是 | 页面题号/顺序确认后填写。 |
| `exercise_type` | enum | 是 | 允许值见上。 |
| `prompt_raw` | string/null | 是 | 题干原文。 |
| `options_raw` | array/null | 是 | 选项原文；非选择题为 `null`。 |
| `answer_raw` | string/null | 是 | 教材给出的答案；没有答案页或无法确认时为 `null`。 |
| `answer_status` | enum | 是 | `not_extracted`、`extracted_unverified`、`verified`、`not_provided`、`uncertain`。 |
| `translation_vi` | object/null | 是 | 题目说明翻译，不等于答案。 |
| `audio_asset_ids` | string[] | 是 | 听力题的关联音频。未确认时为空并建 uncertainty。 |
| `page_mapping_ids` | string[] | 是 | FK 到 page_mapping。 |
| `review_status` | enum | 是 | 初次为 `pending_review`。 |

### 5.8 `audio_asset`

文件存在性、音频编号和教学内容映射分开管理。文件名中的 `1-1` 只能作为 `track_label`，不能直接推断它对应哪一个 section。

`audio_status` 允许值：`file_present_unmapped`、`verified_playable_unmapped`、`mapped_pending_review`、`approved`、`missing`、`corrupt`、`rejected`。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `audio_asset_id` | string | 是 | PK；例如 `A01-001`。 |
| `course_id` | string | 是 | FK 到 course。 |
| `lesson_id` | string | 是 | FK 到 lesson。 |
| `audio_file` | string | 是 | 相对项目根目录的 MP3 路径。 |
| `track_label` | string | 是 | 原始文件编号，例如 `1-1`；不改名。 |
| `related_section` | string/null | 是 | FK 到 section；尚未确认时为 `null`。字段名保持用户要求的语义；规范实现同时保留 `related_section_id`。 |
| `related_section_id` | string/null | 是 | FK 到 section；与 `related_section` 不同时以 ID 为准。 |
| `related_text_dialogue_ids` | string[] | 是 | 已确认的文本关联。 |
| `source_qr_asset_id` | string/null | 否 | FK 到 qr_asset；只能在来源关系确认后填写。 |
| `duration_seconds` | number/null | 否 | 音频检查后填写；当前 source audit 尚未登记。 |
| `audio_status` | enum | 是 | 允许值见上；当前归档文件初始为 `file_present_unmapped`。 |
| `file_integrity` | object | 是 | `{ "exists": true, "mime": "audio/mpeg", "sha256": null }`。 |
| `review_status` | enum | 是 | 文件存在不等于内容已审阅，初次仍为 `pending_review`。 |
| `uncertainty_ids` | string[] | 是 | 编号、内容、栏目或 QR 映射不确定项。 |

### 5.9 `qr_asset`

每课首页 QR PNG 和其检测记录各一条，解码 payload 是来源资料，不代表已经确认所有音频的对应关系。

`decode_status` 允许值：`not_checked`、`decoded`、`decode_failed`、`conflicting_results`。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `qr_asset_id` | string | 是 | PK；例如 `Q01`。 |
| `course_id` | string | 是 | FK 到 course。 |
| `lesson_id` | string | 是 | FK 到 lesson。 |
| `qr_file` | string | 是 | 相对项目根目录的 PNG 路径。 |
| `detection_record_file` | string/null | 否 | 解码检测记录路径。 |
| `source_pdf_page` | integer/null | 是 | QR 所在 PDF 页，1-based；不填写成教材印刷页。 |
| `textbook_printed_page` | integer/null | 是 | QR 所在教材印刷页；不能从 PDF 页码直接猜。 |
| `payload` | string/null | 是 | 已解码 URL；未确认时为 `null`。 |
| `decode_status` | enum | 是 | 允许值见上。 |
| `image_dimensions` | object/null | 否 | `{ "width": 245, "height": 248 }`。 |
| `sha256` | string/null | 否 | PNG 内容哈希，用于资产变更检测。 |
| `review_status` | enum | 是 | 图像与解码结果需独立审阅。 |
| `uncertainty_ids` | string[] | 是 | 页码、payload 或图像质量不确定项。 |

### 5.10 `page_mapping`

这是页码唯一规范来源。任何内容、QR 或 section 都通过它区分 PDF 页码和书上印刷页码。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `page_mapping_id` | string | 是 | PK；例如 `P01-001`。 |
| `course_id` | string | 是 | FK 到 course。 |
| `lesson_id` | string/null | 是 | FK 到 lesson。 |
| `source_pdf_page` | integer | 是 | PDF 物理页序，1-based；范围必须为 1–148（当前 PDF）。 |
| `textbook_printed_page` | integer/null | 是 | 书页上印的页码；未视觉确认时为 `null`。 |
| `source_pdf_page_range` | object | 是 | 多页来源用 `{ "start", "end" }`。 |
| `textbook_printed_page_range` | object/null | 是 | 多页书页范围；未确认时为 `null`。 |
| `mapping_method` | enum | 是 | `printed_page_visible`、`visual_anchor`、`explicit_project_note`、`unconfirmed`。 |
| `mapping_status` | enum | 是 | `pending_review`、`confirmed`、`conflict`。 |
| `evidence` | string/null | 是 | 说明页码来自页面、检测记录还是项目说明。 |
| `uncertainty_ids` | string[] | 是 | `mapping_status` 非 `confirmed` 时至少有一项。 |

### 5.11 `review_status`

这是审阅事件表，不把文件存在性误写成内容批准。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `review_id` | string | 是 | PK。 |
| `entity_type` | enum | 是 | `course`、`lesson`、`section`、`vocabulary`、`grammar_pattern`、`text_dialogue`、`exercise`、`audio_asset`、`qr_asset`、`page_mapping`、`uncertainty`。 |
| `entity_id` | string | 是 | 逻辑 FK 到对应实体 PK；由完整性检查器验证。 |
| `status` | enum | 是 | 与 pipeline config 保持一致：`pending_review`、`approved`、`revise`、`rejected`。 |
| `reviewer` | string/null | 否 | 审阅人；未审阅为 `null`。 |
| `reviewed_at` | string/null | 否 | ISO 8601 时间。 |
| `decision_note` | string/null | 否 | 可核查的决定原因。 |
| `supersedes_review_id` | string/null | 否 | 指向上一条审阅事件。 |

### 5.12 `uncertainty`

任何无法从当前来源确认的事实都必须显式登记，不能用猜测填满字段。

`uncertainty_category` 允许值：`ocr`、`page_mapping`、`lesson_boundary`、`section_boundary`、`pinyin`、`translation`、`audio_mapping`、`qr_decode`、`answer_key`、`sensitive_content`、`asset_integrity`、`other`。

`severity` 允许值：`low`、`medium`、`high`、`blocking`；`status` 允许值：`open`、`resolved`、`wont_fix`。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---:|---|
| `uncertainty_id` | string | 是 | PK；例如 `U01-001`。 |
| `entity_type` | string | 是 | 关联实体类型。 |
| `entity_id` | string | 是 | 关联实体 ID。 |
| `uncertainty_category` | enum | 是 | 允许值见上。 |
| `severity` | enum | 是 | 允许值见上。 |
| `status` | enum | 是 | `open`、`resolved`、`wont_fix`。 |
| `description` | string | 是 | 只描述观察到的问题，不写猜测结论。 |
| `evidence_refs` | string[] | 是 | 文件路径、PDF 页、检测记录或原始片段。 |
| `proposed_next_action` | string/null | 否 | 下一步需要的视觉检查、人工听音或翻译审阅。 |
| `resolved_by` | string/null | 否 | 解决人/依据。 |
| `resolved_at` | string/null | 否 | ISO 8601 时间。 |

## 6. 关系表

### `asset_section_links`

用于处理一个音频覆盖多个栏目，或一个栏目含多个音频，避免把 `track_label` 当成教学映射。

| 字段 | 关系 |
|---|---|
| `link_id` PK | 稳定关系 ID |
| `audio_asset_id` FK | 到 audio_asset |
| `section_id` FK | 到 section |
| `link_status` | `unconfirmed`、`pending_review`、`confirmed`、`rejected` |
| `evidence_refs` | 视觉页码、听音、教材编号或人工记录 |
| `uncertainty_ids` | 映射未确认时必须有记录 |

### `asset_page_links`

用于同一资产跨页或页码映射尚未唯一时保留多对多关系。

| 字段 | 关系 |
|---|---|
| `link_id` PK | 稳定关系 ID |
| `asset_type` | `audio_asset` 或 `qr_asset` |
| `asset_id` | 对应资产 PK |
| `page_mapping_id` FK | 到 page_mapping |
| `relation_status` | `pending_review`、`confirmed`、`rejected` |

## 7. JSON 与 CSV 的分工

- JSON 是规范 source of truth，保留数组、对象、证据和不确定性关系。
- CSV 按实体拆成：`course.csv`、`lesson.csv`、`section.csv`、`vocabulary.csv`、`grammar_pattern.csv`、`text_dialogue.csv`、`exercise.csv`、`audio_asset.csv`、`qr_asset.csv`、`page_mapping.csv`、`review_status.csv`、`uncertainty.csv`。
- CSV 中的数组/对象使用 JSON 字符串，不用逗号拼接，以免丢失结构。
- 所有 CSV 都必须包含 `course_id`、`lesson_id`（课程级实体可空）、实体主键、`review_status`、`uncertainty_ids`。
- 任何 CSV 手工修改必须回写规范 JSON 并重新运行完整性检查，不能把 CSV 直接当成独立真相。

## 8. 合并与更新规则

1. **同一来源、同一课、同一栏目、同一页面、同一词条**才允许合并；仅凭文字相似或音频编号相同不能合并。
2. 同一词语在不同课出现时保留不同 lesson-scoped 记录；可以用 `canonical_concept_id` 做后续词汇概念关联，但不能覆盖各课原始出处。
3. 原文字段只追加或修订版本，不覆盖 `raw_source_text`；修订必须增加 uncertainty/review 记录。
4. OCR 结果和人工视觉转录不是两个互相覆盖的字符串；保存 `extraction_method`，由人工确认后的 `normalized_text` 供下游使用。
5. PDF 页码、教材印刷页码和音频 track label 永远不互换。缺一项就留 `null`，并建 `uncertainty`。
6. QR payload 只证明 QR 的解码结果，不自动证明 MP3 的来源、内容或 section 关系。
7. 音频编号只存为 `track_label`；听音、教材页面或明确下载记录确认关系后，才填写 `related_section_id` 或关系表。
8. 越南文翻译只能写入 `translation_vi`；不得把译文写入 `raw_source_text`、`chinese_simplified` 或教材答案字段。
9. 练习没有答案时使用 `answer_raw=null`、`answer_status=not_provided`；不能根据语言知识补答案。
10. 同一实体的新审阅意见追加 `review_status` 事件；不得删除旧审阅记录。

## 9. 完整性约束

1. `course.course_id`、各实体主键全局唯一；所有 FK 必须能找到目标记录。
2. 当前课程必须有且仅有 8 个 lesson number 1–8；这只约束课程范围，不代表 8 课文本已经抽取完成。
3. 当前 PDF 的 `source_pdf_page` 必须是 1–148 的整数；`textbook_printed_page` 可以暂时为 `null`，但不能复制 PDF 页码冒充书页。
4. 每个 lesson 的 `lesson_id` 必须属于同一 `course_id`，每个 section/content/audio/QR 记录必须属于其 lesson。
5. `raw_source_text=null` 或 `page_mapping.mapping_status=unconfirmed` 的记录不能直接标记 `review_status=approved`。
6. `translation_status=verified` 必须有人工 reviewer 和审阅时间；`draft` 不得被导出为已确认教学译文。
7. `answer_status=verified` 必须有答案来源或人工审阅证据；否则最多为 `extracted_unverified` 或 `uncertain`。
8. `audio_status=approved` 必须同时通过文件完整性、可播放性和教学映射审阅；仅文件存在只能是 `file_present_unmapped` 或 `verified_playable_unmapped`。
9. `qr_asset.decode_status=decoded` 必须有检测记录或可复现的解码证据；payload 为空时不得使用 `decoded`。
10. `uncertainty.status=open` 且 `severity=blocking` 的记录，其关联实体不得批准。
11. `page_mapping` 是唯一页码来源；派生 CSV 的 `textbook_printed_page` 与 `source_pdf_page` 必须由同一 mapping 生成。
12. 所有项目内路径必须是相对项目根目录的规范路径，并在生成数据库时检查文件存在性；外部 URL 只能作为 provenance，不能替代本地 asset path。
13. 文件名中的课次、音频编号和 QR 文件名必须与 lesson/asset ID 的映射表一致；发现不一致时保留原文件名并建 uncertainty。
14. 对政治或敏感内容只保存来源原文和审阅标记；不自动解释、不扩写、不把不熟悉的内容当作教学事实。

## 10. 当前落地顺序

1. 先根据 `source-audit.json` 建立 course、8 个 lesson、QR asset 和 audio asset 的库存记录。
2. 视觉检查每课 PDF 起始页和页码，建立 `page_mapping`；明确保存 `source_pdf_page` 与 `textbook_printed_page`。
3. 按 section 边界抽取原文，建立 vocabulary、grammar_pattern、text_dialogue、exercise；所有扫描不清处立即登记 uncertainty。
4. 听音并对照教材编号，建立 `asset_section_links`；未听核前不把 `1-1` 等编号映射到 section。
5. 最后才做越南文教学翻译和人工 review；本 Schema 不触发教案、课件或 dashboard 生成。

