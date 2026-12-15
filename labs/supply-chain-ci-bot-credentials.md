# CI Bot Accounts Are Release Authority — HashiCorp Credential Theft

**Status: INTEL CARD · Aikido report read directly; account-takeover method NOT established; HCP follow-up partly UNVERIFIED**
**Severity:** High where CI credentials or release keys were exposed · **Not in CISA KEV** (no CVE cited in the reporting read for this card)

> Anti-inflation: reading this card = L1 at most. Evidence toward
> L2 is your own bot-account branch audit, a CI credential inventory,
> and a rotation record for every credential a compromised bot could
> reach.

## Verified facts
- Aikido reporting read directly: on 2026-12-05, two bot accounts
  pushed malicious branches to 12 repositories.
- At least 6 repositories had credentials exfiltrated, including
  release keys.
- Default branches reportedly contained no malicious code in the
  repositories described. Treat that as a scope limit for those
  repositories, not as proof that CI outputs were clean.
- How the bot accounts were taken over was not established in the
  reporting read for this card.
- Indicators named in the directly read reporting:
  - Branch pattern: `probe-[0-9]{4}-*`
  - Test file pattern: `zz_probe_*_test.go`
  - Exfiltration hosts: `32.197.127[.]15`, `82.47.0[.]124`
- HCP status-page material read directly states that a small number
  of HCP customers were affected and notified, and that the service
  remained paused at the time of that reading.

## Reported, UNVERIFIED (secondary reporting)
- HCSEC-2026-64 details are **UNVERIFIED** in this card.
- The statement that self-hosted deployments are unaffected is
  **UNVERIFIED** in this card.
- Whether HCP credentials or state were accessed is not stated in
  the material read for this card and remains **UNVERIFIED**. Do not
  treat silence as confirmation in either direction.

## 1. Why bot accounts break the release boundary
A CI bot that can push branches and trigger workflows inherits the
trust of the pipeline: secrets available to workflow runs, signing
keys used by release jobs, and the assumption that automation
commits are routine. A malicious branch does not need to land on a
default branch to matter if a workflow runs on it with credentials
in scope. The defensive unit is therefore not the branch name; it
is every credential reachable from any workflow the bot could start.

## 2. Hunt and containment checklist
- [ ] List every branch created by bot and automation accounts in
      the exposure window; flag `probe-[0-9]{4}-*` and any branch
      whose author, timing, or naming breaks the normal pattern.
- [ ] Search repositories and CI logs for `zz_probe_*_test.go` and
      for workflow runs started from bot-created branches.
- [ ] Hunt egress and workflow logs for `32.197.127[.]15` and
      `82.47.0[.]124`.
- [ ] Inventory every CI credential reachable from the affected
      workflows: repository tokens, cloud roles, registry tokens,
      signing keys, and release keys.
- [ ] Rotate exposed CI credentials from a clean administrative
      session; revoke the old values rather than only adding new
      ones.
- [ ] Rotate release keys separately and record which releases were
      signed before and after rotation.
- [ ] Rebuild and re-sign artifacts that could have been produced
      while compromised credentials were valid.
- [ ] Reduce bot scope: branch creation, workflow dispatch, and
      release signing should not share one long-lived identity.

## 3. HCP follow-up checklist
- [ ] Inventory credentials stored in or issued through HCP for the
      affected period.
- [ ] Inventory state files and state versions reachable through
      HCP; record who or what could read them.
- [ ] Rotate HCP-issued credentials and any downstream secrets that
      state files may contain.
- [ ] Keep the HCP access question open until primary evidence
      settles it; the **UNVERIFIED** status above is the current
      record, not a finding of safety.

## Sources
Aikido reporting on the 2026-12-05 bot-account activity (read
directly). HCP status-page material (read directly for the
customer-notification and service-pause statements). HCSEC-2026-64
and self-hosted scope statements: secondary reporting,
**UNVERIFIED** in this card.
