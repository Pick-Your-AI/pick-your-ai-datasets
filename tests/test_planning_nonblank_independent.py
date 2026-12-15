"""Independent #96 CLI regressions using disposable synthetic planning edits."""
import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import planlib  # noqa: E402


class IndependentPlanningTitleTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='independent-planning-title-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        for directory in ('planning', 'schemas', 'docs'):
            shutil.copytree(ROOT / directory, self.root / directory)
        self.backlog_path = self.root / 'planning/project-backlog.json'
        self.manifest_path = self.root / 'planning/release-manifest.json'
        self.original = json.loads(self.backlog_path.read_text(encoding='utf-8'))
        self.item_index = next(
            index for index, item in enumerate(self.original['items'])
            if len(item['tasks']) > 1 and len(item['tasks'][-1]['subtasks']) > 1
        )

    def run_planning_cli(self, backlog):
        manifest = json.loads(self.manifest_path.read_text(encoding='utf-8'))
        manifest['backlog_items_sha256'] = planlib.canonical_sha256(backlog['items'])
        self.backlog_path.write_text(json.dumps(backlog, ensure_ascii=False), encoding='utf-8')
        self.manifest_path.write_text(json.dumps(manifest), encoding='utf-8')
        before = {path: path.read_bytes() for path in (self.backlog_path, self.manifest_path)}
        result = subprocess.run(
            [sys.executable, str(ROOT / 'scripts/validate_plan.py'), '--root', str(self.root)],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual({path: path.read_bytes() for path in before}, before)
        return result

    def test_padded_meaningful_later_titles_remain_valid_and_unchanged(self):
        backlog = copy.deepcopy(self.original)
        task = backlog['items'][self.item_index]['tasks'][-1]
        task['title'] = ' \tSynthetic later task\n '
        task['subtasks'][-1]['title'] = '\u2003Synthetic later subtask\u00a0'

        result = self.run_planning_cli(backlog)

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(json.loads(result.stdout)['status'], 'passed')

    def test_later_whitespace_steps_fail_with_local_sanitized_diagnostics(self):
        sentinel = 'SYNTHETIC_UNRELATED_DIAGNOSTIC_SENTINEL'
        for nested in (False, True):
            backlog = copy.deepcopy(self.original)
            item = backlog['items'][self.item_index]
            item['title'] = sentinel
            task_index = len(item['tasks']) - 1
            task = item['tasks'][task_index]
            location = f'$.items[{self.item_index}].tasks[{task_index}]'
            target = task
            if nested:
                subtask_index = len(task['subtasks']) - 1
                target = task['subtasks'][subtask_index]
                location += f'.subtasks[{subtask_index}]'
            target['title'] = ' \t\n\u00a0\u2003 '

            with self.subTest(step=target['id']):
                result = self.run_planning_cli(backlog)

                self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
                document = json.loads(result.stdout)
                self.assertEqual(document['status'], 'failed')
                self.assertTrue(any(
                    (target['id'] in error or location in error) and 'title' in error.casefold()
                    for error in document['errors']
                ), document['errors'])
                self.assertNotIn(sentinel, result.stdout + result.stderr)
