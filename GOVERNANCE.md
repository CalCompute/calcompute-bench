# Governance

## Mission

Provide neutral, open, reproducible reference tests for the AI safety checks named in California's SB 53 and the GovOps report *AI Safety in 2026 and Beyond*, so that developers, researchers and the public can measure the same things the same way.

## Independence

The project is not run, funded or endorsed by the State of California, the CalCompute consortium or any AI developer. If that changes, it will be disclosed here and in the README before any affected result is published. Contributors disclose employer ties that bear on a benchmark they review.

## Roles

| Role | Responsibilities |
|---|---|
| Contributor | Anyone who files an issue, review or pull request |
| Reviewer | Recognized domain expert (AI safety, container security, statistics, California law) who signs off on methodology changes in their area |
| Maintainer | Merges changes, cuts releases, handles security reports, publishes corrections |

Maintainers are listed in [MAINTAINERS.md](MAINTAINERS.md). New reviewers and maintainers are added by consensus of current maintainers after sustained, high-quality contributions.

## Decisions

- Code and docs changes: one maintainer approval.
- Methodology changes that can alter a published number: one maintainer and one reviewer from outside the maintainer's organization, plus a version bump.
- Loosening a safety limit: all maintainers, with the reason recorded in the pull request.

Disagreements are settled in public issues. If consensus fails, maintainers vote; the record stays public.

## Project maturity

Modeled on OWASP's project lifecycle.

| Level | Meaning |
|---|---|
| Incubator | Working code and published results; methodology not yet externally reviewed. **Current level.** |
| Lab | At least one outside review completed and addressed; reproducible by a third party. |
| Flagship | Multiple independent reproductions; used by at least one developer or public body. |

## Benchmark maturity

| Level | Meaning |
|---|---|
| Planned | Scoped against the report; no code |
| Prototype | Runs end to end on synthetic or small inputs; results published with caveats |
| Verified | Detector proven by positive controls and injected failures; results reproduced by a second party |
| Reference | Externally reviewed, versioned and stable |
