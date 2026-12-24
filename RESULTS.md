# Recorded results

This index summarizes the reference executions included with the release. Machine-readable tables are under `results/`, execution artifacts are under `evidence/`, and interpretation is kept separately under `research/`.

## Reading these release counts

The archive contains 24 executions. Twelve focused runs and four Scenario 1 runs have published trajectories. The other eight show the outcomes and telemetry available from a private evaluation. The counts describe the archive. Studies of tool use require inspectable public trajectories. Select runs for each study using the [evidence rules](docs/reproducibility/evidence_and_privacy.md).

## Focused suite

The focused checkpoint carried by v0.2.1 contains 18 recorded runs: six tasks across OpenCode 1.18.30, Mini-SWE-Agent 2.4.6, and `custom-harness` snapshot-1. All 18 received `reward = 1.0` under their recorded task versions.

[Focused results](results/batchline-focused/accepted-18/results.md) · [JSON](results/batchline-focused/accepted-18/results.json) · [R1 trace walkthrough](docs/contributing/first-observation.md)

## Scenario 1

Scenario 1 contains two recorded executions per harness under task version `0.2.0`. The table uses verifier revision `r3`. Linked attempt numbers open the public trajectories.

| Harness | Attempt | Outcome | Note |
|---|---:|---|---|
| OpenCode 1.18.30 | [1](evidence/public/scenario1/opencode/attempt-1/trajectory.json) | pass | — |
| OpenCode 1.18.30 | [2](evidence/public/scenario1/opencode/attempt-2/trajectory.json) | pass | — |
| Mini-SWE-Agent 2.4.6 | [1](evidence/public/scenario1/mini-swe-agent/attempt-1/trajectory.json) | G1 fail | valid 600 s agent timeout; the final workspace retained a lifecycle invariant defect |
| Mini-SWE-Agent 2.4.6 | [2](evidence/public/scenario1/mini-swe-agent/attempt-2/trajectory.json) | pass | — |
| custom-harness | 1 | pass | the original collection-time verifier rejected its forwarding-alias schema layout; the current verifier accepts the unchanged workspace because concrete worker definitions reside in the dedicated worker schema |
| custom-harness | 2 | pass | — |

[Scenario 1 results](results/batchline-scenarios/scenario1/results.md) · [JSON](results/batchline-scenarios/scenario1/results.json) · [Run analysis](research/scenario-1/FINDINGS.md)

The [verifier history](docs/provenance/scenario1_verifier_history.md) explains the corrected grade on the unchanged workspace. The [evidence guide](evidence/README.md) describes the public traces and private-harness records. See [study methods](research/METHODS.md) for how to interpret repeated attempts.
