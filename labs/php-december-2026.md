# The SAPI Is the Attack Surface — PHP December 2026

**Status: INTEL CARD · PHP advisory GHSA-6mvj-rw88-vq2q read directly; release facts and CNA scores from the PHP advisories as reported consistently across secondary coverage (2026-12-17)**
**Severity:** five Critical (PHP CNA CVSS 4.0 9.2–9.3) · **Not in CISA KEV** (catalog 2026.12.17; no exploitation reported in sources opened)

> Anti-inflation: reading this card = L1 at most. Evidence toward
> L2 is a per-server exposure inventory — PHP version *and* SAPI,
> error-document handlers, MySQL connection charset, shell-call
> sites, JIT state — plus the crash hunt in §3 run against
> retained Apache logs.

## Verified facts (PHP security releases, 2026-12-17)
- Fixed versions: **8.2.37 / 8.3.38 / 8.4.29 / 8.5.14 /
  8.6.1**, fixing 15 vulnerabilities (five Critical, three
  High, seven medium). PHP 8.1 and older get no fix; 8.2
  security support ends 2026-12-31. The November releases
  do not contain these fixes.
- PHP states the Critical issues require non-default
  configuration or uncommon setups. Exposure is a
  configuration question before it is a version question.
- **CVE-2026-151113** (9.2): mod_php use-after-free during
  internal redirects. A PHP-backed `ErrorDocument 400` plus
  a malformed multipart request reenters PHP; command
  execution demonstrated with known runtime addresses, a
  complete remote exploit considered feasible (ASLR bypass
  still needed). The handler flaw dates to PHP 4.4.1/5.0.5
  (advisory read directly). PHP-FPM and PHP-CGI do not use
  the affected lifecycle.
- **CVE-2026-150630** (9.2): mod_php memory corruption
  after an aborted `virtual()`/SSI include.
- **CVE-2026-151070** (9.3): mysqlnd escaping bypass on
  gb18030 connections — an incomplete gb18030 character
  swallows the escape backslash. PDO emulated prepares
  (the PDO default) are in scope; server-side prepares
  and other charsets are not.
- **CVE-2026-128988** (9.2): shell escaping bypass via
  multibyte characters (GBK/GB18030/Big5/Shift_JIS) in
  `escapeshellcmd()` and `mail()`'s fifth argument.
- **CVE-2026-150691** (9.2): OPcache JIT stale pointers
  after a worker dies mid-compilation; code execution
  not demonstrated.
- High: CVE-2026-150185 (ZTS shell-escaping hang),
  CVE-2026-150739 (DateTimeZone loop), CVE-2024-8928
  (aborted-request temp files fill the disk).

## Why this is a SOC lab, not just a patch note
- **Version scanners answer the wrong question.** A server
  on 8.5.13 behind PHP-FPM with utf8mb4 connections and no
  shell calls is exposed to almost none of this; a server
  on the same version running mod_php with a PHP error
  page is exposed to the worst of it. The lab skill is
  building the configuration inventory that separates
  those two servers — SAPI, `ErrorDocument` handlers
  (including inherited config and rewrites), connection
  charset as actually negotiated, locale in force, JIT
  state.
- **The charset flaws are a class, not a bug.** Two of the
  five Criticals are the same lesson in different
  subsystems: the escaper and the parser disagree about
  what a multibyte character is, and the attacker lives
  in the disagreement. gb18030 inherits from the MySQL
  server default when the app does not set a charset —
  "we never configured gb18030" is not evidence. Audit
  the negotiated charset, not the config file.
- **Crash telemetry is the hunt.** PHP publishes no IOCs.
  The mod_php path kills workers; the JIT path crash-loops
  until restart; the temp-file flaw fills disks. Apache
  error logs, worker restart counts, and temp-directory
  growth are the detection surface — and a front end that
  normalizes chunked framing blocks the demonstrated
  trigger, which is itself a finding worth recording.

## 1. Inventory the configuration
- [ ] Per server: PHP version/branch, SAPI
      (`apache2handler` = mod_php), effective
      `ErrorDocument` 400/500 handlers, multipart-parsing
      endpoints, `virtual()`/SSI includes.
- [ ] Per application: MySQL connection charset in force
      (app setting *and* server default), escaping vs
      server-side prepares, shell-call sites and their
      inputs, `mail()` fifth-argument use, PHP/shell
      locale, OPcache JIT state, ZTS or NTS build.
- [ ] Container images and appliances bundling PHP:
      inventory the image tag, not just the host.

## 2. Patch and verify
- [ ] Upgrade to 8.2.37 / 8.3.38 / 8.4.29 / 8.5.14 /
      8.6.1 (or distro fixed package); restart PHP-FPM or
      Apache; verify `php -v` on the running workers.
- [ ] 8.1 and older: branch move or written vendor
      backport. 8.2: patch now, schedule the move before
      support ends 2026-12-31.
- [ ] Stopgaps per path (none is the fix): Apache default
      error documents; mod_php → PHP-FPM; explicit
      `utf8mb4`; request data out of `mail()` extra
      parameters; C/UTF-8 locale; JIT off.

## 3. Hunt
- [ ] Apache error logs (mod_php): worker crashes
      correlated with malformed multipart requests or
      framing-400s answered by PHP error pages.
- [ ] Temp directories: aborted-upload buildup and
      disk-pressure events.
- [ ] gb18030-backed apps: database error patterns
      around escaped inputs; result sets the application
      logic should not have produced.
- [ ] Shell-call sites: metacharacters surviving into
      executed commands; `mail()` calls carrying
      request-derived parameters.
- [ ] JIT servers: crash loops clearing only on restart.
- [ ] Record log coverage for the window; no crashes in
      rotated-away logs is not a clean hunt.

## Companion
Hunt checklist with correlation and rotation steps:
[home-lab PHP December 2026 pack](https://github.com/szzxli/soc-home-lab/blob/main/07-kev-hunting/hunt-checklist-php-december-2026.md).

## Sources
PHP advisory GHSA-6mvj-rw88-vq2q (read directly);
PHP December 2026 release facts and CNA CVSS 4.0 scores
as reported consistently across secondary coverage
(2026-12-17). No exploitation reported in sources
opened; none of the 15 CVEs is in CISA KEV catalog
2026.12.17 (verified against the live feed).
