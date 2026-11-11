#!/usr/bin/env python3
"""Build the single canonical Boya Elementary II source database."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sqlite3
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from openpyxl import load_workbook


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = PROJECT_ROOT / "textbooks/boya-elementary-ii/source/derived/teaching-materials-database.sqlite"
QR_URLS = [
    "http://qr31.cn/JfnopX", "http://qr31.cn/HeCMTY", "http://qr31.cn/J69KPZ",
    "http://qr31.cn/JqBDEN", "http://qr31.cn/J139fV", "http://qr31.cn/J8aprL",
    "http://qr31.cn/I17kqx", "http://qr31.cn/H47oIO", "http://qr31.cn/HituEZ",
    "http://qr31.cn/H1hrwL", "http://qr31.cn/Jeijoy", "http://qr31.cn/InwJNY",
    "http://qr31.cn/JazGYZ", "http://qr31.cn/J69jKT", "http://qr31.cn/H19huH",
    "http://qr31.cn/J3wxMX", "http://qr31.cn/Hgmsuv", "http://qr31.cn/I0bcmv",
]


SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE metadata (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE source_inputs (
  path TEXT PRIMARY KEY, sha256 TEXT, bytes INTEGER, source_kind TEXT NOT NULL,
  exists_at_build INTEGER NOT NULL, note TEXT
);
CREATE TABLE source_documents (
  document_id TEXT PRIMARY KEY, document_kind TEXT NOT NULL, path TEXT NOT NULL,
  sha256 TEXT, bytes INTEGER, source_status TEXT NOT NULL, note TEXT
);
CREATE TABLE course_index (
  course_key TEXT PRIMARY KEY, offering_id TEXT NOT NULL, class_scope TEXT NOT NULL,
  textbook_id TEXT NOT NULL, textbook_title TEXT NOT NULL, volume TEXT NOT NULL,
  source_status TEXT NOT NULL
);
CREATE TABLE lesson_index (
  lesson_key TEXT PRIMARY KEY, course_key TEXT NOT NULL REFERENCES course_index(course_key),
  lesson_id TEXT NOT NULL UNIQUE, lesson_number INTEGER NOT NULL, lesson_title TEXT NOT NULL,
  title_source TEXT, title_status TEXT NOT NULL,
  textbook_printed_start_page INTEGER, textbook_printed_end_page INTEGER,
  source_pdf_start_page INTEGER, source_pdf_end_page INTEGER, source_pdf_pages TEXT NOT NULL,
  source_status TEXT NOT NULL, approval_status TEXT NOT NULL, review_json_path TEXT,
  review_json_version TEXT, review_json_sha256 TEXT, known_gap TEXT, source_schema TEXT
);
CREATE TABLE source_pages (
  source_page_id TEXT PRIMARY KEY, document_id TEXT NOT NULL REFERENCES source_documents(document_id),
  lesson_key TEXT REFERENCES lesson_index(lesson_key), page_kind TEXT NOT NULL,
  source_pdf_page INTEGER, printed_page INTEGER, mapping_status TEXT NOT NULL,
  section_tag TEXT, audio_labels TEXT, ocr_text TEXT NOT NULL, ocr_status TEXT NOT NULL,
  teacher_review_status TEXT, source_ocr_path TEXT, source_sha256 TEXT
);
CREATE TABLE page_print_references (
  source_page_id TEXT NOT NULL REFERENCES source_pages(source_page_id),
  lesson_key TEXT NOT NULL REFERENCES lesson_index(lesson_key), source_pdf_page INTEGER NOT NULL,
  printed_page INTEGER, section TEXT, evidence_path TEXT NOT NULL, mapping_status TEXT NOT NULL,
  PRIMARY KEY(source_page_id, printed_page, section)
);
CREATE TABLE vocabulary_master (
  vocabulary_key TEXT PRIMARY KEY, textbook_id TEXT NOT NULL, volume TEXT NOT NULL,
  word TEXT NOT NULL, pinyin TEXT, part_of_speech TEXT, lesson_numbers TEXT NOT NULL,
  source_status TEXT NOT NULL, source_notes TEXT
);
CREATE TABLE vocabulary_occurrences (
  occurrence_id TEXT PRIMARY KEY, vocabulary_key TEXT NOT NULL REFERENCES vocabulary_master(vocabulary_key),
  lesson_key TEXT NOT NULL REFERENCES lesson_index(lesson_key), lesson_number INTEGER NOT NULL,
  lesson_title TEXT NOT NULL, item_order TEXT, record_type TEXT, word TEXT NOT NULL,
  pinyin TEXT, part_of_speech TEXT, supplementary_pos TEXT, printed_page TEXT,
  source_record TEXT, source_status TEXT NOT NULL, teacher_review_status TEXT,
  teacher_comment TEXT
);
CREATE TABLE translations_vi (
  translation_id TEXT PRIMARY KEY, record_type TEXT NOT NULL, record_id TEXT NOT NULL,
  lesson_key TEXT NOT NULL REFERENCES lesson_index(lesson_key), text_source TEXT,
  meaning_vi TEXT, meaning_vi_status TEXT NOT NULL, source_url TEXT, teacher_review_status TEXT
);
CREATE TABLE example_sentences (
  example_id TEXT PRIMARY KEY, occurrence_id TEXT NOT NULL REFERENCES vocabulary_occurrences(occurrence_id),
  lesson_key TEXT NOT NULL REFERENCES lesson_index(lesson_key), sentence_order INTEGER NOT NULL,
  sentence_zh TEXT NOT NULL, source_type TEXT NOT NULL, source_url TEXT,
  review_status TEXT NOT NULL
);
CREATE TABLE activities (
  activity_id TEXT PRIMARY KEY, lesson_key TEXT NOT NULL REFERENCES lesson_index(lesson_key),
  lesson_title TEXT NOT NULL, source_order INTEGER NOT NULL, extracted_title TEXT,
  source_markers_candidate TEXT, source_kind TEXT, printed_pages TEXT, source_audio_labels TEXT,
  full_source_text TEXT NOT NULL, extraction_status TEXT NOT NULL, teacher_review_status TEXT,
  teacher_comment TEXT, source_json TEXT, source_field TEXT
);
CREATE TABLE activity_page_refs (
  activity_ref_id TEXT PRIMARY KEY, lesson_key TEXT NOT NULL REFERENCES lesson_index(lesson_key),
  printed_page TEXT, source_pdf_page INTEGER, section_tag TEXT, audio_labels TEXT,
  source_text TEXT, extraction_status TEXT, teacher_comment TEXT
);
CREATE TABLE audio_tracks (
  audio_id TEXT PRIMARY KEY, lesson_key TEXT NOT NULL REFERENCES lesson_index(lesson_key),
  lesson_title TEXT NOT NULL, track_id TEXT NOT NULL, student_label TEXT,
  file_path TEXT, file_exists INTEGER NOT NULL, file_size_bytes INTEGER, file_sha256 TEXT,
  pdf_page_hits TEXT, printed_page_hits TEXT, page_text_hit_status TEXT, decode_status TEXT,
  semantic_audio_review TEXT, classroom_device_playback TEXT,
  teacher_review_status TEXT, teacher_comment TEXT
);
CREATE TABLE activity_audio_links (
  activity_id TEXT NOT NULL REFERENCES activities(activity_id),
  audio_id TEXT NOT NULL REFERENCES audio_tracks(audio_id), source_status TEXT NOT NULL,
  PRIMARY KEY(activity_id, audio_id)
);
CREATE TABLE listening_text_references (
  audio_id TEXT PRIMARY KEY REFERENCES audio_tracks(audio_id), lesson_key TEXT NOT NULL REFERENCES lesson_index(lesson_key),
  source_type TEXT, source_file TEXT, companion_pdf_pages TEXT, transcript_candidate TEXT,
  mapping_status TEXT NOT NULL, source_status TEXT NOT NULL
);
CREATE TABLE qr_assets (
  qr_id TEXT PRIMARY KEY, lesson_key TEXT NOT NULL REFERENCES lesson_index(lesson_key),
  source_document_id TEXT NOT NULL REFERENCES source_documents(document_id),
  source_pdf_page INTEGER NOT NULL, printed_page INTEGER, payload_url TEXT NOT NULL,
  decode_method TEXT NOT NULL, decode_status TEXT NOT NULL, resolved_url TEXT,
  redirect_status TEXT NOT NULL, target_content TEXT, audio_download_status TEXT NOT NULL,
  note TEXT
);
CREATE TABLE qr_audio_assets (
  qr_audio_id TEXT PRIMARY KEY, qr_id TEXT NOT NULL REFERENCES qr_assets(qr_id),
  audio_id TEXT NOT NULL REFERENCES audio_tracks(audio_id), track_label TEXT NOT NULL,
  playlist_order INTEGER NOT NULL, play_url TEXT NOT NULL, remote_http_status INTEGER,
  remote_content_type TEXT, remote_content_length INTEGER, local_content_length INTEGER,
  length_match_status TEXT NOT NULL, remote_etag TEXT, remote_last_modified TEXT,
  checked_at_utc TEXT NOT NULL, mapping_status TEXT NOT NULL
);
CREATE TABLE listening_text_pages (
  text_page_id TEXT PRIMARY KEY, lesson_key TEXT NOT NULL REFERENCES lesson_index(lesson_key),
  source_document_id TEXT NOT NULL REFERENCES source_documents(document_id),
  companion_pdf_page INTEGER, text_kind TEXT NOT NULL, raw_text TEXT NOT NULL,
  transcription_status TEXT NOT NULL, teacher_use TEXT NOT NULL
);
CREATE TABLE answer_source_pages (
  answer_source_id TEXT PRIMARY KEY, lesson_key TEXT NOT NULL REFERENCES lesson_index(lesson_key),
  text_page_id TEXT NOT NULL REFERENCES listening_text_pages(text_page_id),
  answer_label_ocr_hit INTEGER NOT NULL, item_level_verification TEXT NOT NULL, note TEXT
);
CREATE TABLE content_audit_reports (
  audit_id TEXT PRIMARY KEY, lesson_keys TEXT NOT NULL,
  report_path TEXT NOT NULL, report_sha256 TEXT NOT NULL,
  report_bytes INTEGER NOT NULL, report_text TEXT NOT NULL,
  review_status TEXT NOT NULL, imported_at_utc TEXT NOT NULL
);
CREATE TABLE lesson_source_status (
  lesson_key TEXT PRIMARY KEY REFERENCES lesson_index(lesson_key), canonical_source_path TEXT,
  canonical_source_status TEXT NOT NULL, canonical_approved TEXT NOT NULL,
  audio_folder TEXT, audio_file_count INTEGER NOT NULL, textbook_page_count INTEGER NOT NULL,
  companion_page_count INTEGER NOT NULL, vocabulary_occurrence_count INTEGER NOT NULL,
  activity_count INTEGER NOT NULL, qr_count INTEGER NOT NULL, source_notes TEXT
);
CREATE TABLE lesson_focus_status (
  lesson_key TEXT PRIMARY KEY REFERENCES lesson_index(lesson_key),
  status TEXT NOT NULL, method TEXT NOT NULL, note TEXT
);
CREATE TABLE quality_findings (
  finding_id TEXT PRIMARY KEY, severity TEXT NOT NULL, finding TEXT NOT NULL,
  evidence_path TEXT, use_rule TEXT NOT NULL, status TEXT NOT NULL
);
CREATE TABLE vocabulary_revision_history (
  revision_id TEXT PRIMARY KEY, lesson_id TEXT, term TEXT, old_value TEXT,
  new_value TEXT, revision_type TEXT, source TEXT, status TEXT, note TEXT
);
CREATE INDEX idx_source_pages_lesson ON source_pages(lesson_key, page_kind, source_pdf_page);
CREATE INDEX idx_vocab_occurrence_lesson ON vocabulary_occurrences(lesson_key, item_order);
CREATE INDEX idx_activities_lesson ON activities(lesson_key, source_order);
CREATE INDEX idx_audio_lesson ON audio_tracks(lesson_key, track_id);
CREATE INDEX idx_listening_text_lesson ON listening_text_pages(lesson_key, companion_pdf_page);
"""


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def source_path(value: str | Path, base: Path) -> Path:
    p = Path(value)
    return p if p.is_absolute() else base / p


