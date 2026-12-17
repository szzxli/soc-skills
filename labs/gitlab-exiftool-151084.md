# Your Image Upload Is a Code Path — GitLab ExifTool CVE-2026-151084

**Status: INTEL CARD · vendor release page read directly (live browser); detection detail from GitLab's published guidance as quoted in secondary coverage — log strings UNVERIFIED against the detection document itself**
**Severity:** Critical (GitLab) · **Not in CISA KEV** (catalog 2026.12.16; no exploitation claim in the vendor release)

> Anti-inflation: reading this card = L1 at most. Evidence toward
> L2 is a version inventory of your self-managed GitLab instances
> (GitLab version *and* bundled/system ExifTool version) plus the
> Workhorse-log hunt in §3 run against retained telemetry.

## Verified facts (GitLab Critical Patch Release, 2026-12-15)
- Fixed versions: **19.6.4 / 19.5.11 / 19.4.13** (CE and EE).
  Affected: all versions from **18.7.0 before 19.4.13**, **19.5
  before 19.5.11**, and **19.6 before 19.6.4**.
- The flaw is in the bundled library, not GitLab's own code:
  ExifTool **13.20 before 13.68** evaluates Perl code from a
  specially crafted JSON object in image metadata when copying
  tags (CWE-95 eval injection; CVE published 2026-12-13 by the
  CPAN Security Group). The fix updates the bundled ExifTool
  and hardens the ExifTool arguments GitLab uses.
- GitLab.com already runs the patched version; GitLab
  Dedicated customers need no action. Self-compiled
  installations must also run **ExifTool 13.68 or later**.
- The release includes no new migrations; multi-node
  deployments should not require downtime.
- GitLab published a threat detection with the release:
  "Workhorse ExifTool strip Perl error" (linked from the
  release page under "Detecting CVE-2026-151084 Exploitation
  Attempts").
- GitLab rates the issue Critical and publishes no CVSS
  score in the release. The release makes no exploitation
  claim.

## Why this is a SOC lab, not just a patch note
- **The trigger is an ordinary feature.** Workhorse strips
  metadata from every uploaded JPEG/TIFF and copies a short
  tag list back with `-tagsFromFile` — the exact ExifTool
  operation the CVE describes. Avatars, Markdown attachments,
  wiki uploads, and snippet files all reach it. A check that
  the upload "really is a JPEG" does not help: the payload
  rides inside a valid image.
- **The attacker precondition is an account, not a role.**
  GitLab's detection guidance states any authenticated user
  who can upload an image can run commands as the `git`
  user. On open-registration instances that includes
  newly registered users — inventory your sign-up policy
  before you rank this below unauthenticated flaws.
- **The telemetry gap is the lesson.** The strip failure is
  recorded in the Workhorse log, not the Rails logs many
  installations ship to a SIEM. GitLab's guidance warns both
  ways: a Perl-error hit may be a *successful* execution
  (exit status does not show whether code ran first), and a
  clean log does not clear the window (a successful attempt
  logs like an ordinary upload). Detection here is a
  ranking problem — failed strips first, then uploads ranked
  by stripped-size loss — not a single alert string.
- **Blast radius is the instance.** `git`-user execution
  reaches `gitlab-secrets.json`, CI/CD variables, runner
  tokens, access tokens, and source code. Treat an
  unexplained hit as instance compromise: rotate from a
  clean device and review repository/pipeline changes.

## 1. Inventory (do this before debating severity)
- [ ] Every self-managed GitLab CE/EE: version, line,
      sign-up policy, who can upload images.
- [ ] Bundled ExifTool version per instance; system
      ExifTool version on self-compiled installs.
- [ ] Other ExifTool consumers in your estate (image
      pipelines, upload sanitisers, asset managers,
      forensic workstations): version plus call pattern.
      Tag-copying from supplied files and Struct reads
      are the affected operations.

## 2. Patch and verify
- [ ] Upgrade to 19.6.4 / 19.5.11 / 19.4.13 on the matching
      line; 18.7–19.3 instances move to 19.4.13 or later
      through the required upgrade stops.
- [ ] Confirm ExifTool 13.68+ after upgrade (bundled and,
      where relevant, system). Official Linux packages and
      container images include the patched ExifTool.
- [ ] Interim only: disable new account creation or
      require administrator approval. Existing accounts
      remain able to reach the flaw — record the residual
      risk, do not call it a workaround fix.

## 3. Hunt
- [ ] Workhorse logs: failed ExifTool metadata strips
      with Perl runtime errors (GitLab's published
      detection). Every hit = possible code execution.
- [ ] All failed strips, correlated to account and image.
- [ ] All JPEG/TIFF uploads in the window ranked by
      stripped-size loss; review the outliers first.
- [ ] `git`-user / `gitlab-workhorse` process, network,
      and file evidence around upload times; new or
      upload-only accounts; repository and pipeline
      changes after suspicious uploads.
- [ ] Never open a suspect image with an unpatched
      ExifTool during the investigation.

## Companion
Hunt checklist with correlation and rotation steps:
[home-lab CVE-2026-151084 pack](https://github.com/szzxli/soc-home-lab/blob/main/07-kev-hunting/hunt-checklist-cve-2026-151084.md).

## Sources
GitLab Critical Patch Release page (read directly, live
browser); CPAN Security Group CVE description and GitLab
detection guidance as quoted in secondary coverage
(2026-12-16) — detection log strings **UNVERIFIED**
against the detection document itself in this card.
