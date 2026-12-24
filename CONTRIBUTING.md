# Contributing to Agent Harness Smoke

Start with a question another reader could check. For instance, when an agent invokes a shell, did the command inspect a sample, process the full file or just validate a previous change?

Anyone can contribute through a fork. You can start with the published traces in your browser, without installing a harness or paying for inference.

## Choose a contribution

| Contribution | A useful first step |
| --- | --- |
| Documentation | Reproduce a confusing instruction. Propose a precise correction and tell us what you verified. |
| Trace analysis | Follow the [worked example](docs/contributing/first-observation.md). Bring one new, checkable observation about a public run. |
| Verifier or test | Identify a valid solution that is rejected or an incorrect one that passes. Include a small reproducible example and the requirement it tests. |
| Task design | Describe the interaction challenge and a plausible wrong result before building the fixture. |
| Harness integration | Check the [supported integration paths](docs/reproducibility/adding_harnesses.md). Explain what the harness exposes and which configuration produced the trace. |
| Additional runs | Check the [recorded results](RESULTS.md) first. Discuss what the new configuration or repeat would establish before spending inference credits. |

## Sharing a run

You can use the suite privately without submitting anything. A public run contribution needs three things.

1. **An inspectable trajectory.** Show the actions in order, their relevant inputs and the observations that followed. A redacted trace is fine if a reader can still follow what happened. Keep secrets and private reasoning out of it.
2. **A run record.** Identify the execution, task and task version, harness and build if known, model, provider and relevant settings. Older and newer harness builds are welcome. Tell us whether a repeat checks variation or adds new coverage.
3. **A verifier result.** Provide the verifier revision, outcome and how the execution ended. A failed run can be useful. Rechecking a saved workspace adds a grade to the same execution.

The harness source can remain private. The same evidence requirements apply to all contributors. A detailed written analysis is optional. Individual studies decide which runs to include and how to group versions.

If the trajectory stays private, you can still share permitted outcomes or sanitized telemetry as a black-box report. For example, elapsed time and token counts describe the cost of a run. They cannot show how the agent edited a file. Keep these reports separate from public run contributions. Never upload private logs. Read the [evidence and privacy rules](docs/reproducibility/evidence_and_privacy.md) first.

The submission format is still being developed. Please discuss the configuration and proposed evidence before uploading files.

## What belongs in a task?

If the agent already knew the desired change, what would still be challenging about interacting with the workspace?

For example, editing three named policy entries among twenty similar tables exercises localization and selective editing. Asking the agent to invent an optimal retry algorithm introduces a different research question.

For a new task, explain the following.

1. What must change, and what must stay the same?
2. Which interaction is being studied? How could two legitimate approaches differ?
3. Which incorrect solution should fail? How will the verifier accept different correct solutions?
4. What does this add to the [existing tasks](tasks/README.md)?

See the [design rules](docs/evaluation/task_design.md) and [R1 validation controls](tasks/batchline-selective-retry-policies/AUTHOR_VALIDATION.md). Task authors should inspect representative executions closely enough to establish the intended challenge. A routine run of an established task can start with the verifier result and a short report.

## Prepare a pull request

1. Check [existing issues](https://github.com/sinetrace/agent-harness-smoke/issues) and [pull requests](https://github.com/sinetrace/agent-harness-smoke/pulls) for overlap. Small corrections and focused observations can go straight to a PR. Discuss changes to scoring, task contracts, formats and integrations first.
2. Fork the repository, work on a branch and target `master`. Keep each PR focused. Preserve the original evidence and released results when adding an interpretation.
3. Explain the question, the change, how you checked it and any limits. For a trace observation, link the exact steps. For a verifier change, show both a valid and invalid case.
4. Review every file for credentials, personal paths, proprietary content and private prompts. [Evidence and privacy](docs/reproducibility/evidence_and_privacy.md) explains the publication boundary. Keep raw job directories, generated trial reports and secrets out of the PR.

A finding should be understandable and reproducible from the evidence you cite. If the evidence only shows an outcome, leave the agent’s route unknown.
