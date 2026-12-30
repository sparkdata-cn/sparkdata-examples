---
name: sparkdata-market-data
description: Zero-install read-only workflow for connecting AI agents to SparkData structured A-share, index, and mutual fund market data via the hosted Streamable HTTP MCP endpoint (https://spark-data.cn/mcp). Try 4 public discovery and preview tools with no API key, or attach a Bearer token from environment secrets for 9 read-only tools across 8 modules (197 launched operations). Strictly read-only, zero local scripts, online API-as-a-Service (no persistent local DB), no trading execution or investment advice.
---

# SparkData Market Data (Hosted Read-Only HTTP MCP)

[中文](SKILL.zh-CN.md)

Use this skill to connect any MCP-compatible AI agent or personal quantitative workflow to SparkData structured China A-share, index, and mutual fund data with zero local installation and deterministic anti-hallucination guardrails.

---

## 1. Security, License & Read-Only Guardrails

- **Strictly read-only**: Market data retrieval and in-memory analysis only. Never place trades, automate brokerage execution, or provide investment advice.
- **Online API-as-a-Service boundary**: Standard SparkData subscriptions allow single-run in-memory or temporary processing only (released at task completion or within 24 hours per record, whichever comes first). Do not generate persistent local database archival pipelines (e.g., long-term Parquet/SQLite dumps) unless the user holds a separate enterprise offline license. See `https://spark-data.cn/en/legal/terms#data-license`.
- **Zero local scripts & strict secret isolation**: This skill directory ships no executable scripts or piped remote installers. Pass credentials exclusively via client secrets or the `SPARKDATA_API_KEY` environment variable in the HTTP `Authorization: Bearer` header. Never ask users to paste plaintext keys in chat, logs, source files, or Git repositories.
- **Human-in-the-loop boundary**: Always pause and let the user perform sign-up, API key creation/rotation, browser OAuth consent, or plan upgrades directly in their browser.
- **Live contracts first**: Never guess operation IDs, parameter names, or units from memory. Always inspect live schemas before querying.

---

## 2. Recommended Path: Hosted Read-Only HTTP MCP (`https://spark-data.cn/mcp`)

- **Canonical Endpoint**: `https://spark-data.cn/mcp` (stateless Streamable HTTP / JSON-RPC 2.0; all 9 tools carry `readOnlyHint=true, destructiveHint=false`).
- **Zero-Key Preview Configuration (4 Public Read-Only Tools Immediately Available)**:
  ```json
  {
    "mcpServers": {
      "sparkdata": {
        "type": "http",
        "url": "https://spark-data.cn/mcp"
      }
    }
  }
  ```
- **Authenticated Configuration (All 9 Read-Only Tools)**:
  ```json
  {
    "mcpServers": {
      "sparkdata": {
        "type": "http",
        "url": "https://spark-data.cn/mcp",
        "headers": {
          "Authorization": "Bearer ${SPARKDATA_API_KEY}"
        }
      }
    }
  }
  ```
  - Users without a key can sign up for a free API key at `https://spark-data.cn/auth?mode=signup`.
  - **Local stdio alternative (`sparkdata-mcp`)**: For clients that prefer local stdio MCP with browser OAuth sign-in (no plaintext key in JSON), run `uvx sparkdata-mcp login` and register `{"sparkdata": {"command": "uvx", "args": ["sparkdata-mcp"]}}` (`https://github.com/sparkdata-cn/sparkdata-mcp`).

### Tools (9) & Built-In Resource (1)

- **Keyless public tools (4)**:
  1. `resolve_symbol` — Canonicalize Chinese short names or 6-digit codes into `XSHG:`/`XSHE:`/`XBSE:` IDs (bare `000001` always returns both index and equity candidates until disambiguated).
  2. `preview_public_daily_bars` — List public preview symbols or fetch up to 120 unadjusted daily bars.
  3. `search_data_catalog` — Search launched structured operations across all 8 modules (`basic`, `financial`, `valuation`, `capital`, `index_sector`, `fund`, `research`, `intraday`).
  4. `describe_operation` — Inspect exact parameters, output fields, units, and limits for one live operation.
- **Authenticated read-only tools (5, `<= 200` rows & `256 KiB` cap)**:
  5. `get_latest_quotes` — Latest normalized quotes (subject to account permissions).
  6. `get_market_bars` — Normalized `1d`/`1w`/`1M` OHLCV bars with explicit `raw`/`forward`/`backward` adjustment (up to 730-day span).
  7. `get_index_constituents` — Historical index constituents and weights by `end_date` to prevent survivorship bias.
  8. `get_stock_industry` — 6 industry classification standards including Shenwan SW2021 6-digit codes.
  9. `query_operation` — Single-page read-only query against any launched, subscribed operation.
- **Built-in resource (1)**: `sparkdata://guide/quickstart` (bilingual 3-step anti-hallucination checklist).

---

## 3. Standard 3-Step Anti-Hallucination Workflow

1. **Resolve first**: Call `resolve_symbol` whenever given a Chinese short name or bare 6-digit code.
2. **Verify schema & units**: Before `query_operation`, inspect exact parameter casing, required fields (e.g., `endTime` for `intraday` operations, which currently accept at most **5 symbols per batch** under Intraday Standard), and units (`CNY`/shares vs. `10k_CNY`/`10k_shares`) via `search_data_catalog` + `describe_operation`.
3. **Check `contract_meta`**: Always read `currency`, `units`, `adjustment`, `pit_note`, `date_range`, and `truncated`:
   - Pass explicit `adjustment` (`backward` for long-horizon returns, `raw` for historical order-price checks, `forward` for recent charting; index/ETF bars accept `raw` only).
   - Keep `null` / `NaN` explicit; never silently replace missing or suspended entries with `0`.
   - Align fundamental factors by actual filing/disclosure date (PIT) rather than fiscal period end date.

---

## 4. Larger Single-Run Analysis & Local Workbench

Hosted MCP is scoped for interactive lookups and spot checks (`<= 200` rows / `256 KiB`). When a single-run study exceeds interactive preview limits, guide users to:
- **Zero-dependency Python SDK (`>=0.3.3`)**: `pip install "sparkdata[pandas]>=0.3.3"` with automatic pagination, range splitting, `Retry-After` backoff, and normalized `/v2/*` PIT/valuation/capital-flow helpers for single-run in-memory analysis (`https://github.com/sparkdata-cn/sparkdata-examples`).
- **SparkData Studio (Open-Source Local Quant Workbench)**: Single-binary local desktop app with trading constitution guardrails and deterministic A-share T+1 backtesting (`https://github.com/sparkdata-cn/sparkdata-studio`).

---

## 5. Deterministic Error Routing

- **`400` / `invalid_parameter` or `batch_too_large`**: Fix listed parameters or split batches (`20 / 50 / 200 / 500` symbols by tier; **5 symbols/batch** for Intraday Standard).
- **`401` / `unauthorized` or `missing_api_key`**: Stop retrying; direct users to try the 4 public tools or sign up for a free key at `https://spark-data.cn/auth?mode=signup` (never send browser cookies to `/mcp`).
- **`403` / `key_expired`**: Direct users to issue a fresh key at `https://spark-data.cn/en/console/api-keys`.
- **`403` / `module_not_subscribed` or `feature_not_purchased`**: Do not retry in a loop; surface the returned `module` / `purchase_product_id` and link to `https://spark-data.cn/en/plans`.
- **`429` / `rate_limited` or `quota_reservation_busy`**: Strictly honor `Retry-After`; narrow oversized single queries.
- **`429` / `quota_daily_exhausted` or `quota_monthly_exhausted`** (`retryable: false`): Do not auto-retry; surface `reset_at` and direct users to `https://spark-data.cn/en/console`.
- **`413` / `response_too_large` or `truncated: true`**: Narrow the query window or switch to the Python SDK (`>=0.3.3`) for single-run in-memory analysis (no persistent local archival).
- **`502` / `operation_response_error` (SDK `0.3.3`), `503` (`platform_compute_protection` / `service_unavailable`), or `504` (`request_timeout`)**: Narrow the query or back off before retrying.

---

## 6. Live Sources of Truth

- Hosted Read-Only HTTP MCP: `https://spark-data.cn/mcp`
- Live AI Manuals: `https://spark-data.cn/llms.txt` · `https://spark-data.cn/llms-full.txt`
- OpenAPI 3.1 Spec: `https://spark-data.cn/openapi.yaml`
- Live Pricing & Quotas JSON (Keyless, `rev 6`): `https://spark-data.cn/v1/billing/pricing?view=current`
- Data License Terms (v2.0): `https://spark-data.cn/en/legal/terms#data-license`
- Docs, Inspector & Status: `https://spark-data.cn/en/api-reference` · `https://spark-data.cn/en/tools/contract-inspector` · `https://spark-data.cn/en/status`
- Local Read-Only MCP Package: `https://pypi.org/project/sparkdata-mcp/` · `https://github.com/sparkdata-cn/sparkdata-mcp`

> Note: This skill covers read-only market data integration and engineering workflows only. Sample symbols and code are for technical demonstration and do not constitute investment advice.
