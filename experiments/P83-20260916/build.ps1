param([string]$Rustc = 'C:/Users/LocalUser\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe')
$ErrorActionPreference='Stop'
$taskBase=$PSScriptRoot
$env:TEMP=Join-Path $taskBase 'tmp'
$env:TMP=$env:TEMP
$taskLibrary=[IO.Path]::GetFullPath((Join-Path $taskBase '..\P82-20260916\bin\libturktokenizer_p82.rlib'))
$taskOutput=Join-Path $taskBase 'bin\template-rebuilt.exe'
& $Rustc (Join-Path $taskBase 'src\main.rs') --edition=2021 --extern "turktokenizer_p82=$taskLibrary" -C opt-level=3 -C strip=symbols -C panic=abort -C codegen-units=1 -o $taskOutput
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Output $taskOutput
