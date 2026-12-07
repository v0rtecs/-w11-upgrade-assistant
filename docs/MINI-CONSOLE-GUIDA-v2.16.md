# Mini console Windows Update — 2.16 (7 dicembre 2026)

## Guida semplice per Pietro
L'agent pianificato manda un piccolo messaggio al server ogni minuto. Ora può aggiungere la durata dell'avvio misurata da Windows (evento diagnostico 100). Se il dato non è ancora pronto, il messaggio normale parte comunque; il prossimo tentativo può completare lo storico. Il server conserva la prima durata valida per un riavvio già osservato. Un primo contatto assoluto non dimostra un riavvio.

Esempio: ultimo contatto 19:00, nuovo avvio 19:01, primo contatto 19:02, evento diagnostico disponibile 19:03. La console potrà mostrare 120 secondi tra contatti e, per esempio, 48 secondi di avvio Windows. Non sono la stessa misura e non vanno sommati. Il ritorno dell'agent non garantisce che tutte le applicazioni siano operative.

## Modifica
Send-W11Heartbeat.ps1 richiama Get-W11BootPerformance.ps1 se presente e se la sonda di identità ha avuto successo. Confronta gli istanti UTC, valida la durata intera positiva (massimo 24 ore) e inserisce boot_metric nel JSON esistente. Errori diagnostici non bloccano il normale invio, salvo eventuali blocchi della sonda stessa. I redirect HTTP sono disabilitati. Il backend heartbeat_server.py inoltra già il payload a record_heartbeat, che arricchisce reboot_observations. Nessuna modifica allo schema in questa versione.

## Prova in laboratorio (non ancora eseguita)
Usare Windows PowerShell 5.1, un server di prova HTTPS con credenziali individuali e una directory protetta da scrittura degli utenti non amministratori. Non usare l'installer legacy W11MonitorAgent: ha un protocollo diverso. Tenere i tre script Send-W11Heartbeat, Get-W11BootIdentity e Get-W11BootPerformance nella stessa cartella protetta. Non distribuire in produzione.

Eseguire Get-W11BootPerformance.ps1 per verificare il JSON. Eseguire Send-W11Heartbeat.ps1 con -ServerUrl e -TokenFile (file protetto, non condividere il token). Verificare un primo contatto, riavviare solo il PC di laboratorio, inviare di nuovo e ripetere dopo la comparsa dell'evento 100. Controllare sul server:
```sql
SELECT computer_id, boot_id, heartbeat_gap_seconds, boot_duration_ms
FROM reboot_observations ORDER BY first_received_at_utc DESC;
```
Casi attesi: evento assente -> heartbeat normale; evento valido tardivo -> stessa riga completata; evento di altro avvio -> ignorato; invio ripetuto -> nessun duplicato; sonda mancante -> heartbeat normale. Verificare anche durata del polling e timeout della task (45 secondi). La sonda usa una tolleranza preesistente di 120 secondi per associare l'evento Windows all'avvio: da collaudare con riavvii ravvicinati e avvio rapido.

## Limiti e prossimi passi
Il polling diagnostico avviene a ogni heartbeat valido; misurare il carico e valutare cache e timeout indipendente. Non è implementato lo stato esplicito di indisponibilità dopo 10 minuti. La dashboard non è ancora collegata a questa misura. Il repository contiene due agent con protocolli diversi: consolidare il percorso pianificato e proteggere directory e token prima di qualsiasi esecuzione SYSTEM. Prossimo passo: test end-to-end del ricevitore e visualizzazione dello storico, poi rilevazione installazione in corso e PWA. Nessun test Windows eseguito né PC aziendale modificato.
