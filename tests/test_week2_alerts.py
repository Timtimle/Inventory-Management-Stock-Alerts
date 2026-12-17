"""Run: python -m unittest discover -s tests -p test_week2_alerts.py -v"""
import importlib.util
import pathlib
import sys
import types
import unittest
from unittest.mock import Mock

sys.modules.setdefault("boto3", types.ModuleType("boto3"))
sys.modules.setdefault("pg8000", types.ModuleType("pg8000"))
sys.modules.setdefault("pg8000.dbapi", types.ModuleType("pg8000.dbapi"))
sys.modules["pg8000"].dbapi = sys.modules["pg8000.dbapi"]
path = pathlib.Path(__file__).resolve().parents[1] / "src/lambda_alert/handler.py"
spec = importlib.util.spec_from_file_location("alert_handler", path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class AlertTests(unittest.TestCase):
    def mocks(self, rows):
        conn, sns = Mock(), Mock()
        conn.cursor.return_value.fetchall.return_value = rows
        return conn, sns

    def test_no_low_stock(self):
        conn, sns = self.mocks([])
        self.assertFalse(mod.check_stock(conn, sns, "topic")["alert_sent"])
        sns.publish.assert_not_called()
        conn.commit.assert_called_once()

    def test_sends_alert(self):
        conn, sns = self.mocks([(1, "SKU01", "Mouse", 2, 5)])
        self.assertTrue(mod.check_stock(conn, sns, "topic")["alert_sent"])
        sns.publish.assert_called_once()
        self.assertEqual(conn.cursor.return_value.execute.call_count, 2)

    def test_dry_run_does_not_send(self):
        conn, sns = self.mocks([(1, "SKU01", "Mouse", 2, 5)])
        self.assertTrue(mod.check_stock(conn, sns, "topic", dry_run=True)["dry_run"])
        sns.publish.assert_not_called()
        conn.rollback.assert_called_once()

    def test_sns_error_rolls_back(self):
        conn, sns = self.mocks([(1, "SKU01", "Mouse", 2, 5)])
        sns.publish.side_effect = RuntimeError("SNS unavailable")
        with self.assertRaises(RuntimeError):
            mod.check_stock(conn, sns, "topic")
        conn.rollback.assert_called_once()

    def test_realert_only_when_stock_changes(self):
        self.assertIn("i.updated_at > i.last_alert_at", mod.LOW_STOCK_SQL)
        self.assertIn("FOR UPDATE OF i SKIP LOCKED", mod.LOW_STOCK_SQL)


if __name__ == "__main__":
    unittest.main()
