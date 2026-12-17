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
LINK = re.compile(r'\]\((?![a-z][a-z0-9+.-]*:)([^)#\s]+)(?:#[^)]*)?\)')


def indexed_paths(root: Path) -> list[str]:
    return LINK.findall((root / 'INDEX.md').read_text(encoding='utf-8'))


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


class IndexFreshnessTests(unittest.TestCase):
    def test_every_scoped_file_has_an_index_row(self):
        self.assertEqual([], missing_rows(ROOT), 'add a row to INDEX.md for each listed file')

    def test_every_index_row_points_at_an_existing_file(self):
        self.assertEqual([], dangling_rows(ROOT), 'remove or fix INDEX.md rows for these paths')

    def test_each_path_has_one_row(self):
        text = (ROOT / 'INDEX.md').read_text(encoding='utf-8')
        firsts = re.findall(r'^\| \[`[^`]+`\]\(([^)#\s]+)\)', text, re.M)
        self.assertEqual([], sorted({path for path in firsts if firsts.count(path) > 1}))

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


if __name__ == '__main__':
    unittest.main()
