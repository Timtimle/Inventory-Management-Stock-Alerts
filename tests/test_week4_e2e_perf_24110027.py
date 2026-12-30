"""Run: python -m unittest discover -s tests -p "test_week4_*" -v"""
import importlib.util
import pathlib
import sys
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT_PATH = ROOT / "scripts/09-week4-e2e-perf-24110027.py"


def load_script():
    boto3_mod = types.ModuleType("boto3")
    botocore_auth = types.ModuleType("botocore.auth")
    botocore_req = types.ModuleType("botocore.awsrequest")
    botocore_auth.SigV4Auth = object
    botocore_req.AWSRequest = object
    sys.modules.setdefault("boto3", boto3_mod)
    sys.modules.setdefault("botocore", types.ModuleType("botocore"))
    sys.modules.setdefault("botocore.auth", botocore_auth)
    sys.modules.setdefault("botocore.awsrequest", botocore_req)
    spec = importlib.util.spec_from_file_location("w4_perf", SCRIPT_PATH)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class Week4ScriptTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mod = load_script()

    def test_summarize_latencies(self):
        stats = self.mod.summarize_latencies([100.0, 200.0, 150.0, 400.0, 120.0])
        self.assertEqual(stats["count"], 5)
        self.assertEqual(stats["min_ms"], 100.0)
        self.assertEqual(stats["p50_ms"], 150.0)
        self.assertEqual(stats["p95_ms"], 400.0)
        self.assertEqual(stats["max_ms"], 400.0)
        self.assertAlmostEqual(stats["avg_ms"], 194.0)

    def test_summarize_empty_latencies(self):
        stats = self.mod.summarize_latencies([])
        self.assertEqual(stats["count"], 0)
        self.assertEqual(stats["p95_ms"], 0.0)

    def test_parse_csv_skus_with_bom(self):
        raw = "\ufeffsku,name,quantity,threshold,status\r\nSKU001,USB-C Cable,3,5,LOW_STOCK\r\n".encode("utf-8")
        parsed = self.mod.parse_csv_skus(raw)
        self.assertEqual(parsed["SKU001"], ("USB-C Cable", 3, 5, "LOW_STOCK"))


if __name__ == "__main__":
    unittest.main()
