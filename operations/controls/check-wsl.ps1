# Offline decision example. Every input below is synthetic.
[CmdletBinding()]
param(
    [ValidateSet('Stopped', 'Inactive', 'Healthy', 'Unknown', 'Missing')]
    [string] $Scenario = 'Stopped'
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

# Model a registered distribution separately from its running state.
$registered = @('Ubuntu', 'Other')
$running = @('Other')
$unitState = $null
switch ($Scenario) {
    'Missing'  { $registered = @('Other') }
    'Inactive' { $running += 'Ubuntu'; $unitState = 'inactive' }
    'Healthy'  { $running += 'Ubuntu'; $unitState = 'active' }
    'Unknown'  { $running += 'Ubuntu' }
}

$distribution = 'Ubuntu'
$service = 'example-worker.service'
$serviceState = 'skipped'
if ($distribution -notin $registered) {
    $distributionState = 'missing'
    $decision = 'check-registration'
}
elseif ($distribution -notin $running) {
    $distributionState = 'stopped'
    $decision = 'skip-service-check'
}
else {
    $distributionState = 'running'
    switch ($unitState) {
        'active'   { $serviceState = 'active';   $decision = 'probe-service' }
        'inactive' { $serviceState = 'inactive'; $decision = 'inspect-service' }
        default    { $serviceState = 'unknown';  $decision = 'verify-observation' }
    }
}

[pscustomobject]@{
    Source = 'synthetic'
    Distribution = $distribution
    DistributionState = $distributionState
    Service = $service
    ServiceState = $serviceState
    Decision = $decision
}
