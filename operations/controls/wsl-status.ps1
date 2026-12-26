function Get-UbuntuDecision {
    param(
        [string] $State,
        [string] $UnitState = 'skipped',
        [string] $Service = 'example-worker.service',
        [string] $Source = 'synthetic'
    )
    $decision = switch ("$State/$UnitState") {
        'missing/skipped'  { 'check-registration' }
        'stopped/skipped'  { 'skip-service-check' }
        'running/active'   { 'probe-service' }
        'running/inactive' { 'inspect-service' }
        'running/failed'   { 'inspect-service' }
        default            { 'verify-observation' }
    }
    [pscustomobject]@{
        Source = $Source
        Distribution = 'Ubuntu'
        DistributionState = $State
        Service = $Service
        ServiceState = $UnitState
        Decision = $decision
    }
}

function Read-UbuntuStatus {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory)]
        [ValidatePattern('\A[A-Za-z0-9][A-Za-z0-9_.@-]*\.service\z')]
        [string] $Service,
        [Parameter(Mandatory)]
        [scriptblock] $RunWsl
    )
    $observation = @{ Source = 'wsl'; Service = $Service; State = 'unknown' }
    try {
        # Some Windows hosts decode the distribution list with embedded NULs.
        $registered = @(& $RunWsl @('--list', '--quiet'))
        if ('Ubuntu' -notin ($registered -replace "\x00", '' -replace '^\uFEFF|\s+$', '')) {
            $observation.State = 'missing'
        }
        else {
            $running = @(& $RunWsl @('--list', '--running', '--quiet'))
            if ('Ubuntu' -notin ($running -replace "\x00", '' -replace '^\uFEFF|\s+$', '')) {
                $observation.State = 'stopped'
            }
            else {
                $observation.State = 'running'
                $observation.UnitState = 'unknown'
                $lines = @(& $RunWsl @('--distribution', 'Ubuntu', '--exec', '/usr/bin/systemctl',
                    'show', '--property=LoadState,ActiveState', '--', $Service))
                if ('LoadState=loaded' -in $lines) {
                    foreach ($state in 'active', 'inactive', 'failed') {
                        if ("ActiveState=$state" -in $lines) { $observation.UnitState = $state }
                    }
                }
            }
        }
    }
    catch {
        Write-Warning 'WSL observation failed. Verify the registration or systemd status.'
    }
    Get-UbuntuDecision @observation
}
