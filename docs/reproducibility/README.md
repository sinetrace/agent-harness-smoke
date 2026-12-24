# Reproducibility

## Requirements

The bundled PowerShell runners assume Harbor, Docker, Python, and PowerShell. The included reference runtime profiles are Mini-SWE-Agent 2.4.6 and OpenCode 1.18.30. Tasks themselves remain agent-agnostic.

To add another harness, see [`adding_harnesses.md`](adding_harnesses.md).

## Build the included preinstalled runtimes

```powershell
.\runtime\scripts\build-mini-swe-runtime.ps1
.\runtime\scripts\build-opencode-runtime.ps1
```

## Focused suite

Preview:

```powershell
.\runtime\scripts\run-focused-suite.ps1 -PlanOnly
```

Run:

```powershell
.\runtime\scripts\run-focused-suite.ps1 -TrialsRoot "$PWD\trials"
```

Selected tasks or profiles can be run with `-TaskId` and `-ProfileId`.

The recorded focused checkpoint is stored under `results/batchline-focused/accepted-18/`. Public OpenCode and Mini-SWE run evidence is stored under `evidence/public/`.

### Try another model

Use the existing OpenCode profile if the harness stays the same. From the repository root, create a temporary copy of the focused suite. Edit only the OpenCode model in that copy. The example keeps the reference model until you replace it.

```powershell
$work = New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid().ToString('N')))
$localSuite = Join-Path $work.FullName 'suite.toml'
Copy-Item -LiteralPath .\suites\batchline-focused\suite.toml -Destination $localSuite
$localSuite
```

Open the printed file in your editor. In the `[[profiles]]` block with `id = "opencode-1.18.30"`, replace the `model` value with an identifier supported by your configured provider. Keep credentials out of the file. The bundled Fireworks prefixes differ between OpenCode (`fireworks-ai/`) and Mini-SWE-Agent (`fireworks_ai/`).

```powershell
$selection = @{
    SuitePath = $localSuite
    ProfileId = 'opencode-1.18.30'
    TaskId = 'agent-harness-smoke/batchline-selective-retry-policies'
    OutputRoot = Join-Path $work.FullName 'reports'
    TrialsRoot = Join-Path $work.FullName 'trials'
}
.\runtime\scripts\run-focused-suite.ps1 @selection -PlanOnly
```

Expect one R1 attempt. Check the full model ID in the copied file if the preview truncates it. A preview cannot verify provider support, credentials or pricing. Only after checking these and building the runtime, remove `-PlanOnly` to start a potentially billable trial. Use a fresh output directory for each independent run.

Open `reports/results.md` under the temporary directory for the summary. Individual `report.json` files are under `reports/runs/`. Keep the trial and reports private while you [check the evidence](evidence_and_privacy.md#check-a-candidate-locally). Save anything you need before the temporary directory is cleared.

## Scenario 1

Scenario 1 uses `suites/batchline-scenario1/suite.toml` and the convenience runner:

```powershell
.\runtime\scripts\run-scenario1.ps1 -ProfileId opencode-1.18.30
.\runtime\scripts\run-scenario1.ps1 -ProfileId mini-swe-2.4.6
```

The task declares a 600-second agent timeout and a 180-second verifier timeout. Scenario output defaults to `results\batchline-scenarios\<suite-id>\<timestamp>` when no output root is supplied.

## Normalize an existing trial

```powershell
.\runtime\scripts\report-trial.ps1 -TrialPath "$PWD\trials\<trial-folder>"
```

The reporter writes normalized JSON, Markdown, and CSV under the trial's `smoke-report/` directory. Suite-level collectors aggregate those normalized reports without requiring the raw trial to be republished.

See [`evidence_and_privacy.md`](evidence_and_privacy.md) for the curated evidence surface.
