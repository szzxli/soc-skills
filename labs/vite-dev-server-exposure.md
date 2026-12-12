# Dev Servers Are Production Attack Surface — Vite CVE-2026-140097

**Status: INTEL CARD · KEV listing verified; exploitation details UNVERIFIED**
**Severity:** Critical where exposed · CVSS v4.0 9.1 reported (UNVERIFIED) · **In CISA KEV** (added 2026-12-11)

Companion checklist:
[hunt-checklist-cve-2026-140097.md](https://github.com/szzxli/soc-home-lab/blob/main/07-kev-hunting/hunt-checklist-cve-2026-140097.md)

> Anti-inflation: reading this card = L1 at most. Evidence toward
> L2 is an inventory of exposed dev servers in your environment
> with bind addresses and versions, plus the log hunt from the
> checklist.

## Verified facts
- CISA added CVE-2026-140097 to KEV on 2026-12-11 (CISA alert read
  directly): improper encoding/escaping of output in Vite.
- Federal due date reported as 2026-12-14 — **UNVERIFIED** against
  the KEV catalog record.

## Reported, UNVERIFIED (secondary reporting)
- In-the-wild exploitation from 2026-12-10 against public-facing
  Vite dev servers, deploying a customized Havoc Demon implant
  via a Rust loader (`cellbudget.exe`) with C2 disguised as
  Kubernetes API traffic. CVSS v4.0 9.1, GHSA-p4f5-76q4-ffq7,
  CWE-116.
- Mechanism: the dev server embeds request-derived module
  identifiers from the `__vite-browser-external` /
  `__vite-optional-peer-dep` virtual modules into generated
  JavaScript without escaping, allowing file read and command
  execution.
- Only network-exposed dev servers (`--host` or `server.host`);
  production build output reportedly not affected.
- Affected: vite 4.0.0–6.4.5, 7.0.0–7.3.7, 8.0.0–8.1.6,
  8.2.0–8.2.4, 8.3.0–8.3.6, vite-plus <= 1.5.0. Fixed: 6.4.6,
  7.3.8, 8.1.7, 8.2.5, 8.3.7, vite-plus 1.5.1. No 4.x/5.x fix
  reported.

## 1. Why dev tooling keeps getting owned
Dev servers are built for a trusted laptop and routinely end up
on shared networks: `--host` for phone testing, preview
environments, containers that run the dev command as the service,
CI artifacts that keep the dev config. The process holding the
port also holds source code, cloud credentials, and registry
tokens — a better prize than many production hosts.

## 2. Standing controls
- [ ] Bind dev servers to localhost by default; shared access goes
      through an authenticated reverse proxy, never a raw port.
- [ ] Inventory dev tooling like production: lockfiles for
      transitive Vite, preview hosts, long-lived containers
      running dev commands.
- [ ] CI gate: fail deployable artifacts whose dev-server config
      binds a non-localhost host.
- [ ] Hunt before assuming patching is enough: virtual-module
      prefix requests, dev-server child processes, outbound
      traffic that does not match the dev workflow (checklist §3).

## Sources
CISA KEV alert 2026-12-11 (read directly). Exploitation and
version details: secondary reporting of Unit 42 research,
**UNVERIFIED** against the primary note in this card.
