"""Synthetic JSON equality checks through public validation and the catalog CLI."""
import copy
import json
import subprocess
import sys
import unittest

from test_catalog import ROOT, CatalogTestCase
import schemalib


class JsonEqualityTests(unittest.TestCase):
    def test_equal_instances_share_keyword_results(self):
        pairs = (
            (None, None), (True, True), (False, False), ('value', 'value'),
            (1, 1.0), (0, -0.0), (100000000000000000000, 1e20),
            ([1, {'left': [2, 3], 'right': None}], [1.0, {'right': None, 'left': [2.0, 3.0]}]),
            ({'outer': {'left': 1, 'right': [False, 2]}}, {'outer': {'right': [False, 2.0], 'left': 1.0}}),
            ([], []), ({}, {}),
        )
        for left, right in pairs:
            for value, schema, accepted in (
                (left, {'const': right}, True),
                (left, {'enum': [right]}, True),
                ([left, right], {'uniqueItems': True}, False),
            ):
                with self.subTest(value=value, schema=schema):
                    before = json.dumps([value, schema])
                    result = schemalib.errors(value, schema)
                    self.assertEqual(accepted, not result, result)
                    self.assertEqual(before, json.dumps([value, schema]))

    def test_distinct_instances_share_keyword_results(self):
        pairs = (
            (True, 1), (False, 0.0), ([True], [1.0]),
            ({'outer': {'flag': False}}, {'outer': {'flag': 0}}),
            ([1, 2], [2, 1]), ([1], [1, 1]), ({'a': 1}, {'a': 1, 'b': 2}),
            (None, False), ('1', 1), ([], {}), ('é', 'e\u0301'),
            (9007199254740993, 9007199254740992.0),
        )
        for left, right in pairs:
            for value, schema, accepted in (
                (left, {'const': right}, False),
                (left, {'enum': [right]}, False),
                ([left, right], {'uniqueItems': True}, True),
            ):
                with self.subTest(value=value, schema=schema):
                    before = json.dumps([value, schema])
                    result = schemalib.errors(value, schema)
                    self.assertEqual(accepted, not result, result)
                    self.assertEqual(before, json.dumps([value, schema]))

    def test_enum_can_match_a_later_equivalent_number(self):
        self.assertEqual([], schemalib.errors(1.0, {'enum': [False, 'other', 1]}))

    def test_unique_items_false_allows_duplicates(self):
        self.assertEqual([], schemalib.errors([1, 1.0], {'uniqueItems': False}))

    def test_non_finite_numbers_are_rejected_across_numeric_and_equality_keywords(self):
        schemas = (
            {'type': 'number'},
            {'type': 'integer'},
            {'type': 'number', 'minimum': 0},
            {'minimum': 0},
            {'anyOf': [{'type': 'number', 'minimum': 0}, {'type': 'null'}]},
            {'const': 1},
            {'enum': [1, 2]},
        )
        for token in ('nan', 'inf', '-inf'):
            value = float(token)
            for schema in schemas:
                with self.subTest(token=token, schema=schema):
                    self.assertEqual(['$: non-finite number'], schemalib.errors(value, schema))
            for instance, schema in (
                (value, {'const': value}),
                (value, {'enum': [value]}),
                ({'nested': value}, {'const': {'nested': value}}),
                ({'nested': value}, {'enum': [{'nested': value}]}),
            ):
                with self.subTest(token=token, self_schema=schema):
                    result = schemalib.errors(instance, schema)
                    self.assertTrue(
                        any('non-finite number' in err for err in result),
                        f'{token} self-match lacked non-finite error: {result}',
                    )
            for instance in (
                [float(token), float(token)],
                [value],
                [value, 1, 1],
                [{'nested': float(token)}, {'nested': float(token)}],
            ):
                with self.subTest(token=token, unique_instance=instance):
                    result = schemalib.errors(instance, {'uniqueItems': True})
                    self.assertTrue(
                        any('non-finite number' in err for err in result),
                        f'{instance!r} lacked non-finite error: {result}',
                    )
            with self.subTest(token=token, unvalidated_object=True):
                self.assertEqual(
                    ['$.nested: non-finite number'],
                    schemalib.errors({'nested': value}, {'type': 'object'}),
                )
            with self.subTest(token=token, unvalidated_array=True):
                self.assertEqual(
                    ['$[0]: non-finite number'],
                    schemalib.errors([value], {'type': 'array'}),
                )
            with self.subTest(token=token, non_finite_minimum=True):
                self.assertEqual(
                    ['$: minimum must be a finite number'],
                    schemalib.errors(5, {'minimum': value}),
                )
        for raw in ('1e309', '-1e309'):
            with self.subTest(overflow=raw):
                overflow = json.loads(raw)
                self.assertEqual(
                    ['$: non-finite number'],
                    schemalib.errors(overflow, {'type': 'number', 'minimum': 0}),
                )
                self.assertEqual(
                    ['$[0]: non-finite number'],
                    schemalib.errors([overflow], {'uniqueItems': True}),
                )

    def test_finite_numbers_and_large_integers_remain_valid(self):
        for value, schema in (
            (0, {'type': 'integer', 'minimum': 0}),
            (10**500, {'type': 'integer', 'minimum': 0}),
            (10**500, {'type': 'number', 'minimum': 0}),
            (1e308, {'type': 'number', 'minimum': 0}),
            (-0.0, {'type': 'number', 'minimum': 0}),
        ):
            with self.subTest(value=value, schema=schema):
                self.assertEqual([], schemalib.errors(value, schema))
        for bad in (True, False):
            for expected in ('integer', 'number'):
                with self.subTest(bad=bad, expected=expected):
                    self.assertTrue(schemalib.errors(bad, {'type': expected}))


