# Self-contained tests. No WSL, installed service or Pester required.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$scriptPath = Join-Path $PSScriptRoot 'check-wsl.ps1'

$expected = @{
    Stopped  = 'stopped/skipped/skip-service-check'
    Missing  = 'missing/skipped/check-registration'
    Inactive = 'running/inactive/inspect-service'
    Unknown  = 'running/unknown/verify-observation'
    Healthy  = 'running/active/probe-service'
}
foreach ($scenario in $expected.Keys) {
    $result = & $scriptPath -Scenario $scenario
    $actual = $result.DistributionState, $result.ServiceState, $result.Decision -join '/'
    if ($result.Source -cne 'synthetic' -or $actual -cne $expected[$scenario]) {
        throw "$scenario returned $actual. Expected $($expected[$scenario])."
    }
}
"Passed $($expected.Count) synthetic WSL scenarios."

# Exercise command selection and parsing without executing wsl.exe.
. (Join-Path $PSScriptRoot 'wsl-status.ps1')
$cases = @(
    ,@('absent',   'missing/skipped/check-registration', 1)
    ,@('stopped',  'stopped/skipped/skip-service-check', 2)
    ,@('listFail', 'unknown/skipped/verify-observation', 2)
    ,@('unitFail', 'running/unknown/verify-observation', 3)
    ,@('notFound', 'running/unknown/verify-observation', 3)
    ,@('active',   'running/active/probe-service', 3)
    ,@('inactive', 'running/inactive/inspect-service', 3)
    ,@('failed',   'running/failed/inspect-service', 3)
)
foreach ($case in $cases) {
    $name, $outcome, $count = $case
    $calls = [System.Collections.Generic.List[string]]::new()
    $mock = {
        param([string[]] $Arguments)
        $calls.Add(($Arguments -join ' '))
        switch ($calls.Count) {
            1 {
                if ($name -eq 'absent') { 'Ubuntu-Test' }
                else { "U`0b`0u`0n`0t`0u`0" }
            }
            2 {
                if ($name -eq 'listFail') { throw 'No inventory' }
                if ($name -ne 'stopped') { 'Ubuntu' }
            }
            3 {
                if ($name -eq 'unitFail') { throw 'No systemd' }
                if ($name -eq 'notFound') { 'LoadState=not-found'; 'ActiveState=inactive' }
                else { 'LoadState=loaded'; "ActiveState=$name" }
            }
        }
    }
    $result = Read-UbuntuStatus -Service 'cron.service' -RunWsl $mock -WarningAction SilentlyContinue
    $actual = $result.DistributionState, $result.ServiceState, $result.Decision -join '/'
    $commands = @(
        '--list --quiet'
        '--list --running --quiet'
        '--distribution Ubuntu --exec /usr/bin/systemctl show --property=LoadState,ActiveState -- cron.service'
    )
    if ($actual -cne $outcome -or ($calls -join '|') -cne ($commands[0..($count - 1)] -join '|')) {
        throw "$name returned $actual. Commands: $calls"
    }
}
"Passed $($cases.Count) mocked WSL command sequences."
