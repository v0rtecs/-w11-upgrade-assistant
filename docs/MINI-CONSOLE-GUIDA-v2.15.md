# Mini console Windows Update — guida per Pietro 2.15 (6 dicembre 2026)

Il server può ora completare una scheda di riavvio già registrata quando Windows rende disponibile la durata diagnostica. Non deve aspettare questa durata per segnalare il ritorno online.

Esempio: il PC torna online alle 19:02; alle 19:04 arriva una misura di 48000 millisecondi (48 secondi). Il server completa la stessa scheda, senza creare un secondo riavvio.

## Contratto effettivo
Il campo facoltativo boot_metric dell'heartbeat contiene probe_status, boot_id e boot_duration_ms, usando i nomi già presenti nella sonda Get-W11BootPerformance.ps1. Esempio:
```json
{"computer_id":"PC-TEST","probe_status":"ok","boot_id":"2026-12-06T19:02:00Z","observed_at_utc":"2026-12-06T19:04:00Z","boot_metric":{"probe_status":"ok","boot_id":"2026-12-06T19:02:00Z","boot_duration_ms":48000}}
```
Il backend accetta soltanto un identificativo di avvio coincidente e una durata intera positiva fino a 24 ore. La prima misura valida viene conservata. Dati mancanti o non validi non impediscono la registrazione dell'heartbeat. Un heartbeat obsoleto non aggiorna la misura. La prima osservazione di un dispositivo non viene trasformata in un riavvio.

## Prova
Da backend: python -m unittest test_boot_metric_enrichment -v
I test sono stati scritti, non eseguiti in questa sessione.

## Limiti
Il mittente PowerShell deve ancora includere boot_metric; la dashboard deve ancora visualizzarlo. Gli stati pending/unavailable e la soglia di 10 minuti proposti nella versione 2.14 non sono implementati. La durata diagnostica non equivale al tempo totale di indisponibilità. Prima del pilota occorrono test su Windows 10/11, verifica dell'associazione evento-avvio e autenticazione individuale con HTTPS. Nessun PC aziendale è stato modificato.
