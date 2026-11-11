#!/usr/bin/env python3
"""Resolve textbook QR pages and verify their audio playlists against local tracks."""

import argparse
import hashlib
import json
import re
import sqlite3
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB = ROOT / "textbooks/boya-elementary-ii/source/derived/teaching-materials-database.sqlite"
TRACK_PATTERN = re.compile(r'"title":"(\d{1,2}-\d{1,2})","play_url":"([^"]+)"')


def fetch_page(row):
    qr_id, lesson_key, raw_url = row
    req = Request(raw_url, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(req, timeout=20) as response:
        body = response.read()
        final_url = response.geturl()
        status = response.status
    html = body.decode("utf-8", "replace")
    title_match = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    title = re.sub(r"\s+", " ", title_match.group(1)).strip() if title_match else ""
    items = []
    seen = set()
    for label, escaped_url in TRACK_PATTERN.findall(html):
        play_url = escaped_url.replace("\\/", "/")
        key = (label, play_url)
        if key not in seen:
            seen.add(key)
            items.append((label, play_url))
    return {
        "qr_id": qr_id, "lesson_key": lesson_key, "raw_url": raw_url,
        "final_url": final_url, "http_status": status, "title": title,
        "html_sha256": hashlib.sha256(body).hexdigest(), "html_bytes": len(body),
        "items": items,
    }


def head_audio(item):
    try:
        req = Request(item["play_url"], headers={"User-Agent": "Mozilla/5.0"}, method="HEAD")
        with urlopen(req, timeout=20) as response:
            headers = response.headers
            return {
                **item, "remote_http_status": response.status,
                "remote_content_type": headers.get("Content-Type", "").split(";")[0].lower(),
                "remote_content_length": int(headers["Content-Length"]) if headers.get("Content-Length", "").isdigit() else None,
                "remote_etag": headers.get("ETag"),
                "remote_last_modified": headers.get("Last-Modified"),
                "head_error": None,
            }
    except Exception as exc:
        return {**item, "remote_http_status": None, "remote_content_type": "",
                "remote_content_length": None, "remote_etag": None, "remote_last_modified": None,
                "head_error": f"{type(exc).__name__}: {exc}"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", default=str(DEFAULT_DB))
    args = parser.parse_args()
    db = Path(args.db)
    conn = sqlite3.connect(db)
    conn.execute("PRAGMA foreign_keys=ON")
    qr_rows = conn.execute("SELECT qr_id, lesson_key, payload_url FROM qr_assets ORDER BY lesson_key").fetchall()
    expected_by_lesson = {}
    for lesson_key, track_id, file_path, file_exists, file_size in conn.execute(
        "SELECT lesson_key,track_id,file_path,file_exists,file_size_bytes FROM audio_tracks"
    ):
        expected_by_lesson.setdefault(lesson_key, {})[track_id] = {
            "audio_id": f"{lesson_key}:audio:{track_id}",
            "file_path": file_path, "file_exists": bool(file_exists), "file_size": file_size,
        }

    pages = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = [pool.submit(fetch_page, row) for row in qr_rows]
        for future in as_completed(futures):
            pages.append(future.result())
    pages.sort(key=lambda p: p["lesson_key"])

    page_errors = []
    all_remote_items = []
    page_summaries = []
    for page in pages:
        expected = expected_by_lesson.get(page["lesson_key"], {})
        remote_labels = [item[0] for item in page["items"]]
        expected_labels = set(expected)
        missing = sorted(expected_labels - set(remote_labels))
        unexpected = sorted(set(remote_labels) - expected_labels)
        lesson_number = int(page["lesson_key"].rsplit("-", 1)[1])
        title_matches = f"第{lesson_number}课" in page["title"]
        if page["http_status"] != 200 or not title_matches or missing or unexpected:
            page_errors.append({"lesson": page["lesson_key"], "title": page["title"], "missing": missing, "unexpected": unexpected})
        page["local_labels_match"] = not missing and not unexpected and title_matches
        page_summaries.append({"lesson": page["lesson_key"], "title": page["title"],
                               "playlist_tracks": len(page["items"]), "local_tracks": len(expected),
                               "all_ids_match": page["local_labels_match"], "final_url": page["final_url"]})
        for order, (label, play_url) in enumerate(page["items"], 1):
            local = expected.get(label)
            all_remote_items.append({
                "qr_id": page["qr_id"], "lesson_key": page["lesson_key"],
                "track_label": label, "playlist_order": order, "play_url": play_url,
                "audio_id": local["audio_id"] if local else None,
                "local_file_exists": local["file_exists"] if local else False,
                "local_content_length": local["file_size"] if local else None,
                "mapping_status": "qr_playlist_label_matches_local_track" if local else "no_local_track_match",
            })

    results = []
    with ThreadPoolExecutor(max_workers=12) as pool:
        futures = [pool.submit(head_audio, item) for item in all_remote_items]
        for future in as_completed(futures):
            results.append(future.result())
    by_key = {(r["lesson_key"], r["track_label"]): r for r in results}
    errors = []
    for item in all_remote_items:
        result = by_key[(item["lesson_key"], item["track_label"])]
        item.update({k: result.get(k) for k in ["remote_http_status", "remote_content_type", "remote_content_length", "remote_etag", "remote_last_modified", "head_error"]})
        length_matches = item["local_content_length"] is not None and item["remote_content_length"] == item["local_content_length"]
        item["length_match_status"] = "matches" if length_matches else "mismatch_or_missing"
        if (item["remote_http_status"] != 200 or item["remote_content_type"] != "audio/mpeg"
                or not item["local_file_exists"] or not length_matches or not item["audio_id"]):
            errors.append({"lesson": item["lesson_key"], "track": item["track_label"],
                           "http": item["remote_http_status"], "type": item["remote_content_type"],
                           "remote_bytes": item["remote_content_length"], "local_bytes": item["local_content_length"],
                           "error": item["head_error"]})

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with conn:
        conn.execute("DELETE FROM qr_audio_assets")
        for page in pages:
            page_status = "resolved_http_200_playlist_matches_local_audio_ids" if page["local_labels_match"] else "page_or_track_mapping_needs_review"
            conn.execute("""UPDATE qr_assets SET resolved_url=?, redirect_status=?, target_content=?,
                audio_download_status=?, note=? WHERE qr_id=?""", (
                page["final_url"], f"HTTP {page['http_status']}",
                f"{page['title']}; {len(page['items'])} publisher audio entries",
                "local_track_list_verified_remote_size_check_pending" if page["local_labels_match"] else "mapping_review_required",
                f"QR landing HTML SHA-256={page['html_sha256']}; fetched={now}; raw HTML not retained",
                page["qr_id"]))
            conn.execute("INSERT OR REPLACE INTO source_inputs VALUES(?,?,?,?,?,?)", (
                page["final_url"], page["html_sha256"], page["html_bytes"],
                "remote_qr_landing_page_snapshot_hash", 1, f"Fetched via {page['raw_url']} at {now}"))
        for item in all_remote_items:
            conn.execute("INSERT INTO qr_audio_assets VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", (
                f"{item['qr_id']}:{item['track_label']}", item["qr_id"], item["audio_id"],
                item["track_label"], item["playlist_order"], item["play_url"], item["remote_http_status"],
                item["remote_content_type"], item["remote_content_length"], item["local_content_length"],
                item["length_match_status"], item["remote_etag"], item["remote_last_modified"], now,
                item["mapping_status"]))
        overall = not page_errors and not errors and len(all_remote_items) == 280
        conn.execute("INSERT OR REPLACE INTO metadata VALUES(?,?)", ("qr_audio_sync_checked_at_utc", now))
        conn.execute("INSERT OR REPLACE INTO metadata VALUES(?,?)", ("qr_audio_sync_status", "pass" if overall else "needs_review"))
        conn.execute("INSERT OR REPLACE INTO metadata VALUES(?,?)", ("qr_audio_sync_remote_tracks", str(len(all_remote_items))))
        if overall:
            conn.execute("""UPDATE quality_findings SET finding=?, use_rule=?, status=?
                WHERE finding_id='boya-elementary-ii:quality:009'""", (
                "18个教材首页QR已解析到对应出版社音频页；280个网页音轨编号与本地文件逐条匹配，远端HTTP 200/audio/mpeg且Content-Length均与本地一致。",
                "保留短链接、最终网页和每轨play_url；长度匹配不代表重新下载或字节级哈希相同。",
                "resolved_page_playlist_and_length_match"))
            conn.execute("""UPDATE quality_findings SET status=?
                WHERE finding_id='boya-elementary-ii:quality:006'""", (
                "superseded_by_database_sourced_review_v02",))
        for lesson_key in expected_by_lesson:
            conn.execute("UPDATE qr_assets SET audio_download_status=? WHERE lesson_key=?", (
                "publisher_playlist_matches_local_track_ids_and_sizes; audio_files_already_present; not_redownloaded"
                if not errors and not page_errors else "playlist_or_asset_check_needs_review", lesson_key))
            conn.execute("UPDATE lesson_source_status SET source_notes=? WHERE lesson_key=?", (
                "QR page title and track IDs checked; remote audio/mpeg HTTP HEAD and Content-Length compared with local files; exact bytes not re-downloaded/rehashed.", lesson_key))

    integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
    fk_errors = conn.execute("PRAGMA foreign_key_check").fetchall()
    conn.close()
    summary = {"db": str(db), "remote_qr_pages": len(pages), "remote_track_links": len(all_remote_items),
               "page_errors": page_errors, "track_errors_count": len(errors), "track_errors_sample": errors[:10],
               "checks": {"integrity": integrity == "ok", "foreign_keys": not fk_errors,
                          "all_tracks_matched": not errors, "all_pages_matched": not page_errors,
                          "expected_track_count": len(all_remote_items) == 280},
               "pages": page_summaries}
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if not all(summary["checks"].values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
