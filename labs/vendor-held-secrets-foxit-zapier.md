# The Fix Does Not Revoke What Was Taken — Foxit and Zapier (2026-12-31 to 2027-01-01)

**Status: INTEL CARD · Two vendor disclosures in two days
where the customer action is credential rotation, not
patching; Foxit investigation ongoing and not fully
contained at its 2027-01-01 update**
**Severity:** confirmed credential exposure at scale;
**no CVE** for either incident; not in CISA KEV

> Anti-inflation: reading this card = L1 at most.
> Evidence toward L2 is an inventory of secrets you have
> handed to SaaS vendors (and where each is stored),
> plus rotation records for the two cases below if you
> use either service.

## Case 1 — Foxit Admin Console (disclosed 2026-12-31, expanded 2027-01-01)

- Attackers exploited a cross-tenant authorization
  vulnerability in Foxit Admin Console to access customer
  integration settings and credentials, including SAML
  SSO credentials and some Microsoft Entra ID client
  secrets customers had shared for directory
  synchronization. Foxit detected unusual activity
  2026-12-29 14:52 PT, linked it to reconnaissance on
  2026-11-24, and shipped an emergency hotfix
  2026-12-30 16:00 PT — which, Foxit states plainly,
  **does not revoke existing credentials**.
- Foxit observed unauthorized sign-ins to Microsoft
  Entra ID applications and names attacker IP
  149.88.98.71 for log review. Its 2027-01-01 update
  expands scope to Foxit eSign, Foxit Account and
  internal systems, states the incident is **not yet
  fully contained**, and reports sign-on configuration
  for approximately 11,000 customer organizations may
  have been accessed, an estimated 4,500–5,000 of them
  with identity-provider credentials exposed, at least
  114 organizations reporting actual or attempted
  unauthorized credential use, and unauthorized access
  to 920 eSign accounts. Figures are Foxit's, as of
  2027-01-01, and may change.
- Customer action: delete every Foxit directory-sync
  client secret (including older/replacement ones) even
  with no suspicious activity, do not resume sync until
  Foxit confirms it is safe, review Entra service-principal
  sign-in logs, replace SAML and other integration
  credentials, revoke eSign API keys, and change Foxit
  Account / eSign passwords (password change alone may
  not invalidate issued tokens).

## Case 2 — Zapier (bulletin 2026-12-31, updated 2027-01-01)

- An unauthorized third party used a Zapier team
  member's account to access Looker, Zapier's internal
  analytics tool, and query customer records and Zap
  configuration data between 2026-03-30 and 2026-07-27.
  Queries also involved customer names, email addresses,
  hashed passwords (not readable passwords) and a subset
  of support-ticket content.
- The dividing line is where the credential lived:
  secrets typed **directly into Zap steps** (Webhooks or
  Code steps, URLs, headers) are stored as plain text in
  configuration data and should be treated as exposed —
  including in paused and deleted Zaps. Credentials in
  standard App Connections (encrypted store) show no
  evidence of exposure, per Zapier, unless the same
  value was also entered into a step. Zapier shipped a
  credential cleanup tool to find flagged steps.

## 1. The pattern

Both incidents turn on secrets a vendor holds on your
behalf, in a form the vendor (or anyone who reaches the
vendor's data plane) can read back: directory-sync
client secrets shared with an admin console, API keys
pasted into workflow configuration. Patching the entry
point leaves every copied secret valid until **you**
revoke it, and the exposure window can predate
disclosure by months (Zapier queries ended 2026-07-27;
Foxit reconnaissance dates to 2026-11-24). Prefer
federated, short-lived, scoped credentials over shared
secrets where the integration allows it; where a secret
must be shared, inventory it like an asset with an owner
and a revocation path, and never paste credentials into
configuration fields that are stored as data.

## 2. Checklist

- [ ] Inventory SaaS integrations that hold a readable
      secret of yours (IdP sync secrets, SAML credentials,
      API keys in workflow/automation configs) and record
      where each value is stored.
- [ ] Foxit users: complete the rotation steps above;
      hunt Entra service-principal sign-ins for the Foxit
      app, not only from 149.88.98.71.
- [ ] Zapier users: run the credential cleanup tool,
      rotate and revoke anything ever entered directly
      into a Zap step (including deleted Zaps), and check
      the issuing services' logs for unexpected API calls.
- [ ] For every vendor-held secret, confirm you can
      revoke it from your side without the vendor's help,
      and that revocation is in the incident runbook.

## Sources

- Foxit notice via Business Wire, 2026-12-31:
  https://www.businesswire.com/news/home/20261231559500/en/Foxit-Provides-Notice-of-Coordinated-Cyberattack-Affecting-Foxit-Systems
- Foxit update via Business Wire, 2027-01-01:
  https://www.businesswire.com/news/home/20270101193880/en/Foxit-Provides-Update-on-Cybersecurity-Incident-Investigation-Identifies-Additional-Affected-Services
- Zapier security bulletin, 2026-12-31 (updated 2027-01-01):
  https://help.zapier.com/hc/en-us/articles/51564498263181-Security-Bulletin-December-31-2026-Unauthorized-access-to-internal-analytics-tool
