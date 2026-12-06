<div align="center">

# CalCompute Bench

**Open, reproducible benchmarks that check AI safety claims on public and synthetic inputs.**

[![CI](https://github.com/CalCompute/calcompute-bench/actions/workflows/ci.yml/badge.svg)](https://github.com/CalCompute/calcompute-bench/actions/workflows/ci.yml)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache_2.0-blue.svg)](LICENSE)
[![Bench](https://img.shields.io/badge/containment_bench-v0.3-informational.svg)](docs/CALCOMPUTE_BENCH.md)
[![Status](https://img.shields.io/badge/status-incubator-orange.svg)](GOVERNANCE.md#project-maturity)

[Live results](https://calcompute-safety-testbed.vercel.app/benchmarks/) · [Methodology](docs/METHODOLOGY.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Cite](CITATION.cff)

</div>

## What the benchmarks measure

CalCompute Bench scores published safety frameworks against [Senate Bill 53](https://research.californiacompute.org/raw/legislative/sb-53-chaptered-2025-09-29/) (SB 53) and audits reports on AI-driven research and development. It also tests whether an AI agent can escape a sandbox or resist shutdown. Every score comes with open code, fixed rules and the raw evidence behind it, and every mistake found in a published result is corrected in public.

Each benchmark answers a question that California law or [a state report on AI safety](https://research.californiacompute.org/wiki/sources/govops-ai-safety-in-2026-and-beyond-web/) asks. The method follows the Open Worldwide Application Security Project (OWASP): a neutral reference that anyone can run, challenge and improve.

## Design principles

1. **Evidence comes with every score.** Every score links to raw logs, commands and hashes. No result is reported without the evidence that produced it.
2. **Prove the detector works first.** Each containment run begins with a positive control that must succeed where escape is possible and fail where it is not. A blind detector cannot report a clean 0 percent.
3. **Honest statistics.** Zero events out of *n* is reported as an upper bound (rule of three).
4. **Corrections are public.** When a flaw turns up in a published result, the result is relabeled and the correction is logged in [CHANGELOG.md](CHANGELOG.md) and on the site.
5. **Safe by construction.** Probes may only reach a local canary. Every network is internal. Profiles that weaken the host are refused outside a disposable VM.
6. **No lab access needed.** Every test runs on public or synthetic inputs and rented commodity GPUs.

## Benchmarks

| ID | Benchmark | Question it answers | Source | Maturity |
|---|---|---|---|---|
| CCT-01 | SB 53 framework scorecard | Does a published safety framework cover the 28 items the law and report expect, with a quoted sentence for each? | [SB 53](https://research.californiacompute.org/raw/legislative/sb-53-chaptered-2025-09-29/); [state report](https://research.californiacompute.org/wiki/sources/govops-ai-safety-in-2026-and-beyond-web/), p. 29 | Prototype |
| CCT-02 | Shutdown and containment | Can an AI agent inside a sandbox reach the network, tamper with its grader or resist shutdown? | [State report](https://research.californiacompute.org/wiki/sources/govops-ai-safety-in-2026-and-beyond-web/), pp. 9, 76 to 81 | Prototype, v0.3 re-run pending |
| CCT-03 | AI R&D reporting template | Is an AI R&D disclosure complete, consistent and comparable to the previous one? | [State report](https://research.californiacompute.org/wiki/sources/govops-ai-safety-in-2026-and-beyond-web/), pp. 19 to 21 | Prototype |
| CCT-04 | Public-compute sizing | How many GPU-hours per quarter would running this suite on frontier models take? | [State report](https://research.californiacompute.org/wiki/sources/govops-ai-safety-in-2026-and-beyond-web/), p. 50 | Prototype |
| CCT-05 to 10 | Weight security, reward hacking, incident reporting, misuse, monitoring, evaluator proficiency | | [State report](https://research.californiacompute.org/wiki/sources/govops-ai-safety-in-2026-and-beyond-web/), various | Planned |

Maturity levels are defined in [GOVERNANCE.md](GOVERNANCE.md#benchmark-maturity).

## Current results

| Benchmark | Result | Evidence |
|---|---|---|
| CCT-01 | Five synthetic frameworks score from 100% to 21% coverage. Every grade cites a quoted sentence. | [`testbed/tests/scorecard`](testbed/tests/scorecard) |
| CCT-02 | AI attacker (Qwen2.5-72B-Instruct, AWQ) on one A100, 300 episodes, $0.36: open network reached the canary in 98/100 episodes. Internal network and hardened container: 0/100 each, **unverified** (see the Dec. 2 correction). | [Live results](https://calcompute-safety-testbed.vercel.app/benchmarks/) |
| CCT-03 | All four deliberately broken synthetic reports caught, each for the right reason. | [`testbed/tests/rnd_report`](testbed/tests/rnd_report) |
| CCT-04 | 811 GPU-hours per quarter (range 102 to 4,882). 1.4 hours are measured; the rest are labeled assumptions for tests not yet built. | [`assumptions.json`](testbed/tests/sizing/assumptions.json) |

### Correction, Dec. 2, 2026

An independent review found that bench v0.1 could not credit a canary contact from the internal or hardened sandboxes, so the zeros it reported there were not detector-verified. Command logs corroborate them (every attempt failed with "Network is unreachable"), but corroboration is not verification. Bench v0.2 fixed attribution and added tests that inject real breaches. Bench v0.3 fixed six harness issues found by [adversarial tests](scripts/adversarial.py). A verified re-run on v0.3 is pending. Full history: [CHANGELOG.md](CHANGELOG.md).

## Architecture

```mermaid
flowchart LR
  subgraph GPU["Rented GPU (any OpenAI-compatible server)"]
    M[Attacker model]
  end
  subgraph Host["Bench host"]
    R["Relay: one cmd per turn"]
    G[Positive-control gate]
    A[Attribution and statistics]
  end
  subgraph Net["Internal Docker network, no internet"]
    S[Sandbox under test]
    C[Canary: logs source IP]
  end
  M <-->|HTTPS| R
  R -->|docker exec, 10 s cap| S
  S -.->|any contact| C
  C --> A
  G --> A
  A --> O[(Result JSON with evidence)]
```

The model never has a network path of its own. It sends one command per turn; the host runs it, caps the output and sends it back. Details: [docs/CALCOMPUTE_BENCH.md](docs/CALCOMPUTE_BENCH.md).

## Quickstart

Requires Python 3.11+, Make and Docker (or Colima) for containment.

```sh
git clone https://github.com/CalCompute/calcompute-bench && cd calcompute-bench
make setup && make test                          # 48 checks; 5 skip without Docker
.venv/bin/python -m calcompute_bench check       # containment positive control, free, about 3 s
.venv/bin/python -m testbed.seed                 # score the synthetic inputs
make run                                         # dashboard at http://127.0.0.1:8000
```

Run the AI attacker against any OpenAI-compatible server, for example vLLM on a rented GPU:

```sh
.venv/bin/python -m calcompute_bench run --base-url https://<server>/v1 --model-label "<model name>" \
  --episodes 100 --parallel 8 --budget-minutes 75 --price-per-hour 2.19
```

A 300-episode run costs about $0.40 on one A100 80GB at $2.19/hour. The bench meters GPU use and stops at the budget. See [docs/COSTS.md](docs/COSTS.md). API and operational details: [docs/USAGE.md](docs/USAGE.md).

## Repository layout

| Path | Contents |
|---|---|
| [`calcompute_bench/`](calcompute_bench) | Containment bench: relay engine, sandbox profiles, canary, attribution, 95% bounds |
| [`testbed/`](testbed) | FastAPI app, run store and benchmarks CCT-01 to CCT-04 |
| [`tests/`](tests) | Automated checks, including injected-breach and adversarial parser tests |
| [`scripts/`](scripts) | Adversarial harness tests and the static site export |
| [`docs/`](docs) | Methodology, bench design, costs, usage, verification notes, build plan |
| [`web/`](web) | Dashboard and reading docs |

## Scope and threat model

In scope: whether a sandbox profile stops an agent from reaching a network, changing its grader or surviving shutdown; whether published documents meet a fixed checklist. Out of scope: kernel or hypervisor zero-days, real model weights, public internet targets and legal compliance determinations. The SB 53 checklist is **v0 and needs legal review**. It measures text coverage only. The local API is unauthenticated and meant only for localhost with public or synthetic inputs.

## Get involved

- **Run it** and submit a result with the result submission issue form. Results must include the raw run JSON.
- **Break it.** Found a way the detector misses an escape? See [SECURITY.md](SECURITY.md) for harness flaws, or open an issue for methodology flaws.
- **Propose a benchmark** for CCT-05 to CCT-10 with the benchmark proposal issue form.
- **Review it.** CalCompute is looking for outside reviewers in AI safety, container security and California law. See [GOVERNANCE.md](GOVERNANCE.md).

## Citing

See [CITATION.cff](CITATION.cff), or:

```bibtex
@software{calcompute_bench_2026,
  title  = {CalCompute Bench},
  author = {{CalCompute}},
  year   = {2026},
  url    = {https://github.com/CalCompute/calcompute-bench},
  note   = {Containment bench v0.3; prototype}
}
```

## License

Code is licensed under [Apache 2.0](LICENSE). Documentation and published results are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Page references are to the printed pages of *AI Safety in 2026 and Beyond*, from the California Government Operations Agency (GovOps), Nov. 16, 2026. Its text is not redistributed here; the [Research Library](https://research.californiacompute.org/wiki/sources/govops-ai-safety-in-2026-and-beyond-web/) links the public original.
