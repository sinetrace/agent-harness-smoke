"""Prepare and review local candidate receipts. No network or submission side effects."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
from uuid import UUID

FORMAT = "ahs-receipt-draft-1"
# The same workspace can be graded by more than one verifier.
SETTINGS = ("task", "task_version", "harness", "harness_version", "provider", "model",
            "configuration")
IDENTITY = (*SETTINGS, "termination")
GROUP = (*SETTINGS, "verifier_revision")
FIELDS = {"format", "execution_id", *IDENTITY, "verifier_revision", "reward"}
LABEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+:-]{0,127}")
MODEL = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+:-]*(?:/[A-Za-z0-9][A-Za-z0-9._+:-]*)*")


def read_json(path):
    def unique(items):
        data = {}
        for key, value in items:
            if key in data:
                raise ValueError("duplicate JSON field")
            data[key] = value
        return data

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def validate(row):
    if not isinstance(row, dict) or row.keys() != FIELDS or row["format"] != FORMAT:
        raise ValueError("expected a draft receipt with exactly the documented fields")
    identifier = UUID(str(row["execution_id"]))
    if not identifier.int or str(identifier) != row["execution_id"]:
        raise ValueError("expected a canonical nonzero execution UUID")
    for key in (*SETTINGS, "verifier_revision"):
        value = row[key]
        if key == "harness_version":
            # Record free-form build labels, including development builds.
            if not isinstance(value, str) or not value.strip() or not value.isprintable():
                raise ValueError("expected build label or 'unknown'")
            continue
        pattern = MODEL if key in ("model", "task") else LABEL
        if not isinstance(value, str) or len(value) > 256 or not pattern.fullmatch(value):
            raise ValueError(f"invalid or missing {key}")
        if value.lower() in {"unknown", "none", "null", "unspecified"}:
            raise ValueError(f"unresolved {key}")
    if row["termination"] not in ("completed", "agent_timeout"):
        raise ValueError("unresolved termination")
    if type(row["reward"]) not in (int, float) or row["reward"] not in (0, 1):
        raise ValueError("expected a binary verifier reward")
    return row


def prepare(report, task_version, verifier_revision, configuration, termination=None):
    """Extract allow-listed fields. The caller supplies provenance absent from report v0.3."""
    if (not isinstance(report, dict) or report.get("suite") != "coding-harness-smoke"
            or report.get("schema_version") != "0.3"):
        raise ValueError("expected Agent Harness Smoke report v0.3")
    trial, task, agent, outcome = (report[k] for k in ("trial", "task", "agent", "outcome"))
    if any(not isinstance(d, dict) for d in (trial, task, agent, outcome)):
        raise ValueError("incomplete trial report")
    if outcome.get("exception") is not None and termination != "agent_timeout":
        raise ValueError("exception requires manual review before grading")
    row = validate({
        "format": FORMAT,
        "execution_id": trial["id"],
        "task": task["id"],
        "task_version": task_version,
        "harness": agent["harness"],
        "harness_version": agent.get("harness_version") or "unknown",
        "provider": agent["provider"],
        "model": agent["model"],
        "configuration": configuration,
        "termination": termination or "completed",
        "verifier_revision": verifier_revision,
        "reward": outcome["reward"],
    })
    if outcome["passed"] is not (row["reward"] == 1):
        raise ValueError("pass flag disagrees with verifier reward")
    return row


def review(paths, revision):
    """Count one selected grade per execution. Report every exclusion."""
    by_id = defaultdict(list)
    excluded = []
    for number, path in enumerate(paths, 1):
        try:
            row = validate(read_json(path))
        except (ValueError, OSError, RecursionError) as err:
            # Do not echo file contents or local filesystem paths.
            reason = str(err) if type(err) is ValueError else type(err).__name__
            excluded.append({"input": number, "reason": reason})
            continue
        by_id[row["execution_id"]].append((number, row))

    totals = defaultdict(Counter)
    duplicates = []
    history = []
    for uid, records in sorted(by_id.items()):
        identities = {tuple(r[k] for k in IDENTITY) for _, r in records}
        grades = {}
        repeated = []
        conflict = len(identities) != 1
        for number, row in records:
            rev = row["verifier_revision"]
            if rev in grades:
                if grades[rev]["reward"] != row["reward"]:
                    conflict = True
                else:
                    repeated.append(number)
            else:
                grades[rev] = row
        if conflict:
            excluded.append({"inputs": [i for i, _ in records],
                             "reason": "conflicting identity or grade for one execution"})
            continue
        duplicates.extend(repeated)
        history.extend(grades[k] for k in sorted(grades))
        if revision not in grades:
            excluded.append({"inputs": [i for i, _ in records],
                             "reason": "no grade for selected revision"})
            continue
        row = grades[revision]
        count = totals[tuple(row[k] for k in GROUP)]
        count["runs"] += 1
        count["passes"] += int(row["reward"])
        count["agent_timeouts"] += int(row["termination"] == "agent_timeout")
    return {
        "scope": "local_receipt_diagnostics_only",
        "selected_revision": revision,
        "groups": [dict(zip(GROUP, key), **counts) for key, counts in sorted(totals.items())],
        "history": history,
        "duplicate_inputs": sorted(duplicates),
        "excluded": excluded,
    }


def check_trajectory(trace):
    """Screen for inspectable ATIF-style events. Never execute or print their content."""
    steps = trace.get("steps") if isinstance(trace, dict) else None
    if not isinstance(steps, list) or not steps:
        raise ValueError("a public candidate needs a nonempty trajectory")
    seen = set()
    observed = 0
    for step in steps:
        if not isinstance(step, dict) or type(step.get("step_id")) is not int:
            raise ValueError("each step needs a numeric identifier")
        if step["step_id"] in seen:
            raise ValueError("duplicate step identifier")
        seen.add(step["step_id"])
        calls = step.get("tool_calls")
        if calls is None or calls == []:
            continue
        if not isinstance(calls, list) or any(
            not isinstance(c, dict) or not isinstance(c.get("function_name"), str)
            or not c["function_name"].strip() or "arguments" not in c for c in calls
        ):
            raise ValueError("tool calls need names and arguments")
        event = step.get("observation")
        results = event.get("results") if isinstance(event, dict) else None
        if isinstance(results, list) and any(
            isinstance(r, dict) and r.get("content") not in (None, "", [], {}) for r in results
        ):
            observed += 1
    if not observed:
        raise ValueError("no inspectable tool call with an observation, review trace format")
    return observed


def preflight(folder):
    """Check a proposed folder locally. A passing screen only queues manual review."""
    paths = [folder / name for name in ("receipt.json", "verifier.json", "trajectory.json")]
    for path in paths:
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"expected a regular {path.name} file")
    row = validate(read_json(paths[0]))
    verifier = read_json(paths[1])
    keys = ("execution_id", "task", "task_version", "verifier_revision", "reward")
    if (not isinstance(verifier, dict) or type(verifier.get("reward")) not in (int, float)
            or any(verifier.get(key) != row[key] for key in keys)):
        raise ValueError("verifier identity or reward does not match receipt")
    events = check_trajectory(read_json(paths[2]))
    return {"status": "needs_manual_review", "observed_steps": events,
            "execution_id": row["execution_id"], "research_selected": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    export = commands.add_parser("prepare", help="write a new local candidate for manual review")
    export.add_argument("report", type=Path)
    export.add_argument("--task-version", required=True)
    export.add_argument("--verifier-revision", required=True)
    export.add_argument("--configuration", required=True, help="reviewed environment and budget ID")
    export.add_argument("--confirmed-agent-timeout", action="store_true",
                        help="only for a manually verified agent timeout with a valid grade")
    export.add_argument("--out", type=Path, required=True)
    check = commands.add_parser("review", help="select one verifier revision for local comparison")
    check.add_argument("--verifier-revision", required=True)
    check.add_argument("receipts", nargs="+", type=Path)
    candidate = commands.add_parser("preflight", help="screen a local run folder before human review")
    candidate.add_argument("folder", type=Path)
    args = parser.parse_args()
    if args.command == "preflight":
        try:
            print(json.dumps(preflight(args.folder), indent=2))
        except (OSError, ValueError, RecursionError) as error:
            parser.error(str(error))
        return 0
    if args.command == "review":
        result = review(args.receipts, args.verifier_revision)
        print(json.dumps(result, indent=2))
        return int(bool(result["excluded"]))
    try:
        receipt = prepare(read_json(args.report), args.task_version, args.verifier_revision,
                          args.configuration, "agent_timeout" if args.confirmed_agent_timeout else None)
        with args.out.open("x", encoding="utf-8") as out:
            json.dump(receipt, out, indent=2)
            out.write("\n")
    except (OSError, ValueError, KeyError, RecursionError) as error:
        parser.error(str(error))
    print("Local receipt created. A public run also needs an inspectable trajectory and verifier evidence.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
