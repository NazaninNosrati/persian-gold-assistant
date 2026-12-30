# Project 4 — Persian Gold & Currency Assistant

RAG + MCP + FastAPI + Docker. Educational prototype.

## Setup
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

## Status
## phase 0 :
##  Phase 0 — MCP Connectivity Check (Completed)

**Goal:** Verify that Divar and Gmail MCP servers are reachable before building Phase 5.

**Method:** `src/phase0/check_mcp.py` (HTTP transports) and `src/phase0/check_gmail_mcp.py` (stdio) attempt connection, call `list_tools()`, and record results in `reports/phase-0-mcp-checks.csv`.

**Result (2026-12-28):**

| Server | URL | Transport | Reachable | Tools | Auth |
|---|---|---|---|---|---|
| divar-mcp | `https://divar-mcp.mmdju2.workers.dev/mcp` | streamable_http |  True | 7 | none |
| gmail-mcp | `local: npx @gongrzhe/server-gmail-autoauth-mcp` | stdio |  True | 19 | oauth2 (test account) |

**Divar MCP tools (7):**
`divar_suggest`, `search_ads`, `ad_details`, `get_ads_batch`, `compare_ads`, `find_best_value`, `market_price`.

**Gmail MCP tools (19):** only `draft_email` is allowed by the Host allowlist; the other 18 tools (`send_email`, `read_email`, `delete_email`, ...) are blocked.

**Safety notes:**
- `market_price` estimates from seller asking prices — **not** an official rate or appraisal.
- Gmail OAuth uses a **test account** (not a personal account); `gcp-oauth.keys.json` and `credentials.json` live in `~/.gmail-mcp/` (outside the repo) and are gitignored.
- Gmail Host allowlist enforces draft-only access even though the server exposes broader scopes.

**Why this matters:** Confirms Phase 5 (Divar search + Gmail draft) is feasible and provides the tool inventory needed to design MCP schemas.
##  Phase 0 — Rate Extraction & Crawl (Completed)

**Goal:** Build a traceable, flag-computing rate extraction layer over approved sources (TGJU, Estjt), with a crawl gate that only runs approved sources.

### What was built

| Component | Path | Purpose |
|---|---|---|
| Rate fixtures (v2) | `data/fixtures/tgju/tgju_rates.json`, `data/fixtures/estjt/estjt_rates.json` | Timestamped, hand-transcribed rates with provenance |
| RAG text fixtures | `data/fixtures/estjt/karat-and-purity.html`, `data/fixtures/estjt/units-and-pricing.html` | Synthetic educational text for the knowledge base |
| Source register | `docs/SOURCE_REGISTER.csv` | 6 rows: 2 live (`pending`) + 4 fixtures |
| Crawl gate | `src/ingestion/crawl_sources.py` | Only runs `approved`+`crawler` sources; fixtures pass via `fixture_self_*` statuses |
| Rate extractor | `src/tools/rate_extractor.py` | Computes `parse_status`, provenance, `value_irr`, cross-checks |

### Fixture design (v2)

- `created_at` uses Iran time (`+03:30`) and is **after** `source_time` — no temporal contradiction.
- `capture_method: "manual_transcription_from_public_homepage"` — honest label (no automated requests).
- `permission_status: "not_confirmed"` — instructor approval still pending.
- Units are explicit: `unit_code` (`IRR` / `IRT` / `USD`) + `per` (`gram` / `mesghal` / `coin` / `ounce` / `unit`).
- TGJU marks `source_time_date_inferred: true` (page showed time only; date assumed).

### Extractor behavior

- `retrieved_at` = fixture creation time (data time), `served_at` = tool run time — kept separate.
- `parse_status` is **computed by code**, not hard-coded. Flags: `missing_value`, `ambiguous_unit`, `missing_timestamp`, `timestamp_without_timezone`, `stale` (>24h), `date_inferred` (info-only).
- `value_irr` normalizes to Rial for cross-source comparison (`IRT × 10 = IRR`).
- Each result carries `fixture_sha256`, `fixture_path`, `mode=fixture`, `permission_status`.

### Results (2026-12-30)

**Crawl gate:**
- 6 rows | run: 4 | skipped: 2 (`estjt-live`, `tgju-live` — `pending`)
- 4 fixtures: `status=200` with SHA-256 hashes

**Rate extraction:** 15 rows (8 Estjt + 7 TGJU), all `parse_status=ok`, `age≈19.2h`.

**Cross-check (Rial-normalized):**

| Item | Estjt | TGJU | Diff |
|---|---|---|---|
| gold_18k | 246,249,000 | 246,662,000 | 0.17% |
| gold_24k | 328,290,000 | 328,879,000 | 0.18% |
| gold_ounce | 3,586 | 3,589 | 0.10% |

**Artifacts:** `reports/phase-0-rate-extraction.csv`, `data/processed/rate-extraction-evidence.jsonl`.

**Safety notes:**
- Rates are **not** placed in the RAG index; knowledge (purity, units) and rates stay separate.
- All fixture results are labeled `mode=fixture`; stale fixtures (>24h) are flagged `stale` and must not be presented as live.
- Divar asking prices remain distinct from official rates.
- [ ] Phase 1
- [ ] Phase 2
- [ ] Phase 3
- [ ] Phase 4
- [ ] Phase 5
- [ ] Phase 6