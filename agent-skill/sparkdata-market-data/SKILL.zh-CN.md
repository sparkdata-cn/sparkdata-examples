---
name: sparkdata-market-data
description: 安装和配置官方 SparkData CLI；完成官网 OAuth 或已有 API Key 认证后，全部命令用法与接口契约均从 CLI 自身 Help、describe 与 https://spark-data.cn/llms.txt 动态获取。
---

# SparkData CLI 安装配置

[English](SKILL.md)

1. 在 `PATH` 或 `~/.sparkdata/bin/` 中定位 `sparkdata-cli`（Windows 使用当前用户目录）。检查 `--version` 和 `help --format json`：要求 CLI 版本至少 `0.1.12`、`help_schema_version` 为 `1.0`；若存在多个可执行文件，明确说明实际使用的路径。
2. 缺失或不兼容时先确认系统与架构，再使用官网安装器：
   - macOS / Linux：`curl -fsSL https://spark-data.cn/install-cli.sh | sh`
   - Windows PowerShell：`irm https://spark-data.cn/install-cli.ps1 | iex`
   安装器会校验独立二进制完整性；按提示补全 `PATH`，校验失败时保留原有可用版本。不自动使用 `sudo` 或非官方镜像。
3. 执行 `sparkdata-cli auth status`。已配置或令牌过期时先执行 `sparkdata-cli auth status --check` 尝试自动刷新 OAuth；未配置或仍不可用时执行 `sparkdata-cli login`：桌面会话默认官网 OAuth，SSH、容器、CI 与无桌面环境默认 API Key（显式参数见 `sparkdata-cli login --help`）。由用户亲自完成网页登录与授权；使用 API Key 时仅通过隐藏输入、`stdin`、受保护文件或环境变量 `SPARKDATA_API_KEY` 注入，禁止在对话、日志或命令行参数中暴露密钥，也不要自动签发凭据。
4. 执行 `sparkdata-cli auth status --check --format json` 零计费验证真实登录态与租户状态，不要用业务查询探测安装。仅本地已配置不代表认证成功；如需人工操作或网络恢复，如实汇报状态与恢复命令。
5. 将全部业务用法与精确入参契约交还 `sparkdata-cli --help`、子命令 `--help`、`sparkdata-cli describe` 及官方机器可读手册 `https://spark-data.cn/llms.txt`；本 Skill 不维护硬编码的过时参数表。

`scripts/` 下的兼容脚本仅转发至已安装的官方 CLI，不独立读取密钥或发起 HTTP 请求。
