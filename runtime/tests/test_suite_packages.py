"""Offline consistency checks for the suites shipped in this repository."""

from pathlib import Path
import sys
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "runtime"))

from bind_task import _read_profile_scalar
from suite.suite_config import load_suite


class SuitePackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifests = sorted((ROOT / "suites").glob("*/suite.toml"))
        if not cls.manifests:
            raise AssertionError("No suites found under suites/*/suite.toml")

    def repo_path(self, relative):
        self.assertIsInstance(relative, str)
        self.assertTrue(relative.strip(), "Empty package path")
        self.assertFalse(Path(relative).is_absolute(), f"Expected a relative path: {relative}")
        path = (ROOT / relative).resolve()
        self.assertTrue(path.is_relative_to(ROOT), f"Path outside repository: {relative}")
        return path

    def required_file(self, relative):
        path = self.repo_path(relative)
        self.assertTrue(path.is_file(), f"Missing file: {relative}")
        self.assertGreater(path.stat().st_size, 0, f"Empty file: {relative}")
        return path

    def test_suite_references_match_task_identity(self):
        for manifest in self.manifests:
            with self.subTest(suite=str(manifest.relative_to(ROOT))):
                for entry in load_suite(manifest)["tasks"]:
                    with self.subTest(task=entry.get("id")):
                        package = self.repo_path(entry["path"]).relative_to(ROOT)
                        path = self.required_file(str(package / "task.toml"))
                        with path.open("rb") as stream:
                            task = tomllib.load(stream)["task"]
                        for key, field in (("id", "name"), ("version", "version")):
                            self.assertIsInstance(entry.get(key), str, f"Missing task {key}")
                            self.assertTrue(entry[key].strip(), f"Empty task {key}")
                            self.assertEqual(
                                entry[key], task[field],
                                f"Suite {key} {entry[key]!r} differs from "
                                f"{package}/task.toml {field} {task[field]!r}",
                            )
                        for name in ("instruction.md", "AUTHORING.md", "AUTHOR_VALIDATION.md"):
                            self.required_file(str(package / name))

    def test_preinstalled_profiles_can_be_read_by_binder(self):
        for manifest in self.manifests:
            with self.subTest(suite=str(manifest.relative_to(ROOT))):
                for entry in load_suite(manifest)["profiles"]:
                    if entry.get("execution", "preinstalled") == "external":
                        continue  # No runtime image or import of a contributor's agent.
                    with self.subTest(profile=entry["id"]):
                        profile = self.required_file(entry["runtime_profile"])
                        for field in ("id", "image", "integration"):
                            self.assertTrue(_read_profile_scalar(profile, field))


if __name__ == "__main__":
    unittest.main()
