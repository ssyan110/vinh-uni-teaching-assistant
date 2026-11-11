"""Read-only ChatGPT evidence prerequisite for classroom activity design."""
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse
import hashlib
import json
import re
from workflow_integrity import resolve_relative_path
from lesson_context import LessonContextError, resolve_lesson_context


# New evidence only. Earlier captured packets retain their historical scope.
_COVERAGE_GATE_FROM = datetime.fromisoformat('2026-11-05T11:21:16+07:00')


def _check_coverage(root, design, record, review_text):
    """Require traceable coverage; authors still judge pedagogy and completeness."""
    coverage = record.get('coverage_check')
    if not isinstance(coverage, dict):
        raise ValueError('coverage_check is required for new research: map each lesson and explicit user request to student-facing review copy')
    normalize = lambda value: re.sub(r'\s+', '', value)
    copy = coverage.get('student_copy')
    if not isinstance(copy, dict):
        raise ValueError('coverage_check.student_copy must bind the student-facing copy by path and sha256')
    copy_path, _ = resolve_relative_path(root, copy['path'], required_root=design)
    if not copy_path.is_file() or hashlib.sha256(copy_path.read_bytes()).hexdigest() != copy['sha256']:
        raise ValueError('coverage_check student copy missing or hash changed')
    review = normalize(copy_path.read_text(encoding='utf-8'))
    if not review or review not in normalize(review_text):
        raise ValueError('coverage_check student copy must be included in the full reviewed packet')

    def check_item(item, name):
        if not isinstance(item, dict):
            raise ValueError(f'{name} coverage must be an object')
        for key in ('requirement', 'student_action', 'review_excerpt'):
            if not isinstance(item.get(key), str) or not item[key].strip():
                raise ValueError(f'{name} coverage needs {key}')
        if normalize(item['review_excerpt']) not in review:
            raise ValueError(f'{name} review_excerpt does not match reviewed student copy')

    lessons = coverage.get('lessons')
    if not isinstance(lessons, dict) or set(lessons) != set(record['lesson_keys']):
        raise ValueError('coverage_check.lessons must map every and only covered lesson key')
    for lesson, items in lessons.items():
        if not isinstance(items, list) or not items:
            raise ValueError(f'{lesson} needs at least one concrete objective and student action')
        for item in items:
            check_item(item, lesson)
    requests = coverage.get('user_requests')
    if not isinstance(requests, list):
        raise ValueError('coverage_check.user_requests must be a list')
    if not requests and coverage.get('no_explicit_activity_requests') is not True:
        raise ValueError('record explicit user requests, or declare no_explicit_activity_requests')
    for item in requests:
        check_item(item, 'user request')


def check_classroom_research(root, record_path, lesson_key, offering_id, artifact_id, class_scope, *, include_record=False):
    blockers = []
    try:
        root = Path(root).resolve()
        if not record_path:
            raise ValueError('ChatGPT research record is required before classroom activity review or production')
        if not isinstance(lesson_key, str) or len(lesson_key.split(':')) != 2 or any('/' in x or x in ('', '.', '..') for x in lesson_key.split(':')):
            raise ValueError('explicit safe textbook:lesson key is required')
        if not all(isinstance(x, str) and x.strip() for x in (offering_id, artifact_id, class_scope)):
            raise ValueError('offering, artifact and class scope are required')
        if Path(record_path).is_absolute():
            raise ValueError('absolute paths are not allowed for research records')
        context = resolve_lesson_context(root, lesson_key, offering_id)
        book = context.lesson_root.parent
        path, _ = resolve_relative_path(root, str(record_path), required_root=book)
        relative = path.relative_to(book)
        if len(relative.parts) < 3 or relative.parts[1] != '10-design':
            raise ValueError('research record must be inside a covered lesson 10-design')
        design = book / relative.parts[0] / '10-design'
        record_bytes = path.read_bytes()
        record = json.loads(record_bytes)
        keys = record.get('lesson_keys')
        if not isinstance(keys, list) or not keys or len(keys) != len(set(keys)):
            raise ValueError('research requires a unique list of covered lesson keys')
        if context.textbook_id + ':' + relative.parts[0] not in keys:
            raise ValueError('research owner lesson is not in covered scope')
        for key in keys:
            if resolve_lesson_context(root, key, offering_id).textbook_id != context.textbook_id:
                raise ValueError('all research lessons must belong to the requested textbook')
        if record.get('provider') != 'ChatGPT' or record.get('status') != 'captured':
            raise ValueError('record must identify actual ChatGPT research with status captured')
        if lesson_key not in record.get('lesson_keys', []) or any(record.get(k) != v for k, v in (
            ('offering_id', offering_id), ('artifact_id', artifact_id), ('class_scope', class_scope))):
            raise ValueError('ChatGPT research scope does not match the requested class/lessons/artifact')
        url = urlparse(record.get('conversation_url', ''))
        if url.scheme != 'https' or url.hostname != 'chatgpt.com' or not re.fullmatch(r'/c/[A-Za-z0-9-]+', url.path) or url.username or url.password or url.query or url.fragment:
            raise ValueError('actual ChatGPT conversation URL is required')
        captured = datetime.fromisoformat(record['captured_at'])
        adapted = datetime.fromisoformat(record['adapted_at'])
        if captured.tzinfo is None or adapted.tzinfo is None or captured > adapted:
            raise ValueError('timezone-aware research capture must precede activity adaptation')
        evidence_paths = set()
        reviewed_student_copy = None
        for field in ('prompt', 'response', 'sources', 'adaptation', 'review'):
            item = record[field]
            evidence, _ = resolve_relative_path(root, item['path'], required_root=design)
            if evidence in evidence_paths:
                raise ValueError('prompt, response, source check, adaptation and review must be distinct files')
            evidence_paths.add(evidence)
            if not evidence.is_file() or not evidence.read_text(encoding='utf-8').strip():
                raise ValueError(f'{field} evidence is missing or empty')
            if hashlib.sha256(evidence.read_bytes()).hexdigest() != item['sha256']:
                raise ValueError(f'{field} evidence hash changed')
            if field == 'review':
                reviewed_student_copy = evidence.read_text(encoding='utf-8')
        if record.get('sources_verified') is not True:
            raise ValueError('research source verification has not been recorded')
        if captured >= _COVERAGE_GATE_FROM:
            _check_coverage(root, design, record, reviewed_student_copy)
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, OSError, LessonContextError) as error:
        blockers.append(f'classroom ChatGPT research: {error}')
    return {'status': 'blocked' if blockers else 'ready', 'blockers': blockers,
            'record_sha256': hashlib.sha256(record_bytes).hexdigest() if not blockers else None,
            **({'record': record} if include_record and not blockers else {}),
            'write_performed': False, 'evidence_authenticity': 'requires actual observed ChatGPT session; hashes establish integrity only'}
