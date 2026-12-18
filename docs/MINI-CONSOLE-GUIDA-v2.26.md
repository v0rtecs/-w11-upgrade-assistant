# Mini console Windows Update — guida per Pietro v2.26
18 dicembre 2026

Il collaudo push del commit a9ed0bd88e0087e172fe75a878409ee6817dd6e1 risulta completato con successo. Non è un collaudo dei PC aziendali.

## Nuova sonda
Dal PC Windows di laboratorio, nella cartella del repository, eseguire:
```powershell
powershell.exe -NoProfile -File .\agent\Get-WuaActivity.ps1
```
Non modificare le policy di esecuzione per aggirare eventuali blocchi. La sonda legge due proprietà COM di Windows Update e restituisce JSON; non avvia scansioni, installazioni o riavvii.

- wua_busy: true = installazione o disinstallazione WUA rilevata; false = nessuna attività rilevata da questa API; null = lettura non riuscita.
- wua_reboot_required: true = Windows Update segnala riavvio necessario; false = non segnalato; null = sconosciuto.
- sampled_at_utc: istante di campionamento UTC.

Non confondere false con PC aggiornato: altre fasi o motori possono non essere rilevati. Il risultato dell'aggiornamento resta nella cronologia. Fonte: https://learn.microsoft.com/en-us/windows/win32/api/wuapi/nf-wuapi-iupdateinstaller-get_isbusy

## Proposta per integrazione
Campionare ogni 60 secondi in un processo separato con timeout di 10 secondi, senza bloccare heartbeat. Trasmettere solo l'ultimo campione, non riprodurre campioni vecchi dalla coda. Sul server usare anche l'ora di ricezione; dopo 180 secondi senza campioni freschi mostrare stato sconosciuto. Mantenere connettività, attività e necessità di riavvio come indicatori distinti. Non dedurre un riavvio da una semplice perdita di rete: verificare cambio di boot.

## Collaudo ancora da fare
Windows 10 e 11: PC inattivo, aggiornamento già pianificato, riavvio richiesto, errore COM, timeout, perdita rete e ritorno online. Confrontare con Impostazioni e cronologia; misurare latenza e risorse. Non avviare aggiornamenti su PC di produzione per il test. La sonda non è ancora collegata ad agent, backend o PWA. Nessun test Windows eseguito in questa sessione.
