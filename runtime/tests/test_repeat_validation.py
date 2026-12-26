"""Reject repeat counts that would silently change the suite plan."""
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from suite.suite_config import load_suite


class RepeatValidationTests(unittest.TestCase):
    def test_non_integer_repeat_counts(self):
        with tempfile.TemporaryDirectory() as directory:
            manifest = Path(directory) / "suite.toml"
            for value in ("1.9", "true"):
                with self.subTest(value=value):
                    manifest.write_text(f"""
schema_version = "0.2"
kind = "scenario"
repeats = {value}
[[tasks]]
id = "sample"
path = "tasks/sample"
[[profiles]]
id = "external"
execution = "external"
agent = "sample:Agent"
""", encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, "repeats"):
                        load_suite(manifest)