def compact(value) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        return "、".join(str(v) for v in value)
    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def int_range(value):
    nums = [int(v) for v in value if str(v).isdigit()] if isinstance(value, (list, tuple)) else []
    return (min(nums), max(nums)) if nums else (None, None)


def extract_title(lesson, pages, source_root):
    review_path = source_path(lesson.get("review_json", ""), source_root)
    if review_path.is_file():
        try:
            review = json.loads(review_path.read_text())
            title = (review.get("textbook") or {}).get("lesson_title")
            if title:
                return title, str(review_path), "source_review_title_candidate"
        except (OSError, json.JSONDecodeError):
            pass
    first = next((p for p in pages if p["lesson_id"] == lesson["lesson_id"]), None)
    raw = first.get("ocr_text_raw", "") if first else ""
    number = lesson["lesson_number"]
    tokens = [x.strip(" \t\r\n:：-—") for x in re.split(r"[\n|｜]", raw[:400])]
    tokens = [x for x in tokens if x and not re.fullmatch(rf"第?\s*{number}\s*课", x)
              and x not in {"听力录音", "词语", "听说词语", "听说短语", "听说句子", "听说一段话"}]
    indexed_title = lesson.get("lesson_title", "")
    if indexed_title and not indexed_title.startswith("《博雅汉语听说"):
        return indexed_title, "consolidated lesson title index; still compare to cover page", "source_index_title_candidate_pending_review"
    title = next((x for x in tokens if re.search(r"[\u4e00-\u9fff]", x) and len(x) <= 24
                  and not x.startswith("《博雅汉语听说")), lesson.get("lesson_title", ""))
    return title, first.get("ocr_file", "") if first else "", "textbook_cover_ocr_candidate_needs_review"


