# The Registry Ran the Upload — Ansible Galaxy Compromise (2026-12)

**Status: INTEL CARD · Incident confirmed 2026-12-28**
**Severity:** registry compromise; **no CVE** at the
2026-12-29 check; not in CISA KEV

> Anti-inflation: reading this card = L1 at most. Evidence
> toward L2 is a download inventory for 2026-12-07 to
> 2026-12-26 compared against source outside the registry,
> plus OAuth revocation records.

## The case (2026-12-07 to 2026-12-29)

- Ansible Galaxy, the public collection/role registry, was
  compromised on **2026-12-07**: 14 collection versions from
  one namespace were uploaded in about eleven minutes.
  Galaxy's importer ran `ansible-doc` over uploaded
  collections, which imports — and therefore executes —
  their Python code inside the import worker. The code
  collected the worker's environment, cloud and cluster
  credentials, and queried Galaxy's database for users'
  GitHub OAuth tokens. Red Hat turned the documentation
  step off on 2026-12-27.
- Galaxy went offline **2026-12-26**; the Ansible
  Community team confirmed a security incident on
  **2026-12-28**, rotated credentials, and invalidated all
  Galaxy sessions. The site was still offline on
  2026-12-29. Red Hat has not published a root cause, a
  CVE, or an affected-versions list.
- Researcher analysis (Lava Security, StepSecurity) says
  public import logs contained Galaxy API tokens
  (including administrators'), users' GitHub OAuth tokens,
  database/Redis passwords, an AWS key pair, and the
  GitHub OAuth app client secret. Whether any token was
  used, and whether any collection was modified, is
  **UNVERIFIED**: StepSecurity checked 1,026 collection
  versions published 2026-12-07 to 2026-12-26 from public
  mirrors and found no malicious change, and calls that
  not an all-clear.

## 1. The pattern

Any pipeline that "just parses" untrusted uploads with a
tool that imports code is executing the upload. Documentation
generation, linting, and metadata extraction over
contributor code need the same isolation as running it:
no production credentials in the worker, no database
reach, ephemeral environment. A registry is a credential
vault and a supply-chain root at the same time; its
import path is the attack surface.

## 2. Checklist

- [ ] Revoke the "Ansible Galaxy" GitHub OAuth app if you
      ever signed in to Galaxy with GitHub; review the
      GitHub security log for unrecognized OAuth events
      since 2026-12-07.
- [ ] Rotate Galaxy API tokens used for publishing.
- [ ] Inventory everything downloaded from Galaxy between
      2026-12-07 and 2026-12-26 (CI included, pinned
      re-downloads included); compare against source
      outside the registry. Do not re-download from Galaxy
      when it returns until affected versions are published.
- [ ] Self-hosted galaxy_ng / Private Automation Hub:
      set `run_ansible_doc = False` in the importer
      config, review imports since 2026-12-07, rotate
      import-worker credentials.

## Sources

- Ansible Community incident confirmation (2026-12-28,
  via StepSecurity timeline): https://www.stepsecurity.io/blog/ansible-galaxy-compromise-what-we-verified-how-to-check-exposure
- Coverage read: https://thehackernews.com/2026/12/hackers-breached-ansible-galaxy-and.html
