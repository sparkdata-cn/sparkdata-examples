# SparkData 示例仓库与 AI Agent 快速接入指南

[English](README.md)

面向 **[SparkData](https://spark-data.cn)** 结构化市场与财务数据 API（PyPI 官方包：[`sparkdata`](https://pypi.org/project/sparkdata/)）的开箱即用 Python 在线分析脚本、纯内存 DuckDB / SQLite 演示示例及官方只读市场数据 Agent Skill。

> **本仓库仅包含客户端示例代码、官方只读 Agent Skill 与 CLI 转发脚本**（MIT 协议，不含后端业务代码与硬编码密钥），可直接用于 Python 在线量化研究，并兼容支持标准 `SKILL.md` 或 HTTP / Python / CLI 调用的主流大模型与智能体（Claude Code、Cursor、Antigravity、OpenClaw、Codex、Windsurf、Cline、WorkBuddy、DeepSeek、ChatGPT、Gemini、千问、豆包等）。
>
> **数据使用边界**：SparkData 标准订阅为在线按需 API 服务（Online API-as-a-Service），仅限有效订阅期内单次分析任务的短暂内存或临时处理（任务结束与单条数据满 24 小时二者较早者释放），不含本地持久化建库授权。详见[《用户协议（v2.0）》第 5 条](https://spark-data.cn/legal/terms#data-license)。

---

## 核心工程特性

- **零依赖官方 Python SDK（推荐 `>=0.3.3`）**：`pip install sparkdata` 仅依赖 Python 3.10+ 标准库；需要 `DataFrame` 输出时安装 `pip install "sparkdata[pandas]>=0.3.3"`。`v0.3.3` 将客户端自抛业务响应异常码统一为 `operation_response_error`，同步校准 `/v2/fundamentals/financial-pit` 负债与权益字段映射，并对日/月配额耗尽（`quota_daily_exhausted` / `quota_monthly_exhausted`）立即抛出不盲目重试。
- **免 API Key 10 秒体验**：零注册直接运行 `client.resolve_symbol("贵州茅台")` 与 `client.public_daily_bars("XSHG:000001")`，支持弱 `ETag` 与 `304 Not Modified`。
- **结构化 A 股、指数与基金数据**：已上线 **8 大模块、197 个结构化接口**（`basic`、`financial`、`valuation`、`capital`、`index_sector`、`fund`、`research`、`intraday`），并提供 **`/v2/*` 规范化语义层**（`normalized_capital_flow`、`normalized_valuation`、`normalized_financial_pit`），统一返回 `XSHG:600519` 规范代码、`snake_case` 字段与人民币元 / 股标准单位。
- **严谨的回测数据规范**：
  - 显式指定复权口径（`raw` / `forward` / `backward`），每条记录均回传实际应用的 `adjustment` 字段；免登录即可在 [复权口径与数据契约核验台](https://spark-data.cn/tools/contract-inspector) 在线核验；
  - 缺失值严格保留为 `null` / `NaN`，绝不静默填 `0`；
  - 基于 RFC 9457 的细粒度异常子类（`AuthenticationError`、`KeyExpiredError`、`FeatureNotPurchasedError`、`QuotaExceededError`、`RateLimitError`、`ServerError`），内置 `Retry-After` 退避重试。
- **面向 AI Agent 的托管式只读 HTTP MCP、机器可读契约与官方 Skill**：提供零安装直连的托管式只读 HTTP MCP 端点 [`https://spark-data.cn/mcp`](https://spark-data.cn/mcp)（免 Key 可试 4 个公开工具，配 Bearer 凭据解锁全 9 个只读工具，已登记至 Official MCP Registry `io.github.sparkdata-cn/sparkdata-mcp`）、DeepSeek Harness 官方只读插件（`@sparkdata/dsh-plugin-market-data`）、实时动态 [`/llms.txt`](https://spark-data.cn/llms.txt) / [`/llms-full.txt`](https://spark-data.cn/llms-full.txt) / [`/openapi.yaml`](https://spark-data.cn/openapi.yaml)、支持 `npx skills add` 的零脚本官方只读 `SKILL.md`、本地开源 [`sparkdata-mcp`](https://pypi.org/project/sparkdata-mcp/) 包与独立 `sparkdata-cli`。

---

## 10 秒快速体验（无需 API Key）

```bash
pip install "sparkdata>=0.3.3"
python examples/quickstart_free.py
```

如需在线查询全市场行情与结构化数据，在 [SparkData 控制台](https://spark-data.cn/console/api-keys) 获取 API Key 并通过环境变量注入（切勿将密钥硬编码进代码或提交至 Git）：

```bash
export SPARKDATA_API_KEY="your_api_key"
pip install -r requirements.txt
python examples/normalized_v2_quickstart.py
python examples/in_memory_duckdb_analysis.py
```

`/v2/*` 规范化语义层示例（统一 `XSHG:600519` 规范代码、`snake_case` 字段、人民币元/股单位，停牌伪零自动清洗为 `NaN`）：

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
| [`examples/quickstart_bars.py`](examples/quickstart_bars.py) | 带 Key 批量拉取多标的日线与 RFC 9457 细粒度异常处理（`v0.3.3`） | 是 |
| [`examples/normalized_v2_quickstart.py`](examples/normalized_v2_quickstart.py) | 一步证券消歧 + `/v2/*` 规范化资金流、每日估值与 PIT 财报摘要示例（统一元/股，停牌伪零清洗为 `NaN`） | 第 1 段否 / 第 2 段是 |
| [`examples/in_memory_duckdb_analysis.py`](examples/in_memory_duckdb_analysis.py) | 显式后复权（`backward`）单次运行纯内存 DuckDB 统计分析（零落盘写入） | 是 |
| [`examples/in_memory_sqlite_analysis.py`](examples/in_memory_sqlite_analysis.py) | 单次运行纯内存 SQLite 汇总分析（严格保留 `NULL`，不写 `.sqlite` 文件） | 是 |
| [`examples/catalog_and_adjustment_check.py`](examples/catalog_and_adjustment_check.py) | 动态检索开放目录 + 实测 `raw` / `backward` 复权回传与空值保留 | 第 1 段否 / 第 2 段是 |
| [`skills/sparkdata-market-data/`](skills/sparkdata-market-data/SKILL.zh-CN.md) | 零本地脚本官方只读 Agent Skill（托管式 HTTP MCP `https://spark-data.cn/mcp`），支持 `npx skills add`（兼容 `skills.sh`） | 试跑否 / 全量按需 |
| [`agent-skill/sparkdata-market-data/`](agent-skill/sparkdata-market-data/SKILL.zh-CN.md) | 兼容旧路径完整版只读 Agent Skill（托管式 HTTP MCP + 本地 `sparkdata-mcp` + Python SDK + 独立 CLI 转发脚本） | 试跑否 / 全量按需 |

---

## 现行套餐配额与错误码口径（`Catalog Revision 6`）

常规调用与深度数据计算额度分别计量，全部手动续费无自动扣款；实时档位与限额以 [`GET /v1/billing/pricing?view=current`](https://spark-data.cn/v1/billing/pricing?view=current) 为准：

- **免费版（`¥0`，阶段性体验服务）**：含 `basic` · `20 RPM` · 单批 `20` 标的 · 常规 `200 次/日` / `3,000 次/月` · 深度数据计算额度 `30 单位/月`。
- **标准版（`¥79/月` 或 `¥790/年`，`1×`）**：含 `basic`、`financial`、`index_sector` · `60 RPM` · 单批 `50` 标的 · 常规 `1,000 次/日` / `10,000 次/月` · 深度数据计算额度 `450 单位/月`。
- **专业版（`¥199/月` 或 `¥1,990/年`，`2.5×`）**：新增 `capital`、`valuation`、`fund` · `180 RPM` · 单批 `200` 标的 · 常规 `4,000 次/日` / `40,000 次/月` · 深度数据计算额度 `1,130 单位/月`。
- **旗舰版（`¥499/月` 或 `¥4,990/年`，`6.3×`）**：新增 `research` · `500 RPM` · 单批 `500` 标的 · 常规 `12,000 次/日` / `120,000 次/月` · 深度数据计算额度 `2,850 单位/月`。
- **日内标准包（`+¥99/月` 或 `+¥990/年`，仅限有效付费主档加购）**：含 `intraday` · `550 次刷新/月` · `20 RPM` · **单批上限 `5 标的/批`**。

RFC 9457 关键错误处理要点（完整对照表见 [`/llms.txt`](https://spark-data.cn/llms.txt)）：
- `400 invalid_parameter` / `batch_too_large`：按提示修正参数或拆分批次（常规按档位 `20 / 50 / 200 / 500` 标的，日内标准包 **`5 标的/批`**）。
- `401 unauthorized` 与 `403 key_expired`：检查 `SPARKDATA_API_KEY` 或前往 [`/console/api-keys`](https://spark-data.cn/console/api-keys) 重新生成 Key。
- `403 module_not_subscribed` / `feature_not_purchased`：检查响应中的 `module` 与 `purchase_product_id` 并前往 `/plans` 核对权限，勿循环重试。
- `429 rate_limited` / `quota_reservation_busy`：严格按 `Retry-After` 等待重试；`429 quota_daily_exhausted` / `quota_monthly_exhausted`（`retryable: false`，含 `reset_at`）为账号周期额度触顶，须待重置后再调。
- `502 operation_response_error`（SDK `0.3.3` 客户端业务响应异常码）/ `503 service_unavailable` / `504 request_timeout`：缩小查询窗口或指数退避后重试。

---

## 官方只读 MCP 快速接入

在支持 MCP 协议的 AI 客户端中可**零胶水代码直连** SparkData，统一提供 **9 个只读市场数据工具**（均声明 `readOnlyHint=true, destructiveHint=false`）与 1 份内置防幻觉指南资源 `sparkdata://guide/quickstart`：

### 方式一：托管式只读 HTTP MCP（推荐 · 零安装 · 免 Key 可试）

直接填入主站规范端点 **`https://spark-data.cn/mcp`**（无状态 Streamable HTTP / JSON-RPC 2.0，单次上限 `200` 行 / `256 KiB` 安全裁剪；已登记至 Official MCP Registry `io.github.sparkdata-cn/sparkdata-mcp`），无需在本地安装 Python 或 `uv`：

- **免 Key 零配置试查（4 个公开只读工具立即可用）**：`resolve_symbol`、`preview_public_daily_bars`、`search_data_catalog`、`describe_operation` 与 `sparkdata://guide/quickstart`。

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

- **带凭据完整只读模式（解锁全部 9 个只读工具）**：解锁 `get_latest_quotes`、`get_market_bars`、`get_index_constituents`、`get_stock_industry` 与 `query_operation`（可在 [spark-data.cn/auth?mode=signup](https://spark-data.cn/auth?mode=signup) 领取免费版 API Key，切勿在聊天或 Git 中写入明文密钥）：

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

### 方式二：本地开源 MCP 包（`sparkdata-mcp`，stdio + 官网 OAuth 备选）

如果偏好本地 stdio 运行并通过官网 OAuth 免明文登录（配置文件中无需写入 API Key），可选用官方开源只读包 **[`sparkdata-mcp`](https://pypi.org/project/sparkdata-mcp/)**（Apache-2.0，源码仓库：[github.com/sparkdata-cn/sparkdata-mcp](https://github.com/sparkdata-cn/sparkdata-mcp)）：

1. 在终端完成一次官网授权登录（也支持先 `pip install sparkdata-mcp` 再运行 `python -m sparkdata_mcp login`）：

```bash
uvx sparkdata-mcp login
```

2. 在客户端 `mcpServers` 配置中加入（无头/容器环境可改用 `env.SPARKDATA_API_KEY`）：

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

DeepSeek Harness 用户可通过 `dsh plugin add @sparkdata/dsh-plugin-market-data` 一键安装官方只读插件（[npm](https://www.npmjs.com/package/@sparkdata/dsh-plugin-market-data) · [GitHub](https://github.com/sparkdata-cn/dsh-plugin-sparkdata)）。更多可视化配置片段与一键提示词见 [spark-data.cn/#integrations](https://spark-data.cn/#integrations)。

---

## 官方只读 AI Agent Skill 与开放兼容安装指引

本仓库在标准目录 `skills/sparkdata-market-data/` 提供遵循开放 `SKILL.md` 规范的**零本地脚本、托管式 HTTP MCP 只读技能**，并继续保留 `agent-skill/sparkdata-market-data/`（含 Python SDK 与 CLI 兼容脚本）以保持旧路径兼容。

### 1. 一键安装（兼容 `skills.sh` · 推荐）

```bash
npx skills add sparkdata-cn/sparkdata-examples --skill sparkdata-market-data
```

### 2. 手动复制到本地技能目录（常见路径参考）

将 `skills/sparkdata-market-data/`（纯托管 HTTP MCP，无本地脚本）或 `agent-skill/sparkdata-market-data/`（含 Python SDK 与 CLI 转发脚本）复制到所用工具对应的技能目录，即可触发 `sparkdata-market-data`：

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
| 托管式只读 HTTP MCP（零安装直连） | https://spark-data.cn/mcp |
| Official MCP Registry 官方登记 | https://registry.modelcontextprotocol.io/v0.1/servers?search=io.github.sparkdata-cn/sparkdata-mcp |
| PyPI Python SDK（`sparkdata`） | https://pypi.org/project/sparkdata/ |
| DeepSeek Harness 插件（`@sparkdata/dsh-plugin-market-data`） | [npm](https://www.npmjs.com/package/@sparkdata/dsh-plugin-market-data) · [GitHub](https://github.com/sparkdata-cn/dsh-plugin-sparkdata) |
| 本地开源只读 MCP 包（`sparkdata-mcp`） | [PyPI](https://pypi.org/project/sparkdata-mcp/) · [GitHub](https://github.com/sparkdata-cn/sparkdata-mcp) |
| 开源个人 AI 量化工作台（SparkData Studio） | https://github.com/sparkdata-cn/sparkdata-studio |
| A 股复权口径与数据契约核验台（免登录） | https://spark-data.cn/tools/contract-inspector |
| 服务状态与数据时效 | https://spark-data.cn/status |
| 用户协议 v2.0（数据使用边界） | https://spark-data.cn/legal/terms#data-license |
| AI 接入手册（精简版） | https://spark-data.cn/llms.txt |
| AI 完整能力索引（8 模块 / 197 接口） | https://spark-data.cn/llms-full.txt |
| OpenAPI 3.1 契约 | https://spark-data.cn/openapi.yaml |
| API 在线文档 | https://spark-data.cn/api-reference |
| 数据目录 | https://spark-data.cn/data |
| 量化接入与选型指南 | https://spark-data.cn/guides |
| 实时计费与限额接口（当前精简视图） | https://spark-data.cn/v1/billing/pricing?view=current |

---

> 说明：本仓库仅包含客户端开发示例、只读 Agent Skill 与 CLI 配置工具，示例代码与标的仅作技术演示，不构成投资建议。
