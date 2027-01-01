$ErrorActionPreference = 'Stop'
$root = Join-Path $env:LOCALAPPDATA 'AI-Agents-365\YouTube-Tonight-20261231'
$log = Join-Path $root 'overnight-awake.log'
function Log($message) { Add-Content -Path $log -Value ("{0:o} {1}" -f [DateTimeOffset]::UtcNow,$message) }
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public static class OvernightYouTubePower {
    [DllImport("kernel32.dll", SetLastError=true)]
    public static extern uint SetThreadExecutionState(uint flags);
}
"@
$deadline = [DateTimeOffset]::Parse('2027-01-01T07:00:00Z')
try {
    $result = [OvernightYouTubePower]::SetThreadExecutionState([uint32]2147483649)
    if ($result -eq 0) { throw 'Windows rejected keep-awake request' }
    Log "Temporary system-awake request active; PID=$PID; until $deadline UTC or uploader stops"
    while ([DateTimeOffset]::UtcNow -lt $deadline) {
        Start-Sleep -Seconds 30
        $running = docker inspect --format '{{.State.Running}}' mag-youtube-tonight-20261231 2>$null
        if ($running -ne 'true') { Log 'Uploader no longer running'; break }
        $result = [OvernightYouTubePower]::SetThreadExecutionState([uint32]2147483649)
        if ($result -eq 0) { throw 'Windows rejected keep-awake refresh' }
    }
} catch { Log "ERROR: $($_.Exception.Message)" } finally {
    [void][OvernightYouTubePower]::SetThreadExecutionState([uint32]2147483648)
    Log 'Temporary system-awake request released'
}

