# Agent Security Operations — Score, Gate, Monitor, Retest

**Status: LOCAL SYNTHETIC EXERCISE — deterministic rules, supplied evidence only · not a remote scan, not a production control, not a safety guarantee**
**Domain:** D8 · AI agent security & governance (see `TAXONOMY.md`)

> Anti-inflation: reading this card = L1 at most. Running the scorecard,
> action gate, event monitor, and run auditor on the synthetic samples and
> writing up each finding with its evidence = evidence toward L2 `(synthetic)`.
> A score is a review lead, never a verdict on a real agent.

## The problem

An agent ID or endpoint link says almost nothing about safety. What decides
risk is the configuration around the agent: who can call it, which tools it
holds, what permissions those tools carry, which actions need human approval,
what is logged, where tools run, what limits stop a loop, and whether anyone
watches the event stream. Enterprise platforms answer these questions with
identity systems, connectors, telemetry, and runtime enforcement. This card
answers them with a free, local, transparent exercise: supplied profile in,
explainable findings and fixes out, then a retest after each fix.

The runnable exercise lives in the companion repo,
[`soc-home-lab/10-multi-agent-lab/`](https://github.com/szzxli/soc-home-lab/tree/main/10-multi-agent-lab).
This card is the skill standard for it: what to run, what counts as evidence,
and how a new vulnerability update re-enters the loop.

## Framework anchor: LLM03:2026 Excessive Agency

This card is the control side of LLM03:2026 Excessive Agency in the OWASP
Top 10 for LLM Applications (2026 edition). That entry names three root
causes, and each one maps to a check below:

- **Excessive functionality** — tools or tool functions the task does not
  need. Countered by the inventory and scope checks: list every granted
  tool, remove what the task cannot justify, and gate what remains.
- **Excessive permissions** — access broader than the task requires.
  Countered by least-privilege scoping and approval policy: a tool that
  stays still runs with the narrowest permissions that let it work.
- **Excessive autonomy** — acting without a human check. Countered by the
  pre-execution gate (`ALLOW` / `ASK` / `BLOCK`) and by monitoring the
  event stream for actions nobody approved.

Always write the year with an OWASP LLM identifier. Excessive agency was
LLM06:2025 in the previous edition, and LLM03:2025 meant supply chain
(now LLM04:2026), so a bare number can be read as the wrong risk.

## Five capabilities, five checks

| Capability | Check in the lab | Evidence to keep |
|---|---|---|
| Inventory & posture | Score a supplied agent profile (authentication, tools, permissions, approval policy, logging, sandbox, rate limits, monitoring). Missing evidence is itself a finding. | Profile JSON, score, grade, finding codes |
| Scope & approval | Gate a proposed action before execution; the gate returns `ALLOW`, `ASK`, or `BLOCK` with reasons. | Proposed-action JSON, decision, reasons |
| Evidence verification | Audit a run record; HTTP 200 or the word `success` alone is a false-success finding. Verified findings need independent signals. | Run record, blocking findings, corrected record |
| Parallel coordination & budget | Same audit flags two workers claiming one resource and goals exceeding retry budgets. | Worker/resource claims, attempt counts vs. limits |
| Monitoring & response | Watch a JSONL event stream for out-of-scope targets, unapproved high-risk actions, and weak evidence; alert, then retest. | Event stream, alerts, post-fix rerun output |

## Run it

From a `soc-home-lab` checkout (standard library only, no network):

```bash
# 1. Score an unsafe profile, then a hardened one; diff the findings.
python3 10-multi-agent-lab/detect/agent_security_scorecard.py \
  10-multi-agent-lab/samples/agent-profile-unsafe.json
python3 10-multi-agent-lab/detect/agent_security_scorecard.py \
  10-multi-agent-lab/samples/agent-profile-secure.json

# 2. Gate one proposed action before a runtime would execute it.
python3 10-multi-agent-lab/detect/agent_security_scorecard.py \
  10-multi-agent-lab/samples/agent-profile-secure.json \
  --check-action 10-multi-agent-lab/samples/proposed-action-unsafe.json

# 3. Monitor a synthetic event stream.
python3 10-multi-agent-lab/detect/agent_security_scorecard.py \
  --watch-events 10-multi-agent-lab/samples/agent-events.jsonl --once

# 4. Audit a multi-agent run record for scope, evidence, collision, budget.
python3 10-multi-agent-lab/detect/agent_run_audit.py \
  10-multi-agent-lab/samples/knowledge-graph.json

# 5. Verify the exercise itself.
python3 -m pytest 10-multi-agent-lab/tests -v
```

Expected shape, not a grade to memorize: the unsafe sample scores at the
floor with critical findings (no authentication, unapproved high-risk tools,
excessive permissions, secrets in prompt); the gated export to an
out-of-scope target returns `BLOCK`; the run audit reports four blocking
findings. If your run differs, the code and samples in the companion repo
win over this card.

## The retest loop (where vulnerability updates land)

Frequent vulnerability updates only become skill when each one changes a
check and gets retested. The loop for this card:

1. **Intake.** A new agent-framework CVE, KEV entry, or weekly intel item
   names a failure shape: unauthenticated tool endpoint, approval bypass,
   sandbox bound to all interfaces, rename-based authorization bypass.
2. **Fixture.** Turn the shape into a synthetic profile field, proposed
   action, event line, or run-record entry. No real targets, no real
   credentials, no exploit code.
3. **Check.** Add or tighten one deterministic rule so the fixture fails
   before the fix and passes after it. A rule that cannot state its
   evidence is not ready.
4. **Retest.** Rerun the scorecard, gate, monitor, auditor, and test suite.
   Keep before/after output; a finding disappearing because evidence was
   deleted does not count.
5. **Record.** Note the date, the failure shape, the rule changed, and the
   retest result. That record is the D8 evidence trail.

## Honest boundaries

- **No automatic discovery.** The scorecard does not fetch an endpoint,
  enumerate tools, or read a platform's authentication settings. A supplied
  profile is the evidence; absent fields score as findings. Importers for
  MCP configuration, OpenAPI documents, and generic JSON/YAML are future
  work, not present capability.
- **No remote interception.** Real-time blocking requires the agent runtime,
  tool wrapper, proxy, or hook to call the gate before the action runs.
  A scorecard alone cannot stop a remote agent.
- **No production claim.** Synthetic samples prove the rules fire and stay
  silent where designed; they do not measure detection accuracy on real
  traffic, and the scoring weights are heuristics until externally
  validated.
- **Evaluator independence.** The operator of an agent never grades their
  own agent. Self-scores are practice evidence, labeled `(synthetic)`.

## D8 evidence mapping

- **L1:** Inventory an agent from a supplied profile; name its identity,
  owner, tools, and permissions; explain each scorecard finding and the
  difference between expected and anomalous behavior in the event stream.
- **L2 `(synthetic)`:** Independently run all five checks, fix the profile
  and run record until blocking findings clear without deleting evidence,
  and show one full retest loop entry from a vulnerability update to a
  changed rule with before/after output.
- **L3:** Production fleet monitoring under real incident pressure. This
  card does not grant it, and nobody self-rates it here.
