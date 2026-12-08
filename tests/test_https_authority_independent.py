"""Independent #97 API/CLI tests; reserved synthetic addresses, no network use."""
import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import schemalib  # noqa: E402


class IndependentHttpsAuthorityTests(unittest.TestCase):
    def setUp(self):
        self.backlog = json.loads((ROOT / 'planning/project-backlog.json').read_text(encoding='utf-8'))
        self.schema = json.loads((ROOT / 'schemas/planning-backlog.schema.json').read_text(encoding='utf-8'))

    def public_api_errors(self, uri):
        record = copy.deepcopy(self.backlog)
        record['project']['url'] = uri
        before = copy.deepcopy(record)
        schema_before = copy.deepcopy(self.schema)
        with patch('socket.getaddrinfo', side_effect=AssertionError('DNS forbidden')) as lookup, \
                patch('socket.socket.connect', side_effect=AssertionError('network forbidden')) as connect:
            errors = schemalib.errors(record, self.schema)
        lookup.assert_not_called()
        connect.assert_not_called()
        self.assertEqual(record, before)
        self.assertEqual(self.schema, schema_before)
        return errors

    def assert_scoped_diagnostic(self, errors, uri):
        self.assertTrue(errors, 'invalid authority was accepted')
        self.assertTrue(any('$.project.url' in error for error in errors), errors)
        diagnostic = '\n'.join(errors)
        for supplied in (uri, 'authority-canary', 'example.invalid', '2001:db8'):
            self.assertNotIn(supplied, diagnostic)

    def planning_cli(self, uri):
        with tempfile.TemporaryDirectory(prefix='independent-https-authority-') as directory:
            root = Path(directory)
            for name in ('planning', 'schemas', 'docs'):
                shutil.copytree(ROOT / name, root / name)
            record = copy.deepcopy(self.backlog)
            record['project']['url'] = uri
            path = root / 'planning/project-backlog.json'
            path.write_text(json.dumps(record, ensure_ascii=False), encoding='utf-8')
            before = path.read_bytes()
            result = subprocess.run(
                [sys.executable, str(ROOT / 'scripts/validate_plan.py'), '--root', str(root)],
                capture_output=True, text=True, check=False,
            )
            self.assertEqual(path.read_bytes(), before)
            return result

    def test_public_api_rejects_missing_host_brackets_and_invalid_ports(self):
        for uri in (
            'https://:443/authority-canary',
            'https://[2001:db8::1/authority-canary',
            'https://[example.invalid]/authority-canary',
            'https://example.invalid:word/authority-canary',
            'https://example.invalid:-1/authority-canary',
            'https://example.invalid:65536/authority-canary',
        ):
            with self.subTest(uri=uri):
                errors = self.public_api_errors(uri)
                self.assert_scoped_diagnostic(errors, uri)

    def test_public_api_retains_https_no_credentials_and_no_whitespace(self):
        for uri in (
            'http://example.invalid/authority-canary',
            'https://synthetic-reader@example.invalid/authority-canary',
            'https://example.invalid/authority-canary with-space',
        ):
            with self.subTest(uri=uri):
                errors = self.public_api_errors(uri)
                self.assert_scoped_diagnostic(errors, uri)

    def test_public_api_accepts_host_ipv6_and_numeric_port_boundaries(self):
        for uri in (
            'https://example.invalid',
            'https://example.invalid/catalog?view=metadata#section',
            'https://[2001:db8::1]/catalog',
            'https://example.invalid:0/catalog',
            'https://[2001:db8::1]:65535/catalog?view=metadata#section',
        ):
            with self.subTest(uri=uri):
                self.assertEqual(self.public_api_errors(uri), [])

    def test_planning_cli_rejects_bad_authorities_without_echo_or_rewrite(self):
        for uri in (
            'https://:443/authority-canary',
            'https://[2001:db8::1]:65536/authority-canary',
        ):
            with self.subTest(uri=uri):
                result = self.planning_cli(uri)
                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                document = json.loads(result.stdout)
                self.assertEqual(document['status'], 'failed')
                self.assert_scoped_diagnostic(document['errors'], uri)
                self.assertNotIn('authority-canary', result.stderr)

    def test_planning_cli_accepts_valid_ipv6_with_port_and_preserves_bytes(self):
        result = self.planning_cli('https://[2001:db8::1]:443/catalog?view=metadata#section')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)['status'], 'passed')
