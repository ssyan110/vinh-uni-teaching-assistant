#!/usr/bin/env python3
"""Bounded read-only context checks; not proof of rule equivalence or approval."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
ACTIVE_DOCS = (
    'AGENTS.md', 'CLAUDE.md', '.codex/steering/agent-routing.md',
    '.codex/skills/harness-engineering/SKILL.md',
    '.codex/skills/ai-teaching-material-systems/SKILL.md',
    '.codex/skills/vinh-exam-production/SKILL.md',
    '.codex/skills/boya-weekly-assessment/SKILL.md',
    '.codex/skills/avoid-ai-writing/SKILL.md',
    'PROJECT_REQUIREMENTS.md', 'docs/classroom-activity-workflow.md',
    'docs/open-slide-workspace.md', 'docs/classroom-html-standard-2026-10-07.md',
    'docs/workflow/canonical-workflow-contract.md',
    'docs/workflow/classroom-chatgpt-research-gate.md',
    'docs/workflow/online-pptx-lifecycle.md',
    'docs/workflow/weekly-assessment-sync.md',
    'docs/workflow/requirements-registry.md',
)
# Missing historical reference != cancellation of a rule or permission to produce.
OPTIONAL_REFERENCES = {
    'docs/ppt-design-reference-2026-10-05.md',
    'docs/retrospectives/classroom-slides-l11-l12-2026-10-15.md',
}
LOCAL_INPUT_REFERENCES = {
    'lessons/boya-elementary-i/assessment-management.json',
    'lessons/boya-elementary-i/lesson-09-10/10-design/openslide-image-first-20261006/lesson-09-10.html',
    'lessons/boya-elementary-i/lesson-11/10-design/open-slide-draft/lesson-11-12-v09-readable/lesson-11-12-实体课.html',
}
CORE_SKILLS = {
    '.codex/skills/harness-engineering/SKILL.md': 'harness-engineering',
    '.codex/skills/ai-teaching-material-systems/SKILL.md': 'vinh-teaching-materials',
    '.codex/skills/vinh-exam-production/SKILL.md': 'vinh-exam-production',
    '.codex/skills/boya-weekly-assessment/SKILL.md': 'boya-weekly-assessment',
    '.codex/skills/avoid-ai-writing/SKILL.md': 'avoid-ai-writing',
}
REQUIRED_IDS = {'ID-001', 'ID-002', 'SOURCE-001', 'CONTENT-005', 'AUTH-001',
                'QA-001', 'RELEASE-001', 'MATERIAL-001', 'RUN-001',
                'ASSESSMENT-SYNC-001', 'ASSESSMENT-CURRENT-001'}
ADVISORY_BYTES = {'AGENTS.md': 14655, '.codex/steering/agent-routing.md': 8000,
                  '.codex/skills/ai-teaching-material-systems/SKILL.md': 8829}
LINK = re.compile(r'(?<!!)\[[^\]\n]*\]\(([^\s)]+)(?:\s+[^)]*)?\)')
BAD_NEW_ROUTE = re.compile(r'(?im)^\s*(?:[-*]\s*)?For new (?:classroom|in-person) decks, use (?:classroom-html|HTML|iframe)\b')


def anchors(text: str) -> set[str]:
    result = set(re.findall(r'''\bid=["']([^"']+)["']''', text))
    counts: dict[str, int] = {}
    in_fence = False
    for line in text.splitlines():
        if line.lstrip().startswith(('```', '~~~')):
            in_fence = not in_fence
            continue
        match = re.match(r'^ {0,3}#{1,6}\s+(.+?)\s*#*$', line)
        if in_fence or not match:
            continue
        title = re.sub(r'<[^>]+>', '', match.group(1)).replace('`', '').lower()
        slug = ''.join(c for c in title if c in '-_ ' or c.isalnum() or unicodedata.category(c).startswith('M')).replace(' ', '-')
        n = counts.get(slug, 0)
        counts[slug] = n + 1
        result.add(slug + (f'-{n}' if n else ''))
    return result


def checked_path(root: Path, name: str) -> Path:
    path = root / name
    if not path.resolve().is_relative_to(root.resolve()):
        raise ValueError('context path escapes project: ' + name)
    return path


def check_context(root: Path, documents=ACTIVE_DOCS, core_skills=CORE_SKILLS,
                  required_ids=REQUIRED_IDS, advisory_bytes=ADVISORY_BYTES) -> dict:
    root = root.resolve()
    failures, warnings, measured = [], [], []
    texts = {}
    links_checked = 0
    for name in documents:
        try:
            path = checked_path(root, name)
            texts[name] = path.read_text(encoding='utf-8')
            size = path.stat().st_size
            measured.append({'path': name, 'bytes': size, 'characters': len(texts[name])})
            if name in advisory_bytes and size > advisory_bytes[name]:
                warnings.append(f'{name}: {size} bytes exceeds advisory baseline {advisory_bytes[name]}; review applicability, never truncate required rules')
        except (OSError, UnicodeError, ValueError) as error:
            failures.append(f'{name}: {error}')
    for name, text in texts.items():
        for match in LINK.finditer(text):
            raw = match.group(1).strip('<>')
            parts = urlsplit(raw)
            if parts.scheme or parts.netloc:
                continue
            target = (root / name).parent / unquote(parts.path) if parts.path else root / name
            try:
                target = target.resolve()
                if not target.is_relative_to(root):
                    raise ValueError('link escapes project')
                relative = target.relative_to(root).as_posix()
                links_checked += 1
                if not target.is_file():
                    if relative in LOCAL_INPUT_REFERENCES:
                        warnings.append(f'{name}: local teaching input {relative} absent; source kits exclude it, production must resolve the actual registered input separately')
                        continue
                    if relative in OPTIONAL_REFERENCES:
                        warnings.append(f'{name}: reference {relative} absent; inspect vinh-uni-main read-only if required; production remains blocked without required evidence')
                        continue
                    raise ValueError('missing linked file: ' + relative)
                if parts.fragment:
                    target_text = texts.get(relative)
                    if target_text is None:
                        target_text = target.read_text(encoding='utf-8')
                    if unquote(parts.fragment) not in anchors(target_text):
                        raise ValueError('missing owner anchor: ' + relative + '#' + parts.fragment)
            except (OSError, UnicodeError, ValueError) as error:
                failures.append(f'{name}:{text[:match.start()].count(chr(10))+1}: {error}')
        if BAD_NEW_ROUTE.search(text):
            failures.append(name + ': explicit current HTML/iframe production instruction conflicts with native route')
    for name, declared in core_skills.items():
        text = texts.get(name)
        if text is None:
            try:
                text = checked_path(root, name).read_text(encoding='utf-8')
            except (OSError, UnicodeError, ValueError) as error:
                failures.append(f'{name}: {error}')
                continue
        front = re.match(r'\A---\s*\n(.*?)\n---(?:\n|$)', text, re.S)
        if not front:
            failures.append(name + ': missing YAML frontmatter')
            continue
        title = re.search(r'^name:\s*(.+)$', front.group(1), re.M)
        if not title or title.group(1).strip().strip('"\'') != declared:
            failures.append(name + ': wrong declared skill name')
        if not re.search(r'^description:\s*\S', front.group(1), re.M):
            failures.append(name + ': missing skill description')
    registry = texts.get('docs/workflow/requirements-registry.md', '')
    if required_ids:
        ids = re.findall(r'^\|\s*([A-Z][A-Z0-9-]*-\d{3})\s*\|', registry, re.M)
        missing = sorted(set(required_ids) - set(ids))
        if missing:
            failures.append('requirements registry missing core IDs: ' + ', '.join(missing))
        if len(ids) != len(set(ids)):
            failures.append('requirements registry has duplicate IDs')
        for stale in ('scripts/validate_workflow_state.py', '§一年级周测整理与全量同步'):
            if stale in registry:
                failures.append('requirements registry contains stale active reference: ' + stale)
    return {'status': 'blocked' if failures else 'pass', 'failures': failures, 'warnings': warnings,
            'documents_checked': len(texts), 'links_checked': links_checked,
            'core_skills_checked': len(core_skills), 'measurements': measured,
            'write_performed': False, 'production_authorized': False,
            'limits': 'Allowlisted inline local Markdown links/anchors, selected skill metadata, core IDs and narrow route regressions only. Code-span examples, all skill capabilities, rule equivalence, native discovery and human/live QA require separate verification. Byte limits are advisory.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    result = check_context(ROOT)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(result['status'] != 'pass')


if __name__ == '__main__':
    raise SystemExit(main())
