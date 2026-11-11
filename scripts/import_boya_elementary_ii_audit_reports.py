#!/usr/bin/env python3
"""Import the nine paired-lesson source-audit reports into the canonical SQLite DB."""

import argparse
import hashlib
import re
import sqlite3
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "textbooks/boya-elementary-ii/source/derived/teaching-materials-database.sqlite"
DEFAULT_REPORTS = ROOT / ".agent/runs/boya-elementary-ii-content-library-20261102/staging/final-audit"
REPORT_RE = re.compile(r"lesson-(\d{2})-(\d{2})-review\.md$")
EXPECTED_PAIRS = [(n, n + 1) for n in range(1, 19, 2)]


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=str(DEFAULT_DB))
    parser.add_argument("--reports-dir", default=str(DEFAULT_REPORTS))
    args = parser.parse_args()

    db = Path(args.db).resolve()
    reports_dir = Path(args.reports_dir).resolve()
    if not db.is_relative_to(ROOT) or not db.is_file():
        raise SystemExit(f"Database must be an existing file inside the project: {db}")
    if not reports_dir.is_relative_to(ROOT) or not reports_dir.is_dir():
        raise SystemExit(f"Reports directory must be inside the project: {reports_dir}")

    reports = []
    for path in sorted(reports_dir.glob("lesson-*-review.md")):
        match = REPORT_RE.fullmatch(path.name)
        if not match:
            continue
        start, end = int(match.group(1)), int(match.group(2))
        if (start, end) not in EXPECTED_PAIRS:
            raise SystemExit(f"Unexpected lesson range in report name: {path.name}")
        raw = path.read_bytes()
        report_text = raw.decode("utf-8")
        if len(report_text.strip()) < 100:
            raise SystemExit(f"Audit report is unexpectedly short: {path}")
        lesson_keys = ",".join(f"boya-elementary-ii:lesson-{n:02d}" for n in (start, end))
        reports.append((start, end, path, raw, report_text, lesson_keys))

    found_pairs = [(item[0], item[1]) for item in reports]
    if found_pairs != EXPECTED_PAIRS:
        raise SystemExit(f"Expected all 9 lesson-pair reports {EXPECTED_PAIRS}; found {found_pairs}")

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    conn = sqlite3.connect(db)
    conn.execute("PRAGMA foreign_keys=ON")
    required = {"content_audit_reports", "listening_text_pages", "quality_findings", "source_inputs"}
    found_tables = {row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    if not required.issubset(found_tables):
        conn.close()
        raise SystemExit(f"Database schema missing required tables: {sorted(required - found_tables)}")

    with conn:
        for start, end, path, raw, report_text, lesson_keys in reports:
            audit_id = f"boya-elementary-ii:audit:lesson-{start:02d}-{end:02d}"
            digest = sha256_bytes(raw)
            conn.execute("""INSERT OR REPLACE INTO content_audit_reports
                (audit_id,lesson_keys,report_path,report_sha256,report_bytes,report_text,review_status,imported_at_utc)
                VALUES(?,?,?,?,?,?,?,?)""", (
                audit_id, lesson_keys, str(path), digest, len(raw), report_text,
                "agent_source_review_complete_pending_teacher_review", now))
            conn.execute("""INSERT OR REPLACE INTO source_inputs
                (path,sha256,bytes,source_kind,exists_at_build,note) VALUES(?,?,?,?,?,?)""", (
                str(path), digest, len(raw), "independent_content_audit_report", 1,
                "Read-only paired-lesson source audit; recommendations are not teacher approval."))

        conn.execute("""UPDATE listening_text_pages
            SET transcription_status='agent_source_image_review_complete_corrections_pending_teacher_review'
            WHERE text_kind='raw_companion_page_ocr'""")
        conn.execute("INSERT OR REPLACE INTO quality_findings VALUES(?,?,?,?,?,?)", (
            "boya-elementary-ii:quality:018", "high",
            "第1–18课已逐两课完成主教材词表、配套册OCR／答案页、越南文释义与例句的独立来源抽核；发现多处需修的OCR和少量页码／语言问题。",
            str(reports_dir),
            "逐课细项已完整存入content_audit_reports；原始OCR保留，修订候选和教师批准状态分开。音轨未逐轨试听，答案未逐题签核。",
            "agent_audit_complete_corrections_pending_teacher_review"))

    integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
    fk_errors = conn.execute("PRAGMA foreign_key_check").fetchall()
    counts = {
        "audit_reports": conn.execute("SELECT COUNT(*) FROM content_audit_reports").fetchone()[0],
        "audited_lessons": sum(len(row[5].split(",")) for row in reports),
        "source_inputs": conn.execute("SELECT COUNT(*) FROM source_inputs").fetchone()[0],
        "listening_text_pages": conn.execute("SELECT COUNT(*) FROM listening_text_pages").fetchone()[0],
    }
    conn.close()
    checks = {"integrity": integrity == "ok", "foreign_keys": not fk_errors,
              "nine_reports": counts["audit_reports"] == 9, "all_18_lessons": counts["audited_lessons"] == 18}
    print({"db": str(db), "counts": counts, "checks": checks})
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    try:
        main()
    except (OSError, sqlite3.Error, ValueError) as exc:
        print(f"audit report import failed: {exc}", file=sys.stderr)
        raise
