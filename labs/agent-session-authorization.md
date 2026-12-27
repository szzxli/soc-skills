# Visibility Is Not Execution — Dagu CVE-2026-160115

**Status: INTEL CARD · primary CVE record read 2026-12-26**
**Severity:** High where viewer-role users can reach agent
sessions · **Not in CISA KEV** (catalog 2026.12.23)

> Anti-inflation: reading this card = L1 at most. Evidence
> toward L2 is a recorded read-only-account test: both
> approve and restart paths are rejected server-side.

## The case (2026-12-26)

- **CVE-2026-160115** — Dagu before **2.27.0**, CWE-863,
  CVSS v4.0 5.3 / v3.1 4.3. The agent-session
  respond/restart handlers checked only workspace
  visibility instead of requiring the execute role, so
  authenticated viewer-role users could approve agent
  permission requests, answer agent questions, and restart
  agent sessions. **Fixed in 2.27.0.** No known
  exploitation; not in CISA KEV.
- Verdict: Dagu below 2.27.0 = **High**, floor 2.27.0.

## 1. The pattern

Agent sessions concentrate exactly the actions that need
an execute role: approving permission requests, answering
the agent's questions, restarting runs. A visibility
check ("can this user see the workspace?") is not an
execution check ("may this user act on the session?"),
and read-only roles are the test that separates them.
Audit with a read-only account: approve, respond and
restart must all be rejected server-side — a hidden
button in the UI is not authorization.

## 2. Checklist

- [ ] Inventory agent-session surfaces (approve / respond /
      restart / cancel) and the role each endpoint
      requires server-side.
- [ ] Dagu below 2.27.0 = upgrade; then re-test with a
      viewer-role account.
- [ ] Negative-test every session action with a read-only
      account; record rejections as evidence.
- [ ] Hunt audit logs for approvals/restarts by accounts
      that held only viewer rights during the exposure
      window.

## Sources

- CVE record: https://www.cve.org/CVERecord?id=CVE-2026-160115
- NVD: https://nvd.nist.gov/vuln/detail/CVE-2026-160115
