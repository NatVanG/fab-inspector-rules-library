import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location(
    "rule_fixtures", Path(__file__).resolve().parents[1] / "scripts" / "run-rule-fixtures.py"
)
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class RuleFixtureTests(unittest.TestCase):
    def test_runner_uses_configured_image_or_default(self):
        default = "ghcr.io/natvang/fab-inspector:latest"
        versioned = "ghcr.io/natvang/fab-inspector:v4.2.0"
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            rules = root / "rulesets" / "example.json"
            rules.parent.mkdir()
            rules.write_text(json.dumps({"rules": [{"id": "A", "itemType": "Notebook"}]}))
            fixtures = root / "test" / "rule-fixtures" / "example"
            fixtures.mkdir(parents=True)
            (fixtures / "expected.json").write_text(json.dumps({"ruleId": "A"}))
            for name in ("pass", "fail"):
                item = fixtures / name
                item.mkdir()
                (item / ".platform").write_text("{}")

            def run_container(command, **kwargs):
                image_index = command.index("-fabricitem") - 1
                self.assertEqual(command[image_index], expected_image)
                mounts = [command[i + 1] for i, arg in enumerate(command) if arg == "-v"]
                output = Path(next(mount[:-len(":/output")] for mount in mounts
                                   if mount.endswith(":/output")))
                passed = any(mount.endswith("pass:/fixture:ro") for mount in mounts)
                (output / "report.json").write_text(json.dumps({
                    "Results": [{"RuleId": "A", "Pass": passed}]
                }))

            original = Path.cwd()
            try:
                os.chdir(root)
                for environment, expected_image in [({}, default), ({"FAB_INSPECTOR_IMAGE": versioned}, versioned)]:
                    with self.subTest(environment=environment), \
                            patch.dict(os.environ, environment, clear=True), \
                            patch.object(os, "getuid", return_value=0, create=True), \
                            patch.object(os, "getgid", return_value=0, create=True), \
                            patch.object(runner.subprocess, "run", side_effect=run_container) as run:
                        runner.main()
                        self.assertEqual(run.call_count, 2)
                with patch.dict(os.environ, {"FAB_INSPECTOR_IMAGE": ""}, clear=True):
                    with self.assertRaisesRegex(ValueError, "must not be empty"):
                        runner.main()
            finally:
                os.chdir(original)

    def test_api_mock_accepts_scalar_and_array_arguments(self):
        url = "https://api.fabric.microsoft.com/v1/workspaces/{context-fabricworkspace}"
        response = {"id": "11111111-1111-4111-8111-111111111111", "type": "Workspace"}
        bindings = {}
        logic = runner.mock_api(
            [{"apiget": url}, {"apiget": [url]}], {url: response}, bindings
        )
        self.assertEqual(logic, [{"var": "__apiMock0"}, {"var": "__apiMock1"}])
        self.assertEqual(bindings, {"__apiMock0": response, "__apiMock1": response})
        with self.assertRaises(KeyError):
            runner.mock_api({"apiget": url}, {}, {})

    def test_legacy_and_multi_rule_expectations(self):
        self.assertEqual(
            runner.fixture_cases({"rules": [{"id": "A"}]}, {"ruleId": "A"}, "legacy"),
            {"pass": {"A": True}, "fail": {"A": False}},
        )
        source = {"rules": [{"id": "A"}, {"id": "B"}]}
        cases = {
            "pass": {"A": True, "B": True},
            "fail-a": {"A": False, "B": True},
            "fail-b": {"A": True, "B": False},
        }
        self.assertEqual(runner.fixture_cases(source, {"cases": cases}, "profile"), cases)

    def test_profiles_require_exact_boolean_expectations_and_both_outcomes(self):
        source = {"rules": [{"id": "A"}, {"id": "B"}]}
        invalid_cases = [
            {},
            {"pass": {"A": True}, "fail": {"A": False}},
            {"pass": {"A": True, "B": True}, "fail": {"A": False, "B": 0}},
            {"pass": {"A": True, "B": True}, "fail": {"A": False, "B": True}},
        ]
        for cases in invalid_cases:
            with self.subTest(cases=cases), self.assertRaises(RuntimeError):
                runner.fixture_cases(source, {"cases": cases}, "profile")

    def test_results_cannot_hide_missing_rules_or_mismatched_outcomes(self):
        expected = {"A": True, "B": False}
        runner.verify_results(
            [{"RuleId": "A", "Pass": True}, {"RuleId": "B", "Pass": False}],
            expected, "profile",
        )
        for rows in [
            [],
            [{"RuleId": "A", "Pass": True}],
            [{"RuleId": "A", "Pass": True}, {"RuleId": "B", "Pass": True}],
            [{"RuleId": "A", "Pass": True}, {"RuleId": "B", "Pass": 0}],
        ]:
            with self.subTest(rows=rows), self.assertRaises(RuntimeError):
                runner.verify_results(rows, expected, "profile")
