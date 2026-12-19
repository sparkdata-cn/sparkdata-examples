$ErrorActionPreference = "Stop"
# Forward to the official installed sparkdata-cli binary without handling credentials.
$previousSource = $env:SPARKDATA_CLI_SOURCE
try {
    $env:SPARKDATA_CLI_SOURCE = "skill"
    $command = Get-Command sparkdata-cli -ErrorAction SilentlyContinue
    if ($command) { $cli = $command.Source }
    else {
        $profilePath = if ($env:USERPROFILE) { $env:USERPROFILE } else { $HOME }
        $sparkdataRoot = if ($env:SPARKDATA_HOME) { $env:SPARKDATA_HOME } else { Join-Path $profilePath ".sparkdata" }
        $cli = Join-Path $sparkdataRoot "bin/sparkdata-cli.exe"
        if (-not (Test-Path $cli -PathType Leaf)) { throw "Install https://spark-data.cn/install-cli.ps1, then run sparkdata-cli login." }
    }
    & $cli @args
    exit $LASTEXITCODE
} finally {
    $env:SPARKDATA_CLI_SOURCE = $previousSource
}
