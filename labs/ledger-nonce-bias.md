# Biased Nonces Leak Private Keys — Ledger Bitcoin App

**Status: INTEL CARD · Ledger support page read directly for the update-and-move guidance; exposure figures UNVERIFIED**
**Severity:** Critical for affected Taproot funds until keys are rotated · **No CVE** · **Not in CISA KEV**

> Anti-inflation: reading this card = L1 at most. Evidence toward
> L2 is a written exposure inventory for your own signing history
> and a rehearsed key-rotation procedure that does not depend on
> the affected signing path.

## Verified facts
- Ledger support page read directly: users with Taproot `bc1p`
  addresses and Bitcoin app versions below 2.6.0 should update the
  app first, then move funds.
- The order matters in the vendor guidance: update before moving
  funds, so the transfer itself is not signed with the affected
  code path.

## Reported, UNVERIFIED (secondary reporting)
- The claim that 7 device applications are affected is
  **UNVERIFIED** in this card.
- The approximately 1,211 BTC exposure figure is **UNVERIFIED**
  in this card.
- Any per-device or per-version breakdown beyond the support-page
  guidance above is **UNVERIFIED** until primary technical
  disclosure settles it.

## 1. Why a nonce flaw is a key compromise
ECDSA and Schnorr signatures combine the private key with a
per-signature nonce. If nonces are biased, reused, or predictable,
an observer who collects enough public signatures can solve for
the private key with lattice techniques. The attacker needs no
access to the device and no interaction with the victim; the
blockchain itself is the signature archive. That is why the fix
for an exposed key is rotation to a new key, not a patch alone:
patching stops future leakage, but signatures already published
cannot be unpublished.

## 2. Exposure and rotation checklist
- [ ] Identify every `bc1p` address whose signatures were produced
      by Bitcoin app versions below 2.6.0.
- [ ] Treat the full signing history of those keys as the exposure
      surface; count signatures per key, not only current balance.
- [ ] Update the Bitcoin app to 2.6.0 or later before signing any
      further transaction from an affected key, per the vendor
      guidance read for this card.
- [ ] Move funds to addresses under newly generated keys; do not
      reuse the affected keys after the move.
- [ ] Rotate rather than patch-and-continue: a patched signer with
      an already-leaked key is still a leaked key.
- [ ] For organizational custody, record which keys signed, when,
      and with which app version; that record decides the rotation
      set.
- [ ] Review other signing paths for the same failure shape:
      deterministic-nonce requirements, nonce-generation review,
      and signature-count limits per key.

## Sources
Ledger support page (read directly) for the Taproot `bc1p`,
Bitcoin app below 2.6.0, update-then-move guidance. Affected-app
count and BTC exposure figure: secondary reporting,
**UNVERIFIED** in this card.
