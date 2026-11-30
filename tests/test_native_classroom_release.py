"""Disposable native package and human-decision fixtures. No teaching files are used."""
import json
import unittest
from unittest.mock import patch

import test_scoped_content_approval as fixtures
import classroom_release as writer
import plan_native_classroom_release as planner
import production_gate as gate
from workflow_integrity import sha256


class NativePackageTests(unittest.TestCase):
    def setUp(self):
        f = fixtures.ScopedContentTests()
        self.addCleanup(f.doCleanups)
        f.setUp()
        self.f = f
        self.root, self.key = f.root, f.key
        self.term, self.deck = '2026-fall', 'synthetic-deck'
        self.workspace = f.root / 'workspace'
        for module, name, value in ((writer, 'ROOT', f.root), (gate, 'OPENSLIDE_WORKSPACE', self.workspace)):
            self.enterContext(patch.object(module, name, value))
        f.write(f.root / 'project.config.json', {'open_slide_workspace': 'workspace'})
        source = self.workspace / 'slides' / self.deck
        scope = dict(deck_id=self.deck, lesson_keys=[f.key], offering_id=self.term, class_scope='group-a')
        f.write(f.root / 'course/open-slide-workspace.json', {'workspace': 'workspace', 'native_decks': [
            dict(id=self.deck, source=f.rel(source), lesson_keys=[f.key], offering_id=self.term)]})
        record, reviewed = f.make_scoped(self.term, 'classroom', self.deck)
        self.entry = source / 'index.tsx'
        f.write(self.entry, 'export default [()=><section data-osd-stable-id="synthetic-deck-01"><p>Fixture</p></section>]')
        self.inventory = {'index.tsx': sha256(self.entry)}
        design = f.lesson / '10-design/open-slide-draft' / self.term / self.deck
        def evidence(name):
            path = design / name
            f.write(path, 'SYNTHETIC ONLY ' + name)
            return {'path': f.rel(path), 'sha256': sha256(path)}
        reference = dict(evidence('reference.txt'), page=1)
        contract = design / 'contract.json'
        f.write(contract, dict(deck_id=self.deck, lesson_keys=[self.key], reviewed_copies={f.rel(reviewed): sha256(reviewed)},
                               pages=[dict(id='synthetic-deck-01', role='activity', expected_text='Fixture', reference_page=reference)]))
        self.qa = dict(scope, page_contract_sha256=sha256(contract), deck_files=self.inventory, verified_thumbnail_count=1, registered_page_count=1,
                       registration_evidence=evidence('registration.txt'), pages=[dict(id='synthetic-deck-01',
                       observed_text="Fixture", compared_reference_page=reference, text_edited=True, object_dragged=True, saved_reopened=True, visual_review=True, played=True,
                       evidence=evidence('page-observations.txt'), visual_comparison=dict(
                           reference_render=evidence('reference-render.png'), current_render=evidence('current-render.png'),
                           comparison='Synthetic comparison: same hierarchy and spacing.'))])
        self.qa_path, self.manifest = design / 'qa.json', design / 'native-package.json'
        self.spec = dict(scope, page_contract={'path': f.rel(contract), 'sha256': sha256(contract)}, deck_files=self.inventory, approval_records={f.key: f.rel(record)},
                         teacher_materials=[evidence('teacher-guide.md')])
        self.save_qa()
        self.proof = design / 'synthetic-decision.json'

    def save_qa(self):
        self.f.write(self.qa_path, self.qa)
        self.spec['qa_report'] = {'path': self.f.rel(self.qa_path), 'sha256': sha256(self.qa_path)}
        self.f.write(self.manifest, self.spec)

    def plan(self):
        return planner.review_plan(self.root, self.deck)

    def decision(self, digest, allow_release=False):
        decision = dict(gate='classroom-package-approval', approved_components=['deck', 'teacher_materials'],
                        candidate_sha256=digest, deck_id=self.deck, offering_id=self.term, lesson_keys=[self.key],
                        class_scope='group-a', approved_by='synthetic tester', user_decision='SYNTHETIC test decision',
                        approved_at='2026-11-06T10:00:00+07:00')
        if allow_release:
            decision.update(authorized_actions=['release'], release_id='test-release')
        self.f.write(self.proof, decision)
        return self.f.rel(self.proof)

    def test_source_and_per_page_evidence_are_bound(self):
        self.assertEqual(self.plan()['status'], 'ready_for_human_review')
        self.qa['pages'][0]['saved_reopened'] = False
        self.save_qa()
        self.assertEqual(self.plan()['status'], 'blocked')
        self.qa['pages'][0]['saved_reopened'] = True
        self.save_qa()
        self.entry.write_text(self.entry.read_text() + '// changed')
        self.assertEqual(self.plan()['status'], 'blocked')

    def test_reference_comparison_requires_both_renders_and_specific_observation(self):
        self.assertEqual(self.plan()['status'], 'ready_for_human_review')
        comparison = self.qa['pages'][0]['visual_comparison']
        current = comparison.pop('current_render')
        self.save_qa()
        self.assertEqual(self.plan()['status'], 'blocked')
        comparison['current_render'] = current
        comparison['comparison'] = '  '
        self.save_qa()
        self.assertEqual(self.plan()['status'], 'blocked')
        comparison['comparison'] = 'Synthetic comparison: hierarchy and spacing checked.'
        self.save_qa()
        self.assertEqual(self.plan()['status'], 'ready_for_human_review')
        (self.root / current['path']).write_text('changed after review')
        self.assertEqual(self.plan()['status'], 'blocked')

    def test_story_projection_blocks_sidebars_even_if_copy_and_screenshots_match(self):
        contract_path = self.root / self.spec['page_contract']['path']
        contract = json.loads(contract_path.read_bytes())
        contract['pages'][0].update(role='comic', expected_text=['活动4｜看图说故事一', '谁先行动？'])
        self.f.write(contract_path, contract)
        self.spec['page_contract']['sha256'] = self.qa['page_contract_sha256'] = sha256(contract_path)
        row = self.qa['pages'][0]
        row['observed_text'] = contract['pages'][0]['expected_text']
        check = row['visual_comparison']
        self.save_qa()
        self.assertIn('Missing measured story', str(self.plan()['blockers']))
        measure = dict(page_id=row['id'], canvas_width=1920, canvas_height=1080, body_top=160, body_bottom=1014,
                       image_top=160, image_left=260, image_width=1400, image_height=787.5, natural_width=1672,
                       natural_height=941, object_fit='contain', body_text=['谁先行动？'])
        check['story_projection'] = measure
        self.save_qa()
        self.assertIn('extra body text', str(self.plan()['blockers']))
        contract['pages'][0]['expected_text'] = row['observed_text'] = ['活动4｜看图说故事一']
        self.f.write(contract_path, contract)
        self.spec['page_contract']['sha256'] = self.qa['page_contract_sha256'] = sha256(contract_path)
        measure['body_text'] = []
        self.save_qa()
        self.assertEqual(self.plan()['status'], 'ready_for_human_review')
        for override in [dict(image_left=96), dict(image_width=1120, image_height=630, image_left=400),
                         dict(image_height=630), dict(image_top=300), dict(object_fit='cover', natural_width=800)]:
            with self.subTest(override=override):
                check['story_projection'] = dict(measure, **override)
                self.save_qa()
                self.assertIn('large, centered, uncropped', str(self.plan()['blockers']))

    def test_native_rollback_release_and_independent_readback(self):
        plan = self.plan()
        self.assertEqual(plan['status'], 'ready_for_human_review', plan)
        digest = plan['candidate_sha256']
        decision = self.decision(digest)
        with patch.object(writer, 'atomic_manifest', side_effect=OSError('synthetic interruption')):
            with self.assertRaises(OSError):
                writer.promote(self.deck, digest, decision, native=True)
        version = writer.promote(self.deck, digest, decision, native=True)['version']
        with self.assertRaises(ValueError):
            writer.release(self.key, self.term, version, 'test-release', decision, native=True)
        with self.assertRaises(ValueError):
            writer.release(self.key, self.term, version, 'test-release', self.decision(digest, True))
        result = writer.release(self.key, self.term, version, 'test-release', self.decision(digest, True), native=True)
        self.assertEqual(writer.verify_release(self.key, self.term, 'test-release', native=True)['status'], 'verified')
        package = self.root / result['path'] / 'lesson-04-教材包'
        self.assertTrue((package / 'teacher/teacher-guide.md').is_file())
        (package / 'index.tsx').write_text('tampered')
        with self.assertRaises(ValueError):
            writer.verify_release(self.key, self.term, 'test-release', native=True)
