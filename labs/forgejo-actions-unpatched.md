# Unpatched Forgejo Actions Flaw Used Against Forgejo's Own Org — Disable Actions

**Status: LAB CARD · project/Codeberg statements as reported 2026-12-22 (primary posts not read directly — see Sources); no CVE, no fixed version yet**
**Severity:** High for public self-hosted instances with open registration · **Not in CISA KEV** (no CVE assigned)

> Anti-inflation: reading this card = L1 at most. Evidence toward
> L2 is your own instance inventory with Actions state per instance
> and a dated decision record for when Actions comes back on.

## What happened (as reported)

- On 2026-12-22, an unpatched vulnerability in Forgejo, reachable
  through **Forgejo Actions**, was used against the Forgejo
  organisation on Codeberg. Codeberg stated no other organisations
  or users were affected, temporarily disabled Forgejo Actions
  platform-wide, and recommended operators of public self-hosted
  instances do the same until a fix is deployed.
- The Forgejo project stated the malicious actor must **sign in**
  to exploit it — a low bar on instances with open registration —
  and recommended disabling Actions by setting `ENABLED=false` in
  the `[actions]` section of the configuration until a fix is
  available.
- No CVE number, affected version range, technical description, or
  fix date had been published as of 2026-12-22 reporting. Treat
  every deployed release as potentially affected until the project
  says otherwise; that cautious reading is this card's, not the
  project's.

## Checklist

- [ ] Inventory every Forgejo instance you operate: public vs
      private, registration open or closed, Actions enabled or not,
      version.
- [ ] On public instances, set `[actions] ENABLED=false` in
      `app.ini` (path depends on deployment; commonly
      `custom/conf/app.ini` or `/etc/forgejo/app.ini`), restart
      Forgejo, and verify Actions actually stopped — do not trust
      the edit alone.
- [ ] If Actions cannot be disabled: close registration, remove
      accounts you do not recognize, and review recent sign-ups.
- [ ] Audit Actions history for the exposure window: workflow runs
      you did not initiate, runs from new or dormant accounts,
      unexpected commits or README changes in hosted repos, and
      secrets reachable from workflow jobs.
- [ ] Rotate CI secrets that Actions jobs could reach if any run
      looks uninitiated; a CI compromise is a credential compromise
      until scoped otherwise.
- [ ] Keep Actions off until Forgejo publishes a fix and you have
      installed it; record the version that re-enables Actions and
      why it is believed fixed.

## Unknown

- Exploit mechanics, affected versions, and whether the flaw is in
  Forgejo itself or its Actions components: **UNVERIFIED** — no
  technical details published as of 2026-12-22.
- Whether any instance beyond Codeberg's Forgejo org was targeted:
  no evidence published; absence of reports is not clearance for
  public instances that left Actions on.

## Sources

Forgejo project statement (floss.social, 2026-12-22 19:26 UTC) and
Codeberg statement (2026-12-22 19:02 UTC) as quoted in secondary
reporting read 2026-12-22; primary posts not read directly for
this card, so quoted wording is **UNVERIFIED** against the
originals. Mitigation (`ENABLED=false` under `[actions]`) is the
project's stated recommendation in that reporting.