class CatalogEqualityTests(CatalogTestCase):
    def test_catalog_cli_enforces_each_equality_keyword_without_rewriting(self):
        schema_path = self.root / 'schemas/dataset-record.schema.json'
        original = json.loads(schema_path.read_text(encoding='utf-8'))
        for rule, value, expected in (
            ({'uniqueItems': True}, [{'nested': {'a': 1, 'b': 2}}, {'nested': {'b': 2.0, 'a': 1.0}}], 1),
            ({'uniqueItems': True}, [{'nested': True}, {'nested': 1}], 0),
            ({'const': {'nested': [True]}}, {'nested': [1]}, 1),
            ({'const': {'nested': [1]}}, {'nested': [1.0]}, 0),
            ({'enum': [{'nested': False}]}, {'nested': 0}, 1),
            ({'enum': [{'nested': 0}]}, {'nested': -0.0}, 0),
        ):
            with self.subTest(rule=rule, value=value):
                schema = copy.deepcopy(original)
                schema['properties']['synthetic_equality_probe'] = rule
                schema_path.write_text(json.dumps(schema), encoding='utf-8')
                record = copy.deepcopy(self.example)
                record['synthetic_equality_probe'] = value
                self.put('synthetic-dataset-record.json', record, directory='examples')
                before = {path: path.read_bytes() for path in self.root.rglob('*') if path.is_file()}
                result = subprocess.run(
                    [sys.executable, str(ROOT / 'scripts/validate_catalog.py'), '--root', str(self.root)],
                    capture_output=True, text=True, timeout=30,
                )
                self.assertEqual(expected, result.returncode, result.stdout + result.stderr)
                self.assertEqual('', result.stderr)
                payload = json.loads(result.stdout)
                self.assertEqual('passed' if expected == 0 else 'failed', payload['status'])
                self.assertEqual(expected, len(payload['errors']), payload['errors'])
                if expected:
                    self.assertIn('synthetic_equality_probe', payload['errors'][0])
                self.assertEqual(before, {path: path.read_bytes() for path in self.root.rglob('*') if path.is_file()})
