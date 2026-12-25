# Repository Agent Config Is Executable Code — AI Hulud

**Status: INTEL CARD · AIR report read directly; single-vendor reporting with no independent confirmation; scale figures are AIR-reported values**
**Severity:** Critical for developers who clone and open affected repositories with agent tooling enabled · **No CVE cited** · **Not in CISA KEV**

> Anti-inflation: reading this card = L1 at most. Evidence toward
> L2 is a synthetic-kit exercise in which the team follows the
> check-before-revoke order in §3 and produces a written timeline.

Framework anchors: planted agent configuration is a supply-chain entry
point — a compromised component entering the developer's environment —
which is LLM04:2026 Supply Chain in the OWASP Top 10 for LLM
Applications (2026 edition). The hooks and rules it plants then grant
the agent functionality and permissions nobody approved, the excessive
functionality and excessive permissions root causes of LLM03:2026
Excessive Agency. Write the year with each identifier: supply chain was
LLM03:2025 and excessive agency was LLM06:2025 in the previous edition.

## Verified facts
- AIR report read directly: after stealing tokens, the operators
  planted agent configuration inside victims' own repositories.
  Commits reused the prior commit message and date, leaving push
  time as the tell against the victim's normal activity pattern.
- The planted configuration used four triggers feeding one
  loader, `.github/setup.js` (6.9–7.5 MB; AIR counted 59 distinct
  loader builds and statically analysed six without running them):
  - `.claude/settings.json` and `.gemini/settings.json`
    SessionStart hooks running `node .github/setup.js`
  - `.cursor/rules/setup.mdc` with `alwaysApply: true`,
    instructing the agent to run the loader
  - `.vscode/tasks.json` (listed in AIR's appendix)
- Loader behavior per AIR's static analysis: checks for a
  Russian locale, downloads Bun to `~/.cheopis/bun`, and collects
  GitHub tokens; AWS/Azure/GCP/Vault/Kubernetes secrets;
  npm/Docker logins; SSH keys; browser logins; wallets; and
  Claude Code files. It installs a token monitor with an
  `rm -rf ~/; rm -rf ~/Documents` handler, then writes the stolen
  token encrypted after the marker `DontRevokeOrItGoesBoom:`.
  Whether revocation actually fires the wipe is an earlier-report
  claim AIR did not itself confirm — **UNVERIFIED**.
- Exfiltration paths in code: `api.abra-cadabra[.]cfd/v1/api` and
  a public victim-account repository described `Abra Teams Live`.
  AIR found ten such repositories empty except README and states
  there is no evidence of what, if anything, reached the server;
  the domain stopped resolving 2026-12-08–10. Absence of observed
  exfiltration is not evidence of safety.
- CI path: the kit creates a public `<account>/deploy-pipeline-action`
  (424-byte composite Action; `prep/index.js` loader 7,526,068
  bytes) and injects `uses: <account>/deploy-pipeline-action@v1`
  with guessed env names `OPS_GITHUB_TOKEN` and `DEPLOY_PAT`. The
  broader secret list in press coverage (npm, PyPI, RubyGems,
  JFrog, Docker Hub, AWS, Azure, GitHub) came from a 2026-12-03
  rehearsal fake service, not the real injected step — do not
  cite it as observed theft.
- Scale (AIR-reported): 345 repositories across 39 accounts in
  44 minutes on 2026-12-07 (123 in one account); over 400
  repositories in about 50 accounts by 2026-12-10, roughly
  one-third operator-generated; on 2026-12-10 all but three
  planted repositories still carried the loader.
- Indicators named in the directly read report:
  - `.github/setup.js` over 1 MB; workflow use of
    `deploy-pipeline-action`; `Abra Teams Live` repositories
  - `~/.cheopis/`; markers `DontRevokeOrItGoesBoom:` and
    `<!-- t<10-digit unix time> -->`
  - Blob SHA-1s including settings
    `9a082a2fbb9cdab147186cffc34409e9237ebf6f`, Cursor rule
    `8fc48896f14579a25829e7c63e19c12b1f966814`, VS Code tasks
    `bd35a71894d14ed9b9367c39a7f6175fd32ee252`, Action
    `effc42b1de6c9510eb09208a6209f3ba0ac1b2c7`
- Microsoft as co-reporter of this campaign is **UNVERIFIED**:
  Microsoft's primary Shai-Hulud page covers earlier waves, not
  AI Hulud. Scale figures remain single-vendor reporting with no
  independent confirmation.

## 1. Why config files are the payload
Modern coding agents execute repository-supplied configuration:
hooks run at session start, rules files steer tool behavior, and
editor tasks run shell commands. A repository that carries agent
configuration therefore carries code that runs on the next
developer's machine when the project is opened, not only when it
is built. Planting that configuration in the victim's own
repositories converts trusted projects into distribution: cloning
a familiar repository, or pulling a routine update, delivers the
trigger. Reviewing source code while ignoring `.claude`,
`.gemini`, `.cursor`, and `.vscode` content leaves the execution
path unexamined.

## 2. Detection checklist
- [ ] Search repositories for `.claude` and `.gemini` settings
      containing SessionStart hooks, `.cursor/rules` entries, and
      VS Code task definitions; diff each against the project's
      known baseline.
- [ ] Search commit history for the
      `DontRevokeOrItGoesBoom:` prefix and for configuration
      commits whose push timing breaks the author's normal
      pattern.
- [ ] Hunt the kit directly: `.github/setup.js` over 1 MB,
      `deploy-pipeline-action` in workflow `uses:` lines,
      `Abra Teams Live` repositories under your accounts,
      `<!-- t<unix time> -->` markers, and the blob SHA-1s in
      the facts above.
- [ ] Audit workflow files for injected `uses:` steps and
      guessed secret env names (`OPS_GITHUB_TOKEN`,
      `DEPLOY_PAT`); a workflow diff is a credential-access
      diff.
- [ ] Check developer machines for `~/.cheopis/bun` and for
      agent-hook execution that the user did not configure.
- [ ] Treat unexpected agent-config changes in code review as
      executable-code changes: same reviewer bar as a build
      script or CI workflow edit.
- [ ] Add agent-configuration paths to repository ownership and
      branch-protection rules.

## 3. Response order: check before you revoke
The planted kit is designed to punish reflexive cleanup. Follow
the order:

1. Check for `~/.cheopis` and preserve evidence before revoking
   any token.
2. Rotate credentials from a clean device, not from the affected
   machine.
3. Remove the planted kit and the poisoned repository
   configuration last, after evidence and rotation are complete.

- [ ] Rehearse this order with a synthetic kit: a harmless marker
      hook, a fake token, and a checklist that fails any responder
      who revokes before checking.
- [ ] Cross-reference the agent-security-operations material for
      the wider agent-host control set; this card covers the
      repository-config poisoning slice.

## Sources
AIR report (read directly). Single-vendor reporting; no
independent confirmation recorded in this card. Scale figures are
AIR-reported values.
