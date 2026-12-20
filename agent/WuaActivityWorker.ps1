# Dot-source this module from the agent. One background job per agent.
function New-WuaWorker {
    param([string]$ProbePath = (Join-Path $PSScriptRoot 'Get-WuaActivity.ps1'))
    @{ Path = $ProbePath; Job = $null; Clock = [Diagnostics.Stopwatch]::StartNew(); Started = -60.0; Sample = $null }
}
function Update-WuaWorker {
    param([hashtable]$Worker)
    $now = $Worker.Clock.Elapsed.TotalSeconds
    if ($null -ne $Worker.Job) {
        $job = $Worker.Job
        if ($job.State -in @('Completed','Failed','Stopped')) {
            try {
                if ($job.State -ne 'Completed') { throw 'Probe failed' }
                if ($null -eq $job.PSEndTime -or $null -eq $job.PSBeginTime -or ($job.PSEndTime - $job.PSBeginTime).TotalSeconds -gt 10) { throw 'Probe exceeded timeout' }
                $sample = (Receive-Job -Job $job -ErrorAction Stop | Out-String) | ConvertFrom-Json -ErrorAction Stop
                if ($sample.schema_version -ne 1 -or -not $sample.sampled_at_utc) { throw 'Invalid sample' }
                foreach ($name in @('wua_busy','wua_reboot_required')) {
                    if ($null -eq $sample.PSObject.Properties[$name]) { throw 'Missing field' }
                    if ($null -ne $sample.$name -and $sample.$name -isnot [bool]) { throw 'Invalid field' }
                }
                $Worker.Sample = $sample
            } catch { $Worker.Sample = $null }
            finally {
                try { Remove-Job -Job $job -Force -ErrorAction Stop; $Worker.Job = $null }
                catch { $Worker.Sample = $null }
            }
        } elseif ($now - $Worker.Started -ge 10) {
            $Worker.Sample = $null
            # Cleanup may take time; do not start a second probe.
            try { Remove-Job -Job $job -Force -ErrorAction Stop; $Worker.Job = $null }
            catch { $Worker.Sample = $null }
        }
    }
    if ($null -eq $Worker.Job -and $now - $Worker.Started -ge 60) {
        $Worker.Started = $now
        try { $Worker.Job = Start-Job -FilePath $Worker.Path -ErrorAction Stop }
        catch { $Worker.Sample = $null }
    }
    if ($null -ne $Worker.Sample) {
        try {
            $age = ([DateTimeOffset]::UtcNow - [DateTimeOffset]::Parse($Worker.Sample.sampled_at_utc)).TotalSeconds
            if ($age -lt 0 -or $age -gt 180) { $Worker.Sample = $null }
        } catch { $Worker.Sample = $null }
    }
    return $Worker.Sample
}
function Close-WuaWorker {
    param([hashtable]$Worker)
    if ($null -ne $Worker.Job) {
        Remove-Job -Job $Worker.Job -Force -ErrorAction SilentlyContinue
        $Worker.Job = $null
    }
}
