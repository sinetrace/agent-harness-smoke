# Evidence and privacy

## What may be shared?

| Purpose | What you share | How the project uses it |
| --- | --- | --- |
| Private evaluation | Nothing required | Keep your runs and reports local. |
| Black-box report | Permitted outcomes, sanitized telemetry or a labeled summary | Document a private evaluation and what the software recorded. |
| Public run contribution | Inspectable public trajectory, run record and matching verifier evidence | A candidate for studies after review. |
| Research study | An explicit selection of eligible runs, with methods and exclusions | Findings limited to the selected evidence. |

“Black box” describes what a reader can inspect. A report can show that a private harness completed a task, how long it ran and what the verifier returned. It cannot establish whether the agent used a native editor or a shell. Study authors decide which records support their specific question.

A commercial tool with a shareable trajectory follows the same path as an open-source harness. Either can keep its trace private and share a black-box report. You do not need to disclose the implementation, proprietary prompts, credentials or hidden reasoning.

If you use an LLM to summarize a private trace, label the public summary as derived, identify the model and rubric, and review it for accuracy and sensitive content. Check permission to process the trace and publish the summary first. A summary cannot replace the trajectory for studying tool use. The suite does not generate these summaries.

## What makes a trajectory useful?

A reader should be able to trace the operations that mattered, including their order, relevant inputs, tool responses, errors and retries where present. For instance, two agents can both call a shell. To distinguish filtering a file from checking a result, a reader needs to see the relevant command or an equivalent structured record and the response.

Remove secrets, host paths, identifying data and material you cannot redistribute. Share only content you have permission to publish. Redact before opening a public PR. Keep raw Harbor stores, full local reports and caches private. If redaction removes the events needed to follow the run, keep the trace private and share only a permitted summary.

## Check a candidate locally

From the repository root, run `python runtime/report/review_receipts.py --help`. The draft format supports three local commands.

- `prepare` creates a receipt from a v0.3 trial report and the task version, verifier revision and configuration you supply.
- `review` groups receipts for a chosen verifier revision and flags duplicates or conflicting records. You can use it without sharing a trace.
- `preflight` checks a folder with `receipt.json`, `verifier.json` and `trajectory.json`. The verifier record must match the receipt on `execution_id`, `task`, `task_version`, `verifier_revision` and `reward`. The ATIF-style trajectory needs at least one tool call with arguments and a recorded observation.

These commands do not upload anything. A passing check means the files are ready for manual review. Check that the trace belongs to this run, supports the claims and is safe to share.

## Versions, independent attempts and study selection

Record the task ID and version, verifier revision, execution identity, model, provider, harness and relevant configuration. Include the harness version or build label when available. Mark gaps honestly. There is no harness version allowlist or automatic expiry.

- Preserve earlier runs when a new release arrives. A study may split versions, combine compatible versions with justification, or exclude a run and state why.
- A genuine repeat has its own execution identity. Repeats can measure variability even when the settings are unchanged. A duplicate upload adds no observation.
- Regrading a saved workspace preserves the execution identity and original grade. Identify the verifier revision used for analysis.
- Passing is not required. Keep termination and validity separate from reward. A valid timeout can be informative.
- Each study defines a question, its inclusion criteria and how it handles version differences and repeated observations. Studies of tool use require a public, inspectable trajectory. Accepting a run leaves study selection open.

## Reading the v0.2.1 archive

### Focused tasks

OpenCode and Mini-SWE focused runs include curated receipts, trajectories, workspace observations, and verifier output under `evidence/public/`. The custom-harness focused rows are published through normalized result and resource fields; its implementation and raw trajectories remain private.

### Scenario 1

OpenCode and Mini-SWE Scenario 1 attempts include ATIF trajectories, sanitized receipts, and verifier output under `evidence/public/scenario1/<harness>/attempt-<n>/`.

The custom-harness Scenario 1 attempts include sanitized receipts and verifier records. The custom harness implementation, prompts, tool schemas, adapters, and raw trajectory are private and are not required to reproduce the public route claims in the current study.

The original and current Scenario 1 verifiers are retained under `evidence/verifier-revisions/scenario1-v0.2.0/`. The original verifier documents the collection-time result; the current verifier is the canonical evaluator for the unchanged recorded workspaces.

The six focused and two Scenario 1 custom-harness entries illustrate black-box reporting. The archive preserves their outcomes, telemetry and verifier history. Only the public traces support claims about which tools the agents used. See the [study methods](../../research/METHODS.md).
