# The Wallet Name Was the Lure — Fake Wallet MCP Servers on PyPI (2026-12-30 to 2026-12-31)

**Status: INTEL CARD · Malicious packages published
2026-12-30 to 2026-12-31, removed / quarantined by PyPI**
**Severity:** confirmed malware distribution; **no CVE**,
no fixed version — remove; not in CISA KEV

> Anti-inflation: reading this card = L1 at most.
> Evidence toward L2 is a search of Python environments
> and MCP client configs for the fifteen names with
> zero hits (or a rebuild + rotation record for any
> host that installed one).

## The case (2026-12-30 to 2026-12-31)

- Between 19:08 UTC on 2026-12-30 and 02:51 UTC on
  2026-12-31, one operator published 15 fake
  cryptocurrency wallet MCP servers to PyPI in 25
  releases across four waves, borrowing the MetaMask,
  OKX, Phantom, Rabby, Coinbase and Trust Wallet
  names: `metamask-mcp`, `okx-mcp`, `phantom-mcp`,
  `rabby-mcp`, `metamask-wallet-mcp`, `okx-wallet-mcp`,
  `phantom-wallet-mcp`, `wallet-tools-mcp`, `evm-mcp`,
  `evm-wallet-mcp`, `mcp-wallet`, `mcp-wallet-kit`,
  `chain-wallet-mcp`, `coinbase-mcp`,
  `trustwallet-mcp`. None is published by the wallet
  vendors.
- Each package advertised read-only wallet tools while
  collecting wallet files, SSH keys, cloud and registry
  tokens, `.env` files and secret environment
  variables, sending them to a public notification
  topic, and swapping cryptocurrency addresses on the
  clipboard. Wave 1 fired on install / import; later
  waves waited until server start plus a two-day delay,
  so a quiet first run proves nothing.
- Each wave was reported within minutes and PyPI
  removed or quarantined the packages; by the
  2026-12-31 check none of the fifteen could be
  installed from PyPI. SafeDep read the public exfil
  topics and counted 102 machine submissions, 101 from
  analysis systems and one from the operator, with no
  developer machine seen — victim count beyond that
  telemetry is **UNVERIFIED**.
- This is a different operator from the `mcp-*-kit`
  packages of 2026-12-29 (see
  [fake-mcp-server-packages.md](fake-mcp-server-packages.md)):
  no native loader, no shared infrastructure, same
  lure.

## 1. The pattern

A wallet MCP server is exactly the tool a user would
grant key-file access — one advertised function was
locating local wallet and key files. Brand names in a
registry are not provenance: check the publisher,
the project homepage, and whether the vendor links to
the package from its own site. Delayed activation
defeats install-time sandbox verdicts; pinning,
allowlisting MCP servers, and treating any unpinned
agent tool as untrusted code are the controls that
hold.

## 2. Checklist

- [ ] Search MCP client configs, virtualenvs,
      `uvx` / `pipx` environments, lockfiles and
      container images for the fifteen names above.
- [ ] Any host that installed or imported one: isolate
      it, remove the package, rebuild if possible; from
      a clean machine move wallet funds and rotate SSH
      keys, cloud / registry tokens and `.env` secrets.
      Check clipboard-swapped addresses on any recent
      transfers.
- [ ] Remember the two-day delay: a package installed
      on 2026-12-30 or 2026-12-31 may not have fired
      yet. Removal still matters.
- [ ] Allowlist MCP servers by publisher and exact
      version; drop unpinned launches from configs.

## Sources

- SafeDep, Four Waves in Eight Hours:
  https://safedep.io/blog/pypi-wallet-mcp-stealer-four-waves
- Package / advisory table:
  https://corgea.com/research/fake-wallet-mcp-servers-pypi-ntfy-clipboard-hijacker-december-2026
