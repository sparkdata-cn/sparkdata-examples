# SparkData 示例仓库与 AI Agent 快速接入指南

[English](README.md)

面向 **[SparkData](https://spark-data.cn)** 结构化市场与财务数据 API（PyPI 官方包：[`sparkdata`](https://pypi.org/project/sparkdata/)）的开箱即用 Python 示例脚本、DuckDB / Parquet / SQLite 本地同步模板及官方只读市场数据 Agent Skill。

> **本仓库仅包含客户端示例代码、官方只读 Agent Skill 与 CLI 转发脚本**（MIT 协议，不含后端业务代码与硬编码密钥），可直接用于 Python 量化研究，并兼容支持标准 `SKILL.md` 或 HTTP / Python / CLI 调用的主流大模型与智能体（Claude Code、Cursor、Antigravity、OpenClaw、Codex、Windsurf、Cline、WorkBuddy、DeepSeek、ChatGPT、Gemini、千问、豆包等）。

---

## 核心工程特性

- **零依赖官方 Python SDK**：`pip install sparkdata`（当前推荐 `>=0.3.0`）仅依赖 Python 3.10+ 标准库；需要 `DataFrame` 输出时安装 `pip install "sparkdata[pandas]"`。
- **免 API Key 10 秒体验**：零注册直接运行 `client.resolve_symbol("贵州茅台")` 与 `client.public_daily_bars("XSHG:000001")`，支持弱 `ETag` 与 `304 Not Modified`。
- **结构化 A 股、指数与基金数据**：已上线 **8 大模块、197 个结构化接口**（`basic`、`financial`、`valuation`、`capital`、`index_sector`、`fund`、`research`、`intraday`），并新增 **`v0.3.0` `/v2/*` 规范化语义层**（`normalized_capital_flow`、`normalized_valuation`、`normalized_financial_pit`），统一返回 `XSHG:600519` 规范代码、`snake_case` 字段与人民币元 / 股标准单位。
- **严谨的回测数据规范**：
  - 显式指定复权口径（`raw` / `forward` / `backward`），每条记录均回传实际应用的 `adjustment` 字段；免登录即可在 [复权口径与数据契约核验台](https://spark-data.cn/tools/contract-inspector) 在线核验；
  - 缺失值严格保留为 `null` / `NaN`，绝不静默填 `0`；
  - 基于 RFC 9457 的细粒度异常子类（`AuthenticationError`、`FeatureNotPurchasedError`、`QuotaExceededError`、`RateLimitError`），内置 `Retry-After` 退避重试。
- **面向 AI Agent 的机器可读契约、官方只读 Skill 与 MCP**：直接提供 [`/llms.txt`](https://spark-data.cn/llms.txt)、[`/llms-full.txt`](https://spark-data.cn/llms-full.txt)、[`/openapi.yaml`](https://spark-data.cn/openapi.yaml)、官方只读 `SKILL.md`、[`sparkdata-mcp`](https://pypi.org/project/sparkdata-mcp/) 服务与独立 `sparkdata-cli`。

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
python examples/normalized_v2_quickstart.py
python examples/sync_parquet_duckdb.py
```

`sparkdata>=0.3.0` 新增的 `/v2/*` 规范化语义层示例（统一 `XSHG:600519` 规范代码、`snake_case` 字段、人民币元/股单位，停牌伪零自动清洗为 `NaN`）：

```python
from sparkdata import SparkData

with SparkData() as client:
    flows = client.normalized_capital_flow(["XSHG:600519"], "2025-11-01", "2025-12-31", scope="stock", as_df=True)
    valuation = client.normalized_valuation(["XSHG:600519"], "2025-11-01", "2025-12-31", as_df=True)
    pit_fin = client.normalized_financial_pit(
        ["XSHG:600519"], start="2024-01-01", end="2025-12-31", view="first_announced", as_of="2026-04-30", as_df=True
    )
```

免登录在线核验规范代码消歧、复权支持矩阵与单位契约：[spark-data.cn/tools/contract-inspector](https://spark-data.cn/tools/contract-inspector)。

---

## 仓库目录一览

| 路径 | 用途说明 | 是否需要 API Key |
| --- | --- | --- |
| [`examples/quickstart_free.py`](examples/quickstart_free.py) | 免注册证券代码消歧（`resolve_symbol`）与上证指数公开日线试跑（含 `ETag`） | 否 |
| [`examples/quickstart_bars.py`](examples/quickstart_bars.py) | 带 Key 批量拉取多标的日线与 RFC 9457 细粒度异常处理 | 是 |
| [`examples/normalized_v2_quickstart.py`](examples/normalized_v2_quickstart.py) | `v0.3.0` 一步证券消歧 + `/v2/*` 规范化资金流、每日估值与 PIT 财报摘要示例（统一元/股，停牌伪零清洗为 `NaN`） | 第 1 段否 / 第 2 段是 |
| [`examples/sync_parquet_duckdb.py`](examples/sync_parquet_duckdb.py) | 显式后复权（`backward`）导出 Parquet + DuckDB 零拷贝统计查询 | 是 |
| [`examples/sync_sqlite.py`](examples/sync_sqlite.py) | 幂等增量同步日线至 SQLite（严格保留 `NULL`，不填 `0`） | 是 |
| [`examples/catalog_and_adjustment_check.py`](examples/catalog_and_adjustment_check.py) | 动态检索开放目录 + 实测 `raw` / `backward` 复权回传与空值保留 | 第 1 段否 / 第 2 段是 |
| [`agent-skill/sparkdata-market-data/`](agent-skill/sparkdata-market-data/SKILL.zh-CN.md) | 官方只读市场数据 Agent Skill（覆盖免 Key 试跑、Python SDK、独立 CLI、动态契约自发现、回测排坑与 RFC 9457 错误分流）及 CLI 转发脚本 | 试跑否 / 全量按需 |

---

## 官方只读 MCP 服务（`sparkdata-mcp`）快速接入

如果你希望在支持 MCP 协议的 AI 客户端（如 Claude Code、Cursor、Windsurf、Cline 等）中**零代码直连** SparkData，可直接使用官方开源只读 MCP 服务包 **[`sparkdata-mcp`](https://pypi.org/project/sparkdata-mcp/)**（Apache-2.0，源码仓库：[github.com/sparkdata-cn/sparkdata-mcp](https://github.com/sparkdata-cn/sparkdata-mcp)），内置 **9 个只读市场数据工具**与 1 份快速上手资源，并默认支持官网 OAuth 授权（无需在配置文件里保存明文 API Key）：

### 方式一：官网 OAuth 免明文登录（推荐）

1. 在终端完成一次官网授权登录（也支持先 `pip install sparkdata-mcp` 再运行 `python -m sparkdata_mcp login`）：

```bash
uvx sparkdata-mcp login
```

2. 在客户端 `mcpServers` 配置中加入：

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

### 方式二：通过环境变量鉴权（无浏览器/容器环境备选）

在 `mcpServers.sparkdata` 中补充 `env.SPARKDATA_API_KEY` 即可自动沿用当前账户已生效的模块与速率档位；更多选项（`--no-browser`、`auth status --check` 等）见 [`sparkdata-mcp`](https://github.com/sparkdata-cn/sparkdata-mcp) 仓库与首页可视化配置面板 [spark-data.cn/#integrations](https://spark-data.cn/#integrations)。

---

## 官方只读 AI Agent Skill 与开放兼容安装指引

`agent-skill/sparkdata-market-data/` 遵循标准 `SKILL.md`（YAML Frontmatter + Markdown）开放格式，面向支持本地技能目录或标准 Python / HTTP / CLI 调用的主流大模型、Coding Agent 与自定义智能体工作流（如 Claude Code、Cursor、Antigravity、OpenClaw、Codex、Windsurf、Cline、WorkBuddy 等）。

### 1. 手动复制到本地技能目录（常见路径参考）

将 `agent-skill/sparkdata-market-data/` 整个目录复制到所用工具对应的技能目录，即可按智能体习惯触发 `sparkdata-market-data`：

| 常见智能体 / 编辑器 | 参考技能目录路径 |
| --- | --- |
| Claude Code | `.claude/skills/sparkdata-market-data/` |
| Cursor | `.cursor/skills/sparkdata-market-data/` |
| Antigravity / Codex / 通用项目级目录 | `.agents/skills/sparkdata-market-data/` |
| WorkBuddy | `~/.workbuddy/skills/sparkdata-market-data/` |
| OpenClaw 及常见本地工作流 | `skills/sparkdata-market-data/` |

> **开放兼容说明**：其他兼容 Agent Skills 开放标准的智能体或自研工作流直接加载 `agent-skill/sparkdata-market-data/` 目录即可生效；无本地 Skill 加载机制的对话模型或智能体平台，直接读取 `https://spark-data.cn/llms.txt` 并调用标准 HTTP / Python SDK 同样可用。

Skill 本身严格只读、不硬编码过时参数表，实时接口参数契约统一通过公开目录接口、`sparkdata-cli describe` 与 `https://spark-data.cn/llms.txt` 动态获取。

---

## 官方安装器说明（独立 CLI vs 完整安装）

官方提供两套经 SHA-256 完整性校验的安装脚本，可按场景选用（均不自动执行 `sudo`）：

### 方式 A：独立 CLI 安装器（仅安装 `sparkdata-cli` 二进制并配置 `PATH`）

适合已手动从本仓库加载 `SKILL.md`，或仅在终端 / Shell 脚本中使用独立 CLI 的开发者：

**macOS / Linux**
```sh
curl -fsSL https://spark-data.cn/install-cli.sh | sh
```

**Windows PowerShell**
```powershell
irm https://spark-data.cn/install-cli.ps1 | iex
```

### 方式 B：完整安装器（一站式安装 `sparkdata-cli` + 官方 Agent Skill）

适合希望自动下载并安装 `sparkdata-cli` 及官方 Skill 到常见本地智能体目录的开发者：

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

### CLI 登录与零计费验活

```sh
sparkdata-cli login
sparkdata-cli auth status --check --format json
sparkdata-cli --help
sparkdata-cli help bars --format json
```

---

## 开源个人 AI 量化工作台：SparkData Studio

如果你希望在独立脚本之外，直接使用一套本地优先的可视化个人 AI 投研、策略沙箱与 A 股/ETF 真实回测工作台，可以参考官方开源项目 **[SparkData Studio](https://github.com/sparkdata-cn/sparkdata-studio)**（Apache-2.0，Rust + Flutter Web + Python AST 沙箱）：

- **本地单二进制运行（`127.0.0.1:8787`）**：在 [GitHub Releases](https://github.com/sparkdata-cn/sparkdata-studio/releases) 提供 Windows / macOS / Linux 预编译包，策略代码、交易复盘与 API Key 均保留在本地。
- **AI 策略共创与静态 AST 安全沙箱**：支持自带大模型 API Key（BYOK）将交易想法沉淀为确定性 Python 策略代码，运行前自动经过静态 AST 安全校验。
- **贴近真实规则的 A 股与 ETF 本地回测**：内置 A 股交易约束（T+1、100 股整手、10%/20% 涨跌停限制、双边费率/滑点与样本外验证），可直接对接 SparkData 历史行情数据。
- **合规优先的信号与模拟交接**：支持本地模拟盘、结构化信号 Webhook，以及带风控熔断阀与人工确认开关的 QMT / Ptrade 策略模板导出。

---

## 在线文档与机器可读入口

| 入口 | 地址 |
| --- | --- |
| 官方网站 | https://spark-data.cn |
| PyPI Python SDK（`sparkdata`） | https://pypi.org/project/sparkdata/ |
| 官方只读 MCP 服务（`sparkdata-mcp`） | [PyPI](https://pypi.org/project/sparkdata-mcp/) · [GitHub](https://github.com/sparkdata-cn/sparkdata-mcp) |
| 开源个人 AI 量化工作台（SparkData Studio） | https://github.com/sparkdata-cn/sparkdata-studio |
| A 股复权口径与数据契约核验台（免登录） | https://spark-data.cn/tools/contract-inspector |
| 服务状态与数据时效 | https://spark-data.cn/status |
| AI 接入手册（精简版） | https://spark-data.cn/llms.txt |
| AI 完整能力索引（8 模块 / 197 接口） | https://spark-data.cn/llms-full.txt |
| OpenAPI 3.1 契约 | https://spark-data.cn/openapi.yaml |
| API 在线文档 | https://spark-data.cn/api-reference |
| 数据目录 | https://spark-data.cn/data |
| 量化接入与选型指南 | https://spark-data.cn/guides |
| 实时计费与限额接口（当前精简视图） | https://spark-data.cn/v1/billing/pricing?view=current |

---

> 说明：本仓库仅包含客户端开发示例、只读 Agent Skill 与 CLI 配置工具，示例代码与标的仅作技术演示，不构成投资建议。
