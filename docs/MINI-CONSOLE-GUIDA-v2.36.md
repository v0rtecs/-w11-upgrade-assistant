# Mini console – guida per Pietro v2.36 (28 dicembre 2026)

Il nuovo modulo backend/wua_heartbeat_adapter.py collega il messaggio periodico del PC all'archivio diagnostico esistente. Non è ancora collegato al ricevitore HTTP.

## Come funziona
Il server autentica il PC, distingue i messaggi storici da quelli correnti e passa l'identità verificata al modulo. Il campo proposto è wua_activity. Un campione valido e più recente viene salvato; uno vecchio, duplicato o assente non sostituisce il precedente. Dopo 180 secondi la proiezione lo considera scaduto. Il modulo non decide se il PC è online e non conferma il successo di un aggiornamento.

## Collegamento da effettuare
Inizializzare init_store durante la migrazione del database. Nel ricevitore autenticato, dentro la stessa transazione del salvataggio heartbeat, chiamare:
```python
from wua_heartbeat_adapter import ingest_wua
ingest_wua(conn, authenticated_device_id, payload,
           historical=is_historical, now=received_at_utc)
```
Il flag deve provenire dalla classificazione verificata dal server, non da un campo arbitrario del client. Il chiamante gestisce commit e rollback. Un errore SQLite deve propagarsi; False indica nessun nuovo campione, non un errore di connessione. Non aggiornare la presenza con messaggi storici.

## Collaudo pilota
Verificare campione recente, duplicato, fuori ordine, scaduto, storico, assente e rollback. Verificare che un PC offline non mostri uno stato corrente. Poi provare aggiornamento e riavvio su un PC di laboratorio e confrontare durata avvio, intervallo senza contatto ed esito nella cronologia Windows. Solo dopo collegare la PWA via HTTPS con autenticazione.

## Limiti
Il sorgente del ricevitore non è stato individuato nella ricerca di oggi. Il nome del campo è una proposta da confrontare con l'Agent. Il modulo non è stato eseguito né integrato. Nessun PC modificato.
