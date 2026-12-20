# Mini console Windows Update — 2.28 (20 dicembre 2026)

## Guida per Pietro
Il worker è il collega che controlla Windows Update mentre l'agent continua a comunicare. Oggi abbiamo corretto due rischi: un controllo terminato in ritardo poteva essere accettato se l'agent lo osservava solo dopo la conclusione; inoltre, se la rimozione del job falliva, il riferimento veniva perso e poteva partire un altro controllo. Ora il worker verifica la durata registrata dal job e mantiene il riferimento in caso di errore di pulizia durante il ciclo.

## Collaudo da fare su Windows 10/11
Usare una copia di laboratorio del worker e una sonda fittizia che restituisca JSON valido con schema_version=1, sampled_at_utc in UTC, wua_busy e wua_reboot_required booleani o null. Provare una sonda rapida, una che attenda 15 secondi e una che restituisca JSON non valido. Richiamare Update-WuaWorker periodicamente, anche dopo la conclusione della sonda lenta. Atteso: campione rapido accettato se entro soglia; lento e invalido scartati. Verificare anche la pulizia dei job e chiamare Close-WuaWorker al termine.

## Integrazione prevista
Inizializzare New-WuaWorker una volta, richiamare Update-WuaWorker nel ciclo heartbeat e chiudere il worker in finally. Trasmettere un campione corrente o null, mai trasformare null in false. Non accodare lo stato istantaneo per ritrasmissione tardiva; la cronologia degli esiti resta distinta. Il server dovrà verificare freschezza e ordine dei campioni.

## Limiti
La durata PSBeginTime/PSEndTime dipende dagli orari del job e non costituisce un timeout assoluto; la pulizia può bloccare temporaneamente il ciclo. Nessun test Windows eseguito oggi. L'agent principale non è stato modificato: non è stato possibile ottenere l'elenco della cartella agent tramite il connettore. La soglia di 10 secondi e la scelta conservativa di scartare risultati senza tempi validi sono decisioni di progetto da verificare. Nessuna modifica ai PC aziendali.

Riferimento: https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/start-job?view=powershell-5.1
