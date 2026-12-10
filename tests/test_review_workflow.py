"""Transaction contract tests with an in-memory adapter, not T09 integration."""
from contextlib import contextmanager
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from backend.services.review_service import Actor, CaseState, ReviewRequest, ReviewError
from backend.services.review_workflow import (
    execute_review, get_review_history, resubmit_case, ReviewCaseNotFound,
)


class Repository:
    def __init__(self):
        self.case = CaseState(1, "open", 1, 1, 1, True)
        self.writes = []
        self.conflict = False
        self.fail_audit = False

    @contextmanager
    def transaction(self):
        before = list(self.writes)
        try:
            yield
        except Exception:
            self.writes = before
            raise

    def load_case(self, case_id):
        return self.case if case_id == 1 else None

    def latest_revision(self, case_id):
        return None

    def compare_and_update_case(self, case_id, expected_version, plan, at):
        if self.conflict:
            return False
        self.writes.append("case")
        return True

    def insert_event(self, plan, at):
        self.writes.append("event")
        return {"id": 7, "actor_id": plan.review_event.actor_id}

    def insert_revision(self, plan, event, at):
        self.writes.append("revision")
        return {"id": 8, "review_event_id": event["id"]}

    def insert_audit(self, plan, event, at):
        if self.fail_audit:
            raise RuntimeError("audit failed")
        self.writes.append("audit")

    def resubmit_ready(self, case_id):
        return self.case.attachment_count > 0

    def compare_and_resubmit(self, case_id, expected_version, at):
        if self.conflict:
            return False
        self.writes.append("resubmit")
        self.case = replace(self.case, status="open", row_version=expected_version + 1)
        return True

    def insert_resubmit_audit(self, case_id, actor_id, at):
        self.writes.append("resubmit_audit")

    def case_detail(self, case_id, actor):
        return {"id": case_id, "status": self.case.status, "row_version": self.case.row_version}

    def history(self, case_id, page, page_size):
        return ([{"review": {"id": 7}, "decision_revision": None}], 1)


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.repo = Repository()
        self.actor = Actor(2, "reviewer")
        self.request = ReviewRequest(1, "approve", "reason", "decision", "R01")
        self.now = datetime.now(timezone.utc)

    def run_review(self):
        return execute_review(self.repo, 1, self.actor, self.request, now=self.now)

    def test_approve_writes_event_revision_and_audit(self):
        result = self.run_review()
        self.assertEqual(["case", "event", "revision", "audit"], self.repo.writes)
        self.assertEqual("resolved", result.case_status)
        self.assertEqual(2, result.row_version)

    def test_non_decision_does_not_insert_revision(self):
        self.request = ReviewRequest(1, "reject", "reason")
        result = self.run_review()
        self.assertIsNone(result.decision_revision)
        self.assertEqual(["case", "event", "audit"], self.repo.writes)

    def test_cas_conflict_and_audit_error_roll_back(self):
        self.repo.conflict = True
        with self.assertRaises(ReviewError) as error:
            self.run_review()
        self.assertEqual("VERSION_CONFLICT", error.exception.code)
        self.assertEqual([], self.repo.writes)
        self.repo.conflict = False
        self.repo.fail_audit = True
        with self.assertRaises(RuntimeError):
            self.run_review()
        self.assertEqual([], self.repo.writes)

    def test_missing_case_and_forbidden_do_not_write(self):
        with self.assertRaises(ReviewCaseNotFound):
            execute_review(self.repo, 10, self.actor, self.request, now=self.now)
        self.actor = Actor(1, "reviewer")
        with self.assertRaises(ReviewError):
            self.run_review()
        self.assertEqual([], self.repo.writes)

    def test_resubmit_owner_and_history(self):
        self.repo.case = replace(self.repo.case, status="needs_info")
        result = resubmit_case(self.repo, 1, Actor(1, "annotator"), 1, now=self.now)
        self.assertEqual(("open", 2), (result["status"], result["row_version"]))
        self.assertEqual(["resubmit", "resubmit_audit"], self.repo.writes)
        self.assertEqual(1, get_review_history(self.repo, 1, page=1, page_size=20)["total"])

    def test_resubmit_rejects_non_owner_stale_missing_image_and_race(self):
        self.repo.case = replace(self.repo.case, status="needs_info")
        for actor, version, code in (
            (Actor(2, "reviewer"), 1, "FORBIDDEN"),
            (Actor(1, "annotator"), 2, "VERSION_CONFLICT"),
        ):
            with self.subTest(code=code), self.assertRaises(ReviewError) as error:
                resubmit_case(self.repo, 1, actor, version, now=self.now)
            self.assertEqual(code, error.exception.code)
        self.repo.case = replace(self.repo.case, attachment_count=0)
        with self.assertRaises(ReviewError) as error:
            resubmit_case(self.repo, 1, Actor(1, "annotator"), 1, now=self.now)
        self.assertEqual("NOT_READY", error.exception.code)
        self.repo.case = replace(self.repo.case, attachment_count=1)
        self.repo.conflict = True
        with self.assertRaises(ReviewError) as error:
            resubmit_case(self.repo, 1, Actor(1, "annotator"), 1, now=self.now)
        self.assertEqual("VERSION_CONFLICT", error.exception.code)
