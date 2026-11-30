#!/usr/bin/env python3
"""Fail-closed, read-only offering -> textbook SQLite routing; no semester copies."""
from __future__ import annotations
import argparse
from contextlib import closing
import json
import re
import sqlite3
from pathlib import Path

class RouteError(ValueError):
    pass

def safe_path(root: Path, value: str) -> Path:
    root = root.resolve()
    raw = Path(value)
    if not value or raw.is_absolute() or '..' in raw.parts or '.' in value.split('/'):
        raise RouteError(f'unsafe relative path: {value!r}')
    cursor = root
    for part in raw.parts:
        cursor /= part
        if cursor.is_symlink():
            raise RouteError(f'symlink route: {value!r}')
    if not cursor.resolve().is_relative_to(root):
        raise RouteError('route escapes project')
    return cursor

def identifier(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', value):
        raise RouteError(f'invalid identifier: {value!r}')
    return value

def resolve_database(root: Path, offering_id: str, textbook_id: str) -> Path | None:
    identifier(offering_id); identifier(textbook_id)
    offering = json.loads(safe_path(root, f'course/offerings/{offering_id}/offering.json').read_text())
    if offering.get('offering_id') != offering_id:
        raise RouteError('offering identity mismatch')
    matches = [b for b in offering.get('textbooks', []) if b.get('textbook_id') == textbook_id]
    if len(matches) != 1:
        raise RouteError('book must resolve exactly once in offering')
    book = matches[0]
    expected = f'textbooks/{textbook_id}/source/derived/teaching-materials-database.sqlite'
    route = book.get('source_database')
    if route is None:
        if book.get('database_state') != 'planned_unbuilt':
            raise RouteError('missing explicit database route/state')
        if safe_path(root, expected).exists():
            raise RouteError('planned_unbuilt conflicts with existing database')
        return None
    if route != expected:
        raise RouteError('cross-book/noncanonical database route')
    path = safe_path(root, route)
    if not path.is_file():
        raise RouteError(f'registered database missing: {route}')
    verify_identity(path, textbook_id)
    return path

def verify_identity(path: Path, textbook_id: str) -> None:
    with closing(sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)) as conn:
        conn.execute('PRAGMA query_only=ON')
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        checked = False
        for table in ('library_textbooks', 'course_index', 'lesson_index', 'lessons'):
            if table not in tables:
                continue
            columns = {r[1] for r in conn.execute(f'PRAGMA table_info("{table}")')}
            if 'textbook_id' in columns:
                values = {r[0] for r in conn.execute(f'SELECT DISTINCT textbook_id FROM "{table}"')}
                if values:
                    checked = True
                    if values != {textbook_id}:
                        raise RouteError(f'database identity mismatch: {table}')
            if 'lesson_key' in columns:
                values = [r[0] for r in conn.execute(f'SELECT lesson_key FROM "{table}"')]
                if values:
                    checked = True
                    if any(not isinstance(k, str) or not re.fullmatch(re.escape(textbook_id) + r':lesson-[0-9]+', k) for k in values):
                        raise RouteError(f'database lesson isolation failed: {table}')
        if not checked:
            raise RouteError('database has no verifiable textbook identity')
        if conn.execute('PRAGMA integrity_check').fetchall() != [('ok',)]:
            raise RouteError('database integrity failed')
        if conn.execute('PRAGMA foreign_key_check').fetchall():
            raise RouteError('foreign key check failed')

def audit(root: Path) -> dict:
    rows, errors = [], []
    for p in sorted((root/'course/offerings').glob('*/offering.json')):
        value = json.loads(p.read_text())
        offering_id = value['offering_id']
        for book in value.get('textbooks', []):
            textbook_id = book['textbook_id']
            try:
                path = resolve_database(root, offering_id, textbook_id)
                rows.append({'offering_id': offering_id, 'textbook_id': textbook_id,
                             'database': str(path.relative_to(root.resolve())) if path else None,
                             'state': 'verified' if path else 'planned_unbuilt'})
            except (OSError, ValueError, sqlite3.Error) as error:
                errors.append({'offering_id': offering_id, 'textbook_id': textbook_id, 'error': str(error)})
    return {'status': 'pass' if not errors else 'blocked', 'routes': rows, 'errors': errors}

