# Mini console Windows Update — guida per Pietro v2.30 (22/12/2026)

Oggi abbiamo aggiunto quattro test automatici al validatore Windows Update. Un test è un controllo ripetibile: gli passiamo dati inventati e verifichiamo che il server li interpreti correttamente.

## Prova
Dalla radice del repository, con Python installato:
```sh
cd backend
python -m unittest -v test_wua_activity
```
Non richiede Windows, accesso ai PC o installazione di aggiornamenti.

## Cosa controlliamo
- Campioni di 0 e 180 secondi validi; 181 secondi e orari futuri respinti.
- Attività in corso, riavvio richiesto, inattività e stato sconosciuto.
- Tipi errati, orari senza fuso, campi mancanti.
- Compatibilità con assenza del campione.

## Prossima integrazione (proposta, non implementata)
L'heartbeat trasporta un campione opzionale. Il server valida il campione e confronta il timestamp con l'ultimo accettato per quel dispositivo, atomicamente nella stessa transazione. Un campione precedente o identico non deve sostituire quello più recente. La dashboard ricalcola la validità al momento della lettura: dopo 180 secondi lo stato diventa sconosciuto, anche se il PC è online. Un PC offline non ha uno stato attuale verificabile. L'esito dell'aggiornamento deriva dalla cronologia, non dalla sola riconnessione.

I test sono pubblicati ma non ancora eseguiti in CI. Il controllo dei campioni fuori ordine e il collegamento al ricevitore restano da implementare. Nessuna modifica ai PC aziendali.
