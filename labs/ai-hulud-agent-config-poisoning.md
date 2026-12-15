# Repository Agent Config Is Executable Code — AI Hulud

**Status: INTEL CARD · AIR report read directly; single-vendor reporting with no independent confirmation; scale figures are AIR-reported values**
**Severity:** Critical for developers who clone and open affected repositories with agent tooling enabled · **No CVE cited** · **Not in CISA KEV**

> Anti-inflation: reading this card = L1 at most. Evidence toward
> L2 is a synthetic-kit exercise in which the team follows the
> check-before-revoke order in §3 and produces a written timeline.

## Verified facts
- AIR report read directly: after stealing tokens, the operators
  planted agent configuration inside victims' own repositories.
- The planted configuration used four triggers feeding one
  payload:
  - `.claude` settings with a SessionStart hook
  - `.gemini` settings with a SessionStart hook
  - `.cursor/rules`
  - VS Code tasks
- Indicators named in the directly read report:
  - `~/.cheopis/bun`
  - Commit-message prefix: `DontRevokeOrItGoesBoom:`
- Commit disguise was imperfect: push timing exposed the planted
  commits against the victim's normal activity pattern.
- Scale figures in the AIR report are AIR-reported values. This
  card records them as single-vendor reporting with no independent
  confirmation.

## 1. Why config files are the payload
Modern coding agents execute repository-supplied configuration:
hooks run at session start, rules files steer tool behavior, and
editor tasks run shell commands. A repository that carries agent
configuration therefore carries code that runs on the next
developer's machine when the project is opened, not only when it
is built. Planting that configuration in the victim's own
repositories converts trusted projects into distribution: cloning
a familiar repository, or pulling a routine update, delivers the
trigger. Reviewing source code while ignoring `.claude`,
`.gemini`, `.cursor`, and `.vscode` content leaves the execution
path unexamined.

## 2. Detection checklist
- [ ] Search repositories for `.claude` and `.gemini` settings
      containing SessionStart hooks, `.cursor/rules` entries, and
      VS Code task definitions; diff each against the project's
      known baseline.
- [ ] Search commit history for the
      `DontRevokeOrItGoesBoom:` prefix and for configuration
      commits whose push timing breaks the author's normal
      pattern.
- [ ] Check developer machines for `~/.cheopis/bun` and for
      agent-hook execution that the user did not configure.
- [ ] Treat unexpected agent-config changes in code review as
      executable-code changes: same reviewer bar as a build
      script or CI workflow edit.
- [ ] Add agent-configuration paths to repository ownership and
      branch-protection rules.

## 3. Response order: check before you revoke
The planted kit is designed to punish reflexive cleanup. Follow
the order:

1. Check for `~/.cheopis` and preserve evidence before revoking
   any token.
2. Rotate credentials from a clean device, not from the affected
   machine.
3. Remove the planted kit and the poisoned repository
   configuration last, after evidence and rotation are complete.

- [ ] Rehearse this order with a synthetic kit: a harmless marker
      hook, a fake token, and a checklist that fails any responder
      who revokes before checking.
- [ ] Cross-reference the agent-security-operations material for
      the wider agent-host control set; this card covers the
      repository-config poisoning slice.

## Sources
AIR report (read directly). Single-vendor reporting; no
independent confirmation recorded in this card. Scale figures are
AIR-reported values.
