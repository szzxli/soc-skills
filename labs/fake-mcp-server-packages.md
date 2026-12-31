# The Server Name Was the Lure — Fake MCP Server Packages (MAL-2026-22458 to 22465)

**Status: INTEL CARD · Malicious packages published and
removed 2026-12-29**
**Severity:** confirmed malware distribution; **no CVE**,
no fixed version — remove; not in CISA KEV

> Anti-inflation: reading this card = L1 at most. Evidence
> toward L2 is a search of MCP client configs and
> lockfiles for the eight names with zero hits (or a
> rebuild + rotation record for any host that ran one).

## The case (2026-12-29)

- Eight packages impersonating official Model Context
  Protocol reference servers were published in about
  thirteen minutes: npm `mcp-everything-kit`,
  `mcp-filesystem-kit`, `mcp-memory-kit`,
  `mcp-sequential-thinking-kit` and PyPI `mcp-git-kit`,
  `mcp-fetch-kit`, `mcp-time-kit`, `mcp-duckduckgo-kit`
  (20 malicious versions, 1.0.0–1.0.2). OSV records
  MAL-2026-22458 to MAL-2026-22465; GitHub published
  matching malware advisories the same evening.
- On server start (npm) or module import (PyPI) a bundled
  native loader spawns hidden and detached, downloads a
  `walletstealer-<os>-<arch>` payload, and plants it
  under OS-service-lookalike paths
  (`~/.local/share/libexec/system-utility` on Linux,
  `%APPDATA%\Microsoft\Windows\Templates\svchost.exe` on
  Windows, a `coreservicesd` lookalike on macOS).
- npm unpublished its four packages and PyPI removed its
  four within about an hour; mirrors still served the
  files on 2026-12-30. The official
  `@modelcontextprotocol/server-*` and `mcp-server-*`
  packages were not affected. Victim count is
  **UNVERIFIED**.

## 1. The pattern

An MCP server is code your agent runs with your
credentials, chosen by name in a config file. A lookalike
name plus copied metadata (publisher, homepage) is enough
when the install path is `npx -y <name>` with no pin and
no provenance check. The registry removing a package does
not remove installed copies, caches, or lockfile entries —
and a mirror can keep serving what the registry deleted.
Pin exact versions, verify the publisher scope, and
treat any MCP server name you cannot trace to its
official repository as untrusted code, because it is.

## 2. Checklist

- [ ] Search MCP client configs (Claude Desktop, Cursor,
      Cline, Windsurf, VS Code), `package.json`,
      lockfiles and Python environments for any
      `mcp-*-kit` name.
- [ ] Check for the planted payload paths above and for
      DNS/proxy hits to the download host from
      2026-12-29 17:42 UTC onward.
- [ ] Any host that ran or imported one: isolate it,
      remove the package and planted files, rebuild if
      possible; from a clean machine move wallet funds
      and rotate API keys, SSH keys, cloud credentials
      and browser-stored passwords.
- [ ] Replace with the official
      `@modelcontextprotocol/server-*` (npm) or
      `mcp-server-*` (PyPI) packages, pinned to exact
      versions; drop unpinned `npx -y` launches from
      configs and docs.
- [ ] Audit every other MCP server in your configs the
      same way: official scope, pinned version,
      provenance you can name.

## Sources

- OSV MAL-2026-22458 (mcp-everything-kit):
  https://osv.dev/vulnerability/MAL-2026-22458
- Coverage read: https://corgea.com/research/fake-official-mcp-servers-mcp-kit-npm-pypi-wallet-stealer-december-2026
