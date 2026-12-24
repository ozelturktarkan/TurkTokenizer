param(
    [ValidateSet('smoke', 'pilot')][string]$Mode = 'smoke',
    [int]$Seed = 145,
    [string]$RunName = ''
)
$ErrorActionPreference = 'Stop'
$pythonExe = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
if (-not (Test-Path -LiteralPath $pythonExe)) { throw 'P145 sanal ortamı bulunamadı. README yönergelerine bakın.' }
if (-not $RunName) { $RunName = "$Mode-$Seed-$(Get-Date -Format yyyyMMdd-HHmmss)" }
$trainArgs = @('-X', 'utf8', (Join-Path $PSScriptRoot 'train.py'), '--run-name', $RunName, '--seed', $Seed)
if ($Mode -eq 'smoke') { $trainArgs += '--smoke' }
& $pythonExe @trainArgs
if ($LASTEXITCODE -ne 0) { throw "P145 çalışması hata verdi: $LASTEXITCODE" }
