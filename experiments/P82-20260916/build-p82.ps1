param([string]$Rustc = 'rustc')
$ErrorActionPreference = 'Stop'
$taskRoot = $PSScriptRoot
$taskOutput = Join-Path $taskRoot 'build-native'
$env:TEMP = Join-Path $taskRoot 'tmp'
$env:TMP = $env:TEMP
New-Item -ItemType Directory -Force -Path $env:TEMP,$taskOutput | Out-Null
$buildFlags = @('--edition=2021','-C','opt-level=3','-C','strip=symbols','-C','panic=abort','-C','codegen-units=1')
& $Rustc (Join-Path $taskRoot 'src\main.rs') @buildFlags -o (Join-Path $taskOutput 'turktokenizer.exe')
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $Rustc (Join-Path $taskRoot 'src\lib.rs') --crate-name turktokenizer_p82 --crate-type rlib @buildFlags -o (Join-Path $taskOutput 'libturktokenizer_p82.rlib')
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
$taskData = [IO.Path]::GetFullPath((Join-Path $taskRoot '..\P81-20260916\data'))
Write-Output "Executable: $(Join-Path $taskOutput 'turktokenizer.exe')"
Write-Output "Model data: $taskData"
Write-Output 'Pass --data with this model directory before the operation.'
