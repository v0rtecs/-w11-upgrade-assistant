# Mini console — guida per Pietro v2.38 (30 dicembre 2026)

Oggi abbiamo collegato il ricevitore HTTP reale (`backend/heartbeat_server.py`) all'archivio Windows Update. Il server accetta la diagnostica corrente solo da dispositivi con credenziali individuali, con heartbeat recente (0–180 secondi), non duplicato e non dichiarato storico. I vecchi agent con token condiviso continuano a usare il percorso heartbeat precedente, ma non possono scrivere la nuova diagnostica.

## Perché una transazione?
Il salvataggio del contatto e della diagnostica deve riuscire insieme. `boot_events.py` ora lascia al chiamante la gestione della transazione quando questa è già aperta. In caso di errore SQLite il ricevitore risponde 503 e annulla la transazione.

## Come verificare
Da una copia di laboratorio del repository, entrare in `backend` ed eseguire `python -m unittest discover -v`. Verificare anche via HTTP un heartbeat con token individuale e campione WUA valido, poi un duplicato, un campione scaduto e un errore di scrittura simulato. Controllare la tabella `wua_snapshot`. Non usare dati o token aziendali nei test. Il server ascolta solo su loopback; per accesso remoto occorre un proxy HTTPS con controllo accessi.

## Cosa manca
Il mittente `agent/Send-W11Heartbeat.ps1` non invia ancora `wua_activity`. Il vecchio agent `W11MonitorAgent.ps1` usa un protocollo diverso. Va collegato il worker al mittente effettivamente installato, poi esposta la diagnostica nella dashboard autenticata. La protezione appena introdotta riguarda la diagnostica WUA, non risolve ancora la raggiungibilità falsa dovuta a heartbeat storici: `record_heartbeat` può aggiornare last_received_at_utc per osservazioni vecchie ma crescenti. Separare storico e presenza prima del pilota. Durata avvio, intervallo senza contatto ed esito aggiornamento restano misure distinte. Nessun test eseguito in questa sessione, nessun PC modificato.
