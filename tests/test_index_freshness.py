"""Freshness gate for INDEX.md (#101); reads repository files only, no network use."""
import re
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Files that define or enforce this repository's terms. Each match needs a row in INDEX.md.
# planning/issues/DATA-*.md are generated bodies covered by the planning/issues/DATA.md row.
SCOPE = (
    '*.md', 'llms.txt', 'paseo.json', '.brand-check.yml',
    '.github/*', '.github/workflows/*', '.github/ISSUE_TEMPLATE/*',
    'schemas/*', 'docs/*.md', 'planning/*.json', 'examples/*',
    'scripts/*.py', 'tests/*.py', 'templates/*',
    'research/**/*.md', 'catalog/**/*.md', 'evidence/*.md', 'assets/*.md',
)
ROW_LINK = re.compile(
    r'^\s*\|\s*\[`[^`]+`\]\((?![a-z][a-z0-9+.-]*:)([^)#\s]+)(?:#[^)]*)?\)',
    re.M,
)


def indexed_paths(root: Path) -> list[str]:
    return ROW_LINK.findall((root / 'INDEX.md').read_text(encoding='utf-8'))


def scoped_files(root: Path) -> set[str]:
    return {
        path.relative_to(root).as_posix()
        for pattern in SCOPE
        for path in root.glob(pattern)
        if path.is_file()
    }


def missing_rows(root: Path) -> list[str]:
    return sorted(scoped_files(root) - set(indexed_paths(root)))


def dangling_rows(root: Path) -> list[str]:
    return sorted({path for path in indexed_paths(root) if not (root / path).is_file()})


def duplicate_rows(root: Path) -> list[str]:
    paths = indexed_paths(root)
    return sorted({path for path in paths if paths.count(path) > 1})


class IndexFreshnessTests(unittest.TestCase):
    def test_every_scoped_file_has_an_index_row(self):
        self.assertEqual([], missing_rows(ROOT), 'add a row to INDEX.md for each listed file')

    def test_every_index_row_points_at_an_existing_file(self):
        self.assertEqual([], dangling_rows(ROOT), 'remove or fix INDEX.md rows for these paths')

    def test_each_path_has_one_row(self):
        self.assertEqual([], duplicate_rows(ROOT))

    def test_gate_detects_unindexed_and_stale_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'docs').mkdir()
            (root / 'docs' / 'KEPT.md').write_text('# kept\n', encoding='utf-8')
            (root / 'docs' / 'NEW.md').write_text('# new\n', encoding='utf-8')
            (root / 'INDEX.md').write_text(
                '| [`INDEX.md`](INDEX.md) | index |\n'
                '| [`docs/KEPT.md`](docs/KEPT.md#section) | kept |\n'
                '| [`docs/GONE.md`](docs/GONE.md) | removed |\n'
                '- [external](https://example.invalid/docs/NEW.md)\n',
                encoding='utf-8',
            )
            self.assertEqual(['docs/NEW.md'], missing_rows(root))
            self.assertEqual(['docs/GONE.md'], dangling_rows(root))

    def test_description_only_link_does_not_satisfy_scoped_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'docs').mkdir()
            (root / 'docs' / 'NEW.md').write_text('# new\n', encoding='utf-8')
            (root / 'README.md').write_text('# readme\n', encoding='utf-8')
            (root / 'INDEX.md').write_text(
                '| [`INDEX.md`](INDEX.md) | index |\n'
                '| [`README.md`](README.md) | [new file](docs/NEW.md) |\n',
                encoding='utf-8',
            )
            self.assertEqual(['docs/NEW.md'], missing_rows(root))

    def test_prose_only_link_does_not_satisfy_scoped_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'docs').mkdir()
            (root / 'docs' / 'NEW.md').write_text('# new\n', encoding='utf-8')
            (root / 'INDEX.md').write_text(
                '| [`INDEX.md`](INDEX.md) | index |\n'
                'See [new file](docs/NEW.md) for details.\n',
                encoding='utf-8',
            )
            self.assertEqual(['docs/NEW.md'], missing_rows(root))

    def test_proper_row_satisfies_scoped_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'docs').mkdir()
            (root / 'docs' / 'NEW.md').write_text('# new\n', encoding='utf-8')
            (root / 'INDEX.md').write_text(
                '| [`INDEX.md`](INDEX.md) | index |\n'
                '| [`docs/NEW.md`](docs/NEW.md#section) | entry |\n',
                encoding='utf-8',
            )
            self.assertEqual([], missing_rows(root))
            self.assertEqual([], dangling_rows(root))

    def test_duplicate_first_column_rows_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'docs').mkdir()
            (root / 'docs' / 'KEPT.md').write_text('# kept\n', encoding='utf-8')
            (root / 'INDEX.md').write_text(
                '| [`docs/KEPT.md`](docs/KEPT.md) | first |\n'
                '| [`docs/KEPT.md`](docs/KEPT.md#section) | second |\n',
                encoding='utf-8',
            )
            self.assertEqual(['docs/KEPT.md'], duplicate_rows(root))


if __name__ == '__main__':
    unittest.main()
