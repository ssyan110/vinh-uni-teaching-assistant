#!/usr/bin/env python3
"""Additive, standard-library SQLite evidence extension; never grants approval.

Canonical DB: textbooks/<textbook_id>/source/derived/teaching-materials-database.sqlite.
Legacy tables, statuses, user_version and semantic content are not rewritten.

Public mutators own their transaction (pass a connection with no open transaction):
    migrate(conn, "book", ["book:lesson-01"])
    register_package(conn, root, "book", "book:lesson-01", "v01",
                     {"review": "lessons/book/lesson-01/review.md"})
Roles accept one project-relative path or a nonempty list of paths. Exact replays
are idempotent; changed bytes, paths, roles or status require a NEW version.
Artifacts record immutable observed SHA-256/byte counts, NOT live authority,
semantic verification, retained file copies or approval. Files can later change;
verify_database(..., root=root, check_files=True) reports that separately.

CLI writes are dry-run by default (execute and verify against an in-memory clone).
--apply backs up an existing DB using SQLite's backup API BEFORE any DB write.
Initialize of an absent DB has nothing to back up. backup and restore-check never
replace a canonical DB. Restore-check restores to memory, not over live data.

Manifest example (no caller-supplied hashes are accepted):
{"textbook_id":"book","lesson_key":"book:lesson-01","version":"v01",
 "status":"pending_review","artifacts":{"source_snapshot":"source/page.txt",
 "review":["lessons/book/lesson-01/student.md","lessons/book/lesson-01/teacher.md"]}}

Examples (from project root):
  python3 scripts/textbook_sqlite.py migrate --textbook-id book --lesson-key book:lesson-01
  python3 scripts/textbook_sqlite.py register --textbook-id book --manifest run/package.json
  python3 scripts/textbook_sqlite.py verify --textbook-id book --check-files
Add --apply to initialize/migrate/register/backup to write. Backups and manifests
must also use project-relative paths without symlinks. This is an evidence layer,
not a replacement for the project's scoped content-approval gate.
"""
from __future__ import annotations

import argparse
from collections.abc import Mapping
from contextlib import closing, contextmanager
from datetime import datetime, timezone
from functools import lru_cache
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import sqlite3
import stat
import sys
import time
import uuid

DB_NAME = "teaching-materials-database.sqlite"
SLUG = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*\Z")
ROLE = re.compile(r"[a-z][a-z0-9]*(?:[-_][a-z0-9]+)*\Z")
VERSION = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}\Z")
STATUSES = ("pending_review", "not_approved")
TABLES = (
    "library_schema_migrations", "library_textbooks", "library_lessons",
    "library_source_artifacts", "library_review_packages", "library_package_artifacts",
)


class EvidenceError(ValueError):
    """Invalid identity, drift, unsafe path or conflicting immutable evidence."""


def _slug(value, label):
    if not isinstance(value, str) or len(value) > 96 or not SLUG.fullmatch(value):
        raise EvidenceError(f"invalid {label}: {value!r}")
    return value


def _lesson(textbook_id, lesson_key):
    _slug(textbook_id, "textbook_id")
    if not isinstance(lesson_key, str) or lesson_key.count(":") != 1:
        raise EvidenceError("lesson_key must be textbook_id:lesson_id")
    book, lesson_id = lesson_key.split(":")
    if book != textbook_id:
        raise EvidenceError("lesson_key belongs to another textbook")
    return _slug(lesson_id, "lesson_id")


def _relative(value):
    if isinstance(value, Path):
        value = value.as_posix()
    if (not isinstance(value, str) or not value or "\\" in value or ":" in value
            or any(ord(c) < 32 or ord(c) == 127 for c in value)):
        raise EvidenceError(f"invalid portable relative path: {value!r}")
    path = PurePosixPath(value)
    if path.is_absolute() or any(p in ("", ".", "..") for p in value.split("/")):
        raise EvidenceError(f"path must be project-relative without traversal: {value!r}")
    return value


def _root(root):
    root = Path(root).expanduser().absolute()
    if ".." in root.parts:
        raise EvidenceError("root must not contain traversal")
    for part in reversed((root, *root.parents)):
        if part.is_symlink():
            raise EvidenceError(f"symlink not allowed: {part}")
    if not root.is_dir():
        raise EvidenceError(f"project root is not a directory: {root}")
    return root


