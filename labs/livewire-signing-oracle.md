# The Signature Was the Vulnerability — Laravel Livewire Signing Oracle (GHSA-cj62-77f8-5j8p)

**Status: INTEL CARD · Advisory published 2026-12-29**
**Severity:** Critical (GitHub advisory rating); **no CVE**
and no CVSS at the 2026-12-30 check; not in CISA KEV

> Anti-inflation: reading this card = L1 at most. Evidence
> toward L2 is a dependency inventory showing
> `livewire/livewire` at 4.4.14 or later (or proof no
> reachable component uses `WithPagination`), plus key
> rotation records if a vulnerable version was exposed.

## The case (2026-12-29)

- Livewire **4.3.2 through 4.4.13** let an unauthenticated
  attacker get the server to sign crafted data that
  Livewire later trusted as type information during a
  component update, instantiating objects of arbitrary
  classes. With classes that ship with Laravel that
  exposes `APP_KEY` and configuration, reads database
  records, and executes PHP on the server.
- Exposure needs one reachable component using the
  `WithPagination` trait — including a component behind
  open registration. No other special configuration;
  production mode is affected. Livewire 3.x and
  4.0.0–4.3.1 are not affected.
- Fixed in **4.4.14** (2026-12-29); the advisory lists no
  workaround other than upgrading. No CVE, no CVSS, and
  no reported in-the-wild exploitation at the
  2026-12-30 check — which also means CVE-driven
  scanners can miss it entirely.

## 1. The pattern

A signature proves the server touched the data, not that
the server meant it. Any endpoint that signs
client-supplied structure and later treats the signed
blob as trusted type metadata is a signing oracle:
authentication of origin is being used as authorization
of content. Audit every "signed snapshot" round-trip for
who chooses the fields being signed, and never let
client-chosen type names reach an instantiator.

## 2. Checklist

- [ ] Inventory `livewire/livewire` versions across apps
      (`composer show livewire/livewire`); flag
      4.3.2–4.4.13, including transitive installs via
      Filament 5 tables.
- [ ] Grep components for `WithPagination` and record
      which are reachable without authentication or
      behind open registration.
- [ ] Upgrade to 4.4.14 or later, redeploy, restart PHP
      workers; confirm with `composer audit` (it reads
      the GitHub advisory even without a CVE).
- [ ] If a vulnerable version was internet-reachable,
      rotate `APP_KEY` and every credential in
      configuration (database, mail, third-party
      services) — treat config as exposed, not just the
      app.
- [ ] Hunt logs for component-update requests with
      malformed type metadata and for unexpected class
      instantiation errors before the upgrade.

## Sources

- GitHub advisory GHSA-cj62-77f8-5j8p (2026-12-29):
  https://github.com/livewire/livewire/security/advisories/GHSA-cj62-77f8-5j8p
- Livewire 4.4.14 release:
  https://github.com/livewire/livewire/releases/tag/v4.4.14
- Coverage read: https://thehackernews.com/2026/12/laravel-livewire-patches-critical-flaw.html?m=1
