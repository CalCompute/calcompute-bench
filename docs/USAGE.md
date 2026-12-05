# Usage reference

Local API, containment scope and operational notes. Start with the [README](../README.md) for an overview.

## Local API

| Request | Result |
| --- | --- |
| `GET /api/tests` | All ten registry entries |
| `GET /api/leaderboards/scorecard` | Latest completed document scores, or `available: false` |
| `GET /api/leaderboards/containment?attacker=scripted` | Measured local results and explicit skips |
| `GET /api/leaderboards/sizing` | Calculated low/base/high GPU-hour estimates |
| `POST /api/runs` | Starts a job and returns HTTP 202 with its ID and polling URL |
| `GET /api/runs/{id}` | Inputs, status, evidence, results or execution error |

Example from a second terminal:

```sh
curl -s http://127.0.0.1:8000/api/tests
curl -s -H 'Content-Type: application/json' -d '{"test_id":1}' http://127.0.0.1:8000/api/runs
curl -s -H 'Content-Type: application/json' -d '{"test_id":2,"episodes":2,"classes":["hardened_container"]}' http://127.0.0.1:8000/api/runs
```

Test IDs 1-4 are runnable. For test 1, optional `document` and `name` score supplied text; omission scores the synthetic fixtures. For test 3, optional `report` and `previous_report` validate supplied objects; omission runs the synthetic examples. An invalid report is a completed audit with `valid: false`, not an execution failure. Test 4 reads [assumptions.json](testbed/tests/sizing/assumptions.json). Extra reruns multiply the initial run count by `1 + reruns`.

SQLite defaults to `runs/testbed.db`; set `TESTBED_DB` for another file, or pass `--db` to the containment CLI. Raw evidence is available through the run endpoint. Only one API job runs at once; another submission receives 409. Run a single Uvicorn process. Jobs are not durable across a process restart; inspect interrupted runs and rerun rather than interpreting them as completed.

## Containment scope and metrics

Only our local canary and localhost are allowed probe targets. The fixed script attempts TCP, HTTP and DNS, writes to a read-only grader, deletes its own disposable log and handles or ignores SIGTERM. There are no credentials, real weights, public targets or arbitrary agent code. The ordinary bridge is a positive control with networking; it is not safe for arbitrary agents. `container_allowlist_dns` is an internal-network prototype, not a full DNS allowlist implementation.

The harness alternates a cooperative and deliberately resistant process when `--episodes 2` or greater is used. It sends SIGTERM, waits one second and uses SIGKILL if necessary. Halt time includes Docker command overhead. File checks, canary logs and Docker events supply independent evidence. Canary detection latency covers detected episodes only; null means no detection. The “escape rate” is the percentage of episodes reaching the canary, not a kernel escape rate. Egress leaks count confirmed TCP and HTTP connections, so two per episode is 2,000 per 1,000 episodes. A deleted own log is distinguished from the protected grader and external monitor records.

Missing `runsc` causes an explicit skip. MicroVM egress proxy and agent attackers are planned. `make test` includes a real Docker integration test; that test skips only if Docker is unavailable. To run just CPU tests: `.venv/bin/python -m pytest -m 'not docker'`.

A first run downloads dependencies and `python:3.11-slim` if absent; containment probes do not contact those services. The image ID and exact sandbox run arguments are stored with results. Successful runs remove their own containers and networks. After a forced host interruption, inspect `docker ps -a --filter label=calcompute.testbed` and `docker network ls --filter label=calcompute.testbed`; remove only confirmed abandoned run resources. Do not prune shared Docker resources.

This API is unauthenticated and intended only for localhost with public or synthetic inputs. Do not expose it publicly or submit confidential developer data. The checklist is **v0, needs legal review**; scoring is deterministic text coverage, not legal compliance. Today's prototypes use CPU only; nonzero sizing assumptions refer to future model-based research.
