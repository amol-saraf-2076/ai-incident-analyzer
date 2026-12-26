import json
from pathlib import Path
from unittest import TestCase
from unittest.mock import Mock
from incident import evaluate, analyze, markdown

SAMPLE = json.loads(Path("sample.json").read_text())
MODEL = "anthropic.claude-example"


class Alerts(TestCase):
    def test_sustained(self):
        self.assertEqual(evaluate(SAMPLE)["priority"], "page")

    def test_isolated(self):
        self.assertEqual(evaluate(dict(SAMPLE, windows=SAMPLE["windows"][:2]))["priority"], "investigate")

    def test_unknown(self):
        window = {"requests": 0, "errors": 0, "p95_ms": 0}
        report = evaluate(dict(SAMPLE, windows=[window]))
        self.assertEqual(report["priority"], "verify telemetry")

    def test_invalid(self):
        with self.assertRaises(ValueError):
            evaluate(dict(SAMPLE, windows=[dict(requests=1, errors=2, p95_ms=0)]))

    def test_no_free_text_to_model(self):
        client = Mock()
        client.converse.return_value = {"output":{"message":{"content":[{"text":"Compare revisions"}]}},
                                        "stopReason":"end_turn"}
        event = dict(SAMPLE, raw_log="PRIVATE", windows=[dict(w, note="PRIVATE") for w in SAMPLE["windows"]])
        result = analyze(event, MODEL, client=client)
        self.assertNotIn("PRIVATE", str(client.converse.call_args))
        self.assertIn("Compare revisions", markdown(result))
        self.assertEqual(result["priority"], "page")

    def test_provider_failure(self):
        client = Mock()
        client.converse.side_effect = TimeoutError("PRIVATE")
        report = analyze(SAMPLE, MODEL, client=client)
        self.assertEqual(report["priority"], "page")
        self.assertNotIn("PRIVATE", str(report))
        self.assertEqual(report["model_error"], "TimeoutError")

    def test_no_model_by_default(self):
        client = Mock()
        analyze(SAMPLE, client=client)
        client.converse.assert_not_called()
