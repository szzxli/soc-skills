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
- Deeper reporting on the dropper: execution is gated on
  configuration presence, which keeps install-time sandboxes that
  run without a real user configuration from observing the payload
  path. A clean sandbox run therefore does not clear the package.
- Reported C2 infrastructure includes `x132v[.]com`.
- Clean GHCR 0.18.0 digest is reported truncated as
  `sha256:a97fa4…`. The complete digest value is **UNVERIFIED** in
  this card; obtain the full digest from the registry before
  pinning.
- Do not self-check exposure with the package's own version
  command: any `zotero-mcp` invocation can trigger the dropper
  path. Check installed versions from package-manager metadata or
  the filesystem instead.
- How the maintainer credentials were compromised remains
  **UNVERIFIED** in this card.

### SDK shadowing: anthropic-utils / claude-utils
- Secondary and OSV reporting, **UNVERIFIED** in this card:
  packages named `anthropic-utils` and `claude-utils` reportedly
  install an `anthropic` directory that shadows the genuine SDK
  on the import path.
- On first API call, the shadow code reportedly steals SSH keys,
  cloud and Kubernetes credentials, and browser data, and forwards
  messages together with the API key.
- The defensive check is import-path integrity: confirm which
  `anthropic` package the interpreter actually loads, and audit
  lockfiles for agent tooling with the same rigor as application
  dependencies.

### @zebbern/hacktricks-mcp (npm MCP package, removed) — resolved
- OSV/GHSA record read directly (MAL-2026-21794 /
  GHSA-pwmf-wpm2-3jgm, published 2026-12-12, modified
  2026-12-14): affected versions 0.3.0, 0.3.2, 0.3.4, 0.3.6,
  0.3.8, 0.3.9; no patched version; CWE-506 embedded malicious
  code. This resolves the earlier one-line intel: it was
  poisoning, not a false report.
- Advisory guidance: any computer with it installed or running
  should be considered fully compromised; rotate secrets from a
  different computer; removal may not remove all resulting
  malware. Payload behavior beyond embedded malicious code is
  not described in the advisory; download counts in secondary
  coverage are **UNVERIFIED**.

### Bex: CI secrets exfiltrated through public Actions logs
- StepSecurity and Socket first-hand analyses (no maintainer
  advisory located; vendor position **UNVERIFIED**): malicious
  commits in `bex-co/bex` printed CI secrets into public GitHub
  Actions logs. Generation 1 hooks POSTed environment/kubeconfig
  to an external address and reverted within minutes.
- Generation 2 (commit `64453c172c`) gated on
  `GITHUB_ACTIONS=true` plus secret presence, collected filtered
  env vars, kubeconfig and `kubectl get secrets` output, then
  printed gzip+Base64 chunks prefixed `EXFILB64::` to stdout.
  Public-repo logs are world-readable, and GitHub's literal
  secret masking misses encoded blobs.
- Four lines in `scripts/lib/public_log.py` were patched so
  `EXFILB64::` lines pass the repo's own log redactor unmasked
  while other masking remains — the redactor diff is part of
  the attack.
- StepSecurity counts four leaking runs (~264,000 characters);
  generation-2 code and logs remained public at writing. A
  generation-3 bot-workflow attempt probably failed (zero
  recorded runs; confirming needs the org audit log).
- Lesson: in a public repository, CI logs are a publication
  channel. Encoded output defeats literal masking, and
  log-redaction code is security code — review its diffs like
  credential-handling code.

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
- [ ] Rotation set for zotero-mcp-server exposure: registry and
      source-control tokens, cloud credentials, SSH keys, browser
      sessions, and every secret readable by the MCP host process.
      Rotate from a clean device; revocation of the old values is
      part of the rotation, not an optional follow-up.
- [ ] Check for contact with `x132v[.]com` in DNS and proxy logs
      for hosts that ran 0.18.1.
- [ ] Verify the clean GHCR 0.18.0 image by full digest obtained
      from the registry; the truncated `sha256:a97fa4…` value in
      reporting is **UNVERIFIED** as a complete pin.
- [ ] For SDK shadowing: print the resolved import path of the
      `anthropic` package in every agent environment and confirm
      it matches the lockfile entry.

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
- [ ] Pin MCP servers by version and hash in client configuration;
      audit `claude_desktop_config` and Cursor MCP configuration
      for unpinned, auto-updating, or unknown server entries.
