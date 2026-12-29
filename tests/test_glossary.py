"""Keep GLOSSARY.md citations and enumerations exact against the files on this branch.

The glossary cites repository files by line (``path#L10-L20``). Line numbers drift whenever a
cited file changes. These tests fail when a Cite link lacks an exact line anchor, when a cited
range becomes structurally invalid (out of bounds, blank at either end, an unbalanced JSON
block, a Markdown section cut short) or no longer mentions its term, when a glossary entry omits
a value of the schema enum or Project field it describes, and when the Section 4 enum summary
differs from the schema in either direction. A shift of a line or two inside dense code can
still pass, so authors keep the line numbers current by hand as well.
"""
from __future__ import annotations

import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GLOSSARY = ROOT / 'GLOSSARY.md'
SCHEMA = ROOT / 'schemas/dataset-record.schema.json'
BACKLOG = ROOT / 'planning/project-backlog.json'

LINK = re.compile(r'\[[^\]]*\]\(([^)\s]+)\)')
LINE_ANCHOR = re.compile(r'^L(\d+)(?:-L(\d+))?$')
ENTRY = re.compile(r'^#### `(term\.[a-z0-9_.]+)`$')
FIELD = re.compile(r'^- \*\*([^*]+):\*\* (.*)$')
TICKED = re.compile(r'`([^`]+)`')
HEADING = re.compile(r'^(#{1,6}) ')
JSON_STRING = re.compile(r'"(?:[^"\\]|\\.)*"')

# Upper classes this glossary takes from the pinned Knowledge-Base dictionary/upper.json.
KNOWN_UPPER = {
    'upper.Activity', 'upper.Artifact', 'upper.Classification', 'upper.Document',
    'upper.Evidence', 'upper.Identifier', 'upper.Measurement', 'upper.Role', 'upper.Rule',
    'upper.Scope', 'upper.Status', 'upper.WorkItem',
}

# Backticked tokens too generic to show that a cited range is about a particular term.
GENERIC = {
    'string', 'object', 'array', 'boolean', 'integer', 'number', 'null', 'enum', 'date',
    'identifier', 'true', 'false', '0', 'value', 'name', 'kind', 'source_id', 'unit', 'yes', 'no',
}

# Project fields whose every option must be named in the matching glossary entry.
PROJECT_FIELDS = {
    'term.dataset.modality': 'Dataset Modality',
    'term.dataset.category': 'Dataset Category',
    'term.rights.access_classification': 'Access Classification',
    'term.rights.status': 'License/Rights Status',
    'term.evidence.confidence': 'Evidence Confidence',
    'term.evidence.freshness': 'Source Freshness',
}

# Schema enumerations whose every value must be named in the matching glossary entry.
SCHEMA_ENUMS = {
    'term.identifier.external_id': 'external_ids[].kind',
    'term.dataset.identity_evidence': 'versions[].identity_evidence.kind',
    'term.dataset.relationship': 'relationships[].predicate',
    'term.rights.use': 'rights.permissions[].use',
    'term.rights.decision': 'rights.permissions[].decision',
    'term.evidence.source': 'sources[].role',
    'term.publication.state': 'publication_state',
    'term.review.kind': 'reviews[].kind',
    'term.review.outcome': 'reviews[].decision',
}


def glossary_lines() -> list[str]:
    return GLOSSARY.read_text(encoding='utf-8').splitlines()


def entries() -> dict[str, dict[str, str]]:
    """Map each `#### term.*` entry to its bullet fields (Label, Upper class, Cite, ...)."""
    found: dict[str, dict[str, str]] = {}
    current = None
    for line in glossary_lines():
        heading = ENTRY.match(line)
        if heading:
            current = heading.group(1)
            if current in found:
                raise AssertionError(f'duplicate glossary entry {current}')
            found[current] = {}
            continue
        if HEADING.match(line) or line.startswith('---'):
            current = None
            continue
        field = FIELD.match(line)
        if current and field:
            found[current][field.group(1)] = field.group(2)
    return found


