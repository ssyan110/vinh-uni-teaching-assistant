"""Portable, synthetic-only readiness and source-kit regression cases."""
import ast
from contextlib import contextmanager
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import check_project_readiness as readiness

WORKSPACE = 'lessons/book/lesson-01/10-design/open-slide-draft/shared'
NATIVE = WORKSPACE + '/slides/deck'
HTML_ROUTES = (
    'lessons/book/lesson-02/10-design/openslide-image-first-20261006/deck.html',
    'lessons/book/lesson-03/10-design/open-slide-draft/historical/deck.html',
)


def write(root, name, value):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value) if not isinstance(value, str) else value, encoding='utf-8')
    return path


@contextmanager
def fixture():
    # Respect the caller's TMPDIR; never use a checkout's real lesson/approval data.
    with tempfile.TemporaryDirectory(prefix='workflow-readiness-') as directory:
        root = Path(directory)
        for name in readiness.CAPABILITIES['native']:
            write(root, name, '# synthetic runtime module\n')
        write(root, NATIVE + '/index.tsx', 'export default function Deck() { return null; }\n')
        registry = {'workspace': WORKSPACE, 'native_decks': [{'id': 'deck', 'source': NATIVE}], 'html_decks': []}
        config = {'open_slide_workspace': WORKSPACE}
        write(root, 'course/open-slide-workspace.json', registry)
        write(root, 'project.config.json', config)
        yield SimpleNamespace(root=root, registry=registry, config=config)


def save(f):
    write(f.root, 'course/open-slide-workspace.json', f.registry)
    write(f.root, 'project.config.json', f.config)


