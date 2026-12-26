# No host access unless -Live is explicitly enabled.
[CmdletBinding(DefaultParameterSetName = 'Offline')]
param(
    [Parameter(ParameterSetName = 'Offline')]
    [ValidateSet('Stopped', 'Inactive', 'Healthy', 'Unknown', 'Missing')]
    [string] $Scenario = 'Stopped',
    [Parameter(Mandatory, ParameterSetName = 'Host')]
    [switch] $Live,
    [Parameter(ParameterSetName = 'Host')]
    [string] $Service = 'cron.service'
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
. (Join-Path $PSScriptRoot 'wsl-status.ps1')

if ($Live) {
    Read-UbuntuStatus -Service $Service -RunWsl {
        param([string[]] $Arguments)
        $output = & wsl.exe @Arguments
        if ($LASTEXITCODE -ne 0) { throw 'WSL query failed' }
        $output
    }
    return
}

switch ($Scenario) {
    'Missing'  { Get-UbuntuDecision missing }
    'Stopped'  { Get-UbuntuDecision stopped }
    'Inactive' { Get-UbuntuDecision running inactive }
    'Healthy'  { Get-UbuntuDecision running active }
    'Unknown'  { Get-UbuntuDecision running unknown }
}