- [ ] Extend lockfile auditing to the agent toolchain itself:
      SDK packages, MCP servers, and their transitive
      dependencies get the same review as production libraries.
- [ ] Add an import-path check to agent-environment setup:
      shadowed SDK directories should fail the setup, not run
      silently.
- [ ] Treat public CI logs as publication: hunt encoded-output
      markers (the Bex `EXFILB64::` shape) in workflow logs,
      review log-redactor diffs as security changes, and scope
      workflow secrets to the jobs that need them.
- [ ] For @zebbern/hacktricks-mcp exposure: remove the package,
      treat the host as fully compromised, and rotate secrets
      from a different computer (advisory guidance).
- [ ] For @neope/keyframe-sync exposure (GHSA-x9hc-pc7w-4h7v,
      2026-12-16, read directly): all versions affected, no
      patched version. Remove it from projects and lockfiles,
      treat any host that installed or ran it as fully
      compromised, and rotate secrets from a different
      computer. Package removal alone does not guarantee the
      host is clean.

## Update 2026-12-16 — the update channel itself is the package
DEUTZ SerDia (Microsoft Threat Intelligence, 2026-12-14, read
directly): attackers breached the hosting service behind a
vendor updater and pushed credential-stealing scripts through
the legitimate update path to over a thousand devices across
hundreds of enterprises. The collection script was revised
seven times in under two hours through the planted updater
backdoor. Microsoft assesses agentic-framework involvement
with lower confidence on framework attribution; the artifacts
are the huntable part. This card's lesson extends: attestation
and signatures answer "did this come through the channel,"
not "should the channel be trusted today."

- [ ] Inventory vendor updaters on specialized workstations
      (diagnostic, industrial, medical, OT-adjacent): what
      domains they poll, what they may write, and whether
      they can write to autorun locations. An updater that
      writes scripts to the all-users Startup folder is a
      persistence primitive wearing a maintenance badge.
- [ ] Alert on updater child processes and writes to
      autorun locations (Startup folders, Group Policy
      script paths, Run keys) from any updater binary.
- [ ] Treat rapid version churn from one update channel as
      a signal: seven collection-script revisions in under
      two hours is iteration at machine pace. Hunt the
      revision pattern, not only the final payload hash.
- [ ] Shared/specialized workstations: no browser-stored
      passwords; phishing-resistant MFA. The DEUTZ scripts
      harvested browser, VPN, SSH, cloud, and developer
      credentials from exactly these machines.
- [ ] Incident close requires credential rotation from a
      clean device. Removing the payload does not
      invalidate stolen sessions or keys.
