#!/bin/sh
# Delegate initialization to the official CLI login flow.
set -eu
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
exec "$script_dir/sparkdata.sh" login "$@"
