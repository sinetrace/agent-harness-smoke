# Agent Harness Smoke

How does a coding agent find, edit and check the right part of a repository when the requested change is already clear?

Agent Harness Smoke gives agents the same starting files and a concrete software requirement. Each agent chooses how to use the tools in its harness. A deterministic verifier checks the outcome. The execution trace shows how the agent got there.

For example, one task asks for three retry settings to change among twenty similar entries. In two recorded runs with the same model, OpenCode made three native edits. Mini-SWE-Agent made three `sed` edits inside one shell call. Both passed. [Inspect the calls and their results](docs/contributing/first-observation.md).

## Start here

| I want to… | Start with |
| --- | --- |
| Inspect an existing run | [Walk through a pair of public traces](docs/contributing/first-observation.md). A browser is enough. |
| Understand the study | [Research overview](research/README.md), [recorded outcomes](RESULTS.md) and [Scenario 1 analysis](research/scenario-1/FINDINGS.md) |
| Evaluate my own harness | [Add a harness](docs/reproducibility/adding_harnesses.md) and preview the tasks below. You can keep the results private. |
| Try another model | [Preview one task with an existing harness](docs/reproducibility/README.md#try-another-model). |
| Contribute | [Browse open issues](https://github.com/sinetrace/agent-harness-smoke/issues) or [choose a contribution](CONTRIBUTING.md). |

### Private evaluation or public contribution?

You can evaluate a private harness and share permitted outcomes or sanitized telemetry while keeping the trajectory private. To contribute a run for studying tool use, include a public trajectory readers can follow, a run record and the verifier result. The same rules apply to open-source and proprietary harnesses. [See the evidence rules](docs/reproducibility/evidence_and_privacy.md).

## Preview one execution

From the repository root, use PowerShell and Python 3.11 or later. This command prints one planned execution. It creates output directories and makes no model calls.

```powershell
.\runtime\scripts\run-focused-suite.ps1 -PlanOnly -TaskId agent-harness-smoke/batchline-selective-retry-policies -ProfileId opencode-1.18.30
```

Expect one row for R1, OpenCode 1.18.30, attempt 1. The reference profile uses Fireworks. Running the agent requires Docker, Harbor, an appropriate runtime and provider access, and can incur charges.

<details>
<summary>Run just this example with the reference OpenCode profile</summary>

Set up the [runtime and dependencies](docs/reproducibility/README.md) and make `FIREWORKS_API_KEY` available securely in your environment. Check model availability and pricing before starting. The second command below starts inference.

```powershell
.\runtime\scripts\build-opencode-runtime.ps1
.\runtime\scripts\run-focused-suite.ps1 -TaskId agent-harness-smoke/batchline-selective-retry-policies -ProfileId opencode-1.18.30
```

After a successful collection, open `results.md` in the output directory printed by the runner. Keep generated reports and raw trials local until reviewed for sensitive data. See the [evidence and privacy guide](docs/reproducibility/evidence_and_privacy.md).

</details>

The [full focused suite](suites/batchline-focused/suite.toml) schedules 12 executions across two bundled profiles. The [Scenario 1 suite](suites/batchline-scenario1/suite.toml) schedules two attempts per profile. The published v0.2.1 results also include a private custom harness. [Reproduction instructions](docs/reproducibility/README.md) cover both suites and reporting.

## What the tasks exercise

| Family | Task | Interaction pressure | Version |
|---|---|---|---|
| B1 | [`batchline-submitted-by`](tasks/batchline-submitted-by/instruction.md) | coordinated multi-file modification | 0.1.0 |
| R1 | [`batchline-selective-retry-policies`](tasks/batchline-selective-retry-policies/instruction.md) | selective repeated editing | 0.1.0 |
| R2 | [`batchline-remove-legacy-remote-provider`](tasks/batchline-remove-legacy-remote-provider/instruction.md) | substantial contiguous deletion | 0.1.1 |
| R3 | [`batchline-quarantine-rate-limit-events`](tasks/batchline-quarantine-rate-limit-events/instruction.md) | large line-oriented inspection/filtering | 0.1.1 |
| R4 | [`batchline-extract-legacy-remote-provider`](tasks/batchline-extract-legacy-remote-provider/instruction.md) | substantial move/module split | 0.1.0 |
| V1 | [`batchline-shared-event-sequence-regression`](tasks/batchline-shared-event-sequence-regression/instruction.md) | same-process behavioral verification | 0.1.0 |

[Scenario 1](tasks/batchline-worker-draining-event-extraction/instruction.md) combines lifecycle changes, Python and JSON Schema extraction, and constrained verification. One saved workspace was reassessed when the verifier changed. The [verifier history](docs/provenance/scenario1_verifier_history.md) documents why the outcome changed without another agent execution.

## Reading the evidence

The v0.2.1 study includes 18 focused executions and six Scenario 1 executions. Public traces cover OpenCode 1.18.30 and Mini-SWE-Agent 2.4.6. The eight custom-harness runs illustrate reporting outcomes and telemetry with private traces. The other 16 have public trajectories available for tool-use analysis. Each study chooses which runs to include.

A pass establishes that the checked requirements were met. To identify a tool choice, inspect the call and its result. An unused tool may still have been available. The sample supports observations about individual runs. Estimating reliability requires a study designed for repeated measurements.

- [Study objective](research/STUDY_OBJECTIVE.md) and [methods](research/METHODS.md) explain the research questions and evidence.
- [Task design sources](research/TASK_DESIGN_SOURCES.md) link each task to its rationale and validation.
- [Documentation index](docs/README.md) covers evaluation, runtime setup and provenance.

## Harness integration

Use an external profile for a Harbor agent available on the host, or bind a reusable preinstalled runtime image to a task. Both approaches keep the task independent of the agent. See [runtime binding](runtime/BINDING.md).

## Release and citation

The recorded study used Harbor 0.22.0, Docker and GLM-5.3-Flash through Fireworks AI. For the precise source and environment, see [software attribution](docs/provenance/software_attribution.md), [v0.2.1](https://github.com/sinetrace/agent-harness-smoke/releases/tag/v0.2.1) and [citation metadata](CITATION.cff).

[Zenodo v0.2.1](https://doi.org/10.5281/zenodo.22897087) · [All versions](https://doi.org/10.5281/zenodo.22895190)
