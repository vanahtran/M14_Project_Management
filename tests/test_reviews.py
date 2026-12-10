"""T10 pre-work - tests for the pure review workflow planner.

Các test này không cần FastAPI, database hay session thật. Chúng khóa state
machine và mã lỗi để route T10 chỉ còn việc nạp dữ liệu, gọi service và ghi
transaction khi T09 bàn giao model/auth.
"""

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from backend.services.review_service import (  # noqa: E402
    ACTION_APPROVE,
    ACTION_REJECT,
    ACTION_REQUEST_INFO,
    ERR_FORBIDDEN,
    ERR_INVALID_STATE,
    ERR_NOT_READY,
    ERR_REVISION_CONFLICT,
    ERR_VALIDATION,
    ERR_VERSION_CONFLICT,
    ROLE_REVIEWER,
    STATUS_NEEDS_INFO,
    STATUS_OPEN,
    STATUS_REJECTED,
    STATUS_RESOLVED,
    Actor,
    CaseState,
    DecisionRevisionRef,
    ReviewError,
    ReviewRequest,
    plan_review,
)

REVIEWER = Actor(id=2, role=ROLE_REVIEWER)
OTHER_REVIEWER = Actor(id=3, role=ROLE_REVIEWER)
ANNOTATOR = Actor(id=4, role="annotator")


def make_case(**overrides):
    values = {
        "id": 101,
        "status": STATUS_OPEN,
        "row_version": 2,
        "created_by": 7,
        "attachment_count": 2,
        "has_real_cvat_link": True,
    }
    values.update(overrides)
    return CaseState(**values)


def make_request(**overrides):
    values = {
        "expected_version": 2,
        "action": ACTION_APPROVE,
        "reason": "Đủ thông tin để gán nhãn theo guideline.",
        "decision_text": "Áp dụng quy tắc R01 cho tình huống này.",
        "guideline_ref": "R01",
    }
    values.update(overrides)
    return ReviewRequest(**values)


def make_non_decision_request(action, **overrides):
    values = {
        "expected_version": 2,
        "action": action,
        "reason": "Cần bổ sung thông tin trước khi quyết định.",
    }
    values.update(overrides)
    return ReviewRequest(**values)


