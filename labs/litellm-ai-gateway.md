# The Proxy Reads the Body Twice — LiteLLM AI Gateway, December 2026

**Status: LAB CARD · all five BerriAI advisories read directly (2026-12-19); fixed-release dates from PyPI**
**Severity:** Critical chain (any virtual key → provider keys, master key, container code execution) · **No CVE assigned to the five-advisory chain; a separate SSRF now carries CVE-2026-156181** · **Not in CISA KEV** (catalog 2026.12.18; no exploitation reported in the advisories)

> Anti-inflation: reading this card = L1 at most. Evidence toward
> L2 is a gateway inventory (version, database or not, spend/error
> logging, `max_budget`, OAuth MCP servers, `custom_code`
> guardrails), the log hunts in §3 run against retained proxy
> logs, and a rotation record for every key the proxy held.

## Verified facts (BerriAI advisories, published 2026-12-18)

- **GHSA-6g5v-v6mm-qqfv** — the proxy reads each request body
  twice: once at authentication (key restrictions and body
  checks) and again in the route handler. The two reads
  disagreed on `Content-Type` casing. A form content type in
  mixed case made authentication read an **empty** body while
  the handler read the same body as JSON, so body checks ran
  against nothing. Any valid virtual key — even one limited to
  a single model — could then make the proxy send a provider
  request to an attacker-chosen address **with the provider
  API key attached** (the caller receives the key), reach
  internal hosts, and read proxy environment variables:
  master key, database URL, cloud credentials. Master key =
  full proxy admin. Setting
  `general_settings.parse_request_body_like_route: false`
  reintroduces the flaw. Workaround: reject non-lowercase
  `Content-Type` media types at the reverse proxy.
- **GHSA-w3rf-r5cc-8jcg** — spend-log type-check injection:
  request fields were written to spend logs without type
  checks; a crafted value changed the database query and let
  any key holder create a `proxy_admin` user and key. From
  there, a `custom_code` guardrail escaped its sandbox and
  ran commands as the proxy process. Needs a database and
  default spend/error logging. Workarounds:
  `disable_spend_logs` + `disable_error_logs`, and avoid
  `custom_code` guardrails.
- **GHSA-pr9m-xfj5-j534** — the **unauthenticated** form of
  the spend-log injection (reachable on a failed-auth
  request, no credentials). Closed separately and earlier:
  patched in **1.108.21 / 1.111.1** (November 2026). A proxy
  below those builds had an unauthenticated path to
  `proxy_admin`.
- **GHSA-9wxp-g93x-vmcv** — unauthenticated forged spend: on
  a failed request the proxy billed a guardrail cost read
  from the request body. One unauthenticated request could
  add arbitrary spend; with `litellm_settings.max_budget`
  set, forged spend locks out **every** key (including the
  master key) with `budget_exceeded` until reset or manual
  correction. Proxies without a database are not affected.
- **GHSA-p8hg-wgxh-3m7x** — MCP OAuth discovery SSRF: for an
  MCP server with `auth_type: oauth2` and no explicit OAuth
  endpoints, the proxy took token/registration endpoints
  from the server's discovery document unchecked. The
  proxy's OAuth routes (no LiteLLM key required) would call
  internal or cloud-metadata addresses and return responses.
  Needs an attacker-operated or compromised OAuth MCP server
  using discovery.
- **CVE-2026-156181 (GHSA-mr5r-2ffj-28wp, CNA record read
  directly 2026-12-20)** — a separate SSRF: any API-key
  holder can reach internal addresses through the Gemini
  managed-agents `/v1beta/agents` routes. CVSS v3.1 8.8 /
  v4.0 8.7. Affected: 1.87.0–<1.108.25, 1.109.0–<1.112.2,
  1.113.0.dev1–<1.113.0rc2 — so the December fixed builds
  below also clear it, but a proxy that took only the
  November builds (1.108.21 / 1.111.1) is still exposed.
  This CVE is distinct from the 9.9-rated chain above,
  which still has no CVE.
- **Fixed:** **1.108.33 / 1.112.9 / 1.113.7 / 1.114.1**
  (published on PyPI 2026-12-18; 1.114.0 is affected).
  Private-registry images `v1.108.23-lts-enterprise.1` /
  `v1.112.1-enterprise.1` or later already carried the fix
  during the two-week embargo. No CVE IDs were assigned; the
  advisories report no exploitation.

