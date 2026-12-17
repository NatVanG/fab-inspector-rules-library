import json
import os
from pathlib import Path
import subprocess
import tempfile


def mock_api(node, responses, bindings):
    if isinstance(node, list):
        return [mock_api(value, responses, bindings) for value in node]
    if not isinstance(node, dict):
        return node
    if list(node) == ["apiget"]:
        arguments = node["apiget"]
        url = arguments[0] if isinstance(arguments, list) else arguments
        name = f"__apiMock{len(bindings)}"
        bindings[name] = responses[url]
        return {"var": name}
    return {key: mock_api(value, responses, bindings) for key, value in node.items()}


def fixture_cases(source, expected, label):
    rule_ids = [rule["id"] for rule in source["rules"]]
    if not rule_ids or len(set(rule_ids)) != len(rule_ids):
        raise RuntimeError(f"{label}: expected nonempty, unique rule IDs")
    if "cases" in expected:
        cases = expected["cases"]
    else:
        if rule_ids != [expected["ruleId"]]:
            raise RuntimeError(f"{label}: expected one rule matching the fixture ruleId")
        cases = {outcome: {rule_ids[0]: outcome == "pass"} for outcome in ("pass", "fail")}
    if not isinstance(cases, dict) or not cases:
        raise RuntimeError(f"{label}: expected nonempty fixture cases")
    for name, outcomes in cases.items():
        if not name or Path(name).name != name or name in (".", ".."):
            raise RuntimeError(f"{label}: invalid fixture case name {name!r}")
        if (not isinstance(outcomes, dict) or set(outcomes) != set(rule_ids)
                or any(type(value) is not bool for value in outcomes.values())):
            raise RuntimeError(f"{label} ({name}): expected a boolean outcome for every rule ID")
    for rule_id in rule_ids:
        if {outcomes[rule_id] for outcomes in cases.values()} != {True, False}:
            raise RuntimeError(f"{label}: {rule_id} needs both passing and failing cases")
    return cases


def verify_results(results, expected, label):
    if {row["RuleId"] for row in results} != set(expected):
        raise RuntimeError(f"{label}: missing or unexpected rule results")
    for rule_id, outcome in expected.items():
        rows = [row for row in results if row["RuleId"] == rule_id]
        if any(type(row["Pass"]) is not bool for row in rows):
            raise RuntimeError(f"{label}: invalid results for {rule_id}")
        passed = all(row["Pass"] for row in rows)
        if passed != outcome:
            raise RuntimeError(f"{label}: {rule_id} expected {outcome}, got {passed}")


def main():
    image = os.environ.get("FAB_INSPECTOR_IMAGE", "ghcr.io/natvang/fab-inspector:latest")
    if not image.strip():
        raise ValueError("FAB_INSPECTOR_IMAGE must not be empty")
    tested = 0
    for rule_path in sorted(Path("rulesets").rglob("*.json")):
        relative = rule_path.relative_to("rulesets")
        fixture = Path("test/rule-fixtures") / relative.with_suffix("")
        if not fixture.is_dir() and relative.parts[0] == "samples":
            print(f"Skipping illustrative sample without fixtures: {relative}", flush=True)
            continue
        expected = json.loads((fixture / "expected.json").read_text())
        if "skip" in expected:
            if not isinstance(expected["skip"], str) or not expected["skip"].strip():
                raise RuntimeError(f"{relative}: fixture skip reason must be a non-empty string")
            print(f"Skipping fixture suite for {relative}: {expected['skip']}", flush=True)
            continue
        source = json.loads(rule_path.read_text())
        cases = fixture_cases(source, expected, relative)
        for name, outcomes in cases.items():
            with tempfile.TemporaryDirectory() as temp:
                temp = Path(temp)
                output = temp / "output"
                output.mkdir()
                item = (fixture / name).resolve()
                if not item.is_dir() or not any(item.iterdir()):
                    raise RuntimeError(f"{relative}: missing or empty {name} fixture")
                rules = rule_path.resolve()
                if all(rule["itemType"] == "none" for rule in source["rules"]):
                    responses = json.loads((item / "api-responses.json").read_text())
                    document = json.loads(rule_path.read_text())
                    for rule in document["rules"]:
                        bindings = dict(rule["test"][1]) if len(rule["test"]) == 3 else {}
                        logic = mock_api(rule["test"][0], responses, bindings)
                        rule["test"] = [logic, bindings, rule["test"][-1]]
                        rule["itemType"] = "Notebook"
                        rule["disabled"] = False
                    rules = temp / "rule.json"
                    rules.write_text(json.dumps(document))
                    item = temp / "item"
                    item.mkdir()
                    (item / ".platform").write_text(json.dumps({
                        "metadata": {"type": "Notebook", "displayName": "api_mock_fixture"}
                    }))
                subprocess.run([
                    "docker", "run", "--rm", "--network", "none",
                    "--user", f"{os.getuid()}:{os.getgid()}",
                    "-v", f"{item}:/fixture:ro",
                    "-v", f"{rules}:/rule.json:ro",
                    "-v", f"{output}:/output",
                    image,
                    "-fabricitem", "/fixture", "-rules", "/rule.json",
                    "-formats", "JSON", "-output", "/output",
                    "-overwriteoutput", "true", "-verbose", "true",
                ], check=True)
                reports = list(output.glob("*.json"))
                if len(reports) != 1:
                    raise RuntimeError(f"{relative}: expected one JSON report for {name}")
                results = json.loads(reports[0].read_text(encoding="utf-8-sig"))["Results"]
                verify_results(results, outcomes, f"{relative} ({name})")
                print(f"OK: {relative} ({name})", flush=True)
        tested += len(source["rules"])
    if not tested:
        raise RuntimeError("No rules tested")
    print(f"Verified {tested} rules against pass and fail fixtures.")


if __name__ == "__main__":
    main()
