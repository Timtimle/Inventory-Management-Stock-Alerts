"""Offline checks for the week 4 work of 24110008. No AWS requests.

Run: python -m unittest discover -s tests -p "test_week4_24110008.py" -v
"""
import csv
import importlib.util
import io
import os
from pathlib import Path
import re
import unittest
from unittest.mock import patch

from src.lambda_report import handler as report

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("week4", ROOT / "scripts/12-week4-overall-24110008.py")
week4 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(week4)


class TenThousandSkuTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with patch.dict(os.environ, {"SAMPLE_SKU_COUNT": "10000"}):
            cls.rows = report.report_rows(report.load_inventory())

    def test_sample_size_and_status_split(self):
        self.assertEqual(len({row[0] for row in self.rows}), 10000)
        self.assertEqual(week4.status_counts(self.rows),
                         {"OUT_OF_STOCK": 200, "LOW_STOCK": 1800, "IN_STOCK": 8000})

    def test_csv_keeps_every_row_and_vietnamese_names(self):
        body = report.csv_report(self.rows)
        self.assertEqual(week4.check_csv(body, self.rows),
                         {"rows": 10000, "unique_skus": 10000, "matches_source": True})
        first = list(csv.reader(io.StringIO(body.decode("utf-8-sig"))))[1]
        self.assertEqual(first[:2], ["SKU00001", "Sản phẩm mẫu 00001"])

    def test_pdf_keeps_every_row_on_223_pages(self):
        self.assertEqual(week4.check_pdf(report.pdf_report(self.rows), self.rows),
                         {"rows": 10000, "pages": 223, "pages_expected": 223,
                          "matches_source": True, "valid_xref": True})

    def test_checks_detect_missing_and_changed_rows(self):
        changed = self.rows[:-1] + [(*self.rows[-1][:2], 1, 10, "LOW_STOCK")]
        for rows in (self.rows[:-1], changed):
            self.assertFalse(week4.check_csv(report.csv_report(rows), self.rows)["matches_source"])
            self.assertFalse(week4.check_pdf(report.pdf_report(rows), self.rows)["matches_source"])


class ConfigurationTests(unittest.TestCase):
    def test_week3_rows_stay_the_default(self):
        for value in ("", "0"):
            with patch.dict(os.environ, {"SAMPLE_SKU_COUNT": value}):
                self.assertEqual(len(report.load_inventory()), 4)

    def test_sample_size_is_limited(self):
        for count in (-1, 10001):
            with self.assertRaises(ValueError):
                report.sample_inventory(count)

    def test_template_keeps_schedule_off_and_limits_storage(self):
        template = (ROOT / "infra/week3-reports-24110008.yaml").read_text(encoding="utf-8")
        self.assertRegex(template, r"ScheduleState:\n    Type: String\n    Default: DISABLED")
        for line in ("NoncurrentDays: !Ref OldVersionRetentionDays", "ExpiredObjectDeleteMarker: true",
                     "RetentionInDays: !Ref LogRetentionDays", "MemorySize: !Ref MemorySize"):
            self.assertIn(line, template)
        self.assertEqual(len(re.findall(r"Condition: CreateDashboard", template)), 2)
        # Inline code is sent as template text, so keep it ASCII-only.
        self.assertTrue(template.isascii())


class MeasurementTests(unittest.TestCase):
    LINE = ("REPORT RequestId: 1b2c\tDuration: 812.31 ms\tBilled Duration: 813 ms\t"
            "Memory Size: 512 MB\tMax Memory Used: 101 MB\tInit Duration: 98.70 ms\t\n")

    def test_report_line(self):
        self.assertEqual(week4.parse_report_line(self.LINE),
                         {"duration_ms": 812.31, "billed_ms": 813.0, "memory_mb": 512.0,
                          "max_memory_mb": 101.0, "init_ms": 98.7})
        self.assertIsNone(week4.parse_report_line(self.LINE.split("\tInit")[0])["init_ms"])

    def test_invocation_cost(self):
        self.assertAlmostEqual(week4.invocation_cost(1000, 1024), 0.0000168667, places=10)


if __name__ == "__main__":
    unittest.main()