def line_citations(text: str) -> list[tuple[str, int, int]]:
    cites = []
    for target in LINK.findall(text):
        path, _, anchor = target.partition('#')
        match = LINE_ANCHOR.match(anchor)
        if match and '://' not in path:
            start = int(match.group(1))
            cites.append((path, start, int(match.group(2) or start)))
    return cites


def malformed_cites(text: str) -> list[str]:
    """Links in a Cite field that are not a local file with an exact ``#Lx`` or ``#Lx-Ly`` anchor."""
    bad = []
    for target in LINK.findall(text):
        path, _, anchor = target.partition('#')
        match = LINE_ANCHOR.match(anchor)
        if not path or '://' in path or not match:
            bad.append(target)
        elif match.group(2) and int(match.group(2)) < int(match.group(1)):
            bad.append(target)
    return bad


def resolve(schema: dict, node: dict) -> dict:
    while '$ref' in node or 'anyOf' in node:
        if '$ref' in node:
            node = schema['$defs'][node['$ref'].rsplit('/', 1)[1]]
        else:
            node = next(option for option in node['anyOf'] if option.get('type') != 'null')
    return node


def schema_node(path: str) -> dict:
    """Follow a glossary path such as ``versions[].splits[].size.unit`` through the schema."""
    schema = json.loads(SCHEMA.read_text(encoding='utf-8'))
    node = schema
    for part in path.split('.'):
        many = part.endswith('[]')
        node = resolve(schema, resolve(schema, node)['properties'][part.removesuffix('[]')])
        if many:
            node = resolve(schema, node['items'])
    if node.get('type') == 'array':
        node = resolve(schema, node['items'])
    return node


def section(title: str) -> list[str]:
    lines = glossary_lines()
    start = next(n for n, line in enumerate(lines) if line.startswith('## ') and title in line)
    end = next((n for n in range(start + 1, len(lines)) if lines[n].startswith('## ')), len(lines))
    return lines[start + 1:end]


def json_balanced(lines: list[str]) -> bool:
    """True when the lines hold whole JSON members: brackets never close early and all close."""
    depth = 0
    for line in lines:
        bare = JSON_STRING.sub('""', line)
        for char in bare:
            depth += char in '{['
            depth -= char in '}]'
            if depth < 0:
                return False
    return depth == 0


def section_end(lines: list[str], start: int) -> int:
    """Last non-blank line (1-based) of the Markdown section whose heading is on line `start`."""
    level = len(HEADING.match(lines[start - 1]).group(1))
    end = len(lines)
    for n in range(start, len(lines)):
        heading = HEADING.match(lines[n])
        if heading and len(heading.group(1)) <= level:
            end = n
            break
    while end > start and not lines[end - 1].strip():
        end -= 1
    return end


def evidence_tokens(fields: dict[str, str]) -> set[str]:
    text = ' '.join(fields.get(key, '') for key in ('Label', 'Definition', 'Datatype', 'Datatype / Pattern'))
    tokens = set()
    for token in TICKED.findall(text):
        token = token.strip('"').lower()
        if not token or token in GENERIC or token.startswith('term.'):
            continue
        # Also match the snake_case field form of a label and the JSON-escaped form of a pattern.
        tokens |= {token, token.replace(' ', '_'), token.replace('\\', '\\\\')}
        # Field names inside a written object shape such as `{spdx, name, source_id}`.
        if token.startswith('{'):
            tokens |= {part for part in re.findall(r'[a-z_][a-z0-9_]{3,}', token) if part not in GENERIC}
    return tokens


