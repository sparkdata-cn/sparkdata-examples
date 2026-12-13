---
name: sparkdata-market-data
description: Read-only workflow for connecting coding agents and personal Python quantitative scripts to SparkData structured A-share, index, and fund market data APIs. Covers keyless connectivity previews, the official read-only MCP server (sparkdata-mcp), the zero-dependency Python SDK, optional CLI setup, live catalog discovery, adjustment/PIT/null-handling safeguards, and RFC 9457 error routing.
---

# SparkData Market Data Workflow (Read-Only)

[中文](SKILL.zh-CN.md)

Use this skill when building or debugging personal quantitative backtests, post-close data sync pipelines, or read-only research scripts powered by SparkData.

## 1. Security & Read-Only Guardrails

- **Read-only engineering scope**: Fetch market data and generate local analysis/sync code only. Never place trades, automate brokerage execution, or provide investment advice.
- **Strict credential isolation**: Read API keys only from the `SPARKDATA_API_KEY` environment variable, protected local files, or `sparkdata-cli login`. Never ask users to paste keys in chat, print keys in logs, hardcode keys in source files, or commit secrets to Git.
- **Human-in-the-loop actions**: Always stop and let the user perform account sign-up, browser OAuth consent, subscription upgrades, API key creation, or privileged (`sudo`) commands.
- **Never guess schemas or units**: Always verify live operation parameters and field units through the public catalog API, `sparkdata-cli describe`, or `https://spark-data.cn/llms.txt`.

## 2. Choose the Right Access Path

1. **10-second keyless connectivity check (No API key required)**:
   - Install `pip install sparkdata` and verify connectivity with `SparkData().resolve_symbol("贵州茅台")`, `SparkData().public_instruments()`, and `SparkData().public_daily_bars("XSHG:000001")` (supports weak `ETag` / `304 Not Modified`).
   - For full-market queries, explicit price adjustments, or batch requests, direct the user to sign up for a free API key at `https://spark-data.cn/auth?mode=signup` and export `SPARKDATA_API_KEY`.

