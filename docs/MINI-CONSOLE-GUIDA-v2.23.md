# Mini console — guida per Pietro v2.23 (14 dicembre 2026)

## Cosa abbiamo aggiunto
GitHub Actions è il collaudatore automatico del progetto. Quando cambia il backend, avvia due ambienti temporanei (Linux e Windows), installa Python 3.12 ed esegue i test dello storico riavvii, delle misurazioni tardive e delle richieste HTTP. Non contatta i PC aziendali e non distribuisce software.

## Come vedere il risultato
Apri la scheda Actions del repository, seleziona Backend tests e apri una esecuzione. Verde significa che i controlli previsti sono passati; rosso indica un errore da esaminare nei log. Se disponibile, Run workflow permette di avviare manualmente il controllo. Le modifiche ai soli documenti non attivano il workflow.

## Prova locale
Dalla cartella backend:
`python -m unittest -v test_boot_metric_enrichment test_reboot_history test_dashboard_reboots_http`

## Scelte e limiti
Python 3.12, due sistemi operativi, limite di dieci minuti per job, permessi repository in sola lettura e nessuna credenziale aziendale. Il workflow non installa l'Agent e non verifica Windows Update reale. I test HTTP usano una porta locale e un database temporaneo. Le versioni delle Actions sono riferimenti major, da fissare a SHA verificati prima di un uso produttivo. La credenziale dashboard resta generale: non distribuirla ai referenti. Prima della produzione servono autorizzazioni per struttura, HTTPS e collaudo su Windows 10/11. L'intervallo heartbeat non coincide con la durata effettiva del riavvio.

## Prossimo passo
Leggere gli esiti CI, correggere eventuali errori e poi integrare le autorizzazioni individuali degli operatori.
