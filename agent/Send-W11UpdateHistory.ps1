# Windows PowerShell 5.1+. Read-only history sender; run separately from heartbeat.
[CmdletBinding()]
param(
 [Parameter(Mandatory=$true)][string]$ServerUrl,
 [Parameter(Mandatory=$true)][string]$TokenFile,
 [string]$ComputerId = $env:COMPUTERNAME,
 [ValidateRange(1,100)][int]$Limit = 100,
 [ValidateRange(1,60)][int]$TimeoutSeconds = 10
)
$ErrorActionPreference = 'Stop'
try {
 $base = [Uri]::new($ServerUrl, [UriKind]::Absolute)
 if ($base.UserInfo -or $base.Query -or $base.Fragment) { throw 'Invalid server URL' }
 if ($base.Scheme -ne 'https' -and -not ($base.Scheme -eq 'http' -and $base.IsLoopback)) { throw 'HTTPS required' }
 if ($ComputerId -cnotmatch '^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$') { throw 'Invalid computer ID' }
 $uri = [Uri]::new($base.AbsoluteUri.TrimEnd('/') + '/api/v1/update-history')
 $token = [IO.File]::ReadAllText($TokenFile).Trim()
 if ($token.Length -lt 32 -or $token.Length -gt 512 -or $token -match '\s') { throw 'Invalid token' }
 # Isolate the probe: it exits with code 1 when history cannot be read.
 $probe = Join-Path $PSScriptRoot 'Get-W11UpdateHistory.ps1'
 $raw = & (Join-Path $PSHOME 'powershell.exe') -NoProfile -NonInteractive -File $probe -Limit $Limit
 $probeExit = $LASTEXITCODE
 $payload = ($raw -join "`n") | ConvertFrom-Json
 if ($payload.schema_version -ne 1 -or $payload.probe_status -notin @('ok','error')) { throw 'Invalid probe response' }
 if (($probeExit -ne 0) -and ($payload.probe_status -ne 'error')) { throw 'Probe failed' }
 $payload | Add-Member -NotePropertyName computer_id -NotePropertyValue $ComputerId
 $body = [Text.Encoding]::UTF8.GetBytes(($payload | ConvertTo-Json -Depth 6 -Compress))
 if ($body.Length -gt 2097152) { throw 'Batch too large' }
 # Store before sending. Directory must already be protected like the token.
 $queue = Join-Path (Split-Path -Parent ([IO.Path]::GetFullPath($TokenFile))) ('history-queue-' + $ComputerId)
 [IO.Directory]::CreateDirectory($queue) | Out-Null
 $lock = [IO.File]::Open((Join-Path $queue 'queue.lock'), 'OpenOrCreate', 'ReadWrite', 'None')
 try {
  $pending = @(Get-ChildItem -LiteralPath $queue -Filter '*.json' -File)
  $full = $pending.Count -ge 500
  if (-not $full) {
  $name = [DateTime]::UtcNow.ToString('yyyyMMddHHmmssfffffff') + '-' + [Guid]::NewGuid().ToString('N')
  $tmp = Join-Path $queue ($name + '.tmp')
  $ready = Join-Path $queue ($name + '.json')
  [IO.File]::WriteAllBytes($tmp, $body)
  [IO.File]::Move($tmp, $ready)
  }
  $sent = 0
  foreach ($item in @(Get-ChildItem -LiteralPath $queue -Filter '*.json' -File | Sort-Object Name | Select-Object -First 5)) {
   if ($item.Length -gt 2097152) { throw 'Invalid queued batch' }
   $queued = [IO.File]::ReadAllBytes($item.FullName)
   $check = [Text.Encoding]::UTF8.GetString($queued) | ConvertFrom-Json
   if ($check.computer_id -cne $ComputerId) { throw 'Queued identity mismatch' }
   $response = Invoke-RestMethod -Uri $uri.AbsoluteUri -Method Post -Headers @{Authorization=('Bearer '+$token)} -Body $queued -ContentType 'application/json; charset=utf-8' -TimeoutSec $TimeoutSeconds -MaximumRedirection 0 -ErrorAction Stop
   if ($response.status -ne 'ok') { throw 'Unexpected server response' }
   Remove-Item -LiteralPath $item.FullName -ErrorAction Stop
   $sent++
  }
  if ($full) { throw 'Queue was full; current sample skipped' }
  [pscustomobject]@{success=$true; computer_id=$ComputerId; probe_status=$payload.probe_status; batches_sent=$sent; pending=@(Get-ChildItem -LiteralPath $queue -Filter '*.json' -File).Count} | ConvertTo-Json -Compress
 } finally { $lock.Dispose() }
 if ($payload.probe_status -eq 'error') { exit 2 }
 exit 0
} catch {
 [pscustomobject]@{success=$false; computer_id=$ComputerId; error_code='UPDATE_HISTORY_SEND_FAILED'} | ConvertTo-Json -Compress
 exit 1
}
