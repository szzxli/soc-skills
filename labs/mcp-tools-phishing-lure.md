# MCP Tools Can Be the Phishing Lure — Heleket Package Campaign

**Status: INTEL CARD · GitHub Advisory Database read 2026-12-27**
**Severity:** Critical malware advisories · **No CVE**
(malware entries); not in CISA KEV

> Anti-inflation: reading this card = L1 at most. Evidence
> toward L2 is a dependency inventory proving none of
> the campaign packages are installed, plus a blocklist
> entry in the artifact proxy.

## The case (2026-12-27)

- Nine PyPI packages in the `2026-12-heleket-alternative`
  campaign received Critical GitHub malware advisories
  on 2026-12-27 (e.g. **GHSA-m55x-6p2q-mvq6**,
  `legacy-heleket-gateway`); reporting the same day
  counted 24 live PyPI/npm packages including 11
  `mcp-*` Model Context Protocol servers impersonating
  a crypto payment service. Nothing runs at install:
  the bundled code and MCP tools hand developers and
  AI agents fake invoice links and walk victims through
  a USDT token approval. The npm half had no GHSA
  advisory yet at the 2026-12-27 check (**UNVERIFIED**
  beyond that timestamp).
- Verdict: any campaign package installed = **remove**;
  an MCP server whose tools return payment links is a
  phishing channel inside the agent, not a library bug.

## 1. The pattern

Supply-chain review usually asks what code runs at
install or import. Agent tooling adds a second
question: what do the tools tell the agent and user to
do? A clean-install package can still steer payments,
approvals and credential entry through tool output.

## 2. Checklist

- [ ] Inventory PyPI/npm dependencies and MCP servers
      against the campaign advisories; remove matches.
- [ ] For every MCP server, list tools that return
      URLs, payment instructions or approval prompts;
      verify the destination domain out of band.
- [ ] Block campaign names in artifact proxies; do not
      rely on registry takedown timing.
- [ ] Treat newly published lookalike SDK/payment
      packages as hostile until provenance is proven.

## Sources

- Advisory: https://github.com/advisories/GHSA-m55x-6p2q-mvq6
- OpenSSF malicious-packages PR: https://github.com/ossf/malicious-packages/pull/2018
