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
