# Mini console — guida per Pietro, 2.17 (8 dicembre 2026)

Oggi abbiamo preparato il collegamento in lettura fra lo storico dei riavvii e la futura dashboard. Il modulo reboot_history.py restituisce gli ultimi 50 riavvii di un PC, dal più recente, fino a 200 su richiesta.

## Cosa vedrai
Esempio: PC-07, intervallo fra heartbeat 155 secondi, durata Windows 48 secondi. Sono misure diverse: la prima include anche attese e rete, la seconda è la diagnostica Windows, non l'intero spegnimento e riavvio.

Se la diagnostica manca, la scheda mostra in attesa per i primi dieci minuti dal primo contatto, poi non disponibile. Una misurazione valida tardiva può ancora completarla. Nessun dato mancante viene trasformato in zero.

## Prova tecnica
Dalla directory backend, eseguire python -m unittest test_reboot_history -v. Il test usa un database temporaneo in memoria e non tocca i PC. Il modulo richiede il database già inizializzato e migrato da boot_events; non crea tabelle in lettura.

## Prossimo passo
Collegare la funzione a una rotta GET autenticata per singolo PC, verificando lato server i permessi dell'operatore, e poi alla scheda mobile. Il filtro SQL per PC non costituisce autorizzazione. Non esporre la funzione direttamente a Internet. Verificare anche quale dei backend esistenti riceve davvero gli heartbeat prima di integrare.

## Limiti
Soglia di dieci minuti e limite di 50/200 scelti come valori iniziali. Nessun endpoint o interfaccia modificati oggi. Test scritti ma non eseguiti in questa sessione. Nessuna distribuzione aziendale.