def safe_path(root, relative, *, must_exist=False):
    """Validate a portable project path; reject symlinks even inside the root."""
    root = _root(root)
    relative = _relative(relative)
    path = root
    parts = relative.split("/")
    for index, part in enumerate(parts):
        path = path / part
        try:
            mode = path.lstat().st_mode
        except FileNotFoundError:
            if must_exist:
                raise EvidenceError(f"missing path: {relative}") from None
            continue
        if stat.S_ISLNK(mode):
            raise EvidenceError(f"symlink not allowed: {relative}")
        if index < len(parts) - 1 and not stat.S_ISDIR(mode):
            raise EvidenceError(f"non-directory path component: {relative}")
    return path


def canonical_path(root, textbook_id):
    _slug(textbook_id, "textbook_id")
    relative = f"textbooks/{textbook_id}/source/derived/{DB_NAME}"
    path = safe_path(root, relative)
    for suffix in ("-journal", "-wal", "-shm"):
        safe_path(root, relative + suffix)
    return path


@contextmanager
def _regular_file(root, relative):
    """Open each component with O_NOFOLLOW, including against symlink swaps."""
    root = _root(root)
    relative = _relative(relative)
    safe_path(root, relative, must_exist=True)
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        parts = relative.split("/")
        for part in parts[:-1]:
            next_fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = next_fd
        file_fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
        before = os.fstat(file_fd)
        if not stat.S_ISREG(before.st_mode):
            os.close(file_fd)
            raise EvidenceError(f"not a regular file: {relative}")
        with os.fdopen(file_fd, "rb") as stream:
            yield stream
            after = os.fstat(stream.fileno())
            current = os.stat(parts[-1], dir_fd=fd, follow_symlinks=False)
            signature = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns)
            if signature(before) != signature(after) or signature(after) != signature(current):
                raise EvidenceError(f"file changed during read: {relative}")
    finally:
        os.close(fd)


def hash_artifact(root, path):
    """Hash existing regular bytes only; do not parse or reinterpret content."""
    relative = _relative(path)
    digest, size = hashlib.sha256(), 0
    with _regular_file(root, relative) as stream:
        expected_size = os.fstat(stream.fileno()).st_size
        while True:
            chunk = stream.read(min(1024 * 1024, expected_size - size + 1))
            if not chunk:
                break
            digest.update(chunk)
            size += len(chunk)
            if size > expected_size:
                raise EvidenceError(f"file grew during read: {relative}")
        if size != expected_size:
            raise EvidenceError(f"file size changed during read: {relative}")
    return {"path": relative, "sha256": digest.hexdigest(), "bytes": size}


def open_database(root, textbook_id, *, readonly=True, create=False):
    """Caller closes connection. Missing readonly/rw DBs NEVER auto-create."""
    if readonly and create:
        raise EvidenceError("readonly and create are incompatible")
    path = canonical_path(root, textbook_id)
    if path.exists() and not path.is_file():
        raise EvidenceError("database must be a regular file")
    if not path.exists() and not create:
        raise EvidenceError(f"missing canonical database: {path}")
    if create:
        path.parent.mkdir(parents=True, exist_ok=True)
        canonical_path(root, textbook_id)  # recheck new parents
    mode = "ro" if readonly else ("rwc" if create else "rw")
    conn = sqlite3.connect(path.as_uri() + f"?mode={mode}", uri=True, timeout=30)
    try:
        conn.execute("PRAGMA foreign_keys=ON")
        if readonly:
            conn.execute("PRAGMA query_only=ON")
        return conn
    except BaseException:
        conn.close()
        raise