class GlossaryCitationTests(unittest.TestCase):
    def test_every_relative_link_resolves(self):
        for target in LINK.findall(GLOSSARY.read_text(encoding='utf-8')):
            path = target.partition('#')[0]
            if '://' in path or not path:
                continue
            with self.subTest(target=target):
                self.assertTrue((ROOT / path).is_file(), f'{path} does not exist')

    def test_line_citations_are_in_range_and_trimmed(self):
        for path, start, end in line_citations(GLOSSARY.read_text(encoding='utf-8')):
            with self.subTest(cite=f'{path}#L{start}-L{end}'):
                lines = (ROOT / path).read_text(encoding='utf-8').splitlines()
                self.assertLessEqual(1, start)
                self.assertLessEqual(start, end)
                self.assertLessEqual(end, len(lines), f'{path} has only {len(lines)} lines')
                self.assertTrue(lines[start - 1].strip(), 'citation starts on a blank line')
                self.assertTrue(lines[end - 1].strip(), 'citation ends on a blank line')

    def test_json_citations_cover_whole_members(self):
        for path, start, end in line_citations(GLOSSARY.read_text(encoding='utf-8')):
            if not path.endswith('.json'):
                continue
            with self.subTest(cite=f'{path}#L{start}-L{end}'):
                lines = (ROOT / path).read_text(encoding='utf-8').splitlines()
                self.assertTrue(json_balanced(lines[start - 1:end]),
                                'cited JSON range starts or ends inside a member')

    def test_markdown_section_citations_cover_the_whole_section(self):
        for path, start, end in line_citations(GLOSSARY.read_text(encoding='utf-8')):
            if not path.endswith('.md'):
                continue
            lines = (ROOT / path).read_text(encoding='utf-8').splitlines()
            if not HEADING.match(lines[start - 1]):
                continue
            with self.subTest(cite=f'{path}#L{start}-L{end}'):
                self.assertEqual(end, section_end(lines, start),
                                 'a citation that starts at a heading must end where that section ends')

    def test_each_citation_mentions_its_term(self):
        for term, fields in entries().items():
            tokens = evidence_tokens(fields)
            self.assertTrue(tokens, f'{term} names no backticked label or value to check citations with')
            for path, start, end in line_citations(fields.get('Cite', '')):
                with self.subTest(term=term, cite=f'{path}#L{start}-L{end}'):
                    lines = (ROOT / path).read_text(encoding='utf-8').splitlines()
                    cited = '\n'.join(lines[start - 1:end]).lower()
                    self.assertTrue(any(token in cited for token in tokens),
                                    f'cited lines mention none of {sorted(tokens)}')


class GlossaryEntryTests(unittest.TestCase):
    def test_entries_have_one_known_upper_class_and_citations(self):
        found = entries()
        self.assertTrue(found)
        for term, fields in found.items():
            with self.subTest(term=term):
                for key in ('Label', 'Upper class', 'Definition', 'Cite'):
                    self.assertIn(key, fields)
                classes = re.findall(r'upper\.[A-Za-z]+', fields['Upper class'])
                self.assertEqual(len(classes), 1, 'each term attaches to exactly one upper class')
                self.assertIn(classes[0], KNOWN_UPPER)
                self.assertTrue(line_citations(fields['Cite']), 'each term cites at least one file by line')
                self.assertEqual([], malformed_cites(fields['Cite']),
                                 'every Cite link needs an exact #Lx or #Lx-Ly anchor on a local file')

    def test_malformed_cite_is_caught_beside_a_valid_one(self):
        valid = '[`a.md`](docs/A.md#L3-L5)'
        for broken in ('docs/B.md', 'docs/B.md#intro', 'docs/B.md#L9-L4', 'docs/B.md#L', 'https://x.test/a#L1'):
            with self.subTest(broken=broken):
                cite = f'{valid}, [`b`]({broken})'
                self.assertIn(('docs/A.md', 3, 5), line_citations(cite))
                self.assertEqual([broken], malformed_cites(cite))

    def test_cross_references_resolve_to_local_entries(self):
        found = entries()
        local = {term.rsplit('.', 1)[0] for term in found}
        text = GLOSSARY.read_text(encoding='utf-8')
        meta = set(re.findall(r'^\| `(term\.meta\.[a-z_]+)`', text, re.M))
        for term in set(re.findall(r'`(term\.[a-z0-9_.]+)`', text)):
            if term.rsplit('.', 1)[0] in local:
                with self.subTest(term=term):
                    self.assertIn(term, found.keys() | meta)

    def test_project_field_entries_name_every_option(self):
        fields = {f['name']: f['options'] for f in json.loads(BACKLOG.read_text(encoding='utf-8'))['project']['fields']}
        found = entries()
        for term, field in PROJECT_FIELDS.items():
            named = set(TICKED.findall(found[term]['Definition']))
            with self.subTest(term=term, field=field):
                self.assertEqual(sorted(set(fields[field]) - named), [])

    def test_schema_enum_entries_name_every_value(self):
        found = entries()
        for term, path in SCHEMA_ENUMS.items():
            text = found[term]['Definition'] + ' ' + found[term].get('Datatype', '')
            named = set(TICKED.findall(text))
            with self.subTest(term=term, path=path):
                self.assertEqual(sorted(set(schema_node(path)['enum']) - named), [])


