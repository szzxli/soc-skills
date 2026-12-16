# Self-Hosted Next.js Is Your Server to Defend — December 2026 Security Release

**Status: INTEL CARD · vendor release post read directly; affected ranges UNVERIFIED on primary extraction**
**Severity:** High (5) + Medium (3) per the vendor post · **Not in CISA KEV** (no CVE assigned to any of the eight advisories; search by GHSA ID)

> Anti-inflation: reading this card = L1 at most. Evidence toward
> L2 is a version inventory of your Next.js deployments (including
> the version inside running containers, not just the lockfile)
> plus the applicability checks in §2.

## Verified facts (Next.js December 2026 Security Release, 2026-12-15)
- Fixed versions: **16.5.2** (Active LTS) and **15.5.31**
  (Maintenance LTS). There is no patched 16.4 release; 16.x
  users move to 16.5.2.
- Eight advisories, no CVE IDs assigned to any of them.
- The release post claims no in-the-wild exploitation.
- Policy change, in the post's words: "Starting with this
  release, we no longer classify Proxy (middleware) bypasses
  as vulnerabilities. We will treat them as bugs and fix them
  through our regular release process." Rationale: "Proxy is
  not an authorization boundary." Two teaser-announced issues
  were reclassified as bugs and excluded from this release.

## The eight advisories (post severity; ranges doubly corroborated, UNVERIFIED on primary extraction)
- **GHSA-4f2j-f7g9-g3gf (High)** — Server Action redirect chain
  (app-local route, then attacker origin) discloses platform
  credentials. Affected: 16.0.0–16.5.1; 13.0.0–15.5.29.
  Impact depends on which sensitive custom headers the server
  holds.
- **GHSA-rq6j-fh97-5944 (High)** — Unsafe `distDir` overlapping
  a statically served root exposes build artifacts including
  Server Action encryption keys. Default `.next` unaffected.
  Affected: 16.0.0–16.5.1; 15.0.0–15.5.29.
- **GHSA-88fg-wmqf-r2vf (High)** — Unauthenticated HEAD request
  to a streaming Route Handler with no bodyless HEAD handler
  causes unbounded memory allocation. Affected:
  16.0.0–16.5.1; 15.5.0–15.5.29.
- **GHSA-8887-pcm3-cj28 (High)** — Crafted TIFF crashes Image
  Optimization; same-origin user content (avatars, uploads)
  suffices, no remote allowlist needed. Affected:
  16.0.0–16.5.1; 15.5.0–15.5.29.
- **GHSA-7v27-pfr2-q832 (High)** — Extreme-aspect-ratio PNG
  exhausts memory in Image Optimization via large intermediate
  resize allocations. Affected: 16.0.0–16.5.1; 15.5.0–15.5.29.
- **GHSA-v7pf-f7p7-pj9g (Medium)** — Cross-origin Link prefetch
  leads to XSS in the App Router; the victim need only view
  the page (15.x also needs `experimental.clientSegmentCache`).
  Affected: 16.0.0–16.5.1; 15.2.1–15.5.29. Note: the post
  first listed this as High; the GHSA record rates it
  Moderate (CVSS 4.0 6.0) and the live post now reads Medium.
- **GHSA-v3w4-h9c5-whmh (Medium)** — Duplicate query parameters
  bypass middleware (proxy) authorization that matches on
  query values. Affected: 16.0.0–16.5.1; 15.5.0–15.5.29.
- **GHSA-ccxq-p9j9-rxm5 (Medium)** — Turbopack font fetching
  trusts compromised certificate authorities; build/dev-time
  interception needs a certificate and network position.
  Affected: 16.0.0–16.5.1; 15.0.0–15.5.29.

## 1. Why self-hosted Next.js carries this risk
Four of the eight advisories name self-hosted deployments, and
three of those end the same way: the server process runs out
of memory and dies. Platform hosting absorbs some of this
class (managed image pipelines, platform request handling);
a self-hosted container absorbs none of it. The version that
matters is the one inside the running image — a patched
lockfile in a repo whose containers were never rebuilt is
still vulnerable.

## 2. Applicability checks (run before upgrading, keep after)
- [ ] Version floor: every deployment on **16.5.2** or
      **15.5.31**; check running containers and preview
      environments, not only `package.json`.
- [ ] Server Actions that redirect: trace redirect chains
      that can reach an attacker-influenced origin; list
      sensitive custom headers the platform injects
      (GHSA-4f2j-f7g9-g3gf).
- [ ] `distDir` never overlaps `public/` or any statically
      served root; if it ever did, treat Server Action
      encryption keys as exposed and rotate (GHSA-rq6j-fh97-5944).
- [ ] Streaming Route Handlers (SSE and similar) export a
      bodyless `HEAD` handler or sit behind a proxy that
      answers HEAD without invoking the stream
      (GHSA-88fg-wmqf-r2vf).
- [ ] Image Optimization inputs: inventory every route that
      serves attacker-controlled image bytes (uploads,
      avatars, remote patterns) — same-origin content is
      enough for the TIFF flaw (GHSA-8887-pcm3-cj28,
      GHSA-7v27-pfr2-q832).
- [ ] Authorization lives in route handlers and data
      layers, not only in middleware/proxy. The vendor now
      treats proxy bypasses as bugs, not vulnerabilities —
      a middleware-only authorization design has no
      security-release safety net (GHSA-v3w4-h9c5-whmh).

## 3. Hunt the window
- [ ] `/_next/image` request spikes with TIFF or
      extreme-aspect-ratio PNG sources, correlated with
      process restarts or OOM kills.
- [ ] HEAD requests to streaming endpoints followed by
      memory growth; repeated HEAD floods from single
      sources.
- [ ] Redirect chains leaving your origin from Server
      Action flows; unexpected `Location` targets in logs.
- [ ] Requests for build-artifact paths under public roots
      (distDir exposure probes).
- [ ] Duplicate-query-parameter requests (`?a=1&a=2` shapes)
      against middleware-protected routes.

## Sources
Next.js, "December 2026 Security Release" (2026-12-15, read
directly). Affected ranges: GHSA advisories as tabulated by
two independent secondary reads — **UNVERIFIED** on primary
extraction. No exploitation is claimed in the vendor post.
