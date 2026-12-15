# SSO Signing Material Is the Identity Boundary — Apereo CAS and Entra Syncjacking

**Status: INTEL CARD · both cases secondary reporting, UNVERIFIED against primary records in this card**
**Severity:** Critical where SSO signing material or MFA seeds were exposed · Entra issue reported as CVE-2026-20961, EoP CVSS 7.2 (**UNVERIFIED**) · **Not in CISA KEV** for either case as recorded here

> Anti-inflation: reading this card = L1 at most. Evidence toward
> L2 is an audit of your own SSO signing-key custody, bulk-read
> alerting on identity stores, and a sourceAnchor change alert that
> has been tested with a synthetic event.

## Reported, UNVERIFIED (secondary reporting)

### Apereo CAS intrusion
- CrowdStrike reporting via secondary coverage: an LLM-assisted
  intrusion stole approximately 9,000 MFA seeds. All figures in
  this subsection are **UNVERIFIED** in this card.
- Three intrusions were reported.
- Entry was suspected to be an unpatched SpEL injection with no
  CVE assigned. The entry point is an inference and remains
  **UNVERIFIED**.
- Material reportedly stolen: TOTP seeds, Kerberos keytabs, and
  SAML and OAuth signing material.
- Fix version 7.3.8.3 is reported secondhand and remains
  **UNVERIFIED** in this card.

### Entra Syncjacking, CVE-2026-20961
- Rapid7 reporting via secondary coverage: privilege escalation,
  CVSS 7.2, using a sourceAnchor hard match to take over a cloud
  administrator account. All details in this subsection are
  **UNVERIFIED** in this card.
- Microsoft advisory details and fixed versions were not read
  directly for this card and remain **UNVERIFIED**.
- Detection signal named in the reporting: `InvalidHardMatch`.

### Evidence-literacy note: KEV listing is not proof of success
- Linux BPF CVE-2026-52910 appears in KEV. A claimed link between
  that vulnerability and the Apereo campaign is described in
  secondary reporting as attempted and apparently unsuccessful.
  That link is **UNVERIFIED** in this card.
- A KEV listing records that a vulnerability is known to be
  exploited somewhere. It does not prove that a specific campaign
  used it successfully, or used it at all. Keep campaign linkage
  claims separate from catalog listings.

## 1. Why signing material changes the incident class
Password theft compromises accounts one at a time. Signing-key
theft compromises the mechanism that decides which assertions are
true: forged SAML assertions, forged OAuth tokens, and valid
second factors generated from stolen TOTP seeds. Recovery is
therefore not a password reset. It is key rotation, seed
re-enrollment, session invalidation, and a hunt for assertions
signed outside normal issuance paths. Hard-match identity linking
belongs in the same review: if an attacker can bind an
attacker-controlled identity to a privileged cloud account, the
directory itself becomes the escalation path.

## 2. Identity-store protection checklist
- [ ] Inventory SSO signing keys, keytabs, and token-signing
      certificates; record custody, storage location, and every
      identity that can read them.
- [ ] Alert on bulk reads of TOTP seed stores, keytab exports, and
      signing-key access outside normal service patterns.
- [ ] Hunt historical access to MFA seed stores for reads that do
      not match enrollment or verification workflows.
- [ ] Rotate signing material on a schedule and on suspicion;
      pre-stage the relying-party update path so rotation is an
      operation, not an improvisation.
- [ ] Keep privileged cloud accounts cloud-only; do not sync
      on-premises identities into cloud administrator roles.
- [ ] Alert on sourceAnchor changes and on `InvalidHardMatch`
      events; route both to the identity on-call queue.
- [ ] Audit hard-match bindings for privileged accounts after any
      sync-configuration change.
- [ ] Pre-write the seed-compromise runbook: forced TOTP
      re-enrollment, session revocation, and assertion hunting
      should not be designed during the incident.

## Sources
CrowdStrike reporting on the Apereo CAS intrusion and Rapid7
reporting on Entra Syncjacking CVE-2026-20961, both via secondary
coverage and **UNVERIFIED** against primary records in this card.
Linux BPF CVE-2026-52910 campaign-linkage claim: secondary
reporting, **UNVERIFIED**.
