$ErrorActionPreference='Stop'
$taskBase=$PSScriptRoot
$env:TEMP=Join-Path $taskBase 'tmp'
$env:TMP=$env:TEMP
& 'C:/Users/LocalUser\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe' (Join-Path $taskBase 'src\main.rs') --edition=2021 --extern 'turktokenizer_p82=V:\TurkTokenizer\Deneyler\P82-20260916\bin\libturktokenizer_p82.rlib' -C opt-level=3 -C panic=abort -C strip=symbols -C codegen-units=1 -o (Join-Path $taskBase 'bin\word.exe')
if ($LASTEXITCODE -ne 0) { throw 'P85 build failed' }