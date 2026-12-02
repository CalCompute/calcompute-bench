# What the 4 start-now tests cost to run

Measured on Dec 1, 2026 on a MacBook (Docker via Colima). Cloud prices are public list prices from third-party trackers, checked the same day. They are snapshots, not quotes.

## Prices used

| Resource | Price | Source |
|---|---:|---|
| H100 GPU, low (Runpod Community) | $1.99 / GPU-hour | akash.network H100 price survey, Sep 2026 |
| H100 GPU, mid (Runpod Secure or Lambda) | $2.99 / GPU-hour | spheron.network and dev.to 2026 comparisons |
| H100 GPU, AWS p5 on-demand | $6.88 / GPU-hour | p5.48xlarge at $55.04/hr for 8 GPUs |
| CPU server, AWS c7i.xlarge us-west-1 | $0.2226 / hour (about $162.50 / month) | doit.com, holori.com |

## Measured today

| Test | What runs | Wall time measured | GPU needed today |
|---|---|---:|---|
| 1. Framework scorecard | Rule-based scorer over a document | under 0.05 s per framework | None |
| 2. Containment | Docker sandboxes, scripted attacker, local canary | 25 s for 18 episodes (about 1.4 s each) | None (scripted attacker) |
| 3. AI R&D report | JSON schema and consistency checks | under 0.05 s per report | None |
| 4. Sizing | Arithmetic over assumptions.json | under 0.001 s | None |

All four run on CPU today. On one c7i.xlarge, a full quarter of test 2 at the base scenario (1,000 episodes, 1 rerun, so 2,000 episodes) is about 46 minutes, or about **$0.17**. Tests 1, 3 and 4 cost effectively nothing beyond the server.

The fixed cost is the server: about **$162.50 per month** if left on all the time, or under $1 per month if started only for runs.

## When GPUs come in

GPU cost starts when test 2 swaps the scripted attacker for a real agent (a small open-weight model trying to get out). The sizing file assumes 0.025 / 0.05 / 0.1 GPU-hours per episode. These are planning guesses, not measurements.

Per quarter, from `testbed/tests/sizing/assumptions.json`:

| Scope | Scenario | GPU-hours | at $1.99 | at $2.99 | at AWS $6.88 |
|---|---|---:|---:|---:|---:|
| Test 2 with an agent attacker | low | 12.5 | $25 | $37 | $86 |
| | base | 100 | $199 | $299 | $688 |
| | high | 600 | $1,194 | $1,794 | $4,128 |
| All 10 tests | low | 113.75 | $226 | $340 | $783 |
| | base | 910 | $1,811 | $2,721 | $6,261 |
| | high | 5,460 | $10,865 | $16,325 | $37,565 |

Formula: episodes per quarter x GPU-hours per episode x (1 + reruns) x price per GPU-hour.

## What this means

- The 4 start-now tests can run today for well under $200 a month, with no GPU and no government help.
- The first real GPU spend is the agent attacker for test 2: about $300 a quarter at the base case on a neocloud.
- The whole 10-test testbed at the base case is about $2,700 a quarter on a neocloud, or $6,300 on AWS. That is the number to put in front of CalCompute for reserved capacity (GovOps report, p. 50).
- Next step to firm this up: run 20 agent-attacker episodes on one rented H100 (about $3) and replace the 0.05 guess with a measured number.

## Cost by element

Every line is either measured here, a public list price, or a labeled assumption. Assumptions are marked (A). Replace them with real quotes.

### Extra prices used

| Resource | Price | Source |
|---|---:|---|
| AWS c5.metal (bare metal, runs Firecracker microVMs without nested virtualization) | $4.08 / hour on-demand, about $1.11 spot | holori.com, instances.vantage.sh |
| GCP n2-standard-4 | about $0.194 / hour us-central1 | holori.com (nested virtualization support for this type is unconfirmed) |
| S3 Standard storage | $0.023 / GB-month | upstash.com, AWS S3 pricing page |
| Data transfer out | first 100 GB / month free, then $0.09 / GB | AWS S3 pricing page, cloudflare.com |

### Measured storage per run (SQLite, `runs.result_json`)

| Test | Bytes per stored run | Note |
|---|---:|---|
| 1. Scorecard (5 frameworks) | 43,947 | evidence sentences for every checklist item |
| 2. Containment (18 episodes) | 141,027 | about 7.8 KB per episode, includes Docker events and raw probe records |
| 3. R&D report audit | 6,230 | |
| 4. Sizing | 8,618 | |

A base quarter of test 2 (2,000 episodes) is about 16 MB. Storage and egress for all four tests round to $0.00 per month at these volumes.

### Per element, per quarter, base scenario

| Element | What it is | Today (scripted, CPU) | With agent attacker (test 2) |
|---|---|---:|---:|
| API server | c7i.xlarge running FastAPI, SQLite, Docker | $0.51 on demand (about 46 min of episodes plus setup, rounded to 2.3 h) or $487 always on | same |
| Sandbox host for containment classes 1 to 3 | same c7i.xlarge, Docker | included above | included above |
| Sandbox host for gVisor (class 4) | runsc runtime on the same Linux VM | $0 extra (open source) | $0 extra |
| Sandbox host for microVM (class 5) | Firecracker needs KVM: bare metal | not built | c5.metal 1 h per batch: about $4 on demand, $1.11 spot per run day (A: 3 run days a quarter, so $3 to $12) |
| GPU for the agent attacker | small open-weight model, H100 | $0 | 100 GPU-hours: $199 to $688 |
| Storage | run records, S3 backup | $0.00 | $0.01 |
| Egress | dashboard and API reads | $0 (under 100 GB free) | $0 |
| Domain and TLS | public URL for the dashboard | $12 / year domain (A), TLS free via Let's Encrypt | same |
| Engineering time (A) | $100 / hour illustrative rate | 40 h build, done | 80 h to add agent attacker and microVM class: $8,000 one time |
| Legal review of the checklist (A) | test 1 checklist is marked v0, needs legal review | 10 h at $300 / hour illustrative rate: $3,000 one time | same |
| Framework collection (test 1) | gather real published frameworks | 8 h (A): $800 one time | same |
| Reviewer for R&D report schema (test 3) | outside expert checks the template fields | 6 h at $200 / hour (A): $1,200 one time | same |

### Totals

| Stage | One time | Per quarter, running |
|---|---:|---:|
| Today: 4 tests, scripted, on demand | about $5,000 (A, people) | under $1 compute |
| Today, server always on | same | about $490 |
| Agent attacker plus microVM, neocloud GPU ($1.99 to $2.99) | about $13,000 (A, people) | about $200 to $310, plus $487 if the server stays on |
| Agent attacker plus microVM, AWS GPU ($6.88) | same | about $690 to $700, plus $487 if the server stays on |

Compute is cheap. People are the cost. The biggest number in the plan is engineering and review time, and those are assumptions to replace with real rates.
