# MCP Transport Credentials Must Never Reach the Model or the Public — vLLM GHSA-q476-x8pg-j728 + Flowise CVE-2026-158234

**Status: INTEL CARD · primary advisories read 2026-12-25**
**Severity:** High where MCP credentials are supplied server-side ·
**Not in CISA KEV** (Flowise CVE checked against catalog 2026.12.23;
the vLLM advisory carries no CVE id as read 2026-12-25)

> Anti-inflation: reading this card = L1 at most. Evidence toward
> L2 is an inventory of every place MCP transport credentials are
> stored or rendered, plus a negative test showing they appear in
> neither model-visible prompts nor unauthenticated responses.

## Two disclosures, one failure shape (2026-12-25)

- **vLLM GHSA-q476-x8pg-j728** — package `vllm` on PyPI,
  affected `>= 0.11.1, < 0.27.0`, first patched **0.27.0**.
  CVSS v3.1 **7.1**, CWE-522 / CWE-200. On the non-Harmony
  Responses path (`POST /v1/responses`) the entire MCP tool
  object, including `headers` / `authorization` transport
  credentials, was passed to the chat template, so the model
  could disclose them in generated text or tool-call arguments.
  The Harmony path filters separately and is unaffected.
  Verdict: below 0.27.0 = **upgrade**; until upgraded, do not
  supply MCP credentials through the non-Harmony path, and
  rotate credentials already sent that way.
- **Flowise CVE-2026-158234** — Flowise **3.1.0–3.1.4**,
  CVSS v4.0 **8.7**, CWE-212, no fixed version in the CVE
  record (tagged unsupported-when-assigned). Unauthenticated
  public-chatflow reads return MCP bearer tokens, CustomMCP
  configurations and unstripped auth headers. Verdict:
  **decommission or migrate**; rotate every MCP token and
  auth header stored in a public flow. Hunt pack:
  soc-home-lab `07-kev-hunting/hunt-checklist-flowise-158234.md`.

## 1. Why transport credentials are a separate boundary

MCP `headers` / `authorization` values authenticate outbound
requests to a tool server. They are not tool descriptions, not
prompt content, and not public configuration. Any code path
that serializes a whole tool object — into a chat template, a
public API response, a log line, or a client bundle — crosses
that boundary. The two cases above differ in audience (the
model vs. any unauthenticated caller) but share the root
cause: an allowlist was missing, so secret fields rode along
with descriptive fields.

## 2. Checklist

- [ ] Inventory vLLM deployments and versions; upgrade to
      **0.27.0+** or stop supplying MCP credentials via the
      non-Harmony Responses path until upgraded.
- [ ] Inventory Flowise instances; 3.1.0–3.1.4 public flows
      come offline, stored MCP credentials rotate, and the
      instance is decommissioned or migrated.
- [ ] Grep agent configuration for MCP `headers` /
      `authorization` values and record which systems render,
      log, or return the containing object.
- [ ] Negative-test both surfaces: a model-visible prompt and
      an unauthenticated public response must contain no
      transport credential, and the test result is logged.
- [ ] Scope MCP tokens per backend with the narrowest rights
      available, so a disclosed token reaches one tool server,
      not every tool the agent can call.
- [ ] Alert on MCP token use from unexpected networks — a
      leaked transport credential is spent at the backend.

## Sources

- vLLM advisory: https://github.com/vllm-project/vllm/security/advisories/GHSA-q476-x8pg-j728
- Flowise CVE record: https://www.cve.org/CVERecord?id=CVE-2026-158234
