# Mini console Windows Update — v2.32
24 dicembre 2026

## Cosa abbiamo costruito
L'agent invia heartbeat; il backend conserva separatamente l'ultimo campione Windows Update. Oggi abbiamo aggiunto quattro test automatici per l'archivio SQLite, senza modificare PC aziendali.

## Per Pietro
Un messaggio vecchio non deve cancellare quello nuovo. Un dato scaduto non significa che l'aggiornamento sia finito. Ogni computer ha il proprio stato. Se un salvataggio viene annullato, il database non deve conservarlo.

## Prova
Dalla cartella backend: `python -m unittest -v test_wua_snapshot_store`.
I test usano un database temporaneo in memoria, senza dati aziendali. Coprono ordine, duplicati, scadenza a 180/181 secondi, dati invalidi, isolamento e rollback. Non ancora eseguiti né inseriti nella CI.

## Prossimo passo
Collegare l'archivio al ricevitore autenticato, usando l'identità verificata del dispositivo e la transazione esistente. Esporre solo dati autorizzati; calcolare la freschezza al momento della lettura. Non confondere ritorno online con successo dell'aggiornamento. Dashboard e PWA ancora da integrare. La soglia di 180 secondi è una scelta provvisoria; resta necessario il collaudo Windows reale.
