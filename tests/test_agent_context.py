"""Synthetic context-lint regressions; no teaching data or agent execution."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from check_agent_context import LOCAL_INPUT_REFERENCES, anchors, check_context


class AgentContextTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.skill = '.codex/skills/fixture/SKILL.md'
        self.registry = 'docs/workflow/requirements-registry.md'
        self.put('entry.md', '[Guide](guide.md#safe-owner)\n')
        self.put('guide.md', '# Safe owner\n')
        self.put(self.skill, '---\nname: fixture\ndescription: Bounded fixture only.\n---\nText\n')
        self.put(self.registry, '| ID-001 | Identity | owner | scope | check | active |\n')
        self.docs = ('entry.md', 'guide.md', self.skill, self.registry)

    def put(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')

    def check(self, **kwargs):
        return check_context(self.root, documents=self.docs,
                             core_skills={self.skill: 'fixture'},
                             required_ids={'ID-001'}, advisory_bytes=kwargs.pop('advisory_bytes', {}),
                             **kwargs)

    def test_valid_fixture_is_read_only_and_not_authorization(self):
        before = {p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.root.rglob('*') if p.is_file()}
        result = self.check()
        self.assertEqual(result['status'], 'pass', result)
        self.assertFalse(result['production_authorized'])
        self.assertFalse(result['write_performed'])
        self.assertEqual(before, {p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.root.rglob('*') if p.is_file()})

    def test_missing_required_link_blocks(self):
        self.put('entry.md', '[Broken](missing.md)\n')
        self.assertEqual(self.check()['status'], 'blocked')

    def test_missing_owner_anchor_blocks(self):
        self.put('entry.md', '[Guide](guide.md#wrong-anchor)\n')
        self.assertEqual(self.check()['status'], 'blocked')

    def test_explicit_and_unicode_anchors_work(self):
        self.put('guide.md', '<a id="stable-owner"></a>\n# 中文规范\n')
        self.put('entry.md', '[Owner](guide.md#stable-owner) [Chinese](guide.md#中文规范)\n')
        self.assertEqual(self.check()['status'], 'pass')
        self.assertNotIn('ignored', anchors('```\n# Ignored\n```'))

    def test_missing_frontmatter_blocks(self):
        self.put(self.skill, '# not a skill manifest\n')
        self.assertEqual(self.check()['status'], 'blocked')

    def test_wrong_skill_name_and_missing_description_block(self):
        for text in ('---\nname: other\ndescription: A fixture.\n---\n',
                     '---\nname: fixture\n---\n'):
            with self.subTest(text=text):
                self.put(self.skill, text)
                self.assertEqual(self.check()['status'], 'blocked')

    def test_empty_registry_and_duplicate_ids_block(self):
        row = '| ID-001 | Identity | owner | scope | check | active |\n'
        for text in ('', row + row):
            with self.subTest(text=text):
                self.put(self.registry, text)
                self.assertEqual(self.check()['status'], 'blocked')

    def test_stale_active_run_validator_blocks(self):
        self.put(self.registry, (self.root / self.registry).read_text() + '`scripts/validate_workflow_state.py`\n')
        self.assertEqual(self.check()['status'], 'blocked')

    def test_size_growth_warns_without_truncating_or_blocking(self):
        self.put('guide.md', '# Safe owner\n' + 'Important retained rule.\n' * 100)
        result = self.check(advisory_bytes={'guide.md': 20})
        self.assertEqual(result['status'], 'pass')
        self.assertTrue(any('advisory' in item for item in result['warnings']))
        self.assertIn('Important retained rule.', (self.root / 'guide.md').read_text())

    def test_explicit_current_html_instruction_blocks(self):
        self.put('guide.md', '# Safe owner\nFor new classroom decks, use classroom-html.\n')
        self.assertEqual(self.check()['status'], 'blocked')

    def test_escaping_link_blocks(self):
        self.put('entry.md', '[Escape](../outside.md)\n')
        self.assertEqual(self.check()['status'], 'blocked')

    def test_known_historical_reference_warns_without_cancelling_rule(self):
        self.put('entry.md', '[Reference](docs/ppt-design-reference-2026-10-05.md)\n')
        result = self.check()
        self.assertEqual(result['status'], 'pass')
        self.assertTrue(any('production remains blocked' in item for item in result['warnings']))

    def test_source_kit_local_input_is_explicitly_reported(self):
        for name in LOCAL_INPUT_REFERENCES:
            with self.subTest(name=name):
                self.put('entry.md', f'[Local input]({name})\n')
                result = self.check()
                self.assertEqual(result['status'], 'pass')
                self.assertTrue(any('local teaching input' in item for item in result['warnings']))
                self.assertFalse(result['production_authorized'])
        self.put('entry.md', '[Unregistered](lessons/book/lesson-99/missing.html)\n')
        self.assertEqual(self.check()['status'], 'blocked')

    def test_unselected_history_is_not_crawled(self):
        self.put('.agent/runs/old/history.md', '[Broken](nowhere.md)\n')
        self.assertEqual(self.check()['status'], 'pass')

    def test_real_selected_owner_graph_resolves(self):
        result = check_context(ROOT)
        self.assertEqual(result['status'], 'pass', result['failures'])


if __name__ == '__main__':
    unittest.main()
