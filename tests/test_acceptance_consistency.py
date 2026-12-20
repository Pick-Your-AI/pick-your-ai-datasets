"""Offline synthetic acceptance regressions through the public validators and CLIs."""
import copy
import datetime as dt
import json
import subprocess
import sys

from test_catalog import CatalogTestCase, ROOT
from test_plan import PlanTestCase


class RecordAcceptanceTests(CatalogTestCase):
    def publication_result(self, record):
        self.put('synthetic-control.json', record)
        return subprocess.run(
            [sys.executable, str(ROOT / 'scripts/validate_catalog.py'), '--root', str(self.root), '--publication'],
            capture_output=True, text=True, check=False,
        )

    def test_normalized_self_review_is_rejected(self):
        record = self.eligible()
        record['reviews'][0]['reviewer'] = ' @' + record['proposed_by'].upper() + ' '
        self.assertEqual(self.publication_result(record).returncode, 1)

    def test_blank_or_automation_reviewer_is_rejected(self):
        for reviewer in ('  ', '@', '@GitHub-Actions', 'review-agent', 'dependabot[bot]'):
            with self.subTest(reviewer=reviewer):
                record = self.eligible()
                record['reviews'][0]['reviewer'] = reviewer
                self.assertEqual(self.publication_result(record).returncode, 1)

    def test_blank_proposer_is_rejected(self):
        record = self.eligible()
        record['proposed_by'] = '  '
        self.assertEqual(self.publication_result(record).returncode, 1)

    def test_future_review_is_rejected(self):
        record = self.eligible()
        record['reviews'][0]['reviewed_on'] = (dt.date.today() + dt.timedelta(days=1)).isoformat()
        self.assertEqual(self.publication_result(record).returncode, 1)

    def test_rights_change_request_needs_a_dated_acceptance_to_clear_it(self):
        record = self.eligible()
        rights = record['reviews'][0]
        record['reviews'].extend([
            dict(rights, decision='changes_requested', reviewed_on='2026-10-24'),
            dict(rights, reviewer='another-human', reviewed_on='2026-10-26'),
        ])
        # Python infers Monday, October 26 for the week alone.
        for value in ('2026-W44', '2026-W44-1', '20261026'):
            with self.subTest(value=value):
                record['reviews'][-1]['reviewed_on'] = value
                result = self.publication_result(record)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn('reviews[4].reviewed_on', result.stdout)
        record['reviews'][-1]['reviewed_on'] = '2026-10-26'
        self.assertEqual(self.publication_result(record).returncode, 0)

    def test_latest_change_request_blocks_in_both_history_orders(self):
        for reverse in (False, True):
            with self.subTest(reverse=reverse):
                record = self.eligible()
                event = dict(record['reviews'][0], decision='changes_requested', reviewed_on='2026-10-24')
                record['reviews'].append(event)
                if reverse:
                    record['reviews'].reverse()
                self.assertEqual(self.publication_result(record).returncode, 1)

    def test_same_day_conflict_blocks_in_both_history_orders(self):
        for reverse in (False, True):
            with self.subTest(reverse=reverse):
                record = self.eligible()
                record['reviews'].append(dict(record['reviews'][0], decision='changes_requested'))
                if reverse:
                    record['reviews'].reverse()
                self.assertEqual(self.publication_result(record).returncode, 1)

    def test_later_independent_acceptance_restores_the_role(self):
        record = self.eligible()
        record['reviews'].extend([
            dict(record['reviews'][0], decision='changes_requested', reviewed_on='2026-10-24'),
            dict(record['reviews'][0], reviewed_on='2026-10-25', reviewer='another-human'),
        ])
        original = copy.deepcopy(record)
        self.assertEqual(self.publication_result(record).returncode, 0)
        saved = json.loads((self.root / 'catalog/proposals/synthetic-control.json').read_text())
        self.assertEqual(saved, original)

    def test_known_person_name_controls_remain_valid(self):
        for reviewer in ('robot-enthusiast', 'abot', ' @Independent-Person '):
            with self.subTest(reviewer=reviewer):
                record = self.eligible()
                record['reviews'][0]['reviewer'] = reviewer
                self.assertEqual(self.publication_result(record).returncode, 0)


class DecisionAcceptanceTests(PlanTestCase):
    def decision_result(self, **changes):
        register = self.read('planning/decision-register.json')
        register['decisions'][0].update(status='accepted', accepted_by='independent-person', accepted_on='2026-11-04')
        register['decisions'][0].update(changes)
        self.write('planning/decision-register.json', register)
        return subprocess.run(
            [sys.executable, str(ROOT / 'scripts/validate_plan.py'), '--root', str(self.root)],
            capture_output=True, text=True, check=False,
        )

    def test_normalized_self_acceptance_is_rejected(self):
        proposer = self.read('planning/decision-register.json')['decisions'][0]['proposed_by']
        self.assertEqual(self.decision_result(accepted_by=' @' + proposer.upper() + ' ').returncode, 1)

    def test_blank_acceptor_or_proposer_is_rejected(self):
        for changes in ({'accepted_by': ' '}, {'accepted_by': '@'}, {'proposed_by': ' '}):
            with self.subTest(changes=changes):
                self.assertEqual(self.decision_result(**changes).returncode, 1)

    def test_at_prefixed_automation_is_rejected(self):
        self.assertEqual(self.decision_result(accepted_by=' @Review-Agent ').returncode, 1)

    def test_decision_acceptance_requires_a_calendar_date(self):
        result = self.decision_result(accepted_on='2026-W45')
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn('accepted_on', result.stdout)
        self.assertEqual(self.decision_result(accepted_on='2026-11-04').returncode, 0)

    def test_acceptance_before_proposal_is_rejected(self):
        self.assertEqual(self.decision_result(accepted_on='2000-01-01').returncode, 1)

    def test_future_acceptance_is_rejected(self):
        future = (dt.date.today() + dt.timedelta(days=1)).isoformat()
        self.assertEqual(self.decision_result(accepted_on=future).returncode, 1)

    def test_partial_historical_acceptance_is_rejected(self):
        self.assertEqual(self.decision_result(status='superseded', accepted_on=None).returncode, 1)

    def test_valid_acceptance_and_historical_controls(self):
        for status in ('accepted', 'superseded'):
            with self.subTest(status=status):
                self.assertEqual(self.decision_result(status=status, accepted_by=' @Robot-Enthusiast ').returncode, 0)
