---
name: sparkdata-market-data
description: Set up the official SparkData CLI for structured market data tasks. Install or verify the CLI, complete OAuth or API key authentication, then rely on CLI help, describe, and https://spark-data.cn/llms.txt for live contracts.
---

# SparkData CLI Setup

[中文](SKILL.zh-CN.md)

1. Locate `sparkdata-cli` on `PATH` or in `~/.sparkdata/bin/` (on Windows, under the current user profile directory). Check `--version` and `help --format json`: require CLI `0.1.12` or newer and `help_schema_version` `1.0`. Identify the actual executable path when multiple binaries exist.
2. If missing or incompatible, inspect OS and CPU architecture and run the official installer:
   - macOS / Linux: `curl -fsSL https://spark-data.cn/install-cli.sh | sh`
   - Windows PowerShell: `irm https://spark-data.cn/install-cli.ps1 | iex`
   The installer verifies checksums and installs a standalone CLI binary. Follow its `PATH` output; if verification fails, preserve any existing working binary. Do not use `sudo` or unofficial mirrors automatically.
3. Run `sparkdata-cli auth status`. If configured or expired, run `sparkdata-cli auth status --check` first so the CLI can refresh OAuth tokens. If unconfigured or unusable, run `sparkdata-cli login`: desktop sessions default to website OAuth; SSH, container, CI, and headless sessions default to API keys (`sparkdata-cli login --help` for explicit flags). Let the user complete browser login and consent. For API keys, accept only hidden input, `stdin`, protected files, or injected environment variables (`SPARKDATA_API_KEY`); never request secrets in chat, print them, or copy credentials into version control.
4. Run `sparkdata-cli auth status --check --format json` to verify identity and account access without running a billable data query. Local configuration alone does not prove active authentication; if user action or network access is required, report the actual status and recovery command.
5. Delegate all command syntax and live operation schemas to `sparkdata-cli --help`, subcommand `--help`, `sparkdata-cli describe`, and the machine-readable handbook at `https://spark-data.cn/llms.txt`. Do not hardcode stale parameter tables in this Skill.

Compatibility scripts under `scripts/` strictly forward to the installed official CLI and never store credentials or implement standalone HTTP requests.