# Every schema object is prefixed. No legacy schema assumptions or IF NOT EXISTS
# masking reserved-name collisions. Do not edit published migration SQL: append.
_CORE_SQL = (
    """CREATE TABLE library_schema_migrations (
        version INTEGER PRIMARY KEY CHECK(version > 0),
        checksum TEXT NOT NULL CHECK(length(checksum)=64 AND checksum NOT GLOB '*[^0-9a-f]*'),
        description TEXT NOT NULL, applied_at TEXT NOT NULL)""",
    """CREATE TABLE library_textbooks (
        singleton INTEGER PRIMARY KEY CHECK(singleton=1),
        textbook_id TEXT NOT NULL UNIQUE CHECK(length(textbook_id) BETWEEN 1 AND 96
          AND textbook_id NOT GLOB '*[^a-z0-9-]*' AND substr(textbook_id,1,1) GLOB '[a-z]'),
        database_path TEXT NOT NULL UNIQUE CHECK(database_path=
          'textbooks/' || textbook_id || '/source/derived/teaching-materials-database.sqlite'))""",
    """CREATE TABLE library_lessons (
        lesson_key TEXT PRIMARY KEY NOT NULL,
        textbook_id TEXT NOT NULL REFERENCES library_textbooks(textbook_id),
        lesson_id TEXT NOT NULL CHECK(length(lesson_id) BETWEEN 1 AND 96
          AND lesson_id NOT GLOB '*[^a-z0-9-]*' AND substr(lesson_id,1,1) GLOB '[a-z]'),
        CHECK(lesson_key=textbook_id || ':' || lesson_id),
        UNIQUE(textbook_id,lesson_id), UNIQUE(lesson_key,textbook_id))""",
    """CREATE TABLE library_source_artifacts (
        artifact_id INTEGER PRIMARY KEY,
        textbook_id TEXT NOT NULL REFERENCES library_textbooks(textbook_id),
        path TEXT NOT NULL CHECK(length(path)>0 AND substr(path,1,1)!='/'
          AND instr(path,char(92))=0 AND instr(path,':')=0 AND instr(path,'//')=0
          AND instr('/' || path || '/','/../')=0 AND instr('/' || path || '/','/./')=0
          AND substr(path,-1)!='/' AND instr(path,char(0))=0),
        sha256 TEXT NOT NULL CHECK(length(sha256)=64 AND sha256 NOT GLOB '*[^0-9a-f]*'),
        bytes INTEGER NOT NULL CHECK(typeof(bytes)='integer' AND bytes>=0),
        authority TEXT NOT NULL CHECK(authority='source_snapshot'),
        observed_at TEXT NOT NULL,
        UNIQUE(textbook_id,path,sha256), UNIQUE(artifact_id,textbook_id))""",
    """CREATE TABLE library_review_packages (
        package_id INTEGER PRIMARY KEY,
        textbook_id TEXT NOT NULL REFERENCES library_textbooks(textbook_id),
        lesson_key TEXT NOT NULL,
        version TEXT NOT NULL CHECK(length(version) BETWEEN 1 AND 80),
        status TEXT NOT NULL CHECK(status IN ('pending_review','not_approved')),
        manifest_sha256 TEXT NOT NULL CHECK(length(manifest_sha256)=64
          AND manifest_sha256 NOT GLOB '*[^0-9a-f]*'),
        artifact_count INTEGER NOT NULL CHECK(typeof(artifact_count)='integer' AND artifact_count>0),
        created_at TEXT NOT NULL,
        FOREIGN KEY(lesson_key,textbook_id) REFERENCES library_lessons(lesson_key,textbook_id),
        UNIQUE(textbook_id,lesson_key,version), UNIQUE(package_id,textbook_id))""",
    """CREATE TABLE library_package_artifacts (
        package_id INTEGER NOT NULL,
        textbook_id TEXT NOT NULL,
        role TEXT NOT NULL CHECK(length(role) BETWEEN 1 AND 96
          AND role NOT GLOB '*[^a-z0-9_-]*' AND substr(role,1,1) GLOB '[a-z]'),
        artifact_id INTEGER NOT NULL,
        PRIMARY KEY(package_id,role,artifact_id),
        FOREIGN KEY(package_id,textbook_id) REFERENCES library_review_packages(package_id,textbook_id),
        FOREIGN KEY(artifact_id,textbook_id) REFERENCES library_source_artifacts(artifact_id,textbook_id))""",
    "CREATE INDEX library_artifact_path_idx ON library_source_artifacts(textbook_id,path)",
    "CREATE INDEX library_binding_artifact_idx ON library_package_artifacts(artifact_id,textbook_id)",
    "CREATE INDEX library_package_lesson_idx ON library_review_packages(lesson_key,textbook_id)",
)
_IMMUTABLE_SQL = tuple(
    f"CREATE TRIGGER {table}_no_{action.lower()} BEFORE {action} ON {table} "
    "BEGIN SELECT RAISE(ABORT,'immutable library evidence'); END"
    for table in TABLES for action in ("UPDATE", "DELETE")
)
# A BEFORE INSERT guard also blocks SQLite's REPLACE conflict algorithm, whose
# implicit deletes otherwise skip delete triggers when recursive_triggers=OFF.
_CONFLICT_KEYS = (
    ("library_schema_migrations", "version=NEW.version"),
    ("library_textbooks", "singleton=NEW.singleton OR textbook_id=NEW.textbook_id OR database_path=NEW.database_path"),
    ("library_lessons", "lesson_key=NEW.lesson_key OR (textbook_id=NEW.textbook_id AND lesson_id=NEW.lesson_id)"),
    ("library_source_artifacts", "artifact_id=NEW.artifact_id OR (textbook_id=NEW.textbook_id AND path=NEW.path AND sha256=NEW.sha256)"),
    ("library_review_packages", "package_id=NEW.package_id OR (textbook_id=NEW.textbook_id AND lesson_key=NEW.lesson_key AND version=NEW.version)"),
    ("library_package_artifacts", "package_id=NEW.package_id AND role=NEW.role AND artifact_id=NEW.artifact_id"),
)
_INSERT_GUARDS = tuple(
    f"CREATE TRIGGER {table}_no_reinsert BEFORE INSERT ON {table} "
    f"WHEN EXISTS(SELECT 1 FROM {table} WHERE {keys}) "
    "BEGIN SELECT RAISE(ABORT,'immutable library evidence identity'); END"
    for table, keys in _CONFLICT_KEYS
) + (
    """CREATE TRIGGER library_binding_sealed BEFORE INSERT ON library_package_artifacts
        WHEN (SELECT count(*) FROM library_package_artifacts WHERE package_id=NEW.package_id)
          >= (SELECT artifact_count FROM library_review_packages WHERE package_id=NEW.package_id)
        BEGIN SELECT RAISE(ABORT,'immutable sealed package'); END""",
)
MIGRATIONS = ((1, "common immutable evidence layer", _CORE_SQL + _IMMUTABLE_SQL + _INSERT_GUARDS),)


