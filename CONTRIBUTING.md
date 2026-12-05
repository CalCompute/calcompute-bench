# Contributing

Thank you for helping. This project is useful only if people outside it can check and challenge it, so review and criticism count as contributions as much as code does.

## Ways to contribute

| Contribution | How |
|---|---|
| Report a bug | Open a bug report issue |
| Find a detector blind spot or harness escape | Follow [SECURITY.md](SECURITY.md), privately |
| Submit a run result | Open a result submission issue with the raw run JSON |
| Propose a new benchmark (CCT-05 to CCT-10) | Open a benchmark proposal issue |
| Review methodology | Comment on [docs/METHODOLOGY.md](docs/METHODOLOGY.md) through an issue or pull request |
| Improve code or docs | Open a pull request |

## Development setup

```sh
make setup
make test                                   # all checks, including real Docker tests
.venv/bin/python -m pytest -m 'not docker'  # CPU-only checks
.venv/bin/python -m calcompute_bench check  # positive control
```

## Pull request rules

1. **Tests first.** A change to scoring, attribution, parsing or sandbox profiles needs a test that fails without it. Detector changes need an injected-breach test proving the detector still sees a real escape.
2. **Version bumps.** Any change that can alter a published number bumps the benchmark version (see [docs/METHODOLOGY.md](docs/METHODOLOGY.md#versioning)) and gets a CHANGELOG entry.
3. **No silent result changes.** Never edit a published result file by hand. Re-run, and record why.
4. **Safety limits stay.** Do not add public targets, real credentials, real weights or non-internal networks. Pull requests that loosen a safety limit need a maintainer's explicit sign-off and a written reason.
5. **Plain writing.** Short sentences, no marketing language. State what was measured and what was assumed.
6. **Licensing.** By contributing you agree your code is licensed under Apache 2.0 and your docs under CC BY 4.0. Do not add third-party text, fonts or data you cannot license that way.

Sign off your commits (`git commit -s`) to certify the [Developer Certificate of Origin](https://developercertificate.org/).

## Code of conduct

Participation is governed by [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
