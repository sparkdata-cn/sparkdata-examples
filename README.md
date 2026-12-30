# SparkData Examples & AI Agent Quickstart

[中文文档](README.zh-CN.md)

Runnable Python examples, single-run in-memory DuckDB / SQLite analysis scripts, and the official read-only market data Agent Skill for the **[SparkData](https://spark-data.cn)** structured market & financial data API (PyPI package: [`sparkdata`](https://pypi.org/project/sparkdata/)).

> **Client-side examples, official read-only Agent Skill & CLI wrappers only** — MIT licensed, zero hardcoded secrets, designed for **online API-as-a-Service** quantitative research and compatible with mainstream LLMs, coding agents, and custom agent workflows supporting standard `SKILL.md` or HTTP / Python / CLI calls (Claude Code, Cursor, Antigravity, OpenClaw, Codex, Windsurf, Cline, WorkBuddy, DeepSeek, ChatGPT, Gemini, Qwen, Doubao & more).
>
> **Data license boundary**: Standard SparkData subscriptions grant on-demand online API access only. Temporary in-memory or task-scoped caching must be released upon task completion or within 24 hours per record, whichever comes first, and does not include persistent local database storage. See [Terms of Service v2.0, Article 5](https://spark-data.cn/en/legal/terms#data-license).

---

## Key Engineering Highlights

- **Zero-dependency Python SDK (`>=0.3.3` recommended)**: `pip install sparkdata` uses only the Python 3.10+ standard library; install `pip install "sparkdata[pandas]>=0.3.3"` for typed `pandas.DataFrame` output. SDK `0.3.3` standardizes client-side operation payload errors on `code="operation_response_error"`, aligns `/v2/fundamentals/financial-pit` liability & equity mappings, and stops retrying exhausted account quotas (`quota_daily_exhausted` / `quota_monthly_exhausted`).
- **10-second preview without an API key**: call `client.resolve_symbol("贵州茅台")` and `client.public_daily_bars("XSHG:000001")` immediately with weak `ETag` / `304 Not Modified` support.
- **Structured A-share, index & fund market data**: **197 launched structured operations across 8 modules** (`basic`, `financial`, `valuation`, `capital`, `index_sector`, `fund`, `research`, `intraday`), plus **`/v2/*` normalized semantic helpers** (`normalized_capital_flow`, `normalized_valuation`, `normalized_financial_pit`) returning canonical `XSHG:600519` IDs, `snake_case` columns, and unified CNY yuan / share units.
- **Strict backtest data hygiene**:
  - Explicit adjustment mode (`raw` / `forward` / `backward`) echoed back on every bar record; inspect rules online via the keyless [Contract Inspector](https://spark-data.cn/en/tools/contract-inspector).
  - Missing values strictly preserved as `null` / `NaN` — never coerced to `0`.
  - RFC 9457 typed exception hierarchy (`AuthenticationError`, `KeyExpiredError`, `FeatureNotPurchasedError`, `QuotaExceededError`, `RateLimitError`, `ServerError`) with automatic HTTP `Retry-After` backoff.
- **AI-Agent-native contracts, Hosted HTTP MCP & official read-only Skill**: zero-install Streamable HTTP MCP at [`https://spark-data.cn/mcp`](https://spark-data.cn/mcp) (4 keyless public tools + all 9 read-only tools with Bearer auth), registered in the Official MCP Registry (`io.github.sparkdata-cn/sparkdata-mcp`), DeepSeek Harness official plugin (`@sparkdata/dsh-plugin-market-data`), machine-readable handbooks at [`/llms.txt`](https://spark-data.cn/llms.txt), [`/llms-full.txt`](https://spark-data.cn/llms-full.txt), and [`/openapi.yaml`](https://spark-data.cn/openapi.yaml), one-command Skill installation via `npx skills add sparkdata-cn/sparkdata-examples --skill sparkdata-market-data`, local [`sparkdata-mcp`](https://pypi.org/project/sparkdata-mcp/) stdio package, and standalone `sparkdata-cli`.

---

## Quick Start (10 Seconds, No API Key Required)

```bash
pip install "sparkdata>=0.3.3"
python examples/quickstart_free.py
```

Or run inline:

```python
from sparkdata import SparkData

with SparkData() as client:
    preview = client.public_daily_bars("XSHG:000001")
    print("Bars fetched:", len(preview["bars"]), "| Latest:", preview["bars"][-1])
```

For full-market authenticated online queries, create an API key in the [SparkData Console](https://spark-data.cn/en/console/api-keys) and export it as an environment variable (never hardcode credentials):

```bash
export SPARKDATA_API_KEY="your_api_key"
pip install -r requirements.txt
python examples/normalized_v2_quickstart.py
python examples/in_memory_duckdb_analysis.py
```

Normalized `/v2/*` semantic helpers (canonical `XSHG:600519` IDs, `snake_case` columns, unified CNY yuan / share units, and suspension pseudo-zeros cleaned to `NaN`):

```python
from sparkdata import SparkData

with SparkData() as client:
    flows = client.normalized_capital_flow(["XSHG:600519"], "2025-11-01", "2025-12-31", scope="stock", as_df=True)
    valuation = client.normalized_valuation(["XSHG:600519"], "2025-11-01", "2025-12-31", as_df=True)
    pit_fin = client.normalized_financial_pit(
        ["XSHG:600519"], start="2024-01-01", end="2025-12-31", view="first_announced", as_of="2026-04-30", as_df=True
    )
```

Verify canonical symbol resolution, adjustment rules, and unit envelopes online without signing in at [spark-data.cn/en/tools/contract-inspector](https://spark-data.cn/en/tools/contract-inspector).

---

## Repository Contents

| Path | Description | API Key Needed? |
| --- | --- | --- |
| [`examples/quickstart_free.py`](examples/quickstart_free.py) | Anonymous symbol resolution (`resolve_symbol`) & public daily bars preview (`ETag` support) | No |
| [`examples/quickstart_bars.py`](examples/quickstart_bars.py) | Multi-symbol authenticated bars with typed RFC 9457 exception handling (`v0.3.3`) | Yes |
| [`examples/normalized_v2_quickstart.py`](examples/normalized_v2_quickstart.py) | One-step symbol disambiguation + normalized `/v2/*` capital flow, valuation & PIT financial helpers (`CNY` / `shares`, `NaN` preserved) | Part 1: No / Part 2: Yes |
| [`examples/in_memory_duckdb_analysis.py`](examples/in_memory_duckdb_analysis.py) | Single-run in-memory DuckDB SQL analysis on explicit backward-adjusted (`backward`) bars (zero disk writes) | Yes |
| [`examples/in_memory_sqlite_analysis.py`](examples/in_memory_sqlite_analysis.py) | Single-run in-memory SQLite aggregation preserving SQL `NULL` (zero `.sqlite` file written) | Yes |
| [`examples/catalog_and_adjustment_check.py`](examples/catalog_and_adjustment_check.py) | Live catalog discovery + explicit `raw` vs `backward` adjustment & `NaN` verification | Part 1: No / Part 2: Yes |
| [`skills/sparkdata-market-data/`](skills/sparkdata-market-data/SKILL.md) | Official zero-script read-only Agent Skill for hosted HTTP MCP (`https://spark-data.cn/mcp`), ready for `npx skills add` (`skills.sh` compatible) | Preview: No / Full: Optional |
| [`agent-skill/sparkdata-market-data/`](agent-skill/sparkdata-market-data/SKILL.md) | Legacy-compatible full Agent Skill (hosted HTTP MCP + local `sparkdata-mcp` + Python SDK + standalone CLI wrappers) | Preview: No / Full: Optional |

---

## Live Tiers, Quotas & Error Semantics (`Catalog Revision 6`)

Regular calls and Deep Compute Quota are metered separately, with manual renewal only. Always verify live pricing and limits via [`GET /v1/billing/pricing?view=current`](https://spark-data.cn/v1/billing/pricing?view=current):

- **Free (`¥0`, temporary trial)**: `basic` module · `20 RPM` · `20 symbols/batch` · `200/day` & `3,000/mo` regular calls · `30/mo` Deep Compute Quota.
- **Starter (`¥79/mo` or `¥790/yr`, `1×`)**: `basic`, `financial`, `index_sector` · `60 RPM` · `50 symbols/batch` · `1,000/day` & `10,000/mo` regular calls · `450/mo` Deep Compute Quota.
- **Pro (`¥199/mo` or `¥1,990/yr`, `2.5×`)**: adds `capital`, `valuation`, `fund` · `180 RPM` · `200 symbols/batch` · `4,000/day` & `40,000/mo` regular calls · `1,130/mo` Deep Compute Quota.
- **Flagship (`¥499/mo` or `¥4,990/yr`, `6.3×`)**: adds `research` · `500 RPM` · `500 symbols/batch` · `12,000/day` & `120,000/mo` regular calls · `2,850/mo` Deep Compute Quota.
- **Intraday Standard Add-on (`+¥99/mo` or `+¥990/yr`, active paid plan required)**: `intraday` module · `550 refreshes/mo` · `20 RPM` · **`5 symbols/batch`**.

Key RFC 9457 error handling notes (full table in [`/llms.txt`](https://spark-data.cn/llms.txt)):
- `400 invalid_parameter` / `batch_too_large`: fix parameters or split symbol batches (`20 / 50 / 200 / 500` regular; **`5 symbols/batch`** for Intraday Standard).
- `401 unauthorized` & `403 key_expired`: check `SPARKDATA_API_KEY` or rotate key at [`/console/api-keys`](https://spark-data.cn/en/console/api-keys).
- `403 module_not_subscribed` / `feature_not_purchased`: inspect `module` and `purchase_product_id`; do not retry in a loop.
- `429 rate_limited` / `quota_reservation_busy`: honor `Retry-After`; `429 quota_daily_exhausted` / `quota_monthly_exhausted` (`retryable: false`, includes `reset_at`) should not be retried until reset.
- `502 operation_response_error` (SDK `0.3.3` client-side error code) / `503 service_unavailable` / `504 request_timeout`: narrow the query or back off before retrying.

---

## Official Read-Only MCP Quick Setup

Connect any MCP-compatible AI client directly to SparkData without writing glue scripts. All **9 read-only tools** (`readOnlyHint=true, destructiveHint=false`) plus the built-in `sparkdata://guide/quickstart` resource are available via the hosted endpoint or the local stdio package:

### Option 1: Hosted Read-Only HTTP MCP (Recommended · Zero Install · Keyless Preview)

Point your MCP client directly to **`https://spark-data.cn/mcp`** (stateless Streamable HTTP / JSON-RPC 2.0, `<= 200` rows & `256 KiB` response safety cap; listed in the Official MCP Registry as `io.github.sparkdata-cn/sparkdata-mcp`):

- **Zero-Key Preview (4 Public Tools Ready Immediately)**: `resolve_symbol`, `preview_public_daily_bars`, `search_data_catalog`, `describe_operation`, plus `sparkdata://guide/quickstart`.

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

- **Full Read-Only Mode (All 9 Tools via Bearer Auth)**: unlocks `get_latest_quotes`, `get_market_bars`, `get_index_constituents`, `get_stock_industry`, and `query_operation` (get a free API key at [spark-data.cn/auth?mode=signup](https://spark-data.cn/auth?mode=signup); never paste plaintext keys into chat or Git):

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

### Option 2: Local Open-Source MCP Package (`sparkdata-mcp`, stdio + OAuth Alternative)

If you prefer a local stdio MCP server with one-click website OAuth sign-in (so no API key is needed in config files), use **[`sparkdata-mcp`](https://pypi.org/project/sparkdata-mcp/)** (Apache-2.0, source: [github.com/sparkdata-cn/sparkdata-mcp](https://github.com/sparkdata-cn/sparkdata-mcp)):

1. Authorize once from your terminal (or install via `pip install sparkdata-mcp` and run `python -m sparkdata_mcp login`):

```bash
uvx sparkdata-mcp login
```

2. Add the local stdio server entry to your client's `mcpServers` config (in headless/container environments, pass `env.SPARKDATA_API_KEY` instead):

```json
{
  "mcpServers": {
    "sparkdata": {
      "command": "uvx",
      "args": ["sparkdata-mcp"]
    }
  }
}
```

For DeepSeek Harness users, install the official read-only plugin directly via `dsh plugin add @sparkdata/dsh-plugin-market-data` ([npm](https://www.npmjs.com/package/@sparkdata/dsh-plugin-market-data) · [GitHub](https://github.com/sparkdata-cn/dsh-plugin-sparkdata)). See [spark-data.cn/en#integrations](https://spark-data.cn/en#integrations) for interactive snippets.

---

## Official Read-Only AI Agent Skill & Open Compatibility

This repository ships the standard `SKILL.md` (YAML frontmatter + Markdown) package under `skills/sparkdata-market-data/` (zero local scripts, hosted HTTP MCP) and keeps `agent-skill/sparkdata-market-data/` for backward compatibility with Python SDK and CLI wrappers.

### 1. One-Command Install (`skills.sh` Compatible · Recommended)

```bash
npx skills add sparkdata-cn/sparkdata-examples --skill sparkdata-market-data
```

### 2. Copy Manually to Your Local Agent Skills Directory

Copy `skills/sparkdata-market-data/` (hosted HTTP MCP, zero scripts) or `agent-skill/sparkdata-market-data/` (includes Python SDK & CLI compatibility wrappers) into your agent's skills folder and invoke `sparkdata-market-data`:

| Common Agent / Editor | Typical Skills Directory |
| --- | --- |
| Claude Code | `.claude/skills/sparkdata-market-data/` |
| Cursor | `.cursor/skills/sparkdata-market-data/` |
| Antigravity / Codex / Shared Project Skills | `.agents/skills/sparkdata-market-data/` |
| WorkBuddy | `~/.workbuddy/skills/sparkdata-market-data/` |
| OpenClaw & Common Local Workflows | `skills/sparkdata-market-data/` |

> **Open compatibility**: Other agents or custom workflows compatible with the open Agent Skills standard can load `agent-skill/sparkdata-market-data/` directly. Chat models or agent platforms without local skill loading work just as well by reading `https://spark-data.cn/llms.txt` and calling the standard HTTP API or Python SDK.

The Skill is strictly read-only and never hardcodes stale parameter tables—live operation schemas are delegated to the public catalog API, `sparkdata-cli describe`, and `https://spark-data.cn/llms.txt`.

---

## Official Installers (Standalone CLI vs Full Bundle)

Two SHA-256 checksum-verified official installers are available depending on your workflow (neither automatically runs `sudo`):

### Option A: Standalone CLI Installer (CLI Binary + `PATH` Setup Only)

Recommended if you already load `SKILL.md` from this repository or only need `sparkdata-cli` in shell workflows:

**macOS / Linux**
```sh
curl -fsSL https://spark-data.cn/install-cli.sh | sh
```

**Windows PowerShell**
```powershell
irm https://spark-data.cn/install-cli.ps1 | iex
```

### Option B: Full Bundle Installer (`sparkdata-cli` + Official Agent Skill)

Installs the `sparkdata-cli` binary and copies the official Agent Skill into common local agent skill directories in one step:

**macOS / Linux**
```sh
curl -fsSL https://spark-data.cn/install.sh | sh
export PATH="$HOME/.sparkdata/bin:$PATH"
```

**Windows PowerShell**
```powershell
irm https://spark-data.cn/install.ps1 | iex
$env:Path = "$HOME\.sparkdata\bin;$env:Path"
```

### Verify Authentication Without Billable Queries

```sh
sparkdata-cli login
sparkdata-cli auth status --check --format json
sparkdata-cli --help
sparkdata-cli help bars --format json
```

---

## Open-Source Personal AI Quant Workbench: SparkData Studio

If you want a complete, local-first visual workbench built on top of SparkData rather than wiring research pipelines from individual scripts, check out **[SparkData Studio](https://github.com/sparkdata-cn/sparkdata-studio)** (Apache-2.0, Rust + Flutter Web + Python AST Sandbox):

- **Local-first single binary (`127.0.0.1:8787`)**: prebuilt binaries for Windows, macOS, and Linux are available on [GitHub Releases](https://github.com/sparkdata-cn/sparkdata-studio/releases) — your strategies, trade journals, and API keys stay strictly on your own machine.
- **AI strategy co-creation with AST security guardrails**: connect your own LLM API keys (BYOK) to turn trading ideas into deterministic Python strategy code, verified by static AST security checks before execution.
- **Realistic A-share & ETF local backtesting**: built-in China A-share rules (T+1, 100-share lots, 10%/20% price-limit guards, bilateral fees/slippage, and walk-forward checks) powered directly by SparkData API data.
- **Compliance-first execution handoff**: local paper trading, structured signal webhooks, and guarded QMT / Ptrade script templates with explicit risk guardrails and manual confirmation switches.

---

## Machine-Readable Endpoints & Documentation

| Resource | URL |
| --- | --- |
| Website | https://spark-data.cn |
| Hosted Read-Only HTTP MCP (Zero Install) | https://spark-data.cn/mcp |
| Official MCP Registry Entry | https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.sparkdata-cn/sparkdata-mcp |
| PyPI Python SDK (`sparkdata`) | https://pypi.org/project/sparkdata/ |
| DeepSeek Harness Plugin (`@sparkdata/dsh-plugin-market-data`) | [npm](https://www.npmjs.com/package/@sparkdata/dsh-plugin-market-data) · [GitHub](https://github.com/sparkdata-cn/dsh-plugin-sparkdata) |
| Local Read-Only MCP Package (`sparkdata-mcp`) | [PyPI](https://pypi.org/project/sparkdata-mcp/) · [GitHub](https://github.com/sparkdata-cn/sparkdata-mcp) |
| Open-Source Workbench (SparkData Studio) | https://github.com/sparkdata-cn/sparkdata-studio |
| Contract & Adjustment Inspector (Keyless Tool) | https://spark-data.cn/en/tools/contract-inspector |
| Service Status & Freshness Schedule | https://spark-data.cn/en/status |
| Terms of Service v2.0 (Data License) | https://spark-data.cn/en/legal/terms#data-license |
| LLM Handbook (Compact) | https://spark-data.cn/llms.txt |
| LLM Full Capability Index (8 modules / 197 operations) | https://spark-data.cn/llms-full.txt |
| OpenAPI 3.1 Specification | https://spark-data.cn/openapi.yaml |
| API Reference | https://spark-data.cn/en/api-reference |
| Data Catalog | https://spark-data.cn/en/data |
| Guides & Selection Handbook | https://spark-data.cn/guides |
| Live Pricing & Rate Limits API (Current View) | https://spark-data.cn/v1/billing/pricing?view=current |

---

> Note: This repository contains client-side examples, read-only Agent Skill definitions, and CLI setup tooling only. Example symbols and code snippets are for technical demonstration and do not constitute investment advice.
