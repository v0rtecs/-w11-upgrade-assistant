# Mini console Windows Update — guida 2.8 (29 novembre 2026)

## Cosa cambia
Due attività pianificate di Windows lanciano i mittenti separatamente: heartbeat ogni minuto e cronologia ogni cinque minuti, entrambe anche all'avvio. Non occorre lasciare aperta una finestra. La cadenza di un minuto è una scelta iniziale compatibile con il trigger nativo; i 30 secondi restano un obiettivo futuro.

## Sicurezza e prova
Solo laboratorio, PowerShell 5.1 elevato. Prima di eseguire, collocare tutti gli script e il token in directory locali protette: solo SYSTEM e amministratori fidati devono poter modificare script, directory e token. Verificare ACL e certificato HTTPS. Non usare cartelle scrivibili da utenti ordinari: le attività girano come SYSTEM. L'installer non configura né verifica le ACL. Usare una credenziale di prova. Non aggirare le policy di esecuzione.
    
    .\Install-W11MonitorTasks.ps1 -ServerUrl https://monitor.example.org -TokenFile C:\ProgramData\W11Monitor\token.txt -ComputerId PC-TEST -WhatIf

Rimuovere -WhatIf solo dopo verifica. L'installer rifiuta attività già presenti. Se la seconda registrazione fallisce, la prima può rimanere installata: verificare entrambe. Non installa aggiornamenti e non riavvia il PC.

## Controlli
    Get-ScheduledTask -TaskName W11Monitor-*
    Get-ScheduledTaskInfo -TaskName W11Monitor-Heartbeat
    Get-ScheduledTaskInfo -TaskName W11Monitor-History

Verificare ripetizione, avvio senza login, ritorno dopo rete assente e assenza di istanze sovrapposte. Limiti di esecuzione: 45 secondi heartbeat, 120 secondi cronologia; verificare anche terminazione dei processi figli. Il codice 2 della cronologia indica errore della sonda comunicato al server. Non equivale a un aggiornamento fallito.

## Rimozione
    Unregister-ScheduledTask -TaskName W11Monitor-Heartbeat -Confirm
    Unregister-ScheduledTask -TaskName W11Monitor-History -Confirm

## Limiti
Non ancora provato su Windows. Nessuna coda persistente: si ritenta alla prossima esecuzione, ma oltre 100 record si possono perdere eventi. Il heartbeat esistente richiede inoltre un controllo sui redirect prima della produzione. Prossimi passi: collaudo, recupero persistente, misurazione reboot e integrazione esiti nella dashboard.
