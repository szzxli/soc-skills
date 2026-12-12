# orjson — Five Reported Flaws, No Upstream Fix, One Dependency Decision

**Status: INTEL CARD · CERT/CC VU#691395 read directly for two flaws; three more UNVERIFIED**
**Severity:** High where attacker-influenced data reaches the library · **Not in CISA KEV**

A widely used Python JSON library, memory-safety flaws in the
serializer, a vendor that has not responded, and no patch. This is
a dependency-risk exercise: the work is inventory, data-flow
review, and a migration decision — not waiting.

> Anti-inflation: reading this card = L1 at most. Evidence toward
> L2 is a written inventory of where orjson runs in your systems
> and which of those paths take attacker-influenced input.

## Verified facts (CERT/CC VU#691395, read directly)
First published 2026-12-08, updated 2026-12-10. Two heap
out-of-bounds writes in `orjson.dumps()`:

- **CVE-2026-120505** — nested-array closing-bracket writes checked
  only by `debug_assert!`, which is compiled out in release
  builds. The check exists in the source and vanishes in the
  shipped binary: a clean secure-coding teaching case.
- **CVE-2026-120506** — NumPy float64 array under-reservation:
  8 bytes reserved per element vs up to 24 bytes of JSON text.

Attacker-influenced data passed to `dumps()` can corrupt heap
memory and crash the app; the reporter demonstrated potential
RCE. CERT/CC states the vendor has not responded to multiple
contact attempts or released patches. A fork (meteorjson) exists
per CERT/CC.

CERT/CC mitigations: strict validation of `dumps()` input, nesting
depth under 200, validate NumPy arrays, consider switching JSON
libraries, sandbox with minimal privileges.

## Reported, UNVERIFIED
- Three more flaws disclosed 2026-12-10 (secondary reporting):
  key-cache poisoning in `loads()` (CVE-2026-111182), a
  mixed-array serializer overflow (CVE-2026-111186), and a
  released-memoryview use-after-free read (CVE-2026-111189).
- Affected ranges reportedly run through current 3.13.0.
- A CVE-ID assignment mismatch between CERT/CC and published
  records for the two `dumps()` flaws was reported — check the
  records before citing IDs anywhere.

## 1. Inventory (the actual work)
- [ ] Find orjson everywhere, including transitive dependencies:
      lockfiles, container images, serverless bundles, notebooks
      promoted to services.
- [ ] For each use, mark the data flow: does attacker-influenced
      data reach `dumps()` or `loads()`? Nested structures?
      NumPy arrays? Deeply nested input from the network?
- [ ] Rank by exposure: internet-facing parsers first, internal
      batch jobs last.

## 2. Decide per use
- [ ] Exposed + attacker-influenced: migrate to another JSON
      library or the fork, or sandbox the process with minimal
      privileges until you can. "No patch yet" is a decision with
      an owner and a date, not a default.
- [ ] Not exposed: apply CERT/CC input validation (depth under
      200, NumPy array validation) and record why the risk is
      accepted.
- [ ] Watch for an upstream fix or a CVE record correction; the
      reported ID mismatch means your scanner may be matching the
      wrong records.

## 3. The standing lesson
Performance libraries written in unsafe languages sit on the
hottest data path in the system. When the maintainer goes silent,
the dependency becomes your code. Know which of your dependencies
that sentence applies to before the disclosure, not after.

## Sources
CERT/CC VU#691395 (read directly, 2026-12-10 update). Everything
in the UNVERIFIED section is secondary reporting.