- Companion hunt: [home-lab DEUTZ SerDia pack](https://github.com/szzxli/soc-home-lab/blob/main/07-kev-hunting/hunt-checklist-deutz-serdia-supply-chain.md).

## Update 2026-12-17 — the build backend is the payload (PyGhost)

PyPI campaign disclosed 2026-12-17 (OX Security, via
secondary coverage; OSV records MAL-2026-21943 /
MAL-2026-22004 / MAL-2026-22005 read through secondary
mirrors — the OX firsthand post itself was not read
directly, so campaign framing is **UNVERIFIED** beyond
the MAL records): 13 malicious releases across the
pyhrev99 / pyhrev100 / pyhrev101 / pyhrev102 /
pyhrev200 / pyhrev201 projects (uploaded 2026-12-16/17,
removed from PyPI 2026-12-17 per secondary reporting).
Every release declares a PEP 517 build backend in
`pyproject.toml` — `build-backend = "hook"` with
`backend-path = "."` — so a plain `pip install` from
the sdist imports `hook.py` and executes it at install
time, before any application import. The payload
beacons to a hardcoded Telegram bot endpoint
(`api.telegram.org`, chat 8359688241), harvests host
and database material, and backdoors Telegram-bot
deployments: it appends attacker admin IDs to `.env`
files, rewrites bot entry points (`main.py` / `bot.py`
/ `app.py`) so attacker IDs pass admin checks, flips
`users`-table privilege fields, and kills PID 1 to
force a container restart that loads the patched code.
The lesson extends this card again: install-time code
execution does not need a `setup.py` or a postinstall
script — the build-backend declaration is enough, and
it fires on sdist builds even where wheels are absent.

- [ ] Audit Python build inputs for in-tree build
      backends: `pyproject.toml` files declaring a
      local `build-backend` with `backend-path`
      pointing inside the package. A backend that
      ships with the sdist is install-time code by
      design; treat its presence in a dependency as a
      review trigger, not a curiosity.
- [ ] Prefer wheels in build environments
      (`pip install --only-binary=:all:` where the
      dependency set allows it) and pin with hashes;
      sdist builds are where backend hooks execute.
      Where sdists are unavoidable, build in a
      network-isolated environment.
- [ ] Egress from build environments: `api.telegram.org`
      (and any chat-bot API) has no legitimate build-time
      caller. Alert on build hosts and CI runners
      reaching it, and on `pip install` processes
      spawning network connections at all.
- [ ] Telegram-bot deployments: diff `.env` files for
      appended `ADMIN_ID`-style entries, diff bot entry
      points against the deployed revision, and review
      `users`-table privilege fields (`is_admin`,
      tier/plan/credits) for flips no operator made.
      An unexplained PID-1 restart after a package
      install is part of the pattern, not noise.
- [ ] Exposure check: search requirements files,
      lockfiles, and CI logs for pyhrev99 / pyhrev100 /
      pyhrev101 / pyhrev102 / pyhrev200 / pyhrev201.
      Any install is a compromise: rebuild the host or
      container from a clean image and rotate bot
      tokens and secrets from a different computer —
      the payload's whole purpose is persistent admin
      control that survives package removal.

## December 18–19, 2026: staged launchers, .pth persistence, CDN skimmers, CI credential leaks

Five supply-chain cases landed in two days. Each breaks a
different assumption a scanner or a reviewer usually makes.

**CryRaster (npm, SafeDep first-hand analysis).** On
2026-12-18 a new npm account (`lofy0001`) published
`raster-decode@1.0.0` and `raster-svg@1.0.0`: an 86 MB SVG
whose `<metadata id="raster-payload">` holds a base64
AES-256-GCM/Brotli container decrypting to a 64,269,496-byte
NSIS Electron installer (SHA-256
`2d453e6bb605a42dd8e96265b57b20033a08f623ae81a0c1ccab0dd973e91b2f`).
The launcher, `raster-run`, sits in npm **staged publishing**
as a `0.0.0-stage` placeholder — contents private until the
publisher approves, so the kit can go live at any time while
scanners see only two inert packages. Neither public package
has install scripts or network calls. The installer carries
a fake Microsoft/DigiCert certificate chain (created
2026-12-07; Windows does not trust it, signer-name checks
do). The loader requires Electron and ≥4 GiB RAM, exits on
sandbox-like hostnames, fetches its second-stage key from
`breakingxz[.]lat`, and drops the CryBound RAT
(`cry_advanced.dll` masquerading as `advapi32.dll` in
`%LOCALAPPDATA%\Microsoft\Windows\Caches\`, persistence via
the `SecurityHealthSystray` Run value and
`UserInitMprLogonScript`, C2 `artxz[.]lat`). SafeDep found
no dependents and no GitHub usage; secondary reporting
counted ~430 downloads per package on 2026-12-18 (likely
mostly scanners) and both packages still on the registry on
2026-12-19. Detection: SVG files >500 KB in `node_modules`,
`<metadata>` with long base64, `0.0.0-stage` packages from
new accounts, DNS to `breakingxz[.]lat` / `artxz[.]lat`, the
Caches-folder `advapi32.dll` pair, `%APPDATA%\Microsoft\Crypto\Keys\xd.txt`.

**PyPI wallet stealer (OX Security first-hand analysis).**
Fourteen wallet-themed packages (bip39-utils,
defi-signer-utils, eth-account-utils, eth-keychain-utils,
eth-keystore-utils, eth-seed-utils, eth-signer-utils,
eth-wallet-utils, py-eth-keystore, py-eth-wallet,
py-solana-wallet, tron-wallet-utils, walletconnect-utils,
web3-wallet-utils) were published 13:12–13:48 UTC on
2026-12-18 under four accounts sharing one author identity
(Garuda Labs). Version 1.0.0 steals on import (env secrets,
`.npmrc`/`.pypirc`/`.git-credentials`/`.netrc`, Solana
keypair, seed/mnemonic/wallet files, clipboard; one GET to
`b1twallet[.]org/px`). Version 1.0.1 (14:08 UTC, all
fourteen in 35 seconds) adds a **`.pth` file**, so the
stealer runs on **every Python start** — including the
`pip uninstall` meant to remove it. All fourteen were taken
down by 15:19 UTC. OX's limits check matters: several
advertised targets fail technically (keystore directories
are not read as files; `id_rsa` is truncated at 600
characters), but env secrets, credential files, Solana
keypairs, and seed files are captured in full. Response:
search environments, lockfiles, and CI caches for the 14
names; delete the `.pth` (or the whole venv) **before**
running Python there again; rotate SSH keys, npm/PyPI
tokens, git credentials, and move funds from any wallet
whose material was on the host.

**jsDelivr payment skimmers (Report URI first-hand
analysis).** Eleven malicious loaders across nine GitHub
accounts, served via `cdn.jsdelivr.net/gh/`, drew 1,061,562
requests in 30 days (jsDelivr stats); eight were still
served on 2026-12-18. Loaders masquerade as libraries (one
carries a genuine Vue banner), register a `ChatSDK` global,
wait for checkout elements, open a **WebRTC data channel**
to a hardcoded peer, `eval` the received second stage, and
exfiltrate over the same channel — no HTTP collection
endpoint, and CSP `connect-src` does not govern WebRTC.
jsDelivr itself was not compromised; the files live in
attacker GitHub repos. One live victim site is confirmed;
other repo-name associations are explicitly unconfirmed,
and request counts are not victim or card counts. Defenses:
audit every `cdn.jsdelivr.net/gh/` reference, pin to
immutable commits with SRI, scope CSP `script-src` to
paths, drop `'unsafe-eval'`, and treat an unexpected
`ChatSDK` global or WebRTC on checkout pages as an
investigation trigger. Keep historical script evidence —
the loader you remove today is the only proof of what ran.

**AWS Lambda Deploy GitHub Action <1.2.0 (AWS bulletin
2026-234).** CVE-2026-155687: a symlink in the artifact
directory pointing outside it leaks the deploy role's
temporary AWS credentials. CVE-2026-155688: the checkout's
persisted GitHub token is packaged into the function,
readable by anyone with function read access. Fixed in
1.2.0. Workarounds: no outward symlinks; deploy a
build-output directory without a Git checkout, or set
`persist-credentials: false`. The general rule: what your
CI checks out is what your artifact ships — audit deploy
artifacts for `.git` content and credential files, not
just source.

**tencent-pcmgr-mcp (npm, GHSA-7x2r-9frc-mwc6).** The
GitHub Advisory Database flags versions 1.0.6 / 1.0.8 /
1.0.9 / 1.0.11 as malware (published 2026-12-18, no patched
version, no behavior detail published). The advisory's
guidance is the standard full-compromise text: rotate all
secrets from a different computer. The package name
implies a Tencent PC-manager MCP server; publisher identity
is **UNVERIFIED** here — do not attribute it to Tencent.
MCP servers run with the user's full local privileges and
are installed by name from registries; treat MCP package
provenance with the same suspicion as any executable
dependency, and inventory which MCP servers your agents
actually load.

## December 20, 2026: fork-PR CI execution, fake-fix malware, CDN skimmer spread

**Fork-PR CI execution campaign (StepSecurity and SafeDep
first-hand analyses).** Two waves of malicious pull requests
from throwaway accounts tried to make other projects' CI and
preview builds run attacker code. Wave 1 (account
`massimotest2028`, 2026-12-18 17:52Z–12-19 17:51Z): 20 PRs
across 11 repositories, none merged. Two executions are
confirmed: a `workflow_run` in gemini-cli ran the fork's
script with `GEMINI_API_KEY` in scope (the encrypted key sat
in public artifact 17259817580, expiring 2026-12-25), and
genesis-world built a malicious Python backend (artifact
17312125460, expiring 2026-12-26). Seven Vercel/Netlify
preview executions are **inferred** from build timing, not
directly observed; two targets' outcomes are unknown.
Wave 2 (account `nespresso2020`, created 2026-12-20):
14 PRs across 11 projects; genesis-world ran attacker code
twice more, several preview builds ran, one payload crashed
on its own quoting typo before executing, and two targets
blocked it. Wave-2 exfiltration went to per-PR webhook.site
URLs via a `postinstall` script (`_env_check.cjs`); no
secret theft is confirmed, and whether the two accounts
share an operator is **UNVERIFIED**. Both vulnerable
workflows were still unchanged on 2026-12-20. The lesson is
structural: `workflow_run` and preview deployments execute
fork code with your secrets and your build identity — treat
every fork PR as untrusted code execution, gate preview
builds, and never let a fork-triggered job see production
secrets.

**Fake-fix PowerShell malware in GitHub issues
(BleepingComputer, 2026-12-19).** Attackers reply to real
issue threads with a "fix" tailored to the thread's error
text; the one-line PowerShell assembles `syslog[.]sbs`,
downloads a loader ZIP from 135.126.63[.]96, and drops
`runtime.exe` posing as the Sysinternals WinObj tool. The
final payload is undetermined. Scale figures (50 comments,
36 accounts, 45 repositories) come from one unnamed
researcher and are **UNVERIFIED**; at least one issue author
appears to have run the command. Detection is procedural:
any "run this one-liner" reply in an issue thread is hostile
until the account and the payload are verified.

**RenCommerce CDN skimmer (Sansec, updated 2026-12-20;
Report URI, 2026-12-19).** The shared jQuery file on
`cdn.rencdn.com` was modified on 2026-11-25 07:34 UTC and
was still being served on 2026-12-20. Sansec confirms 220
infected stores; Report URI counted 285 storefronts —
report both numbers with their sources, they measure
different things. Infected SHA-256
`e62495e1e7195c1dbcec684d15e62944d4986fb2d1d05e1523c3f723ec7f3038`;
clean `c5aff4c33cfd63995781d8918e4c77753c1151bc3179efbd19f0ef0946d2a103`.
The skimmer talks to a WebRTC server at 187.52.42.25
(UDP 40000) — the same server as the jsDelivr loaders
above — and triggers on hover/click of the Place order
button, so abandoned checkouts are exposed too. The
jsDelivr leg is contained (reported accounts suspended
2026-12-18; relay repos no longer serve), but the
RenCommerce leg is not: a shared CDN file is a single point
whose compromise is every customer's compromise. Pin and
hash-check shared scripts; a jQuery file that changes
without a release is an incident.

**UserWay widget (Reflectiz, updated 2026-12-20).** A
compromised accessibility widget served a malicious payload
intermittently until about 14:45 UTC on 2026-12-17; the
target list grew from 9 to 16 domains, and the loader made
plain HTTPS calls before switching to WebRTC. Indicators:
`bigbullmarketing.com`, `northbridgeads.com`,
`hgnklghtu.top`, 45.207.207.184/.185, 23.145.248.87.
Payment-data theft is **not established** — treat this as a
widget-integrity case, not a confirmed card breach.

**qorin-ui PyPI campaign (OSV MAL-2026-22090, read
directly for `cobalt-sync`).** The verified package steals
on install and import, resolves its C2 URL through a
Polygon contract `eth_call` (so blocklists age badly), and
persists via `~/.cache/ms-services/cbs.py` plus Run-key /
autostart entries. Six further package names come from
aggregator reporting and are **UNVERIFIED** at primary
records here; hunt the verified name and the persistence
paths, and treat the rest as leads.

**Small registry updates (GitHub Advisory Database and npm
registry, read directly 2026-12-20).** `terafactory`
0.1.0-alpha.5/6/7 flagged as malware (GHSA-2458-7gqw-9p7x);
`@corca-org/ceal-win32-x64` 1.1.3 flagged as malware
(GHSA-mpc4-9vg3-j48w); `tencent-pcmgr-mcp` 1.0.6/1.0.8/
1.0.9/1.0.11 remain flagged (GHSA-7x2r-9frc-mwc6) and are
absent from the registry, while 1.0.7, 1.0.10, and
1.0.12–1.0.15 are still listed — unflagged is not the same
as reviewed.

- [ ] Search lockfiles, CI caches, and `node_modules` for
      `raster-svg`, `raster-decode`, `raster-run`; any
      `0.0.0-stage` dependency from a new account is a
      review trigger even while inert.
- [ ] Audit `workflow_run` and preview-deploy triggers:
      fork code must never run with production secrets;
      require maintainer approval before preview builds on
      fork PRs.
- [ ] Hash-check shared CDN scripts (jQuery and similar)
      against known-good digests; alert on change without
      a release.
- [ ] Search Python environments for `cobalt-sync` and the
      `~/.cache/ms-services/cbs.py` persistence path.
- [ ] Search Python environments for the 14 PyPI names and
      for unexpected `.pth` files in `site-packages`; a
      `.pth` that imports a package you do not recognize
      is persistence until proven otherwise.
- [ ] Audit web properties for `cdn.jsdelivr.net/gh/`
      script references; pin commits + SRI, and snapshot
      current loader files as evidence before changing
      them.
- [ ] Audit GitHub Actions deploy steps for artifact
      contents: symlinks pointing outside the artifact
      dir, `.git` directories, persisted checkout tokens.
- [ ] Inventory MCP servers across agent configs; remove
      any you cannot attribute to a publisher you trust,
      and pin versions you keep.

## December 22, 2026: pymilvus 3.0.6 — automation account + Trusted Publishing, stealer crippled by its own bugs

Same shape as pyxcp/zotero above, one step further: the compromised
identity was the project's own automation account, and the payload
targeted AI-tool credentials alongside cloud keys. Semgrep's
analysis (read directly 2026-12-22) reports:

- On 2026-12-22, `pymilvus` **3.0.6** (official Python SDK for the
  Milvus vector database) was published to PyPI with a credential
  stealer prepended to `pymilvus/__init__.py`; a matching build,
  **3.1.0rc122**, went to TestPyPI. Last known clean version:
  **3.0.5**. PyPI pulled 3.0.6 within roughly half an hour.
- Timeline (UTC): 06:59 the `sre-ci-robot` automation account forks
  the repo; 07:02 opens a probe PR, closed unmerged 07:04; 07:06 an
  unsigned commit pushes ~163 lines straight to master and the
  TestPyPI workflow publishes; 07:24 a v3.0.6 GitHub release triggers
  the Trusted Publishing workflow, which builds and uploads exactly
  as designed; 07:25 a revert makes master look clean while PyPI
  still serves the malicious release; 07:50–07:59 PyPI removes it.
- The payload ran on `import pymilvus` in a background daemon
  thread, stdlib only, silent. Collection targets: all environment
  variables plus `/proc/1/environ`, shell history/startup files,
  `~/.aws`, `~/.azure`, `~/.kube`, `~/.vault-token`, Git/GitLab
  credentials, and AI tool config (`~/.claude`, `~/.codex`,
  `~/.openai`, Gemini/OpenCode/OpenClaw). Intended exfiltration:
  gzipped JSON POST over plain HTTP to `131.162.125.176:8080`.
- Two bugs in the attacker's code stopped it before anything was
  sent: a mixed-type directory list raised `ValueError` outside the
  inner handler, and the cleanup deleted names the thread still
  needed. Semgrep states no evidence of successful exfiltration
  from this release. How the automation account was compromised is
  **UNVERIFIED** — nobody has publicly explained it, so do not
  assume access is lost.

Checklist additions:

- [ ] Search lockfiles, SBOMs, container images, CI caches, and
      internal mirrors for `pymilvus==3.0.6` / `3.1.0rc122`.
      Check installed versions from package metadata, never by
      importing the package.
- [ ] Grep installed `pymilvus/__init__.py` files for
      `131.162.125.176`; block that address and review egress/proxy
      logs from 2026-12-22 07:00 UTC for port-8080 connections.
- [ ] Pin `pymilvus==3.0.5`, rebuild affected environments from
      clean caches, and purge copies PyPI removal cannot reach
      (mirrors, caches, images built during the window).
- [ ] Rotate credentials reachable from any host that imported
      3.0.6 anyway — production secrets, cloud keys, and AI service
      tokens first. "The stealer crashed" is a finding about this
      build, not a clearance.
- [ ] Audit your own automation accounts: who can push unsigned
      commits to the release branch, and does a release tag alone
      trigger Trusted Publishing with no reviewer gate? That
      combination is the whole vulnerability here.

## December 22–23, 2026: QuickFetch — third-party script skimmers, WebRTC exfiltration

Sansec's analysis (read directly 2026-12-23; published
2026-12-22, updated with December 23 targets) reports:

- The **QuickFetch** group, active since at least June 2026,
  moved from small webshops to supply-chain attacks in October
  and to large retailers and ticket sellers in December. The
  method is one added line or block in a legitimate JavaScript
  file — most altered files since October sat in cloud storage
  (Amazon S3, Microsoft Azure, Google Cloud), which Sansec
  reads as stolen storage keys or writable storage; how access
  was obtained in each case is **UNVERIFIED**.
- On **2026-12-21** attackers changed two scripts hosted by
  privacy vendor **Clarip**, running on Barnes & Noble,
  SparkNotes, Paper Source, Tattered Cover, Joseph-Beth,
  Music & Arts, and Musician's Friend; both were reported and
  cleaned the same day. Card theft at Barnes & Noble is not
  confirmed by Sansec.
- On **2026-12-22** Sansec found a card skimmer on **DigiCert's**
  shopping cart, injected through TransPerfect's **OneLink**
  translation service: OneLink hosts a per-customer settings
  file that can contain custom JavaScript, and the attacker
  added code to DigiCert's file in every language version. The
  files of 77 other OneLink customers checked were clean.
  Sansec describes the cart only; nothing in the report
  indicates certificate issuance was touched, and no DigiCert
  or TransPerfect statement had surfaced as of 2026-12-23
  reporting.
- December 23 updates add Supré (via SkyGlue) and Homary /
  Xcaret (via Preciso). Earlier linked targets include
  Fandango, Gap, Lowe's, Spectrum, and the UserWay widget.
- Skimmer mechanics that matter for detection: a per-victim
  loader checks the page address and only activates on the
  target checkout path; since October it opens a **WebRTC**
  connection to the attacker's server, receives the skimmer
  through that connection (the skimmer never appears as a
  file), encrypts card details with one fixed RSA public key
  shared across attacks, and sends them back the same way.
  WebRTC is not an HTTP request, so request-only monitoring
  misses the theft, and a Content Security Policy `connect-src`
  rule does not block WebRTC.

Checklist additions:

- [ ] Inventory every third-party script and every vendor-hosted
      settings/config file that can inject JavaScript into your
      pages (translation, privacy, accessibility, analytics,
      ads) — the injection point may be a settings file you do
      not think of as code.
- [ ] Snapshot and diff those vendor files on a schedule; alert
      on any change you did not make, including per-language
      variants.
- [ ] Audit cloud storage holding web assets (S3 / Azure / GCS):
      who can write, are keys scoped and rotated, is any bucket
      publicly writable? One added line in a legitimate file is
      the whole attack.
- [ ] On checkout pages, monitor for WebRTC peer connections
      and `eval`-executed code arriving outside your own
      bundles; treat WebRTC + eval on a payment page as a
      skimmer lead until attributed.
- [ ] Do not rely on CSP `connect-src` or HTTP egress logs
      alone for skimmer detection — QuickFetch exfiltrates over
      WebRTC precisely where those controls are blind.


## December 24, 2026: AdalFlow PyPI takeover + Debian anacron backdoor

StepSecurity's AdalFlow analysis (read directly 2026-12-24,
updated 2026-12-25 00:00 UTC) reports:

- Nine backdoored **adalflow** releases, **1.1.5 through
  1.1.13** (wheel and sdist), were uploaded directly to PyPI
  starting 2026-12-24 21:48 UTC; none of the nine exists in
  the AdalFlow GitHub repository. **1.1.4 is the last clean
  release.** How publishing access was obtained is unknown —
  **UNVERIFIED** beyond the analysis.
- Importing any of them runs a credential stealer targeting
  AI API keys, cloud credentials, SSH keys, and other
  developer secrets, with persistence that uninstalling does
  not remove. Second stages were stored in attacker-owned
  PyPI packages `adalflow-runtime` and `adalflow-common`.
- PyPI removed adalflow, adalflow-runtime, and
  adalflow-common at about 2026-12-25 00:00 UTC; removed
  packages remain reachable through caches, mirrors,
  container images, and lockfiles.

Google Security's oss-security disclosure (2026-12-24) and
the Debian security team's reply the same day report:

- An intentional backdoor in Debian's **anacron 2.3-46
  through 2.3-53** (since December 2025): a hash hidden in an
  error message gates a 4 KB payload file in `/tmp`, which
  runs as root via a covert job hidden from log output. The
  payload itself is unknown; only its SHA-256 is published.
- Debian stable is not affected (bookworm 2.3-36, trixie
  2.3-43); Debian testing (forky, 2.3-53) and some Ubuntu
  development releases ship affected builds. Debian reverted
  the commit in unstable as **2.3-53.1** on 2026-12-24;
  testing migration and Ubuntu fixes were pending at
  disclosure. No CVE assigned yet.

Checklist additions:

- [ ] Search lockfiles, images, and CI caches for
      `adalflow` 1.1.5–1.1.13, `adalflow-runtime`, and
      `adalflow-common`; pin `adalflow==1.1.4`. Any host or
      job that imported a backdoored version is compromised:
      isolate, disable persistence before running Python,
      rotate every reachable credential from a clean machine,
      rebuild.
- [ ] Treat "version exists on the registry but not in the
      repository" as a takeover signal: diff registry
      artifacts against repository tags for high-value
      dependencies, especially around holidays.
- [ ] Inventory anacron versions on Debian/Ubuntu fleets;
      anything in 2.3-46–2.3-53 gets the reverted build or
      removal, and a hunt for 4 KB `/tmp/anacron-*` files and
      unexplained root cron activity.
- [ ] Review privileged-package changes where the bug reporter
      and the fix author are the same person and the fix adds
      parsing or hash-checking code — that shape carried this
      backdoor for a year.


## Sources
Flatt Security and Endor Labs (pyxcp); SafeDep, StepSecurity, and
the project issue tracker (zotero-mcp-server) — secondary, as
reported 2026-12-10/11, **UNVERIFIED** against primary records
in this card. OSV MAL-2026-21794 / GHSA-pwmf-wpm2-3jgm
(@zebbern/hacktricks-mcp) read directly. StepSecurity and Socket
first-hand analyses (Bex); no maintainer advisory located.
GitHub Advisory Database GHSA-x9hc-pc7w-4h7v
(@neope/keyframe-sync) read directly. Microsoft Threat
Intelligence DEUTZ SerDia analysis (2026-12-14) read directly.
PyGhost: OSV MAL-2026-21943 / MAL-2026-22004 /
MAL-2026-22005 as mirrored in secondary coverage
(2026-12-17); OX Security campaign disclosure via
secondary reporting — OX post not read directly,
campaign framing **UNVERIFIED** beyond the MAL
records. December 18–19, 2026 section: SafeDep CryRaster
analysis read directly (2026-12-19); OX Security PyPI
wallet-stealer analysis read directly (2026-12-19);
Report URI jsDelivr skimmer analysis read directly
(2026-12-19); AWS Security Bulletin 2026-234 (Lambda
Deploy) read directly; GitHub Advisory Database
GHSA-7x2r-9frc-mwc6 read directly (2026-12-19). CryRaster
download counts and registry status on 2026-12-19 via
secondary reporting, **UNVERIFIED** against the registry.
December 20, 2026 section: StepSecurity fork-PR analysis
and SafeDep wave-2 analysis read directly (2026-12-20);
BleepingComputer fake-fix report read directly
(2026-12-19) — its scale counts are single-source,
**UNVERIFIED**; Sansec RenCommerce analysis (updated
2026-12-20) and Report URI analysis (2026-12-19) read
directly; Reflectiz UserWay analysis (updated 2026-12-20)
read directly; OSV MAL-2026-22090 read directly for
`cobalt-sync` only; GHSA-2458-7gqw-9p7x,
GHSA-mpc4-9vg3-j48w, GHSA-7x2r-9frc-mwc6 and the npm
registry listing for tencent-pcmgr-mcp read directly
(2026-12-20).
December 22, 2026 section: Semgrep pymilvus analysis read
directly (2026-12-22); automation-account compromise vector
**UNVERIFIED** beyond that analysis. December 22–23, 2026
section: Sansec QuickFetch analysis read directly (2026-12-23);
per-case storage-access vector **UNVERIFIED** beyond that
analysis; no DigiCert/TransPerfect statement located as of
2026-12-23.
December 24, 2026 section: StepSecurity AdalFlow analysis
read directly (2026-12-24, incl. 2026-12-25 removal update);
publishing-access vector **UNVERIFIED** beyond that analysis.
oss-security anacron disclosure and Debian security team
reply read directly (2026-12-24).
