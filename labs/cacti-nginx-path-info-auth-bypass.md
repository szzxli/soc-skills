# The Server Runs One File, the App Checks Another — Cacti GHSA-qpc4-4j9q-wc9g

**Status: INTEL CARD · Advisory published 2026-12-27**
**Severity:** CVSS v3.1 9.8 (8.1 counting the nginx
condition) · **No CVE yet**; not in CISA KEV

> Anti-inflation: reading this card = L1 at most. Evidence
> toward L2 is a config inventory proving every PHP
> location checks file existence, plus an admin-account
> review with no unknown accounts.

## The case (2026-12-27)

- Cacti **1.2.0 through 1.2.31** (and develop) decides
  whether a page needs a login from the end of the
  request path. Behind nginx + PHP-FPM **without a
  file-existence check**, a request shaped like
  `user_admin.php/logout.php/` runs the admin page while
  Cacti sees the logout page and skips authentication —
  an unauthenticated visitor creates a permanent
  administrator account. Public PoC in the advisory;
  **no fixed release** at the 2026-12-28 check (1.2.31
  is still latest; a fix PR is open, unmerged).
- Exposed configs named in the advisory include Rocky
  Linux 9's packaged default server (same `php.conf`
  text ships with Fedora/CentOS Stream/AlmaLinux) and
  nginx's published PHP example. Closed configs: nginx
  file check, `cgi.fix_pathinfo=0`, EPEL package's own
  nginx file. Apache: **UNVERIFIED** (not evaluated).
- No exploitation reported in the sources read;
  exploitation status beyond that is **UNVERIFIED**.

## 1. The pattern

Authorization must bind to the code that actually
executes, not to a string the requester controls. Any
allowlist keyed on a URL suffix, header, or
client-supplied page name breaks the moment the server
and the app parse the path differently — the same
family as alternate-path auth bypasses in gateway
management APIs.

## 2. Checklist

- [ ] Inventory Cacti installs with web server type;
      for nginx + PHP-FPM, check **every** PHP location
      (default server included) for a file-existence
      check (`try_files $uri =404;` or equivalent), or
      set `cgi.fix_pathinfo=0` for the pool.
- [ ] Review Cacti administrator accounts; remove any
      you did not create and check creation timestamps
      against the disclosure window.
- [ ] Hunt access logs for `.php/` path shapes reaching
      admin pages without a session.
- [ ] Track GHSA-qpc4-4j9q-wc9g for a CVE and fixed
      release; the config fix closes the route meanwhile.

## Sources

- Advisory: GHSA-qpc4-4j9q-wc9g (Cacti project, 2026-12-27)
- Coverage read: https://blog.ostorlab.co/cacti-auth-bypass-ghsa-qpc4-4j9q-wc9g.html
