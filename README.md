# SparkData Examples & AI Agent Quickstart

[中文文档](README.zh-CN.md)

Runnable Python examples, local DuckDB / Parquet / SQLite data pipelines, and the official read-only market data Agent Skill for the **[SparkData](https://spark-data.cn)** structured market & financial data API (PyPI package: [`sparkdata`](https://pypi.org/project/sparkdata/)).

> **Client-side examples, official read-only Agent Skill & CLI wrappers only** — MIT licensed, zero hardcoded secrets, ready for Python quant research and compatible with mainstream LLMs, coding agents, and custom agent workflows supporting standard `SKILL.md` or HTTP / Python / CLI calls (Claude Code, Cursor, Antigravity, OpenClaw, Codex, Windsurf, Cline, WorkBuddy, DeepSeek, ChatGPT, Gemini, Qwen, Doubao & more).

---

## Key Engineering Highlights

- **Zero-dependency Python SDK**: `pip install sparkdata` (`>=0.3.0` recommended) uses only the Python 3.10+ standard library; install `pip install "sparkdata[pandas]"` for typed `pandas.DataFrame` output.
- **10-second preview without an API key**: call `client.resolve_symbol("贵州茅台")` and `client.public_daily_bars("XSHG:000001")` immediately with weak `ETag` / `304 Not Modified` support.
- **Structured A-share, index & fund market data**: **197 launched structured operations across 8 modules** (`basic`, `financial`, `valuation`, `capital`, `index_sector`, `fund`, `research`, `intraday`), plus **v0.3.0 `/v2/*` normalized semantic helpers** (`normalized_capital_flow`, `normalized_valuation`, `normalized_financial_pit`) returning canonical `XSHG:600519` IDs, `snake_case` columns, and unified CNY yuan / share units.
- **Strict backtest data hygiene**:
  - Explicit adjustment mode (`raw` / `forward` / `backward`) echoed back on every bar record; inspect rules online via the keyless [Contract Inspector](https://spark-data.cn/en/tools/contract-inspector).
  - Missing values strictly preserved as `null` / `NaN` — never coerced to `0`.
  - RFC 9457 typed exception hierarchy (`AuthenticationError`, `FeatureNotPurchasedError`, `QuotaExceededError`, `RateLimitError`) with automatic HTTP `Retry-After` backoff.
- **AI-Agent-native contracts, Hosted HTTP MCP & official read-only Skill**: zero-install Streamable HTTP MCP at [`https://spark-data.cn/mcp`](https://spark-data.cn/mcp) (4 keyless public tools + all 9 read-only tools with Bearer auth), machine-readable handbooks at [`/llms.txt`](https://spark-data.cn/llms.txt), [`/llms-full.txt`](https://spark-data.cn/llms-full.txt), and [`/openapi.yaml`](https://spark-data.cn/openapi.yaml), one-command Skill installation via `npx skills add sparkdata-cn/sparkdata-examples --skill sparkdata-market-data`, local [`sparkdata-mcp`](https://pypi.org/project/sparkdata-mcp/) stdio package, and standalone `sparkdata-cli`.

---

## Quick Start (10 Seconds, No API Key Required)

```bash
pip install sparkdata
python examples/quickstart_free.py
```

Or run inline:

```python
from sparkdata import SparkData

with SparkData() as client:
    preview = client.public_daily_bars("XSHG:000001")
    print("Bars fetched:", len(preview["bars"]), "| Latest:", preview["bars"][-1])
```

For full-market authenticated queries, create an API key in the [SparkData Console](https://spark-data.cn/en/console/api-keys) and export it as an environment variable (never hardcode credentials):

```bash
export SPARKDATA_API_KEY="your_api_key"
pip install -r requirements.txt
python examples/normalized_v2_quickstart.py
python examples/sync_parquet_duckdb.py
```

Normalized `/v2/*` semantic helpers introduced in `sparkdata>=0.3.0` (canonical `XSHG:600519` IDs, `snake_case` columns, unified CNY yuan / share units, and suspension pseudo-zeros cleaned to `NaN`):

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
| [`examples/quickstart_bars.py`](examples/quickstart_bars.py) | Multi-symbol authenticated bars with typed RFC 9457 exception handling | Yes |
| [`examples/normalized_v2_quickstart.py`](examples/normalized_v2_quickstart.py) | `v0.3.0` one-step symbol disambiguation + normalized `/v2/*` capital flow, valuation & PIT financial helpers (`CNY` / `shares`, `NaN` preserved) | Part 1: No / Part 2: Yes |
| [`examples/sync_parquet_duckdb.py`](examples/sync_parquet_duckdb.py) | Explicit backward-adjusted (`backward`) Parquet export + DuckDB zero-copy SQL summary | Yes |
| [`examples/sync_sqlite.py`](examples/sync_sqlite.py) | Idempotent incremental daily bar sync to SQLite with `NULL` preservation | Yes |
| [`examples/catalog_and_adjustment_check.py`](examples/catalog_and_adjustment_check.py) | Live catalog discovery + explicit `raw` vs `backward` adjustment & `NaN` verification | Part 1: No / Part 2: Yes |
| [`skills/sparkdata-market-data/`](skills/sparkdata-market-data/SKILL.md) | Official zero-script read-only Agent Skill for hosted HTTP MCP (`https://spark-data.cn/mcp`), ready for `npx skills add` (`skills.sh` compatible) | Preview: No / Full: Optional |
| [`agent-skill/sparkdata-market-data/`](agent-skill/sparkdata-market-data/SKILL.md) | Legacy-compatible full Agent Skill (hosted HTTP MCP + local `sparkdata-mcp` + Python SDK + standalone CLI wrappers) | Preview: No / Full: Optional |

---

## Official Read-Only MCP Quick Setup

Connect any MCP-compatible AI client directly to SparkData without writing glue scripts. All **9 read-only tools** (`readOnlyHint=true, destructiveHint=false`) plus the built-in `sparkdata://guide/quickstart` resource are available via the hosted endpoint or the local stdio package:

### Option 1: Hosted Read-Only HTTP MCP (Recommended · Zero Install · Keyless Preview)

Point your MCP client directly to **`https://spark-data.cn/mcp`** (stateless Streamable HTTP / JSON-RPC 2.0, `<= 200` rows & `256 KiB` response safety cap):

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

See the interactive snippet generator at [spark-data.cn/en#integrations](https://spark-data.cn/en#integrations) for one-click Agent prompts and `--no-browser` / `auth status --check` flags.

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
- **Realistic A-share & ETF local backtesting**: built-in China A-share rules (T+1, 100-share lots, 10%/20% price-limit guards, bilateral fees/slippage, and walk-forward checks) powered directly by SparkData historical data.
- **Compliance-first execution handoff**: local paper trading, structured signal webhooks, and guarded QMT / Ptrade script templates with explicit risk guardrails and manual confirmation switches.

---

## Machine-Readable Endpoints & Documentation

| Resource | URL |
| --- | --- |
| Website | https://spark-data.cn |
| Hosted Read-Only HTTP MCP (Zero Install) | https://spark-data.cn/mcp |
| PyPI Python SDK (`sparkdata`) | https://pypi.org/project/sparkdata/ |
| Local Read-Only MCP Package (`sparkdata-mcp`) | [PyPI](https://pypi.org/project/sparkdata-mcp/) · [GitHub](https://github.com/sparkdata-cn/sparkdata-mcp) |
| Open-Source Workbench (SparkData Studio) | https://github.com/sparkdata-cn/sparkdata-studio |
| Contract & Adjustment Inspector (Keyless Tool) | https://spark-data.cn/en/tools/contract-inspector |
| Service Status & Freshness Schedule | https://spark-data.cn/en/status |
| LLM Handbook (Compact) | https://spark-data.cn/llms.txt |
| LLM Full Capability Index (8 modules / 197 operations) | https://spark-data.cn/llms-full.txt |
| OpenAPI 3.1 Specification | https://spark-data.cn/openapi.yaml |
| API Reference | https://spark-data.cn/en/api-reference |
| Data Catalog | https://spark-data.cn/en/data |
| Guides & Selection Handbook | https://spark-data.cn/guides |
| Live Pricing & Rate Limits API (Current View) | https://spark-data.cn/v1/billing/pricing?view=current |

---

> Note: This repository contains client-side examples, read-only Agent Skill definitions, and CLI setup tooling only. Example symbols and code snippets are for technical demonstration and do not constitute investment advice.
