# Mini console Windows Update — v2.10 (1 dicembre 2026)

## Guida semplice per Pietro
La sonda prima leggeva solo gli ultimi 100 eventi. Ora può leggere anche pagine più vecchie, senza caricare tutta la cronologia in memoria. Non installa aggiornamenti e non riavvia il PC.

## Prova su Windows di laboratorio
```powershell
.\Get-W11UpdateHistory.ps1 -Limit 100 -Offset 0
.\Get-W11UpdateHistory.ps1 -Limit 100 -Offset 100
```
`history_total` conta tutti gli eventi, anche disinstallazioni; `history_offset` indica la posizione richiesta; `next_offset` indica la prossima posizione. Le entries contengono solo installazioni: una pagina vuota non implica fine cronologia. Fermarsi quando next_offset raggiunge history_total. La chiamata senza Offset resta compatibile con il mittente attuale.

## Limiti e prossima integrazione
La cronologia può cambiare mentre si leggono le pagine: un offset non è un cursore stabile. Per il recupero automatico usare scansioni sovrapposte, deduplicazione lato server, controllo del totale e dell'identità degli eventi di confine; ricominciare se cambia la cronologia. Salvare il progresso solo dopo accodamento persistente; se la coda è piena non avanzare. Nessuna garanzia di recupero per eventi già cancellati da Windows. Il mittente non usa ancora Offset: il recupero automatico non è implementato. Test su Windows ancora necessari, inclusi cronologia vuota, pagina finale, offset oltre il totale e inserimenti concorrenti.

## Progetto complessivo
Agent e heartbeat comunicano con il backend; la dashboard legge i dati. La coda conserva gli esiti durante una disconnessione. Restano da integrare recupero automatico, stato installazione, metriche di riavvio, esiti nella dashboard e PWA installabile. Nessuna distribuzione aziendale prima del collaudo.
