# Standing OAuth Grants Are Standing Access — Salesforce Connected Apps

**Status: LAB CARD · Exalate incident verified from the vendor status page and the Salesforce status feed (read directly 2026-12-19); Ivanti ITSM Cloud suspension verified from the vendor status page (read directly 2026-12-21), advisory details as reported; Microsoft Storm-3429 analysis read directly 2026-12-23; the older "Cloudworx" disablement below remains UNVERIFIED**
**Severity:** High where connected apps hold broad data access · **No CVE cited** · **Not in CISA KEV**

> Anti-inflation: reading this card = L1 at most. Evidence toward
> L2 is a complete connected-app inventory for your own tenant, a
> tested token-revocation runbook, and one anomaly hunt over API
> call logs with written results.

## Verified incident: Exalate Cloud (December 2026)

- Exalate's status page states: on **2026-12-16** an
  unauthorized party accessed part of the Exalate Cloud
  hosting environment; the access was identified
  **2026-12-17**, access routes were closed, and affected
  customers were notified directly.
- **Update 2026-12-20 (vendor FAQ and status page, read
  directly):** database access ran 2026-12-16 19:27 to
  2026-12-17 05:47 CET, and a **full backup of each node was
  created at the intruder's instruction** between
  2026-12-16 22:59 and 2026-12-17 03:03 CET. Exalate states
  there is no evidence the backup was copied out, but treats
  the data as at risk: connection credentials, names and
  emails in synced items, last-synced copies, and sync
  rules/scripts. A Classic security update (5.39.1) is
  published; a Light RCA is due 2026-12-21 and a Deep RCA
  2026-12-30. Note the detection gap the vendor states
  plainly: the Jira audit log records changes, not reads —
  a read-only exfiltration path leaves no audit trail there.
- **Atlassian, Salesforce, and Zendesk disabled the Exalate
  apps and revoked access tokens** as a precaution. Status
  update 2026-12-20 20:34 CET: **Zendesk is restored**
  (re-authorize, then run a test sync); Jira Cloud and
  Salesforce remain unavailable.
- Salesforce's public status feed confirms its side: advisory
  "Exalate Connected Applications" (created
  2026-12-18T15:36:50Z, status Active) — Salesforce disabled
  the Exalate connected app after being notified of
  unauthorized access associated with Exalate/iDalko. The feed
  states this is **not a Salesforce platform vulnerability**.
- Same feed, same day: Salesforce also disabled the
  **MyRepChat** (ionlake) connected app for suspicious
  activity (2026-12-18T12:51:24Z) and disabled TechnoMile's
  "TM Metrices" and "OCR Connected app" for suspicious
  activity. Whether these share a cause with Exalate is not
  stated — treat the clustering as a pattern signal, not a
  confirmed link.
- Customer actions from the Exalate status page: **do not
  uninstall** the app/package (it cannot be reinstalled while
  disabled); review audit logs from **2026-12-16** onward for
  Exalate integration-user activity you cannot account for;
  expect to re-authorize on restoration; Exalate never asks
  for credentials or tokens (phishing warning).
- Platform-specific steps on the page: ServiceNow — set a new
  OAuth client secret, re-authorize, revoke old tokens (or
  change the proxy-user password for Basic Auth); Azure
  DevOps — delete the old client secret/PAT, revoke
  integration-user sessions, create a new credential;
  Freshservice/Freshdesk — issue a new API key for the proxy
  user; GitHub — Exalate revoked token access, reauthorize.
- Indicators of compromise are in the Exalate Trust Center
  under NDA, not public. Plan hunts around the integration
  user's audit trail, not around published IoCs.

## Second incident: Ivanti Neurons for ITSM Cloud (December 2026)

Same standing-access pattern, different credential shape: shared
integration secrets instead of OAuth grants.

- **Verified from Ivanti's status page (read directly
  2026-12-21):** Ivanti proactively suspended its cloud-hosted
  ITSM service to contain a security incident (notice
  2026-12-21 03:22 UTC; still unresolved at last check, no
  restoration estimate). The status history shows a security
  investigation in the WAZ landscape from 2026-12-19, with
  landscapes locked globally as a precaution. The detailed
  incident article is behind a customer login.
- **As reported from Ivanti's customer advisory** (The Hacker
  News, 2026-12-21; advisory itself not directly read):
  attackers accessed a database of credentials customers shared
  with the platform for integrations, and harvested credentials
  were used against a limited number of customer environments.
  Nomios UK observed failed and successful application-credential
  sign-ins to Microsoft Entra apps tied to ITSM integrations
  from about 01:38 UTC on 2026-12-20, followed by Microsoft
  Graph requests within each app's existing permissions. The
  advisory lists 23 suspected malicious IPs. Ivanti does not
  currently believe a zero-day was involved. Attribution to
  automated tooling including "ARTEX" is **UNVERIFIED** — no
  evidence published.