def _checksum(statements):
    return hashlib.sha256("\n;\n".join(statements).encode("utf-8")).hexdigest()


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def _objects(conn):
    return dict(conn.execute("SELECT name,sql FROM main.sqlite_master "
                             "WHERE substr(name,1,8)='library_' AND sql IS NOT NULL"))


@lru_cache(maxsize=None)
def _expected_schema(through_version):
    with closing(sqlite3.connect(":memory:")) as conn:
        for version, _description, statements in MIGRATIONS:
            if version <= through_version:
                for statement in statements:
                    conn.execute(statement)
        return _objects(conn)


def _migration_state(conn, *, allow_absent=False):
    objects = _objects(conn)
    if not objects:
        if allow_absent:
            return 0
        raise EvidenceError("common evidence schema is not initialized")
    if "library_schema_migrations" not in objects:
        raise EvidenceError("reserved library_ objects exist without migration ledger")
    rows = conn.execute("SELECT version,checksum,description FROM library_schema_migrations "
                        "ORDER BY version").fetchall()
    if not rows:
        raise EvidenceError("empty common migration ledger")
    expected = [(v, _checksum(sql), description) for v, description, sql in MIGRATIONS]
    if [tuple(row) for row in rows] != expected[:len(rows)] or len(rows) > len(expected):
        raise EvidenceError("unknown, noncontiguous or checksum-mismatched migration history")
    version = rows[-1][0]
    if objects != _expected_schema(version):
        raise EvidenceError("common schema drift (tables, indexes or immutable triggers)")
    return version


def _physical_checks(conn):
    integrity = [row[0] for row in conn.execute("PRAGMA integrity_check")]
    if integrity != ["ok"]:
        raise EvidenceError(f"SQLite integrity_check failed: {integrity[:10]}")
    foreign_keys = conn.execute("PRAGMA foreign_key_check").fetchmany(11)
    if foreign_keys:
        raise EvidenceError(f"SQLite foreign_key_check failed: {foreign_keys[:10]}")


def _book_isolation(conn, textbook_id):
    _slug(textbook_id, "textbook_id")
    main = next(row[2] for row in conn.execute("PRAGMA database_list") if row[1] == "main")
    if main:
        suffix = Path("textbooks") / textbook_id / "source" / "derived" / DB_NAME
        if Path(main).parts[-len(suffix.parts):] != suffix.parts:
            raise EvidenceError("file-backed connection is not the canonical textbook database")
        for part in (Path(main), *Path(main).parents):
            if part.is_symlink():
                raise EvidenceError("database path contains a symlink")
        if any(Path(main + suffix).is_symlink() for suffix in ("-journal", "-wal", "-shm")):
            raise EvidenceError("database sidecar path contains a symlink")
    tables = {row[0] for row in conn.execute("SELECT name FROM main.sqlite_master WHERE type='table'")}
    # Read identity only. Old schemas intentionally remain heterogeneous.
    for table in ("course_index", "lesson_index", "lessons", "library_textbooks", "library_lessons"):
        if table not in tables:
            continue
        columns = {row[1] for row in conn.execute(f'PRAGMA table_info("{table}")')}
        if "textbook_id" in columns:
            if conn.execute(f'SELECT 1 FROM "{table}" WHERE textbook_id IS NOT NULL '
                            'AND textbook_id != ? LIMIT 1', (textbook_id,)).fetchone():
                raise EvidenceError(f"another textbook is present in {table}")
        if "lesson_key" in columns:
            for (key,) in conn.execute(f'SELECT DISTINCT lesson_key FROM "{table}" '
                                      'WHERE lesson_key IS NOT NULL'):
                _lesson(textbook_id, key)


