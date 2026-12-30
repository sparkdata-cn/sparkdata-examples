---
name: sparkdata-market-data
description: 当用户需要为个人 A 股量化回测、盘后在线分析或投研脚本接入 SparkData 结构化市场数据时启用。覆盖零安装托管式只读 HTTP MCP（https://spark-data.cn/mcp，免 Key 可试 4 公开工具，Bearer 全 9 工具）、本地 sparkdata-mcp 备选包、免 Key 10 秒 Python 试跑、零依赖 Python SDK（>=0.3.3）、独立 CLI 配置、动态契约自发现、复权/PIT/空值回测排坑、在线 API-as-a-Service 边界及 RFC 9457 错误处理；严格只读、绝不触碰凭据明文或交易下单。
---

# SparkData 市场数据接入工作流（只读技能）

[English](SKILL.md)

本技能用于协助个人量化与脚本开发者通过官方标准接口读取结构化 A 股、指数与基金市场数据，构建稳定、可复现的在线数据获取与纯内存回测管线。

## 1. 硬性安全、协议边界与只读底线

- **严格只读，绝不涉足交易或投顾**：仅用于读取公开/已授权市场数据及编写单次运行内存分析脚本；不提供证券开户、实盘下单或投资建议。
- **在线 API-as-a-Service 边界（《用户协议 v2.0》第 5 条）**：标准订阅仅限有效服务期内单次分析任务的短暂内存或临时处理（任务结束与单条数据满 24 小时二者较早者释放），**不得生成长期落盘建库或离线囤积脚本**（企业级离线授权另行签约）。详见 `https://spark-data.cn/legal/terms#data-license`。
- **凭据严格隔离**：API Key 只能从环境变量 `SPARKDATA_API_KEY`、受保护凭据文件或 `sparkdata-cli login` 交互式登录态读取；严禁要求用户在对话中粘贴真实密钥，严禁将密钥硬编码进源码、日志、命令行参数或 Git 仓库。
- **人工接管边界**：凡涉及官网注册账号、网页 OAuth 授权、开通或续费订阅、创建/轮换 API Key、或系统提权操作，必须暂停并交由用户本人操作，严禁代办或绕过。
- **动态契约优先，拒绝编造字段**：严禁凭记忆猜测接口名、参数名或字段单位；调用任何专题接口前，必须先通过官方目录接口或 CLI 自描述确认精确契约。

## 2. 接入路径路由（按用户场景四选一）

1. **托管式只读 HTTP MCP（`https://spark-data.cn/mcp`，MCP 兼容客户端推荐方式一 · 零安装）**：
   - 无状态 Streamable HTTP / JSON-RPC 2.0 端点，内置 **9 个只读市场数据工具**（均声明 `readOnlyHint=true, destructiveHint=false`）与 1 份内置防幻觉指南资源 `sparkdata://guide/quickstart`（单次上限 `200` 行 / `256 KiB`）；
   - **免 Key 零配置试查（4 个公开工具立即可用）**：配置 `{"mcpServers": {"sparkdata": {"type": "http", "url": "https://spark-data.cn/mcp"}}}` 即可调用 `resolve_symbol`、`preview_public_daily_bars`、`search_data_catalog`、`describe_operation`；
   - **带凭据完整只读模式（解锁全部 9 个工具）**：补充 `"headers": {"Authorization": "Bearer ${SPARKDATA_API_KEY}"}`（切勿带浏览器 Cookie 访问 `/mcp`，严禁在对话或 Git 中出现明文密钥）；未领免费 Key 时引导用户自行前往 `https://spark-data.cn/auth?mode=signup` 注册；
   - **本地开源 MCP 包备选（`sparkdata-mcp`，stdio + 官网 OAuth）**：如偏好本地运行且免明文配置 Key，引导用户本人运行 `uvx sparkdata-mcp login` 并在 `mcpServers` 中配置 `{"sparkdata": {"command": "uvx", "args": ["sparkdata-mcp"]}}`（无头/容器环境可改用 `env.SPARKDATA_API_KEY`，零计费验活 `uvx sparkdata-mcp auth status --check`），详见 `https://github.com/sparkdata-cn/sparkdata-mcp` 与 `https://spark-data.cn/#integrations`。

2. **零门槛 Python 连通性试跑（无需 API Key）**：
   - 当用户尚未注册或仅需在 Python 中验证连通时，先运行 `pip install "sparkdata>=0.3.3"` 并调用免注册代码消歧与公开日线方法：
     ```python
     from sparkdata import SparkData

     with SparkData() as client:
         resolved = client.resolve_symbol("贵州茅台")
         whitelist = client.public_instruments()
         preview = client.public_daily_bars("XSHG:000001")
         print("消歧结果:", resolved.get("resolved_instrument_id"), "| 示例数:", len(whitelist.get("instruments", [])))
         print("上证指数日线行数:", len(preview.get("bars", [])), "ETag:", preview.get("etag"))
     ```
   - 公开试查支持弱 `ETag` / `If-None-Match`（命中 `304` 不消耗匿名配额）。如需查询全市场标的、前/后复权或批量拉取，引导用户在 `https://spark-data.cn/auth?mode=signup` 注册领取免费版 API Key 并写入环境变量 `SPARKDATA_API_KEY`。

