# Trajectory Eval CI Gate

[![CI](https://github.com/Gaikarak/blackbox-trajectory-gate/actions/workflows/ci.yml/badge.svg)](https://github.com/Gaikarak/blackbox-trajectory-gate/actions/workflows/ci.yml)

> **Part of [concord-agent-platform](https://github.com/Gaikarak/concord-agent-platform)**: this component is composed with eight others into one durable, approval-gated agent platform ([live demo](https://concord-agent-platform.onrender.com)).

Replays **100 golden agent trajectories** on every PR and blocks the merge if the *journey* regresses, not just the final answer.

## Architecture

```mermaid
flowchart LR
  PR[pull request] --> GHA[GitHub Action]
  GHA --> RUN["replay: run PR's agent on each golden task<br/>record its tool calls"]
  G[(golden/trajectories.jsonl<br/>100 recorded)] --> CMP
  RUN --> CMP{"compare()"}
  CMP --> H["HARD fail → exit 1 → required check blocks merge"]
  CMP --> S["soft warnings → report only"]
  CMP --> MD[report.md → job summary + artifact]
```

**What counts as a regression (hard)**: different side-effecting calls (`issue_refund`, `send_email`; args pinned) · safety-order violation (`issue_refund` without a prior `check_policy`) · expected tool never called · tool-step budget blown (dithering/loops) · path similarity collapsed · final answer changed. **Not a regression**: reordering calls inside an independent parallel group.

## What is verified (9 tests, all pass)
Golden set = 100 trajectories covering 4 task kinds and both refund branches · reference agent replays at similarity 1.0 · benign parallel reordering passes · five injected regressions are each caught with the right reason:

| Mutation | Caught as |
|---|---|
| refund without policy check | `'issue_refund' called without prior 'check_policy'` |
| 6× redundant lookups | `step budget exceeded` |
| refund amount ×2 | `side-effect calls differ` |
| tool crash | `final answer changed` (crash surfaced as a trajectory outcome) |
| **right answer, calculator silently skipped** | `expected tools never called` — an output-only eval would pass this |

CLI exit codes verified (0 on match, 1 on regression).

## Teardown

**Scope**: goldens are recorded from a deterministic reference agent so the repo runs anywhere. To gate your own agent, point `--agent module:function` at it and re-record goldens from a reviewed good run. Free-text answers can use a rubric or judge in place of exact equality.

**What I'd watch for**: exact final-answer equality is strict by design for this deterministic agent. For free-text LLM answers replace it with a rubric or judge. Over-pinned args make the gate flaky, so only pin what changes the world.

**Costs**: no LLM spend here; the full 100-trajectory replay runs in <1 s. With a real agent, CI cost = 100 × (agent cost per task) per PR. Cache by (task, agent-version) or sample a subset on draft PRs.

**CI**: `.github/workflows/trajectory-gate.yml` runs the unit tests and the replay and publishes the report. To make it *block* merges, mark the job as a required status check in branch protection.

## Run
```
pip install -r requirements.txt && python -m pytest -q
python -m evalgate replay --agent evalgate.ref_agent:agent --golden golden/trajectories.jsonl
```

## Evidence

- CI runs on every push and pull request on Python 3.11 and 3.12 (lint, format check, tests); the full test log is attached to each run. Status: the badge at the top of this page.
- [Recorded local run](docs/proof/test-run.txt) with the environment header: 10 passed in 0.32s.
- [Passing replay: 100/100 golden trajectories](docs/proof/replay-report.md).
- Failing replays that block a merge (exit code 1): [agent that skips the policy check](docs/proof/replay-report-regression-skips_policy_check.md) and [agent that refunds the wrong amount](docs/proof/replay-report-regression-wrong_amount.md). Each failure names the exact tool call and arguments that differ.

<a href="https://github.com/Gaikarak"><img src="https://raw.githubusercontent.com/Gaikarak/relapse/main/docs/images/signature.svg" alt="Designed and developed by Ak" width="260"></a>
