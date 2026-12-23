# Mini console — guida per Pietro v2.31 (23 dicembre 2026)

Oggi abbiamo aggiunto i test WUA al collaudo automatico Windows/Linux e un archivio SQLite per l'ultimo campione diagnostico di ciascun PC.

## Perché
Se arriva prima il messaggio delle 19:02 e poi quello delle 19:01, il secondo non deve riportare indietro lo stato. Il database confronta gli orari in un'unica operazione atomica. Anche i duplicati sono ignorati. Dopo 180 secondi il campione non viene più restituito come attuale.

## Come integrare
- Chiamare init_store(conn) durante la migrazione del database.
- Chiamare save_snapshot(conn, device_id, sample) nel ricevitore, usando l'identità autenticata, non quella dichiarata dal messaggio. Il chiamante gestisce commit e rollback.
- Chiamare read_snapshot(conn, device_id) solo dopo il controllo delle autorizzazioni; se il PC è offline mostrare stato non verificabile.
- Non confondere la ricezione di un heartbeat con il successo di un aggiornamento: serve la cronologia WUA.

## Verifica
Da backend: python -m unittest -v test_wua_activity
Il workflow esegue ora anche questi test. Il nuovo archivio non è ancora collegato agli endpoint e necessita di test specifici per duplicati, ordine inverso, scadenza, isolamento tra PC e rollback. Nessun PC aziendale è stato modificato.

## Decisioni
Conserviamo solo l'ultimo campione per dispositivo, non uno storico completo. Manteniamo la soglia di 180 secondi e l'orologio UTC; un orologio errato può impedire l'accettazione di campioni. Prossimo passo: test dell'archivio e integrazione transazionale nel ricevitore.