2. **Official Read-Only MCP Server (`sparkdata-mcp`, Recommended for MCP-Compatible AI Clients)**:
   - Exposes **9 read-only market data tools** directly to Claude Code, Cursor, Windsurf, Cline, and other MCP clients with zero glue code.
   - Guide the user to complete one-time website OAuth sign-in themselves: `uvx sparkdata-mcp login` (or `pip install sparkdata-mcp` followed by `python -m sparkdata_mcp login`; never complete browser OAuth on the user's behalf).
   - Register `{"sparkdata": {"command": "uvx", "args": ["sparkdata-mcp"]}}` under `mcpServers` (or pass `env.SPARKDATA_API_KEY` in headless/container environments). Verify auth without billable calls via `uvx sparkdata-mcp auth status --check`. Details: `https://github.com/sparkdata-cn/sparkdata-mcp` and `https://spark-data.cn/en#integrations`.

3. **Python SDK (Default for backtesting & local storage)**:
   - Install `pip install "sparkdata>=0.3.0"` (zero runtime dependencies) or `pip install "sparkdata[pandas]>=0.3.0"` for typed `DataFrame` output with `NaN` preserved.
   - Prefer high-level SDK methods with built-in pagination, range splitting, and `Retry-After` backoff:
     - One-step symbol disambiguation (keyless for public samples, full-market with key): `client.resolve_symbol("贵州茅台")`
     - Normalized bars: `client.bars(symbols, start, end, timeframe="1d", adjustment="backward", as_df=True)`
     - Latest snapshots: `client.quotes(symbols, as_df=True)`
     - Normalized `/v2/*` semantic layer (`v0.3.0+`, canonical IDs, `snake_case`, CNY / shares):
       - `client.normalized_capital_flow(symbols_or_codes, start, end, scope="stock", as_df=True)` (also supports `scope="industry"` with SW2021 6-digit codes)
       - `client.normalized_valuation(symbols, start, end, as_df=True)`
       - `client.normalized_financial_pit(symbols, start=..., end=..., view="first_announced", as_of=..., as_df=True)`
     - Historical index constituents: `client.index_constituents("000300.SH", end_date="2026-11-28", as_df=True)`
     - Financial statements: `client.financial_statements(symbols, start=..., end=..., as_df=True)`
     - Industry classification: `client.belong_industry(symbols, standard="申万", as_df=True)`
     - Halts & resumptions: `client.halt_resume(symbols, start=..., end=..., as_df=True)`
   - For any other launched operation, always run the 3-step live discovery flow:
     1. `client.catalog_operations(q="<keyword>")`
     2. `client.operation_contract("<OperationId>")`
     3. `client.operation_rows("<OperationId>", params, as_df=True)` or `client.iter_operation(...)`

4. **Standalone CLI (`sparkdata-cli`) for shell workflows**:
   - Check `sparkdata-cli --version` and `sparkdata-cli help --format json` (require CLI `>= 0.1.12` and `help_schema_version` `1.0`).
   - If missing or outdated, inspect OS/architecture and run the official checksum-verified standalone CLI installer (never auto-`sudo`):
     - macOS / Linux: `curl -fsSL https://spark-data.cn/install-cli.sh | sh`
     - Windows PowerShell: `irm https://spark-data.cn/install-cli.ps1 | iex`
   - Authenticate via `sparkdata-cli auth status`, refresh with `sparkdata-cli auth status --check`, or run `sparkdata-cli login`. Verify active access using `sparkdata-cli auth status --check --format json` before running queries. Delegate live command syntax to `sparkdata-cli --help` and `sparkdata-cli describe`.

## 3. Quantitative Data Engineering Rules

- **Explicit adjustment**: Always pass `adjustment` (`raw`, `forward`, or `backward`) to `bars()` and verify the returned `adjustment` column (prefer `backward` for historical return backtests; index/ETF bars accept `raw` only).
- **Preserve nulls**: Never silently fill missing or suspended values with `0`. Keep `null` / `NaN` explicit and let downstream logic decide how to handle suspensions.
- **Point-in-Time (PIT) fundamentals**: Align financial statement factors by actual disclosure date rather than report period end date, and distinguish original filings from restatements.
- **Historical constituents & industry codes**: Query `index_constituents()` with each historical rebalance `end_date` to avoid survivorship bias. For Shenwan industry endpoints (SW2021 standard), pass 6-digit industry codes (e.g., `480000`) to avoid cross-standard name collisions. Always check operation contracts for field units (normalized `/v1/market-data/*` uses shares and CNY yuan).
- **Timestamps & local persistence**: `Z`-suffixed timestamps are true UTC; trading dates follow exchange local dates (`Asia/Shanghai`). Non-trading days or pre-open intraday queries return an empty list `[]`. Persist multi-year history locally to Parquet / DuckDB / SQLite rather than re-fetching repeatedly.

## 4. RFC 9457 Error Routing

Handle typed SDK exceptions (or `application/problem+json` `code` / `next_action` / `upgrade_url`) deterministically:
- `AuthenticationError` (`401`): Stop retrying; guide the user to set `SPARKDATA_API_KEY` from `https://spark-data.cn/en/console/api-keys`.
- `FeatureNotPurchasedError` (`403`): Never retry in a loop; report `.module` and `.upgrade_url` (`https://spark-data.cn/plans`) to the user.
- `RateLimitError` (`429`): Honor `.retry_after` / `Retry-After` strictly; never bypass rate limits.
- `QuotaExceededError` / `400 invalid_parameter`: Split oversized symbol batches or fix invalid parameters and retry at most once.

## 5. Live Sources of Truth

- Concise AI manual (live tiers, limits & contracts): `https://spark-data.cn/llms.txt`
- Full 8-module capability index: `https://spark-data.cn/llms-full.txt`
- OpenAPI 3.1 spec: `https://spark-data.cn/openapi.yaml`
- Live pricing JSON (no auth, current view): `https://spark-data.cn/v1/billing/pricing?view=current`
- Online docs & tools: `https://spark-data.cn/en/api-reference`, `https://spark-data.cn/en/data`, `https://spark-data.cn/guides`, `https://spark-data.cn/en/tools/contract-inspector`, `https://spark-data.cn/en/status`
- Official read-only MCP server: `https://pypi.org/project/sparkdata-mcp/` · `https://github.com/sparkdata-cn/sparkdata-mcp`
- Open-source local-first AI quant workbench (SparkData Studio): `https://github.com/sparkdata-cn/sparkdata-studio`

Compatibility scripts under `scripts/` strictly forward to the installed official CLI and never store credentials or issue standalone HTTP requests.

> Note: This skill covers read-only market data integration and engineering workflows only. Sample symbols and code are for technical demonstration and do not constitute investment advice.
