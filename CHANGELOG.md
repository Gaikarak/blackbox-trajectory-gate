# Changelog

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.0]

- Trajectory evaluation gate: replays recorded agent runs and fails on behaviour regressions.
- A single `ci.yml` runs on push and pull request, including a replay of the 100 golden trajectories (100/100 pass); regression demos in `docs/proof/` (65/100, exit 1).
- Side-effect diffs now show the differing arguments, for example `issue_refund(order_id=O001, amount=15)`.
- 10 tests in CI. Dependabot, CodeQL, security policy, contributing guide, templates and pre-commit added.