class WorkflowReadinessRegressionTests(unittest.TestCase):
    def assert_readiness(self, root, *, blocked=False, needle=None):
        with patch.object(readiness.subprocess, 'run', return_value=subprocess.CompletedProcess([], 0, '', '')) as run:
            result = readiness.check(root, 'native')
        self.assertEqual(result['status'], 'blocked' if blocked else 'inputs-and-runtime-present', result)
        self.assertIs(result['production_authorized'], False)
        self.assertIs(result['write_performed'], False)
        self.assertIsInstance(result['missing'], list)
        self.assertTrue(all(isinstance(item, str) for item in result['missing']))
        if blocked:
            self.assertTrue(result['missing'], result)
            run.assert_not_called()
        else:
            self.assertEqual(result['missing'], [])
            run.assert_called_once()
        if needle:
            self.assertIn(needle, '\n'.join(result['missing']))
        return result

    def test_valid_directory_is_availability_not_authorization(self):
        with fixture() as f:
            self.assert_readiness(f.root)

    def test_valid_index_file_is_native_source(self):
        with fixture() as f:
            f.registry['native_decks'][0]['source'] += '/index.tsx'
            save(f)
            self.assert_readiness(f.root)

    def test_preserves_historical_html_lesson_routes(self):
        for source in HTML_ROUTES:
            with self.subTest(source=source), fixture() as f:
                write(f.root, source, '<html>synthetic historical deck</html>')
                f.registry['html_decks'] = [{'id': 'historical', 'source': source, 'lesson_key': 'book:lesson-02'}]
                save(f)
                self.assert_readiness(f.root)

    def test_registry_and_config_roots_must_be_objects(self):
        for name in ('course/open-slide-workspace.json', 'project.config.json'):
            for value in ([], None, 'scalar', 3, False):
                with self.subTest(name=name, value=value), fixture() as f:
                    write(f.root, name, json.dumps(value))
                    self.assert_readiness(f.root, blocked=True, needle='object')

    def test_invalid_json_or_encoding_blocks(self):
        for value in (b'{bad json', b'\xff'):
            with self.subTest(value=value), fixture() as f:
                (f.root / 'course/open-slide-workspace.json').write_bytes(value)
                self.assert_readiness(f.root, blocked=True, needle='workspace registry validation')

    def test_deck_collections_must_be_lists(self):
        for group in ('native_decks', 'html_decks'):
            for value in (None, {}, 'deck', 3, False):
                with self.subTest(group=group, value=value), fixture() as f:
                    f.registry[group] = value
                    save(f)
                    self.assert_readiness(f.root, blocked=True, needle=group)

    def test_deck_entries_must_be_objects(self):
        for group in ('native_decks', 'html_decks'):
            for value in (None, [], 'deck', 3, False):
                with self.subTest(group=group, value=value), fixture() as f:
                    f.registry[group] = [value]
                    save(f)
                    self.assert_readiness(f.root, blocked=True, needle='object')

    def test_malformed_ids_and_source_values_block(self):
        for field, values in (('id', (None, [], {}, '', '../deck', 'deck/name', ' deck', '.git')),
                              ('source', (None, [], {}, '', 3, False))):
            for value in values:
                with self.subTest(field=field, value=value), fixture() as f:
                    f.registry['native_decks'][0][field] = value
                    save(f)
                    self.assert_readiness(f.root, blocked=True)
        for field in ('id', 'source'):
            with self.subTest(missing=field), fixture() as f:
                del f.registry['native_decks'][0][field]
                save(f)
                self.assert_readiness(f.root, blocked=True)

    def test_duplicate_ids_across_both_formats_block(self):
        for group, identifier in (('native_decks', 'deck'), ('html_decks', 'deck'), ('html_decks', 'DECK')):
            with self.subTest(group=group, identifier=identifier), fixture() as f:
                write(f.root, HTML_ROUTES[0], '<html>fixture</html>')
                f.registry[group].append({'id': identifier, 'source': HTML_ROUTES[0]})
                save(f)
                self.assert_readiness(f.root, blocked=True, needle='unique deck ID')

    def test_optional_lesson_identity_schema_and_uniqueness(self):
        invalid = (
            {'lesson_key': []}, {'lesson_key': 'book'}, {'lesson_key': 'book:../lesson-01'},
            {'lesson_keys': None}, {'lesson_keys': {}}, {'lesson_keys': []},
            {'lesson_keys': [[]]}, {'lesson_keys': ['book:lesson-01', 'book:lesson-01']},
            {'lesson_key': 'book:lesson-02', 'lesson_keys': ['book:lesson-01']},
            {'offering_id': []}, {'offering_id': '../term'}, {'title': None},
        )
        for fields in invalid:
            with self.subTest(fields=fields), fixture() as f:
                f.registry['native_decks'][0].update(fields)
                save(f)
                self.assert_readiness(f.root, blocked=True)
        with fixture() as f:
            f.registry['native_decks'][0].update({'lesson_key': 'book:lesson-01',
                                                'lesson_keys': ['book:lesson-01', 'book:lesson-02'],
                                                'offering_id': '2026-fall', 'title': 'Synthetic deck'})
            save(f)
            self.assert_readiness(f.root)

    def test_workspace_schema_and_agreement(self):
        for registry_value, config_value in ((None, None), ([], []), ('', ''), (WORKSPACE, 'other')):
            with self.subTest(registry=registry_value, config=config_value), fixture() as f:
                f.registry['workspace'] = registry_value
                f.config['open_slide_workspace'] = config_value
                save(f)
                self.assert_readiness(f.root, blocked=True)
        with fixture() as f:
            del f.config['open_slide_workspace']
            save(f)
            self.assert_readiness(f.root, blocked=True)

    def test_workspace_must_be_existing_native_domain_directory(self):
        for workspace in ('.git', 'archive/workspace', 'README.md',
                          'lessons/book/lesson-01/20-approved/workspace',
                          'lessons/book/lesson-01/10-design/open-slide-draft/missing'):
            with self.subTest(workspace=workspace), fixture() as f:
                if not workspace.endswith('/missing'):
                    write(f.root, workspace, 'wrong domain or kind')
                f.registry['workspace'] = f.config['open_slide_workspace'] = workspace
                save(f)
                self.assert_readiness(f.root, blocked=True)

    def test_existing_wrong_domain_native_sources_block(self):
        sources = ('README.md', 'archive/native/index.tsx', '.git/config',
                   WORKSPACE + '/slides/other/index.tsx', NATIVE + '/assets/slide.tsx',
                   NATIVE + '/deck.html', 'lessons/book/lesson-01/10-design/unregistered/index.tsx')
        for source in sources:
            with self.subTest(source=source), fixture() as f:
                write(f.root, source, 'existing but not a registered native source')
                f.registry['native_decks'][0]['source'] = source
                save(f)
                self.assert_readiness(f.root, blocked=True)

    def test_native_directory_requires_regular_index_file(self):
        for kind in ('missing', 'directory', 'source-file-instead-of-directory'):
            with self.subTest(kind=kind), fixture() as f:
                source = f.root / NATIVE
                (source / 'index.tsx').unlink()
                if kind == 'directory':
                    (source / 'index.tsx').mkdir()
                elif kind == 'source-file-instead-of-directory':
                    source.rmdir()
                    source.write_text('not a directory')
                self.assert_readiness(f.root, blocked=True)

    def test_historical_html_rejects_wrong_domain_kind_and_suffix(self):
        for source in ('README.html', '.git/deck.html', 'archive/deck.html',
                       'lessons/book/lesson-02/90-archive/deck.html',
                       'lessons/book/lesson-02/10-design/archive/deck.html',
                       'lessons/book/lesson-02/10-design/historical/deck.tsx'):
            with self.subTest(source=source), fixture() as f:
                write(f.root, source, 'wrong source')
                f.registry['html_decks'] = [{'id': 'old', 'source': source}]
                save(f)
                self.assert_readiness(f.root, blocked=True)
        with fixture() as f:
            (f.root / HTML_ROUTES[0]).mkdir(parents=True)
            f.registry['html_decks'] = [{'id': 'old', 'source': HTML_ROUTES[0]}]
            save(f)
            self.assert_readiness(f.root, blocked=True)

    def test_original_noncanonical_path_tokens_are_rejected(self):
        for value in ('./' + NATIVE, NATIVE.replace('/slides/', '//slides/'),
                      NATIVE.replace('/slides/', '/./slides/'), NATIVE + '/../deck',
                      NATIVE + '/', NATIVE.replace('/', '\\'), NATIVE + '\x00', NATIVE + '\n'):
            with self.subTest(value=value), fixture() as f:
                f.registry['native_decks'][0]['source'] = value
                save(f)
                self.assert_readiness(f.root, blocked=True)
        with fixture() as f:
            f.registry['native_decks'][0]['source'] = str(f.root / NATIVE)
            save(f)
            self.assert_readiness(f.root, blocked=True)

    def test_symlinked_registry_config_and_native_source_block(self):
        for name in ('course/open-slide-workspace.json', 'project.config.json', WORKSPACE, NATIVE, NATIVE + '/index.tsx'):
            with self.subTest(name=name), fixture() as f:
                target = f.root / name
                moved = target.with_name(target.name + '-actual')
                target.rename(moved)
                target.symlink_to(moved, target_is_directory=moved.is_dir())
                self.assert_readiness(f.root, blocked=True, needle='symlink')
        with fixture() as f:
            source = write(f.root, HTML_ROUTES[0], '<html>fixture</html>')
            moved = source.with_suffix('.actual')
            source.rename(moved)
            source.symlink_to(moved)
            f.registry['html_decks'] = [{'id': 'old', 'source': HTML_ROUTES[0]}]
            save(f)
            self.assert_readiness(f.root, blocked=True, needle='symlink')

    def test_runtime_failures_are_structured_and_never_authorize(self):
        for stdout, stderr in (('', 'ImportError: missing dependency\n'), ('', ''), ('failed', '')):
            with self.subTest(stdout=stdout, stderr=stderr), fixture() as f:
                with patch.object(readiness.subprocess, 'run', return_value=subprocess.CompletedProcess([], 7, stdout, stderr)):
                    result = readiness.check(f.root, 'native')
                self.assertEqual(result['status'], 'blocked')
                self.assertTrue(result['missing'][0].startswith('runtime: '))
                self.assertIs(result['production_authorized'], False)
                self.assertIs(result['write_performed'], False)

    def test_portable_kit_without_local_native_inputs_stays_blocked(self):
        with fixture() as f:
            # The documented full-suite runner preserves fixtures by disabling
            # rmtree. Move this synthetic workspace aside instead of deleting it.
            workspace = f.root / WORKSPACE
            workspace.rename(workspace.with_name(workspace.name + '-retained'))
            self.assert_readiness(f.root, blocked=True)