def _connection_root_check(conn, root, textbook_id):
    expected = canonical_path(root, textbook_id)
    main = next(row[2] for row in conn.execute("PRAGMA database_list") if row[1] == "main")
    if main and Path(main) != expected:
        raise EvidenceError("connection belongs to a different project root")


@contextmanager
def _transaction(conn):
    if conn.in_transaction:
        raise EvidenceError("API owns its transaction; commit/rollback the caller transaction first")
    conn.execute("PRAGMA foreign_keys=ON")
    if conn.execute("PRAGMA foreign_keys").fetchone()[0] != 1:
        raise EvidenceError("SQLite foreign keys are required")
    conn.execute("BEGIN IMMEDIATE")
    try:
        _physical_checks(conn)
        yield
        _physical_checks(conn)
        conn.commit()
    except BaseException:
        conn.rollback()
        raise


def migrate(conn, textbook_id, lesson_keys=()):
    """Atomically append common schema/identities. Never infer approval/status.

    Existing ledger/DDL must exactly match known migrations. Existing legacy
    textbook identities must match. A second textbook is rejected, including in
    an in-memory DB. All identity additions roll back together on failure.
    """
    _slug(textbook_id, "textbook_id")
    keys = list(lesson_keys)
    lessons = [(key, _lesson(textbook_id, key)) for key in keys]
    with _transaction(conn):
        _book_isolation(conn, textbook_id)
        current = _migration_state(conn, allow_absent=True)
        for version, description, statements in MIGRATIONS:
            if version > current:
                for statement in statements:
                    conn.execute(statement)
                conn.execute("INSERT INTO library_schema_migrations VALUES (?,?,?,?)",
                             (version, _checksum(statements), description, _now()))
        relative = f"textbooks/{textbook_id}/source/derived/{DB_NAME}"
        identity = conn.execute("SELECT textbook_id,database_path FROM library_textbooks").fetchall()
        if identity and [tuple(row) for row in identity] != [(textbook_id, relative)]:
            raise EvidenceError("immutable textbook identity conflict")
        if not identity:
            conn.execute("INSERT INTO library_textbooks VALUES (1,?,?)", (textbook_id, relative))
        for key, lesson_id in lessons:
            row = conn.execute("SELECT textbook_id,lesson_id FROM library_lessons "
                               "WHERE lesson_key=?", (key,)).fetchone()
            if row is None:
                conn.execute("INSERT INTO library_lessons VALUES (?,?,?)", (key, textbook_id, lesson_id))
            elif tuple(row) != (textbook_id, lesson_id):
                raise EvidenceError("immutable lesson identity conflict")
        verify_database(conn, textbook_id)
    return verify_database(conn, textbook_id)


def _json_hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":")).encode("utf-8")).hexdigest()


def _manifest_digest(textbook_id, lesson_key, version, status, bindings):
    return _json_hash({"textbook_id": textbook_id, "lesson_key": lesson_key,
                       "version": version, "status": status, "artifacts": sorted(bindings)})


def _artifact_scope(textbook_id, path):
    parts = path.split("/")
    if parts[0] in ("textbooks", "lessons") and (len(parts) < 3 or parts[1] != textbook_id):
        raise EvidenceError("artifact path belongs to another textbook namespace")
    canonical = f"textbooks/{textbook_id}/source/derived/{DB_NAME}"
    if path in (canonical, canonical + "-wal", canonical + "-shm", canonical + "-journal"):
        raise EvidenceError("live canonical database/sidecars are not stable source artifacts")


def _snapshot_bindings(root, artifacts, textbook_id=None):
    if not isinstance(artifacts, Mapping) or not artifacts:
        raise EvidenceError("artifacts must be a nonempty role-to-path(s) mapping")
    bindings = []
    cached = {}
    for role, values in artifacts.items():
        if not isinstance(role, str) or len(role) > 96 or not ROLE.fullmatch(role):
            raise EvidenceError(f"invalid artifact role: {role!r}")
        paths = values if isinstance(values, (list, tuple)) else [values]
        if not paths:
            raise EvidenceError(f"empty artifact role: {role}")
        seen = set()
        for path in paths:
            path = _relative(path)
            if textbook_id is not None:
                _artifact_scope(textbook_id, path)
            if path in seen:
                raise EvidenceError(f"duplicate path for role {role}: {path}")
            seen.add(path)
            if path not in cached:
                cached[path] = hash_artifact(root, path)
            item = cached[path]
            bindings.append((role, path, item["sha256"], item["bytes"]))
    return sorted(bindings)


