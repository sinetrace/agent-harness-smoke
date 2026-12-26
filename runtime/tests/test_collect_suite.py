"""Offline tests for discovery of normalized suite reports."""

import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from suite.collect_suite import load_reports


class ReportDiscoveryTests(unittest.TestCase):
    def test_non_object_json_does_not_hide_matching_sibling(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            sibling = root / "trial" / "report.json"
            sibling.parent.mkdir()
            report = {"schema_version": "0.3", "suite": "coding-harness-smoke"}
            sibling.write_text(json.dumps(report), encoding="utf-8")
            for value in ([], None, "text", 42, True):
                with self.subTest(value=value):
                    (root / "report.json").write_text(json.dumps(value), encoding="utf-8")
                    self.assertEqual(load_reports(root), [{**report, "_report_path": str(sibling)}])
