# Mini console — guida per Pietro v2.22 (13 dicembre 2026)

## Perché il collaudo va corretto
Windows e il server possono rappresentare lo stesso istante con `Z` oppure `+00:00`. Entrambi indicano UTC. Il test HTTP confrontava il testo anziché l'istante: il backend normalizza con `isoformat()`, quindi il test poteva fallire pur ricevendo il dato corretto.

## Cosa cambia
Il test confronta ora le date convertite in UTC tramite `parse_utc`. Restano invariati i controlli su identificativo del PC, numero di record e cache. Nessuna modifica al protocollo o ai PC.

## Come verificare
Dalla cartella backend, con Python 3.9 o successivo, eseguire `python -m unittest -v test_dashboard_reboots_http`. Il test usa un database temporaneo e un server locale. Un risultato OK conferma i quattro metodi di test, non il collaudo su Windows reale.

## Stato e limiti
Correzione verificata tramite lettura del sorgente, non ancora eseguita. La credenziale dashboard resta generale: non distribuire ai referenti CSA. Prossimi passi: eseguire i test in CI, verificare autorizzazioni per struttura, integrare la dashboard e collaudare l'Agent su Windows 10/11. L'intervallo heartbeat non equivale alla durata effettiva del riavvio.
