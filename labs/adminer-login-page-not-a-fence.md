# A Login Page Is Not a Fence — Adminer GHSA-ppcf-545x-q33p

**Status: INTEL CARD · maintainer advisory read 2026-12-27**
**Severity:** Critical where reachable · **No CVE
assigned** at read time; not in CISA KEV

> Anti-inflation: reading this card = L1 at most. Evidence
> toward L2 is an inventory proving no pre-6.3.4 Adminer
> copy is reachable, plus a log hunt for the indicator.

## The case (2026-12-25, Docker image fixed 2026-12-27)

- **GHSA-ppcf-545x-q33p** — Adminer through **6.3.3**,
  maintainer-rated CVSS 9.8, working proof of concept
  in the advisory. Adminer connects to the database
  server a visitor names before checking the login; a
  NUL byte in the database name truncates the PDO
  PostgreSQL connection string so visitor text is read
  as connection options, reaching code execution as
  the web server user. Needs the `pdo_pgsql` driver
  (shipped in the official Docker image), outbound
  connection to an attacker host, executable temp dir
  and OpenSSL 3.x engine support. **Fixed in 6.3.4**
  (2026-12-25); the official Docker `latest` tag only
  caught up on 2026-12-27 — running containers keep
  the old image until pulled and recreated.
- Verdict: reachable Adminer below 6.3.4 = **Critical**;
  a strong Adminer password does not mitigate a
  pre-auth path.

## 1. The pattern

Single-file admin tools dropped on a server become
permanent pre-auth surface. The update trap is part of
the pattern: a fixed release existing is not a fixed
deployment — tags, containers and forgotten copies
under other filenames all lag.

## 2. Checklist

- [ ] Inventory every Adminer copy (including renamed
      files and containers); below 6.3.4 = replace or
      remove, recreate containers from the fixed image.
- [ ] Put HTTP authentication, VPN or IP allowlisting
      in front regardless of version.
- [ ] Hunt access logs for `%00` in the `db` parameter
      together with `sslkey` in `username`.
- [ ] If PostgreSQL is not managed through Adminer,
      remove the `pdo_pgsql` driver.

## Sources

- Advisory: https://github.com/vrana/adminer/security/advisories/GHSA-ppcf-545x-q33p
