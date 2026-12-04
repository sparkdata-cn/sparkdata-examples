# SparkData 示例仓库与 AI Agent 快速接入指南

[English](README.md)

面向 **[SparkData](https://spark-data.cn)** 结构化市场与财务数据 API（PyPI 官方包：[`sparkdata`](https://pypi.org/project/sparkdata/)）的开箱即用 Python 示例脚本、DuckDB / Parquet / SQLite 本地同步模板及轻量 CLI Agent Skill。

> **本仓库仅包含客户端示例代码与 CLI 接入配置**（MIT 协议，不含任何后端业务代码与硬编码密钥），可直接用于 Python 量化研究与 Claude / DeepSeek / ChatGPT / Cursor / OpenClaw 等 AI 智能体工具链。

---

## 核心工程特性

- **零依赖官方 Python SDK**：`pip install sparkdata` 仅依赖 Python 3.10+ 标准库；需要 `DataFrame` 输出时安装 `pip install "sparkdata[pandas]"`。
- **免 API Key 10 秒体验**：零注册直接运行 `client.public_daily_bars("XSHG:000001")`，支持弱 `ETag` 与 `304 Not Modified`。
- **结构化 A 股、指数与基金数据**：已上线 **8 大模块、197 个结构化接口**（`basic`、`financial`、`valuation`、`capital`、`index_sector`、`fund`、`research`、`intraday`），涵盖日线及复权行情、财报与实际公告披露日（PIT）、历史指数成分股与权重、行业分类、资金流向、公募基金与 ETF 持仓、卖方一致预期与评级等维度，并持续扩容。
- **严谨的回测数据规范**：
  - 显式指定复权口径（`raw` / `forward` / `backward`），每条记录均回传实际应用的 `adjustment` 字段；
  - 缺失值严格保留为 `null` / `NaN`，绝不静默填 `0`；
  - 基于 RFC 9457 的细粒度异常子类（`AuthenticationError`、`FeatureNotPurchasedError`、`QuotaExceededError`、`RateLimitError`），内置 `Retry-After` 退避重试。
- **面向 AI Agent 的机器可读契约**：直接提供 [`/llms.txt`](https://spark-data.cn/llms.txt)、[`/llms-full.txt`](https://spark-data.cn/llms-full.txt)、[`/openapi.yaml`](https://spark-data.cn/openapi.yaml) 与官方 `sparkdata-cli`。

---

## 10 秒快速体验（无需 API Key）

```bash
pip install sparkdata
python examples/quickstart_free.py
```

如需查询全市场行情或同步本地数据，在 [SparkData 控制台](https://spark-data.cn/console/api-keys) 获取 API Key 并通过环境变量注入（切勿将密钥硬编码进代码或提交至 Git）：

```bash
export SPARKDATA_API_KEY="your_api_key"
pip install -r requirements.txt
python examples/sync_parquet_duckdb.py
```

---

## 仓库目录一览

| 路径 | 用途说明 | 是否需要 API Key |
| --- | --- | --- |
| [`examples/quickstart_free.py`](examples/quickstart_free.py) | 免注册拉取公开示例白名单与上证指数日线（含 `ETag`） | 否 |
| [`examples/quickstart_bars.py`](examples/quickstart_bars.py) | 带 Key 批量拉取多标的日线与 RFC 9457 细粒度异常处理 | 是 |
| [`examples/sync_parquet_duckdb.py`](examples/sync_parquet_duckdb.py) | 显式后复权（`backward`）导出 Parquet + DuckDB 零拷贝统计查询 | 是 |
| [`examples/sync_sqlite.py`](examples/sync_sqlite.py) | 幂等增量同步日线至 SQLite（严格保留 `NULL`，不填 `0`） | 是 |
| [`examples/catalog_and_adjustment_check.py`](examples/catalog_and_adjustment_check.py) | 动态检索开放目录 + 实测 `raw` / `backward` 复权回传与空值保留 | 第 1 段否 / 第 2 段是 |
| [`agent-skill/sparkdata-market-data/`](agent-skill/sparkdata-market-data/SKILL.zh-CN.md) | 面向 Claude / Codex / OpenClaw 的轻量 CLI 安装配置 Skill | 走 `sparkdata-cli login` |

---

## 官方 CLI 与 AI Agent Skill 配置

安装独立 CLI（`sparkdata-cli`）：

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

登录并零计费验证状态与命令帮助：

```sh
sparkdata-cli login
sparkdata-cli auth status --check --format json
sparkdata-cli --help
sparkdata-cli help bars --format json
```

在支持 Skill 的智能体中，将 `agent-skill/sparkdata-market-data/` 放入对应技能目录后调用 `$sparkdata-market-data` 即可。Skill 仅负责检查与配置官方 CLI，全部接口参数契约实时从 `sparkdata-cli describe` 与 `https://spark-data.cn/llms.txt` 获取。

---

## 在线文档与机器可读入口

| 入口 | 地址 |
| --- | --- |
| 官方网站 | https://spark-data.cn |
| PyPI Python SDK | https://pypi.org/project/sparkdata/ |
| AI 接入手册（精简版） | https://spark-data.cn/llms.txt |
| AI 全量能力索引（8 模块 / 197 接口） | https://spark-data.cn/llms-full.txt |
| OpenAPI 3.1 契约 | https://spark-data.cn/openapi.yaml |
| API 在线文档 | https://spark-data.cn/api-reference |
| 数据目录 | https://spark-data.cn/data |
| 实时计费与限额接口 | https://spark-data.cn/v1/billing/pricing |

---

> 说明：本仓库仅包含客户端开发示例与 CLI 配置工具，示例代码与标的仅作技术演示，不构成任何投资建议。
