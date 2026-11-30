#!/usr/bin/env python3
"""Read-only regression checks for active project routing and registry consistency."""
import json
from pathlib import Path
from check_project_readiness import check
from check_agent_context import check_context
from textbook_database_routes import audit as audit_database_routes

ROOT = Path(__file__).resolve().parents[1]

def check_governance(root):
    failures = []
    pairs = [
        ('.codex/skills/ai-teaching-material-systems/SKILL.md', 'name: vinh-teaching-materials'),
        ('.codex/steering/agent-routing.md', 'check_project_readiness.py'),
        ('docs/ai-teaching-material-system-requirements-context.md', 'Historical classic-system specification'),
        ('docs/ai-teaching-material-system-requirements-context.html', 'Historical classic-system specification'),
        ('docs/workflow/canonical-workflow-contract.md', 'absent from this checkout'),
    ]
    for name, expected in pairs:
        try:
            if expected not in (root / name).read_text():
                failures.append(f'{name}: missing current scope marker {expected!r}')
        except OSError as error:
            failures.append(str(error))
    for adapter in ('.cursorrules', '.windsurfrules'):
        path = root / adapter
        if not path.is_file() or path.read_text().strip() != 'Follow AGENTS.md and .codex/steering/agent-routing.md for project instructions.':
            failures.append(f'{adapter}: must delegate to the canonical project instructions')
    context = check_context(root)
    failures.extend('agent context: ' + item for item in context['failures'])
    native = check(root, 'native')
    failures.extend(native['missing'])
    try:
        database_routes = audit_database_routes(root)
        failures.extend(f"textbook database route: {item['offering_id']}/{item['textbook_id']}: {item['error']}" for item in database_routes['errors'])
    except (OSError, ValueError) as error:
        failures.append(f'textbook database route audit failed: {error}')
    return {'status': 'blocked' if failures else 'pass', 'failures': failures,
            'context_warnings': context['warnings'],
            'context_links_checked': context['links_checked'],
            'write_performed': False, 'production_authorized': False,
            'scope': 'routing markers, selected owner/skill links and IDs, advisory context sizes, workspace registry and database routing; semantic parity, scoped production, content, live visual and release checks remain separate'}

if __name__ == '__main__':
    result = check_governance(ROOT)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(result['status'] != 'pass')
