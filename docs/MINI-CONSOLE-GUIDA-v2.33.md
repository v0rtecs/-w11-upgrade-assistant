# Mini console Windows Update — v2.33 (25 dicembre 2026)

## Guida per Pietro
Il server conserva l'ultimo stato Windows Update di ogni PC. Oggi abbiamo incluso i quattro test dell'archivio nel collaudo automatico Windows e Linux. Non è ancora una prova su PC aziendali.

## Prossimo collegamento: contratto di integrazione
1. Autenticare l'agent e ricavare l'identità del dispositivo dalla credenziale, non dal JSON non verificato.
2. Inizializzare init_store(conn) durante la migrazione del database.
3. Nel ricevitore, dopo la validazione dell'heartbeat, passare il campione WUA opzionale a save_snapshot(conn, device_id, sample, now). Usare la stessa transazione del salvataggio heartbeat; il chiamante gestisce commit e rollback. Un campione assente, scaduto o duplicato non deve impedire un heartbeat valido. Un errore SQLite deve invece causare rollback e risposta di errore, consentendo il retry.
4. Separare i messaggi storici dalla prova di presenza online: una ritrasmissione dalla coda non deve aggiornare la raggiungibilità come se fosse un heartbeat fresco.
5. Nell'API, applicare prima le autorizzazioni per struttura, poi leggere read_snapshot(conn, device_id, now). Un campione oltre 180 secondi è sconosciuto. Se il PC è offline, non presentare il dato come stato corrente.
6. Il ritorno online non prova il successo dell'aggiornamento: serve la cronologia WUA. La durata di avvio e l'intervallo tra heartbeat sono metriche distinte.

## Verifica
Dalla cartella backend: `python -m unittest -v test_wua_snapshot_store`.
GitHub Actions esegue ora anche questo modulo su Windows e Linux con Python 3.12. Esito da verificare.

## Limiti
Il ricevitore non è stato modificato oggi; il contratto sopra è una proposta da verificare sul sorgente reale. Nessuna modifica ai PC aziendali. Soglia di 180 secondi mantenuta dalle versioni precedenti.
