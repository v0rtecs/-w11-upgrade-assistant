# Mini console Windows Update — guida per Pietro v2.27
19 dicembre 2026

## Il passo di oggi
WuaActivityWorker.ps1 separa la lettura di Windows Update dal ciclo principale dell'agent. Come un assistente che controlla gli aggiornamenti mentre il centralino continua a rispondere, il job lavora in un processo PowerShell separato. Non avvia aggiornamenti.

## Prova in laboratorio
Dalla radice del repository, in Windows PowerShell:
```powershell
. .\agent\WuaActivityWorker.ps1
$worker = New-WuaWorker -ProbePath (Join-Path (Get-Location) 'agent\Get-WuaActivity.ps1')
try {
    1..75 | ForEach-Object {
        $sample = Update-WuaWorker -Worker $worker
        if ($null -eq $sample) { Write-Host 'Stato sconosciuto' }
        else { $sample | ConvertTo-Json -Compress }
        Start-Sleep -Seconds 1
    }
} finally { Close-WuaWorker -Worker $worker }
```

Il worker avvia al massimo un job alla volta, tenta un nuovo campione ogni 60 secondi, elimina campioni oltre 180 secondi e tratta errori come stato sconosciuto. Il timeout di 10 secondi viene verificato quando il ciclo chiama Update-WuaWorker: non è una garanzia temporale assoluta. Avvio e rimozione dei job possono richiedere tempo. Non modificare le policy di esecuzione per aggirare blocchi.

## Integrazione successiva
Richiamare Update-WuaWorker nel ciclo dell'agent e aggiungere il campione all'heartbeat corrente, senza accodare campioni obsoleti. Sul backend verificare schema, timestamp, identità del PC e freschezza; distinguere connettività, attività, riavvio richiesto ed esito storico. Nessuna attività rilevata non significa aggiornamento riuscito.
Fonte: https://learn.microsoft.com/en-us/windows/win32/api/wuapi/nf-wuapi-iupdateinstaller-get_isbusy

## Limiti
Modulo autonomo pubblicato, non ancora collegato all'agent principale. Nessun test Windows eseguito. Verificare timeout, cleanup, frequenza del ciclo, uso di memoria, perdita rete e campioni nulli prima dell'integrazione. Nessun PC aziendale modificato.