def read_canonical_source(root: Path, lesson_key: str) -> dict:
    """Read migrated book from SQL; old JSONs are immutable compatibility evidence."""
    parts = lesson_key.split(':')
    if len(parts) != 2:
        raise RouteError('invalid lesson key')
    textbook_id, lesson_id = parts
    identifier(textbook_id)
    if not re.fullmatch(r'lesson-[0-9]+', lesson_id):
        raise RouteError('invalid lesson id')
    manifest = safe_path(root, f'textbooks/{textbook_id}/textbook.json')
    snapshot = safe_path(root, f'lessons/{textbook_id}/{lesson_id}/00-source/canonical-source.json')
    metadata = json.loads(manifest.read_text()) if manifest.is_file() else {}
    if metadata.get('source_storage') != 'sqlite_migrated_legacy':
        return json.loads(snapshot.read_text())
    expected = f'textbooks/{textbook_id}/source/derived/teaching-materials-database.sqlite'
    if metadata.get('source_database') != expected:
        raise RouteError('migrated textbook lacks canonical SQL route')
    path = safe_path(root, expected)
    if not path.is_file():
        raise RouteError('migrated source database missing; JSON fallback forbidden')
    verify_identity(path, textbook_id)
    from migrate_boya_quasi_intermediate_i_sqlite import read_migrated_source, validate_normalized_records
    with closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)) as conn:
        conn.execute('PRAGMA query_only=ON')
        errors = validate_normalized_records(conn)
        if errors:
            raise RouteError('migrated normalized source integrity failed: ' + '; '.join(errors[:3]))
        result = read_migrated_source(conn, lesson_key)
    if snapshot.is_file() and json.loads(snapshot.read_text()) != result:
        raise RouteError('legacy compatibility source diverged from SQL; explicit migration required')
    return result


def enforce_source_database(root: Path, lesson_key: str, offering_id: str) -> None:
    """Production prerequisite independent of whether an approval binds a JSON file."""
    textbook_id = lesson_key.split(':', 1)[0]
    identifier(textbook_id); identifier(offering_id)
    metadata_path = safe_path(root, f'textbooks/{textbook_id}/textbook.json')
    metadata = json.loads(metadata_path.read_text()) if metadata_path.is_file() else {}
    offering_path = safe_path(root, f'course/offerings/{offering_id}/offering.json')
    offering = json.loads(offering_path.read_text()) if offering_path.is_file() else {}
    matching = [b for b in offering.get('textbooks', []) if b.get('textbook_id') == textbook_id]
    opted_in = metadata.get('source_storage') == 'sqlite_migrated_legacy'
    if not opted_in and not any('source_database' in b or 'database_state' in b for b in matching):
        return  # Unmigrated legacy/fixture gates retain their existing behavior.
    path = resolve_database(root, offering_id, textbook_id)
    if path is None:
        raise RouteError('planned/unbuilt textbook cannot enter production')
    from textbook_sqlite import verify_database
    with closing(sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)) as conn:
        verify_database(conn, textbook_id)
        if not conn.execute('SELECT 1 FROM library_lessons WHERE lesson_key=?', (lesson_key,)).fetchone():
            raise RouteError('production lesson is missing from SQL identity registry')
    if opted_in:
        read_canonical_source(root, lesson_key)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--offering-id'); parser.add_argument('--textbook-id')
    args = parser.parse_args()
    root = args.root.resolve()
    if args.offering_id or args.textbook_id:
        if not args.offering_id or not args.textbook_id:
            parser.error('both offering and textbook identifiers required')
        path = resolve_database(root, args.offering_id, args.textbook_id)
        print(json.dumps({'database': str(path) if path else None, 'state': 'available' if path else 'planned_unbuilt'}))
        return 0
    result = audit(root)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result['status'] == 'pass' else 1

if __name__ == '__main__':
    raise SystemExit(main())
