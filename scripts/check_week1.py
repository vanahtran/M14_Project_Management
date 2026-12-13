#!/usr/bin/env python3
"""Audit plan consistency and week-one file availability; never infer task completion."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

# These are repository deliverables from CONG_VIEC.md, not an application test suite.
ARTIFACTS = {
    'T01': ['GUIDE.md', 'CHECKPOINTS.md'],
    'T03': ['TEAM.md', 'CONG_VIEC.md', 'RULES.md'],
    'T04': ['docs/UI_FLOW.md', 'docs/assets/wireframes/'],
    'T05': ['docs/ARCHITECTURE.md', 'docs/API.md', 'docs/DATA_MODEL.md', 'GUIDE.md'],
    'T06': ['data/cases/seed_cases.json', 'data/images/', 'data/SOURCES.md', 'docs/GUIDELINE.md'],
    'T07': ['docs/CVAT_SETUP.md', 'src/frontend/js/cvat-link.js', 'tests/test_cvat_links.py'],
    'T08': ['src/frontend/index.html', 'src/frontend/css/styles.css', 'src/frontend/js/app.js', 'src/frontend/js/api.js', 'src/frontend/js/cases.js'],
    'T09': ['src/backend/app.py', 'src/backend/db.py', 'src/backend/models.py', 'src/backend/routes/cases.py', 'src/backend/requirements.txt', 'tests/test_cases.py'],
    'T10': ['src/backend/routes/reviews.py', 'src/backend/services/review_service.py', 'tests/test_reviews.py', 'docs/API.md'],
    'T11': ['docs/PILOT_PROTOCOL.md', 'data/pilot/questions.json', 'data/pilot/gold_answers.json'],
    'T12': ['scripts/seed_data.py', 'tests/test_smoke.py', 'docs/DEMO_FLOW.md', 'GUIDE.md'],
    'T13': ['CHECKPOINTS.md'],
}
EXTERNAL = {'T02': 'Báo cáo khởi động ngoài repo; cần reviewer và link chia sẻ.',
            'T13': 'Báo cáo 06/12 ngoài repo; cần bằng chứng T12 và reviewer.'}
REPORT_FILES = {'T02': 'bao-cao-M14-03-12-2026.md',
                'T13': 'bao-cao-M14-06-12-2026.md'}
VAN = 'Trần Anh Văn'


def parse_plan(text: str) -> list[dict]:
    tasks = []
    policy = re.search(
        r'^<!-- m14-review-policy: final-reviewer=(.+?); allow-own-tasks=true -->$',
        text, re.M,
    )
    final_reviewer = policy.group(1) if policy else None
    pattern = r'^## (T\d{2}) — (.+?)\n(.*?)(?=^## T\d{2} — |\Z)'
    for match in re.finditer(pattern, text, re.M | re.S):
        task_id, title, body = match.groups()
        people = re.search(r'\*\*Owner:\*\* (.+?)\. \*\*Reviewer:\*\* (.+?)\.', body)
        week = re.search(r'\*\*Kế hoạch:\*\* tuần (\d+)', body)
        dependency = re.search(r'\*\*Phụ thuộc:\*\* (.+)', body)
        tasks.append({'id': task_id, 'title': title,
                      'owner': people.group(1) if people else '',
                      'reviewer': people.group(2) if people else '',
                      'self_review_authorized': bool(people and people.group(2) == final_reviewer),
                      'week': int(week.group(1)) if week else None,
                      'dependencies': re.findall(r'T\d{2}', dependency.group(1)) if dependency else []})
    return tasks


def validate_plan(tasks: list[dict]) -> list[str]:
    errors = []
    ids = [t['id'] for t in tasks]
    if len(ids) != len(set(ids)):
        errors.append('Task ID bị trùng.')
    if not tasks:
        errors.append('Không đọc được task từ CONG_VIEC.md.')
    graph = {t['id']: t['dependencies'] for t in tasks}
    for t in tasks:
        if not t['owner'] or not t['reviewer'] or t['week'] is None:
            errors.append(f"{t['id']}: thiếu owner, reviewer hoặc tuần.")
        if (t['owner'] and t['owner'] == t['reviewer']
                and not t.get('self_review_authorized')):
            errors.append(f"{t['id']}: owner và reviewer trùng nhau.")
        for dep in t['dependencies']:
            if dep not in graph:
                errors.append(f"{t['id']}: phụ thuộc không tồn tại {dep}.")
    visiting, visited = set(), set()

    def visit(task_id):
        if task_id in visiting:
            errors.append(f'Phụ thuộc có vòng lặp tại {task_id}.')
            return
        if task_id in visited:
            return
        visiting.add(task_id)
        for dep in graph.get(task_id, []):
            if dep in graph:
                visit(dep)
        visiting.remove(task_id)
        visited.add(task_id)

    for task_id in graph:
        visit(task_id)
    return errors


def available(root: Path, name: str) -> bool:
    path = root / name
    if name.endswith('/'):
        return path.is_dir() and any(p.is_file() and p.name != '.gitkeep' for p in path.rglob('*'))
    return path.is_file() and path.stat().st_size > 0


def audit(root: Path, reports_dir: Path | None = None) -> dict:
    reports_dir = reports_dir or root.parent / 'M14_Project_Reports'
    tasks = parse_plan((root / 'CONG_VIEC.md').read_text(encoding='utf-8'))
    errors = validate_plan(tasks)
    week1 = []
    for task in tasks:
        if task['week'] != 1:
            continue
        files = ARTIFACTS.get(task['id'], [])
        report = REPORT_FILES.get(task['id'])
        week1.append({**task, 'files_present': [f for f in files if available(root, f)],
                      'files_missing': [f for f in files if not available(root, f)],
                      'external_evidence': EXTERNAL.get(task['id']),
                      'reports_present': [report] if report and available(reports_dir, report) else [],
                      'reports_missing': [report] if report and not available(reports_dir, report) else [],
                      'acceptance': 'not_assessed'})
    try:
        commit = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True, stderr=subprocess.DEVNULL).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        commit = None
    return {'checked_at': datetime.now(ZoneInfo('Asia/Ho_Chi_Minh')).isoformat(timespec='seconds'),
            'source_commit': commit, 'deadline': '2026-12-06T12:00:00+07:00',
            'scope': 'Kiểm tra kế hoạch và sự hiện diện file trên checkout cục bộ; không xác nhận Done, quyền, CVAT hoặc API.',
            'plan_errors': errors, 'total_tasks': len(tasks),
            'reports_directory': str(reports_dir),
            'van_owned_tasks': [t['id'] for t in week1 if t['owner'] == VAN],
            'van_review_tasks': [t['id'] for t in week1 if t['reviewer'] == VAN and t['owner'] != VAN],
            'van_final_review_tasks': [t['id'] for t in week1 if t['reviewer'] == VAN],
            'manual_checks': [
                'T01: xác nhận phạm vi; reviewer hiện hành chốt bằng evidence, không suy ra từ file.',
                'T02: reviewer hiện hành xác nhận; kiểm quyền truy cập link báo cáo của người nhận.',
                'T03: đủ 5 xác nhận vai trò, reviewer và giờ sẵn có; cập nhật bảng chung.',
                'T13: evidence T12 API/CVAT thật, review theo phân công hiện hành; không hồi tố kết quả mới về mốc cũ.',
            ],
            'week1': week1}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--output', type=Path, help='Lưu JSON; dùng work/ hoặc thư mục báo cáo ngoài repo.')
    parser.add_argument('--reports-dir', type=Path, help='Thư mục báo cáo ngoài repo; mặc định M14_Project_Reports bên cạnh repo.')
    parser.add_argument('--require-artifacts', action='store_true', help='Exit 1 nếu thiếu file tuần 1 hoặc báo cáo; không kiểm review/xác nhận.')
    args = parser.parse_args()
    try:
        result = audit(args.root.resolve(), args.reports_dir.resolve() if args.reports_dir else None)
    except OSError as exc:
        parser.exit(2, f'Không đọc được kế hoạch: {exc}\n')
    payload = json.dumps(result, ensure_ascii=False, indent=2) + '\n'
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding='utf-8')
    print(payload, end='')
    return int(bool(result['plan_errors']) or (args.require_artifacts and any(
        t['files_missing'] or t['reports_missing'] for t in result['week1'])))


if __name__ == '__main__':
    raise SystemExit(main())
