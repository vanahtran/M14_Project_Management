import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/validate_pilot_input.py"
VALID = {
    "record_id": "A01-BASE01",
    "phase": "Baseline",
    "participant_id": "A01",
    "question_id": "Q_BASE_01",
    "answer": "A",
    "is_correct": "1",
    "cohort": "agent-demo",
}


def run_validator(tmp_path, rows, *extra, cohort="agent-demo"):
    log = tmp_path / "fixture.json"
    log.write_text(json.dumps(rows), encoding="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(log), "--cohort", cohort, *extra],
        capture_output=True,
        text=True,
        check=False,
    )


def test_valid_demo_and_fingerprint(tmp_path):
    pilot = {
        **VALID,
        "record_id": "A01-PILOT01",
        "phase": "Pilot",
        "question_id": "Q_PILOT_01",
        "reused": "yes",
        "task_id": "task-1",
        "revision_id": "1",
        "demo_event_id": "17",
    }
    result = run_validator(tmp_path, [VALID, pilot])
    assert result.returncode == 0, result.stderr
    parsed = json.loads(result.stdout)
    assert parsed["summary"]["baseline"]["graded"] == 1
    assert parsed["summary"]["pilot"]["timed"] == 0
    assert parsed["summary"]["unique_reuse_keys"] == 1
    assert set(parsed["hashes"]) == {"questions", "gold", "protocol"}
    bad = tmp_path / "bad-lock.json"
    bad.write_text(json.dumps({"hashes": {}}), encoding="utf-8")
    assert run_validator(tmp_path, [VALID], "--manifest", str(bad)).returncode == 2


@pytest.mark.parametrize(
    "change",
    [
        {"duration": "0"},
        {"duration": "Inf"},
        {"duration": "NaN"},
        {"question_id": ""},
        {"participant_id": ""},
        {"is_correct": "0"},
        {"phase": "Pilot"},
        {"cohort": "human"},
        {"reused": "yes", "task_id": "lower", "revision_id": "1", "demo_event_id": "4"},
    ],
)
def test_invalid_rows_do_not_produce_a_summary(tmp_path, change):
    result = run_validator(tmp_path, [{**VALID, **change}])
    assert result.returncode == 1
    assert json.loads(result.stdout)["summary"] == {}


@pytest.mark.parametrize("copy", [VALID, {**VALID, "record_id": "another"}])
def test_duplicate_rows_rejected(tmp_path, copy):
    result = run_validator(tmp_path, [VALID, copy])
    assert result.returncode == 1
    assert any(
        "Trùng" in msg or "trùng" in msg for msg in json.loads(result.stdout)["errors"]
    )


def test_human_requires_a_matching_manifest_and_rejects_demo(tmp_path):
    demo = run_validator(tmp_path, [VALID])
    manifest = tmp_path / "lock.json"
    manifest.write_text(
        json.dumps({"hashes": json.loads(demo.stdout)["hashes"]}), encoding="utf-8"
    )
    human = {**VALID, "participant_id": "P01", "cohort": "human", "duration": "9"}
    missing = run_validator(tmp_path, [human], cohort="human")
    assert missing.returncode == 2
    accepted = run_validator(
        tmp_path, [human], "--manifest", str(manifest), cohort="human"
    )
    assert accepted.returncode == 0, accepted.stderr
    mismatch = run_validator(
        tmp_path, [VALID], "--manifest", str(manifest), cohort="human"
    )
    assert mismatch.returncode == 1
