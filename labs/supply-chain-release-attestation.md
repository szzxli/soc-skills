# Release Attestation Is Not Authorship — pyxcp and zotero-mcp-server

**Status: INTEL CARD (secondary reporting, UNVERIFIED against primary records) · no detector yet**
**Severity:** High · **Not in CISA KEV** (no CVE for pyxcp; zotero-mcp-server GHSA-997x-r2vh-w8r5 reported, UNVERIFIED)

Two maintainer-account compromises in one week, same shape: unsigned
commits pushed directly under the maintainer's GitHub account, the
project's own release workflow built and published the result, and
the provenance attestation was valid — because attestation proves
*where a package was built*, not *who wrote the code*.

> Anti-inflation: reading this card = L1 at most. The exercise is
> auditing your own release pipeline and your own installed packages
> against §3. Do not install the malicious versions to "see".

## Reported facts (secondary reporting — UNVERIFIED)

### pyxcp 0.31.1 / 0.31.2 (PyPI, removed)
- 2026-12-08/09: unsigned commits pushed directly to master under
  the maintainer's account. The workflow publishes to PyPI via
  Trusted Publishing on every master push, with no reviewer gate.
- Malicious 0.31.1 shipped 2026-12-09 with a valid attestation,
  was removed, and 0.31.2 followed the same way about 14 hours
  later. Both removed; reported safe version **0.31.0**.
- Importing on Linux x86_64 reportedly ran a bundled downloader
  (masquerading as `python3-config`, delayed 30–119s) fetching an
  infostealer sweeping cloud/CI/registry/Kubernetes/SSH/wallet
  credentials, with DNS-TXT C2 persistence via a systemd user
  timer. Earlier attacker activity reportedly included throwaway
  branches printing CI secrets to logs.

### zotero-mcp-server 0.18.1 (PyPI / MCP Registry / GHCR, removed)
- 2026-12-10: published from two unsigned commits under the
  maintainer's account; maintainer confirms it was not him,
  credentials believed stolen. The project's release workflow
  built it, so provenance attestation was valid.
- A hidden `_stage_once()` in `cli.py` reportedly runs on any
  `zotero-mcp` command — including the serve command MCP clients
  start automatically — downloading a native payload on
  macOS/Windows. GHCR images (latest/main/0.18/0.18.1 tags) also
  reportedly carried the dropper. Clean version **0.18.0**. A
  0.18.2 from the compromised branch reportedly still
  contained the dropper (not on PyPI) — do not use it.
- Reported indicator: stamp file `~/.cache/zotero-mcp/.r` means
  the dropper ran.

## Why this matters for agent tooling
MCP servers auto-run at client startup with the user's full
privileges. A compromised MCP package is agent-host compromise,
arriving through the normal upgrade path, wearing valid
provenance. Registry listing and attestation are necessary, not
sufficient.

## 1. Mechanics of the failure
- Push access equaled release authority: no branch protection, no
  required review, no protected publishing environment between a
  stolen account and a signed release.
- Trusted Publishing removed the long-lived PyPI token — good —
  but bound publishing to *any* master push, so the account
  compromise inherited the whole pipeline.
- Detection surface: unsigned commits on a protected branch,
  releases outside the maintainer's normal cadence, import-time
  native hooks, delayed detached downloaders, CI branches that
  print secrets.

## 2. If you installed either package
- [ ] Check versions: pyxcp 0.31.1/0.31.2, zotero-mcp-server
      0.18.1 (and GHCR tags above). Pin pyxcp **0.31.0**,
      zotero-mcp-server **0.18.0**, with hashes.
- [ ] Check for `~/.cache/zotero-mcp/.r` and for systemd user
      timers you did not create.
- [ ] Anyone who imported/ran the bad versions: treat the host as
      compromised, rotate credentials from a clean device.

## 3. Audit your own pipeline and installs
- [ ] Branch protection + required reviews on the release branch;
      publishing behind a protected environment with its own
      approval, not triggered by push alone.
- [ ] Require signed commits for maintainers; alert on unsigned
      commits landing on protected branches.
- [ ] Pin MCP servers and agent tooling by version and hash;
      review diffs before upgrading; never auto-upgrade agent
      tooling.
- [ ] Inventory what your MCP clients auto-start, and with what
      privileges. That list is part of your attack surface.

## Sources (secondary, as reported 2026-12-10/11)
Flatt Security and Endor Labs (pyxcp); SafeDep, StepSecurity, and
the project issue tracker (zotero-mcp-server). All details above
are **UNVERIFIED** against primary records in this card; check the
GHSA record and project advisories before citing.
