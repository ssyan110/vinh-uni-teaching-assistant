#!/usr/bin/env python3
"""Lossless, staging-only migration of the quasi-intermediate-I legacy sources.

No publication, original-file writes, reapproval, PDF extraction, audio playback,
or external database dependencies. Missing checkout inputs may be read from an
EXPLICIT git fallback ref, pinned to its commit and blob; nothing is checked out.

Consumer API (connections should use SQLite URI mode=ro):
    read_migrated_source(conn, lesson_key) -> dict
    verify_original_file_hash(conn, lesson_key, project_root) -> bool
    verify_source_inputs(conn, project_root) -> list[dict]
    validate_normalized_records(conn) -> list[str]  # captured SQL projections only

legacy_sources(lesson_key, input_id, canonical_json) is a FROZEN compatibility
snapshot, not a second mutable master. source_inputs holds original paths, exact
JSON bytes, SHA-256, byte sizes and filesystem/git provenance. Approval source
paths/hashes must remain bound to those original bytes; a git-backed snapshot
DOES NOT make a missing working-tree approval path present. The file-hash helper
therefore returns False for missing files even when their git snapshot is valid.
read_migrated_source returns the exact legacy object, without adding lesson_key,
rewriting approvals, or replacing old pending states with book completion.

After a separately authorized cutover, SQLite is the sole structured master;
legacy JSON consumers should use this read-only adapter or one-way exports. Do
not edit canonical_json or round-trip exports into a parallel mutable JSON tree.
"""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import sqlite3
import subprocess
from typing import Any

