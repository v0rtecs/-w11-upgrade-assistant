# Mini console — guida per Pietro v2.35 (27 dicembre 2026)

Oggi i quattro test della proiezione WUA entrano nel collaudo automatico Windows e Linux. La proiezione traduce i dati tecnici in uno stato leggibile sul telefono. Un PC offline non può mostrare un vecchio aggiornamento come attuale; un PC online con campione scaduto (oltre 180 secondi) mostra stato sconosciuto. I dati di un altro PC non devono essere riutilizzati.

## Come verificare
Apri la scheda Actions del repository, cerca Backend tests e controlla entrambi i job. In locale, dalla cartella backend: `python -m unittest -v test_wua_projection`. I test usano SQLite in memoria e non modificano PC aziendali.

## Prossimo collegamento
L'API deve autenticare l'operatore, verificare l'accesso alla postazione, calcolare la raggiungibilità dal heartbeat recente e chiamare `project_wua(conn, device_id, online=online)` usando la connessione al database. La risposta deve mantenere separati raggiungibilità, diagnostica WUA, esito storico e durata avvio. Il ritorno online non dimostra il successo dell'aggiornamento. Il modulo non autorizza da solo l'accesso: il chiamante deve farlo prima.

## Limiti
Configurazione CI aggiornata, esito non ancora verificato. Nessun endpoint o agent modificato oggi. Prima del pilota occorre verificare il ricevitore autenticato, il salvataggio dei campioni e l'API reale. La soglia di 180 secondi rimane invariata.
