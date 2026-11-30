# Mini console Windows Update — guida 2.9 (30 novembre 2026)

## Cosa cambia
La cronologia viene salvata in una piccola coda locale prima dell'invio. Se la rete manca, i file rimangono sul PC. Alla successiva esecuzione si inviano fino a cinque pacchetti, dal più vecchio. Si elimina un file soltanto dopo conferma positiva del server. Se la conferma si perde, il database già deduplica i record ripetuti.

## Dove e sicurezza
La cartella history-queue-ID è accanto al file token. Prima del test verificare che la directory padre e tutti i file siano modificabili soltanto da SYSTEM e amministratori fidati; non usare percorsi condivisi o scrivibili da utenti ordinari. Non contiene il token, ma contiene identificativi e titoli degli aggiornamenti. Non cambiare identità o destinazione del server senza gestire la coda precedente. Nessuna modifica alle attività pianificate esistenti.

## Prova in laboratorio
1. Con un PC di prova e credenziale dedicata, rendere irraggiungibile il server di test e lanciare il mittente.
2. Verificare che un file JSON rimanga nella coda e che il mittente segnali errore.
3. Ripristinare la rete e rilanciare: verificare conferma, eliminazione dei file inviati e record nel database.
4. Simulare una conferma persa e verificare che il reinvio non duplichi i record.
5. Provare due esecuzioni concorrenti, un file non valido e una coda piena.

## Limiti
Massimo 500 pacchetti pronti, fino a 2 MiB ciascuno; non è una quota disco globale. Se piena, si tenta di svuotarla senza salvare il campione corrente e si segnala errore. Un pacchetto rifiutato blocca i successivi: richiede intervento, non cancellazione automatica. File temporanei lasciati da arresti improvvisi richiedono verifica manuale. Non recupera eventi mai letti dalla sonda (ultimi 100 record); non garantisce assenza assoluta di perdite. Il codice non è ancora collaudato su Windows. Prossimi passi: test automatici, gestione pacchetti rifiutati, cursore storico e misurazione reboot.
