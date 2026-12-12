# Patching Is Not Eviction — SharePoint Zero-Day + NetScaler Bootkit

**Status: INTEL CARD (secondary reporting, UNVERIFIED against the primary report) · no detector yet**
**Severity:** High (espionage persistence) · SharePoint CVE-2026-56164 CVSS 5.3 reported · **Not in CISA KEV** as reported

Secondary reporting of a Google Threat Intelligence Group /
Mandiant report (2026-12-10) describes a suspected China-nexus
espionage cluster ("Plume Castle", formerly UNC6851; overlaps
Microsoft Storm-2562 — attribution is the researchers' assessment)
that kept access through patching, rebooting, and firmware
upgrades. Every detail below is **UNVERIFIED** against the primary
report; treat this card as a detection-design exercise, not a
confirmed incident writeup.

> Anti-inflation: reading this card = L1 at most. Evidence toward
> L2 is an integrity-verification plan for your own edge
> appliances (§3) with named checks and owners.

## Reported facts (secondary reporting — UNVERIFIED)
- **SharePoint:** authentication bypass CVE-2026-56164 (CVSS 5.3)
  exploited as a zero-day in May 2026, about two months before
  Microsoft's July 2026 patch, to re-establish an in-memory .NET
  framework (COLDSTART) on previously compromised, recently
  patched SharePoint servers.
- **NetScaler:** FLASHHILL, a bootkit intercepting the FreeBSD
  boot sequence and patching in-memory configuration, plus
  SMOKEHILL, a trojanized tar utility that backs up and restores
  FLASHHILL across firmware upgrades. Persistence reportedly
  survives reboot, config reset, patching, and firmware upgrade.
- Citrix reportedly updated its IoC scanner. No new CVE/fix was
  announced with the report.

## 1. Two lessons worth keeping
- **CVSS-only triage fails here.** A 5.3 authentication bypass was
  a zero-day in an espionage chain. Score tells you about the
  flaw; it does not tell you who is using it or what it unlocks.
- **The upgrade path is part of the attack surface.** If the
  utility that unpacks your firmware is trojanized, "we upgraded"
  is evidence of nothing. Integrity has to be verified below the
  OS: bootloader, boot sequence, and the tools that run during
  upgrade.

## 2. Exposure review
- [ ] On-premises SharePoint Server: confirm July 2026-or-later
      updates, not just "current month" — the reported zero-day
      window was May–July 2026, and recently patched servers were
      reportedly re-compromised.
- [ ] Citrix NetScaler gateways: run the updated Citrix IoC
      scanner (confirm the current version with the vendor);
      audit header-based authentication-bypass policies.
- [ ] Any edge appliance that was compromised before: patching
      and rebooting do not evict this class of actor. Decide what
      evidence would actually clear the device.

## 3. Integrity-verification plan (the exercise)
For each edge appliance class you run, write down:
- [ ] How boot integrity is checked, and by whom — vendor scanner,
      measured boot, offline image comparison?
- [ ] Which upgrade-path utilities run with privilege, and how
      their integrity is verified before an upgrade.
- [ ] What telemetry would show in-memory-only frameworks:
      process/module anomalies, config drift between running and
      stored configuration, authentication events with no IdP
      counterpart.
- [ ] The rebuild threshold: what finding sends the appliance to
      clean-room rebuild instead of another patch cycle?

## Sources (secondary, as reported 2026-12-11)
GTIG/Mandiant reporting via The Hacker News, Infosecurity, and
Security Affairs. All details **UNVERIFIED** against the primary
report in this card.
