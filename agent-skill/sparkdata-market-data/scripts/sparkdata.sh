#!/bin/sh
# Forward to the official installed sparkdata-cli binary without handling credentials.
set -eu
export SPARKDATA_CLI_SOURCE=skill
if command -v sparkdata-cli >/dev/null 2>&1; then exec sparkdata-cli "$@"; fi
cli_bin="${SPARKDATA_HOME:-$HOME/.sparkdata}/bin/sparkdata-cli"
if test -x "$cli_bin"; then exec "$cli_bin" "$@"; fi
printf '%s\n' 'SparkData CLI is missing. Install from https://spark-data.cn/install-cli.sh, then run sparkdata-cli login.' >&2
exit 3
