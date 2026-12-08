"""Source identity regressions using synthetic metadata in disposable roots."""
import copy
import datetime as dt
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import validate_catalog  # noqa: E402

TODAY = dt.date(2026, 11, 19)
RECORD_PATH = 'examples/synthetic-source-identity.json'


class SourceIdentityTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix='datasets-source-identity-')
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for name in ('planning', 'schemas'):
            shutil.copytree(ROOT / name, self.root / name)
        (self.root / 'examples').mkdir()
        (self.root / 'catalog/proposals').mkdir(parents=True)
        self.record = json.loads(
            (ROOT / 'examples/synthetic-dataset-record.json').read_text(encoding='utf-8'))

    def check_api_and_cli(self, record, expected_errors):
        before = copy.deepcopy(record)
        errors = validate_catalog.validate_records(
            {RECORD_PATH: record}, TODAY, False, True, self.root)
        self.assertEqual(record, before, 'API must preserve submitted metadata')
        self.assertEqual(errors, expected_errors)

        path = self.root / RECORD_PATH
        submitted = (json.dumps(record, indent=2) + '\n').encode('utf-8')
        path.write_bytes(submitted)
        result = subprocess.run(
            [sys.executable, str(ROOT / 'scripts/validate_catalog.py'),
             '--root', str(self.root)], capture_output=True, text=True, check=False)
        self.assertEqual(path.read_bytes(), submitted, 'CLI must preserve submitted bytes')
        self.assertEqual(result.returncode, 1 if expected_errors else 0, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['status'], 'failed' if expected_errors else 'passed')
        self.assertEqual(report['errors'], expected_errors)

    def with_extra_source(self, source_id):
        record = copy.deepcopy(self.record)
        extra = dict(source_id=source_id, url='https://example.invalid/synthetic-alternate',
                     publisher='SYNTHETIC alternate publisher', accessed_on='2026-10-23',
                     role='publisher_page')
        record['sources'].append(extra)
        return record

    def test_distinct_source_ids_pass_api_and_cli(self):
        for reverse in (False, True):
            with self.subTest(reverse=reverse):
                record = self.with_extra_source('source.synthetic.alternate')
                if reverse:
                    record['sources'].reverse()
                self.check_api_and_cli(record, [])

    def test_distinct_metadata_with_duplicate_source_id_fails_api_and_cli(self):
        source_id = self.record['sources'][0]['source_id']
        for reverse in (False, True):
            with self.subTest(reverse=reverse):
                record = self.with_extra_source(source_id)
                first, extra = record['sources'][0], record['sources'][-1]
                self.assertNotEqual(first['url'], extra['url'])
                self.assertNotEqual(first['publisher'], extra['publisher'])
                if reverse:
                    record['sources'].reverse()
                self.check_api_and_cli(record, [f'{RECORD_PATH}: duplicate source ID {source_id}'])


if __name__ == '__main__':
    unittest.main()
