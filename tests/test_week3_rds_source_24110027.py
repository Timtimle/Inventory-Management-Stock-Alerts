"""Run: python -m unittest discover -s tests -p "test_week3_*" -v"""
import csv
import importlib.util
import io
import os
import pathlib
import sys
import types
import unittest
from unittest.mock import Mock, patch

from src.lambda_report import handler as report
from src.lambda_report import rds_report

ROOT = pathlib.Path(__file__).resolve().parents[1]


def fake_conn(rows):
    conn = Mock()
    conn.cursor.return_value.fetchall.return_value = rows
    return conn


class RdsSourceTests(unittest.TestCase):
    def test_query_matches_handoff_and_runs_read_only(self):
        conn = fake_conn([("SKU001", "USB-C Cable", 3, 5)])
        self.assertEqual(rds_report.load_inventory_from_rds(conn), [("SKU001", "USB-C Cable", 3, 5)])
        executed = [call.args[0] for call in conn.cursor.return_value.execute.call_args_list]
        self.assertEqual(executed[0], "SET TRANSACTION READ ONLY")
        self.assertIn("LEFT JOIN inventory AS i ON i.product_id = p.id", executed[1])
        self.assertIn("COALESCE(i.quantity_on_hand, 0)", executed[1])
        conn.rollback.assert_called_once()
        conn.commit.assert_not_called()

    def test_empty_inventory_still_produces_header_only_csv(self):
        rows = report.report_rows(rds_report.load_inventory_from_rds(fake_conn([])))
        text = report.csv_report(rows).decode("utf-8-sig")
        self.assertEqual(list(csv.reader(io.StringIO(text))), [list(report.FIELDS)])

    def test_formula_cells_are_neutralised(self):
        conn = fake_conn([("=SKU", "=HYPERLINK(\"http://x\")", 1, 2), ("A1", "+cmd", 4, 2),
                          ("A2", "-1", 0, 0), ("A3", "@SUM(A1)", 9, 2), ("A4", "Bàn phím", 5, 5)])
        names = [row[1] for row in rds_report.load_inventory_from_rds(conn)]
        self.assertEqual(names, ["'=HYPERLINK(\"http://x\")", "'+cmd", "'-1", "'@SUM(A1)", "Bàn phím"])
        self.assertEqual(rds_report.load_inventory_from_rds(conn)[0][0], "'=SKU")

    def test_rejects_invalid_numbers(self):
        for quantity, threshold in [(-1, 5), (3, None), (True, 5), ("3", 5)]:
            with self.subTest(quantity=quantity, threshold=threshold):
                with self.assertRaises(ValueError):
                    rds_report.load_inventory_from_rds(fake_conn([("S", "N", quantity, threshold)]))

    def test_handler_uses_rds_rows_and_existing_s3_contract(self):
        conn = fake_conn([("SKU009", "Router", 0, 2), ("SKU001", "Cable", 7, 5)])
        s3 = Mock()
        boto3 = types.SimpleNamespace(client=Mock(return_value=s3))
        context = types.SimpleNamespace(aws_request_id="req-1")
        original = report.load_inventory
        try:
            with patch.object(rds_report, "connect", return_value=conn), \
                    patch.dict(sys.modules, {"boto3": boto3}), \
                    patch.dict(os.environ, {"REPORT_BUCKET": "bucket", "ENVIRONMENT": "dev"}):
                result = rds_report.lambda_handler({}, context)
        finally:
            report.load_inventory = original
        conn.close.assert_called_once()
        self.assertEqual(result["rows"], 2)
        csv_body = s3.put_object.call_args_list[0].kwargs["Body"].decode("utf-8-sig")
        self.assertIn("SKU009,Router,0,2,OUT_OF_STOCK", csv_body)
        self.assertEqual({c.kwargs["ServerSideEncryption"] for c in s3.put_object.call_args_list}, {"AES256"})

    def test_connection_closed_when_query_fails(self):
        conn = fake_conn([])
        conn.cursor.return_value.execute.side_effect = RuntimeError("db down")
        with patch.object(rds_report, "connect", return_value=conn), \
                patch.dict(os.environ, {"REPORT_BUCKET": "bucket", "ENVIRONMENT": "dev"}):
            with self.assertRaises(RuntimeError):
                rds_report.lambda_handler({}, types.SimpleNamespace(aws_request_id="r"))
        conn.close.assert_called_once()

    def test_controlled_error_skips_db_in_dev_manual(self):
        with patch.object(rds_report, "connect") as connect_mock, \
                patch.dict(os.environ, {"REPORT_BUCKET": "bucket", "ENVIRONMENT": "dev"}):
            with self.assertRaisesRegex(RuntimeError, "Controlled dev monitoring test"):
                rds_report.lambda_handler({"force_error": True}, types.SimpleNamespace(aws_request_id="r"))
        connect_mock.assert_not_called()


class ReportReaderRouteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        fake = types.ModuleType("pg8000")
        fake.dbapi = types.ModuleType("pg8000.dbapi")
        with patch.dict(sys.modules, {"pg8000": fake, "pg8000.dbapi": fake.dbapi}):
            spec = importlib.util.spec_from_file_location("api_handler", ROOT / "src/lambda_api/handler.py")
            cls.api = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cls.api)

    def test_weak_password_rejected_without_db_call(self):
        with patch.object(self.api, "_get_connection") as get_conn:
            response = self.api._handle_create_report_reader({"password": "short'; DROP"})
        self.assertEqual(response["statusCode"], 400)
        get_conn.assert_not_called()

    def test_reader_gets_select_only(self):
        conn = Mock()
        with patch.object(self.api, "_get_connection", return_value=conn):
            response = self.api._handle_create_report_reader({"password": "A" * 24})
        self.assertEqual(response["statusCode"], 200)
        sql = " ".join(call.args[0] for call in conn.cursor.return_value.execute.call_args_list)
        self.assertIn("GRANT SELECT ON products, inventory TO inv_report_reader", sql)
        for privilege in ("INSERT", "UPDATE", "DELETE", "ALL", "SUPERUSER", "CREATEROLE"):
            self.assertNotIn(privilege, sql.upper())
        self.assertNotIn("A" * 24, response["body"])
        conn.commit.assert_called_once()


if __name__ == "__main__":
    unittest.main()
