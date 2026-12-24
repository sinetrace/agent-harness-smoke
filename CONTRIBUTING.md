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

You can use the suite privately. Running a task does not oblige you to publish a trace or write a detailed analysis. We are still defining the shared run format. Please keep proposed run data local and describe the configuration and research question first.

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
