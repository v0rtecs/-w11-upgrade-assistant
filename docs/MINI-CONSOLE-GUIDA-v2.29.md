# Mini console — guida per Pietro v2.29 (21 dicembre 2026)

Il server deve distinguere un computer raggiungibile da un computer che sta installando aggiornamenti. Il nuovo modulo backend/wua_activity.py valida il campione prodotto dal worker PowerShell. Non modifica ancora il ricevitore heartbeat.

## Contratto proposto
Campo opzionale wua_activity nel prossimo heartbeat in diretta: oggetto con schema_version=1, sampled_at_utc (ISO 8601 con fuso), wua_busy e wua_reboot_required (booleani o null). Non inserire il campione nella coda persistente degli eventi storici. Un agent precedente può ometterlo. Il ricevitore dovrà conservare separatamente il tempo di ricezione e impedire che campioni fuori ordine sovrascrivano quelli recenti. Un heartbeat senza campione non deve prolungare la validità del precedente.

## Interpretazione
- busy: attività di installazione o disinstallazione WUA rilevata.
- reboot_required: riavvio richiesto, se non risulta attività positiva.
- idle: entrambi i segnali sono esplicitamente falsi.
- unknown: campione assente, malformato, futuro, più vecchio di 180 secondi o insufficiente.

La validità va ricontrollata anche quando si apre la dashboard. Se il PC non è raggiungibile, mostrare solo l'ultimo stato storico, non uno stato attuale. Il ritorno online non prova il successo dell'aggiornamento: serve la cronologia Windows Update. IsBusy non misura download o percentuale di avanzamento.

## Prova manuale dal repository
`cd backend`, poi `python -c "from wua_activity import activity_label; print(activity_label(None))"` deve stampare unknown.

## Prossimo passo
Collegare il worker al ciclo heartbeat e il validatore al ricevitore; aggiungere test automatici per campioni scaduti, null, futuri, duplicati e fuori ordine. Nessun PC aziendale modificato. Modulo non ancora collaudato. Soglia conservativa di 180 secondi, senza tolleranza per orologi futuri: verificare sincronizzazione NTP prima del pilota.

Riferimento Microsoft: https://learn.microsoft.com/en-us/windows/win32/api/wuapi/nf-wuapi-iupdateinstaller-get_isbusy