- **Update 2026-12-22 (Microsoft Threat Intelligence, read
  directly 2026-12-23):** Microsoft tracks the campaign as
  **Storm-3429** and assesses the actor used an agentic
  offensive framework (AOF) to automate it. Earliest successful
  service-principal sign-in observed: **2026-12-18 08:13 UTC**,
  to an app named "Ivanti Entra ID Connector"; a broader wave
  ran 2026-12-19 22:16 to 12-20 ~05:46 UTC from 23 IP addresses
  in one Hong Kong ASN. Most sign-in attempts succeeded,
  suggesting valid secrets were already in hand. The actor
  mapped tenants through Microsoft Graph (users, roles, apps,
  service principals, Intune devices where permitted),
  searched mailboxes for credential terms (password, secret,
  VPN, SQL, API key) and retrieved selected messages, and —
  the persistence step that outlives rotation of the Ivanti
  secret — **added client secrets and certificates to other
  applications and service principals** (new secrets expiring
  December 2028, certificates January 2027), then signed in
  with several of them. Where compromised apps had Azure
  access, it retrieved storage account keys and AKS cluster
  credentials and tried to list Key Vault secrets. Because
  each customer registers its own single-tenant app, **only
  the tenant owner can rotate, restrict, or disable these
  registrations** — Ivanti cannot do it for you. Hunt
  additions: Entra directory audit logs for credential
  additions to any app/service principal from 2026-12-18
  onward, joined to the sign-in that issued the token;
  Graph `$search` mailbox queries with credential terms;
  service-principal sign-ins whose `ServicePrincipalCredentialKeyId`
  does not match a credential you created.
- Hunt translation for any ITSM Cloud customer: inventory every
  Entra app registration / service principal tied to an ITSM
  integration; hunt service-principal sign-ins from 2026-12-17
  onward (application-credential sign-ins bypass user MFA by
  design, so source IP and timing are the signal); review Graph
  activity for high-risk permissions actually exercised
  (Mail.ReadWrite, Mail.Send, User.Read.All, Directory.Read.All);
  rotate every shared integration secret, not only the ones with
  observed misuse.

## Reported earlier, still UNVERIFIED (secondary reporting)
- Secondary reporting states that Salesforce disabled a
  "Cloudworx" connected application. Salesforce advisory 20000290
  was not read directly for this card; the disablement claim is
  **UNVERIFIED**.
- Which company "Cloudworx" refers to has not been verified.
  This card records no identification.
- The incident is described in secondary reporting as the fifth
  such connected-app compromise within a week. That count is
  **UNVERIFIED** in this card.

## 1. Why connected apps concentrate risk
A connected app with OAuth grants holds durable, delegated access
that survives password changes and rarely appears in user-centric
access reviews. Compromise of the app vendor, or of tokens issued
to the app, converts directly into API access under the granting
organization's data permissions. The pattern risk is repetition:
when several connected-app incidents land in a short window, the
shared factor is usually the standing-grant model itself — broad
scopes, long-lived refresh tokens, and no routine review of which
apps still need the access they hold.

## 2. Connected-app audit checklist
- [ ] Inventory every connected app and OAuth grant in the
      tenant: app, vendor, scopes, granting user, last use, and
      data classes reachable.
- [ ] Remove grants for apps no longer in use; narrow scopes for
      apps whose granted access exceeds their function.
- [ ] Write and test a token-revocation runbook: revoke refresh
      tokens, disable the connected app, and verify API calls
      fail afterward.
- [ ] Hunt API logs for anomalous call volume, unusual objects
      queried, and calls outside the app's normal hours or source
      ranges.
- [ ] Alert on new connected-app installations and on scope
      expansions for existing apps.
- [ ] Require vendor security review for apps with bulk-export or
      administrative scopes, and re-review on ownership changes.
- [ ] Keep the "Cloudworx" identification open until primary
      evidence settles it; act on your own grant inventory, not on
      the unverified name.

## 3. When the vendor is breached (Exalate runbook)

- [ ] Do not uninstall the disabled app: while a platform has
      it disabled, uninstalling can strand the integration
      (no reinstall path) without reducing exposure — the
      platform-side disablement and token revocation already
      cut access.
- [ ] Hunt the integration user's audit trail from the
      vendor's stated access date (Exalate: 2026-12-16):
      record reads/writes, sync operations, and admin
      actions the integration user performed that your own
      change records cannot explain.
- [ ] Rotate what the integration held, per platform:
      OAuth client secrets and refresh tokens, PATs, proxy-
      user passwords and API keys; revoke integration-user
      sessions before re-authorizing.
- [ ] Re-authorize deliberately on restoration: confirm the
      vendor's remediation statement first, grant the
      narrowest scopes that work, and watch the first sync
      cycle's audit trail.
- [ ] Brief users on the phishing window: breach notices
      spawn credential-harvesting mail; the vendor states it
      never asks for credentials or tokens.
- [ ] Record what you cannot verify: data accessed, root
      cause, and customer count were not stated by Exalate.
      Your exposure conclusion rests on your own audit logs,
      not on the vendor's silence.

## Sources
Microsoft Security Blog, "Storm-3429 uses AOFs and targets
Ivanti integration credentials" (2026-12-22, read directly
2026-12-23). Ivanti cloud status page (status.ivanticloud.com,
read directly 2026-12-21; suspension notice 2026-12-21 03:22
UTC) and The
Hacker News reporting of Ivanti's customer advisory and the
Nomios UK SOC advisory (2026-12-21; advisory not directly read,
details marked as reported, ARTEX attribution UNVERIFIED).
Exalate status page (status.exalate.com, read directly
2026-12-19; latest update 2026-12-19 12:15 CET) and the
Salesforce status feed (api.status.salesforce.com, read
directly 2026-12-19; Exalate entry 20000297 created
2026-12-18T15:36:50Z, MyRepChat entry 20000296 created
2026-12-18T12:51:24Z). Salesforce advisory 20000290
("Cloudworx") via secondary reporting only; not read
directly. All "Cloudworx" incident details above remain
**UNVERIFIED**.
