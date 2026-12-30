# Phase 0 Feasibility

Last updated: 2026-12-29

## 1. MCP checks
Evidence: `reports/phase-0-mcp-checks.csv` (script: `src/phase0/check_mcp.py`, `src/phase0/check_gmail_mcp.py`).

- **Divar MCP:** reachable via streamable HTTP at `/mcp`, 7 tools, no authentication observed. Checked 2026-12-20. Only `list_tools` was called; no tool was executed.
- **Gmail MCP:** local stdio server. Tool list obtained. Draft creation verified on a dedicated test account; nothing was sent. Date: <FILL IN>.
- Host allowlist plan: only `draft_email` for Gmail; for Divar the allowlist is decided in Phase 5 (core: `divar_suggest`, `search_ads`).

## 2. Source access and fixture substitution
- The instructor was unreachable and the shared timestamped fixture was not available.
- Substitution (2026-12-28):
  - Rates: hand-transcribed snapshots `estjt_rates.json` and `tgju_rates.json` (v2), labeled `mode=fixture`, `capture_method=manual_transcription_from_public_homepage`, `permission_status=not_confirmed`.
  - Knowledge text for RAG: two self-authored synthetic HTML pages, labeled `synthetic=true`.
- Live crawl rows for TGJU and Estjt remain `pending` in `docs/SOURCE_REGISTER.csv`. The crawler skips them.
- Provenance recorded per source in `data/processed/crawl_manifest.jsonl`: source id, canonical URL, retrieval time, content type, SHA-256, mode, synthetic flag.

## 3. Rate extraction
Evidence: `reports/phase-0-rate-extraction.csv`, `data/processed/rate-extraction-evidence.jsonl` (tool: `src/tools/rate_extractor.py`).

- Each result returns value, unit code, what the value is per (gram, mesghal, coin, ounce, unit), market, source URL, source time, retrieval time, mode, fixture hash and parse status.
- The tool computes flags itself: `missing_value`, `ambiguous_unit`, `missing_timestamp`, `timestamp_without_timezone`, `stale` (older than 24 hours), and the informational `date_inferred` (TGJU shows times without dates).
- Results are normalized to rial (`value_irr`) for cross-source checks.
- Result of the run: <- Run on 2026-12-29 (data age 19.2 h): 15/15 items `ok` (Estjt 8, TGJU 7). TGJU items carry the informational flag `date_inferred`. No `missing_value`, `ambiguous_unit` or `stale` flags at run time. Cross-source check (values normalized to rial): gold_18k 0.17%, gold_24k 0.18%, gold_ounce 0.10% difference.
- After 24 h from capture all items turn `stale` by design.>.
- Known limitation: fixtures age. After 24 hours every item becomes `stale`, so answers must state the data time and `mode=fixture`.

## 4. Vector KB (Qdrant)
Status: not started. Planned input: the two synthetic Estjt-style knowledge pages. Rates are kept out of the knowledge index and served only by the rate tool.

## 5. Open decisions
- [ ] Final API shape: streaming chat, or background ingestion with a status endpoint. Decision: <FILL IN>.
- [ ] Embedding model for Persian text, chosen with the local hardware limits in mind (16 GB RAM, 2 GB GPU).

## 6. Risks
- Gmail upstream repo is archived and exposes powerful tools. Mitigation: dedicated test account, Host allowlist, draft-only.
- Unconfirmed permission for the manual snapshots. Mitigation: honest labels, no automated access, instructor confirmation requested.
- Divar `market_price` / `find_best_value` can be mistaken for official valuation. Mitigation: label as asking-price based.
- Fixture data goes stale. Mitigation: `stale` flag and explicit data time in answers.