def parse_source_markers(raw):
    found = []
    patterns = [r"「[^」]+」[一二三四五六七八九十]?",
                r"(?:综合练习|练习)\s*[A-Fa-f一二三四五六七八九十0-9]+",
                r"听说(?:词语|短语|句子|一段话)\s*[一二三四五六七八九十0-9]*",
                r"第\s*[一二三四五六七八九十0-9]+\s*题",
                r"\([一二三四五六七八九十0-9]+\)", r"（[一二三四五六七八九十0-9]+）"]
    for pattern in patterns:
        for match in re.findall(pattern, raw or ""):
            match = re.sub(r"\s+", "", match)
            if match.startswith("「") and "」" in match:
                match = match.replace("「", "", 1).replace("」", "", 1)
            if match not in found:
                found.append(match)
    specific = {item for item in found if re.search(r"[一二三四五六七八九十0-9A-Fa-f]$", item)}
    found = [item for item in found if item not in {candidate[:-1] for candidate in specific}]
    return "；".join(found)


def transcript_pages(path: Path):
    raw = path.read_text()
    matches = list(re.finditer(r"(?m)^#{1,4}\s*配套\s*PDF?\s*第\s*(\d+)\s*页.*$", raw))
    out = []
    for idx, match in enumerate(matches):
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(raw)
        page_text = raw[match.end():end].strip()
        out.append((int(match.group(1)), page_text))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-json", required=True, help="Consolidated source extraction JSON")
    parser.add_argument("--source-xlsx", required=True, help="Current review workbook used for page locators and revision history")
    parser.add_argument("--transcript-dir", required=True, help="Directory containing lesson-XX companion-book OCR source files")
    parser.add_argument("--output", default=str(DEFAULT_OUTPUT))
    parser.add_argument("--replace", action="store_true", help="Atomically replace the existing database")
    args = parser.parse_args()

    source_json = source_path(args.source_json, PROJECT_ROOT)
    source_xlsx = source_path(args.source_xlsx, PROJECT_ROOT)
    transcript_dir = source_path(args.transcript_dir, PROJECT_ROOT)
    output = source_path(args.output, PROJECT_ROOT)
    for required in (source_json, source_xlsx, transcript_dir):
        if not required.exists():
            raise SystemExit(f"Required input missing: {required}")
    if output.exists() and not args.replace:
        raise SystemExit(f"Database already exists; pass --replace to rebuild: {output}")

    data = json.loads(source_json.read_text())
    if len(data.get("lessons", [])) != 18:
        raise SystemExit("Expected exactly 18 lessons; refusing to build")
    lesson_rows = data["lessons"]
    lesson_ids = {item["lesson_id"] for item in lesson_rows}
    if any(not lesson_id.startswith("lesson-") for lesson_id in lesson_ids):
        raise SystemExit("Unexpected lesson identifiers")
    output.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".teaching-materials-database-", suffix=".sqlite", dir=output.parent)
    os.close(fd)
    tmp = Path(tmp_name)
    conn = sqlite3.connect(tmp)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(SCHEMA)
    conn.execute("BEGIN IMMEDIATE")

    textbook_pdf = next((item.get("source_pdf") for item in data["textbook_pages"] if item.get("source_pdf")), "")
    companion_pdf = "/Users/ssyan110/Desktop/Work/teaching/shared/textbooks/博雅漢語教材/4. 博雅汉语听说-初级起步篇II-听力文本及参考答案.pdf"
    run_id = next(
        (
            parent.name
            for parent in source_json.parents
            if parent.parent.name == "runs" and parent.parent.parent.name == ".agent"
        ),
        source_json.parent.name,
    )
    course_key = "boya-elementary-ii:2027-spring:year-1-semester-2"
    conn.execute("INSERT INTO course_index VALUES(?,?,?,?,?,?,?)", (
        course_key, "2027-spring", "一年级下学期全班", "boya-elementary-ii",
        "博雅汉语听说·初级起步篇 II", "II", "source_review_draft_pending_human_review"))

    documents = {}
    inputs = {}

    def register_input(path_value, kind, note=""):
        if not path_value:
            return None
        path = source_path(path_value, PROJECT_ROOT)
        key = str(path)
        if key in inputs:
            return inputs[key]
        exists = path.is_file()
        digest = sha256(path) if exists else None
        size = path.stat().st_size if exists else None
        conn.execute("INSERT INTO source_inputs VALUES(?,?,?,?,?,?)", (key, digest, size, kind, int(exists), note))
        inputs[key] = {"sha256": digest, "bytes": size, "exists": exists}
        return inputs[key]

    def add_document(document_id, kind, path_value, status, note=""):
        if document_id in documents:
            return documents[document_id]
        info = register_input(path_value, kind, note)
        conn.execute("INSERT INTO source_documents VALUES(?,?,?,?,?,?,?)", (
            document_id, kind, str(path_value), info["sha256"] if info else None,
            info["bytes"] if info else None, status, note))
        documents[document_id] = str(path_value)
        return documents[document_id]

    textbook_doc = add_document("textbook-main", "textbook_scan_pdf", textbook_pdf,
                                "source_scan", "《初级起步篇II》教材扫描PDF")
    companion_doc = add_document("companion-transcript-answer", "companion_transcript_answer_pdf", companion_pdf,
                                 "source_scan", "听力文本及参考答案册；逐课页文本仍待人工核对")
    register_input(source_json, "consolidated_extraction_json", "build input")
    register_input(source_xlsx, "review_workbook_input", "page locator and vocabulary revision history")

    title_info = {}
    for lesson in lesson_rows:
        key = f"boya-elementary-ii:{lesson['lesson_id']}"
        title, title_source, title_status = extract_title(lesson, data["textbook_pages"], PROJECT_ROOT)
        title_info[lesson["lesson_id"]] = (title, title_source, title_status)
        review_path = source_path(lesson.get("review_json", ""), PROJECT_ROOT)
        review_hash = register_input(review_path, "lesson_review_json", "lesson-specific candidate/review source")
        ps, pe = int_range(lesson.get("printed_pages"))
        ss, se = int_range(lesson.get("source_pdf_pages"))
        conn.execute("""INSERT INTO lesson_index VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", (
            key, course_key, lesson["lesson_id"], lesson["lesson_number"], title, title_source, title_status,
            ps, pe, ss, se, compact(lesson.get("source_pdf_pages")),
            lesson.get("artifact_status") or "draft_pending_review", "not_approved",
            lesson.get("review_json"), lesson.get("review_json_version"),
            lesson.get("review_json_sha256"), lesson.get("known_gap"), lesson.get("source_schema")))

    # Main textbook OCR and the separate printed-page-to-scan-page evidence.
    page_index = {(p["lesson_id"], int(p["source_pdf_page"])): p for p in data["textbook_pages"]}
    for item in data["textbook_pages"]:
        lesson_id = item["lesson_id"]
        key = f"boya-elementary-ii:{lesson_id}"
        page_no = int(item["source_pdf_page"])
        ocr_path = item.get("ocr_file", "")
        input_info = register_input(ocr_path, "page_ocr_text", "machine OCR source page") if ocr_path else None
        page_id = f"textbook-main:{page_no:04d}"
        conn.execute("INSERT INTO source_pages VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            page_id, "textbook-main", key, "textbook_page", page_no,
            int(item["printed_page"]) if str(item.get("printed_page", "")).isdigit() else None,
            item.get("teacher_review_status") or "page_mapping_from_extraction_pending_review",
            item.get("section_tags"), item.get("audio_labels"), item.get("ocr_text_raw", ""),
            item.get("ocr_status", "machine_ocr_unreviewed"), item.get("teacher_review_status"),
            ocr_path, input_info["sha256"] if input_info else None))
        conn.execute("INSERT INTO page_print_references VALUES(?,?,?,?,?,?,?)", (
            page_id, key, page_no,
            int(item["printed_page"]) if str(item.get("printed_page", "")).isdigit() else None,
            item.get("section_tags", ""), ocr_path or textbook_pdf,
            "source_index_mapping_pending_page_by_page_human_review"))

    # Companion-book listening transcript and answer-key pages remain raw OCR with page provenance.
    transcript_doc_ids = {}
    transcript_page_counts = Counter()
    transcript_dir = transcript_dir.resolve()
    for lesson in lesson_rows:
        lesson_id = lesson["lesson_id"]
        key = f"boya-elementary-ii:{lesson_id}"
        path = transcript_dir / f"{lesson_id}-配套册来源OCR.md"
        if not path.is_file():
            continue
        doc_id = f"companion-ocr:{lesson_id}"
        transcript_doc_ids[lesson_id] = doc_id
        add_document(doc_id, "companion_page_ocr_bundle", path,
                     "raw_ocr_unreviewed", "Full per-lesson OCR source; may mix dialogue, exercise text, and answer candidates")
        for pdf_page, raw_text in transcript_pages(path):
            text_page_id = f"companion:{lesson_id}:{pdf_page:04d}"
            if lesson_id == "lesson-18" and pdf_page == 114:
                conn.execute("INSERT INTO source_pages VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
                    text_page_id, doc_id, None, "companion_publisher_back_cover", pdf_page, None,
                    "identified_by_source_image_audit_not_lesson_content",
                    "出版信息／系列介绍封底", "", raw_text,
                    "machine_ocr_preserved_not_lesson_transcript", "excluded_from_lesson_text_and_answer_scope", str(path),
                    inputs[str(path)]["sha256"]))
                continue
            conn.execute("INSERT INTO source_pages VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
                text_page_id, doc_id, key, "companion_transcript_or_answer_page", pdf_page, None,
                "mapped_by_companion_pdf_heading_machine_extracted",
                "配套册听力文本/练习/参考答案（页内混合）", "", raw_text,
                "machine_ocr_unreviewed", "pending_manual_page_and_text_review", str(path),
                inputs[str(path)]["sha256"]))
            conn.execute("INSERT INTO listening_text_pages VALUES(?,?,?,?,?,?,?,?)", (
                text_page_id, key, doc_id, pdf_page, "raw_companion_page_ocr", raw_text,
                "machine_ocr_unreviewed", "teacher_reference_only"))
            answer_label_ocr_hit = int(bool(re.search(r"答案\s*[：:]|参考答案|答案\s*[:：]", raw_text)))
            conn.execute("INSERT INTO answer_source_pages VALUES(?,?,?,?,?,?)", (
                f"answer-source:{lesson_id}:{pdf_page:04d}", key, text_page_id, answer_label_ocr_hit,
                "not_verified_item_by_item", "answer_label_ocr_hit is an OCR text-detection candidate only; it does not establish answer presence or correctness"))
            transcript_page_counts[lesson_id] += 1

    # Vocabulary master and course-specific occurrences/translations/examples.
    occurrences = defaultdict(list)
    candidate_map = defaultdict(list)
    for item in data["chatgpt_vocabulary_candidates"]:
        candidate_map[(item["lesson_id"], item["term"])].append(item)
    master_items = defaultdict(list)
    for item in data["vocabulary_and_names"]:
        master_items[item["term"]].append(item)
    master_key_for = {}
    for word, items in master_items.items():
        vocab_key = "boya-elementary-ii:vocab:" + hashlib.sha1(word.encode("utf-8")).hexdigest()[:12]
        master_key_for[word] = vocab_key
        first = items[0]
        lesson_numbers = sorted({lesson_rows[int(x["lesson_id"].split("-")[-1]) - 1]["lesson_number"] for x in items})
        conn.execute("INSERT INTO vocabulary_master VALUES(?,?,?,?,?,?,?,?,?)", (
            vocab_key, "boya-elementary-ii", "II", word, first.get("pinyin"),
            first.get("textbook_pos"), compact(lesson_numbers),
            "textbook_source_candidate_pending_review", "Master groups identical forms; lesson-specific meanings remain on occurrences"))
    vocab_order = Counter()
    for item in data["vocabulary_and_names"]:
        lesson_id = item["lesson_id"]
        lesson_number = int(lesson_id.split("-")[-1])
        key = f"boya-elementary-ii:{lesson_id}"
        title = title_info[lesson_id][0]
        word = item["term"]
        vocab_order[lesson_id] += 1
        occurrence_id = f"{key}:vocab:{vocab_order[lesson_id]:03d}"
        printed_page = compact(item.get("printed_page"))
        page_correction_terms = {23: "对", 24: "外面", 25: "租", 26: "地铁"}
        expected_page_term = page_correction_terms.get(vocab_order[lesson_id]) if lesson_id == "lesson-02" else None
        if expected_page_term and word != expected_page_term:
            raise SystemExit(f"Lesson 2 source mapping exception no longer matches item {vocab_order[lesson_id]}: {word}")
        page_corrected = bool(expected_page_term and printed_page == "13")
        if page_corrected:
            printed_page = "14"
        elif expected_page_term and printed_page != "14":
            raise SystemExit(f"Unexpected printed page for Lesson 2 item {vocab_order[lesson_id]} {word}: {printed_page}")
        vocab_key = master_key_for[word]
        candidates = candidate_map.get((lesson_id, word), [])
        candidate = candidates.pop(0) if candidates else {}
        conn.execute("INSERT INTO vocabulary_occurrences VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            occurrence_id, vocab_key, key, lesson_number, title, str(vocab_order[lesson_id]),
            item.get("record_type"), word, item.get("pinyin"), item.get("textbook_pos"),
            item.get("supplementary_pos"), printed_page, item.get("source_record"),
            "candidate_source_pending_textbook_check", item.get("teacher_review_status"), item.get("teacher_comment")))
        if page_corrected:
            conn.execute("INSERT INTO vocabulary_revision_history VALUES(?,?,?,?,?,?,?,?,?)", (
                f"boya-elementary-ii:revision:page-map-l02-{vocab_order[lesson_id]:02d}", lesson_id, word,
                compact(item.get("printed_page")), printed_page, "printed_page_mapping_correction",
                "staging/final-audit/lesson-01-02-review.md",
                "agent_scan_checked_pending_teacher_review",
                "Lesson 2 source page cross-check: vocabulary items 23–26 are on textbook printed page 14 (PDF page 25), not printed page 13."))
        candidate_status = candidate.get("status", "no_separate_chatgpt_candidate")
        conn.execute("INSERT INTO translations_vi VALUES(?,?,?,?,?,?,?,?,?)", (
            f"vi:{occurrence_id}", "vocabulary_occurrence", occurrence_id, key,
            "ChatGPT candidate" if candidate else "legacy source draft",
            candidate.get("vietnamese_meaning") or item.get("vietnamese_meaning_draft", ""),
            candidate_status, candidate.get("source", ""), "pending_human_review"))
        for order, sentence in enumerate([candidate.get("example_1"), candidate.get("example_2")], 1):
            if sentence:
                conn.execute("INSERT INTO example_sentences VALUES(?,?,?,?,?,?,?,?)", (
                    f"example:{occurrence_id}:{order}", occurrence_id, key, order, sentence,
                    "ChatGPT_candidate", candidate.get("source", ""), "pending_human_review"))
        occurrences[lesson_id].append(occurrence_id)

    # Activity groups preserve full source extraction for teachers; student slides use marker-only references.
    activity_ids_by_lesson = defaultdict(list)
    activity_audio_patterns = {}
    for n, item in enumerate(data["exercise_extraction_records"], 1):
        lesson_id = item["lesson_id"]
        key = f"boya-elementary-ii:{lesson_id}"
        activity_id = f"{key}:activity:{n:03d}"
        raw = item.get("full_extracted_text", "")
        source_page_texts = []
        printed_page_numbers = {int(v) for v in re.findall(r"\d+", compact(item.get("printed_pages")))}
        for page in data["textbook_pages"]:
            if page["lesson_id"] == lesson_id and int(page["printed_page"]) in printed_page_numbers:
                source_page_texts.append(compact(page.get("section_tags")) + "\n" + page.get("ocr_text_raw", ""))
        marker_text = raw + "\n" + "\n".join(source_page_texts)
        audio_labels = item.get("audio_tracks", "")
        conn.execute("INSERT INTO activities VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            activity_id, key, title_info[lesson_id][0], n, item.get("title"),
            parse_source_markers(marker_text), item.get("record_kind"), item.get("printed_pages"),
            audio_labels, raw, item.get("extraction_status", "pending_review"),
            item.get("teacher_review_status", "pending_review"), item.get("teacher_comment"),
            item.get("source_json"), item.get("source_field")))
        activity_ids_by_lesson[lesson_id].append(activity_id)
        activity_audio_patterns[activity_id] = (key, audio_labels, item.get("extraction_status", "pending_review"))

    # Audio assets and per-track transcript candidates.
    audio_refs = {(item["lesson_id"], item["audio"]): item for item in data["listening_text_references"]}
    track_counts = Counter()
    audio_id_by_key = {}
    for track in data["audio_tracks"]:
        lesson_id = track["lesson_id"]
        lesson_number = int(lesson_id.split("-")[-1])
        key = f"boya-elementary-ii:{lesson_id}"
        track_counts[lesson_id] += 1
        audio_id = f"{key}:audio:{track['track_id']}"
        audio_id_by_key[(lesson_id, track["track_id"])] = audio_id
        audio_path = source_path(track.get("file_path", ""), PROJECT_ROOT)
        audio_hash = register_input(audio_path, "publisher_audio", "canonical lesson track") if audio_path else None
        conn.execute("INSERT INTO audio_tracks VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            audio_id, key, title_info[lesson_id][0], track.get("track_id"), track.get("student_label"),
            track.get("file_path"), int(bool(track.get("file_exists"))), track.get("file_size_bytes"),
            audio_hash["sha256"] if audio_hash else None, compact(track.get("pdf_page_hits")),
            compact(track.get("printed_page_hits")), track.get("page_text_hit_status"), track.get("decode_status"),
            track.get("semantic_audio_review"), track.get("classroom_device_playback"),
            track.get("teacher_review_status"), track.get("teacher_comment")))
        ref = audio_refs.get((lesson_id, track.get("track_id")), {})
        conn.execute("INSERT INTO listening_text_references VALUES(?,?,?,?,?,?,?,?)", (
            audio_id, key, ref.get("source_type"), ref.get("source_file"),
            compact(ref.get("companion_pdf_pages")), ref.get("transcript", ""),
            "track_mapping_needs_lesson_review", ref.get("status", "not_mapped")))

    for activity_id, (key, audio_labels, source_status) in activity_audio_patterns.items():
        lesson_id = key.rsplit(":", 1)[-1]
        for track_id in re.findall(r"(?<!\d)(\d{1,2}-\d{1,2})(?!\d)", audio_labels or ""):
            audio_id = audio_id_by_key.get((lesson_id, track_id))
            if audio_id:
                conn.execute("INSERT OR IGNORE INTO activity_audio_links VALUES(?,?,?)", (
                    activity_id, audio_id, "copied_from_activity_extraction_pending_semantic_audio_check"))

    # Page locators are retained as separate evidence records, not inferred from audio filenames.
    source_wb = load_workbook(source_xlsx, read_only=True, data_only=True)
    if "练习与音轨页定位" not in source_wb.sheetnames:
        raise SystemExit("Review workbook lacks the activity page locator sheet")
    loc_ws = source_wb["练习与音轨页定位"]
    for i, row in enumerate(loc_ws.iter_rows(min_row=2, values_only=True), 1):
        if not row or not row[0]:
            continue
        lesson_id = str(row[0])
        key = f"boya-elementary-ii:{lesson_id}"
        try:
            pdf_page = int(row[3]) if row[3] is not None else None
        except (ValueError, TypeError):
            pdf_page = None
        conn.execute("INSERT INTO activity_page_refs VALUES(?,?,?,?,?,?,?,?,?)", (
            f"{key}:page-ref:{i:03d}", key, compact(row[2]), pdf_page, compact(row[4]),
            compact(row[5]), compact(row[6]), compact(row[7]), compact(row[8])))

    # QR payloads were decoded from each lesson-opening page using Apple Vision.
    for idx, lesson in enumerate(lesson_rows):
        lesson_id = lesson["lesson_id"]
        key = f"boya-elementary-ii:{lesson_id}"
        page = min(lesson.get("source_pdf_pages", [0]))
        conn.execute("INSERT INTO qr_assets VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)", (
            f"{key}:qr:lesson-opening", key, "textbook-main", page,
            min(lesson.get("printed_pages", [0])), QR_URLS[idx], "Apple Vision VNDetectBarcodesRequest",
            "qr_payload_decoded_from_textbook_scan", None, "redirect_target_not_resolved",
            None, "not_confirmed_as_audio_download", "Raw QR payload only; do not infer resolved audio URL"))

    # Per-lesson source status and explicit language-focus gap.
    textbook_counts = Counter(page["lesson_id"] for page in data["textbook_pages"])
    for lesson in lesson_rows:
        lesson_id = lesson["lesson_id"]
        key = f"boya-elementary-ii:{lesson_id}"
        folder = f"/Users/ssyan110/Desktop/Work/teaching/shared/textbooks/博雅漢語教材/audio/初级起步篇II/{lesson_id}"
        conn.execute("INSERT INTO lesson_source_status VALUES(?,?,?,?,?,?,?,?,?,?,?,?)", (
            key, lesson.get("review_json"), lesson.get("artifact_status", "draft_pending_review"),
            "not_approved", folder, track_counts[lesson_id], textbook_counts[lesson_id],
            transcript_page_counts[lesson_id], len(occurrences[lesson_id]),
            len(activity_ids_by_lesson[lesson_id]), 1,
            "Contents are aggregated from source extractions; individual review statuses remain unchanged"))
        conn.execute("INSERT INTO lesson_focus_status VALUES(?,?,?,?)", (
            key, "not_yet_synthesized", "derive_after_transcript_and_source_review",
            "Record teachable language patterns only after transcript/source verification; do not infer from OCR title or audio number."))

    # Existing findings plus detected workflow/data risks.
    findings = []
    for issue in data.get("review_issues", []):
        scope = issue.get("范围") or issue.get("scope") or ""
        finding = issue.get("已知情况") or issue.get("known_uncertainty") or ""
        action = issue.get("审阅动作") or issue.get("review_action") or ""
        status = issue.get("状态") or issue.get("status") or "pending"
        if status == "scope_not_integrated" and "听力文本" in scope:
            finding = "旧版未将配套册听力文本按课集中；现已导入18课、109页课程OCR，并将PDF第114页封底留在来源页库、排除出第18课文本。逐页修订仍待教师确认，逐轨对应仍未完成。"
            action = "继续逐页核对源PDF，逐课验证文本与音轨关系。"
            status = "raw_pages_integrated_text_review_open"
        if "content-review-copy-v01" in finding:
            finding = "上一版第1课审核稿未呈现资料库的活动标记和听力文本对应；由本轮集中主库重做后再供审阅。"
            action = "以SQLite主库生成第1课审核稿；旧稿仅保留为历史版本。"
            status = "superseded_by_database_sourced_review"
        findings.append((issue.get("priority", "medium"), finding, action, status))
    findings.extend([
        ("high", "18个教材首页QR已解码为原始短链接，但跳转目标尚未解析。", "逐条核实最终目标和内容类型；不要将QR payload当成已下载音源。", "open"),
        ("high", "配套听力文本已按页集中导入，当前为机器OCR原文，可能混有题目和答案。", "逐页对照配套PDF并在逐课审核时记录校对状态。", "open"),
        ("high", "音轨技术解码记录不等同于人工试听、题目语义匹配或课堂设备播放。", "逐课核音轨与教材活动，并记录独立状态。", "open"),
        ("high", "第3、4课旧索引课名是教材总书名；新库从教材首页OCR取候选课名。", "人工对照原页确认后再作为正式课名。", "open"),
        ("high", "第16课原教材印刷页154–155缺页。", "只使用标明来源的配套册替代练习；不得称作原书复原。", "open"),
        ("medium", "每课资料JSON字段结构存在差异。", "后续审核稿从规范数据库的稳定字段读取，旧JSON仅作为输入证据。", "open"),
        ("high", "答案来源页的 answer_label_ocr_hit 仅表示 OCR 是否命中‘答案’字样；已知有漏检与封底假阳性。", "不得用此字段判断扫描页是否有答案或答案是否正确；答案存在情况与逐题核验状态分开记录。", "field_semantics_explicit_ocr_candidate_only"),
        ("high", "第2课词语23–26的印刷页码已按扫描核对由P13更正为P14。", "修订历史保留原值与扫描依据；仍等待教师对资料库版本确认。", "source_page_mapping_corrected_pending_teacher_review"),
        ("high", "配套册PDF第114页已识别为出版封底，不属于第18课听力文本或答案页。", "保留在来源页表并标记封底；不导入listening_text_pages或answer_source_pages。", "source_scope_corrected"),
    ])
    for n, (severity, finding, rule, status) in enumerate(findings, 1):
        conn.execute("INSERT INTO quality_findings VALUES(?,?,?,?,?,?)", (
            f"boya-elementary-ii:quality:{n:03d}", severity, finding,
            str(source_json), rule, status))

    # Import vocabulary revision history while retaining its origin in the input workbook.
    rev_ws = source_wb["词语修订记录"] if "词语修订记录" in source_wb.sheetnames else None
    if rev_ws:
        headers = [cell.value for cell in rev_ws[1]]
        for n, row in enumerate(rev_ws.iter_rows(min_row=2, values_only=True), 1):
            values = dict(zip(headers, row))
            conn.execute("INSERT INTO vocabulary_revision_history VALUES(?,?,?,?,?,?,?,?,?)", (
                f"boya-elementary-ii:revision:{n:03d}", compact(values.get("lesson_id")),
                compact(values.get("term")), compact(values.get("旧释义/例句")),
                compact(values.get("新释义/例句")), compact(values.get("修改类型")),
                str(source_xlsx), compact(values.get("状态")), json.dumps(values, ensure_ascii=False, default=str)))

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    metadata = {
        "database_name": "Boya Elementary II Teaching Materials Source Database",
        "database_version": "0.2.0",
        "build_timestamp_utc": now,
        "canonical_source_of_truth": "SQLite; review workbook is a derived view",
        "offering_id": "2027-spring",
        "class_scope": "一年级下学期全班",
        "textbook_id": "boya-elementary-ii",
        "run_id": run_id,
        "source_record_rule": "Keep raw OCR, candidate content, source mapping, human review, and approval states separate",
        "student_exercise_rule": "Student pages show textbook exercise marker/page/audio only; never copy full question text",
    }
    conn.executemany("INSERT INTO metadata VALUES(?,?)", metadata.items())

    conn.commit()
    fk_errors = conn.execute("PRAGMA foreign_key_check").fetchall()
    integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
    counts = {table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0] for table in [
        "lesson_index", "source_pages", "vocabulary_occurrences", "activities", "activity_page_refs",
        "audio_tracks", "qr_assets", "listening_text_pages", "answer_source_pages", "content_audit_reports", "source_inputs"]}
    checks = {
        "integrity": integrity == "ok",
        "foreign_keys": not fk_errors,
        "lesson_count": counts["lesson_index"] == 18,
        "textbook_pages": counts["source_pages"] >= len(data["textbook_pages"]),
        "vocabulary_count": counts["vocabulary_occurrences"] == len(data["vocabulary_and_names"]),
        "activity_count": counts["activities"] == len(data["exercise_extraction_records"]),
        "audio_count": counts["audio_tracks"] == len(data["audio_tracks"]),
        "qr_count": counts["qr_assets"] == 18,
        "transcripts_18_lessons": conn.execute("SELECT COUNT(DISTINCT lesson_key) FROM listening_text_pages").fetchone()[0] == 18,
    }
    conn.close()
    if not all(checks.values()):
        tmp.unlink(missing_ok=True)
        raise SystemExit(f"Validation failed: {json.dumps({'checks': checks, 'foreign_key_errors': fk_errors}, ensure_ascii=False)}")
    if output.exists() and not args.replace:
        tmp.unlink(missing_ok=True)
        raise SystemExit(f"Database appeared during build; refusing replacement: {output}")
    os.chmod(tmp, 0o644)
    os.replace(tmp, output)
    print(json.dumps({"output": str(output), "counts": counts, "checks": checks,
                      "input_files_hashed": len(inputs)}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (sqlite3.Error, OSError, KeyError, ValueError) as exc:
        print(f"database build failed: {exc}", file=sys.stderr)
        raise
