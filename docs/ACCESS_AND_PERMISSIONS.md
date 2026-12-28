# Access and Permissions (Phase 0)

Last updated: 2026-12-28

## MCP servers
| Server | Access route | Auth | Permissions used | Risk / note |
|---|---|---|---|---|
| Divar MCP | Hosted, streamable HTTP (`/mcp`), read-only listing tools | none observed | read-only listing search | Asking prices only; never contact sellers or reveal phone numbers; do not copy upstream code/text/branding |
| Gmail MCP | Local stdio (`npx @gongrzhe/server-gmail-autoauth-mcp`) | OAuth2, dedicated test account | draft creation only (enforced by Host allowlist: `draft_email`) | Server exposes 19 tools incl. send/read/delete/filters; upstream repo archived 2026-03-03 (no security updates); OAuth scopes as shown on Google consent screen: `gmail.modify`, `gmail.settings.basic` |

## Web sources
| Source | Approved URLs / route | Permission evidence | Rate limit | Status |
|---|---|---|---|---|
| TGJU | `https://www.tgju.org` | URL provided by instructor on 2026-12-28 | not specified by instructor | approved (fixture) |
| Estjt | `https://www.estjt.ir` | URL provided by instructor on 2026-12-28 | not specified by instructor | approved (fixture) |

## Rules we follow
- Crawl only approved URLs and routes; `permission_status = approved` gate in code.
- Delay between requests, transparent User-Agent, robots.txt checked.
- No personal data collected; no secrets committed.
- Divar asking prices are never presented as official rates or appraisals.
- Gmail: draft only after explicit user confirmation; test account only.

## Fallback
Shared timestamped fixture, labeled `mode=fixture` in every response. Substitutions are recorded in PHASE0_FEASIBILITY.md.