class PortableWorkflowClosureTests(unittest.TestCase):
    def test_manifest_includes_transitive_and_function_local_imports(self):
        selected = set(json.loads((ROOT / 'tools/workflow-verification/manifest.json').read_text())['files'])
        expected = {'scripts/textbook_database_routes.py', 'scripts/textbook_sqlite.py',
                    'scripts/migrate_boya_quasi_intermediate_i_sqlite.py',
                    'tests/test_workflow_readiness_regressions.py'}
        self.assertTrue(expected <= selected, expected - selected)
        # Walk function bodies too: top-level-import smoke alone missed migration.
        for name in sorted(selected):
            if not name.endswith('.py'):
                continue
            tree = ast.parse((ROOT / name).read_text(encoding='utf-8'))
            for node in ast.walk(tree):
                modules = []
                if isinstance(node, ast.Import):
                    modules = [alias.name.split('.')[0] for alias in node.names]
                elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
                    modules = [node.module.split('.')[0]]
                for module in modules:
                    for folder in ('scripts', 'tests'):
                        local = f'{folder}/{module}.py'
                        if (ROOT / local).is_file():
                            self.assertIn(local, selected, f'{name}:{getattr(node, "lineno", "?")} imports {local}')

    def test_fresh_unaugmented_archive_hashes_and_isolated_imports(self):
        selected = json.loads((ROOT / 'tools/workflow-verification/manifest.json').read_text())['files']
        with tempfile.TemporaryDirectory(prefix='workflow-kit-') as directory:
            mirror = Path(directory) / 'source'
            mirror.mkdir()
            for name in selected:
                destination = mirror / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, destination)
            # Isolated Python deliberately removes the script directory from
            # sys.path. Bootstrap only this copied kit's scripts explicitly;
            # never borrow modules from the working checkout or ambient PATH.
            bootstrap = ("import runpy,sys;from pathlib import Path;"
                         "script=Path(sys.argv[1]);sys.path.insert(0,str(script.parent));"
                         "sys.argv=[str(script),*sys.argv[2:]];"
                         "runpy.run_path(str(script),run_name='__main__')")
            result = subprocess.run([sys.executable, '-I', '-B', '-c', bootstrap,
                                     str(mirror / 'scripts/package_workflow_verification.py'),
                                     '--output', 'kit.zip'], cwd=mirror, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)
            extracted = Path(directory) / 'extracted'
            with zipfile.ZipFile(mirror / 'kit.zip') as archive:
                archive.extractall(extracted)
            checksums = json.loads((extracted / 'SOURCE-SHA256.json').read_text())
            self.assertEqual(set(checksums), set(selected))
            for name, checksum in checksums.items():
                self.assertEqual(hashlib.sha256((extracted / name).read_bytes()).hexdigest(), checksum, name)
            code = ("import importlib,sys;sys.path.insert(0,sys.argv[1]);"
                    "[importlib.import_module(name) for name in sys.argv[2:]]")
            result = subprocess.run([sys.executable, '-I', '-B', '-c', code, str(extracted / 'scripts'),
                                     'check_governance', 'production_gate', 'textbook_database_routes',
                                     'textbook_sqlite', 'migrate_boya_quasi_intermediate_i_sqlite'],
                                    cwd=extracted, capture_output=True, text=True, timeout=30)
            self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == '__main__':
    unittest.main()
