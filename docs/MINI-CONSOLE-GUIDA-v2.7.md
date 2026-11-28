# Mini console Windows Update — guida 2.7 (28 novembre 2026)

## Cosa abbiamo costruito
Il PC invia due messaggi separati: heartbeat (sono raggiungibile) e cronologia (questi sono gli esiti registrati da Windows Update). Il nuovo Send-W11UpdateHistory.ps1 legge la sonda esistente in un processo separato, aggiunge l'identità del PC e invia il JSON all'endpoint /api/v1/update-history. Non installa aggiornamenti e non riavvia il PC.

## Perché
Un PC raggiungibile non implica che gli aggiornamenti siano riusciti. Il backend conserva gli esiti e scarta i duplicati. Un errore della sonda viene comunicato separatamente da una cronologia vuota.

## Prova in laboratorio
Usare Windows PowerShell 5.1, i due script nella stessa cartella, un backend di prova già configurato con credenziali individuali e un file token protetto da ACL NTFS. Per connessioni remote usare HTTPS con certificato valido; HTTP solo in loopback. Non usare credenziali di produzione.

    powershell.exe -NoProfile -File .\Send-W11UpdateHistory.ps1 -ServerUrl https://monitor.example.org -TokenFile C:\ProgramData\W11Monitor\token.txt -ComputerId PC-TEST

Sostituire l'indirizzo di esempio e usare l'identità registrata. Codice di uscita 0: invio e lettura riusciti; 1: invio o preparazione falliti; 2: errore della sonda comunicato al server. Il campo inserted indica quanti nuovi record sono stati archiviati.

## Collaudo da eseguire
- Invio valido e secondo invio senza nuovi aggiornamenti: inserted deve essere zero al secondo invio.
- Token errato o appartenente ad altro PC: rifiuto.
- Server non raggiungibile: codice 1, senza esposizione del token.
- Errore della sonda: codice 2 se il server lo registra.
- Redirect HTTP: non seguirlo.
- Verificare titoli Unicode e timestamp sul database.

## Limiti e prossimi passi
Il mittente è a esecuzione singola: nessuna pianificazione o coda persistente è ancora installata. Una futura attività pianificata separata dall'heartbeat potrà riprovare ogni 5 minuti; la finestra di 100 record non garantisce recupero completo dopo lunghe interruzioni. Serve una strategia di recupero e un limite di durata per la sonda COM. Il timeout HTTP non limita la durata della sonda. Il codice non è ancora collaudato su Windows reale. Prossimi passi: test integrato, pianificazione con protezione da sovrapposizioni, misurazione dei tempi di riavvio e visualizzazione degli esiti nella dashboard. Distinguere sempre tempo senza heartbeat, tempo dall'avvio al primo contatto e durata di boot misurata da Windows. Nessuna distribuzione aziendale prima del collaudo e delle verifiche di sicurezza.
