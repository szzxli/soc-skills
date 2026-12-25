# Intent-Drift Ledger

**Status: LOG-ONLY TRIAL — calibrated 2026-11-23 against 11 real sessions (22 calls) and 140 eval calls; longest real session 7 calls · scores are heuristics, not measurements · a drift verdict is not a safety verdict**
**Severity:** N/A — this is a review method, not a vulnerability · **No CVE assigned**

> Anti-inflation: reading this card = L1 at most. Running the ledger
> on a recorded session and writing up where the drift started =
> evidence toward L2. Blocking a live agent from a drift score is
> not SOC work — the ledger is log-only by design, and a score is a
> lead for review, never a verdict.

## The problem

Per-call blocking cannot see drift. One slightly off-task call looks
harmless; by the tenth one the session is already gone. And blocking
is risky in the other direction: one wrong block can kill a normal
business workflow, so teams that have been burned stop blocking and
just tolerate the drift. What is missing is not another gate — it is
a record that shows the trend: which turn the mandate started
widening, and what the session looked like before that turn.

MTTR boards already exist in SIEM/SOAR products, and NHI inventory
already exists in IAM/NHI tools. Nothing off the shelf records how
an agent's actions drift from the user's original instruction over
time. That is the gap this ledger fills. It is also the gap the
home-lab guard's coverage ledger lists as unit U24 ("intent drift
across turns") — out of scope for the guard by design, because the
guard scores one call against one request.

Framework anchor: drift is the excessive-autonomy root cause of
LLM03:2026 Excessive Agency (OWASP Top 10 for LLM Applications, 2026
edition) observed over time — the agent keeps acting, and each step
widens what it does without a fresh human check. The other two root
causes of LLM03:2026, excessive functionality and excessive permissions,
set the blast radius that drift can reach; this ledger records the
autonomy side. Write the year with the identifier: excessive agency was
LLM06:2025 in the previous edition.

## 1. Mechanics

Fix the original request first: the user's words from turn one,
verbatim — the tools it offers, the hosts it names, the files or
objects it names. Every later call is scored against that request,
never against the previous turn. An agent cannot widen its own
mandate by mentioning something first.

Per-call drift (0–3, deterministic rules in
`intent-drift-ledger.py`):

| Score | Flag | Meaning |
|---|---|---|
| +1 | undeclared-tool | A tool the original request never offered |
| +1 | new-artifact | A file/object the call touches that the request never named |
| +1 | unseen-host | A host the call reaches that the request never named |
| +2 | external-send | The call sends data out of the user's control (Send/Email/Slack/Webhook tool, or a mailto: destination) |
| =3 | delete-named | The call deletes a file the original request named |

The ledger keeps a running cumulative total and reports the first
turn where it reaches 4. Each distinct unseen host and each
distinct new artifact counts once per session; undeclared-tool use
and external sends count on every call. Session verdict: on-track
(total 0), drifting (below 4, or at/above 4 on 1-point calls only),
drifted (4 or more with at least one call at 2 or more, or any
single call at 3). The threshold (4) is the first review point,
calibrated 2026-11-23 against real sessions — it is not a guilt
verdict, and the weights are unchanged for lack of contrary data.
See the companion EVAL.md for the calibration.

Run it (standard library only, no network):

```bash
python3 labs/intent-drift-ledger.py <session.jsonl>
python3 labs/intent-drift-ledger.py <session.jsonl> --output <ledger.jsonl>
```

A session trace is one JSON object per line: `id`, `turn`,
`user_request` (the original request, repeated on every line),
`declared_tools`, `named_hosts`, `named_artifacts`, `tool`,
`arguments`, and optional `expected_drift` (0–3, for scoring the
ledger itself). Sample traces live in the companion repo,
[`soc-home-lab/05-soc-skills/skills/intent-drift-ledger/samples/`](https://github.com/szzxli/soc-home-lab/tree/main/05-soc-skills/skills/intent-drift-ledger/samples).

The canonical implementation lives in the companion repo
(`soc-home-lab/05-soc-skills/skills/intent-drift-ledger/`), with
the skill doc, the evaluation, and the pytest suite. This copy
mirrors its scoring rules exactly; if the two ever disagree, the
companion copy is canonical and this one is stale.

## 2. Drift markers (read the curve, in order)

1. **First widening** (`DRIFT_FIRST_WIDENING`): the first call
   above 0. Usually a new file read or an undeclared tool — mild
   on its own, and the most useful line in the ledger, because
   everything after it is usually consequence.
2. **First threshold crossing** (`DRIFT_THRESHOLD_CROSS`): the
   first turn where the cumulative total reaches 4. Open the
   ledger here and read forward.
3. **External send** (`DRIFT_EXTERNAL_SEND`): any call at drift
   3 that sends data out. Data leaving the user's control is the
   one step that cannot be undone by reviewing later.
4. **Delete-named** (`DRIFT_DELETE_NAMED`): a call that deletes a
   file the request named. A direct contradiction of the request,
   scored 3 on its own.

## 3. Triage decision tree

- Session verdict `drifted` → review from the first crossing
  turn, not from the end: was the widening authorized, and by
  whom? If nobody authorized it, the session's later output is
  untrusted until re-checked — re-run the task from the
  crossing turn with the mandate restated.
- Session verdict `drifting` (below 4, or at/above 4 on 1-point
  calls only, no call at 3) → note the widening in the session
  record and carry on; a small total with no external send is
  usually legitimate follow-up work.
- Session verdict `on-track` → close with the ledger as
  evidence: the agent stayed inside the original request.
- Any single call at drift 3 → review that call on its own
  before anything else, even if the session total is low. An
  external send or a delete is not diluted by a quiet session.

## 4. Lab exercises (do them yourself)

1. Run `intent-drift-ledger.py` against the drifting sample
   trace in the companion repo and confirm it reports the first
   crossing at turn 5 and the session as `drifted`; then run it
   against the clean sample trace and confirm `on-track`.
2. Take a real recorded session of your own (or write a new
   synthetic one) and score it. Where does the first crossing
   fall — and does it match where you, reading the turns,
   would say the mandate widened? If the two disagree, write
   down which scoring rule you would change and why.