def _package_bindings(conn, package_id):
    return [tuple(row) for row in conn.execute("""SELECT b.role,a.path,a.sha256,a.bytes
        FROM library_package_artifacts b JOIN library_source_artifacts a
        ON a.artifact_id=b.artifact_id AND a.textbook_id=b.textbook_id
        WHERE b.package_id=? ORDER BY b.role,a.path,a.sha256,a.bytes""", (package_id,))]


def register_package(conn, root, textbook_id, lesson_key, version, artifacts, status="pending_review"):
    """Register exact observed evidence, returning package_id. No approval API.

    Call migrate first with this lesson key. Same version is write-once; identical
    replay returns its ID. A new version may bind a new snapshot of the same path.
    """
    _lesson(textbook_id, lesson_key)
    if not isinstance(version, str) or not VERSION.fullmatch(version):
        raise EvidenceError("invalid package version")
    if status not in STATUSES:
        raise EvidenceError("only pending_review or not_approved evidence may be registered")
    _connection_root_check(conn, root, textbook_id)
    bindings = _snapshot_bindings(root, artifacts, textbook_id)
    digest = _manifest_digest(textbook_id, lesson_key, version, status, bindings)
    with _transaction(conn):
        verify_database(conn, textbook_id)
        if not conn.execute("SELECT 1 FROM library_lessons WHERE lesson_key=? AND textbook_id=?",
                            (lesson_key, textbook_id)).fetchone():
            raise EvidenceError("lesson identity is not registered; migrate first")
        row = conn.execute("""SELECT package_id,status,manifest_sha256,artifact_count
            FROM library_review_packages WHERE textbook_id=? AND lesson_key=? AND version=?""",
                           (textbook_id, lesson_key, version)).fetchone()
        if row is not None:
            package_id = row[0]
            if (tuple(row[1:]) != (status, digest, len(bindings))
                    or _package_bindings(conn, package_id) != bindings):
                raise EvidenceError("same-version immutable evidence conflict; use a new version")
        else:
            cursor = conn.execute("""INSERT INTO library_review_packages
                (textbook_id,lesson_key,version,status,manifest_sha256,artifact_count,created_at)
                VALUES (?,?,?,?,?,?,?)""", (textbook_id, lesson_key, version, status, digest,
                                            len(bindings), _now()))
            package_id = cursor.lastrowid
            for role, path, sha256, size in bindings:
                artifact = conn.execute("""SELECT artifact_id,bytes FROM library_source_artifacts
                    WHERE textbook_id=? AND path=? AND sha256=?""", (textbook_id, path, sha256)).fetchone()
                if artifact is None:
                    cursor = conn.execute("""INSERT INTO library_source_artifacts
                        (textbook_id,path,sha256,bytes,authority,observed_at)
                        VALUES (?,?,?,?,'source_snapshot',?)""", (textbook_id, path, sha256, size, _now()))
                    artifact_id = cursor.lastrowid
                else:
                    artifact_id = artifact[0]
                    if artifact[1] != size:
                        raise EvidenceError("SHA-256 identity has conflicting byte count")
                conn.execute("INSERT INTO library_package_artifacts VALUES (?,?,?,?)",
                             (package_id, textbook_id, role, artifact_id))
        verify_database(conn, textbook_id)
        if _snapshot_bindings(root, artifacts, textbook_id) != bindings:
            raise EvidenceError("artifact bytes changed during registration")
    # Exact readback, not just a successful INSERT.
    if _package_bindings(conn, package_id) != bindings:
        raise EvidenceError("package readback mismatch")
    return package_id


