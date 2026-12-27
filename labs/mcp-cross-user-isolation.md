# Authentication Is Not Cross-User Isolation — Quarkus MCP CVE-2026-157950 / CVE-2026-157949

**Status: INTEL CARD · primary CNA pages read 2026-12-26**
**Severity:** High where mutually untrusted clients share one
instance · **Not in CISA KEV** (catalog 2026.12.23) ·
**No fix published** as read 2026-12-26

> Anti-inflation: reading this card = L1 at most. Evidence
> toward L2 is a recorded cross-user test: guessed-ID
> stream access and forged responses are rejected, or the
> deployment record showing single-tenant / stdio-only.

## The cases (2026-12-21/22, Red Hat CNA)

- **CVE-2026-157950** — `quarkus-mcp-server-http`, CVSS
  v3.1 **8.8**, CWE-340. Transient notification IDs are
  `"transient/"` plus a counter from zero, with no
  ownership validation: an authenticated client can
  intercept, modify or terminate another user's
  notification stream.
- **CVE-2026-157949** — `quarkus-mcp-server-core`, CVSS
  v3.1 **6.5**, CWE-346. Pending server-initiated
  requests (elicitation / sampling / roots) sit in one
  shared map under incrementing IDs and response origin
  is never verified: a client forges another client's
  response into tool execution or sampling output.
- Both: listed affected as components of Red Hat build of
  Apicurio Registry 3; **no erratum, no upstream fix, no
  affected version ranges published** as read 2026-12-26.
  A third reported issue (websocket DNS-rebinding check)
  had no CVE record as re-checked 2026-12-26 —
  **UNVERIFIED**, watch only.

## 1. The pattern

Guessable (sequential / predictable / incrementing)
session, stream or request IDs **plus** no ownership or
origin verification = cross-user hijack. Authentication
only shrinks the attacker set to "any valid user"; it
does not isolate users from each other. Cross-user
isolation is an independent check in pre-adoption audit,
with its own test case: user B, fully authenticated,
must not read, delete, or answer user A's streams and
requests by guessing IDs.

## 2. Checklist (verdict: reject / mitigate, no patch)

- [ ] Inventory `quarkus-mcp-server` http/core deployments;
      presence on HTTP transport = **High** until a fix
      ships. Stdio-only = Low, after confirming no HTTP/WS
      transport is also enabled.
- [ ] Do not serve mutually untrusted or multi-tenant
      clients from one instance.
- [ ] Restrict network reachability, require auth on
      `/mcp/*`, add gateway stream-ownership checks where
      possible, prefer stdio-only.
- [ ] Hunt sequential `transient/` ID access across
      distinct authenticated principals and DELETEs on
      other users' streams.
- [ ] Track Red Hat errata and upstream releases; after a
      fix, the cross-user test must reject guessed-ID
      stream access and forged responses before the
      verdict changes.

## Sources

- Red Hat CVE page: https://access.redhat.com/security/cve/cve-2026-157950
- Red Hat CVE page: https://access.redhat.com/security/cve/cve-2026-157949