TEXTBOOK_ID = "boya-quasi-intermediate-i"
SCHEMA_VERSION = 1
DEFAULT_ROOT = Path(__file__).resolve().parents[1]
CANONICAL_RELATIVE = f"textbooks/{TEXTBOOK_ID}/source/derived/teaching-materials-database.sqlite"
REGISTRY_PATH = "course/lesson-registry.json"
TEXTBOOK_PATH = f"textbooks/{TEXTBOOK_ID}/textbook.json"
INVENTORY_PATH = f"textbooks/{TEXTBOOK_ID}/source/source-inventory.json"

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE metadata(key TEXT PRIMARY KEY, value_json TEXT NOT NULL CHECK(json_valid(value_json)));
CREATE TABLE source_inputs(
 input_id TEXT PRIMARY KEY, path TEXT NOT NULL UNIQUE,
 storage_kind TEXT NOT NULL CHECK(storage_kind IN ('filesystem','git','missing')),
 sha256 TEXT CHECK(sha256 IS NULL OR (length(sha256)=64 AND sha256 NOT GLOB '*[^0-9a-f]*')),
 size_bytes INTEGER CHECK(size_bytes IS NULL OR size_bytes>=0),
 git_commit TEXT, git_blob_oid TEXT, raw_bytes BLOB,
 CHECK((storage_kind='missing' AND sha256 IS NULL AND size_bytes IS NULL) OR
       (storage_kind!='missing' AND sha256 IS NOT NULL AND size_bytes IS NOT NULL)),
 CHECK(storage_kind!='git' OR (git_commit IS NOT NULL AND git_blob_oid IS NOT NULL)),
 CHECK(raw_bytes IS NULL OR length(raw_bytes)=size_bytes)
);
CREATE TABLE documents(
 input_id TEXT PRIMARY KEY REFERENCES source_inputs(input_id),
 document_json TEXT NOT NULL CHECK(json_valid(document_json))
);
CREATE TABLE json_nodes(
 input_id TEXT NOT NULL REFERENCES documents(input_id), pointer TEXT NOT NULL,
 parent_pointer TEXT, ordinal INTEGER NOT NULL CHECK(ordinal>=0), member_key TEXT,
 node_type TEXT NOT NULL CHECK(node_type IN ('object','array','string','number','boolean','null')),
 value_json TEXT NOT NULL CHECK(json_valid(value_json)),
 PRIMARY KEY(input_id,pointer),
 FOREIGN KEY(input_id,parent_pointer) REFERENCES json_nodes(input_id,pointer),
 UNIQUE(input_id,parent_pointer,ordinal),
 CHECK((pointer='' AND parent_pointer IS NULL) OR (pointer!='' AND parent_pointer IS NOT NULL))
);
CREATE TABLE lessons(
 lesson_key TEXT PRIMARY KEY CHECK(lesson_key='{book}:' || lesson_id),
 lesson_id TEXT NOT NULL UNIQUE, lesson_number INTEGER NOT NULL UNIQUE CHECK(lesson_number BETWEEN 1 AND 12),
 registry_order INTEGER NOT NULL UNIQUE CHECK(registry_order>=0), course_id TEXT,
 registry_json TEXT NOT NULL CHECK(json_valid(registry_json)),
 source_qa_status TEXT NOT NULL CHECK(source_qa_status='not_performed_by_migration')
);
CREATE TABLE legacy_sources(
 lesson_key TEXT PRIMARY KEY REFERENCES lessons(lesson_key),
 input_id TEXT NOT NULL UNIQUE REFERENCES documents(input_id),
 canonical_json TEXT NOT NULL CHECK(json_valid(canonical_json))
);
CREATE TABLE recorded_states(
 state_id TEXT PRIMARY KEY, input_id TEXT NOT NULL REFERENCES documents(input_id),
 pointer TEXT NOT NULL, lesson_key TEXT REFERENCES lessons(lesson_key),
 state_kind TEXT NOT NULL CHECK(state_kind IN ('legacy_review','legacy_status','recorded_book_completion')),
 value_json TEXT NOT NULL CHECK(json_valid(value_json)),
 UNIQUE(input_id,pointer), FOREIGN KEY(input_id,pointer) REFERENCES json_nodes(input_id,pointer)
);
CREATE TABLE sections(
 section_id TEXT PRIMARY KEY, lesson_key TEXT NOT NULL REFERENCES lessons(lesson_key),
 input_id TEXT NOT NULL, pointer TEXT NOT NULL, ordinal INTEGER NOT NULL CHECK(ordinal>=0),
 original_id_json TEXT NOT NULL CHECK(json_valid(original_id_json)),
 item_json TEXT NOT NULL CHECK(json_valid(item_json)), UNIQUE(lesson_key,ordinal),
 FOREIGN KEY(input_id,pointer) REFERENCES json_nodes(input_id,pointer)
);
CREATE TABLE page_references(
 reference_id TEXT PRIMARY KEY, lesson_key TEXT NOT NULL REFERENCES lessons(lesson_key),
 input_id TEXT NOT NULL, pointer TEXT NOT NULL, field_name TEXT NOT NULL,
 sequence_json TEXT NOT NULL CHECK(json_valid(sequence_json)),
 interpretation TEXT NOT NULL CHECK(interpretation='legacy_sequence_not_expanded'),
 UNIQUE(input_id,pointer), FOREIGN KEY(input_id,pointer) REFERENCES json_nodes(input_id,pointer)
);
CREATE TABLE source_pages(
 page_id TEXT PRIMARY KEY, lesson_key TEXT NOT NULL REFERENCES lessons(lesson_key),
 input_id TEXT NOT NULL, pointer TEXT NOT NULL, pdf_page_json TEXT CHECK(json_valid(pdf_page_json)),
 printed_page_json TEXT CHECK(json_valid(printed_page_json)), item_json TEXT NOT NULL CHECK(json_valid(item_json)),
 UNIQUE(input_id,pointer), FOREIGN KEY(input_id,pointer) REFERENCES json_nodes(input_id,pointer)
);
CREATE TABLE vocabulary(
 occurrence_id TEXT PRIMARY KEY, section_id TEXT NOT NULL REFERENCES sections(section_id),
 input_id TEXT NOT NULL, pointer TEXT NOT NULL, ordinal INTEGER NOT NULL CHECK(ordinal>=0),
 category TEXT NOT NULL CHECK(category IN ('entries','proper_nouns','idioms')),
 original_number_json TEXT NOT NULL CHECK(json_valid(original_number_json)),
 word TEXT, pinyin TEXT, part_of_speech TEXT, gloss TEXT,
 item_json TEXT NOT NULL CHECK(json_valid(item_json)), UNIQUE(input_id,pointer),
 UNIQUE(section_id,category,ordinal), FOREIGN KEY(input_id,pointer) REFERENCES json_nodes(input_id,pointer)
);
CREATE TABLE texts(
 text_id TEXT PRIMARY KEY, section_id TEXT NOT NULL REFERENCES sections(section_id),
 input_id TEXT NOT NULL, pointer TEXT NOT NULL, title TEXT, text_value TEXT NOT NULL,
 UNIQUE(input_id,pointer), FOREIGN KEY(input_id,pointer) REFERENCES json_nodes(input_id,pointer)
);
CREATE TABLE expressions(
 expression_id TEXT PRIMARY KEY, section_id TEXT NOT NULL REFERENCES sections(section_id),
 input_id TEXT NOT NULL, pointer TEXT NOT NULL, expression TEXT,
 item_json TEXT NOT NULL CHECK(json_valid(item_json)), UNIQUE(input_id,pointer),
 FOREIGN KEY(input_id,pointer) REFERENCES json_nodes(input_id,pointer)
);
CREATE TABLE exercises(
 exercise_id TEXT PRIMARY KEY, section_id TEXT NOT NULL REFERENCES sections(section_id),
 input_id TEXT NOT NULL, pointer TEXT NOT NULL, original_key TEXT NOT NULL,
 ordinal INTEGER NOT NULL CHECK(ordinal>=0), category TEXT NOT NULL,
 item_count INTEGER NOT NULL CHECK(item_count>=0),
 item_json TEXT NOT NULL CHECK(json_valid(item_json)), UNIQUE(input_id,pointer),
 FOREIGN KEY(input_id,pointer) REFERENCES json_nodes(input_id,pointer)
);
CREATE TABLE exercise_items(
 exercise_id TEXT NOT NULL REFERENCES exercises(exercise_id), ordinal INTEGER NOT NULL CHECK(ordinal>=0),
 input_id TEXT NOT NULL, pointer TEXT NOT NULL, item_json TEXT NOT NULL CHECK(json_valid(item_json)),
 PRIMARY KEY(exercise_id,ordinal), FOREIGN KEY(input_id,pointer) REFERENCES json_nodes(input_id,pointer)
);
CREATE TABLE audio_tracks(
 audio_id TEXT PRIMARY KEY, lesson_key TEXT NOT NULL REFERENCES lessons(lesson_key),
 input_id TEXT NOT NULL, pointer TEXT NOT NULL, ordinal INTEGER NOT NULL CHECK(ordinal>=0),
 origin TEXT NOT NULL CHECK(origin IN ('canonical','inventory')),
 label TEXT, local_path TEXT, source_url TEXT,
 claimed_sha256_json TEXT NOT NULL CHECK(json_valid(claimed_sha256_json)),
 item_json TEXT NOT NULL CHECK(json_valid(item_json)), UNIQUE(input_id,pointer),
 UNIQUE(lesson_key,origin,ordinal), FOREIGN KEY(input_id,pointer) REFERENCES json_nodes(input_id,pointer)
);
CREATE TABLE section_audio(
 section_id TEXT NOT NULL REFERENCES sections(section_id), input_id TEXT NOT NULL, pointer TEXT NOT NULL,
 label_json TEXT NOT NULL CHECK(json_valid(label_json)), audio_id TEXT REFERENCES audio_tracks(audio_id),
 PRIMARY KEY(section_id,pointer), FOREIGN KEY(input_id,pointer) REFERENCES json_nodes(input_id,pointer)
);
CREATE TABLE qr_evidence(
 qr_id TEXT PRIMARY KEY, lesson_key TEXT NOT NULL REFERENCES lessons(lesson_key),
 input_id TEXT NOT NULL, pointer TEXT NOT NULL, qr_url TEXT, landing_page TEXT,
 item_json TEXT NOT NULL CHECK(json_valid(item_json)), UNIQUE(input_id,pointer),
 FOREIGN KEY(input_id,pointer) REFERENCES json_nodes(input_id,pointer)
);
CREATE TABLE input_references(
 input_id TEXT NOT NULL, pointer TEXT NOT NULL, target_input_id TEXT NOT NULL REFERENCES source_inputs(input_id),
 PRIMARY KEY(input_id,pointer), FOREIGN KEY(input_id,pointer) REFERENCES json_nodes(input_id,pointer)
);
CREATE TABLE input_claims(
 claim_id TEXT PRIMARY KEY, input_id TEXT NOT NULL REFERENCES documents(input_id), pointer TEXT NOT NULL,
 target_input_id TEXT NOT NULL REFERENCES source_inputs(input_id),
 expected_sha256_json TEXT NOT NULL CHECK(json_valid(expected_sha256_json)),
 expected_size_json TEXT NOT NULL CHECK(json_valid(expected_size_json)),
 verification_status TEXT NOT NULL CHECK(verification_status IN ('match','mismatch','invalid_claim','missing','unclaimed')),
 UNIQUE(input_id,pointer), FOREIGN KEY(input_id,pointer) REFERENCES json_nodes(input_id,pointer)
);
CREATE TABLE quality_findings(
 finding_id TEXT PRIMARY KEY, lesson_key TEXT REFERENCES lessons(lesson_key),
 input_id TEXT REFERENCES source_inputs(input_id), code TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status='unresolved'), detail_json TEXT NOT NULL CHECK(json_valid(detail_json))
);
CREATE TABLE migration_manifest(id INTEGER PRIMARY KEY CHECK(id=1), manifest_json TEXT NOT NULL CHECK(json_valid(manifest_json)));
CREATE INDEX vocabulary_word_idx ON vocabulary(word);
CREATE INDEX audio_label_idx ON audio_tracks(lesson_key,label);
CREATE INDEX findings_code_idx ON quality_findings(code,status);
CREATE INDEX nodes_parent_idx ON json_nodes(input_id,parent_pointer,ordinal);
""".replace("{book}", TEXTBOOK_ID)


class MigrationError(ValueError):
    """Invalid or unsafe migration; no successful staging result was produced."""


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _id(kind: str, *parts: Any) -> str:
    return kind + ":" + _sha(_json(parts).encode("utf-8"))


def _pointer(parent: str, key: Any) -> str:
    return parent + "/" + str(key).replace("~", "~0").replace("/", "~1")


def _load_json(raw: bytes) -> dict:
    def pairs(items):
        obj = {}
        for key, value in items:
            if key in obj:
                raise MigrationError(f"Duplicate JSON key cannot be normalized losslessly: {key!r}")
            obj[key] = value
        return obj
    def invalid(value):
        raise MigrationError(f"Nonstandard JSON number: {value}")
    result = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=pairs, parse_constant=invalid)
    if not isinstance(result, dict):
        raise MigrationError("Expected a JSON object")
    _json(result)  # Reject nonfinite parsed numbers too.
    return result


def _path(root: Path, relative: str) -> Path:
    parts = PurePosixPath(relative)
    if parts.is_absolute() or ".." in parts.parts or "\\" in relative:
        raise MigrationError(f"Unsafe input path: {relative!r}")
    candidate = root / relative
    if not candidate.resolve().is_relative_to(root):
        raise MigrationError(f"Input escapes project root: {relative!r}")
    return candidate


def _git(root: Path, *args: str) -> bytes:
    proc = subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=False)
    if proc.returncode:
        raise MigrationError(f"git {' '.join(args)} failed: {proc.stderr.decode(errors='replace').strip()}")
    return proc.stdout


def _safe_output(root: Path, output: Path) -> Path:
    output = output if output.is_absolute() else root / output
    resolved = output.resolve()
    staging = root / ".agent" / "runs"
    if staging.resolve() != staging or not resolved.is_relative_to(staging):
        raise MigrationError("Output must be inside the project's real .agent/runs/ staging tree")
    if resolved == root / CANONICAL_RELATIVE or resolved.suffix != ".sqlite":
        raise MigrationError("Refusing canonical/non-SQLite output")
    # Resolve-only validation must not permit a symlinked directory to redirect writes.
    for part in [output, *output.parents]:
        if part == root:
            break
        if part.is_symlink():
            raise MigrationError(f"Symlinked output is forbidden: {part}")
    return resolved


def read_migrated_source(conn: sqlite3.Connection, lesson_key: str) -> dict:
    """Return frozen legacy content, validating stored byte hash and semantic copy.

    Raises KeyError for an unmigrated key, MigrationError for corrupted snapshots.
    No working-tree lookup, export, normalization, approval or filesystem writes.
    """
    row = conn.execute("""SELECT l.canonical_json,s.raw_bytes,s.sha256 FROM legacy_sources l
                          JOIN source_inputs s USING(input_id) WHERE l.lesson_key=?""", (lesson_key,)).fetchone()
    if row is None:
        raise KeyError(lesson_key)
    raw = bytes(row[1])
    original = _load_json(raw)
    match = re.fullmatch(re.escape(TEXTBOOK_ID) + r":(lesson-(0[1-9]|1[0-2]))", lesson_key)
    identity_matches = (match is not None and original.get("textbook_id") == TEXTBOOK_ID
                        and original.get("lesson_id") == match.group(1)
                        and original.get("lesson_number") == int(match.group(2))
                        and original.get("lesson_key", lesson_key) == lesson_key)
    if (not identity_matches or _sha(raw) != row[2]
            or _json(original) != _json(_load_json(row[0].encode("utf-8")))):
        raise MigrationError(f"Corrupt migrated snapshot/hash/identity: {lesson_key}")
    return _load_json(row[0].encode("utf-8"))


def verify_original_file_hash(conn: sqlite3.Connection, lesson_key: str, project_root: Path | str) -> bool:
    """Check CURRENT original filesystem bytes; False if absent or changed.

    Never treat git recovery as presence of an approval-bound working-tree file.
    Use verify_source_inputs to verify pinned git blobs separately.
    """
    row = conn.execute("""SELECT s.path,s.sha256,s.size_bytes FROM legacy_sources l
                          JOIN source_inputs s USING(input_id) WHERE l.lesson_key=?""", (lesson_key,)).fetchone()
    if row is None:
        raise KeyError(lesson_key)
    path = _path(Path(project_root).resolve(), row[0])
    return path.is_file() and path.stat().st_size == row[2] and _sha(path.read_bytes()) == row[1]


def verify_source_inputs(conn: sqlite3.Connection, project_root: Path | str) -> list[dict]:
    """Read-only reconciliation against actual files or exact pinned git blobs."""
    root = Path(project_root).resolve()
    checks = []
    for input_id, path, kind, expected, size, commit, blob, raw in conn.execute(
            "SELECT input_id,path,storage_kind,sha256,size_bytes,git_commit,git_blob_oid,raw_bytes FROM source_inputs ORDER BY path"):
        check = {"input_id": input_id, "path": path, "storage_kind": kind}
        if kind == "missing":
            check["status"] = "unresolved_missing"
        else:
            try:
                actual = _path(root, path).read_bytes() if kind == "filesystem" else _git(root, "show", f"{commit}:{path}")
                actual_blob = None if kind != "git" else _git(root, "rev-parse", f"{commit}:{path}").decode().strip()
                check["status"] = "match" if (_sha(actual) == expected and len(actual) == size
                    and (kind != "git" or actual_blob == blob) and (raw is None or bytes(raw) == actual)) else "mismatch"
            except (OSError, MigrationError):
                check["status"] = "unavailable"
        checks.append(check)
    return checks


def _nodes(value: Any, pointer: str = "", parent: str | None = None, ordinal: int = 0, key: str | None = None):
    kind = ("object" if isinstance(value, dict) else "array" if isinstance(value, list)
            else "null" if value is None else "boolean" if isinstance(value, bool)
            else "string" if isinstance(value, str) else "number")
    yield pointer, parent, ordinal, key, kind, _json(value)
    items = value.items() if isinstance(value, dict) else enumerate(value) if isinstance(value, list) else []
    for order, (member, child) in enumerate(items):
        yield from _nodes(child, _pointer(pointer, member), pointer, order, member if isinstance(value, dict) else None)


def _reconstruct(conn: sqlite3.Connection, input_id: str) -> Any:
    rows = {row[0]: row for row in conn.execute(
        "SELECT pointer,parent_pointer,ordinal,member_key,node_type,value_json FROM json_nodes WHERE input_id=?", (input_id,))}
    children: dict[str, list] = {}
    for row in rows.values():
        if row[1] is not None:
            children.setdefault(row[1], []).append(row)
    def visit(pointer):
        row = rows[pointer]
        ordered = sorted(children.get(pointer, []), key=lambda child: child[2])
        if row[4] == "object":
            return {child[3]: visit(child[0]) for child in ordered}
        if row[4] == "array":
            return [visit(child[0]) for child in ordered]
        return json.loads(row[5])
    return visit("")


def _scoped_nodes(relative, doc, registry):
    """Keep registry claims/states scoped to this book without dropping provenance."""
    books = [row for row in registry["textbooks"] if row.get("textbook_id") == TEXTBOOK_ID]
    lessons = [(i, row) for i, row in enumerate(registry["lessons"]) if row.get("textbook_id") == TEXTBOOK_ID]
    if relative == REGISTRY_PATH:
        book_order = registry["textbooks"].index(books[0])
        yield from _nodes(books[0], f"/textbooks/{book_order}")
        for order, lesson in lessons:
            yield from _nodes(lesson, f"/lessons/{order}")
    else:
        yield from _nodes(doc)


def _captured_links(inputs, documents, capture):
    """Index explicit citations/claims only; capture resolves but never parses targets."""
    references = []
    claims = []
    for relative, doc in list(documents.items()):
        input_id = inputs[relative]["input_id"]
        for pointer, _, _, _, kind, serialized in _scoped_nodes(relative, doc, documents[REGISTRY_PATH]):
            value = json.loads(serialized)
            if kind == "string" and re.match(r"^(textbooks|lessons|course|\.agent)/", value):
                ref = value.split("#", 1)[0]
                if PurePosixPath(ref).suffix.lower() not in {".json", ".pdf", ".mp3", ".wav", ".png", ".tsv", ".md", ".txt", ".csv"}:
                    continue
                target_input = capture(ref)
                references.append((input_id, pointer, target_input["input_id"]))
            if kind == "object":
                pairs = []
                for path_key in ("file", "local_file", "path"):
                    if isinstance(value.get(path_key), str) and value[path_key].startswith(("textbooks/", "lessons/")):
                        pairs.append((value[path_key], value.get("sha256"), value.get("bytes")))
                        break
                if isinstance(value.get("canonical_source"), str):
                    pairs.append((value["canonical_source"], value.get("canonical_source_sha256"), None))
                for ref, sha, size in pairs:
                    item = capture(ref)
                    valid_sha = sha is None or (isinstance(sha, str) and re.fullmatch(r"[0-9a-f]{64}", sha) is not None)
                    valid_size = size is None or (type(size) is int and size >= 0)
                    status = ("invalid_claim" if not valid_sha or not valid_size else "missing" if item["storage_kind"] == "missing"
                              else "unclaimed" if sha is None and size is None else "match" if
                              (sha is None or sha == item["sha256"]) and (size is None or size == item["size_bytes"]) else "mismatch")
                    claims.append((_id("claim", input_id, pointer), input_id, pointer, item["input_id"], _json(sha), _json(size), status))

    return references, claims


def _normalized_records(inputs, documents, references, claims):
    """Canonical projections of captured inputs only; no filesystem or approval work."""
    registry = documents[REGISTRY_PATH]
    lessons = [(i, row) for i, row in enumerate(registry["lessons"]) if row.get("textbook_id") == TEXTBOOK_ID]
    source_paths = {row["lesson_key"]: f"lessons/{TEXTBOOK_ID}/{row['lesson_id']}/00-source/canonical-source.json"
                    for _, row in lessons}
    # Keep dependency order so the same records can be inserted with FKs enabled.
    rows = {table: [] for table in (
        "lessons", "legacy_sources", "sections", "vocabulary", "texts", "expressions",
        "exercises", "exercise_items", "audio_tracks", "section_audio", "source_pages",
        "qr_evidence", "page_references", "recorded_states", "input_references",
        "input_claims", "quality_findings",
    )}

    def finding(code, detail, lesson_key=None, input_id=None):
        rows["quality_findings"].append((
            _id("finding", code, lesson_key, input_id, detail), lesson_key, input_id, code, "unresolved", _json(detail)))

    def state(input_id, pointer, value, kind, lesson_key=None):
        rows["recorded_states"].append((
            _id("state", input_id, pointer), input_id, pointer, lesson_key, kind, _json(value)))

    for order, row in lessons:
        key = row["lesson_key"]
        rows["lessons"].append((
            key, row["lesson_id"], row["lesson_number"], order, row.get("course_id"), _json(row), "not_performed_by_migration"))
        relative = source_paths[key]
        input_id = inputs[relative]["input_id"]
        source = documents[relative]
        rows["legacy_sources"].append((key, input_id, _json(source)))
        # Range/list interpretation is intentionally NOT guessed. Explicit
        # visual-page objects are the only imported row-level page mappings.
        for pointer, _, _, member, kind, serialized in _nodes(source):
            if member and (member.endswith("pages") or member in {"page_map", "textbook_page"}):
                rows["page_references"].append((
                    _id("page-ref", input_id, pointer), key, input_id, pointer, member, serialized, "legacy_sequence_not_expanded"))
        for i, page in enumerate(source.get("visual_page_inventory", [])):
            pointer = f"/visual_page_inventory/{i}"
            rows["source_pages"].append((_id("page", input_id, pointer), key,
                input_id, pointer, _json(page.get("pdf_page")), _json(page.get("printed_page")), _json(page)))
        if "qr_evidence" in source:
            qr = source["qr_evidence"]
            rows["qr_evidence"].append((
                _id("qr", input_id), key, input_id, "/qr_evidence", qr.get("qr_url"), qr.get("landing_page"), _json(qr)))
        audio_by_label = {}
        for i, audio in enumerate(source.get("audio_map", [])):
            pointer = f"/audio_map/{i}"
            audio_id = _id("audio", input_id, pointer)
            label = audio.get("label", audio.get("track_label"))
            audio_by_label.setdefault(label, []).append(audio_id)
            rows["audio_tracks"].append((audio_id, key, input_id, pointer, i,
                "canonical", label, audio.get("file", audio.get("local_file", audio.get("path"))),
                audio.get("play_url", audio.get("source_url")), _json(audio.get("sha256")), _json(audio)))
        for i, section in enumerate(source.get("sections", [])):
            sp = f"/sections/{i}"
            sid = _id("section", input_id, sp)
            rows["sections"].append((sid, key, input_id, sp, i,
                         _json(section.get("id")), _json(section)))
            for field in ("audio", "audio_tracks"):
                audio_values = section.get(field, [])
                if not isinstance(audio_values, list):
                    audio_values = [audio_values]
                for j, label in enumerate(audio_values):
                    if label is None:
                        continue
                    pointer = _pointer(sp, field) + (f"/{j}" if isinstance(section.get(field), list) else "")
                    matches = audio_by_label.get(label, []) if isinstance(label, str) else []
                    rows["section_audio"].append((sid, input_id, pointer, _json(label),
                                 matches[0] if len(matches) == 1 else None))
                    if len(matches) != 1:
                        finding("unresolved_section_audio", {"pointer": pointer, "label": label, "matches": len(matches)}, key, input_id)
            for category in ("entries", "proper_nouns", "idioms"):
                if section.get("id") != "vocabulary":
                    continue
                for j, entry in enumerate(section.get(category, [])):
                    pointer = f"{sp}/{category}/{j}"
                    # Positional proper-noun tuples occur in the real legacy
                    # source. Retain them intact rather than inventing keys.
                    fields = entry if isinstance(entry, dict) else {}
                    rows["vocabulary"].append((
                        _id("word", input_id, pointer), sid, input_id, pointer, j, category, _json(fields.get("no")),
                        fields.get("word"), fields.get("pinyin"), fields.get("pos"), fields.get("gloss"), _json(entry)))
            if isinstance(section.get("text"), str):
                rows["texts"].append((_id("text", input_id, sp), sid, input_id,
                             sp + "/text", section.get("title"), section["text"]))
            for pointer, _, _, _, kind, serialized in _nodes(section, sp):
                value = json.loads(serialized)
                if kind == "object" and "expression" in value:
                    rows["expressions"].append((_id("expression", input_id, pointer),
                                 sid, input_id, pointer, value.get("expression"), serialized))
            exercises = []
            for field, value in section.items():
                if field == "exercises" and isinstance(value, dict):
                    exercises.extend((_pointer(sp + "/exercises", name), name, item, "exercises") for name, item in value.items())
                elif field.startswith("exercise_") and field != "exercise_metadata":
                    exercises.append((_pointer(sp, field), field, value, "direct_exercise"))
                elif field == "items" and section.get("id") in {"comprehensive_practice", "listening_dialogue"}:
                    exercises.append((_pointer(sp, field), field, value, section["id"]))
                elif field == "groups" and section.get("id") == "vocabulary_comprehension":
                    for j, group in enumerate(value):
                        exercises.append((f"{sp}/groups/{j}", str(j), group, "vocabulary_comprehension"))
            for j, (pointer, name, value, category) in enumerate(exercises):
                eid = _id("exercise", input_id, pointer)
                if isinstance(value, list):
                    items = [(f"{pointer}/{k}", v) for k, v in enumerate(value)]
                elif isinstance(value, dict) and isinstance(value.get("items", value.get("words")), list):
                    field = "items" if "items" in value else "words"
                    items = [(f"{pointer}/{field}/{k}", v) for k, v in enumerate(value[field])]
                else:
                    items = [(pointer, value)]
                rows["exercises"].append((
                    eid, sid, input_id, pointer, name, j, category, len(items), _json(value)))
                rows["exercise_items"].extend((
                    (eid, k, input_id, ip, _json(item)) for k, (ip, item) in enumerate(items)))

    # Preserve original reviews, statuses and recorded completion separately;
    # do not synthesize an approval from any completion string.
    key_by_path = {value: key for key, value in source_paths.items()}
    for relative, doc in documents.items():
        input_id = inputs[relative]["input_id"]
        for pointer, _, _, member, _, serialized in _scoped_nodes(relative, doc, documents[REGISTRY_PATH]):
            if member in {"review", "completion_record", "completion_confirmation", "status"}:
                kind = "legacy_review" if member == "review" else "recorded_book_completion" if member.startswith("completion") else "legacy_status"
                state(input_id, pointer, json.loads(serialized), kind, key_by_path.get(relative))
    inv_input = inputs[INVENTORY_PATH]["input_id"]
    for i, lesson in enumerate(documents[INVENTORY_PATH].get("lessons", [])):
        key = f"{TEXTBOOK_ID}:lesson-{lesson['lesson_number']:02d}"
        for j, audio in enumerate(lesson.get("audio", [])):
            pointer = f"/lessons/{i}/audio/{j}"
            rows["audio_tracks"].append((_id("audio", inv_input, pointer), key,
                inv_input, pointer, j, "inventory", audio.get("label"), audio.get("file"), audio.get("play_url"),
                _json(audio.get("sha256")), _json(audio)))
    rows["input_references"].extend(references)
    rows["input_claims"].extend(claims)
    for item in inputs.values():
        if item["storage_kind"] == "missing":
            finding("missing_cited_input", {"path": item["path"], "approval_inferred": False}, input_id=item["input_id"])
        elif item["storage_kind"] == "git":
            finding("original_checkout_file_missing_git_snapshot_retained", {"path": item["path"],
                "commit": item["git_commit"], "blob": item["git_blob_oid"], "approval_path_restored": False}, input_id=item["input_id"])
    for claim in claims:
        if claim[-1] != "match":
            finding("input_claim_" + claim[-1], {"pointer": claim[2], "target_input_id": claim[3],
                "expected_sha256": json.loads(claim[4]), "expected_size": json.loads(claim[5])}, input_id=claim[1])
    # Canonical and inventory are separate source claims, never merged.
    for key in source_paths:
        counts = dict(Counter(row[5] for row in rows["audio_tracks"] if row[1] == key))
        if counts.get("canonical", 0) != counts.get("inventory", 0):
            finding("legacy_audio_count_disagreement", counts, key)

    return rows


def build_database(project_root: Path | str, output: Path | str, *, git_fallback_ref: str | None = None) -> dict:
    """Build/validate an exclusively new staging DB and adjacent *.manifest.json.

    All 12 registry lessons and canonical JSONs are required; missing originals
    abort unless an explicit git fallback supplies the actual original bytes.
    Missing supplemental references become unresolved findings, not approval.
    Existing outputs are NEVER replaced. Returns the persisted manifest dict.
    """
    root = Path(project_root).resolve()
    target = _safe_output(root, Path(output))
    manifest_path = target.with_suffix(".manifest.json")
    if target.exists() or manifest_path.exists():
        raise FileExistsError(f"Staging output already exists: {target} or {manifest_path}")
    commit = _git(root, "rev-parse", "--verify", f"{git_fallback_ref}^{{commit}}").decode().strip() if git_fallback_ref else None
    inputs: dict[str, dict] = {}
    documents: dict[str, dict] = {}

    def capture(relative: str, *, required: bool = False, document: bool = False) -> dict:
        if relative in inputs:
            item = inputs[relative]
        else:
            path = _path(root, relative)
            raw = None
            item = {"input_id": _id("input", relative), "path": relative, "storage_kind": "missing",
                    "sha256": None, "size_bytes": None, "git_commit": None, "git_blob_oid": None, "raw_bytes": None}
            if path.is_file():
                raw = path.read_bytes()
                item["storage_kind"] = "filesystem"
            elif commit:
                proc = subprocess.run(["git", "-C", str(root), "cat-file", "-e", f"{commit}:{relative}"], capture_output=True)
                if proc.returncode == 0:
                    raw = _git(root, "show", f"{commit}:{relative}")
                    item.update(storage_kind="git", git_commit=commit,
                                git_blob_oid=_git(root, "rev-parse", f"{commit}:{relative}").decode().strip())
            if raw is not None:
                item.update(sha256=_sha(raw), size_bytes=len(raw), raw_bytes=raw if document else None)
            inputs[relative] = item
        if required and item["storage_kind"] == "missing":
            raise MigrationError(f"Required original input is missing: {relative}; supply --git-fallback-ref explicitly if recoverable")
        if document and item["storage_kind"] != "missing" and relative not in documents:
            raw = item["raw_bytes"]
            if raw is None:
                raw = (_path(root, relative).read_bytes() if item["storage_kind"] == "filesystem"
                       else _git(root, "show", f"{item['git_commit']}:{relative}"))
                if _sha(raw) != item["sha256"]:
                    raise MigrationError(f"Input changed during capture: {relative}")
                item["raw_bytes"] = raw
            documents[relative] = _load_json(raw)
        return item

    for relative in (REGISTRY_PATH, TEXTBOOK_PATH, INVENTORY_PATH):
        capture(relative, required=True, document=True)
    registry = documents[REGISTRY_PATH]
    books = [row for row in registry["textbooks"] if row.get("textbook_id") == TEXTBOOK_ID]
    lessons = [(i, row) for i, row in enumerate(registry["lessons"]) if row.get("textbook_id") == TEXTBOOK_ID]
    expected_keys = {f"{TEXTBOOK_ID}:lesson-{n:02d}" for n in range(1, 13)}
    if (len(books) != 1 or books[0].get("lesson_count") != 12 or len(lessons) != 12
            or {row.get("lesson_key") for _, row in lessons} != expected_keys):
        raise MigrationError("Registry must identify exactly the 12 original textbook-scoped lessons")
    if any(doc.get("textbook_id") != TEXTBOOK_ID for doc in (documents[TEXTBOOK_PATH], documents[INVENTORY_PATH])):
        raise MigrationError("Textbook identity mismatch")
    source_paths = {}
    for _, row in lessons:
        lesson_id = row["lesson_id"]
        if row["lesson_key"] != f"{TEXTBOOK_ID}:{lesson_id}" or lesson_id != f"lesson-{row['lesson_number']:02d}":
            raise MigrationError("Malformed registry lesson identity")
        relative = f"lessons/{TEXTBOOK_ID}/{lesson_id}/00-source/canonical-source.json"
        capture(relative, required=True, document=True)
        source = documents[relative]
        if (source.get("textbook_id") != TEXTBOOK_ID or source.get("lesson_id") != lesson_id
                or source.get("lesson_number") != row["lesson_number"]
                or source.get("lesson_key", row["lesson_key"]) != row["lesson_key"]):
            raise MigrationError(f"Original source identity mismatch: {relative}")
        source_paths[row["lesson_key"]] = relative
        for name in ("source-manifest.json", "audio-manifest.json"):
            capture(relative.rsplit("/", 1)[0] + "/" + name, document=True)

    references, claims = _captured_links(inputs, documents, capture)

    target.parent.mkdir(parents=True, exist_ok=True)
    created = []
    conn = None
    try:
        for path in (target, manifest_path):
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            os.close(fd)
            created.append(path)
        conn = sqlite3.connect(target)
        conn.executescript(SCHEMA)
        conn.execute("BEGIN IMMEDIATE")
        for item in sorted(inputs.values(), key=lambda item: item["path"]):
            conn.execute("INSERT INTO source_inputs VALUES (?,?,?,?,?,?,?,?)", tuple(item.values()))
        for relative, doc in documents.items():
            input_id = inputs[relative]["input_id"]
            conn.execute("INSERT INTO documents VALUES (?,?)", (input_id, _json(doc)))
            conn.executemany("INSERT INTO json_nodes VALUES (?,?,?,?,?,?,?)", ((input_id, *node) for node in _nodes(doc)))
        for key, value in {"schema_version": SCHEMA_VERSION, "textbook_id": TEXTBOOK_ID,
                           "migration_only": True, "reapproval_performed": False,
                           "compatibility": "frozen_legacy_read_only", "git_fallback_commit": commit}.items():
            conn.execute("INSERT INTO metadata VALUES (?,?)", (key, _json(value)))

        for table, records in _normalized_records(inputs, documents, references, claims).items():
            if records:
                placeholders = ",".join("?" for _ in records[0])
                conn.executemany(f'INSERT INTO "{table}" VALUES ({placeholders})', records)

        checks = validate_database(conn, root)
        if not checks["passed"]:
            raise MigrationError("Migration validation failed: " + _json(checks))
        tables = [row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
        manifest = {"schema_version": SCHEMA_VERSION, "textbook_id": TEXTBOOK_ID, "migration_only": True,
            "reapproval_performed": False, "production_published": False,
            "compatibility": "frozen_legacy_read_only", "git_fallback_commit": commit,
            "counts": {table: conn.execute(f'SELECT count(*) FROM "{table}"').fetchone()[0]
                       for table in tables if table != "migration_manifest"},
            "source_inputs": [{k: v for k, v in item.items() if k != "raw_bytes"}
                              for item in sorted(inputs.values(), key=lambda item: item["path"])],
            "lessons": [{"lesson_key": row["lesson_key"], "input_sha256": inputs[source_paths[row["lesson_key"]]]["sha256"],
                         "declared_content_inventory": documents[source_paths[row["lesson_key"]]].get("content_inventory"),
                         "review_verbatim": documents[source_paths[row["lesson_key"]]].get("review")}
                        for _, row in lessons],
            "validation": checks,
            "caveats": ["Migration validates preservation, not source accuracy, approval, listening, playback or release.",
                        "Legacy declared inventory counts are retained verbatim; migration collection counts use explicit JSON paths, not invented equivalent exercise totals.",
                        "Page arrays may be ranges or lists; no intermediate page mapping is inferred.",
                        "Missing cited completion evidence is unresolved metadata; recorded completion and original reviews are unchanged.",
                        "Git snapshots preserve bytes/provenance but do not restore missing hash-bound approval paths."]}
        conn.execute("INSERT INTO migration_manifest VALUES (1,?)", (_json(manifest),))
        conn.commit()
        conn.close()
        conn = None
        with manifest_path.open("w", encoding="utf-8") as stream:
            json.dump(manifest, stream, ensure_ascii=False, indent=2, allow_nan=False)
            stream.write("\n")
        # Exercise persisted artifacts, not just the construction connection.
        with sqlite3.connect(target.as_uri() + "?mode=ro", uri=True) as readback:
            persisted = json.loads(readback.execute("SELECT manifest_json FROM migration_manifest WHERE id=1").fetchone()[0])
            if persisted != json.loads(manifest_path.read_text(encoding="utf-8")):
                raise MigrationError("Manifest readback mismatch")
            if not validate_database(readback, root)["passed"]:
                raise MigrationError("Persisted database validation failed")
        return manifest
    except BaseException:
        if conn is not None:
            conn.close()
        for path in reversed(created):
            path.unlink(missing_ok=True)
        raise


def validate_normalized_records(conn: sqlite3.Connection) -> list[str]:
    """Reconcile captured projections with no live I/O, writes or recursive rebuild.

    Re-derive expected rows from source_inputs.raw_bytes with the migration's
    canonical normalization, NOT surviving normalized rows or document_json.
    Full-row multisets cover keys, counts, ordering, relations and every SQL
    projection (including texts, which have no item_json). Current checkout
    drift is deliberately a separate validate_database/verify_source_inputs check.
    """
    errors = []
    columns = ("input_id", "path", "storage_kind", "sha256", "size_bytes",
               "git_commit", "git_blob_oid", "raw_bytes")
    try:
        inputs = {row[1]: dict(zip(columns, row)) for row in conn.execute(
            "SELECT input_id,path,storage_kind,sha256,size_bytes,git_commit,git_blob_oid,raw_bytes "
            "FROM source_inputs ORDER BY path")}
        documents = {}
        for relative, item in inputs.items():
            if item["input_id"] != _id("input", relative):
                errors.append(f"captured input identity: {relative}")
            if item["raw_bytes"] is not None:
                raw = bytes(item["raw_bytes"])
                if _sha(raw) != item["sha256"] or len(raw) != item["size_bytes"]:
                    errors.append(f"captured input hash/size: {relative}")
                documents[relative] = _load_json(raw)
        required = [REGISTRY_PATH, TEXTBOOK_PATH, INVENTORY_PATH]
        for number in range(1, 13):
            base = f"lessons/{TEXTBOOK_ID}/lesson-{number:02d}/00-source/"
            required.append(base + "canonical-source.json")
            for name in ("source-manifest.json", "audio-manifest.json"):
                relative = base + name
                if inputs[relative]["storage_kind"] != "missing":
                    required.append(relative)
        for relative in required:
            if relative not in documents:
                raise MigrationError(f"Missing captured document bytes: {relative}")
        references, claims = _captured_links(inputs, documents, inputs.__getitem__)
        expected = _normalized_records(inputs, documents, references, claims)
        expected["documents"] = [(inputs[path]["input_id"], _json(doc)) for path, doc in documents.items()]
        expected["json_nodes"] = [(inputs[path]["input_id"], *node)
                                  for path, doc in documents.items() for node in _nodes(doc)]
    except (KeyError, IndexError, TypeError, ValueError, sqlite3.Error) as exc:
        return errors + [f"captured normalization failed: {exc}"]

    for table, records in expected.items():
        try:
            original = Counter(records)
            stored = Counter(tuple(row) for row in conn.execute(f'SELECT * FROM "{table}"'))
            if original != stored:
                errors.append(f"normalized row reconciliation: {table}: "
                              f"missing_or_changed={sum((original - stored).values())}, "
                              f"unexpected_or_changed={sum((stored - original).values())}")
        except sqlite3.Error as exc:
            errors.append(f"normalized row reconciliation: {table}: {exc}")
    return errors


def validate_database(conn: sqlite3.Connection, project_root: Path | str) -> dict:
    """Reconcile captured normalized rows, exact inputs and every JSON array.

    Known missing cited metadata is reported separately and never called approval.
    Live checkout/Git drift remains explicit even when captured projections match.
    """
    errors = validate_normalized_records(conn)
    collections = []
    for input_id, serialized, raw, expected in conn.execute("""SELECT d.input_id,d.document_json,s.raw_bytes,s.sha256
            FROM documents d JOIN source_inputs s USING(input_id) ORDER BY d.input_id"""):
        try:
            doc = _load_json(bytes(raw))
            if _sha(bytes(raw)) != expected or _json(doc) != serialized or _json(_reconstruct(conn, input_id)) != serialized:
                errors.append(f"document roundtrip/hash: {input_id}")
            expected_nodes = list(_nodes(doc))
            actual_nodes = list(conn.execute("SELECT pointer,parent_pointer,ordinal,member_key,node_type,value_json FROM json_nodes WHERE input_id=?", (input_id,)))
            if sorted(expected_nodes) != sorted(actual_nodes):
                errors.append(f"node reconciliation: {input_id}")
            for pointer, _, _, _, kind, value in expected_nodes:
                if kind == "array":
                    count = conn.execute("SELECT count(*) FROM json_nodes WHERE input_id=? AND parent_pointer=?", (input_id, pointer)).fetchone()[0]
                    original_count = len(json.loads(value))
                    collections.append({"input_id": input_id, "pointer": pointer, "original_count": original_count, "stored_count": count})
                    if count != original_count:
                        errors.append(f"array count: {input_id}{pointer}")
        except (ValueError, TypeError, KeyError) as exc:
            errors.append(f"document {input_id}: {exc}")
    for table, column in (("sections", "item_json"), ("vocabulary", "item_json"), ("expressions", "item_json"),
                          ("exercises", "item_json"), ("exercise_items", "item_json"), ("audio_tracks", "item_json"),
                          ("source_pages", "item_json"), ("qr_evidence", "item_json"), ("page_references", "sequence_json"),
                          ("recorded_states", "value_json")):
        mismatches = conn.execute(f'''SELECT count(*) FROM {table} t LEFT JOIN json_nodes n
            ON n.input_id=t.input_id AND n.pointer=t.pointer WHERE n.pointer IS NULL OR t.{column}!=n.value_json''').fetchone()[0]
        if mismatches:
            errors.append(f"normalized source mismatch: {table}: {mismatches}")
    for key, input_id in conn.execute("SELECT lesson_key,input_id FROM legacy_sources ORDER BY lesson_key"):
        try:
            source = read_migrated_source(conn, key)
            section_count = conn.execute("SELECT count(*) FROM sections WHERE lesson_key=?", (key,)).fetchone()[0]
            vocab_count = conn.execute("SELECT count(*) FROM vocabulary v JOIN sections s USING(section_id) WHERE s.lesson_key=?", (key,)).fetchone()[0]
            expected_vocab = sum(len(s.get(field, [])) for s in source.get("sections", []) if s.get("id") == "vocabulary"
                                 for field in ("entries", "proper_nouns", "idioms"))
            audio_count = conn.execute("SELECT count(*) FROM audio_tracks WHERE lesson_key=? AND origin='canonical'", (key,)).fetchone()[0]
            if (section_count, vocab_count, audio_count) != (len(source.get("sections", [])), expected_vocab, len(source.get("audio_map", []))):
                errors.append(f"normalized lesson counts: {key}")
        except (ValueError, KeyError) as exc:
            errors.append(str(exc))
    if conn.execute("SELECT count(*) FROM lessons").fetchone()[0] != 12 or conn.execute("SELECT count(*) FROM legacy_sources").fetchone()[0] != 12:
        errors.append("expected exactly 12 lessons and canonical sources")
    if conn.execute("""SELECT count(*) FROM exercises e WHERE item_count!=(
                        SELECT count(*) FROM exercise_items i WHERE i.exercise_id=e.exercise_id)""").fetchone()[0]:
        errors.append("exercise item counts")
    integrity = [row[0] for row in conn.execute("PRAGMA integrity_check")]
    foreign_keys = [list(row) for row in conn.execute("PRAGMA foreign_key_check")]
    inputs = verify_source_inputs(conn, project_root)
    if any(row["status"] not in {"match", "unresolved_missing"} for row in inputs):
        errors.append("original input reconciliation failed")
    if integrity != ["ok"] or foreign_keys:
        errors.append("SQLite integrity/foreign-key failure")
    return {"passed": not errors, "errors": errors, "integrity_check": integrity,
            "foreign_key_check": foreign_keys, "semantic_roundtrip": not errors,
            "input_checks": inputs, "collection_counts": collections,
            "source_qa": "not_performed_by_migration", "approval_inferred": False}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--project-root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--output", required=True, type=Path, help="NEW .sqlite under .agent/runs/ only; never canonical")
    parser.add_argument("--git-fallback-ref", help="Explicit read-only fallback for absent originals; pinned commit/blob in manifest")
    args = parser.parse_args(argv)
    try:
        manifest = build_database(args.project_root, args.output, git_fallback_ref=args.git_fallback_ref)
    except (OSError, ValueError, sqlite3.Error) as exc:
        parser.exit(1, f"Migration refused/failed: {exc}\n")
    print(_json({"output": str(args.output), "counts": manifest["counts"],
                 "validation_passed": manifest["validation"]["passed"], "reapproval_performed": False}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
