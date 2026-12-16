# Mini console Windows Update — guida per Pietro v2.25
16 dicembre 2026

## Cosa cambia
Il server ora controlla i permessi prima di restituire lo storico e filtra anche elenco e contatori. Un referente vede solo i PC delle sedi assegnate; l'IT vede tutti. Le assegnazioni sono stabilite sul server, non dall'Agent o dal telefono.

## Prova in laboratorio
Creare fuori dal repository un file JSON con questa struttura (sostituire il segnaposto con un segreto casuale distinto di almeno 32 caratteri ASCII):
```json
{"assignments":{"PC-TEST":"site-a"},"operators":[{"token":"SOSTITUIRE_CON_SEGRETO_CASUALE","role":"site_reader","sites":["site-a"]}]}
```
Generare un segreto con Python: `python -c "import secrets; print(secrets.token_urlsafe(32))"`.
Proteggere il file con permessi di lettura limitati all'account del servizio. Non inserirlo in Git, nella PWA o nei log. Impostare W11_OPERATOR_CONFIG al percorso assoluto del file e avviare dashboard_api.py con il database di laboratorio. La configurazione viene letta all'avvio; per revocare un token rimuoverlo e riavviare il servizio. La modalità configurata non accetta il vecchio token generale. Senza configurazione resta la modalità legacy di laboratorio.

## Verifiche
Dalla cartella backend: `python -m unittest -v test_dashboard_reboots_http test_operator_scope`.
Con un token di referente, GET /api/v1/dashboard mostra solo la sede assegnata e i suoi contatori. GET /api/v1/devices/PC-TEST/reboots restituisce lo storico autorizzato; un PC non autorizzato restituisce 404. Un token sconosciuto restituisce 401.

## Limiti
Questa è autenticazione tecnica a token statici, non un login individuale aziendale completo. I segreti sono in chiaro nel file protetto; servono gestione sicura, scadenza, audit, autenticazione centralizzata e HTTPS prima dell'accesso mobile. Non esporre la porta 8766. Non usare dati aziendali per il collaudo. Nessun comando remoto viene aggiunto. I nuovi test sono scritti; verificare l'esito CI prima di considerare l'integrazione collaudata.
