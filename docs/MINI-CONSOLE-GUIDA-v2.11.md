# Mini console — guida 2.11 (2 dicembre 2026)

## Perché misurare il riavvio
Un PC che non comunica per due minuti non è necessariamente spento per due minuti.
Il nuovo modulo reboot_metrics.py separa il tempo tra due messaggi ricevuti dal
server dal tempo tra l'avvio di Windows e la rilevazione dell'agent.
Esempio: ultimo messaggio 19:00, avvio 19:01, rilevazione 19:01:50,
ricezione 19:02. Intervallo messaggi 120 s; avvio-rilevazione 50 s.
Non sommare questi valori. La durata effettiva di avvio resta sconosciuta.

## Come provarlo
Con Python 3.9+ dalla cartella backend eseguire:
    python -m unittest test_reboot_metrics -v
Quattro test sintetici: caso normale, stesso avvio, primo contatto e orologi incoerenti.
Non richiede accesso a PC aziendali. I test sono scritti, non eseguiti in questa sessione.

## Integrazione ancora necessaria
Il database attuale conserva last_seen_utc come ora osservata dal client, non
come ora di ricezione del server. Non usarla per calcolare il gap di ricezione.
Aggiungere una colonna nullable last_received_at_utc e una tabella di misure,
aggiornandole nella stessa transazione del cambio boot. I record storici senza
ricezione precedente devono mantenere gap nullo. Non usare heartbeat ritardati
o rifiutati per calcolare le misure. Non attribuire automaticamente un reboot
a Windows Update. Per la durata di avvio valutare evento Diagnostics-Performance
100, correlato alla sessione di avvio; se assente, mostrare non disponibile.

## Recupero cronologia (lavoro ancora aperto)
La sonda 2.10 accetta Offset, ma il mittente legge ancora solo la prima pagina.
Un offset persistente da solo non è sicuro: nuovi eventi spostano gli indici.
Progettare una scansione con sovrapposizione e identificativi stabili, salvataggio
durabile prima di avanzare, deduplicazione lato server e segnalazione esplicita
di cronologia troncata. Non promettere recupero di eventi cancellati da Windows.

## Stato
Modulo di calcolo autonomo, non ancora collegato al server o alla dashboard.
Nessuna modifica ai computer aziendali. Prossimo passo: migrazione SQLite
compatibile con i database esistenti e test di integrazione.
