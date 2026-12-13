"""Structural guards for DATA-01.05's version-pinned upstream ownership map.

These are documentation reference checks, NOT independent external-source
verification or acceptance of the research boundary.
"""
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "research" / "EXISTING_RESEARCH.md"
UPSTREAM_SNAPSHOTS = {
    "pick-your-ai-research": "d58106750bb76f72c270653993edf808f29c49bb",
    "pick-your-ai-papers": "12a9948799ed73e6efe468418e9d339dc5a1ff14",
    "pick-your-ai-applications": "19f6cf2c23668e1b426882ab3c2be8cfce1f899e",
}
AUDIT_SNAPSHOTS = {
    **UPSTREAM_SNAPSHOTS,
    "pick-your-ai-datasets": "d4d831a5b8e8ad1ef718f3eaff9b6b89d7a2e8f8",
}
SNAPSHOT_ROW = re.compile(
    r"^\| Pick-Your-AI/([a-z0-9-]+) \| \[([0-9a-f]{40})\]"
    r"\(https://github[.]com/Pick-Your-AI/\1/tree/\2\) \|",
    re.MULTILINE,
)
URL = re.compile(r"""https?://[^\s<>()\[\]"'`]+""", re.IGNORECASE)
BLOB_MARKER = re.compile(r"""/blob(?=[/\s?#<>()\[\]"'`]|$)""", re.IGNORECASE)
CANONICAL_BLOB = re.compile(
    r"https://github[.]com/Pick-Your-AI/(?P<repo>[a-z0-9-]+)/blob/"
    r"(?P<commit>[0-9a-f]{40})/(?P<path>[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*)"
    r"(?:#[A-Za-z0-9_.-]+)?"
)


def pinned_blob_sources(text):
    """Check GitHub blob references independently of Markdown link syntax."""
    sources = []
    for url in URL.findall(text):
        if not BLOB_MARKER.search(url):
            continue
        source = CANONICAL_BLOB.fullmatch(url)
        if source is None:
            raise ValueError(f"Noncanonical blob source: {url}")
        repo, commit, path = source.group("repo", "commit", "path")
        if AUDIT_SNAPSHOTS.get(repo) != commit:
            raise ValueError(f"Blob source does not match its repository snapshot: {url}")
        if any(segment in {".", ".."} for segment in path.split("/")):
            raise ValueError(f"Noncanonical blob path: {url}")
        sources.append((repo, path))

    if len(sources) != len(BLOB_MARKER.findall(text)):
        raise ValueError("Unparsed blob reference in the audit")
    return sources


class ExistingResearchAuditTests(unittest.TestCase):
    def test_snapshot_table_lists_the_exact_upstream_pins(self):
        text = AUDIT.read_text(encoding="utf-8")
        self.assertCountEqual(SNAPSHOT_ROW.findall(text), UPSTREAM_SNAPSHOTS.items())

    def test_audit_has_pinned_upstream_source_links(self):
        text = AUDIT.read_text(encoding="utf-8")
        sources = pinned_blob_sources(text)
        self.assertEqual({repo for repo, _ in sources}, set(AUDIT_SNAPSHOTS))
        self.assertIn(
            ("pick-your-ai-research", "research/T0-configuration/catalog-data-sources.md"),
            sources,
        )

    def test_common_markdown_url_forms_enforce_the_same_pins(self):
        repo = "pick-your-ai-research"
        commit = UPSTREAM_SNAPSHOTS[repo]
        url = f"https://github.com/Pick-Your-AI/{repo}/blob/{commit}/docs/CONTRACT_MAPPING.md"
        forms = (
            "{}",
            "<{}>",
            "[source]({})",
            '[source]({} "Pinned source")',
            "[source](<{}>)",
            '[source][ref]\n\n[ref]: <{}> "Pinned source"',
        )
        for form in forms:
            with self.subTest(form=form):
                self.assertEqual(
                    pinned_blob_sources(form.format(url)),
                    [(repo, "docs/CONTRACT_MAPPING.md")],
                )
                for invalid in (
                    url.replace(commit, "main"),
                    url.replace(commit, "0" * 40),
                    url.replace(repo, "pick-your-ai-papers"),
                    url.replace("Pick-Your-AI", "OtherOwner"),
                ):
                    with self.subTest(url=invalid), self.assertRaises(ValueError):
                        pinned_blob_sources(form.format(invalid))

    def test_malformed_or_relative_blob_references_fail_closed(self):
        repo = "pick-your-ai-research"
        commit = UPSTREAM_SNAPSHOTS[repo]
        url = f"https://github.com/Pick-Your-AI/{repo}/blob/{commit}/docs/CONTRACT_MAPPING.md"
        for invalid in (
            url.removeprefix("https://"),
            url.replace("https://", "http://"),
            url.replace("github.com/", "github.com.example/"),
            url.replace("/docs/", "/../docs/"),
            url + "?plain=1",
            url.split(f"/{commit}/", 1)[0],
        ):
            with self.subTest(url=invalid), self.assertRaises(ValueError):
                pinned_blob_sources(invalid)

    def test_inventory_tree_is_pinned_to_research_snapshot(self):
        text = AUDIT.read_text(encoding="utf-8")
        self.assertIn(
            "https://github.com/Pick-Your-AI/pick-your-ai-research/tree/"
            + UPSTREAM_SNAPSHOTS["pick-your-ai-research"] + "/catalog/proposals",
            text,
        )

    def test_notification_and_qualified_review_are_preserved(self):
        text = AUDIT.read_text(encoding="utf-8")
        heading = "## Notification and review before DATA-01.05 closes"
        self.assertIn(heading, text)
        receiving = text.split(heading, 1)[1].split("**Evidence level.**", 1)[0]
        for requirement in (
            "Notify the owners",
            "research/issues/32",
            "research/issues/36",
            "Research lead maintainer",
            "upstream issue owners",
            "independent non-author approval after the latest push",
            "notification links and any actual responses or disagreements",
            "DATA-10.01",
            "DATA-05.04",
        ):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, receiving)

    def test_audit_preserves_upstream_owner_and_acceptance_gates(self):
        text = AUDIT.read_text(encoding="utf-8")
        for owner in (
            "pick-your-ai-research",
            "pick-your-ai-papers",
            "pick-your-ai-applications",
        ):
            with self.subTest(owner=owner):
                self.assertIn("Pick-Your-AI/" + owner, text)
        for gate in ("DATA-01.05", "DATA-10.01", "proposed", "null"):
            with self.subTest(gate=gate):
                self.assertIn(gate, text)


if __name__ == "__main__":
    unittest.main()