3. **Python 在线量化回测与内存分析（推荐默认编程路径）**：
   - 安装官方零依赖包：`pip install "sparkdata>=0.3.3"`（需要类型化 `DataFrame` 输出时安装 `pip install "sparkdata[pandas]>=0.3.3"`）。
   - 优先使用高层 SDK 方法（内置自动分页、超长日期分段与 `Retry-After` 退避）：
     - 一步证券代码消歧（免 Key 支持公开池，带 Key 支持全市场）：`client.resolve_symbol("贵州茅台")`
     - 规范化历史 K 线：`client.bars(symbols, start, end, timeframe="1d", adjustment="backward", as_df=True)`
     - 规范化最新快照：`client.quotes(symbols, as_df=True)`
     - `/v2/*` 规范化语义层（统一规范代码、`snake_case` 与人民币元/股单位）：
       - 资金流：`client.normalized_capital_flow(symbols_or_codes, start, end, scope="stock", as_df=True)`（`scope="industry"` 支持申万 SW2021 6 位代码）
       - 每日估值与股本：`client.normalized_valuation(symbols, start, end, as_df=True)`
       - 防前视偏差 PIT 财务摘要：`client.normalized_financial_pit(symbols, start=..., end=..., view="first_announced", as_of=..., as_df=True)`
     - 历史截面指数成分股：`client.index_constituents("000300.SH", end_date="2026-11-28", as_df=True)`
     - 财务报表：`client.financial_statements(symbols, start=..., end=..., as_df=True)`
     - 标的所属行业分类：`client.belong_industry(symbols, standard="申万", as_df=True)`
     - 停复牌记录：`client.halt_resume(symbols, start=..., end=..., as_df=True)`
   - 需要调用其余已上线专题操作时，遵循「**先检索 → 再查契约 → 后执行**」三步：
     1. 检索操作：`client.catalog_operations(q="<关键词>")`
     2. 读取精确参数与单位：`client.operation_contract("<OperationId>")`
     3. 拉取数据：`client.operation_rows("<OperationId>", params, as_df=True)` 或长周期迭代 `client.iter_operation(...)`

4. **命令行脚本与无 Python 环境（官方 `sparkdata-cli`）**：
   - 在 `PATH` 或 `~/.sparkdata/bin/` 检查 `sparkdata-cli --version` 与 `sparkdata-cli help --format json`（要求 CLI `>= 0.1.12`、`help_schema_version == "1.0"`）。
   - 缺失或版本过旧时，先确认操作系统与 CPU 架构，再使用官方独立 CLI 安装器（自动校验 SHA-256，不自动使用 `sudo`）：
     - macOS / Linux：`curl -fsSL https://spark-data.cn/install-cli.sh | sh`
     - Windows PowerShell：`irm https://spark-data.cn/install-cli.ps1 | iex`
   - 鉴权与零计费验活：先跑 `sparkdata-cli auth status`；若已配置或令牌过期，先跑 `sparkdata-cli auth status --check` 尝试刷新；未配置时跑 `sparkdata-cli login`（桌面会话走网页 OAuth，SSH/容器/无头环境走环境变量或隐藏输入 API Key）；最后以 `sparkdata-cli auth status --check --format json` 验活，不要用业务查询探测安装。
   - 完整命令语法与参数契约直接查询 `sparkdata-cli --help` 与 `sparkdata-cli describe`。

## 3. A 股回测与数据工程铁律（写代码必检）

1. **显式指定并校验复权口径**：调用 `bars()` 时始终显式传入 `adjustment`（长期回测优先 `backward` 后复权，核对历史委托价用 `raw` 不复权，近期看图用 `forward` 前复权），并在脚本中断言返回行中的 `adjustment` 字段与预期一致；指数与 ETF 日线仅支持 `raw`。
2. **缺失值严禁静默填 `0`**：SparkData 与 `sparkdata[pandas]` 严格保留 `null` / `NaN`；编写统计或因子脚本时必须显式区分缺测/停牌与真实零值，严禁无条件 `fillna(0)`。
3. **财报按实际公告披露日对齐（PIT）**：回测中禁止直接用财报报告期（如年末 `12-31`）作为信号可见日，必须联合披露日接口以实际公告日作为初始生效时点，并注意区分原始披露与后续会计重述，消除前视偏差。
4. **防幸存者偏差与正确传参**：按历史调仓日调用 `index_constituents(..., end_date=...)` 还原当时真实成分股与权重；调用行业分类与行业资金流专题接口时，申万标准采用 **SW2021**，优先传入 **6 位申万行业代码**（如 `480000`，可先由 `belong_industry()` 获取）以避免跨标准中文重名报错；调用专题接口前务必核对契约中标注的金额与成交量单位（规范化 `/v1/market-data/*` 统一为股与人民币元；部分专题接口采用万元/万股，按契约说明显式换算）。
5. **时间戳、单批上限与日内分时边界**：带 `Z` 后缀的时间戳严格为 UTC 零时区，交易日按交易所当地日期（`Asia/Shanghai`）；日内分时专题接口必填 `endTime`（`YYYY-MM-DD`、`YYYYMMDD` 或带时区 RFC 3339）并按 `Asia/Shanghai` 归一交易日，且日内标准包当前单批上限为 **5 标的/批**（常规模块按档位为 `20 / 50 / 200 / 500` 标的/批）；非交易日或开盘前暂无当日成交时返回空列表 `[]`，切勿将空列表误判为价格 `0`。
6. **单次运行内存处理与配额意识**：遵循《用户协议 v2.0》第 5 条，在线分析与回测优先采用纯内存计算（如 `duckdb.connect(":memory:")` 或 `sqlite3.connect(":memory:")`），任务结束后释放、不长期落盘建库；常规调用与深度数据计算额度分别计量，实时限额查 `https://spark-data.cn/v1/billing/pricing?view=current`。