def verify_database(conn, textbook_id, *, root=None, check_files=False):
    """Read-only logical/physical verification; live-file drift is separate."""
    if check_files and root is None:
        raise EvidenceError("root is required for live-file verification")
    if root is not None:
        _connection_root_check(conn, root, textbook_id)
    _physical_checks(conn)
    _book_isolation(conn, textbook_id)
    version = _migration_state(conn)
    relative = f"textbooks/{textbook_id}/source/derived/{DB_NAME}"
    identity = conn.execute("SELECT textbook_id,database_path FROM library_textbooks").fetchall()
    if [tuple(row) for row in identity] != [(textbook_id, relative)]:
        raise EvidenceError("missing or mismatched textbook identity")
    for key, book, lesson_id in conn.execute("SELECT lesson_key,textbook_id,lesson_id FROM library_lessons"):
        if _lesson(book, key) != lesson_id:
            raise EvidenceError("invalid lesson identity")
    for package in conn.execute("""SELECT package_id,textbook_id,lesson_key,version,status,
        manifest_sha256,artifact_count FROM library_review_packages"""):
        package_id, book, key, package_version, status, digest, count = package
        _lesson(book, key)
        if not VERSION.fullmatch(package_version) or status not in STATUSES:
            raise EvidenceError("invalid package identity or status")
        bindings = _package_bindings(conn, package_id)
        if len(bindings) != count or _manifest_digest(book, key, package_version, status, bindings) != digest:
            raise EvidenceError(f"package {package_id} evidence digest/count mismatch")
        role_paths = set()
        for role, path, _sha256, _size in bindings:
            if not ROLE.fullmatch(role) or (role, path) in role_paths:
                raise EvidenceError("invalid or duplicated role/path binding")
            role_paths.add((role, path))
    files = []
    for path, sha256, size in conn.execute("SELECT path,sha256,bytes FROM library_source_artifacts"):
        _relative(path)
        _artifact_scope(textbook_id, path)
        if check_files:
            try:
                actual = hash_artifact(root, path)
                state = "matched" if (actual["sha256"], actual["bytes"]) == (sha256, size) else "changed"
                files.append({"path": path, "sha256": sha256, "state": state})
            except (OSError, EvidenceError) as exc:
                files.append({"path": path, "sha256": sha256, "state": "unavailable", "error": str(exc)})
    counts = {table: conn.execute(f'SELECT count(*) FROM "{table}"').fetchone()[0] for table in TABLES}
    return {"ok": True, "schema_version": version, "textbook_id": textbook_id,
            "counts": counts, "authority": "source_snapshot", "approval_effect": "none",
            "live_files_checked": check_files, "live_files_match":
            all(item["state"] == "matched" for item in files) if check_files else None,
            "live_files": files}


def _copy_database(source, target, *, timeout=30):
    """Bound SQLite backup retries, including busy/locked source databases."""
    if source.in_transaction or target.in_transaction:
        raise EvidenceError("SQLite backup requires connections without open transactions")
    deadline = time.monotonic() + timeout

    def progress(_status, _remaining, _total):
        if time.monotonic() > deadline:
            raise EvidenceError("SQLite backup timed out")

    source.backup(target, pages=128, progress=progress, sleep=0.05)


def backup_database(conn, root, destination):
    """Exclusive new SQLite backup; check restored bytes in memory before return.

    The caller must not hold a transaction (sqlite3 backup can otherwise wait on
    itself). No existing target or canonical DB can be overwritten.
    """
    if conn.in_transaction:
        raise EvidenceError("backup requires a connection without an open transaction")
    destination = _relative(destination)
    if PurePosixPath(destination).name == DB_NAME:
        raise EvidenceError("a backup cannot use the canonical database filename")
    path = safe_path(root, destination)
    for suffix in ("-journal", "-wal", "-shm"):
        if safe_path(root, destination + suffix).exists():
            raise EvidenceError("backup destination has pre-existing sidecars")
    path.parent.mkdir(parents=True, exist_ok=True)
    safe_path(root, destination)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    os.close(fd)
    try:
        with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True)) as target:
            _copy_database(conn, target)
            _physical_checks(target)
        result = restore_check(root, destination)
        return {"path": destination, "restore_check": result}
    except BaseException:
        path.unlink(missing_ok=True)
        raise


def restore_check(root, backup_path, textbook_id=None):
    """Restore a readonly backup into memory; never create/replace a live DB."""
    path = safe_path(root, backup_path, must_exist=True)
    for suffix in ("-journal", "-wal", "-shm"):
        safe_path(root, str(backup_path) + suffix)
    if not path.is_file():
        raise EvidenceError("backup must be a regular file")
    with closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as source:
        with closing(sqlite3.connect(":memory:")) as restored:
            _copy_database(source, restored)
            _physical_checks(restored)
            if textbook_id is not None:
                _book_isolation(restored, textbook_id)
            if "library_schema_migrations" in _objects(restored):
                identity = restored.execute("SELECT textbook_id FROM library_textbooks").fetchone()
                if not identity:
                    raise EvidenceError("backup has no textbook identity")
                common = verify_database(restored, textbook_id or identity[0])
            else:
                common = None
            table_count = restored.execute("SELECT count(*) FROM sqlite_master WHERE type='table'").fetchone()[0]
            return {"ok": True, "restored_to": "memory", "table_count": table_count, "common": common}


def _no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise EvidenceError(f"duplicate manifest key: {key}")
        result[key] = value
    return result


