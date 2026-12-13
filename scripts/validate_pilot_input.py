"""Validate one T29 cohort before feeding its log to analyze_pilot.py."""

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from analyze_pilot import load_rows

ROOT = Path(__file__).resolve().parents[1]
PHASES = {"baseline": "baseline_set", "pilot": "pilot_set"}
BUNDLE = {
    "questions": "data/pilot/questions.json",
    "gold": "data/pilot/gold_answers.json",
    "protocol": "docs/PILOT_PROTOCOL.md",
}
YES = {"yes", "1", "true", "y", "có", "co"}
NO = {"no", "0", "false", "n", "không", "khong"}


def field(row, *keys):
    for key in keys:
        value = row.get(key)
        if value is not None and str(value).strip():
            return str(value).strip()
    return ""


def bundle(root):
    contents = {
        name: (root / relative).read_bytes() for name, relative in BUNDLE.items()
    }
    hashes = {name: hashlib.sha256(data).hexdigest() for name, data in contents.items()}
    questions = json.loads(contents["questions"])
    gold = json.loads(contents["gold"])["answers"]
    mapping = {}
    for phase, key in PHASES.items():
        for question in questions[key]:
            qid = question["question_id"]
            options = {option.split(".", 1)[0] for option in question["options"]}
            if qid in mapping or gold.get(qid, {}).get("correct_option") not in options:
                raise ValueError(f"Mã câu trùng hoặc đáp án không khớp đề: {qid}")
            mapping[qid] = (phase, options)
    if set(gold) != set(mapping):
        raise ValueError("Mã câu trong đề và đáp án khóa không khớp.")
    return hashes, mapping, gold


def positive_integer(value):
    return bool(re.fullmatch(r"[1-9][0-9]{0,14}", value))


def validate(rows, cohort, mapping, gold):
    errors = []
    ids = set()
    attempts = set()
    participants = {phase: set() for phase in PHASES}
    counts = {phase: Counter() for phase in PHASES}
    reuse_keys = set()
    if not rows:
        return ["Log chưa có lượt."], {}

    for index, row in enumerate(rows, start=1):

        def error(message, line=index):
            errors.append(f"Lượt {line}: {message}")

        if not isinstance(row, dict) or None in row:
            error("Dòng có cấu trúc sai.")
            continue
        rid = field(row, "ID lượt", "attempt_id", "record_id")
        pid = field(row, "Mã người", "participant_id", "user_code").casefold()
        phase = field(row, "Giai đoạn", "phase").casefold()
        qid = field(row, "Mã câu hỏi", "question_id", "question_key")
        source = field(row, "Nguồn dữ liệu", "cohort", "data_kind").casefold()
        if (cohort == "agent-demo" and source != "agent-demo") or (
            cohort == "human"
            and (
                source not in {"", "human", "pilot"}
                or not re.fullmatch(r"p[0-9]{2,}", pid)
                or pid == "p00"
            )
        ):
            error("Nguồn dữ liệu hoặc mã người không khớp cohort.")
        if not pid:
            error("Thiếu mã người.")
        if not rid or rid.casefold() in ids:
            error("Thiếu hoặc trùng ID lượt.")
        ids.add(rid.casefold())
        if qid not in mapping or mapping[qid][0] != phase:
            error("Mã câu hỏi không khớp giai đoạn đã khóa.")
            continue
        if (pid, qid) in attempts:
            error("Trùng lượt cho cùng người và câu.")
        attempts.add((pid, qid))

        seconds = field(row, "Thời gian (giây)", "duration_sec", "duration")
        answer = field(row, "Câu trả lời", "answer", "answer_text").upper()
        grade = field(row, "Đúng (1/0)", "is_correct", "correct")
        reason = field(row, "Lỗi / câu hỏi thêm", "exclusion_reason", "note")
        reuse = field(row, "Có reuse?", "reused", "is_reuse").casefold()
        task = field(row, "Task áp dụng", "task_id", "target_task_key")
        revision = field(row, "Decision revision", "decision_revision", "revision_id")
        scene = field(row, "Scene key", "scene_key")
        linked_attempt = field(row, "Attempt ID", "linked_attempt_id")
        demo_event = field(row, "ID event demo", "demo_event_id")

        if seconds and not positive_integer(seconds):
            error("Thời gian cần là số nguyên dương theo protocol.")
        if answer and answer not in mapping[qid][1]:
            error("Đáp án không thuộc tập lựa chọn của câu.")
        if not answer and (not reason or grade or seconds or reuse in YES):
            error("Lượt thiếu đáp án cần ghi lý do và để trống điểm, thời gian, reuse.")
        if cohort == "human" and answer and not seconds and not reason:
            error("Lượt thiếu thời gian cần ghi lý do.")
        if grade and (
            not answer or grade != str(int(answer == gold[qid]["correct_option"]))
        ):
            error("Điểm đã ghi không khớp đáp án khóa.")
        if reuse and reuse not in YES | NO:
            error("Cờ reuse không hợp lệ.")
        if reuse in YES:
            required_ok = (
                bool(scene) and positive_integer(linked_attempt)
                if cohort == "human"
                else positive_integer(demo_event)
            )
            if (
                phase != "pilot"
                or not task
                or not positive_integer(revision)
                or not required_ok
            ):
                error(
                    "Reuse thiếu task, revision hoặc liên kết event/attempt đúng cohort."
                )
            else:
                reuse_keys.add((pid, task, revision))

        participants[phase].add(pid)
        counts[phase].update(
            rows=1,
            answered=bool(answer),
            timed=bool(seconds),
            graded=bool(grade),
            correct=grade == "1",
        )

    summary = {
        phase: {"participants": len(participants[phase]), **dict(counts[phase])}
        for phase in PHASES
    }
    summary["unique_reuse_keys"] = len(reuse_keys)
    return errors, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--cohort", choices=("human", "agent-demo"), required=True)
    parser.add_argument(
        "--bundle-root",
        type=Path,
        default=ROOT,
        help="Thư mục chứa bản đề, gold và protocol đã khóa",
    )
    parser.add_argument(
        "--manifest",
        type=Path,
        help="JSON đã khóa có khóa hashes, bắt buộc với cohort human",
    )
    args = parser.parse_args()

    try:
        hashes, mapping, gold = bundle(args.bundle_root)
        if args.cohort == "human" and not args.manifest:
            parser.error("Cohort human cần manifest đã xác nhận trước khi đo.")
        if (
            args.manifest
            and json.loads(args.manifest.read_text(encoding="utf-8"))["hashes"]
            != hashes
        ):
            parser.error("SHA-256 đề, đáp án hoặc protocol khác manifest đã khóa.")
        errors, summary = validate(load_rows(args.log), args.cohort, mapping, gold)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.error(str(exc))

    result = {
        "cohort": args.cohort,
        "passed": not errors,
        "hashes": hashes,
        "log_sha256": hashlib.sha256(args.log.read_bytes()).hexdigest(),
        "summary": summary if not errors else {},
        "errors": errors,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(1 if errors else 0)


if __name__ == "__main__":
    main()
