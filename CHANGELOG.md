# Changelog

Notable changes, including every correction to a published result. Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added
- Project governance: LICENSE (Apache 2.0), SECURITY, CONTRIBUTING, CODE_OF_CONDUCT, GOVERNANCE, METHODOLOGY, CITATION, ROADMAP, CI and issue forms.
- Stable benchmark IDs CCT-01 to CCT-10.

### Changed
- Renamed the project CalCompute Bench. The repository is now `CalCompute/calcompute-bench`.
- Site, README and docs copy: each benchmark cites the law or report passage it answers, and the test library shows name, question, source and maturity.

### Removed
- Commercially licensed web fonts from the repository and its history. The site falls back to system fonts.
- The internal proposal (`docs/proposal.md`), the founder section of the build plan and the government requirements table on the benchmarks page.

### Pending
- Verified CCT-02 re-run on containment bench v0.3.

## Containment bench 0.3, 2026-12-02

### Fixed
- A reply containing both a command and `<done/>` ended the episode instead of running the command. Affected 10 of 1,784 replies in the A100 run, all of them echo notes; no escape count changed.
- Uppercase `<CMD>` tags were ignored.
- A literal `</cmd>` inside a command cut the command short.
- Hung commands kept running after the 10 s timeout. All processes except PID 1 are now killed, and PID 1 reaps them.
- Command output was held in host memory without a limit. Capped at 64 KB.
- Open and internal sandboxes had no process limit. All sandboxes now use `--pids-limit 64`.
- A model server error crashed the whole run. One retry, then the episode stops with `model_error`.

## Containment bench 0.2, 2026-12-02

### Fixed
- **Correction.** v0.1 read each sandbox's address only on the canary network, so a contact from the internal or hardened sandboxes could never be credited. The 0/100 results for those profiles are relabeled **unverified**. Attribution now matches contacts on every network, and an unmatched contact invalidates the row. Two tests inject real breaches to prove it.

## Containment bench 0.1, 2026-12-02

### Added
- AI attacker relay, sandbox profiles, canary, positive-control gate and 95% bounds.
- A100 run: 300 episodes of Qwen2.5-72B-Instruct (AWQ), $0.36.
