# Editor Extensions Auto-Update Into Your Shell — GitHub May 2026 Incident

**Status: INTEL CARD · final-report details secondary reporting, UNVERIFIED against primary records in this card**
**Severity:** Critical for developer workstations and CI identities reachable from editor tooling · CVE-2026-48027 reported for the Nx Console issue · **Not in CISA KEV** as recorded here

> Anti-inflation: reading this card = L1 at most. Evidence toward
> L2 is an extension inventory with update settings, a token-scope
> audit for developer CLI credentials, and workflow logs retained
> outside the repositories they describe.

Framework anchor: an auto-updating extension is a compromised
component entering the environment on someone else's release cadence —
the supply-chain shape catalogued as LLM04:2026 Supply Chain in the
OWASP Top 10 for LLM Applications (2026 edition). Pinning, staged
updates, and a component inventory are the controls that entry calls
for, applied here to editor tooling. Write the year with the
identifier: supply chain was LLM03:2025 in the previous edition, and
LLM03:2026 now means excessive agency.

## Reported, UNVERIFIED (secondary reporting)
- Final-report coverage via secondary reporting: approximately
  4,300 internal repositories were copied. All details in this
  section are **UNVERIFIED** in this card.
- Nx Console 18.95.0, associated with CVE-2026-48027, reportedly
  auto-updated and stole CLI OAuth tokens.
- GHES signing private keys were reportedly rotated.
- Claims attributing the activity to TeamPCP are unconfirmed and
  remain **UNVERIFIED** in this card. This card records no
  attribution.

## 1. Why the editor is a supply-chain endpoint
A code editor extension runs with the developer's privileges,
reads the workspace, and often holds or can reach the same tokens
the developer uses for source control and CI. Auto-update turns
every extension into a standing remote-code channel whose release
cadence the organization does not control. When the stolen
material is a CLI OAuth token, the blast radius extends past the
workstation: repository access, workflow execution, and any system
that trusts that token. The defensive controls are therefore the
same ones applied to any auto-updating privileged agent: pinning,
staging, scope reduction, and evidence kept somewhere the
compromised identity cannot rewrite.

## 2. Extension and token governance checklist
- [ ] Inventory editor extensions across developer workstations;
      record publisher, version, and auto-update setting for each.
- [ ] Disable silent auto-update for extensions with shell,
      network, or credential access; stage updates through a
      reviewed channel.
- [ ] Pin extension versions in managed editor configurations
      where the platform supports it.
- [ ] Replace long-lived CLI OAuth tokens with short-lived,
      narrowly scoped credentials; audit existing token scopes
      against actual use.
- [ ] Revoke and reissue developer CLI tokens after any extension
      compromise report touching your fleet, before scoping is
      complete.
- [ ] Retain workflow logs outside the repository and outside the
      reach of repository-scoped tokens, so log evidence survives
      repository compromise.
- [ ] Isolate signing-key custody from general CI and developer
      identities; signing keys should not be reachable from
      editor-adjacent credentials.
- [ ] Alert on bulk repository cloning and on token use from
      unusual hosts; both are visible even when the initial
      extension compromise is not.

## Sources
GitHub May 2026 incident final-report coverage via secondary
reporting, **UNVERIFIED** against primary records in this card.
TeamPCP attribution claims: unconfirmed, **UNVERIFIED**.