class ReviewPlannerTests(unittest.TestCase):
    def assert_review_error(self, code, http_status, func, *args, **kwargs):
        with self.assertRaises(ReviewError) as ctx:
            func(*args, **kwargs)
        self.assertEqual(code, ctx.exception.code)
        self.assertEqual(http_status, ctx.exception.http_status)
        self.assertTrue(ctx.exception.message)

    def test_first_approve_creates_revision_one(self):
        plan = plan_review(make_case(), REVIEWER, make_request())

        self.assertEqual(STATUS_OPEN, plan.from_status)
        self.assertEqual(STATUS_RESOLVED, plan.to_status)
        self.assertEqual(3, plan.next_row_version)
        self.assertTrue(plan.first_decision)
        self.assertTrue(plan.creates_revision)
        self.assertTrue(plan.sets_first_decided_at)
        self.assertEqual(ACTION_APPROVE, plan.review_event.action)
        self.assertEqual(2, plan.review_event.actor_id)
        self.assertEqual(STATUS_OPEN, plan.review_event.from_status)
        self.assertEqual(STATUS_RESOLVED, plan.review_event.to_status)
        self.assertIsNone(plan.change_reason)

        revision = plan.decision_revision
        self.assertIsNotNone(revision)
        self.assertEqual(1, revision.revision_no)
        self.assertEqual("R01", revision.guideline_ref)
        self.assertIsNone(revision.supersedes_revision_id)
        self.assertEqual(plan.review_event.reason, revision.rationale)

    def test_first_approve_requires_at_least_one_attachment(self):
        self.assert_review_error(
            ERR_NOT_READY,
            422,
            plan_review,
            make_case(attachment_count=0),
            REVIEWER,
            make_request(),
        )

    def test_first_approve_requires_real_cvat_link(self):
        self.assert_review_error(
            ERR_NOT_READY,
            422,
            plan_review,
            make_case(has_real_cvat_link=False),
            REVIEWER,
            make_request(),
        )

    def test_only_reviewer_role_can_review(self):
        self.assert_review_error(
            ERR_FORBIDDEN,
            403,
            plan_review,
            make_case(),
            ANNOTATOR,
            make_request(),
        )

    def test_creator_cannot_review_own_case(self):
        self.assert_review_error(
            ERR_FORBIDDEN,
            403,
            plan_review,
            make_case(created_by=REVIEWER.id),
            REVIEWER,
            make_request(),
        )

    def test_stale_expected_version_is_conflict(self):
        self.assert_review_error(
            ERR_VERSION_CONFLICT,
            409,
            plan_review,
            make_case(row_version=5),
            REVIEWER,
            make_request(expected_version=4),
        )

    def test_request_info_moves_open_to_needs_info_without_revision(self):
        plan = plan_review(
            make_case(), REVIEWER, make_non_decision_request(ACTION_REQUEST_INFO)
        )

        self.assertEqual(STATUS_NEEDS_INFO, plan.to_status)
        self.assertEqual(3, plan.next_row_version)
        self.assertFalse(plan.creates_revision)
        self.assertFalse(plan.first_decision)
        self.assertIsNone(plan.decision_revision)
        self.assertIsNone(plan.change_reason)
        self.assertEqual(ACTION_REQUEST_INFO, plan.review_event.action)

    def test_request_info_only_allowed_from_open(self):
        for status in (STATUS_NEEDS_INFO, STATUS_RESOLVED, STATUS_REJECTED):
            with self.subTest(status=status):
                self.assert_review_error(
                    ERR_INVALID_STATE,
                    409,
                    plan_review,
                    make_case(status=status),
                    REVIEWER,
                    make_non_decision_request(ACTION_REQUEST_INFO),
                )

    def test_request_info_rejects_decision_fields(self):
        for field in (
            "decision_text",
            "guideline_ref",
            "supersedes_revision_id",
            "change_reason",
        ):
            with self.subTest(field=field):
                request = make_non_decision_request(
                    ACTION_REQUEST_INFO, **{field: "provided"}
                )
                self.assert_review_error(
                    ERR_VALIDATION,
                    422,
                    plan_review,
                    make_case(),
                    REVIEWER,
                    request,
                )

    def test_reject_allowed_from_open_and_needs_info(self):
        for status in (STATUS_OPEN, STATUS_NEEDS_INFO):
            with self.subTest(status=status):
                plan = plan_review(
                    make_case(status=status),
                    REVIEWER,
                    make_non_decision_request(ACTION_REJECT),
                )

                self.assertEqual(STATUS_REJECTED, plan.to_status)
                self.assertFalse(plan.creates_revision)
                self.assertIsNone(plan.decision_revision)
                self.assertIsNone(plan.change_reason)
                self.assertEqual(status, plan.review_event.from_status)

    def test_reject_is_not_allowed_from_resolved_or_rejected(self):
        for status in (STATUS_RESOLVED, STATUS_REJECTED):
            with self.subTest(status=status):
                self.assert_review_error(
                    ERR_INVALID_STATE,
                    409,
                    plan_review,
                    make_case(status=status),
                    REVIEWER,
                    make_non_decision_request(ACTION_REJECT),
                )

    def test_reject_rejects_decision_fields(self):
        for field in (
            "decision_text",
            "guideline_ref",
            "supersedes_revision_id",
            "change_reason",
        ):
            with self.subTest(field=field):
                request = make_non_decision_request(
                    ACTION_REJECT, **{field: "provided"}
                )
                self.assert_review_error(
                    ERR_VALIDATION,
                    422,
                    plan_review,
                    make_case(),
                    REVIEWER,
                    request,
                )

    def test_approve_first_time_is_not_allowed_from_needs_info(self):
        self.assert_review_error(
            ERR_INVALID_STATE,
            409,
            plan_review,
            make_case(status=STATUS_NEEDS_INFO),
            REVIEWER,
            make_request(),
        )

    def test_approve_update_creates_next_revision(self):
        latest = DecisionRevisionRef(id=201, revision_no=1)
        plan = plan_review(
            make_case(status=STATUS_RESOLVED, row_version=3),
            REVIEWER,
            make_request(
                expected_version=3,
                reason="  Bổ sung quy tắc mới.  ",
                supersedes_revision_id=201,
                change_reason="  Cập nhật theo guideline mới.  ",
            ),
            latest,
        )

        self.assertEqual(STATUS_RESOLVED, plan.to_status)
        self.assertEqual(4, plan.next_row_version)
        self.assertFalse(plan.first_decision)
        self.assertEqual("Cập nhật theo guideline mới.", plan.change_reason)
        self.assertEqual("Bổ sung quy tắc mới.", plan.review_event.reason)

        revision = plan.decision_revision
        self.assertIsNotNone(revision)
        self.assertEqual(2, revision.revision_no)
        self.assertEqual(201, revision.supersedes_revision_id)
        self.assertEqual("Bổ sung quy tắc mới.", revision.rationale)

    def test_approve_update_requires_latest_revision(self):
        self.assert_review_error(
            ERR_INVALID_STATE,
            409,
            plan_review,
            make_case(status=STATUS_RESOLVED),
            REVIEWER,
            make_request(
                supersedes_revision_id=201,
                change_reason="Cập nhật.",
            ),
        )

    def test_approve_update_requires_matching_supersedes(self):
        latest = DecisionRevisionRef(id=201, revision_no=1)

        self.assert_review_error(
            ERR_REVISION_CONFLICT,
            409,
            plan_review,
            make_case(status=STATUS_RESOLVED),
            REVIEWER,
            make_request(change_reason="Cập nhật."),
            latest,
        )
        self.assert_review_error(
            ERR_REVISION_CONFLICT,
            409,
            plan_review,
            make_case(status=STATUS_RESOLVED),
            REVIEWER,
            make_request(
                supersedes_revision_id=999,
                change_reason="Cập nhật.",
            ),
            latest,
        )

    def test_approve_update_requires_change_reason(self):
        latest = DecisionRevisionRef(id=201, revision_no=1)
        self.assert_review_error(
            ERR_VALIDATION,
            422,
            plan_review,
            make_case(status=STATUS_RESOLVED),
            REVIEWER,
            make_request(supersedes_revision_id=201),
            latest,
        )

    def test_open_case_cannot_have_latest_revision(self):
        self.assert_review_error(
            ERR_INVALID_STATE,
            409,
            plan_review,
            make_case(),
            REVIEWER,
            make_request(),
            DecisionRevisionRef(id=201, revision_no=1),
        )

    def test_first_approve_rejects_update_only_fields(self):
        for field, value in (
            ("supersedes_revision_id", 201),
            ("change_reason", "Lý do thay đổi."),
        ):
            with self.subTest(field=field):
                self.assert_review_error(
                    ERR_VALIDATION,
                    422,
                    plan_review,
                    make_case(),
                    REVIEWER,
                    make_request(**{field: value}),
                )

    def test_reason_is_required_and_trimmed(self):
        self.assert_review_error(
            ERR_VALIDATION,
            422,
            plan_review,
            make_case(),
            REVIEWER,
            make_request(reason="   "),
        )

        plan = plan_review(
            make_case(),
            REVIEWER,
            make_request(reason="  Lý do có khoảng trắng.  "),
        )
        self.assertEqual("Lý do có khoảng trắng.", plan.review_event.reason)

    def test_decision_text_and_guideline_ref_are_required_and_bounded(self):
        cases = (
            make_request(decision_text="   "),
            make_request(guideline_ref="   "),
            make_request(decision_text="a" * 20_001),
            make_request(guideline_ref="a" * 501),
        )

        for request in cases:
            with self.subTest(request=request):
                self.assert_review_error(
                    ERR_VALIDATION,
                    422,
                    plan_review,
                    make_case(),
                    REVIEWER,
                    request,
                )

    def test_unknown_action_is_validation_error(self):
        self.assert_review_error(
            ERR_VALIDATION,
            422,
            plan_review,
            make_case(),
            REVIEWER,
            make_non_decision_request("delete"),
        )

    def test_expected_version_must_be_positive_integer(self):
        for value in (0, -1, True, "2", None):
            with self.subTest(value=value):
                self.assert_review_error(
                    ERR_VALIDATION,
                    422,
                    plan_review,
                    make_case(),
                    REVIEWER,
                    make_request(expected_version=value),
                )

    def test_other_reviewer_is_allowed(self):
        plan = plan_review(make_case(), OTHER_REVIEWER, make_request())
        self.assertEqual(STATUS_RESOLVED, plan.to_status)


if __name__ == "__main__":
    unittest.main()
