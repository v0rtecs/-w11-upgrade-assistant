# Mini console Windows Update — v2.34 (26 dicembre 2026)

## Guida per Pietro
La dashboard deve distinguere un PC raggiungibile da un PC che sta installando aggiornamenti. Il nuovo modulo traduce l'ultimo campione diagnostico in uno stato leggibile. Se il computer non risponde, non mostra un vecchio aggiornamento come ancora in corso.

| Stato tecnico | Significato |
|---|---|
| busy | Installazione/disinstallazione rilevata |
| reboot_required | Riavvio richiesto |
| idle | Nessuna attività rilevata |
| unknown | Diagnostica assente, incompleta o scaduta |
| not_verifiable | PC non confermato online |

Il ritorno online non dimostra il successo dell'aggiornamento. La durata dell'avvio Windows è distinta dall'intervallo senza heartbeat.

## Integrazione
Dopo aver autorizzato l'accesso al dispositivo, chiamare project_wua(conn, device_id, online=online, now=now) usando lo stato di raggiungibilità calcolato dal server, non un valore fornito dal client. Il modulo non gestisce autenticazione o transazioni. La soglia di 180 secondi è ereditata dal validatore. Non usare il campione come prova di presenza online.

## Verifica
Dalla cartella backend: python -m unittest -v test_wua_projection
Quattro test: online, offline, scadenza, isolamento tra dispositivi. Test pubblicati ma non eseguiti in questa sessione.

## Limiti e prossimi passi
Il percorso del ricevitore non è stato identificato (app.py, server.py e main.py non trovati). Nessuna modifica agli endpoint, al workflow CI o ai PC aziendali. Integrare prima il ricevitore autenticato e poi la proiezione nell'API di lettura, aggiungere i test al CI e verificare su una postazione di laboratorio.