class GlossarySummaryTests(unittest.TestCase):
    def test_date_validation_summary_matches_validator_boundaries(self):
        dates = next(line for line in section('Enumerations') if line.startswith('- **Dates:**'))
        self.assertIn('`accessed_on`', dates)
        self.assertIn('`released_on`', dates)
        self.assertIn('`reviewed_on`', dates)
        self.assertIn('`validate_catalog.py`', dates)
        self.assertIn('`reviewlib`', dates)
        self.assertNotIn('Future dates are rejected by `validate_catalog.py`.', dates)
        self.assertIn(
            'Catalog validation runs `json_registry.validate`, which checks the schema date format of '
            'withdrawal `announced_on` and planning `proposed_on`/`accepted_on`',
            dates,
        )
        self.assertIn(
            '`validate_catalog.py` directly rejects future `sources[].accessed_on` and `versions[].released_on`',
            dates,
        )
        self.assertIn('future `accepted_on`', dates)
        self.assertIn('does not reject `proposed_on` solely for being in the future', dates)

    def test_access_date_entry_does_not_apply_future_rule_to_denominator_date(self):
        definition = entries()['term.time.checked_at']['Definition']
        self.assertIn('`sources[].accessed_on`', definition)
        self.assertIn('`denominator_counted_on`', definition)
        self.assertNotIn('never in the future', definition)
        self.assertIn('to have a source and count date', definition)
        self.assertIn('`scripts/validate_plan.py`', entries()['term.time.checked_at']['Cite'])

    def test_closed_enum_summary_matches_schema(self):
        summary = [line for line in section('Enumerations') if re.match(r'^  - `[^`]+`: `', line)]
        checked = 0
        for line in summary:
            path, values = line.strip()[2:].split(': ', 1)
            path = path.strip('`')
            if path.endswith('_id'):
                continue
            with self.subTest(path=path):
                self.assertEqual(TICKED.findall(values), schema_node(path)['enum'])
                checked += 1
        self.assertGreaterEqual(checked, 10)

    def test_identifier_patterns_match_schema(self):
        paths = {
            'record_id': 'record_id',
            'version_id': 'versions[].version_id',
            'split_id': 'versions[].splits[].split_id',
            'source_id': 'sources[].source_id',
        }
        written = {}
        for line in section('Enumerations'):
            match = re.match(r'^  - `([a-z_]+_id)`: `([^`]+)`$', line)
            if match:
                written[match.group(1)] = match.group(2)
        self.assertEqual(sorted(written), sorted(paths))
        for name, path in paths.items():
            with self.subTest(name=name):
                self.assertEqual(written[name], schema_node(path)['pattern'])

    def test_schema_version_matches(self):
        schema = json.loads(SCHEMA.read_text(encoding='utf-8'))
        version = schema['properties']['schema_version']['const']
        self.assertIn(f'schema `{version}`', GLOSSARY.read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
