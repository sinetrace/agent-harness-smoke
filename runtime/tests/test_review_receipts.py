"""Offline tests with synthetic trials. No real inference or public submissions."""

import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "report"))
from report_trial import normalize_trial, write_report
from review_receipts import prepare, review, preflight

FIRST = "86240ba8-20ac-45a5-9f8f-4db4ff01985d"
SECOND = "ac17696a-b1af-46ff-9ff0-8cd5b6753982"


class ReceiptTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        result = {
            "id": FIRST, "trial_name": "private-run", "task_name": "fixture/task",
            "agent_info": {"name": "demo", "version": "1.0",
                           "model_info": {"provider": "local", "name": "models/example"}},
            "agent_result": {"n_input_tokens": 4},
            "verifier_result": {"rewards": {"reward": 1}},
            "config": {"private": "do-not-copy"},
        }
        (self.root / "result.json").write_text(json.dumps(result), encoding="utf-8")
        write_report(normalize_trial(self.root), self.root / "smoke-report")
        self.report = json.loads((self.root / "smoke-report/report.json").read_text("utf-8"))
        self.row = prepare(self.report, "0.1.0", "r1", "fixture-600s")

    def check(self, *rows, revision="r1"):
        paths = []
        for i, row in enumerate(rows):
            path = self.root / f"{i}.json"
            path.write_text(row if isinstance(row, str) else json.dumps(row), encoding="utf-8")
            paths.append(path)
        return review(paths, revision)

    def test_copy_and_independent_repeat(self):
        result = self.check(self.row, self.row, dict(self.row, execution_id=SECOND))
        self.assertEqual(result["duplicate_inputs"], [2])
        self.assertEqual(result["groups"][0]["runs"], 2)
        self.assertEqual(len(result["history"]), 2)

    def test_regrade_is_not_a_rerun(self):
        original = dict(self.row, reward=0)
        updated = dict(self.row, verifier_revision="r3")
        for revision, passes in (("r1", 0), ("r3", 1)):
            result = self.check(original, updated, revision=revision)
            self.assertEqual(len(result["history"]), 2)
            self.assertEqual(result["groups"][0]["runs"], 1)
            self.assertEqual(result["groups"][0]["passes"], passes)
        self.assertTrue(self.check(original, revision="r3")["excluded"])

    def test_conflicting_identity_or_grade_excludes_both(self):
        for change in ({"reward": 0}, {"model": "different"}, {"task_version": "0.2.0"}):
            for pair in ((self.row, dict(self.row, **change)), (dict(self.row, **change), self.row)):
                result = self.check(*pair)
                self.assertFalse(result["groups"])
                self.assertEqual(result["excluded"][0]["inputs"], [1, 2])

    def test_separate_comparison_groups(self):
        for key in ("task_version", "model", "provider", "configuration", "harness_version"):
            other = dict(self.row, execution_id=SECOND, **{key: "another"})
            self.assertEqual(len(self.check(self.row, other)["groups"]), 2)

    def test_timeout_needs_explicit_confirmation_and_a_grade(self):
        outcome = self.report["outcome"]
        outcome.update(exception={"detail": "do-not-copy"}, reward=0, passed=False)
        with self.assertRaises(ValueError):
            prepare(self.report, "0.1.0", "r1", "fixture-600s")
        row = prepare(self.report, "0.1.0", "r1", "fixture-600s", "agent_timeout")
        for private in ("do-not-copy", "private-run", "exception", "telemetry"):
            self.assertNotIn(private, json.dumps(row))
        group = self.check(row)["groups"][0]
        self.assertEqual((group["runs"], group["passes"], group["agent_timeouts"]), (1, 0, 1))
        outcome.update(reward=None)
        with self.assertRaises(ValueError):
            prepare(self.report, "0.1.0", "r1", "fixture-600s", "agent_timeout")

    def test_invalid_records_are_visible_and_do_not_count_as_failures(self):
        invalid = ["{", '{"a": 1, "a": 2}', self.report, dict(self.row, reward=True),
                   dict(self.row, execution_id=None), dict(self.row, task_version="unknown"),
                   dict(self.row, model="/home/private"), dict(self.row, notes="do-not-copy")]
        result = self.check(self.row, *invalid)
        self.assertEqual(len(result["excluded"]), len(invalid))
        self.assertEqual(result["groups"][0]["runs"], 1)
        self.assertNotIn("do-not-copy", json.dumps(result))

    def test_no_folder_name_fallback(self):
        self.report["trial"]["id"] = None
        with self.assertRaises(ValueError):
            prepare(self.report, "0.1.0", "r1", "fixture-600s")

    def write_candidate(self, row):
        def save(name, value):
            (self.root / name).write_text(json.dumps(value), encoding="utf-8")
        save("receipt.json", row)
        fields = ("execution_id", "task", "task_version", "verifier_revision", "reward")
        save("verifier.json", {k: row[k] for k in fields})
        save("trajectory.json", {"steps": [
            {"step_id": 1, "tool_calls": [{"function_name": "read", "arguments": {"path": "demo"}}],
             "observation": {"results": [{"content": "demo"}]}}
        ]})

    def test_receipt_and_grade_are_local_only_without_trace(self):
        self.write_candidate(self.row)
        (self.root / "trajectory.json").unlink()
        self.assertEqual(self.check(self.row)["scope"], "local_receipt_diagnostics_only")
        with self.assertRaisesRegex(ValueError, "trajectory.json"):
            preflight(self.root)

    def test_summary_empty_or_uninspectable_trace(self):
        self.write_candidate(self.row)
        step = {"step_id": 1, "tool_calls": [{"function_name": "read", "arguments": {}}]}
        for value in ({"summary": "passed"}, {"steps": []}, {"steps": [step]},
                      {"steps": [step, step]}, {"steps": [{"step_id": 1, "message": "done"}]}):
            (self.root / "trajectory.json").write_text(json.dumps(value), encoding="utf-8")
            with self.assertRaises(ValueError):
                preflight(self.root)

    def test_verifier_record_must_match(self):
        self.write_candidate(self.row)
        file = self.root / "verifier.json"
        initial = json.loads(file.read_text(encoding="utf-8"))
        for change in ({"task_version": "0.2.0"}, {"verifier_revision": "r3"},
                       {"execution_id": SECOND}, {"reward": 0}, {"reward": True}):
            file.write_text(json.dumps(dict(initial, **change)), encoding="utf-8")
            with self.assertRaises(ValueError):
                preflight(self.root)
        file.unlink()
        with self.assertRaises(ValueError):
            preflight(self.root)

    def test_no_version_gate_or_automatic_study_entry(self):
        for build in ("0.0.1", "nightly 2026-12-25+experiment", "fork/dev@42", None):
            self.report["agent"]["harness_version"] = build
            row = prepare(self.report, "0.1.0", "r1", "fixture-600s")
            self.assertEqual(row["harness_version"], build or "unknown")
            self.write_candidate(row)
            check = preflight(self.root)
            self.assertEqual(check["status"], "needs_manual_review")
            self.assertFalse(check["research_selected"])


if __name__ == "__main__":
    unittest.main()
