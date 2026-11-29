# Windows PowerShell 5.1. Laboratory installer; run elevated.
[CmdletBinding(SupportsShouldProcess)]
param(
 [Parameter(Mandatory=$true)][string]$ServerUrl,
 [Parameter(Mandatory=$true)][string]$TokenFile,
 [string]$ComputerId = $env:COMPUTERNAME
)
$ErrorActionPreference = 'Stop'
$uri = [Uri]::new($ServerUrl,[UriKind]::Absolute)
if ($uri.UserInfo -or $uri.Query -or $uri.Fragment -or ($uri.Scheme -ne 'https' -and -not ($uri.Scheme -eq 'http' -and $uri.IsLoopback))) { throw 'Invalid server URL' }
if ($ComputerId -cnotmatch '^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$') { throw 'Invalid computer ID' }
$tokenPath = (Resolve-Path -LiteralPath $TokenFile).ProviderPath
$root = (Resolve-Path -LiteralPath $PSScriptRoot).ProviderPath
# No shell interpolation; reject characters that could alter command-line parsing.
foreach ($value in @($uri.AbsoluteUri,$tokenPath,$root)) {
 if ($value -match '["\r\n]' -or $value.EndsWith('\')) { throw 'Unsafe argument' }
}
$exe = Join-Path $PSHOME 'powershell.exe'
$principal = New-ScheduledTaskPrincipal -UserId 'SYSTEM' -LogonType ServiceAccount -RunLevel Highest
foreach ($spec in @(
 @{Name='W11Monitor-Heartbeat'; Script='Send-W11Heartbeat.ps1'; Minutes=1; MaxSeconds=45},
 @{Name='W11Monitor-History'; Script='Send-W11UpdateHistory.ps1'; Minutes=5; MaxSeconds=120}
)) {
 $script = Join-Path $root $spec.Script
 if (-not (Test-Path -LiteralPath $script -PathType Leaf)) { throw 'Missing sender' }
 if (Get-ScheduledTask -TaskName $spec.Name -TaskPath '\' -ErrorAction SilentlyContinue) { throw "Task already exists: $($spec.Name)" }
}
foreach ($spec in @(
 @{Name='W11Monitor-Heartbeat'; Script='Send-W11Heartbeat.ps1'; Minutes=1; MaxSeconds=45},
 @{Name='W11Monitor-History'; Script='Send-W11UpdateHistory.ps1'; Minutes=5; MaxSeconds=120}
)) {
 $script = Join-Path $root $spec.Script
 $args = '-NoProfile -NonInteractive -File "{0}" -ServerUrl "{1}" -TokenFile "{2}" -ComputerId "{3}"' -f $script,$uri.AbsoluteUri,$tokenPath,$ComputerId
 $action = New-ScheduledTaskAction -Execute $exe -Argument $args -WorkingDirectory $root
 $repeat = New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(1) -RepetitionInterval (New-TimeSpan -Minutes $spec.Minutes)
 $boot = New-ScheduledTaskTrigger -AtStartup
 $settings = New-ScheduledTaskSettingsSet -MultipleInstances IgnoreNew -ExecutionTimeLimit (New-TimeSpan -Seconds $spec.MaxSeconds) -StartWhenAvailable -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries
 if ($PSCmdlet.ShouldProcess($spec.Name,'Register monitoring task')) {
  Register-ScheduledTask -TaskName $spec.Name -TaskPath '\' -Action $action -Trigger @($repeat,$boot) -Principal $principal -Settings $settings | Out-Null
 }
}
