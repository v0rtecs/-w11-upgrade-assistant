# Mini console Windows Update — guida per Pietro v2.20 (11 dicembre 2026)

## Cosa cambia
La dashboard può chiedere al server lo storico dei riavvii di un computer. Non deve più leggere direttamente il database. Il server restituisce la durata dell'avvio Windows, l'intervallo tra heartbeat e lo stato della misurazione. Sono grandezze diverse, non da sommare.

## Come provarlo in laboratorio
Avviare il servizio dashboard esistente sulla porta locale 8766 con database già inizializzato e token W11_DASHBOARD_TOKEN di almeno 32 caratteri. Da PowerShell sul server, con il token già impostato nell'ambiente:
```powershell
$headers = @{ Authorization = "Bearer $env:W11_DASHBOARD_TOKEN" }
Invoke-RestMethod -Uri 'http://127.0.0.1:8766/api/v1/devices/PC-TEST/reboots?limit=10' -Headers $headers
```
Sostituire PC-TEST con l'identificativo effettivo (codificato per URL se necessario). Il limite predefinito è 50, massimo 200. Un elenco vuoto non prova che il computer esista. La durata è in millisecondi; null significa dato mancante. Pending indica attesa, unavailable indica almeno dieci minuti senza dato, available indica dato acquisito.

## Sicurezza
La credenziale attuale consente la consultazione dell'intero parco: solo laboratorio/IT, mai distribuirla ai referenti CSA o incorporarla nella PWA. Il servizio resta su loopback; non esporlo direttamente. Prima dell'accesso mobile servono HTTPS, identità individuali e autorizzazioni per struttura sul server. L'API è in sola lettura e non esegue riavvii.

## Collaudo da eseguire
- Senza token o con token errato: 401.
- Con token valido e ID noto: 200, storico ordinato dal più recente.
- Limite 0, 201, duplicato o non numerico: 400.
- ID senza storico: 200 con elenco vuoto.
- Database non disponibile: 503.
- POST: 405.
- Verificare che /api/v1/dashboard continui a funzionare.
- Verificare che i dati di due PC non vengano mescolati.

## Prossimo passo
Eseguire test HTTP automatici con database temporaneo; introdurre autorizzazioni individuali prima della PWA. Nessun collaudo su Windows reale eseguito in questa sessione.
