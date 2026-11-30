#!/usr/bin/env python3
"""Read-only capability preflight. Missing dependencies never authorize substitutes."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from assessment_audio_gate import assessment_registers, registered_exam, check_current_assessment_audio
from workflow_integrity import resolve_relative_path

ROOT = Path(__file__).resolve().parents[1]
CAPABILITIES = {
    'online': ['course/boya-example-bank.json', 'course/boya-online-content-contract.json', 'course/ppt-style-registry.json', 'scripts/build_scoped_online_pptx.py', 'scripts/online_ppt_release.py', 'scripts/render_reference_online_pptx.py', 'scripts/verify_pptx_audio_policy.py'],
    'assessment-audio': ['scripts/assessment_audio_gate.py'],
    'native': ['course/open-slide-workspace.json', 'scripts/production_gate.py', 'scripts/plan_native_classroom_release.py', 'scripts/classroom_release.py'],
}

SLUG = r'[a-z0-9]+(?:-[a-z0-9]+)*'
LESSON_KEY = re.compile(SLUG + r':lesson-[0-9]+(?:-[0-9]+)*')
INACTIVE_COMPONENTS = {'.git', '.agent', 'archive', '90-archive', 'legacy', 'share',
                       '20-approved', '30-qa', '40-release'}


def _registry_path(root, value):
    """Validate the original token before Path can silently collapse ./ or //."""
    if (not isinstance(value, str) or not value or value != value.strip()
            or '\\' in value or ':' in value
            or any(ord(char) < 32 or ord(char) == 127 for char in value)
            or any(part in ('', '.', '..') for part in value.split('/'))):
        raise ValueError('path must be a canonical project-relative POSIX string')
    parts = value.split('/')
    if any(part.casefold() in INACTIVE_COMPONENTS
           or part.casefold().startswith(('archive-', 'legacy-')) for part in parts):
        raise ValueError('archive, legacy, protected and internal paths are not capability sources')
    return resolve_relative_path(root, value)[0]


def _read_object(root, name):
    path = _registry_path(root, name)
    if not path.is_file():
        raise ValueError(name + ' must be a regular JSON file')
    value = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(value, dict):
        raise ValueError(name + ' root must be an object')
    return value


def _lesson_design_path(value):
    parts = value.split('/')
    return (len(parts) >= 5 and parts[0] == 'lessons'
            and re.fullmatch(SLUG, parts[1])
            and re.fullmatch(r'lesson-[0-9]+(?:-[0-9]+)*', parts[2])
            and parts[3] == '10-design')


def _validate_deck_identity(deck):
    identifier = deck.get('id')
    if (not isinstance(identifier, str)
            or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,99}', identifier)):
        raise ValueError('deck id must be a safe non-empty artifact identifier')
    for field in ('title', 'class_scope'):
        if field in deck and (not isinstance(deck[field], str) or not deck[field].strip()):
            raise ValueError(field + ' must be a non-empty string when present')
    # Historical/Jady registrations lack some lesson scope. Validate supplied
    # identities without inventing scope or turning registration into approval.
    if 'offering_id' in deck and (not isinstance(deck['offering_id'], str)
                                    or not re.fullmatch(SLUG, deck['offering_id'])):
        raise ValueError('offering_id must be a valid identifier when present')
    if 'lesson_key' in deck and (not isinstance(deck['lesson_key'], str)
                                   or not LESSON_KEY.fullmatch(deck['lesson_key'])):
        raise ValueError('lesson_key must identify textbook:lesson when present')
    if 'lesson_keys' in deck:
        keys = deck['lesson_keys']
        if (not isinstance(keys, list) or not keys
                or any(not isinstance(key, str) or not LESSON_KEY.fullmatch(key) for key in keys)):
            raise ValueError('lesson_keys must be a non-empty list of lesson identities')
        if len(keys) != len(set(keys)):
            raise ValueError('lesson_keys must contain unique identities')
        if 'lesson_key' in deck and deck['lesson_key'] != keys[0]:
            raise ValueError('lesson_key must agree with the first lesson_keys identity')
    return identifier


