# Auto-Approval Must Be Decided After Expansion — Crush CVE-2026-160396

**Status: INTEL CARD · primary CVE record read 2026-12-27**
**Severity:** High in malicious repositories · **Not in
CISA KEV** (catalog 2026.12.23)

> Anti-inflation: reading this card = L1 at most. Evidence
> toward L2 is a recorded test: a repo file name that
> glob-expands to a dangerous flag still prompts.

## The case (2026-12-26)

- **CVE-2026-160396** — Charmbracelet Crush before
  **1.2.0**, CVSS v4.0 7.3 / v3.1 7.0. The bash tool
  auto-approval logic checked `git grep` flags before
  shell glob expansion, so a malicious repository could
  commit a file whose name expands to a `-O<command>`
  option; when the agent ran auto-approved `git grep`,
  the command executed with no permission prompt.
  **Fixed in 1.2.0.** Not in CISA KEV.
- Verdict: Crush below 1.2.0 = **High** in untrusted
  repos, floor 1.2.0.

## 1. The pattern

An allowlist checked against the unexpanded command
string approves a different command than the shell
runs. Glob expansion, variable substitution, aliases
and config-file includes all rewrite argv after the
check. Auto-approval must be decided on the final,
fully expanded argv — or not granted for commands
whose arguments the workspace can influence.

## 2. Checklist

- [ ] Inventory coding agents and versions; Crush below
      1.2.0 = upgrade.
- [ ] For every auto-approved command, ask what the
      workspace controls: file names, config, env.
- [ ] Negative-test in a throwaway repo: a file name
      expanding to a dangerous flag must prompt or be
      rejected, never silently run.
- [ ] Treat cloned-repo file names as untrusted input
      in agent threat models.

## Sources

- CVE record: https://www.cve.org/CVERecord?id=CVE-2026-160396
- Release: https://github.com/charmbracelet/crush/releases/tag/v1.2.0
