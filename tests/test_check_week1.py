"""Guard against misleading readiness results in the lead's audit tool."""
import importlib.util
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location('check_week1', Path(__file__).resolve().parents[1] / 'scripts/check_week1.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class PlanAuditTests(unittest.TestCase):
    def test_parse_current_plan(self):
        text = (Path(__file__).resolve().parents[1] / 'CONG_VIEC.md').read_text()
        tasks = module.parse_plan(text)
        self.assertEqual(33, len(tasks))
        self.assertEqual(13, sum(t['week'] == 1 for t in tasks))
        self.assertEqual([], module.validate_plan(tasks))

    def test_reject_self_review_unknown_dependency_and_cycle(self):
        tasks = [dict(id='T01', owner='A', reviewer='A', week=1, dependencies=['T02', 'T99']),
                 dict(id='T02', owner='B', reviewer='A', week=1, dependencies=['T01'])]
        errors = module.validate_plan(tasks)
        self.assertTrue(any('trùng nhau' in e for e in errors))
        self.assertTrue(any('T99' in e for e in errors))
        self.assertTrue(any('vòng lặp' in e for e in errors))

    def test_self_review_exception_requires_explicit_named_policy(self):
        template = ('## T01 — Example\n'
                    '- **Owner:** {name}. **Reviewer:** {name}.\n'
                    '- **Kế hoạch:** tuần 1. **Phụ thuộc:** Không có.\n')
        policy = '<!-- m14-review-policy: final-reviewer=Trần Anh Văn; allow-own-tasks=true -->\n'
        self.assertTrue(module.validate_plan(module.parse_plan(template.format(name=module.VAN))))
        self.assertEqual([], module.validate_plan(module.parse_plan(policy + template.format(name=module.VAN))))
        self.assertTrue(module.validate_plan(module.parse_plan(policy + template.format(name='Người khác'))))

    def test_missing_metadata_or_unreadable_task_format(self):
        tasks = module.parse_plan('## T01 — Example\nNo metadata\n')
        self.assertTrue(module.validate_plan(tasks))
        self.assertTrue(module.validate_plan([]))

    def test_empty_files_and_directories_are_not_deliverables(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'empty.txt').touch()
            (root / 'images').mkdir()
            (root / 'images/.gitkeep').touch()
            self.assertFalse(module.available(root, 'empty.txt'))
            self.assertFalse(module.available(root, 'images/'))
            (root / 'images/example.svg').write_text('<svg/>')
            self.assertTrue(module.available(root, 'images/'))

    def test_files_present_never_imply_acceptance(self):
        root = Path(__file__).resolve().parents[1]
        result = module.audit(root)
        self.assertTrue(all(t['acceptance'] == 'not_assessed' for t in result['week1']))
        self.assertTrue(next(t for t in result['week1'] if t['id'] == 'T02')['external_evidence'])

    def test_missing_empty_and_present_reports_remain_unassessed(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            reports = Path(tmp)
            result = module.audit(root, reports)
            t02 = next(t for t in result['week1'] if t['id'] == 'T02')
            self.assertEqual(['bao-cao-M14-03-12-2026.md'], t02['reports_missing'])
            (reports / 'bao-cao-M14-03-12-2026.md').touch()
            result = module.audit(root, reports)
            self.assertTrue(next(t for t in result['week1'] if t['id'] == 'T02')['reports_missing'])
            (reports / 'bao-cao-M14-03-12-2026.md').write_text('Historical report')
            result = module.audit(root, reports)
            t02 = next(t for t in result['week1'] if t['id'] == 'T02')
            self.assertEqual([], t02['reports_missing'])
            self.assertEqual(['bao-cao-M14-03-12-2026.md'], t02['reports_present'])
            self.assertEqual('not_assessed', t02['acceptance'])

    def test_van_scope_separates_ownership_and_review(self):
        result = module.audit(Path(__file__).resolve().parents[1])
        self.assertEqual(['T01', 'T02', 'T03', 'T13'], result['van_owned_tasks'])
        self.assertEqual(['T04', 'T05', 'T06', 'T07', 'T08', 'T09', 'T10', 'T11', 'T12'], result['van_review_tasks'])
        self.assertEqual(13, len(result['van_final_review_tasks']))
        self.assertTrue(set(result['van_owned_tasks']).isdisjoint(result['van_review_tasks']))


if __name__ == '__main__':
    unittest.main()
