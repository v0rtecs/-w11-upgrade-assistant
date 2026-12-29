# Mini console — guida per Pietro v2.37
29 dicembre 2026

## Cosa abbiamo costruito
L'adapter collega il messaggio periodico del PC (heartbeat) all'archivio Windows Update. Oggi aggiungiamo sei test automatici e li includiamo nel collaudo Windows/Linux.

## Perché serve
Un messaggio vecchio non deve sostituire uno recente. Il nome del dispositivo deve provenire dall'autenticazione del server, non dal contenuto del messaggio. Se il database fallisce, il ricevitore deve poter annullare tutta la transazione.

## Come verificare
Dalla cartella backend eseguire `python -m unittest -v test_wua_heartbeat_adapter`. I test coprono identità, storico e ordine, dati mancanti/scaduti, rollback, errori SQLite e identità assente. Consultare GitHub Actions per l'esito effettivo.

## Prossimo passo
Individuare il ricevitore HTTP autenticato, inizializzare lo schema e chiamare ingest_wua nella transazione esistente, usando un indicatore storico determinato dal protocollo verificato. L'adapter non autentica né aggiorna la raggiungibilità. Un heartbeat storico non deve aggiornare last_seen. Prima del pilota verificare anche la separazione tra durata avvio, intervallo senza contatto ed esito della cronologia Windows. Nessun test su PC aziendale effettuato oggi.
