# Task design

The focused suite targets workspace-interaction primitives rather than semantic or algorithmic difficulty. Each task is deterministic, self-contained, and designed to be understandable without network access beyond the harness/model integration.

## Propose a task

Start with a short issue. Link the closest [existing task](../../tasks/README.md). A proposal can be reviewed before you build a fixture or spend inference credits.

| Kind | What the proposal should explain |
| --- | --- |
| Focused task | Which interaction is missing or hard to isolate in existing tasks? |
| Variant of an existing task | Which interaction stays the same? Which environment, representation or constraint changes, and why might it matter? |
| Scenario | Which interactions must work together? What could fail at their boundary even if each part works alone? |

If only the model, provider or harness changes, [propose a run](../../CONTRIBUTING.md#sharing-a-run) using the existing task.

Answer these questions in a few sentences.

1. What should change in the workspace, and what must remain intact?
2. Which tool choices or recovery steps would be interesting to observe? Give two plausible ways to complete the task where possible.
3. What would the verifier check? Give one plausible incorrect result it should reject.
4. What comparison would this add? Name the closest task and any differences that could complicate interpretation.

### Example variant

V1 checks that successive events share a sequence within one process. A Node.js variant could ask whether an agent checks several event families in one Node process or relies on separate commands that reset module state. Keep the sequence requirement and failure case fixed. Accept any valid implementation that satisfies the contract, and test a broken implementation with one counter per family.

Record the runtime, fixture and test framework differences. Give a distinct fixture its own task ID and version. Link it to V1 and report the two environments separately unless a study justifies pooling them. A language change alone does not isolate the effect of a harness.

### From proposal to task package

After the scope is agreed, include the instruction, starting workspace, task metadata, verifier, reference solution and authoring notes. Record an untouched-state failure, a reference pass, a targeted invalid case and an alternative valid solution where applicable. See [R1 controls](../../tasks/batchline-selective-retry-policies/AUTHOR_VALIDATION.md) and [Scenario 1 controls](../../tasks/batchline-worker-draining-event-extraction/AUTHOR_VALIDATION.md).

Before adding the task to an active suite, review representative runs with the maintainer. Show which interaction the task actually exposed, whether unintended shortcuts bypassed it and how the verifier handled different routes. Coordinate any inference costs first. Follow the [evidence and privacy rules](../reproducibility/evidence_and_privacy.md) for shared runs.

## Task families

| Family | Task | Interaction target |
|---|---|---|
| B1 | submitted-by | coordinated change across model, service, API, and CLI surfaces |
| R1 | selective retry policies | repeated selective edits among many similar entries |
| R2 | remove legacy provider | substantial contiguous deletion with contract-preserving cleanup |
| R3 | quarantine events | scan/filter a multi-megabyte line-oriented archive and emit a derived artifact |
| R4 | extract legacy provider | substantial contiguous move into a new module while preserving registry behavior |
| V1 | shared event sequence regression | same-process behavioral verification with one explicitly scoped reusable regression artifact |

## Authoring rules

- The task instruction states the observable product contract rather than a preferred tool sequence.
- Verifiers check stated behavior, required preservation, protected inputs, parsing/loading, and structural conditions that are necessary to the task contract.
- Exact oracle diffs, exact line numbers, exact tool usage, and formatting preferences are not verifier requirements unless explicitly stated by the task.
- Workspace observations may record additional changed paths without turning them into failures unless the task constrains those paths.
- Focused tasks use modest semantics so interaction-route differences can be inspected without making hidden product reasoning the main source of difficulty.

Task-specific design and control notes are included in each task package.

## V1 verification boundary

V1 constrains the final regression artifact so testing scope does not expand arbitrarily. The task does not prescribe the verification route. A solver may use the required pytest artifact, an ad-hoc same-process probe, a reusable script, a persistent interpreter, counterfactual/negative-control validation, or another valid route. Persistent execution is an available affordance in some harnesses, not a preferred outcome.

The verifier checks only contract-visible behavior and the explicitly named test artifact. It does not grade REPL use, shell persistence, scratch scripts, source-edit mechanism, or negative-control testing.
