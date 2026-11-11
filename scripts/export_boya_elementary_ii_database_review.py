#!/usr/bin/env python3
"""Export a read-only Excel review view from the canonical SQLite database."""

import argparse
import sqlite3
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "textbooks/boya-elementary-ii/source/derived/teaching-materials-database.sqlite"
DEFAULT_OUTPUT = ROOT / "textbooks/boya-elementary-ii/source/derived/teaching-materials-database-review.xlsx"

SHEETS = {
    "course_index": "课程索引",
    "lesson_index": "课次索引",
    "source_pages": "教材与配套册逐页OCR",
    "page_print_references": "印刷页码映射",
    "vocabulary_master": "词语主表",
    "vocabulary_occurrences": "词语课次出现",
    "translations_vi": "越南文释义候选",
    "example_sentences": "例句候选",
    "activities": "活动与练习",
    "activity_page_refs": "活动页码定位",
    "audio_tracks": "音轨索引",
    "activity_audio_links": "活动音轨关系",
    "listening_text_references": "音轨文本映射",
    "qr_assets": "二维码索引",
    "qr_audio_assets": "QR音源及本地核对",
    "listening_text_pages": "配套听力文本页",
    "answer_source_pages": "参考答案来源页",
    "lesson_source_status": "课次来源状态",
    "lesson_focus_status": "课次重点提取状态",
    "quality_findings": "质量问题与待核",
    "content_audit_reports": "逐课独立复核报告",
    "vocabulary_revision_history": "词语修订历史",
    "source_documents": "来源文件",
    "source_inputs": "输入文件哈希",
}

LONG_FIELDS = {
    "ocr_text", "full_source_text", "raw_text", "sentence_zh", "finding", "note",
    "teacher_comment", "target_content", "source_notes", "text_source", "transcript_candidate", "report_text",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=str(DEFAULT_DB))
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    args = parser.parse_args()
    db = Path(args.db)
    output = Path(args.output)
    if not db.is_file():
        raise SystemExit(f"Canonical SQLite database not found: {db}")

    conn = sqlite3.connect(f"file:{db.resolve()}?mode=ro", uri=True)
    integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
    if integrity != "ok":
        raise SystemExit(f"Database integrity check failed: {integrity}")
    wb = Workbook()
    overview = wb.active
    overview.title = "00_总览"
    meta = dict(conn.execute("SELECT key,value FROM metadata"))
    overview_rows = [
        ("资料库", "博雅汉语听说·初级起步篇 II 来源资料库"),
        ("版本", meta.get("database_version", "")),
        ("主库文件", str(db.resolve())),
        ("权威状态", "SQLite 是唯一结构化主库；本工作簿为只读派生审阅视图。"),
        ("班级", meta.get("class_scope", "")),
        ("教材", meta.get("textbook_id", "")),
        ("学生页练习规则", "只显示教材练习／活动标记、印刷页码和适用 Audio；不复制完整题目。"),
        ("当前限制", "越南文/例句、教材OCR与活动原标记、听力文本/答案及人工试听/课堂播放仍按各行状态审核；18个QR页及280条音轨的HTTP、类型、编号和文件长度核对已通过，但未重下载或逐字节验哈希。本表是只读审阅导出。"),
        ("导出时间", datetime.now().astimezone().isoformat(timespec="minutes")),
    ]
    overview.append(["字段", "说明"])
    for row in overview_rows:
        overview.append(list(row))

    row_counts = {}
    for table, sheet_name in SHEETS.items():
        ws = wb.create_sheet(sheet_name)
        columns = [row[1] for row in conn.execute(f"PRAGMA table_info({table})")]
        ws.append(columns)
        rows = conn.execute(f"SELECT * FROM {table}").fetchall()
        row_counts[table] = len(rows)
        for row in rows:
            ws.append(["" if v is None else v for v in row])
        style_sheet(ws, columns)

    for ws in wb.worksheets:
        if ws.title == "00_总览":
            style_sheet(ws, ["字段", "说明"])
            ws.column_dimensions["A"].width = 28
            ws.column_dimensions["B"].width = 110
    conn.close()
    output.parent.mkdir(parents=True, exist_ok=True)
    wb.save(output)
    print(f"Exported {output} from {db}")
    for table, count in row_counts.items():
        print(f"{table}\t{count}")


def style_sheet(ws, columns):
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    ws.sheet_view.showGridLines = False
    for cell in ws[1]:
        cell.fill = PatternFill("solid", fgColor="17324D")
        cell.font = Font(name="Aptos", size=10, bold=True, color="FFFFFF")
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    ws.row_dimensions[1].height = 32
    for row_index in range(2, ws.max_row + 1):
        ws.row_dimensions[row_index].height = 54
        for column_index in range(1, ws.max_column + 1):
            cell = ws.cell(row_index, column_index)
            cell.font = Font(name="Aptos", size=10, color="17324D")
            cell.alignment = Alignment(vertical="top", wrap_text=True)
            if row_index % 2 == 0:
                cell.fill = PatternFill("solid", fgColor="F3F7FA")
    for index, name in enumerate(columns, 1):
        width = 18
        if name in LONG_FIELDS or any(token in name for token in ("text", "finding", "source_path", "transcript")):
            width = 78
        elif "hash" in name:
            width = 68
        elif "path" in name or "url" in name:
            width = 66
        elif "status" in name or "lesson_key" in name or name.endswith("_id"):
            width = 34
        ws.column_dimensions[get_column_letter(index)].width = width


if __name__ == "__main__":
    main()
