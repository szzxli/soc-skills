# Permission to Use a Credential Is Not Permission to See It — Google Agent Mesh CVE-2026-158228

**Status: INTEL CARD · primary advisories read 2026-12-26**
**Severity:** High where a credential broker is reachable by
non-gateway callers · **Not in CISA KEV** (catalog 2026.12.23)

> Anti-inflation: reading this card = L1 at most. Evidence
> toward L2 is a broker inventory plus a recorded negative
> test: an authorized non-gateway direct call returns 403
> and no response contains a raw credential.

## The case (2026-12-23)

- **CVE-2026-158228** — Google Agent Mesh v0.1.0-rc.9
  through v0.2.0 (`< 0.3.0`), CVSS **7.1**, CWE-306 /
  CWE-522. The `agentmesh-node` sidecar mounted HTTP
  `/ext_authz`, gRPC Envoy `Authorization.Check` / `ext_proc`
  and `/oauth/token` without authenticating the caller as
  the trusted gateway. Any reachable local process or
  in-cluster peer holding a Biscuit authorized for an
  egress destination received the brokered upstream
  credential — static secret or minted token — back in the
  response. That breaks the documented invariant "the
  agent never holds it".
- **Fixed in v0.3.0**: upstream credentials / border JWTs
  are returned only over the Unix domain socket
  (`--socket-path`) or to an mTLS-verified client
  certificate (`--tls-ca`); HTTP 403 on all other
  transports. Upgrade **all** components (control plane,
  routers, nodes, SDKs) — one component left on v0.2.0
  keeps the flaw — and rotate upstream credentials that
  were reachable, treating them as exposed.
- Four companion CVEs share the range and fix floor
  (border-JWT destination confusion, policy-read failure
  skipping checks, MCP tool header bypass, MCP message
  parsing differential); the upgrade verdict is the same.

## 1. Two independent checks for any credential broker

1. **Caller authentication**: the broker verifies the
   caller is the component trusted to hold the secret
   (Unix socket peer, verified mTLS client), not merely
   that the caller is authorized for the destination.
2. **No raw credential egress**: the raw credential never
   leaves the broker in a response header, token response,
   log line, or error message. Authorization to *use* a
   credential through the broker is not authorization to
   *see* it.

Either check alone fails: destination authorization
without caller authentication is this CVE; caller
authentication with raw-credential responses still leaks
to every legitimate-but-curious caller.

## 2. Checklist

- [ ] Inventory credential brokers / egress proxies; record
      version, transports, and who can reach each endpoint.
- [ ] Agent Mesh below 0.3.0 = **upgrade all components**,
      then verify a non-gateway direct call returns 403.
- [ ] Negative-test every broker: authorized non-gateway
      call must be rejected, and no response may contain a
      credential.
- [ ] Rotate upstream credentials reachable through an
      affected broker; review upstream logs for use from
      unexpected sources.
- [ ] Hunt `/ext_authz` or `/oauth/token` calls not
      originating from the gateway.

## Sources

- Advisory: https://github.com/google/agentmesh/security/advisories/GHSA-2g97-3v45-p9f4
- CVE record: https://www.cve.org/CVERecord?id=CVE-2026-158228
- NVD: https://nvd.nist.gov/vuln/detail/CVE-2026-158228
