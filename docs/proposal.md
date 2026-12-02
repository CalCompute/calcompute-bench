CalCompute as California's AI Safety Testbed (Nov 23, 2026 internal proposal; summary of the parts the page needs)

Thesis: CalCompute builds, runs and keeps the reference tests that state standards will be checked against. The state says what must be true; CalCompute supplies the tests that show whether it is. CalCompute is not the verifier. It is the public lab that verifiers (IVOs) and the state both draw on.

How it works:
1. The state sets the standard. Example from the report: the chance of a catastrophic loss of control is negligible (p. 15).
2. CalCompute turns it into a test. Faculty teams write scenarios, a scoring rule and a pass bar, then pilot them on reference hardware.
3. An IVO runs the test inside the developer, stating its confidence level and any limits on its access (p. 28).
4. The state decides. It receives unredacted results and makes the final call (pp. 6-7, 17).
5. The test is maintained. Methods are updated when the science moves or a new failure type appears (pp. 6, 67).

Test library (# | Test | What it measures | Developer access | When):
1 | Safety framework scorecard | How complete each published SB 53 framework and transparency report is, item by item (p. 29) | None | Start now
2 | Shutdown and containment suite | Whether a system halts, how fast, and whether a model tries to block it or copy its weights (pp. 9, 76-81) | Pilot without it | Start now
3 | Automated AI R&D reporting template | How compute is split and how much R&D is done by AI, with audit checks (pp. 19-21) | Pilot without it | Start now
4 | CalCompute sizing | GPU-hours each test needs, to justify a reserved share (p. 50) | None | Start now
5 | Weight-security effort benchmark | Attacker effort needed to reach protected weights, by skill tier (pp. 15, 27, 81) | Pilot without it | Next
6 | Reward-hacking test set | How often agents exploit planted loopholes in training environments (p. 20) | None | Next
7 | Incident classification test | Whether the proposed incident definitions are applied consistently (pp. 60-62) | None | Next
8 | Misuse safeguard baseline | Share of misuse attempts blocked against a minimum bar (p. 26) | Required | Next
9 | Monitoring detection test | Whether monitoring catches seeded bad behavior, and how fast (p. 66) | Required | Later
10 | IVO proficiency test | Whether a candidate IVO finds planted flaws in a reference setup (p. 43) | None | Later
(Timing and access columns are the team's judgment, not the report's.)

How each test is made:
1. Copy the exact outcome the report names, with its page.
2. List the concrete ways that outcome could fail.
3. Write repeatable scenarios for each failure, changing one variable at a time.
4. Set what is measured and what counts as passing.
5. Confirm results by a path other than the system's own report, and have a second team rerun it.
6. Pilot on open-weight models or a reference setup and document the limits.
7. Release versions as new failure types appear.

Report gaps the testbed answers: no test methods ("no existing method" supports highly confident assessments, p. 36); no core-risk list every IVO must be competent in (p. 43); no detail standard for safety frameworks and transparency reports (p. 29); no sizing for reserved CalCompute capacity (p. 50).

Who uses it: IVOs (run the tests, need methods and a place to pilot, pp. 47-48); Cal OES (incident reporting and crisis response, pp. 53, 65, 83); state technical staff; independent safety researchers (report reserves CalCompute capacity for safety and security research, p. 50).

Source: AI Safety in 2026 and Beyond: Recommendations for Legislative Enhancements to California's AI Safety Laws, California Government Operations Agency, Nov. 16, 2026. These are recommendations, not law.
