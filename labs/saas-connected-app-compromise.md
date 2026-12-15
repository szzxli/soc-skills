# Standing OAuth Grants Are Standing Access — Salesforce Connected Apps

**Status: INTEL CARD · Salesforce advisory 20000290 NOT read directly; all incident details UNVERIFIED in this card**
**Severity:** High where connected apps hold broad data access · **No CVE cited** · **Not in CISA KEV**

> Anti-inflation: reading this card = L1 at most. Evidence toward
> L2 is a complete connected-app inventory for your own tenant, a
> tested token-revocation runbook, and one anomaly hunt over API
> call logs with written results.

## Reported, UNVERIFIED (secondary reporting)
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

## Sources
Salesforce advisory 20000290 via secondary reporting only; not
read directly for this card. All incident details above are
**UNVERIFIED**.