## 1. Why an AI gateway concentrates this risk

A LiteLLM proxy holds every provider key, a master key that
administers the proxy, virtual keys for every caller, and
often cloud credentials in its environment. The five flaws
share one shape: the gateway trusted a second representation
of the same input (the handler's body vs the auth step's
body, the spend-log value vs its column type, the discovery
document vs the admin's intent). Parser and representation
differentials at a credential-holding chokepoint convert the
weakest credential in the system — a single-model virtual
key, or no credential at all — into the strongest.

## 2. Exposure inventory

- [ ] Every LiteLLM proxy: version, image source (PyPI,
      public image, private registry), database or not,
      spend/error logging on or off, `max_budget` set or
      not, `custom_code` guardrails present, OAuth MCP
      servers registered and whether their endpoints are
      explicit or discovered.
- [ ] Any proxy below 1.108.21 / 1.111.1 (pre-November
      builds) had the unauthenticated `proxy_admin` path —
      treat its window as unauthenticated, not
      key-holder-only.
- [ ] Check `parse_request_body_like_route`: if set to
      `false` anywhere, the Content-Type bypass is back
      even on a patched build.
- [ ] List every secret the proxy could disclose: provider
      API keys per model, master key, salt key, database
      URL, cloud credentials in the environment. This list
      is the rotation list if §3 hits.

## 3. Hunt the window

- [ ] Proxy and reverse-proxy logs: requests with
      mixed-case form `Content-Type` media types (anything
      not exactly lowercase), especially from virtual keys
      with narrow model scope.
- [ ] Provider-side evidence: provider requests arriving
      at addresses you did not configure, or provider keys
      used from outside your egress ranges — the bypass
      hands the key to the caller, so hunt at the provider
      too.
- [ ] Proxy database: `proxy_admin` users or keys no admin
      created, `custom_code` guardrails you did not write,
      spend rows with impossible amounts or from
      unauthenticated (401) requests, and `budget_exceeded`
      lockouts with no matching real usage.
- [ ] MCP registrations: OAuth MCP servers you do not
      operate, discovery documents naming internal or
      metadata addresses, and proxy egress to link-local or
      RFC1918 destinations from OAuth routes.
- [ ] Container: processes or outbound connections from
      the proxy container that are not provider API calls.

## 4. Fix and rotate

- [ ] Update to 1.108.33 / 1.112.9 / 1.113.7 / 1.114.1 (or
      later; 1.114.2 is current on PyPI as of 2026-12-19).
      Verify the running version, not the image tag.
- [ ] Set OAuth endpoints explicitly on every MCP server;
      remove OAuth MCP servers you do not operate or trust.
- [ ] Keep the reverse-proxy guard as defense in depth:
      reject non-lowercase `Content-Type` media types.
- [ ] If §3 hits, or the window cannot be cleared with
      logs: rotate the master key, every provider key, the
      salt key, and database credentials from a clean
      system, and revoke virtual keys you cannot attribute.
      Patching alone does not recall a disclosed provider
      key.

## Correlation

- Mixed-case Content-Type in logs + provider key used from
  foreign egress → incident; rotate per §4
- Unknown `proxy_admin` or `custom_code` guardrail →
  incident; treat the container as compromised
- Forged-spend lockout only, no admin artifacts → correct
  the ledger, patch, and record as attempted abuse
- Patched + §3 clean with logs retained → document and
  close; logs missing → window uncleared, rotate anyway

## Unknown

- Numeric CVSS scores: the advisory pages read for this
  card publish impact descriptions without scores in the
  extracted text; secondary reporting assigns scores up to
  9.8. Treat scores as UNVERIFIED here; the impact
  descriptions above are the vendor's own.
- Whether the flaws were exploited during the two-week
  embargo. The advisories report no exploitation; private-
  registry customers were fixed first, which is exactly the
  window where public-version proxies were exposed.

## Sources

BerriAI advisories GHSA-6g5v-v6mm-qqfv, GHSA-w3rf-r5cc-8jcg,
GHSA-pr9m-xfj5-j534, GHSA-9wxp-g93x-vmcv, GHSA-p8hg-wgxh-3m7x
(all read directly 2026-12-19); PyPI release metadata for
litellm 1.108.33 / 1.112.9 / 1.113.7 / 1.114.1 (2026-12-18).
