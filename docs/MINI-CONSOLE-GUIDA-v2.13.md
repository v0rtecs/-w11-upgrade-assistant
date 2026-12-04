# Mini console Windows Update — 2.13 (4 dicembre 2026)

## Perché
Il tempo fra due heartbeat non equivale alla durata del riavvio: comprende anche attese, rete e avvio dell'agent. La nuova sonda legge la durata BootTime dell'evento 100 di Diagnostics-Performance, in millisecondi. È una metrica di avvio Windows, non dell'intero ciclo spegnimento-riaccensione.

## Prova su un PC di laboratorio
Aprire Windows PowerShell 5.1 nella cartella agent, con un account autorizzato a leggere il registro eventi:
```powershell
.\Get-W11BootPerformance.ps1
```
Non modifica impostazioni, non installa aggiornamenti e non riavvia il PC.

Il JSON contiene boot_id (orario avvio UTC), boot_duration_ms, event_record_id, observed_at_utc e probe_status:
- ok: evento compatibile con l'avvio corrente;
- not_available: nessun evento compatibile trovato; riprovare dopo alcuni minuti;
- error: errore di accesso o lettura; codice uscita 1.

Esempio simulato: 48000 ms = 48 secondi. Il valore assente resta null, non zero.

## Decisioni e limiti
Ricerca limitata a 20 eventi di default; tolleranza di 120 secondi fra BootStartTime e LastBootUpTime, da validare su Windows 10/11, avvio rapido e riavvii ravvicinati. La tolleranza non garantisce associazione univoca. BootTime comprende anche la fase post-boot secondo la diagnostica Windows. Nessun dato viene inviato dalla nuova sonda.

## Collaudo ancora da eseguire
Verificare evento presente, assente, registro non accessibile, evento di un avvio precedente, avvio rapido e due riavvii ravvicinati. Confrontare BootTime con XML dell'evento in Visualizzatore eventi. Nessun test Windows eseguito in questa sessione.

## Prossimo passo
Integrare la sonda nell'agent periodico e consentire al backend di aggiornare boot_duration_ms per lo stesso computer e boot_id anche dopo il primo heartbeat. Non sovrascrivere valori validi con null; autenticare il computer e validare il dato. Verificare anche che boot_events.py sia effettivamente invocato dal server: è un modulo di archiviazione, non un endpoint. Esporre poi le tre metriche separate nella dashboard.
