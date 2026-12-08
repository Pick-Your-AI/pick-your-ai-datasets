"""Synthetic CLI regressions; no decision approval or evidence authenticity is claimed."""
import json
import subprocess
import sys

from test_plan import ROOT, PlanTestCase, planlib


class PlanningNonblankTests(PlanTestCase):
    def run_cli(self, expected: int) -> list[str]:
        before = {path: path.read_bytes() for path in self.root.rglob('*') if path.is_file()}
        result = subprocess.run(
            [sys.executable, str(ROOT / 'scripts/validate_plan.py'), '--root', str(self.root)],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(expected, result.returncode, result.stdout + result.stderr)
        self.assertEqual('', result.stderr)
        self.assertEqual(before, {path: path.read_bytes() for path in self.root.rglob('*') if path.is_file()})
        payload = json.loads(result.stdout)
        self.assertEqual('passed' if expected == 0 else 'failed', payload['status'])
        return payload['errors']

    def refresh_manifest(self) -> None:
        manifest = self.read('planning/release-manifest.json')
        manifest['backlog_items_sha256'] = planlib.canonical_sha256(self.read('planning/project-backlog.json')['items'])
        self.write('planning/release-manifest.json', manifest)

    def test_blank_evidence_is_rejected_in_every_state_and_position(self):
        for state in ('proposed', 'accepted', 'superseded', 'rejected'):
            for blank in ('   ', '\t\n', '\u00a0\u2003'):
                for position in (0, 1):
                    with self.subTest(state=state, blank=blank, position=position):
                        register = self.read('planning/decision-register.json')
                        decision = register['decisions'][0]
                        decision.update(status=state, proposed_by='synthetic-proposer', proposed_on='2026-10-23',
                                        accepted_by=None, accepted_on=None)
                        if state == 'accepted':
                            decision.update(accepted_by='synthetic-reviewer', accepted_on='2026-11-04')
                        decision['evidence'] = ['https://example.invalid/unrelated-synthetic-evidence']
                        decision['evidence'].insert(position, blank)
                        self.write('planning/decision-register.json', register)
                        errors = self.run_cli(1)
                        self.assertEqual([f'{decision["id"]}: evidence[{position}] must contain non-whitespace text'], errors)

    def test_meaningful_pointers_remain_valid_without_normalization(self):
        for state in ('proposed', 'accepted', 'superseded', 'rejected'):
            for pointers in (['docs/not-created-yet.md', 'https://example.invalid/synthetic-evidence'],
                             [' \tdocs/not-created-yet.md\n', '\u2003https://example.invalid/synthetic-evidence ']):
                with self.subTest(state=state, pointers=pointers):
                    register = self.read('planning/decision-register.json')
                    decision = register['decisions'][0]
                    decision.update(status=state, proposed_by='synthetic-proposer', proposed_on='2026-10-23',
                                    accepted_by=None, accepted_on=None, evidence=pointers)
                    if state == 'accepted':
                        decision.update(accepted_by='synthetic-reviewer', accepted_on='2026-11-04')
                    self.write('planning/decision-register.json', register)
                    self.assertEqual([], self.run_cli(0))

    def test_empty_evidence_still_fails_schema_validation(self):
        for evidence in ([], [''], [None], [42]):
            with self.subTest(evidence=evidence):
                register = self.read('planning/decision-register.json')
                register['decisions'][0]['evidence'] = evidence
                self.write('planning/decision-register.json', register)
                errors = self.run_cli(1)
                self.assertTrue(any('.evidence' in error for error in errors), errors)

    def test_blank_titles_are_rejected_at_first_and_later_steps(self):
        pristine = self.read('planning/project-backlog.json')
        for task_index, sub_index in ((0, None), (-1, None), (0, 0), (-1, -1)):
            for blank in ('   ', '\t\n', '\u00a0\u2003'):
                with self.subTest(task=task_index, subtask=sub_index, blank=blank):
                    backlog = json.loads(json.dumps(pristine))
                    package = next(item for item in backlog['items'] if item['id'] == 'DATA-12.04')
                    step = package['tasks'][task_index]
                    if sub_index is not None:
                        step = step['subtasks'][sub_index]
                    step['title'] = blank
                    self.write('planning/project-backlog.json', backlog)
                    self.refresh_manifest()
                    errors = self.run_cli(1)
                    self.assertEqual([f'{step["id"]}: title must contain non-whitespace text'], errors)

    def test_meaningful_padded_titles_remain_valid_without_normalization(self):
        backlog = self.read('planning/project-backlog.json')
        for item in backlog['items']:
            for task in item['tasks']:
                for step in [task, *task['subtasks']]:
                    step['title'] = '\u2003 ' + step['title'] + '\t\n'
        self.write('planning/project-backlog.json', backlog)
        self.refresh_manifest()
        self.assertEqual([], self.run_cli(0))

    def test_missing_empty_and_wrong_type_titles_still_fail_schema(self):
        pristine = self.read('planning/project-backlog.json')
        for subtask in (False, True):
            for title in ('', None, 42):
                with self.subTest(subtask=subtask, title=title):
                    backlog = json.loads(json.dumps(pristine))
                    package = next(item for item in backlog['items'] if item['id'] == 'DATA-12.04')
                    step = package['tasks'][-1]
                    if subtask:
                        step = step['subtasks'][-1]
                    step['title'] = title
                    self.write('planning/project-backlog.json', backlog)
                    self.refresh_manifest()
                    errors = self.run_cli(1)
                    self.assertTrue(any('.title' in error for error in errors), errors)
            del step['title']
            self.write('planning/project-backlog.json', backlog)
            self.refresh_manifest()
            errors = self.run_cli(1)
            self.assertTrue(any('title' in error for error in errors), errors)
