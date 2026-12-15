# A Host Header Is Not a Credential — CircleCI MCP CVE-2026-95858

**Status: INTEL CARD · GHSA details secondary reporting, UNVERIFIED against the primary advisory in this card**
**Severity:** High where the MCP server is reachable by untrusted callers · CVE-2026-95858 reported · **Not in CISA KEV** as recorded here

> Anti-inflation: reading this card = L1 at most. Evidence toward
> L2 is a configuration audit of every MCP server you run: bind
> address, token mode, and a negative test showing an
> unauthenticated caller is rejected.

## Reported, UNVERIFIED (secondary reporting)
- GHSA reporting via secondary coverage: CircleCI MCP versions
  0.16.1–0.19.1 in shared-token mode bind `0.0.0.0`. All details
  in this section are **UNVERIFIED** in this card.
- A Host-header check was reportedly treated as authentication, so
  a request carrying `Host: localhost` could invoke
  `run_pipeline`.
- Fixed version reported: 0.19.2.
- FrontMCP and NewClaw are cited in secondary coverage only as
  pattern evidence for the same failure shape. That pattern claim
  is **UNVERIFIED** in this card; no finding about those products
  is recorded here.

## 1. Why Host and Origin checks cannot authenticate
Host and Origin headers are browser-context signals. They help a
server decide whether a browser request was intended for it, which
is a defense against browser-mediated attacks such as DNS
rebinding. They do not identify a caller: any non-browser client
can set either header to any value. A server that accepts
`Host: localhost` as proof of a trusted local caller has an
authentication control that every network client can satisfy by
typing the expected string. The failure compounds when the server
binds all interfaces in a shared-token mode: the network boundary
and the identity boundary are both absent.

## 2. MCP server hardening checklist
- [ ] Bind MCP servers to loopback by default; any wider bind
      requires a written reason and a network control in front of
      it.
- [ ] Require a per-caller credential for every tool invocation;
      shared tokens shared by all callers are a fallback, not a
      design.
- [ ] Treat Host and Origin validation as a browser defense layer
      only. Never let it substitute for credential verification.
- [ ] Grep configurations for token-disabling settings and their
      equivalents, including `REQUIRE_REQUEST_TOKEN=false`, in
      MCP server configs, compose files, and CI definitions.
- [ ] Negative-test every MCP deployment: an unauthenticated
      request with a forged `Host: localhost` header must be
      rejected, and the rejection must be logged.
- [ ] Upgrade CircleCI MCP to 0.19.2 or later where the reported
      affected range applies, after verifying the fix against the
      primary advisory.
- [ ] Scope pipeline-triggering tools narrowly: a tool that can
      start CI pipelines should require the strongest caller
      identity the deployment supports.
- [ ] Log tool invocations with caller identity, tool name, and
      arguments hash; unauthenticated-call attempts should alert,
      not merely record.

## Sources
GHSA reporting on CVE-2026-95858 via secondary coverage,
**UNVERIFIED** against the primary advisory in this card.
FrontMCP and NewClaw pattern references: secondary coverage,
**UNVERIFIED**.
