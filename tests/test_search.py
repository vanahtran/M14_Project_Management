"""Kiểm thử logic tìm kiếm và bộ lọc cho T14 (TC02)."""

import unittest


SAMPLE_CASES = [
    {
        "id": "CASE-001",
        "title": "Người đi bộ bị che khuất 60% sau cột điện",
        "project": "ADAS-Street-2026",
        "tags": ["pedestrian", "occluded"],
        "status": "approved",
        "guideline_version": "v1.1",
    },
    {
        "id": "CASE-001-OLD",
        "title": "Người đi bộ bị che khuất (quyết định cũ v1.0)",
        "project": "ADAS-Street-2026",
        "tags": ["pedestrian", "occluded"],
        "status": "superseded",
        "guideline_version": "v1.0",
    },
    {
        "id": "CASE-005",
        "title": "Đèn pha ô tô gây lóa ban đêm",
        "project": "ADAS-Urban-Night",
        "tags": ["vehicle", "night", "glare"],
        "status": "approved",
        "guideline_version": "v1.1",
    },
]


def filter_cases(cases, q="", project="all", tag="all", status="all", version="all"):
    q_norm = q.strip().lower()
    results = []
    for item in cases:
        if status == "all" and item["status"] == "superseded":
            continue
        if project != "all" and item["project"] != project:
            continue
        if status != "all" and item["status"] != status:
            continue
        if tag != "all" and tag not in item["tags"]:
            continue
        if version != "all" and item["guideline_version"] != version:
            continue
        if q_norm:
            haystack = f"{item['id']} {item['title']} {' '.join(item['tags'])}".lower()
            if q_norm not in haystack:
                continue
        results.append(item)
    return results


class TestSearchFilters(unittest.TestCase):
    def test_default_excludes_superseded(self):
        res = filter_cases(SAMPLE_CASES)
        ids = [c["id"] for c in res]
        self.assertNotIn("CASE-001-OLD", ids)
        self.assertEqual(ids, ["CASE-001", "CASE-005"])

    def test_combined_filters(self):
        res = filter_cases(
            SAMPLE_CASES,
            q="ban đêm",
            project="ADAS-Urban-Night",
            tag="night",
            version="v1.1",
        )
        self.assertEqual([c["id"] for c in res], ["CASE-005"])

    def test_clear_filters_restores_active_list(self):
        filtered = filter_cases(SAMPLE_CASES, project="ADAS-Urban-Night")
        self.assertEqual(len(filtered), 1)
        restored = filter_cases(SAMPLE_CASES)
        self.assertEqual(len(restored), 2)


if __name__ == "__main__":
    unittest.main()