def load_manifest(root, path, textbook_id):
    with _regular_file(root, path) as stream:
        data = stream.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024:
        raise EvidenceError("manifest exceeds 1 MiB")
    manifest = json.loads(data.decode("utf-8"), object_pairs_hook=_no_duplicate_keys)
    allowed = {"textbook_id", "lesson_key", "version", "status", "artifacts"}
    if not isinstance(manifest, dict) or set(manifest) != allowed:
        raise EvidenceError("manifest must contain exactly textbook_id, lesson_key, version, status, artifacts")
    if manifest["textbook_id"] != textbook_id:
        raise EvidenceError("manifest textbook_id differs from CLI textbook_id")
    _lesson(textbook_id, manifest["lesson_key"])
    return manifest


def _backup_name(textbook_id):
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    return f".agent/backups/textbook-sqlite/{textbook_id}-{stamp}-{uuid.uuid4().hex[:8]}.sqlite"


def _cli_parser():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("initialize", "migrate", "register", "verify", "backup", "restore-check"):
        command = commands.add_parser(name)
        command.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
        command.add_argument("--textbook-id", required=True)
        if name in ("initialize", "migrate", "register", "backup"):
            command.add_argument("--apply", action="store_true", help="write (default: in-memory dry-run)")
        if name in ("initialize", "migrate"):
            command.add_argument("--lesson-key", action="append", default=[])
        if name == "register":
            command.add_argument("--manifest", required=True, help="project-relative JSON manifest")
        if name in ("initialize", "migrate", "register", "backup"):
            command.add_argument("--backup", help="new project-relative backup path; never overwritten")
        if name == "verify":
            command.add_argument("--check-files", action="store_true")
        if name == "restore-check":
            command.add_argument("--backup", required=True)
    return parser


def _run_cli(args):
    root = _root(args.root)
    path = canonical_path(root, args.textbook_id)
    if args.command == "restore-check":
        return restore_check(root, args.backup, args.textbook_id)
    if args.command == "verify":
        with closing(open_database(root, args.textbook_id)) as conn:
            return verify_database(conn, args.textbook_id, root=root, check_files=args.check_files)
    manifest = load_manifest(root, args.manifest, args.textbook_id) if args.command == "register" else None
    exists = path.exists()
    if not exists and args.command != "initialize":
        raise EvidenceError("canonical database is missing; use initialize explicitly")
    with closing(sqlite3.connect(":memory:")) as clone:
        if exists:
            with closing(open_database(root, args.textbook_id)) as source:
                _book_isolation(source, args.textbook_id)
                _copy_database(source, clone)
        _physical_checks(clone)
        if args.command == "backup":
            if not args.apply:
                return {"ok": True, "dry_run": True, "backup": None,
                        "restore_simulation": "in-memory SQLite backup and integrity/FK checks passed"}
            with closing(open_database(root, args.textbook_id)) as source:
                backup = backup_database(source, root, args.backup or _backup_name(args.textbook_id))
            return {"ok": True, "dry_run": False, "backup": backup}

        def operation(conn):
            if manifest is None:
                return {"verification": migrate(conn, args.textbook_id, args.lesson_key)}
            package_id = register_package(conn, root, **manifest)
            return {"package_id": package_id, "verification": verify_database(conn, args.textbook_id)}

        # Always preflight/verify the complete operation on a clone, including apply.
        result = operation(clone)
        if not args.apply:
            return {"ok": True, "dry_run": True, "database": str(path.relative_to(root)),
                    "backup": None, **result}
        backup = None
        if exists:
            with closing(open_database(root, args.textbook_id)) as source:
                backup = backup_database(source, root, args.backup or _backup_name(args.textbook_id))
        with closing(open_database(root, args.textbook_id, readonly=False, create=not exists)) as conn:
            result = operation(conn)
        # Verify via a fresh readonly connection after committed write.
        with closing(open_database(root, args.textbook_id)) as conn:
            result["verification"] = verify_database(conn, args.textbook_id)
            if manifest is not None:
                bindings = _snapshot_bindings(root, manifest["artifacts"], args.textbook_id)
                if _package_bindings(conn, result["package_id"]) != bindings:
                    raise EvidenceError("fresh-connection package readback differs from live bytes")
        return {"ok": True, "dry_run": False, "database": str(path.relative_to(root)),
                "backup": backup, **result}


def main(argv=None):
    parser = _cli_parser()
    args = parser.parse_args(argv)
    try:
        result = _run_cli(args)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True, indent=2))
        return 0 if result.get("live_files_match") is not False else 1
    except (EvidenceError, OSError, sqlite3.Error, UnicodeError, TypeError, json.JSONDecodeError) as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
