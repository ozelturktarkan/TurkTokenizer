param([string]$Configuration = 'release')
$ErrorActionPreference = 'Stop'
$taskRoot = $PSScriptRoot
$env:CARGO_HOME = Join-Path $taskRoot 'build\cargo-home'
$env:CARGO_TARGET_DIR = Join-Path $taskRoot 'build\target'
$env:TEMP = Join-Path $taskRoot 'tmp'
$env:TMP = $env:TEMP
New-Item -ItemType Directory -Force -Path $env:TEMP | Out-Null
if ($Configuration -eq 'release') {
    cargo build --offline --release --manifest-path (Join-Path $taskRoot 'Cargo.toml')
} else {
    cargo build --offline --manifest-path (Join-Path $taskRoot 'Cargo.toml')
}
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Output "Data directory: $(Join-Path $taskRoot 'data')"
Write-Output 'For a custom build output, pass --data DIRECTORY before the operation.'
