param([switch]$IncludeProfile)
$ErrorActionPreference = 'Stop'
$base = $PSScriptRoot
$out = Join-Path $base ('tmp\rebuild-' + [DateTime]::UtcNow.ToString('yyyyMMdd-HHmmss-fffffff'))
New-Item -ItemType Directory -Path $out | Out-Null
$env:TEMP = Join-Path $base 'tmp'
$env:TMP = $env:TEMP
$env:TMPDIR = $env:TEMP
$env:P86_TEST_DIR = $out
$rust = 'C:/Users/LocalUser\.rustup\toolchains\stable-x86_64-pc-windows-msvc\bin\rustc.exe'
$flags = @('--edition=2021','-A','dead_code','-C','opt-level=3','-C','panic=abort','-C','strip=symbols','-C','codegen-units=1')
function Compile-Rust([string[]]$Arguments) {
 & $rust @Arguments
 if ($LASTEXITCODE -ne 0) {throw 'Rust compilation failed'}
}
Compile-Rust @((Join-Path $base 'src\mapped_file.rs'),'--test','--edition=2021','-C','opt-level=3','-o',(Join-Path $out 'mapping-tests.exe'))
& (Join-Path $out 'mapping-tests.exe')
if ($LASTEXITCODE -ne 0) {throw 'Mapping tests failed'}
Compile-Rust (@((Join-Path $base 'src\optimized\lib.rs'),'--crate-name','turktokenizer_p82','--crate-type','rlib') + $flags + @('-o',(Join-Path $out 'libmapped.rlib')))
$oldLib = Join-Path (Split-Path $base) 'P82-20260916\bin\libturktokenizer_p82.rlib'
Compile-Rust (@((Join-Path $base 'src\main.rs'),'--extern',('turktokenizer_p82=' + $oldLib)) + $flags + @('-o',(Join-Path $out 'baseline.exe')))
foreach ($arm in @('mapped','fast')) {
 $source = if ($arm -eq 'fast') {'src\fast_main.rs'} else {'src\main.rs'}
 Compile-Rust (@((Join-Path $base $source),'--extern',('turktokenizer_p82=' + (Join-Path $out 'libmapped.rlib'))) + $flags + @('-o',(Join-Path $out ($arm + '.exe'))))
}
if ($IncludeProfile) {
 Compile-Rust (@((Join-Path $base 'src\profile\lib.rs'),'--crate-name','turktokenizer_p82','--crate-type','rlib') + $flags + @('-o',(Join-Path $out 'libprofile.rlib')))
 Compile-Rust (@((Join-Path $base 'src\profile_main.rs'),'--extern',('turktokenizer_p82=' + (Join-Path $out 'libprofile.rlib'))) + $flags + @('-o',(Join-Path $out 'profile.exe')))
}
Write-Output ('Build and reader tests complete: ' + $out)