# Project 4 — Persian Gold & Currency Assistant

RAG + MCP + FastAPI + Docker. Educational prototype.

## Setup
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

## Status
## phase 0 :
## ✅ Phase 0 — MCP Connectivity Check (Completed)

**Goal:** Verify that Divar and Gmail MCP servers are reachable before building Phase 5.

**Method:** `src/phase0/check_mcp.py` (HTTP transports) and `src/phase0/check_gmail_mcp.py` (stdio) attempt connection, call `list_tools()`, and record results in `reports/phase-0-mcp-checks.csv`.

**Result (2026-12-28):**

| Server | URL | Transport | Reachable | Tools | Auth |
|---|---|---|---|---|---|
| divar-mcp | `https://divar-mcp.mmdju2.workers.dev/mcp` | streamable_http | ✅ True | 7 | none |
| gmail-mcp | `local: npx @gongrzhe/server-gmail-autoauth-mcp` | stdio | ✅ True | 19 | oauth2 (test account) |

**Divar MCP tools (7):**
`divar_suggest`, `search_ads`, `ad_details`, `get_ads_batch`, `compare_ads`, `find_best_value`, `market_price`.

**Gmail MCP tools (19):** only `draft_email` is allowed by the Host allowlist; the other 18 tools (`send_email`, `read_email`, `delete_email`, ...) are blocked.

**Safety notes:**
- `market_price` estimates from seller asking prices — **not** an official rate or appraisal.
- Gmail OAuth uses a **test account** (not a personal account); `gcp-oauth.keys.json` and `credentials.json` live in `~/.gmail-mcp/` (outside the repo) and are gitignored.
- Gmail Host allowlist enforces draft-only access even though the server exposes broader scopes.

**Why this matters:** Confirms Phase 5 (Divar search + Gmail draft) is feasible and provides the tool inventory needed to design MCP schemas.

- [ ] Phase 1
- [ ] Phase 2
- [ ] Phase 3
- [ ] Phase 4
- [ ] Phase 5
- [ ] Phase 6