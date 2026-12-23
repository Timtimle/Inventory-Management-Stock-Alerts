import csv
import io
import os
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import Mock, patch

from src.lambda_report import handler as report


class ReportTests(unittest.TestCase):
    def test_sorted_rows_and_stock_boundaries(self):
        rows = report.report_rows([("C", "Equal", 5, 5), ("A", "Zero", 0, 0),
                                   ("B", "Low", 4, 5)])
        self.assertEqual([(row[0], row[-1]) for row in rows],
                         [("A", "OUT_OF_STOCK"), ("B", "LOW_STOCK"), ("C", "IN_STOCK")])

    def test_csv_round_trips_unicode_and_delimiters(self):
        row = ("A", 'Bàn, kiểu "A"', 3, 4, "LOW_STOCK")
        text = report.csv_report([row]).decode("utf-8-sig")
        self.assertEqual(list(csv.reader(io.StringIO(text))),
                         [list(report.FIELDS), ["A", row[1], "3", "4", "LOW_STOCK"]])

    def test_pdf_has_pages_and_escaped_text(self):
        row = ("A-001", "Bàn (A) \\ rack", 2, 4, "LOW_STOCK")
        pdf = report.pdf_report([row] * 48)
        self.assertTrue(pdf.startswith(b"%PDF-1.4"))
        self.assertIn(b"/Count 2", pdf)
        self.assertIn(br"Ban \(A\) \\ rack", pdf)
        xref_offset = int(pdf.split(b"startxref\n")[1].splitlines()[0])
        self.assertTrue(pdf[xref_offset:].startswith(b"xref\n"))
        self.assertIn(b"/Count 1", report.pdf_report([]))

    def test_manual_and_scheduled_upload_encrypted_pair(self):
        for event, source in [({}, "manual"), ({"source": "aws.events", "id": "42"}, "aws.events")]:
            with self.subTest(source=source):
                s3 = Mock()
                boto3 = types.SimpleNamespace(client=Mock(return_value=s3))
                context = types.SimpleNamespace(aws_request_id="test-request")
                with patch.dict(sys.modules, {"boto3": boto3}), patch.dict(
                    os.environ, {"REPORT_BUCKET": "test-reports", "ENVIRONMENT": "dev"}
                ):
                    result = report.handler(event, context)
                self.assertEqual(result["source"], source)
                self.assertEqual(result["event_id"], event.get("id"))
                self.assertEqual(result["rows"], 4)
                uploads = [call.kwargs for call in s3.put_object.call_args_list]
                self.assertEqual([upload["Bucket"] for upload in uploads], ["test-reports"] * 2)
                self.assertEqual([upload["ServerSideEncryption"] for upload in uploads], ["AES256"] * 2)
                self.assertEqual(uploads[0]["Key"], result["keys"]["csv"])
                self.assertEqual(uploads[1]["Key"], result["keys"]["pdf"])
                self.assertEqual(uploads[0]["Key"][:-4], uploads[1]["Key"][:-4])
                self.assertTrue(uploads[1]["Body"].startswith(b"%PDF-"))

    def test_controlled_error_runs_before_upload_and_only_in_dev_manual(self):
        for env, source, failure in [("dev", "manual", True), ("dev", "aws.events", False),
                                     ("prod", "manual", False)]:
            with self.subTest(environment=env, source=source):
                s3 = Mock()
                boto3 = types.SimpleNamespace(client=Mock(return_value=s3))
                context = types.SimpleNamespace(aws_request_id="test-request")
                event = {"source": source, "force_error": True}
                with patch.dict(sys.modules, {"boto3": boto3}), patch.dict(
                    os.environ, {"REPORT_BUCKET": "test-reports", "ENVIRONMENT": env}
                ):
                    if failure:
                        with self.assertRaisesRegex(RuntimeError, "Controlled dev monitoring test"):
                            report.handler(event, context)
                        s3.put_object.assert_not_called()
                    else:
                        report.handler(event, context)
                        self.assertEqual(s3.put_object.call_count, 2)

    def test_uploaded_inline_code_matches_source(self):
        root = Path(__file__).resolve().parents[1]
        template = (root / "infra/week3-reports-24110008.yaml").read_text(encoding="utf-8")
        inline = template.split("        ZipFile: |\n", 1)[1].split("\n  Schedule:", 1)[0]
        source = (root / "src/lambda_report/handler.py").read_text(encoding="utf-8")
        self.assertEqual("\n".join(line[10:] for line in inline.splitlines()).strip(), source.strip())


if __name__ == "__main__":
    unittest.main()
