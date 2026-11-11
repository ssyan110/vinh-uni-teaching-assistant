"""Synthetic fixtures exercise evidence rejection; never production research evidence."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from classroom_research_gate import check_classroom_research


class ResearchGateTests(unittest.TestCase):
    def setUp(self):
        project = Path(__file__).resolve().parents[1]
        fixtures = project / '.agent/runs/research-gate-synthetic-fixtures'
        fixtures.mkdir(parents=True, exist_ok=True)
        self.root = Path(tempfile.mkdtemp(prefix='case-', dir=fixtures))
        self.design = self.root / 'lessons/book/lesson-01/10-design'
        self.design.mkdir(parents=True)
        (self.root / 'project.config.json').write_text('{}')
        (self.root / 'course').mkdir()
        entries = []
        for lesson in ('lesson-01', 'lesson-02'):
            (self.root / 'lessons/book' / lesson).mkdir(exist_ok=True)
            entries.append(dict(lesson_key='book:' + lesson, textbook_id='book', lesson_id=lesson,
                                lesson_path='lessons/book/' + lesson, offering_ids=['term']))
        (self.root / 'course/lesson-registry.json').write_text(json.dumps({'lessons': entries}))
        self.record = dict(provider='ChatGPT', status='captured', lesson_keys=['book:lesson-01'], offering_id='term', artifact_id='deck', class_scope='class', conversation_url='https://chatgpt.com/c/synthetic-test-only', captured_at='2026-11-04T10:00:00+07:00', adapted_at='2026-11-04T11:00:00+07:00', sources_verified=True)
        for field in ('prompt','response','sources','adaptation','review'):
            p = self.design / (field + '.md')
            p.write_text('SYNTHETIC TEST FIXTURE: ' + field)
            self.record[field] = dict(path=p.relative_to(self.root).as_posix(), sha256=hashlib.sha256(p.read_bytes()).hexdigest())
        self.path = self.design / 'research.json'

    def check(self):
        self.path.write_text(json.dumps(self.record))
        return check_classroom_research(self.root, self.path.relative_to(self.root), 'book:lesson-01','term','deck','class')

    def test_complete_fixture(self):
        self.assertEqual(self.check()['status'], 'ready')

    def test_missing_record(self):
        self.assertEqual(check_classroom_research(self.root,None,'book:lesson-01','term','deck','class')['status'],'blocked')

    def test_changed_response(self):
        (self.design / 'response.md').write_text('altered')
        self.assertEqual(self.check()['status'],'blocked')

    def test_wrong_scope(self):
        self.record['artifact_id']='other'
        self.assertEqual(self.check()['status'],'blocked')

    def test_research_after_adaptation(self):
        self.record['captured_at']='2026-11-04T12:00:00+07:00'
        self.assertEqual(self.check()['status'],'blocked')

    def test_empty_response(self):
        p=self.design / 'response.md'; p.write_text('')
        self.record['response']['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
        self.assertEqual(self.check()['status'],'blocked')

    def test_path_escape(self):
        self.record['response']['path']='../outside.md'
        self.assertEqual(self.check()['status'],'blocked')

    def test_same_file_cannot_replace_all_evidence(self):
        self.record['response']=self.record['prompt']
        self.assertEqual(self.check()['status'],'blocked')

    def test_source_verification_required(self):
        self.record['sources_verified']=False
        self.assertEqual(self.check()['status'],'blocked')

    def test_timezone_required(self):
        self.record['captured_at']='2026-11-04T10:00:00'
        self.assertEqual(self.check()['status'],'blocked')

    def test_no_session(self):
        self.record['conversation_url']='https://example.com/c/fake'
        self.assertEqual(self.check()['status'],'blocked')

    def set_new_coverage_fixture(self):
        self.record['captured_at']='2026-11-05T12:00:00+07:00'
        self.record['adapted_at']='2026-11-05T12:10:00+07:00'
        student = self.design / 'student.md'
        student.write_text('学生用又和再说自己下次的计划。')
        review = self.design / 'review.md'
        review.write_text('审阅稿\n' + student.read_text() + '\n教师用参考答案')
        self.record['review']['sha256']=hashlib.sha256(review.read_bytes()).hexdigest()
        self.record['coverage_check'] = {
            'student_copy': {'path':student.relative_to(self.root).as_posix(), 'sha256':hashlib.sha256(student.read_bytes()).hexdigest()},
            'lessons': {'book:lesson-01': [{'requirement':'目标结构', 'student_action':'学生说计划', 'review_excerpt':'用又和再说自己下次的计划'}]},
            'user_requests': [{'requirement':'句式练习', 'student_action':'学生说计划', 'review_excerpt':'用又和再说自己下次的计划'}],
        }

    def test_new_record_requires_coverage(self):
        self.record['captured_at']='2026-11-05T12:00:00+07:00'
        self.record['adapted_at']='2026-11-05T12:10:00+07:00'
        self.assertEqual(self.check()['status'],'blocked')

    def test_new_coverage_passes_and_does_not_require_comics(self):
        self.set_new_coverage_fixture()
        self.assertEqual(self.check()['status'],'ready')

    def test_student_excerpt_must_not_be_teacher_only(self):
        self.set_new_coverage_fixture()
        self.record['coverage_check']['user_requests'][0]['review_excerpt']='教师用参考答案'
        self.assertEqual(self.check()['status'],'blocked')

    def test_all_lessons_must_be_mapped(self):
        self.set_new_coverage_fixture()
        self.record['lesson_keys'].append('book:lesson-02')
        self.assertEqual(self.check()['status'],'blocked')

    def test_tampered_student_copy_blocks(self):
        self.set_new_coverage_fixture()
        (self.design / 'student.md').write_text('已篡改')
        self.assertEqual(self.check()['status'],'blocked')

if __name__ == '__main__':
    unittest.main()
