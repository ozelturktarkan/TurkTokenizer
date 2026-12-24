$ErrorActionPreference = 'Stop'
$taskRoot = Split-Path $PSScriptRoot -Parent
$taskPackage = Join-Path $taskRoot 'release\TurkTokenizer-P82'
$taskDoc = [IO.File]::ReadAllText((Join-Path $taskPackage 'README.md'))
$taskBlocks = [regex]::Matches($taskDoc,'(?s)~~~powershell\r?\n(.*?)\r?\n~~~')
foreach ($taskBlock in $taskBlocks) {
    $taskTokens=$null
    $taskErrors=$null
    [void][Management.Automation.Language.Parser]::ParseInput($taskBlock.Groups[1].Value,[ref]$taskTokens,[ref]$taskErrors)
    if ($taskErrors.Count -ne 0) { throw ($taskErrors | Out-String) }
}
$taskOriginalLocation = Get-Location
try {
    Set-Location -LiteralPath $taskPackage
    $taskFirst = [ScriptBlock]::Create($taskBlocks[0].Groups[1].Value)
    $taskFirstOutputs = @(. $taskFirst)
    if ($taskFirstOutputs.Count -ne 3) { throw 'Quick usage output count' }
    $taskIds = $taskFirstOutputs[0] | ConvertFrom-Json
    $taskExpectedIds = @(75946,222970,40,51181,223662,345102,40,216957,224152,223828,54)
    if (($taskIds -join ',') -ne ($taskExpectedIds -join ',')) { throw 'Quick usage IDs differ' }
    $taskInfo = $taskFirstOutputs[2] | ConvertFrom-Json
    if ($taskInfo.implementation -ne 'P82-STANDALONE-RUST-v1' -or $taskInfo.cache.payload_limit -ne 4194304) { throw 'P82 identity/default cache' }
    $taskSecond = [ScriptBlock]::Create($taskBlocks[1].Groups[1].Value)
    $taskReplies = @(. $taskSecond)
    if ($taskReplies.Count -ne 3) { throw 'JSONL example count' }
    $taskRows = @($taskReplies | ForEach-Object { $_ | ConvertFrom-Json })
    if (@($taskRows | Where-Object { -not $_.ok }).Count -ne 0) { throw 'JSONL example error' }
    if ($taskRows[1].result.raw -cne ('Ankara'+[char]0x2019+'ya gidiyorum.')) { throw 'Unicode apostrophe differs' }
    $taskText = (& .\bin\turktokenizer.exe --data $modelData --decode ($taskIds | ConvertTo-Json -Compress) | Out-String) | ConvertFrom-Json
    if ($taskText -cne 'Çocuklar sessizce geldiler.') { throw 'Direct decode differs' }
    $taskResult = @{status='PASS'; markdown_powershell_blocks=$taskBlocks.Count; quick_example_passed=$true; complete_jsonl_example_passed=$true; direct_decode_passed=$true; shared_model_path=$modelData; default_cache_4mib=$true} | ConvertTo-Json -Depth 5
    [IO.File]::WriteAllText((Join-Path $taskRoot 'results\documentation-check.json'),$taskResult,[Text.UTF8Encoding]::new($false))
    $taskResult
} finally {
    Set-Location -LiteralPath $taskOriginalLocation.Path
}
