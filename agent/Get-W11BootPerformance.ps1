# Windows PowerShell 5.1+. Read-only boot performance probe.
[CmdletBinding()]
param([ValidateRange(1,100)][int]$Limit = 20)
$ErrorActionPreference = 'Stop'
$out = [ordered]@{ schema_version = 1; probe_status = 'error'; boot_id = $null; boot_duration_ms = $null; event_record_id = $null; observed_at_utc = $null }
try {
    $boot = (Get-CimInstance Win32_OperatingSystem).LastBootUpTime.ToUniversalTime()
    $out.boot_id = $boot.ToString('o')
    $events = @()
    try {
        $events = @(Get-WinEvent -FilterHashtable @{
            LogName = 'Microsoft-Windows-Diagnostics-Performance/Operational'
            Id = 100
            StartTime = $boot.ToLocalTime().AddMinutes(-2)
        } -MaxEvents $Limit -ErrorAction Stop)
    } catch {
        if ($_.FullyQualifiedErrorId -notlike 'NoMatchingEventsFound*') { throw }
    }
    $out.probe_status = 'not_available'
    foreach ($event in $events) {
        [xml]$xml = $event.ToXml()
        $fields = @{}
        foreach ($node in $xml.Event.EventData.Data) {
            $fields[$node.GetAttribute('Name')] = $node.InnerText
        }
        $start = [datetimeoffset]::MinValue
        if (-not [datetimeoffset]::TryParse($fields['BootStartTime'], [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::AssumeUniversal, [ref]$start)) { continue }
        # Reject historical events; tolerance accommodates different boot markers.
        if ([Math]::Abs(($start.UtcDateTime - $boot).TotalSeconds) -gt 120) { continue }
        $duration = 0L
        if (-not [long]::TryParse($fields['BootTime'], [ref]$duration)) { continue }
        if ($duration -le 0 -or $duration -gt 86400000) { continue }
        $out.boot_duration_ms = $duration
        $out.event_record_id = [string]$event.RecordId
        $out.probe_status = 'ok'
        break
    }
} catch {
    $out.probe_status = 'error'
} finally {
    $out.observed_at_utc = [datetime]::UtcNow.ToString('o')
    [pscustomobject]$out | ConvertTo-Json -Compress
}
if ($out.probe_status -eq 'error') { exit 1 }
