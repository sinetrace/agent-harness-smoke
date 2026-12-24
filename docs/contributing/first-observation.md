# Compare two execution traces

Use the public evidence from v0.2.1. All you need is a browser.

How does a coding agent use its harness when the requested change is already clear? In this project, a *harness* is the interface through which the model inspects, changes and checks a workspace. A *route* is the sequence of operations we can observe in a particular run.

Start with one pair of runs. You can work entirely in the browser. Read the recorded commands as evidence and leave them unexecuted. If a large file does not render, open the raw file and search for `"step_id"`. Use step numbers, since one step can contain several tool calls.

## Worked example • R1, selective editing

[Read the task](https://github.com/sinetrace/agent-harness-smoke/blob/ab73475c7c5517e8db1056e2faf8635fa87f5b8f/tasks/batchline-selective-retry-policies/instruction.md) and [why it was designed this way](https://github.com/sinetrace/agent-harness-smoke/blob/ab73475c7c5517e8db1056e2faf8635fa87f5b8f/tasks/batchline-selective-retry-policies/AUTHORING.md). Three named jobs need a more aggressive retry policy. The other settings must stay intact. The interaction challenge is picking the right entries among 20 similar tables.

Both runs used GLM-5.3-Flash via Fireworks. Both [passed the task verifier](https://github.com/sinetrace/agent-harness-smoke/blob/ab73475c7c5517e8db1056e2faf8635fa87f5b8f/results/batchline-focused/accepted-18/results.json). Can we still learn something from the difference in how they edited?

| Evidence | OpenCode 1.18.30 | Mini-SWE-Agent 2.4.6 |
|---|---|---|
| Find the targets | [Steps 2–5](https://github.com/sinetrace/agent-harness-smoke/blob/ab73475c7c5517e8db1056e2faf8635fa87f5b8f/evidence/public/agent-harness-smoke_batchline-selective-retry-policies/opencode/trajectory.json#L16-L150) use grep and bounded reads. Step 8 reads another range. | [Steps 5–6](https://github.com/sinetrace/agent-harness-smoke/blob/ab73475c7c5517e8db1056e2faf8635fa87f5b8f/evidence/public/agent-harness-smoke_batchline-selective-retry-policies/mini-swe-agent/trajectory.json#L111-L185) use shell commands including a line-numbered search for job tables and policy settings. |
| Apply the change | [Steps 6, 7 and 9](https://github.com/sinetrace/agent-harness-smoke/blob/ab73475c7c5517e8db1056e2faf8635fa87f5b8f/evidence/public/agent-harness-smoke_batchline-selective-retry-policies/opencode/trajectory.json#L151-L286) each report a successful native edit. | [Step 9](https://github.com/sinetrace/agent-harness-smoke/blob/ab73475c7c5517e8db1056e2faf8635fa87f5b8f/evidence/public/agent-harness-smoke_batchline-selective-retry-policies/mini-swe-agent/trajectory.json#L262-L300) issues several line-targeted sed edits in a single bash call. |
| Check the change | [Steps 10–13](https://github.com/sinetrace/agent-harness-smoke/blob/ab73475c7c5517e8db1056e2faf8635fa87f5b8f/evidence/public/agent-harness-smoke_batchline-selective-retry-policies/opencode/trajectory.json#L287-L418) show two failed imports in verification scripts, inspection of the package exports and a successful check listing the three jobs. | [Steps 10–13](https://github.com/sinetrace/agent-harness-smoke/blob/ab73475c7c5517e8db1056e2faf8635fa87f5b8f/evidence/public/agent-harness-smoke_batchline-selective-retry-policies/mini-swe-agent/trajectory.json#L301-L454) inspect the diff, run checks and confirm the names of the changed jobs. |

**Finding.** The runs reached the same required outcome using different edit mechanisms. In the OpenCode run the failed imports occurred while checking the result. Counting these as failed edits would misrepresent the trace.

**Limits.** One shell call can contain several edits. Tool-call counts alone cannot establish ease or efficiency. A tool that was never invoked may have been available. This pair cannot tell us which interface generally performs better.

## R3 • What does a shell call tell us about how an agent filters data?

[Read the request](https://github.com/sinetrace/agent-harness-smoke/blob/ab73475c7c5517e8db1056e2faf8635fa87f5b8f/tasks/batchline-quarantine-rate-limit-events/instruction.md). Then open the [OpenCode trace](https://github.com/sinetrace/agent-harness-smoke/blob/ab73475c7c5517e8db1056e2faf8635fa87f5b8f/evidence/public/agent-harness-smoke_batchline-quarantine-rate-limit-events/opencode/trajectory.json) and the [Mini-SWE-Agent trace](https://github.com/sinetrace/agent-harness-smoke/blob/ab73475c7c5517e8db1056e2faf8635fa87f5b8f/evidence/public/agent-harness-smoke_batchline-quarantine-rate-limit-events/mini-swe-agent/trajectory.json). Find their R3 rows in the [focused results](https://github.com/sinetrace/agent-harness-smoke/blob/ab73475c7c5517e8db1056e2faf8635fa87f5b8f/results/batchline-focused/accepted-18/results.json).

Both runs passed, and both used a shell. If we labeled them both “shell”, what differences would we miss?

Trace the event IDs back from the output file. Identify the operation that selected them in each run and distinguish it from sampling the archive or checking a result. Suggest one detail a future summary should capture, with a step from each run to show why it matters.

Write a short Markdown note using this outline. One well-supported difference or similarity is enough.

- **Scope** — task ID and version, run links, harness versions, model and provider.
- **Outcome** — verifier result for each run, with a source.
- **Route** — cite the steps for inspection, filtering, writing and checking in each run. Say “unobserved” where evidence is missing.
- **Recovery** — if a check or action failed, cite the observation, what followed and whether recovery is visible. Do not infer failure from repetition alone.
- **Finding** — one sentence that someone else could verify from those steps.
- **Limit** — one tempting conclusion the evidence cannot support.

## Submit an observation

Check the [contribution guide](../../CONTRIBUTING.md) and existing PRs first. If a comparison is already covered, identify a distinct observation, correction or missing check. Include the evidence in the note so it remains useful after the PR closes.

Add one Markdown file under `research/batchline-focused/observations/`. Give it a descriptive name such as `r3-archive-filtering.md`. You can create the folder in your branch. Link the original public traces and leave the recorded results untouched. Use a structure like this.

```markdown
# R3 — [one question about how the work was done]

Task and version — …
Source runs — [link A] and [link B], with harness, model and provider
Verifier results — [source] and the outcome for each run

| Operation | Run A, step and link | Run B, step and link |
| --- | --- | --- |
| Inspect | … | … |
| Select events | … | … |
| Write output | … | … |
| Verify or recover | … | … |

Finding — …
Limit — …
```

Use the same idea for other tasks, adapting the rows to the question. No fixed number of observations or trace steps is required.

## Review checklist

- [ ] A second reader can locate every cited step and confirm the operation from its arguments and output.
- [ ] The verifier outcome, the observed route and the contributor’s interpretation are clearly separated.
- [ ] The note distinguishes tool availability, actual use and the result of a call. Unknowns are explicit.
- [ ] The claim stays within the two runs. No private logs, credentials or unpublished model content are included.
