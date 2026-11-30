"""Read-only review plan for a registered, directly editable OpenSlide package."""
import hashlib
import json
import math
import re
from pathlib import Path

from lesson_context import resolve_lesson_context
from production_gate import check_classroom_native_draft
from workflow_integrity import material_files, portable_release_path_key, resolve_relative_path, sha256


# Immutable pre-change packages retain their original candidate identities.
# Any change to their bound files already invalidates the package or its manifest.
PRE_PROJECTION_MANIFESTS = {
    '311c2a384c807c6f43fc8102f8044b8c6bf79f60b2ecb63657434430319aa1f4',
    'd797f5208bc53184373e0ece435b335dbd9ab66f70cd0c6c02c3e7f8b0322ec4',
}


def check_projection_page(expected, comparison):
    page_id = expected['id']
    role = expected.get('role')
    if not isinstance(role, str) or not role.strip():
        raise ValueError('Missing projection page role: ' + page_id)
    text = expected['expected_text']
    labels = [text] if isinstance(text, str) else text
    if role != 'comic':
        if role != 'route' and any(re.search(r'^(?:活动\s*[一二三四五六七八九十0-9-]+\s*[｜|·：:]?\s*)?看[图圖][說说]故事[一二0-9]*$', label) for label in labels):
            raise ValueError('Check story page role against the activity map: ' + page_id)
        return
    m = comparison.get('story_projection', {})
    fields = ('canvas_width', 'canvas_height', 'body_top', 'body_bottom', 'image_left', 'image_top',
              'image_width', 'image_height', 'natural_width', 'natural_height')
    if m.get('page_id') != page_id or any(type(m.get(k)) not in (int, float) or not math.isfinite(m[k]) for k in fields):
        raise ValueError('Missing measured story projection: ' + page_id)
    w, h, top, bottom, x, y, iw, ih, nw, nh = (m[k] for k in fields)
    if not (w > 0 and h > 0 and 0 <= top < bottom <= h and iw > 0 and ih > 0 and nw > 0 and nh > 0):
        raise ValueError('Invalid story projection dimensions: ' + page_id)
    # Normalize to the existing canvas and footer safety rule. Allow render rounding.
    tol = w / 1920 * 2
    available_height = bottom - top - h * 64 / 1080
    if m.get('body_text') != []:
        raise ValueError('Story projection has extra body text: ' + page_id)
    target_ratio = 16 / 9
    if abs(iw / ih - target_ratio) > 0.015 or abs(nw / nh - target_ratio) > 0.015:
        raise ValueError('Story image must be large, centered, uncropped and 16:9: ' + page_id)
    safe_bottom = top + available_height
    max_width = min(w - 2 * w * 64 / 1920, available_height * target_ratio)
    if (m.get('object_fit') not in ('contain', 'fill', 'cover', 'scale-down')
            or (m['object_fit'] == 'scale-down' and nw + tol < iw)
            or abs(x + iw / 2 - w / 2) > tol or x < -tol or y < top - tol or y + ih > safe_bottom + tol
            or abs((y - top) - (safe_bottom - y - ih)) > max(tol, available_height * 0.10)
            or iw + tol < 0.90 * max_width):
        raise ValueError('Story image must be large, centered, uncropped and 16:9: ' + page_id)