def _validate_native_registry(root):
    registry = _read_object(root, 'course/open-slide-workspace.json')
    config = _read_object(root, 'project.config.json')
    workspace_value = registry.get('workspace')
    if not isinstance(workspace_value, str):
        raise ValueError('workspace must be a canonical project-relative string')
    workspace = _registry_path(root, workspace_value)
    configured = _registry_path(root, config.get('open_slide_workspace'))
    if workspace_value != config['open_slide_workspace'] or workspace != configured:
        raise ValueError('workspace registry/config agreement')
    # This checkout's documented native route is the shared lesson-local
    # open-slide-draft workspace, not an arbitrary existing project directory.
    if not _lesson_design_path(workspace_value) or workspace_value.split('/')[4] != 'open-slide-draft':
        raise ValueError('workspace must use the documented lesson 10-design/open-slide-draft route')
    if not workspace.is_dir():
        raise ValueError('shared OpenSlide workspace must be an existing directory: ' + workspace_value)
    seen = set()
    for group in ('native_decks', 'html_decks'):
        decks = registry.get(group, [])
        if not isinstance(decks, list):
            raise ValueError(group + ' must be a list')
        for index, deck in enumerate(decks):
            if not isinstance(deck, dict):
                raise ValueError(f'{group}[{index}] must be an object')
            identifier = _validate_deck_identity(deck)
            key = identifier.casefold()
            if key in seen:
                raise ValueError('unique deck ID required across native/html registrations: ' + identifier)
            seen.add(key)
            source_value = deck.get('source')
            if not isinstance(source_value, str):
                raise ValueError('deck source must be a canonical project-relative string')
            source = _registry_path(root, source_value)
            if group == 'native_decks':
                directory = f'{workspace_value}/slides/{identifier}'
                if source_value not in (directory, directory + '/index.tsx'):
                    raise ValueError('native source must be workspace slides/<id> or its index.tsx: ' + source_value)
                deck_root = _registry_path(root, directory)
                entry = _registry_path(root, directory + '/index.tsx')
                if not deck_root.is_dir() or not entry.is_file():
                    raise ValueError('native source requires a real deck directory and index.tsx file: ' + source_value)
            else:
                # Historical HTML remains a separate lesson-design route,
                # including openslide-image-first directories outside workspace.
                if (not _lesson_design_path(source_value) or source.suffix.lower() not in ('.html', '.htm')
                        or not source.is_file()):
                    raise ValueError('historical HTML source must be a lesson 10-design HTML file: ' + source_value)


def check(root, capability, exam_id=None, offering_id=None):
    missing = []
    for name in CAPABILITIES[capability]:
        try:
            path, _ = resolve_relative_path(root, name)
            if not path.is_file():
                missing.append(name)
        except (OSError, ValueError, RuntimeError) as error:
            missing.append(f'{name}: {error}')
    if capability == 'assessment-audio':
        try:
            assessment_registers(root)
            if exam_id is not None or offering_id is not None:
                _, exam = registered_exam(root, exam_id, offering_id)
                gate = check_current_assessment_audio(root, exam_id, str(Path(exam.get('current_version_directory', exam['directory'])) / 'audio-review-preflight'), offering_id)
                missing.extend(gate['blockers'])
        except (OSError, TypeError, KeyError, ValueError) as error:
            missing.append(str(error))
    if capability == 'native' and not missing:
        try:
            _validate_native_registry(root)
        except (OSError, ValueError, TypeError, UnicodeError, RuntimeError) as error:
            missing.append('workspace registry validation: ' + str(error))
    runtime_errors = []
    modules = {'online': ['build_scoped_online_pptx', 'render_reference_online_pptx', 'online_ppt_release'],
               'assessment-audio': ['assessment_audio_gate'], 'native': ['production_gate', 'plan_native_classroom_release', 'classroom_release']}[capability]
    if not missing:
        code = "import sys,importlib;sys.path.insert(0,sys.argv[1]);[importlib.import_module(m) for m in sys.argv[2:]]"
        try:
            result = subprocess.run([sys.executable, '-B', '-c', code, str(root / 'scripts'), *modules],
                                    cwd=root, capture_output=True, text=True, timeout=30)
            if result.returncode:
                detail = result.stderr.strip() or result.stdout.strip() or f'import subprocess exited with status {result.returncode}'
                runtime_errors.append(detail.splitlines()[-1])
        except (OSError, subprocess.TimeoutExpired) as error:
            runtime_errors.append(str(error))
    missing.extend('runtime: ' + error for error in runtime_errors)
    next_action = 'Run scoped production and artifact QA gates'
    if missing:
        next_action = ('Resolve this exam’s recorded blocker before technical audio review'
                       if capability == 'assessment-audio' and exam_id else 'Restore and verify the listed prerequisites')
    return {'capability': capability, 'status': 'blocked' if missing else 'inputs-and-runtime-present',
            'missing': missing, 'write_performed': False, 'production_authorized': False,
            'next_action': next_action}

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capability', choices=[*CAPABILITIES, 'all'], default='all')
    parser.add_argument('--exam-id', help='Run the read-only gate for this exact exam')
    parser.add_argument('--offering-id', help='Required with --exam-id')
    args = parser.parse_args()
    if (bool(args.exam_id) != bool(args.offering_id) or
            args.exam_id and args.capability not in ('all', 'assessment-audio')):
        parser.error('--exam-id and --offering-id belong together on the assessment-audio capability')
    results = [check(ROOT, name, args.exam_id, args.offering_id) for name in (CAPABILITIES if args.capability == 'all' else [args.capability])]
    print(json.dumps(results, ensure_ascii=False, indent=2))
    raise SystemExit(int(any(x['status'] == 'blocked' for x in results)))
