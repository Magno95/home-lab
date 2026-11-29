# Istruzioni per gli agenti dell’home-lab

- All’inizio del lavoro leggi il [riepilogo principale](README.md) per identificare servizi, dipendenze e verifiche aperte. Per i dettagli consulta la scheda del servizio interessato.
- Prima di chiudere ogni intervento che aggiunge, aggiorna, ferma, rimuove o ripristina un servizio, aggiorna il README nello stesso intervento. Applica la stessa regola a modifiche di VM, rete, DNS, VPN, proxy, storage e backup, anche quando il deploy parte da una repo applicativa.
- Aggiorna la riga interessata e la data dell’inventario. Riporta il servizio, dove gira, come raggiungerlo e l’esito datato del controllo effettuato. Se lo dismetti, rimuovilo dai servizi operativi. Mantieni i dettagli di deploy e rollback nella scheda collegata.
- Aggiorna il riepilogo anche quando una verifica in sola lettura conferma o corregge lo stato. Usa una prova pertinente, come una risposta HTTPS, lo stato del container o l’esito del job di backup. Se il controllo è impedito, conserva la data dell’ultima verifica riuscita e indica cosa resta da confermare. Un file Compose da solo documenta la configurazione.
- Mantieni fuori dal riepilogo credenziali, token, contenuto dei file `.env`, chiavi private e dati personali delle app.

## Commit, versioni e ripristino

- Committa ogni modifica intenzionale al repository, anche se riguarda solo la documentazione. Raggruppa le modifiche correlate in un commit con un messaggio che descriva cosa cambia e lascia fuori le modifiche estranee all’intervento.
- Verifica le modifiche e controlla il diff in staging prima del commit. Escludi dal repository credenziali, token, chiavi private, file `.env`, backup e dati personali. Versiona eventuali esempi di configurazione con valori fittizi o vuoti.
- Aggiorna [`CHANGELOG.md`](CHANGELOG.md) nello stesso intervento. Registra le modifiche in `Non rilasciato` e, al rilascio, spostale sotto la versione e la data corrispondenti.
- Dopo le verifiche pertinenti, marca il commit di rilascio con un tag annotato `vMAJOR.MINOR.PATCH` coerente con il changelog. Usa `PATCH` per correzioni compatibili, `MINOR` per aggiunte compatibili e `MAJOR` per modifiche incompatibili. Pubblica `main` e il tag sul repository privato `Magno95/home-lab`.
- Per annullare una modifica già condivisa su `main`, usa `git revert` e registra il ripristino nel changelog. Per ripristinare anche un servizio in esecuzione, segui la procedura nella sua scheda e aggiorna l’inventario con l’esito della verifica.
