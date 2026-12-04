# SparkData Examples & AI Agent Quickstart

[中文文档](README.zh-CN.md)

Runnable Python examples, local DuckDB / Parquet / SQLite data pipelines, and lightweight CLI Agent Skill templates for the **[SparkData](https://spark-data.cn)** market & financial data API (PyPI package: [`sparkdata`](https://pypi.org/project/sparkdata/)).

> **100% client-side examples & tooling only** — MIT licensed, zero hardcoded secrets, ready for Python quant research and AI coding agents (Claude, ChatGPT, DeepSeek, Cursor, Codex, OpenClaw).

---

## Key Engineering Highlights

- **Zero-dependency Python SDK**: `pip install sparkdata` uses only the Python 3.10+ standard library; install `pip install "sparkdata[pandas]"` for typed `pandas.DataFrame` output.
- **10-second preview without an API key**: call `client.public_daily_bars("XSHG:000001")` immediately with weak `ETag` / `304 Not Modified` support.
- **Structured A-share & fund market data**: **197 launched structured operations across 8 modules** (`basic`, `financial`, `valuation`, `capital`, `index_sector`, `fund`, `research`, `intraday`), covering daily/adjusted OHLCV bars, point-in-time (PIT) financial statements & disclosure dates, historical index constituents & weights, industry classifications, capital flows, fund holdings, and sell-side consensus & ratings.
- **Strict backtest data hygiene**:
  - Explicit adjustment mode (`raw` / `forward` / `backward`) echoed back on every bar record.
  - Missing values strictly preserved as `null` / `NaN` — never coerced to `0`.
  - RFC 9457 typed exception hierarchy (`AuthenticationError`, `FeatureNotPurchasedError`, `QuotaExceededError`, `RateLimitError`) with automatic HTTP `Retry-After` backoff.
- **AI-Agent-native contracts**: machine-readable handbooks at [`/llms.txt`](https://spark-data.cn/llms.txt), [`/llms-full.txt`](https://spark-data.cn/llms-full.txt), and [`/openapi.yaml`](https://spark-data.cn/openapi.yaml), plus official CLI (`sparkdata-cli`).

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
python examples/sync_parquet_duckdb.py
```

---

## Repository Contents

| Path | Description | API Key Needed? |
| --- | --- | --- |
| [`examples/quickstart_free.py`](examples/quickstart_free.py) | Anonymous preview of public instruments & daily bars (`ETag` support) | No |
| [`examples/quickstart_bars.py`](examples/quickstart_bars.py) | Multi-symbol authenticated bars with typed RFC 9457 exception handling | Yes |
| [`examples/sync_parquet_duckdb.py`](examples/sync_parquet_duckdb.py) | Explicit backward-adjusted (`hfq`) Parquet export + DuckDB zero-copy SQL summary | Yes |
| [`examples/sync_sqlite.py`](examples/sync_sqlite.py) | Idempotent incremental daily bar sync to SQLite with `NULL` preservation | Yes |
| [`examples/catalog_and_adjustment_check.py`](examples/catalog_and_adjustment_check.py) | Live catalog discovery + explicit `raw` vs `backward` adjustment & `NaN` verification | Part 1: No / Part 2: Yes |
| [`agent-skill/sparkdata-market-data/`](agent-skill/sparkdata-market-data/SKILL.md) | Lightweight Agent Skill & CLI wrapper scripts for Claude / Codex / OpenClaw | Uses `sparkdata-cli login` |

---

## Official CLI & AI Agent Skill Setup

Install the standalone CLI (`sparkdata-cli`):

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

Verify authentication and inspect live commands without making billable queries:

```sh
sparkdata-cli login
sparkdata-cli auth status --check --format json
sparkdata-cli --help
sparkdata-cli help bars --format json
```

To use the lightweight Agent Skill in skill-capable AI assistants, copy `agent-skill/sparkdata-market-data/` into your agent's skills directory and invoke `$sparkdata-market-data`. The Skill verifies the CLI binary and delegates all parameter schemas to live `sparkdata-cli describe` and `https://spark-data.cn/llms.txt`.

---

## Machine-Readable Endpoints & Documentation

| Resource | URL |
| --- | --- |
| Website | https://spark-data.cn |
| PyPI Python SDK | https://pypi.org/project/sparkdata/ |
| LLM Handbook (Compact) | https://spark-data.cn/llms.txt |
| LLM Full Capability Index (8 modules / 197 operations) | https://spark-data.cn/llms-full.txt |
| OpenAPI 3.1 Specification | https://spark-data.cn/openapi.yaml |
| API Reference | https://spark-data.cn/en/api-reference |
| Data Catalog | https://spark-data.cn/en/data |
| Live Pricing & Rate Limits API | https://spark-data.cn/v1/billing/pricing |

---

> Note: This repository contains client-side examples and CLI setup tooling only. Example symbols and code snippets are for technical demonstration and do not constitute investment advice.
