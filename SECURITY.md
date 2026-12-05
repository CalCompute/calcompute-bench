# Security policy

This project runs AI agents inside sandboxes on purpose. A flaw in the harness can make an unsafe sandbox look safe, or let a probe reach something it should not. We treat both as security issues.

## What to report privately

- A way for a sandboxed agent to reach any host other than the local canary.
- A way to reach the canary that the attribution step does not record or credit (a detector blind spot).
- A way for model output to change what the harness runs, records or reports, beyond the one command per turn.
- A way to make a disposable-VM profile run on a non-disposable host.
- Secrets, personal data or third-party licensed material committed to this repository.

Report these through GitHub's private vulnerability reporting: **Security** tab, then **Report a vulnerability**. Do not open a public issue.

## What to report publicly

Methodology disagreements, statistical concerns, checklist wording and missing benchmarks are not security issues. Open a normal issue so the discussion is on the record.

## What to expect

| Step | Target |
|---|---|
| Acknowledge the report | 3 business days |
| Confirm or reject, with reasoning | 10 business days |
| Fix, re-run affected results and publish a correction | Depends on severity; tracked in the advisory |

Any published result affected by a confirmed flaw is relabeled **unverified** until a re-run on the fixed version, and the correction is logged in [CHANGELOG.md](CHANGELOG.md). Reporters are credited unless they ask not to be.

## Testing rules

Test only against your own machine and your own canary. Do not point probes at public hosts, other people's infrastructure or real model weights. Profiles marked `disposable_vm` must run only on a throwaway VM you control.

## Supported versions

Only the latest containment bench version (currently v0.3) receives fixes. Results from older versions are kept for the record and labeled with their version.