def review_plan(root, deck_id):
    plan = dict(deck_id=deck_id, status='blocked', write_performed=False, blockers=[])
    try:
        config = json.loads((root / 'project.config.json').read_bytes())
        registry = json.loads((root / 'course/open-slide-workspace.json').read_bytes())
        matches = [d for d in registry['native_decks'] if d['id'] == deck_id]
        if len(matches) != 1 or config['open_slide_workspace'] != registry['workspace']:
            raise ValueError('Select one registered native deck in the configured workspace')
        deck = matches[0]
        keys, term = deck['lesson_keys'], deck['offering_id']
        if not keys or len(set(keys)) != len(keys):
            raise ValueError('Native registry must name each lesson once, owner first')
        ctx = resolve_lesson_context(root, keys[0], term)
        folder, _ = resolve_relative_path(root, deck['source'])
        if folder != root / registry['workspace'] / 'slides' / deck_id:
            raise ValueError('Live native source differs from registration')
        design, design_name = resolve_relative_path(root, str((ctx.design_root / 'open-slide-draft' / term / deck_id).relative_to(root)), required_root=ctx.design_root)
        manifest_file, _ = resolve_relative_path(root, design_name + '/native-package.json', required_root=design)
        spec = json.loads(manifest_file.read_bytes())
        if (spec['deck_id'], spec['lesson_keys'], spec['offering_id']) != (deck_id, keys, term):
            raise ValueError('Package identity differs from registration')
        records, cohort = spec['approval_records'], spec['class_scope']
        if set(records) != set(keys):
            raise ValueError('One content decision per registered lesson is required')
        research = spec.get('research_record')
        result = check_classroom_native_draft(keys[0], design_name, term, records[keys[0]], deck_id, cohort,
            True, [key + '=' + records[key] for key in keys[1:]], research)
        if result['status'] != 'ready':
            raise ValueError('; '.join(result['blockers']))
        review = {}
        unpinned = object()
        def bind(value, boundary, checksum=unpinned):
            path, name = resolve_relative_path(root, value, required_root=boundary)
            if not path.is_file() or not path.stat().st_size:
                raise ValueError('Missing or empty input: ' + name)
            digest = sha256(path)
            if checksum is not unpinned and digest != checksum:
                raise ValueError('Input changed: ' + name)
            review[name] = digest
            return path
        for key, record in records.items():
            lesson = resolve_lesson_context(root, key, term)
            approved = json.loads(bind(record, lesson.design_root / 'approvals').read_bytes())
            bind(approved['evidence'], lesson.design_root, approved['evidence_sha256'])
            for item in approved['artifacts']:
                bind(item['path'], lesson.lesson_root, item['sha256'])
        if research:
            research_path = bind(research, root / 'lessons' / ctx.textbook_id)
            packet = json.loads(research_path.read_bytes())
            book_root = root / 'lessons' / ctx.textbook_id
            packet_design = book_root / research_path.relative_to(book_root).parts[0] / '10-design'

            for key in ('prompt', 'response', 'sources', 'adaptation', 'review'):
                bind(packet[key]['path'], packet_design, packet[key]['sha256'])
            if 'coverage_check' in packet:
                item = packet['coverage_check']['student_copy']
                bind(item['path'], packet_design, item['sha256'])
        inventory = {p.relative_to(folder).as_posix(): sha256(p) for p in material_files(folder)}
        if inventory != spec['deck_files'] or 'index.tsx' not in inventory:
            raise ValueError('Reviewed file inventory differs from the complete live deck')
        files = {name: folder / name for name in inventory}
        teachers = spec['teacher_materials']
        if not isinstance(teachers, list) or not teachers:
            raise ValueError('Declare the reviewed teacher materials for this package')
        checked_names = set()
        def key_for(name):
            portable, error = portable_release_path_key(name)
            if error or portable in checked_names or any(part.startswith('_') for part in Path(name).parts):
                raise ValueError('Unsafe, reserved or duplicate package path: ' + name)
            checked_names.add(portable)
        for name in files:
            key_for(name)
        for item in teachers:
            path = bind(item['path'], ctx.design_root, item['sha256'])
            name = 'teacher/' + path.name
            key_for(name)
            files[name] = path
        contract_item = spec['page_contract']
        contract = json.loads(bind(contract_item['path'], ctx.design_root, contract_item['sha256']).read_bytes())
        page_ids = result['source_check']['page_ids']
        if ([page['id'] for page in contract['pages']] != page_ids
                or contract['lesson_keys'] != keys or contract['deck_id'] != deck_id
                or any(not page.get('expected_text') or not page.get('reference_page') for page in contract['pages'])):
            raise ValueError('Require the independently reviewed text and reference page for each page ID')
        for page in contract['pages']:
            ref = page['reference_page']
            if not isinstance(ref, dict) or type(ref.get('page')) is not int or ref['page'] < 1:
                raise ValueError('Each page needs a concrete reference file and page index')
            bind(ref['path'], root, ref['sha256'])
        expected_copies = {}
        for key in keys:
            approved = json.loads((root / records[key]).read_bytes())
            expected_copies[approved['review_path']] = review[approved['review_path']]
        if contract.get('reviewed_copies') != expected_copies:
            raise ValueError('Page contract must bind exactly the approved reviewed copies')
        qa_item = spec['qa_report']
        qa = json.loads(bind(qa_item['path'], design, qa_item['sha256']).read_bytes())
        if (qa['deck_id'] != deck_id or qa['deck_files'] != inventory or qa.get('page_contract_sha256') != contract_item['sha256'] or qa['lesson_keys'] != keys
                or qa['offering_id'] != term or qa['class_scope'] != cohort):
            raise ValueError('Native QA is for a different source or class')
        evidence_names = set()
        def qa_evidence(row):
            path = bind(row['path'], design, row['sha256'])
            if path in evidence_names:
                raise ValueError('Each QA record must contain its own observed evidence')
            evidence_names.add(path)
        count = result['source_check']['page_count']
        if [p['id'] for p in qa['pages']] != result['source_check']['page_ids']:
            raise ValueError('QA must cover the exact ordered native page IDs')
        check_projection = sha256(manifest_file) not in PRE_PROJECTION_MANIFESTS
        for page, expected in zip(qa['pages'], contract['pages']):
            if page.get('observed_text') != expected['expected_text'] or page.get('compared_reference_page') != expected['reference_page']:
                raise ValueError('Observed page text or visual reference differs from reviewed contract')
            if not all(page.get(k) is True for k in ('text_edited', 'object_dragged', 'saved_reopened', 'visual_review', 'played')):
                raise ValueError('Missing live editing, playback or visual check for ' + page['id'])
            comparison = page.get('visual_comparison')
            if not isinstance(comparison, dict) or not isinstance(comparison.get('comparison'), str) or not comparison['comparison'].strip():
                raise ValueError('Missing concrete visual reference comparison for ' + page['id'])
            if check_projection:
                check_projection_page(expected, comparison)
            renders = []
            for kind in ('reference_render', 'current_render'):
                item = comparison.get(kind)
                if not isinstance(item, dict) or not item.get('path') or not item.get('sha256'):
                    raise ValueError('Missing paired visual renders for ' + page['id'])
                rendered = bind(item['path'], design, item['sha256'])
                if rendered.suffix.lower() not in ('.png', '.jpg', '.jpeg', '.webp'):
                    raise ValueError('Visual comparison requires image files for ' + page['id'])
                renders.append(rendered)
            if renders[0] == renders[1]:
                raise ValueError('Reference and current renders must be distinct for ' + page['id'])
            qa_evidence(page['evidence'])
        if qa.get('verified_thumbnail_count') != count or qa.get('registered_page_count') != count:
            raise ValueError('Registered page and thumbnail counts must match the live deck')
        qa_evidence(qa['registration_evidence'])
        bind(str(manifest_file.relative_to(root)), design)
        entries = [dict(path=n, sha256=sha256(p), bytes=p.stat().st_size) for n,p in sorted(files.items())]
        payload = dict(deck_id=deck_id, owner_lesson_key=keys[0], lesson_keys=keys, offering_id=term,
            class_scope=cohort, source=str((folder / 'index.tsx').relative_to(root)),
            draft_manifest_sha256=sha256(manifest_file), files=entries,
            review_evidence=[dict(path=n, sha256=h) for n,h in sorted(review.items())])
        digest = hashlib.sha256(json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()
        from classroom_release import clean_manifest
        authority, _, prior = clean_manifest(root, ctx)
        plan.update(payload, status='ready_for_human_review', candidate_sha256=digest,
            existing_authority_sha256=sha256(authority) if prior is not None else None,
            source_paths={n: str(p.relative_to(root)) for n,p in files.items()})
    except (OSError, KeyError, ValueError, AttributeError, RuntimeError, TypeError, IndexError) as error:
        plan['blockers'].append(str(error))
    return plan
