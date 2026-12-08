"""Reserved synthetic contact values only; no dataset or personal data."""
import json
import subprocess
import sys

from test_catalog import CatalogTestCase, ROOT
import validate_catalog


class ContactDiagnosticsTests(CatalogTestCase):
    def test_nested_https_text_is_checked_without_returning_values(self):
        value = {'notes': ['https://example.org/info contact synthetic@example.invalid']}
        self.assertEqual(validate_catalog.personal_data(value), ['$.notes[0]'])

    def test_url_components_are_checked(self):
        for value in ('https://example.org/synthetic@example.invalid',
                      'https://example.org/?contact=synthetic@example.invalid',
                      'https://example.org/#synthetic@example.invalid'):
            with self.subTest(value=value):
                self.assertEqual(validate_catalog.personal_data({'locator': value}), ['$.locator'])

    def test_ordinary_url_metadata_and_date_controls(self):
        value = {'source': 'https://example.org/releases/v1?view=metadata#license',
                 'accessed_on': '2026-10-23', 'title': 'Synthetic metadata control'}
        self.assertEqual(validate_catalog.personal_data(value), [])

    def test_publication_cli_rejects_contact_in_locator_without_echo(self):
        record = self.eligible()
        record['sources'][0]['url'] = 'https://example.org/?contact=synthetic@example.invalid'
        self.put('synthetic-control.json', record)
        result = subprocess.run(
            [sys.executable, str(ROOT / 'scripts/validate_catalog.py'), '--root', str(self.root), '--publication'],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 1)
        self.assertIn('$.sources[0].url', result.stdout)
        self.assertNotIn('synthetic@example.invalid', result.stdout + result.stderr)

    def test_schema_and_unknown_key_diagnostics_do_not_echo_contacts(self):
        record = self.eligible()
        record['kind'] = 'synthetic@example.invalid'
        record['synthetic@example.invalid'] = 'synthetic extra field'
        self.put('synthetic-control.json', record)
        errors = self.errors(publication=True)
        self.assertTrue(errors)
        self.assertIn('$.kind', '\n'.join(errors))
        self.assertNotIn('synthetic@example.invalid', '\n'.join(errors))

    def test_nested_contact_key_is_not_returned_as_a_value(self):
        hits = validate_catalog.personal_data({'synthetic@example.invalid': 'synthetic@example.invalid'})
        self.assertTrue(hits)
        self.assertNotIn('synthetic@example.invalid', json.dumps(hits))
