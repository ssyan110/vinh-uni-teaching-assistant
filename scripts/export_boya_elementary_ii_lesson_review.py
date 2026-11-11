#!/usr/bin/env python3
"""Generate a lesson review copy from the canonical Boya Elementary II SQLite database."""

import argparse
import sqlite3

from lesson_context import resolve_lesson_context, LessonContextError
from workflow_integrity import resolve_relative_path
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "textbooks/boya-elementary-ii/source/derived/teaching-materials-database.sqlite"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lesson-key", required=True)
    parser.add_argument("--db", default=str(DEFAULT_DB))
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        context = resolve_lesson_context(ROOT, args.lesson_key, "2027-spring")
        if context.textbook_id != "boya-elementary-ii":
            raise ValueError("This exporter supports Boya Elementary II only")
        def project_path(value):
            raw = Path(value)
            return resolve_relative_path(ROOT, str(raw.relative_to(ROOT) if raw.is_absolute() else raw))[0]
        output = project_path(args.output)
        parts = output.relative_to(ROOT).parts
        staging = len(parts) >= 5 and parts[:2] == (".agent", "runs") and parts[3] == "staging"
        if not staging and output.parent not in (context.design_root, context.design_root / "review-copies"):
            raise ValueError("Output must be a lesson design review copy or inside .agent/runs/<run>/staging")
        if output.suffix.lower() != ".md" or output.exists():
            raise ValueError("Supply a new Markdown review filename")
        db = project_path(args.db)
        if db != DEFAULT_DB:
            raise ValueError("Use the canonical Elementary II source database")
    except (ValueError, LessonContextError) as error:
        parser.error(str(error))
    conn = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    lesson = conn.execute("SELECT * FROM lesson_index WHERE lesson_key=?", (args.lesson_key,)).fetchone()
    if not lesson:
        raise SystemExit(f"Unknown lesson_key: {args.lesson_key}")

    vocab = conn.execute("""SELECT o.word,o.pinyin,o.part_of_speech,t.meaning_vi,t.meaning_vi_status,
        e1.sentence_zh AS example_1,e2.sentence_zh AS example_2
        FROM vocabulary_occurrences o
        LEFT JOIN translations_vi t ON t.record_id=o.occurrence_id
        LEFT JOIN example_sentences e1 ON e1.occurrence_id=o.occurrence_id AND e1.sentence_order=1
        LEFT JOIN example_sentences e2 ON e2.occurrence_id=o.occurrence_id AND e2.sentence_order=2
        WHERE o.lesson_key=? ORDER BY CAST(o.item_order AS INTEGER)""", (args.lesson_key,)).fetchall()
    activities = conn.execute("""SELECT extracted_title,source_markers_candidate,printed_pages,source_audio_labels,
        extraction_status,teacher_review_status FROM activities WHERE lesson_key=? ORDER BY source_order""",
        (args.lesson_key,)).fetchall()
    qr = conn.execute("""SELECT qr_id,payload_url,resolved_url,target_content,redirect_status,audio_download_status,note
        FROM qr_assets WHERE lesson_key=?""", (args.lesson_key,)).fetchone()
    audio = conn.execute("""SELECT track_id,file_exists,file_size_bytes,page_text_hit_status,
        semantic_audio_review,classroom_device_playback FROM audio_tracks WHERE lesson_key=? ORDER BY track_id""",
        (args.lesson_key,)).fetchall()
    qr_audio = conn.execute("""SELECT track_label,remote_http_status,remote_content_type,
        remote_content_length,local_content_length,length_match_status,play_url
        FROM qr_audio_assets WHERE qr_id = ? ORDER BY playlist_order""", (qr["qr_id"] if qr else None,)).fetchall()
    texts = conn.execute("""SELECT companion_pdf_page,transcription_status,teacher_use,
        length(raw_text) AS chars FROM listening_text_pages WHERE lesson_key=? ORDER BY companion_pdf_page""",
        (args.lesson_key,)).fetchall()
    conn.close()

    lines = [
        f"# 第{lesson['lesson_number']}课《{lesson['lesson_title']}》线上预习内容审核稿",
        "",
        f"开课学期：{context.offering_id}  ",
        f"教材课次：`{lesson['lesson_key']}`｜教材印刷页：{lesson['textbook_printed_start_page']}–{lesson['textbook_printed_end_page']}（扫描PDF {lesson['source_pdf_start_page']}–{lesson['source_pdf_end_page']}）  ",
        "状态：资料库派生审核稿；尚未批准，不是PPT或学生页文案。",
        "",
        "## 先看结论",
        "",
        f"资料库记录本课 **{len(vocab)} 条词语/专名、{len(activities)} 组教材活动、{len(audio)} 条音轨、{len(texts)} 页配套听力文本/答案册OCR**。音频与活动编号可通过教材首页二维码与本地文件对照；越南文、例句和逐页OCR仍是待审稿。",
        "学生页练习沿用既定规则：只写教材原活动/练习标记、教材页码和适用 Audio（例如“请做教材第 X 页练习 A、B、D”），不贴完整题目。完整来源文本只在SQLite教师参考库中。",
        "",
        "## 词语、越南文释义与例句候选",
        "",
        "以下均为ChatGPT候选，待中越双语及自然度审核。",
        "",
        "| 词语 | 拼音 | 词性 | 越南文候选 | 释义状态 | 例句1 | 例句2 |",
        "|---|---|---|---|---|---|---|",
    ]
    for row in vocab:
        fields = [row["word"], row["pinyin"], row["part_of_speech"] or "资料库未填（需核）", row["meaning_vi"],
                  row["meaning_vi_status"] or "待核", row["example_1"], row["example_2"]]
        lines.append("| " + " | ".join((v or "").replace("|", "／").replace("\n", " ") for v in fields) + " |")

    lines += ["", "## 教材活动标记、页码与音频对应", "",
              "资料库的活动名来自逐课提取；“原书标记候选”合并文本和页图OCR，仍需与教材扫描页核对。"]
    lines += ["", "| 活动/练习提取标题 | 教材原标记候选 | 印刷页 | Audio | 来源状态 |", "|---|---|---:|---|---|"]
    for row in activities:
        status = {
            "draft_pending_source_recheck": "待对照教材原页",
            "agent_scan_checked_pending_teacher_review": "扫描已核，待教师审阅",
            "draft_pending_review": "待教师核对",
            "draft_pending_human_approval": "草稿，待人工批准",
        }.get(row["extraction_status"], row["extraction_status"])
        vals = [row["extracted_title"], row["source_markers_candidate"], row["printed_pages"], row["source_audio_labels"], status]
        lines.append("| " + " | ".join((v or "—").replace("|", "／").replace("\n", " ") for v in vals) + " |")

    lines += ["", "## 二维码与本地音频核对", "",
              f"教材首页QR：{qr['payload_url'] if qr else '未登记'}  ",
              f"出版社音频页：{qr['resolved_url'] if qr else '未登记'}  ",
              f"页面识别：{qr['target_content'] if qr else '未登记'}；{qr['redirect_status'] if qr else '未登记'}。",
              f"本课网页音轨数：{len(qr_audio)}；本地轨道数：{len(audio)}。"]
    matched = sum(1 for row in qr_audio if row["remote_http_status"] == 200 and row["remote_content_type"] == "audio/mpeg" and row["length_match_status"] == "matches")
    lines.append(f"远端HTTP音频检查与本地文件长度匹配：{matched}/{len(qr_audio)}。这证明编号与文件长度一致，不代表重新下载或字节级哈希相同。")
    lines += ["", "| 本地Audio | 文件存在 | OCR页码命中 | 人工试听 | 课堂设备播放 |", "|---|---|---|---|---|"]
    for row in audio:
        hit_status = {
            "no OCR label match; inspect page scan": "OCR未命中编号，需回看教材页图",
            "OCR label match": "OCR命中编号（仍需回看确认）",
            "visual scan label match; audio listening pending": "扫描页编号已核对，音频内容待试听",
        }.get(row["page_text_hit_status"], row["page_text_hit_status"] or "—")
        listen_status = {"not manually listened": "尚未人工试听"}.get(row["semantic_audio_review"], row["semantic_audio_review"] or "—")
        device_status = {"not checked": "尚未课堂设备播放"}.get(row["classroom_device_playback"], row["classroom_device_playback"] or "—")
        lines.append(f"| {row['track_id']} | {'有' if row['file_exists'] else '缺'} | {hit_status} | {listen_status} | {device_status} |")

    lines += ["", "## 听力文本与教师参考答案来源", "",
              f"配套册来源已集中在SQLite的 `listening_text_pages`：本课共{len(texts)}页，PDF页码{', '.join(str(row['companion_pdf_page']) for row in texts)}。原始OCR可能混有对话、题目和参考答案；此表只显示来源索引，完整文本留在教师参考数据库中，不复制到学生页。",
              "",
              "## 请优先判断的风险点",
              "",
              "1. **词义和例句**：请对照本课教材语境核对表中每个词的越南文释义和两个例句。",
              "2. **练习标记与页码**：核对上表中的教材原标记候选、印刷页和音轨组合；遇到空白或OCR不清处回看原页。",
              "3. **OCR与音频语义**：请按上表逐页核对配套册文本，并逐轨记录听辨和课堂设备播放结果。",
              "4. **参考答案**：原答案可能与听力文本混排；尚未逐题验证，不将OCR答案视作标准答案。",
              "",
              "## 主库记录",
              "",
              f"SQLite 主库：{db.relative_to(ROOT)}。",
              "审核稿由SQLite直接生成；如字段与旧分课JSON或旧版电子表格冲突，以SQLite中带来源与状态的记录为准。",
              ""]
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("x", encoding="utf-8") as review_file:
        review_file.write("\n".join(lines))
    print(output)


if __name__ == "__main__":
    main()
