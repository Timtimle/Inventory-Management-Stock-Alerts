"""Offline tests for the inline CloudFormation Lambda. No AWS requests."""
import json
import os
from pathlib import Path
import sys
import textwrap
import unittest
from unittest.mock import Mock, patch


class DemoTests(unittest.TestCase):
    def setUp(self):
        template = Path(__file__).resolve().parents[1] / "infra/week2-demo-24110008.yaml"
        code = template.read_text().split("ZipFile: |\n", 1)[1].split("\n  Schedule:", 1)[0]
        self.sdk = Mock()
        self.sns = Mock()
        self.events = Mock()
        self.sdk.client.side_effect = {"sns": self.sns, "events": self.events}.__getitem__
        self.sns.publish.return_value = {"MessageId": "mock-id"}
        namespace = {}
        with patch.dict(sys.modules, boto3=self.sdk):
            exec(textwrap.dedent(code), namespace)
        self.handler = namespace["handler"]
        self.context = Mock(aws_request_id="mock-request")
        env = patch.dict(os.environ, TOPIC="demo-topic", RULE="demo-rule")
        env.start()
        self.addCleanup(env.stop)

    def test_manual(self):
        result = self.handler({}, self.context)
        self.events.disable_rule.assert_not_called()
        self.sns.publish.assert_called_once()
        args = self.sns.publish.call_args.kwargs
        self.assertEqual(args["TopicArn"], "demo-topic")
        self.assertEqual(json.loads(args["Message"]), dict(
            sku="SKU001", quantity=3, threshold=5, source="manual", request="mock-request"))
        self.assertEqual(result["message_id"], "mock-id")

    def test_scheduled(self):
        result = self.handler({"source": "aws.events"}, self.context)
        self.events.disable_rule.assert_called_once_with(Name="demo-rule")
        self.sns.publish.assert_called_once()
        self.assertEqual(result["source"], "aws.events")

    def test_publish_failure_propagates(self):
        self.sns.publish.side_effect = RuntimeError("publish failed")
        with self.assertRaises(RuntimeError):
            self.handler({}, self.context)
