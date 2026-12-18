# Read-only Windows Update activity probe; standalone laboratory script.
$ErrorActionPreference = 'Stop'
$session = $null
$installer = $null
$systemInfo = $null
$busy = $null
$reboot = $null
try {
    $session = New-Object -ComObject Microsoft.Update.Session
    $installer = $session.CreateUpdateInstaller()
    $busy = [bool]$installer.IsBusy
} catch {
    $busy = $null
} finally {
    if ($null -ne $installer) { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($installer) }
    if ($null -ne $session) { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($session) }
}
try {
    $systemInfo = New-Object -ComObject Microsoft.Update.SystemInfo
    $reboot = [bool]$systemInfo.RebootRequired
} catch {
    $reboot = $null
} finally {
    if ($null -ne $systemInfo) { [void][Runtime.InteropServices.Marshal]::ReleaseComObject($systemInfo) }
}
[ordered]@{
    schema_version = 1
    sampled_at_utc = [DateTime]::UtcNow.ToString('o')
    wua_busy = $busy
    wua_reboot_required = $reboot
} | ConvertTo-Json -Compress