## 4. RFC 9457 错误分流与退避规范

捕获官方 SDK 异常子类（或 HTTP `application/problem+json` 响应体中的 `code`、`detail`、`request_id`）并按以下规则确定性分流：

| 异常 / 状态码 | 原因 | Agent 必须执行的动作 |
| --- | --- | --- |
| `ValidationError`（400 `invalid_parameter` / `batch_too_large`） | 参数格式错误或超出单批标的上限 | 按 `invalid_parameters` 修正参数或拆批（常规 `20/50/200/500`，日内 **5 标的/批**），至多修正重试一次 |
| `KeyExpiredError`（403 `key_expired`） / `AuthenticationError`（401 `unauthorized`） | 未配置、无效、吊销或过期 Key（注：`KeyExpiredError` 继承自 `AuthenticationError`，捕获时须置于前者之前） | 停止重试；提示用户检查 `SPARKDATA_API_KEY` 或在 `https://spark-data.cn/console/api-keys` 重新生成 Key（切勿带浏览器 Cookie 访问 `/mcp`） |
| `FeatureNotPurchasedError`（403 `module_not_subscribed` / `feature_not_purchased`） | 目标接口所属模块尚未开通 | 严禁循环重试；向用户明确展示返回体中的 `module` / `purchase_product_id` 与套餐页 `https://spark-data.cn/plans`，由用户自行决定 |
| `RateLimitError`（429 `rate_limited` / `quota_reservation_busy`） | 触发频控、并发处理中或匿名限额 | 严格按 `.retry_after` / `Retry-After` 等待后再重试；单次大查询触限时先拆批或缩短时间窗口 |
| `RateLimitError`（429 `quota_daily_exhausted` / `quota_monthly_exhausted`，`retryable: false`；SDK 将 429 周期配额耗尽映射为 `RateLimitError`，`QuotaExceededError` 对应 403 额度码） | 账号日/月额度耗尽 | 严禁自动重试；按 `err.code` 区分并向用户展示 `err.details` 中的 `reset_at`，引导前往 `https://spark-data.cn/console` 查看额度 |
| `ServerError`（502 `operation_response_error`［SDK `0.3.3`］/ 503 `platform_compute_protection` / `service_unavailable` / 504 `request_timeout`） | 服务端限流保护、暂不可用或业务响应异常 | 缩小查询范围或退避后再重试 |

## 5. 官方实时参考入口（动态获取实时契约）

- 托管式只读 HTTP MCP（零安装直连）：`https://spark-data.cn/mcp`
- AI 精简接入手册（实时额度、计费与协议契约）：`https://spark-data.cn/llms.txt`
- 完整 8 大模块业务能力索引：`https://spark-data.cn/llms-full.txt`
- OpenAPI 3.1 规范：`https://spark-data.cn/openapi.yaml`
- 实时计费与配额目录（免鉴权当前精简视图 JSON，`rev 6`）：`https://spark-data.cn/v1/billing/pricing?view=current`
- 用户协议 v2.0（数据使用边界）：`https://spark-data.cn/legal/terms#data-license`
- 在线文档与在线核验工具：`https://spark-data.cn/api-reference`、`https://spark-data.cn/data`、`https://spark-data.cn/guides`、`https://spark-data.cn/tools/contract-inspector`、`https://spark-data.cn/status`
- 本地开源只读 MCP 包：`https://pypi.org/project/sparkdata-mcp/` · `https://github.com/sparkdata-cn/sparkdata-mcp`
- 开源本地个人 AI 量化与回测工作台（SparkData Studio）：`https://github.com/sparkdata-cn/sparkdata-studio`

`scripts/` 目录下的兼容脚本仅转发至已安装的官方 CLI，不独立存储密钥或发起 HTTP 请求。

> 说明：本技能仅用于标准市场数据只读接入与在线开发工程实践，示例代码与标的仅作技术演示，不构成投资建议。
