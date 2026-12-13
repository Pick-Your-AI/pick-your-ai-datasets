"""Offline renderer CLI regressions using disposable documentation fixtures."""
import subprocess
import sys

from test_plan import ROOT, PlanTestCase


class RenderDocsCheckTests(PlanTestCase):
    def fixture_files(self):
        return {path.relative_to(self.root): path.read_bytes()
                for path in self.root.rglob('*') if path.is_file()}

    def run_check(self, expected_exit):
        before = self.fixture_files()
        result = subprocess.run(
            [sys.executable, str(ROOT / 'scripts/render_docs.py'),
             '--root', str(self.root), '--check'],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, expected_exit, result.stdout + result.stderr)
        self.assertEqual(self.fixture_files(), before, '--check must leave the fixture files intact')
        return result

    def assert_document_drift(self, path):
        result = self.run_check(1)
        self.assertEqual(result.stderr, f'Generated documentation is stale: {path}\n')

    def test_current_generated_docs_pass(self):
        result = self.run_check(0)
        self.assertIn('Generated documentation matches canonical planning', result.stdout)
        self.assertEqual(result.stderr, '')

    def test_missing_generated_issue_body_fails(self):
        path = 'planning/issues/DATA-12.04.md'
        (self.root / path).unlink()
        self.assert_document_drift(path)

    def test_stale_generated_doc_fails(self):
        path = 'docs/DELIVERY_PLAN.md'
        with (self.root / path).open('ab') as generated:
            generated.write(b'\nSynthetic stale content\n')
        self.assert_document_drift(path)

    def test_unexpected_issue_body_fails(self):
        path = 'planning/issues/DATA-99.md'
        (self.root / path).write_text('Synthetic extra issue body\n', encoding='utf-8')
        self.assert_document_drift(path)

    def test_invalid_planning_fails_before_document_comparison(self):
        path = 'planning/release-manifest.json'
        manifest = self.read(path)
        manifest['counts']['tasks'] += 1
        self.write(path, manifest)
        result = self.run_check(1)
        self.assertIn('planning must validate before rendering: '
                      'release manifest: counts drift from the backlog', result.stderr)
