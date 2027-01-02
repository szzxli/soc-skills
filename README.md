# soc-skills — SOC Skill Gap Analysis from Your Own Evidence

> **Free, open-source gap analysis for SOC job seekers.** Grade your real hands-on work against a public, NIST NICE-mapped rubric, see what you're still missing for a SOC analyst role, and where to learn it. It **complements** certs and platforms like Security+/CySA+, BTL1 and TryHackMe/Hack The Box — it doesn't replace them.
>
> **▶ Live demo:** https://szzxli.github.io/soc-skills/web/?ref=gh-socskills — runs in your browser, no sign-up, no install.

## Install — one command

```bash
git clone https://github.com/szzxli/soc-skills.git && cd soc-skills && bash install.sh
```

That checks for Python 3.8+ and runs the smoke test (`python3 smoke.py`).
No network, no `pip install`, no API keys — every Python file in this
repo is standard library only. (`./install.sh` works too, after
`chmod +x install.sh`; `bash install.sh` does not need the executable bit.)

Verify anytime with:

```bash
python3 smoke.py
```

**What "runnable" means here:** the smoke test proves the code runs on
synthetic samples — detectors fire on a malicious sample line and stay
silent on a benign one, the grader harness builds an evidence pack, and
the static site check passes. It does **not** measure production
detection accuracy; each lab card states its own validation honestly.
Detectors read a log file (`python3 labs/<name>-detect.py <logfile>`,
or stdin if no file is given); the one exception is
`cve-2026-21589-detect.py`, which runs its own self-test with no input.
Synthetic sample logs live in the companion repo,
[`soc-home-lab/07-kev-hunting/samples/`](https://github.com/szzxli/soc-home-lab/tree/main/07-kev-hunting/samples).
The weekly intel fetch (`intel/fetch_weekly.py`, CISA KEV + NVD) needs
network and is not part of the install.

### Lab detectors

| Script | Detects | Run |
|---|---|---|
| `labs/agent-tool-unauth-rce-detect.py` | Unauthenticated calls to AI-agent tool-execution endpoints (Letta, LangChain-Chatchat, DB-GPT, piflow, Cognition) | `python3 labs/agent-tool-unauth-rce-detect.py <access.log>` |
| `labs/autonomous-redteam-tooling-detect.py` | Autonomous red-team agent operator stack: offensive tooling, tmux/pty session driving, C2 beacon shape, AD collection bursts, credential access | `python3 labs/autonomous-redteam-tooling-detect.py --self-test` |
| `labs/cve-2026-102764-detect.py` | BeyondTrust auth-bypass artifacts: webshell, SUID-root, vault access, boot persistence, tunnel, priv-esc, log gaps | `python3 labs/cve-2026-102764-detect.py <appliance.log>` |
| `labs/cve-2026-104935-detect.py` | Ivanti Connect Secure `welcome.cgi` auth bypass via anomalous `X-DSCGI-PATH` header, `/home/runtime/tmp` execution races, bursts | `python3 labs/cve-2026-104935-detect.py <access.log>` |
| `labs/cve-2026-110447-detect.py` | Nextcloud `richdocumentscode` `proxy.php` injection probes, dropped `shx*.php` shells, shell commands | `python3 labs/cve-2026-110447-detect.py <access.log>` |
| `labs/cve-2026-110936-detect.py` | Siemens Software Center DLL sideloading in Sysmon JSONL | `python3 labs/cve-2026-110936-detect.py <sysmon.jsonl>` |
| `labs/cve-2026-21589-detect.py` | Atlassian `::` path-traversal heuristic (self-test, no input file) | `python3 labs/cve-2026-21589-detect.py` |
| `labs/cve-2026-25243-detect.py` | Redis `RESTORE` abuse, `DEBUG` in production, `FLUSHALL`/`FLUSHDB` after `RESTORE`, oversized payloads | `python3 labs/cve-2026-25243-detect.py <redis-audit.log>` |
| `labs/cve-2026-85097-detect.py` | Bricksforge nonce harvesting, weaponized form submits, dropped PHP shells (WordPress) | `python3 labs/cve-2026-85097-detect.py <access.log>` |
| `labs/cve-2026-96652-plex2shell-detect.py` | Plex2Shell chain stages (CVE-2026-96652/96654/96655/96656) in Plex access logs | `python3 labs/cve-2026-96652-plex2shell-detect.py <access.log>` |
| `labs/intent-drift-ledger.py` | Intent-drift ledger: scores a recorded agent session against the original request, one ledger row per call, first threshold crossing (log-only trial) | `python3 labs/intent-drift-ledger.py <session.jsonl> [--output <ledger.jsonl>]` |
| `labs/m365-app-identity-persistence-detect.py` | M365 / Entra app-identity persistence: privileged role grants, credential adds, cross-app bursts | `python3 labs/m365-app-identity-persistence-detect.py <audit.jsonl>` |
| `labs/artex-agentic-detect.py` | ARTEX / AntiFox agentic attack framework markers in proxy logs: branded user agents, framework API key header, unsigned-JWT probes, recording-proxy port | `python3 labs/artex-agentic-detect.py <proxy.log>` |
| `labs/cve-2024-10441-synology-dsm-detect.py` | Synology DSM CVE-2024-10441 audit-log behaviour: unauthenticated system-plugin daemon abuse pivots (no public request signature) | `python3 labs/cve-2024-10441-synology-dsm-detect.py <dsm-audit.log>` |

Intel cards (no detector): [MCP transport credentials must never reach the model or the public — vLLM GHSA-q476-x8pg-j728 + Flowise CVE-2026-158234](labs/mcp-credential-disclosure.md) · [Permission to use a credential is not permission to see it — Google Agent Mesh CVE-2026-158228](labs/credential-broker-use-vs-see.md) · [Authentication is not cross-user isolation — Quarkus MCP CVE-2026-157950 / CVE-2026-157949](labs/mcp-cross-user-isolation.md) · [Maintenance status is a precondition check — AutoGen archived, MCP Inspector v1 EOL 2027-01-01](labs/agent-framework-maintenance-status.md) · [Personnel-decision agents need a review trail — California SB 947](labs/personnel-decision-ads-evidence.md) · [Visibility is not execution — Dagu CVE-2026-160115](labs/agent-session-authorization.md) · [Auto-approval must be decided after expansion — Crush CVE-2026-160396](labs/agent-autoapproval-after-expansion.md) · [A login page is not a fence — Adminer GHSA-ppcf-545x-q33p](labs/adminer-login-page-not-a-fence.md) · [MCP tools can be the phishing lure — Heleket package campaign](labs/mcp-tools-phishing-lure.md) · [The server runs one file, the app checks another — Cacti GHSA-qpc4-4j9q-wc9g](labs/cacti-nginx-path-info-auth-bypass.md) · [The registry ran the upload — Ansible Galaxy compromise](labs/ansible-galaxy-importer-executes-uploads.md) · [The vault was the target — Citrix Endpoint Management cloud breach CVE-2026-90436](labs/citrix-cem-credential-vault-breach.md) · [The signature was the vulnerability — Laravel Livewire signing oracle GHSA-cj62-77f8-5j8p](labs/livewire-signing-oracle.md) · [The server name was the lure — fake MCP server packages MAL-2026-22458 to 22465](labs/fake-mcp-server-packages.md) · [The control plane was the boundary — GitHub Actions workflow compromise risk 2026-12-30](labs/github-actions-control-plane.md) · [The wallet name was the lure — fake wallet MCP servers on PyPI 2026-12-30 to 2026-12-31](labs/fake-wallet-mcp-servers.md) · [The signature attested to the branch, not the review — ProjectDiscovery Nuclei templates v10.5.6 2027-01-01](labs/nuclei-templates-signed-stealer.md) · [`latest` was the vulnerability — Milvus Docker images 2026-12-22 to 2026-12-31](labs/milvus-docker-latest-stealer.md) · [The fix does not revoke what was taken — Foxit and Zapier vendor-held secrets](labs/vendor-held-secrets-foxit-zapier.md).

**Quick start**

1. Open the [live site](https://szzxli.github.io/soc-skills/web/?ref=gh-socskills) and take the self-assessment.
2. Build evidence with the CISA KEV-driven lab cards in [`labs/`](labs/).
3. Optional: paste a write-up into **Grade** and bring your own API key (it stays in your browser) if you want a model to check the text, which the self-score cannot do. The gap list links practice (including KEV detection in soc-home-lab) and upstream learning (TryHackMe, LetsDefend, CyberDefenders, BTL1, Hack The Box, CompTIA objectives, MITRE ATT&CK).
4. Copy the one-line summary to the top of your resume, or print the one-page summary (Résumé/LinkedIn one-pager).

**Rubric version:** v1.3 (2026-10-20). Changelog in [grader/README.md](grader/README.md#versions). The stored example and sample profile were graded with v1.1; D1–D7 criteria are unchanged since then.

**"Years of experience" says little about what you can do, and a cert tests knowledge, not the work you've shown. This project adds the missing piece: an evidence-based gap list.**

`soc-skills` is an open framework for turning hands-on security work into **HR-readable, evidence-backed skill profiles** — mapped to the [NIST NICE Cybersecurity Workforce Framework](https://niccs.cisa.gov/workforce-development/nice-framework), graded against public rubrics, and honest about scope. The web tool is free and runs entirely in your browser.

## The problem

- A career-changer with zero experience can't get interviews — nothing on the resume is verifiable.
- A cert-holder (even OSCP) can't map the cert to real-world ability.
- "3 years of SOC experience" tells a hiring manager nothing about what you can actually do.

Result: employers fall back on lazy year-count filters, and skilled people get stuck behind the timeline.

## What this repo contains

| File | What it is |
|---|---|
| [TAXONOMY.md](TAXONOMY.md) | 8 skill domains × 3 levels (L1 guided / L2 independent hands-on / L3 production), D1–D6 anchored to NICE work roles Cyber Defense Analyst (PR-CDA-001) and Incident Responder (PR-CIR-001) (D7 cross-role, D8 AI agent security has no NICE mapping yet), each level with observable evidence criteria |
| [MAPPING.md](MAPPING.md) | 5 real home-lab projects graded against the taxonomy, with cert alignment (GSEC / Security+ / OSCP — honest version) and an anti-inflation checklist |
| [PROFILE.md](PROFILE.md) | The author's first one-page, HR-readable skill profile — linkable from a resume |
| [grader/](grader/) | AI grader (rubric v1.3): executable rubric prompt + evidence-bundle harness + validation report (14/15 domains matched the **author's own** ratings of the author's own 5 projects — not independent raters; see Limitations) |
| [intel/](intel/) | Weekly threat-intel pipeline (CISA KEV + NVD) feeding future lab cards |
| [labs/](labs/) | CVE / KEV-driven lab cards, each with a `*-detect.py` detector (synthetic sample logs live in the companion repo, `soc-home-lab/07-kev-hunting/samples/`) |
| [docs/cases/](docs/cases/) | Case notes: verified-fact writeups and triage checklists when there is no freely reproducible lab |
| [web/](web/) | The static site: key-free self-score and gap list, optional AI grading (BYOK), learning links, progress history with JSON export/import, résumé one-pager, verification packages — live at https://szzxli.github.io/soc-skills/web/?ref=gh-socskills |

Companion repo with the actual labs: [szzxli/soc-home-lab](https://github.com/szzxli/soc-home-lab)

Companion ATT&CK layer: [soc-home-lab cited-technique layer](https://szzxli.github.io/soc-home-lab/web/attack-layer.html?ref=attck-nav) — lab coverage only, not a certification or complete ATT&CK coverage.

## Verification packages: what they prove

A verification package is the profile JSON plus a SHA-256 hash of it. A matching hash on the [Verify page](https://szzxli.github.io/soc-skills/web/verify.html?ref=gh-socskills) proves **the file is unchanged since the hash was made** — nothing more. It is not a digital signature: it does not prove the content is truthful, who made it, or when (the "issued" time is self-asserted), and anyone who edits a package can recompute its hash.

**Optional free public timestamp:** post the package hash in a **public GitHub gist** (the Verify page has a "Copy gist text" button). GitHub records when the gist was created and last edited, so the Verify page can show the hash was public *no later than* that date. No server, no paid service. Commit dates can be backdated by the committer, so only gists are checked; [OpenTimestamps](https://opentimestamps.org/) is an alternative for advanced users (not checked by the site).

## Limitations

- **Small, self-made validation set:** the rubric was checked on the author's own 5 home-lab projects, against the author's own ratings, with the author's own rubric.
- **No human-rater comparison yet** and no inter-rater reliability data.
- **AI grades vary between runs**, especially with free/small models; run-to-run variance has not been measured (the evaluator-independence results in `grader/` are illustrative, not measured).
- **Evidence is taken at face value**: the grader reads what you paste; it does not run your code.
- **Not a certification.** Advisory gap analysis only.

## Validation

The current validation set is author-assessed (David Lee's own projects, graded with this repo's rubric). External blind reviews so far: 0.

If you work in a SOC or hire for one: blind-rate a public sample evidence bundle with the rubric before looking at the AI grade, and submit your levels with the [blind rating issue form](https://github.com/szzxli/soc-skills/issues/new?template=blind-rating.yml). Protocol: [grader/HUMAN-RATING.md](grader/HUMAN-RATING.md). Ratings are public and will be published as inter-rater data.

## Grading philosophy

1. **Evidence first** — every level needs observable proof. No evidence, no points.
2. **Scope suffixes** — L2 is always labeled `(lab)` / `(synthetic)` / `(reconstructed)`. Never oversell.
3. **L3 stays empty** — no self-assessed production experience, period.
4. **Downgrade on doubt** — ambiguous evidence grades low, not high.
5. **Honest cert mapping** — "aligned with GSEC domains" ≠ "at GSEC level". OSCP is not claimed on a defensive track.

## Roadmap

- **Phase 1** ✅ — Taxonomy + first profile (this repo's core)
- **Phase 2** ✅ — AI grader, checked against the author's own projects
- Lab cards and a printable résumé one-pager are in this repo; anything past that is unscheduled.

## Contributing

This is early. The most useful contributions right now:
- Stress-test the rubric against your own projects — where is it vague?
- Suggest lab cards from recent CVEs (see `intel/`)
- If you hire SOC analysts: what would make you trust a skill profile?

## License

MIT — take it, adapt it, make it yours.

## Privacy

Privacy: we count anonymous page views with [GoatCounter](https://www.goatcounter.com) — no cookies, no personal data, no consent banner needed. Your content never goes to the counter: anything you type, paste or upload stays in your browser (except requests you start yourself, such as an AI-grading or lookup call to a provider you choose). Exactly what is sent is documented at the top of the site's `analytics.js`. The key-free score does not send what you type.

## Background

[PROJECT.md](PROJECT.md) keeps earlier notes on why the project exists. Read it as background; the sections above are the project.
