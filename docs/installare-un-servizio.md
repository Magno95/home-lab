# Installare un nuovo servizio nell’homelab

Il percorso ordinario è uno stack Docker Compose dedicato sulla VM Debian **101** (`docker`, `192.168.1.201`). Il nodo Proxmox è su `.202`. La repo applicativa conserva codice, Compose e procedura di rilascio. Questa cartella raccoglie le informazioni che servono a chi gestisce l’intero homelab.

Per indirizzare qui un agente, puoi inserire questo testo nell’`AGENTS.md` della repo applicativa sul Mac:

> Per installare o aggiornare questa app nell’homelab, leggi prima `/Users/magnonid/PersonalProjects/home-lab/docs/installare-un-servizio.md`. Segui poi la procedura di rilascio dell’app e aggiorna il README principale dell’homelab e la scheda del servizio.

## 1. Identifica destinazione e risorse prima di copiare file

Leggi la procedura di deploy della repo applicativa e controlla cosa fanno i suoi script. Identifica la release (commit o digest), il nome del progetto Compose, le dipendenze, i dati da conservare, la memoria e lo spazio richiesti. Per un servizio di rete, stabilisci chi deve raggiungerlo e da dove. [Giorno](giorno.md) è un esempio di app mantenuta in una repo separata.

Usa l’accesso SSH già configurato per la **VM** e verifica utente e home. Negli stack documentati compaiono sia `debian` sia `davide`. L’alias `homelab-pve` porta invece a **root sul nodo Proxmox**. Sul Mac segui le convenzioni della sessione per `rtk`. I comandi qui sotto si eseguono nella shell della VM. [Accessi e percorsi](HANDOFF.md#3-accessi)

```sh
hostname
id -un
pwd
printf '%s\n' "$HOME"
docker compose version
docker compose ls --all
docker ps -a --format 'table {{.Names}}\t{{.Status}}\t{{.Ports}}'
docker network ls
docker volume ls
ss -lntu
df -h "$HOME"
free -h
```

Scegli una directory `~/homelab/<servizio>/` e un nome progetto univoci. Se directory, progetto, nome DNS, porta o volume esistono già, identificane il proprietario prima di riusarli. Confronta i listener con le porte pubblicate da Docker. Controlla anche lo spazio sul filesystem che ospiterà immagini e dati, se diverso dalla home. Prima di intervenire su DNS o proxy, annota una verifica ripetibile di un nome esistente in Pi-hole e di un’app HTTPS già servita da Caddy.

## 2. Prepara release, segreti e dati

- **Release.** Esegui i test previsti dalla repo. Usa immagini versionate e rintracciabili, preferibilmente per digest, oppure costruisci da un commit preciso. Trasferisci nella directory del servizio soltanto i file di rilascio necessari. Conserva la configurazione e il riferimento all’immagine precedente per poterli riapplicare.
- **Segreti.** Documenta i nomi delle variabili in un file di esempio. Fornisci i valori sul server con il meccanismo privato dell’app. Se usa un `.env`, preservalo negli aggiornamenti e limita la lettura all’account di deploy (`0600`). Escludi segreti, dump e dati utente dal contesto di build, da Git e dai log.
- **Isolamento.** Usa una rete dedicata allo stack e privilegi minimi. Mantieni database e dipendenze sulla rete interna. Per un controllo HTTP dalla VM, se serve una porta host, associa esplicitamente `127.0.0.1:<porta-libera>:<porta-container>`. Evita rete host, modalità privilegiata e mount del socket Docker o della root per una normale app web.
- **Persistenza.** Assegna ai dati un volume stabile o una directory dedicata fuori dai file sostituiti a ogni release. Verifica proprietà e permessi per l’utente del container. Prima di una migrazione crea una copia coerente con gli strumenti del database e verificane la leggibilità e il ripristino in una destinazione separata.
- **Backup.** Per i dati sul disco della VM, controlla che il disco sia incluso nel job Proxmox e che l’ultimo backup sia riuscito. `/mnt/data-usb/applicazioni` è sul **nodo**. Per usarla dalla VM servono un collegamento esplicito, un controllo del mount effettivo e un backup dedicato. [Backup VM](backup.md) · [Storage dati](storage-dati.md)

## 3. Avvia lo stack e verificalo sulla VM

Preferisci il comando di deploy documentato dall’app dopo averne verificato destinazione e ambito. Per uno stack Compose semplice, entra nella sua directory e usa lo stesso nome progetto a ogni rilascio. Nell’esempio sostituisci `nome-app` con il nome verificato al primo passo. Se la repo usa file Compose o file di ambiente espliciti, passa le stesse opzioni in tutti i comandi.

```sh
progetto='nome-app'
docker compose -p "$progetto" config --quiet &&
  docker compose -p "$progetto" up -d
docker compose -p "$progetto" ps --all
```

La validazione silenziosa evita di stampare segreti interpolati. Verifica lo stato atteso di ciascun container, l’health check e una funzione reale dell’app. Se hai pubblicato un endpoint su loopback, provalo **dalla VM** usando la porta e il percorso effettivi. Per un worker, verifica l’elaborazione di un job di prova. Se un controllo fallisce, esamina i log del solo servizio interessato, oscurando i segreti prima di condividerli. Risolvi il problema prima di pubblicare il servizio.

## 4. Pubblica un’app web in LAN o VPN, se richiesto

1. Verifica la configurazione attiva di Caddy e la sua sorgente nella repo che gestisce il proxy. Salva la configurazione precedente e il record DNS interessato. Per il modello usato da Giorno, collega **solo il frontend da raggiungere** anche alla rete Docker del proxy, dopo averne verificato il nome. L’upstream di Caddy è il nome o alias Docker univoco del servizio e la sua porta interna. Il loopback dentro Caddy punta a Caddy stesso.
2. Aggiungi il solo hostname richiesto, per esempio `nome-app.home.arpa`, mantenendo TLS interno e le restrizioni LAN/VPN del sito. Valida il Caddyfile candidato con `caddy validate` nell’ambiente del proxy prima del reload. Dopo il reload controlla che il container legga la versione nuova e che il sito preesistente risponda ancora. Un bind mount di un singolo file può continuare a puntare alla vecchia versione dopo una sostituzione atomica. [Caso documentato](giorno.md)
3. Aggiungi in Pi-hole il solo record locale necessario verso `192.168.1.201`. Verifica sia la risposta di Pi-hole sia la risoluzione attraverso il resolver normale di un client autorizzato. Da quel client apri l’URL HTTPS con verifica del certificato attiva. Per l’accesso remoto, ripeti il test fuori LAN con Tailscale connesso. Registra quali percorsi hai verificato davvero.
4. Mantieni l’esposizione entro il pubblico richiesto. Per il normale deploy interno bastano il proxy e il DNS esistenti. Port forwarding sul router, accesso pubblico, variazioni ai grant Tailscale o ai resolver del Mac aziendale sono interventi distinti. Se emerge una di queste necessità, chiarisci con l’utente quale accesso serve prima di ampliare il perimetro. [Accessi autorizzati e split DNS](tailscale.md)

## 5. Rollback e consegna

Se il deploy compromette un servizio esistente, annulla le sole modifiche DNS/proxy di questo rilascio, preserva eventuali modifiche concorrenti, valida e ricarica il proxy. Ripeti i controlli DNS e HTTPS annotati al primo passo. Per una prima installazione puoi fermare il nuovo progetto con `docker compose -p "$progetto" stop` dalla sua directory. Conserva i volumi ed evita `down -v` e le pulizie globali Docker.

Per un aggiornamento, verifica che la release precedente possa leggere lo schema attuale prima di riavviarla con la configurazione salvata. Se serve ripristinare il database, sospendi le scritture, conserva una copia dello stato corrente e verifica il backup separatamente. Concorda con l’utente l’eventuale perdita di scritture prima di sostituire dati di produzione.

Aggiorna l’inventario nel [README principale](../README.md) con lo stato effettivo dopo il rilascio o il rollback, la data e l’esito delle verifiche. Crea o aggiorna la scheda `docs/<servizio>.md`. Riporta repo sorgente e comando di aggiornamento, release, VM/utente/directory e progetto Compose, URL e pubblico previsto, porte e reti, dati e backup, health check e rollback. Chiudi con data, prove eseguite, esiti ed eventuali verifiche ancora aperte. Nella repo applicativa mantieni il rimando a questa guida accanto al comando di deploy.
