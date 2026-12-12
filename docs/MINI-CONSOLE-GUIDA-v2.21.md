# Mini console Windows Update — guida per Pietro v2.21
12 dicembre 2026

## Cosa abbiamo costruito
Il computer comunica con il server tramite heartbeat. Il server conserva i riavvii in SQLite. La dashboard chiede lo storico tramite una API. Oggi aggiungiamo un collaudo automatico di questa ultima comunicazione: una richiesta HTTP vera, ma solo sul computer di laboratorio.

## Come provarlo
Con Python 3.9 o successivo, dalla radice del repository:
```powershell
cd backend
python -m unittest -v test_dashboard_reboots_http
```
Il test crea un database temporaneo con due PC fittizi, avvia il server su una porta locale libera e lo spegne al termine. Non usa credenziali reali né modifica il database aziendale. Quattro metodi verificano autenticazione mancante, separazione dei record e divieto di cache, cinque richieste con parametri errati, percorso inesistente e rifiuto di POST.

## Come leggere i risultati
200 = richiesta riuscita; 400 = parametri errati; 401 = credenziale mancante o non valida; 404 = percorso inesistente; 405 = metodo non consentito. OK alla fine di unittest significa che i controlli previsti sono passati, non che l'intero prodotto è pronto.

## Limiti e prossimi passi
I test sono stati scritti ma non eseguiti in questa sessione. La credenziale dashboard resta generale: la separazione dei record non equivale ad autorizzazioni per struttura. Non esporre direttamente il servizio; servono HTTPS e autenticazione individuale prima della distribuzione. La porta casuale e il database temporaneo sono scelte di collaudo per evitare interferenze. Prossimi passi: eseguire i test, aggiungere controlli di autorizzazione per struttura, collegare la dashboard e collaudare Windows 10/11. Nessun PC aziendale modificato.
