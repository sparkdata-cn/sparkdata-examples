$ErrorActionPreference = "Stop"
# Delegate initialization to the official CLI login flow.
& (Join-Path $PSScriptRoot "sparkdata.ps1") login @args
exit $LASTEXITCODE
