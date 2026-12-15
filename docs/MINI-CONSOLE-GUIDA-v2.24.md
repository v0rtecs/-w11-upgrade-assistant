# Mini console — guida per Pietro 2.24 (15 dicembre 2026)

Il primo collaudo GitHub Actions (run 49369303999) è terminato con successo su Windows e Linux. Verifica il backend, non Windows Update reale.

## Chi può vedere cosa
Abbiamo aggiunto un modulo separato che decide quali computer un operatore può consultare. Un amministratore IT può vedere tutti i PC; un referente vede solo le sedi assegnate. Un PC senza sede è invisibile al referente. Ruoli sconosciuti e agent non possono consultare dati. Anche i contatori sono ricalcolati dopo il filtro: non devono rivelare il numero di PC delle altre sedi.

Esempio: con un PC online nella sede A e uno senza contatto nella sede B, il referente A vede un solo PC online e zero senza contatto.

## Prova in laboratorio
Dalla cartella backend: python -m unittest -v test_operator_scope
I quattro test sono inclusi anche nel workflow CI aggiornato.

## Limiti
Il modulo non è ancora collegato alle richieste HTTP. Il token dashboard esistente rimane generale, solo per laboratorio. Le identità e le assegnazioni dovranno provenire da una fonte affidabile sul server, non dal browser o dagli agent. Occorre applicare il controllo anche agli endpoint di dettaglio prima di interrogare il database. Nessuna esposizione a Internet, nessuna distribuzione aziendale. Il prossimo passo è integrare autenticazione e autorizzazione lato server, con test HTTP negativi.
