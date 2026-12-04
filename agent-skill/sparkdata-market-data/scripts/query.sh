#!/bin/sh
# Forward query commands directly to the official CLI.
set -eu
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec "$script_dir/sparkdata.sh" query "$@"
