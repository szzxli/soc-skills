# ARTEX Agentic Attack Framework Traffic

**Status: DETECTOR VALIDATED on synthetic log (TP=9 hits FP=0, 2026-11-23) · no live-instance lab — detection runs on proxy logs only**
**Severity:** High · **No CVE assigned** — ARTEX is a framework, not a vulnerability, so there is **no CISA KEV entry** and none is expected

> Anti-inflation: reading this card = L1 at most. Running the detection
> validation = evidence toward L2. Deploying the framework, or scanning for
> exposed consoles, is not SOC work — it is deliberately out of scope here.

## Verified facts (checked 2026-11-23)

- **What it is:** ARTEX is a Go planner-and-worker agentic attack framework
  with a web console. AntiFox is the same code renamed.
- **Seen in:** intrusions since August 2026 by Storm-0940, Storm-3358,
  VAPOR PANDA and financially motivated operators, against Microsoft 365
  and Entra ID, Okta, AWS, Azure, web applications and Active Directory.
- **What this card covers:** a small slice of the published markers for
  ARTEX and AntiFox only — branded user agents, the framework API key
  header, unsigned-JWT probes, and the AntiFox recording-proxy port. The
  upstream 572-indicator feed was **not** imported: no address, domain,
  hash or URL from that feed appears here, and no other framework in that
  collection (Cairn, PentAGI, HexStrike, and the rest) is covered.
- Sources: ThreatDefence/agentic-attack-detections. Re-verify before production use.
- Cross-reference: the soc-home-lab IIS checklist carries an ARTEX section for NemesIIS post-exploitation (reported `echo artex-7421` marker; 21 minutes to locate machineKey, query the database, and probe the Azure Arc endpoint — Microsoft TI reporting via secondary coverage, **UNVERIFIED** in this card).

## 1. Mechanics

An agentic framework hands an intrusion to AI agents that plan, run real
attack tools and keep going until they reach a goal. The framework's agents
still have to talk to your applications, and that traffic carries markers:
the framework's own user agents, its API key header, and the probes it
sends before it starts working. A careful operator can change the branded
strings, so these markers are a starting point, not a guarantee — hunt for
the behaviour (an agent driving attack tools) as well as the strings.

## 2. Hunt markers (use these, in order)

1. Branded user agent (`ARTEX_UA`): `artex-<role>/1.0` (e.g.
   `artex-pentest/1.0`), `antifox-<role>/1.0`, `norma/0.4`,
   `spa-api-recon`.
2. Framework API key header (`ARTEX_KEY_HEADER`): a request carrying
   `X-ARTX-KEY`.
3. Unsigned-JWT probe (`UNSIGNED_JWT_PROBE`): a URI carrying an unsigned
   JWT marker — base64 `{"alg":"none"}` or an `alg` / `none` pair.
4. AntiFox recording-proxy port (`CONSOLE_PORT`): destination port 8788.
   Weak on its own — never an incident by itself.

## 3. Triage decision tree

- Branded user agent plus any other marker within 60 minutes → incident:
  isolate the targeted asset, preserve proxy logs, check sign-ins to
  M365 / Okta / AWS / Azure from that source first.
- Any single marker alone → suspicious. A lone branded user agent can be
  a researcher running the tool; a lone unsigned-JWT probe can be a
  scanner trying its luck.
- An exposed console address, on its own, is not proof of an attack —
  researchers and security teams run these tools. Do not block from a
  console list without your own evidence.
- No markers → close with the log-coverage evidence: which markers your
  proxy logs can actually see (user agent, headers, full URI, port).

## 4. Lab exercises (do them yourself)

1. Run `artex-agentic-detect.py` against the synthetic proxy log in the
   companion repo (`07-kev-hunting/samples/artex-proxy.log`); confirm it
   flags the full chain and not the benign traffic.
2. Pick one marker and write down how an operator would remove it
   (rename the user agent, drop the header, sign the token) — then write
   down what behaviour would still be visible after that change.
