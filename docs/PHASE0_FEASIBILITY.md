# Phase 0 Feasibility

## 1. MCP checks (see reports/phase-0-mcp-checks.csv)
- Divar MCP: reachable via streamable HTTP at `/mcp`; 7 tools; no auth. Date: 2026-12-28.
- Gmail MCP: local stdio server; 19 tools listed; only `draft_email` allowed by Host allowlist; draft creation verified on test account (not sent). Date: 2026-12-28.

## 2. Source access
- TGJU: approved URL `https://www.tgju.org`; access mode = fixture (live crawler route not yet confirmed by instructor).
- Estjt: approved URL `https://www.estjt.ir`; access mode = fixture (live crawler route not yet confirmed by instructor).
- Fixture substitution: timestamped fixtures `data/fixtures/tgju_rates.json` and `data/fixtures/estjt_rates.json` captured from the approved URLs on 2026-12-28. Every response using them is labeled `mode=fixture`.

## 3. Open decisions
- Streaming chat vs background ingestion with status: **background ingestion with trackable status** (chosen). Rationale: ingestion is heavy; a background job with status polling is simpler and more observable than streaming chat, and the project explicitly allows either.

## 4. Risks
- Gmail upstream repo is archived (2026-03-03); mitigated by test account + Host allowlist (`draft_email` only).
- Divar `market_price`/`find_best_value` outputs must be labeled as asking-price based, not official valuation.
- TGJU/Estjt live crawler route not yet confirmed; fixture substitution documented above.