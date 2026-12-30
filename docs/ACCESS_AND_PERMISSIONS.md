# Access and Permissions (Phase 0)

Last updated: 2026-12-29

## 1. MCP servers

| Server | Access route | Auth | Permissions used | Risk / note |
|---|---|---|---|---|
| Divar MCP | Hosted server, streamable HTTP (`/mcp`) | none observed | read-only listing tools | Asking prices only. Never contact sellers or show phone numbers. Do not copy upstream code, text or branding. `market_price` and `find_best_value` outputs must be labeled as asking-price based, not as official valuation. |
| Gmail MCP | Local stdio server (`npx @gongrzhe/server-gmail-autoauth-mcp`) | OAuth2, dedicated test account | draft creation only, enforced by Host allowlist (`draft_email`) | The server exposes ~20 tools (send, read, search, delete, filters, attachments). Upstream repo is archived (2026-03-03), so no security updates. OAuth scopes shown on the Google consent screen: <FILL IN EXACTLY AS SHOWN>. Credentials stay outside the repo (`~/.gmail-mcp/`). |

## 2. Web sources

| Source | Route actually used | Evidence / status | Rate limit |
|---|---|---|---|
| TGJU (`https://www.tgju.org`) | Manual snapshot of a few public numbers, stored as `data/fixtures/tgju/tgju_rates.json`. No automated requests were made. | Instructor unreachable. Permission NOT confirmed. Live crawl row kept as `pending`. | n/a (no crawling) |
| Estjt (`https://www.estjt.ir`) | Manual snapshot of a few public numbers, stored as `data/fixtures/estjt/estjt_rates.json`. No automated requests were made. | Instructor unreachable. Permission NOT confirmed. Live crawl row kept as `pending`. | n/a (no crawling) |
| Estjt-style knowledge text (karat/purity, units/pricing) | Self-authored synthetic HTML fixtures in `data/fixtures/estjt/`, written in my own words from general knowledge, not copied from any site. | Marked `synthetic=true` in metadata and `fixture_self_authored` in the register. | n/a |

Only numbers and short labels were transcribed from the two sites. No page text was copied.

## 3. Rules followed
- Crawl only URLs with `permission_status = approved` and `access_route = crawler`. The code skips every other row.
- When live crawling becomes approved: transparent User-Agent, robots.txt check, delay between requests, rate limit from the instructor.
- No personal data is collected. No secrets are committed (`.env`, OAuth keys and tokens are git-ignored).
- Every fixture carries `mode=fixture`, `capture_method`, `synthetic` and `permission_status`, and every tool result repeats them.
- Divar asking prices are never presented as official rates or appraisals.
- Gmail: draft creation only, test account only, no reading or sending.

## 4. Open items
- [ ] Ask instructor to confirm or reject the hand-transcribed snapshots.
- [ ] Ask instructor for the official shared timestamped fixture and approved URLs/routes.
- [ ] When received: update `docs/SOURCE_REGISTER.csv` and replace the self-captured fixtures. Code stays the same.