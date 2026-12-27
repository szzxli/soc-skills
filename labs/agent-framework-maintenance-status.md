# Maintenance Status Is a Precondition Check — AutoGen Archived, MCP Inspector v1 EOL 2027-01-01

**Status: INTEL CARD · primary sources read 2026-12-26**
**Severity:** High for archived / EOL components in
production paths · No CVE — this is a lifecycle verdict

> Anti-inflation: reading this card = L1 at most. Evidence
> toward L2 is a dependency inventory with maintenance
> status per component and a migration record for anything
> archived or past EOL.

## The cases (2026-12-26)

- **Microsoft AutoGen — archived.** The repository banner
  states the project is archived and no longer maintained:
  Microsoft is not providing bug fixes, security fixes,
  new features, or support, and advises against production
  use. New users are directed to Microsoft Agent
  Framework; existing users to the AutoGen → Microsoft
  Agent Framework migration guide. (Stale lower-README
  text still says "maintenance mode"; the banner is
  authoritative.) Packages in scope:
  `autogen-agentchat`, `autogen-ext`, `autogen-core`,
  `autogenstudio`, legacy `pyautogen` / `autogen`.
  Verdict: a dependency declaration or code import of
  AutoGen = **High, migrate**. Prose/research mentions do
  not count.
- **MCP Inspector v1 — EOL 2027-01-01.** Release 1.0.10 is
  a security release for the deprecated v1 line; v1
  reaches end of life on 2027-01-01, after which it gets
  no fixes of any kind, including security. Official
  path: `@modelcontextprotocol/inspector@v1-latest` as a
  transition, or move to v2 (`@latest`). Verdict: v1 pin
  below 1.0.10 = **High** (already misses security
  fixes); 1.0.10 / v1-latest / legacy split packages =
  **Medium**, transition only, migrate before
  2027-01-01, after which unmaintained = High.
  Unpinned / `@latest` / v2 = no hit. Inspector can start
  processes and holds OAuth credentials: keep it on
  127.0.0.1 with its auth token on.

## 1. The pattern

Maintenance status is a **precondition** in pre-adoption
audit, checked before version floors: archived, EOL, or
no-security-fixes means version checks are meaningless
and the next vulnerability has no patch. The verdict is
migrate immediately, not wait for a CVE. This applies to
every component, not only agent frameworks — and an EOL
date in the future is a scheduled verdict change, so it
belongs on the calendar when adopted, not discovered
after.

## 2. Checklist

- [ ] Inventory agent-framework and MCP-tooling
      dependencies with maintenance status and EOL dates.
- [ ] AutoGen import/dependency = migrate per the official
      guide; until migrated, isolate the workload (no
      public exposure, least-privilege credentials, no
      sensitive data) and pin versions.
- [ ] MCP Inspector v1 = transition to 1.0.10 now, v2
      before 2027-01-01; keep loopback + auth token.
- [ ] For every component, record: maintained? security
      fixes? EOL date? successor? No answer = treat as
      unmaintained until proven otherwise.

## Sources

- AutoGen repository: https://github.com/microsoft/autogen
- MCP Inspector releases: https://github.com/modelcontextprotocol/inspector/releases
