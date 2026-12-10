"""
Công cụ tổng hợp và kiểm tra số liệu Baseline / Pilot cho M14 (T29).

Hỗ trợ đọc file CSV (xuất từ tab Pilot trên Google Sheets) hoặc file JSON raw log.
Tuân thủ quy tắc tại docs/PILOT_PROTOCOL.md:
- Điểm đúng: 1 hoặc 0 (điểm 0 là hợp lệ; ô trống = chưa chấm, loại khỏi mẫu số).
- Reuse hợp lệ: chống ghi trùng theo bộ (Mã người, Task áp dụng, Decision revision).
- Chưa có dữ liệu hợp lệ thì in "Chưa đo" / "n.a.", không tự tạo số liệu giả.
"""

import argparse
import csv
import json
from pathlib import Path
from statistics import mean
from typing import Any


def _pick(row: dict[str, Any], *keys: str) -> str:
    for key in keys:
        if key in row and row[key] is not None:
            val = str(row[key]).strip()
            if val != "":
                return val
    return ""


def _parse_float(val: str) -> float | None:
    if not val:
        return None
    try:
        num = float(val)
        return num if num >= 0 else None
    except ValueError:
        return None


def _parse_binary(val: str) -> int | None:
    if val in ("0", "1"):
        return int(val)
    return None


def _is_truthy(val: str) -> bool:
    return val.lower() in ("1", "true", "yes", "có", "co", "y")


def load_rows(path: Path) -> list[dict[str, Any]]:
    suffix = path.suffix.lower()
    if suffix == ".json":
        with path.open(encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and "records" in data:
            return list(data["records"])
        if isinstance(data, list):
            return data
        raise ValueError("File JSON phải là list hoặc dict có key 'records'.")
    if suffix == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    raise ValueError(f"Định dạng chưa hỗ trợ: {suffix} (chỉ hỗ trợ .csv hoặc .json)")


def summarize_phase(rows: list[dict[str, Any]], phase_name: str) -> dict[str, Any]:
    durations: list[float] = []
    grades: list[int] = []
    participants: set[str] = set()
    reuse_keys: set[tuple[str, str, str]] = set()
    raw_reuse_claims = 0

    for row in rows:
        pid = _pick(row, "Mã người", "participant_id", "user_code")
        if pid:
            participants.add(pid)

        dur = _parse_float(_pick(row, "Thời gian (giây)", "duration_sec", "duration"))
        if dur is not None:
            durations.append(dur)

        grade = _parse_binary(_pick(row, "Đúng (1/0)", "is_correct", "correct"))
        if grade is not None:
            grades.append(grade)

        reused = _is_truthy(_pick(row, "Có reuse?", "reused", "is_reuse"))
        if reused:
            raw_reuse_claims += 1
            rev = _pick(row, "Decision revision", "decision_revision", "revision_id")
            task = _pick(row, "Task áp dụng", "task_id")
            if pid and rev and task:
                reuse_keys.add((pid, task, rev))

    return {
        "phase": phase_name,
        "total_rows": len(rows),
        "participants": len(participants),
        "timed_count": len(durations),
        "avg_time_sec": round(mean(durations), 2) if durations else None,
        "graded_count": len(grades),
        "correct_count": sum(grades),
        "accuracy_pct": round(100.0 * sum(grades) / len(grades), 1) if grades else None,
        "raw_reuse_claims": raw_reuse_claims,
        "valid_reuse_count": len(reuse_keys),
    }


def analyze(rows: list[dict[str, Any]]) -> dict[str, Any]:
    baseline_rows = []
    pilot_rows = []
    other_rows = []

    for row in rows:
        phase = _pick(row, "Giai đoạn", "phase").lower()
        if "base" in phase:
            baseline_rows.append(row)
        elif "pilot" in phase:
            pilot_rows.append(row)
        else:
            other_rows.append(row)

    base_summary = summarize_phase(baseline_rows, "Baseline")
    pilot_summary = summarize_phase(pilot_rows, "Pilot")

    time_diff_pct = None
    if base_summary["avg_time_sec"] and pilot_summary["avg_time_sec"] is not None:
        time_diff_pct = round(
            100.0 * (pilot_summary["avg_time_sec"] - base_summary["avg_time_sec"])
            / base_summary["avg_time_sec"],
            1,
        )

    acc_diff_pp = None
    if base_summary["accuracy_pct"] is not None and pilot_summary["accuracy_pct"] is not None:
        acc_diff_pp = round(pilot_summary["accuracy_pct"] - base_summary["accuracy_pct"], 1)

    return {
        "baseline": base_summary,
        "pilot": pilot_summary,
        "unclassified_rows": len(other_rows),
        "comparison": {
            "time_change_pct": time_diff_pct,
            "accuracy_change_pp": acc_diff_pp,
        },
    }


def format_report(result: dict[str, Any]) -> str:
    b = result["baseline"]
    p = result["pilot"]
    c = result["comparison"]

    def fmt(val: Any, suffix: str = "") -> str:
        return "Chưa đo" if val is None else f"{val}{suffix}"

    lines = [
        "# Báo Cáo Tổng Hợp Baseline / Pilot (M14)",
        "",
        "| Chỉ số | Baseline | Pilot | So sánh |",
        "|---|---:|---:|---:|",
        f"| Số người tham gia | {b['participants']} | {p['participants']} | - |",
        f"| Số lượt có thời gian | {b['timed_count']}/{b['total_rows']} | {p['timed_count']}/{p['total_rows']} | - |",
        f"| Thời gian TB (giây) | {fmt(b['avg_time_sec'], 's')} | {fmt(p['avg_time_sec'], 's')} | {fmt(c['time_change_pct'], '%')} |",
        f"| Số lượt đã chấm | {b['graded_count']}/{b['total_rows']} | {p['graded_count']}/{p['total_rows']} | - |",
        f"| Tỷ lệ đáp án đúng | {fmt(b['accuracy_pct'], '%')} | {fmt(p['accuracy_pct'], '%')} | {fmt(c['accuracy_change_pp'], ' điểm %')} |",
        f"| Lượt reuse hợp lệ (đã lọc trùng) | Không áp dụng | {p['valid_reuse_count']} (gốc: {p['raw_reuse_claims']}) | - |",
        "",
        f"Số dòng chưa phân loại giai đoạn: {result['unclassified_rows']}",
    ]
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Phân tích raw log Baseline/Pilot M14")
    parser.add_argument("input_file", type=Path, help="Đường dẫn tới file .csv hoặc .json")
    parser.add_argument("--json-out", type=Path, default=None, help="Xuất thêm kết quả JSON (tùy chọn)")
    args = parser.parse_args()

    rows = load_rows(args.input_file)
    result = analyze(rows)
    print(format_report(result))

    if args.json_out:
        args.json_out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
