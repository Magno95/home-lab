# Home-lab

**Inventario aggiornato il 7 dicembre 2026.** Le date in tabella indicano l’esito delle verifiche effettuate.

## Servizi sulla VM 101

| Servizio | Dove si raggiunge | Ultima evidenza documentata |
|---|---|---|
| Giorno · diario alimentare | [Apri Giorno](https://giorno.home.arpa) · dalla VM `127.0.0.1:8093/health` | **17 nov 2026** · versione 1.3.0, HTTPS valido e lettura etichette verificata nel sito pubblicato. SQLite sul volume `giorno-data`, backup all’avvio e ogni 24 ore, ultime 30 copie. [Scheda](docs/giorno.md) |
| My Expenses Hub · bilancio condiviso | [Apri My Expenses Hub](https://myexpenseshub.home.arpa) · dalla VM `127.0.0.1:8091` | **16 nov 2026** · app verificata prima e dopo la ricreazione del proxy. SQLite sul volume `expenses-data`, con backup locali e copia cifrata su Netsons. [Verifica del proxy](docs/giorno.md) |
| Caddy · proxy HTTPS delle due app | `192.168.1.201:443`, tramite i nomi delle app | **17 nov 2026** · HTTPS verificato anche sull’alias `giorno.myexpenseshub.home.arpa`. Accesso LAN/VPN con CA interna. [Configurazione](docs/tailscale.md) |
| Pi-hole + Unbound · DNS della LAN | [Pannello Pi-hole](http://192.168.1.201/admin/) · DNS su porta 53 TCP/UDP | **1 dic 2026** · verificato dal Mac il blocco su A e AAAA dei domini di Fullstory e del Meta Pixel. Google Tag Manager e gli endpoint Amplitude autorizzati risolvono, così come `giorno.home.arpa`. Pi-hole inoltra a Unbound sulla rete Docker interna. [Configurazione DNS](services/pihole/README.md) · [Blocco Fullstory](services/pihole/README.md#blocco-di-fullstory) |
| Tailscale · accesso remoto | Servizio di sistema `tailscaled` su `homelab-docker` | **29 ott 2026** · VM online e SSH via Tailscale riuscito dal Mac. **5 nov** · verificata la policy che consente Mac e iPhone verso l’homelab ed esclude l’iPad di lavoro. [Configurazione VPN](docs/tailscale.md) |
| Connettori Tapo e Ajax | VM 101, stack `tapo-ajax`. API locali su `127.0.0.1:8080/health` (Tapo) e `127.0.0.1:8082/v1/state` (Ajax). Ricevitore SIA su `192.168.1.201:12345/tcp` | **28 nov 2026, 09:21 CET** · health check HTTP 200 e SIA `up`. Ajax disattivato, Soggiorno in privacy con notifiche spente, Ingresso Retro in attesa. Ricezione della notifica di prova di Ingresso confermata dall’utente. [Scheda](docs/tapo-ajax.md#verifica-del-28-novembre-2026) |

## Servizi sulla VM 102

| Servizio | Dove si raggiunge | Ultima evidenza documentata |
|---|---|---|
| Home Assistant OS | [Home Assistant in LAN](http://192.168.1.37/) · indirizzo DHCP | **7 dic 2026** · Verificati nel Bagno la sorgente esterna a 18,5 °C e il margine di riapertura di 1 °C con obiettivo di 19 °C. Attivato il ritorno automatico a Riscaldamento per il Bagno. Provato il rientro da Automatica con obiettivo manuale a 18,5 °C e verificato il ripristino dei 19 °C della fascia corrente. **6 dic 2026** · Riattivata la sorgente di temperatura esterna dei caloriferi dopo il passaggio al firmware 1.4.9. Verificate le letture di Bagno (17,9 °C) e Studio (19,3 °C) sul sensore ambiente e sul rispettivo termostato. **5 dic 2026** · [Calorifero Studio](http://192.168.1.37/config/devices/device/9cfccbd88358330eb3f36f62716af0b9) abbinato in ZHA. Verificati obiettivo, batteria e uso del sensore ambiente dello Studio (19,3 °C sul sensore e sul termostato). [Calorifero Bagno](http://192.168.1.37/config/devices/device/dc2bc8635854342957253f9e0709e93d) abbinato in ZHA, con temperatura ambiente verificata a 19,1 °C sul sensore e sul termostato. Verificata la [plancia Riscaldamento](http://192.168.1.37/dashboard-riscaldamento/caloriferi) con accesso ai due calendari settimanali. Attivati i programmi di Bagno e Studio, con obiettivi verificati di 19,5 °C e 19 °C nelle fasce in corso. Verificati in [Storico sensori](http://192.168.1.37/storico-sensori) i grafici del termostato e le tabelle delle medie per le due stanze. **1 dic 2026** · Verificati in [Storico prese](http://192.168.1.37/storico-prese/totale) i consumi e i costi stimati per giorno, settimana e mese correnti, con grafici a barre giornalieri per il totale e per presa. Nella [vista Lavasciuga](http://192.168.1.37/storico-prese/lavasciuga) verificati il riconoscimento delle due fasi dai dati di potenza e i conteggi nei tre periodi. **29 nov 2026** · Presa stufetta assegnata al Bagno, con letture di potenza e consumi verificate. Sensori SONOFF di Bagno e Camera da letto abbinati in ZHA, con letture di temperatura, umidità e batteria verificate. Temperature di entrambe le stanze verificate nella [Panoramica](http://192.168.1.37/home/overview). Verificati i grafici di temperatura e umidità delle ultime 24 ore per Bagno e Camera da letto in [Storico sensori](http://192.168.1.37/storico-sensori). [Scheda](docs/home-assistant.md) |
| HomeKit Bridge · Prese Bagno | App Casa tramite il bridge `Prese Bagno` sulla LAN, `192.168.1.37:21063/tcp` | **5 dic 2026** · Calorifero Studio e Calorifero Bagno verificati nell’app Casa sul Mac, nella stanza Predefinita. **29 nov** · Presa stufetta visibile in Apple Casa, nella stanza Predefinita. **25 nov** · verificato lo spegnimento automatico dello scaldasalviette dopo un’ora. [Scheda](docs/home-assistant.md#apple-casa) · [Timer](docs/home-assistant.md#timer-dello-scaldasalviette) |

## Servizi da confermare sul Lenovo

| Servizio | Configurazione documentata | Verifica aperta |
|---|---|---|
| Dashboard di stato | [Dashboard in LAN](http://192.168.1.201:8090) per Ajax, Tapo, Pi-hole, Home Assistant e VM | Deploy da confermare. `/health` verifica l’app e `/api/status` riporta l’esito dei singoli controlli. [Guida](dashboard/README.md) |

## Infrastruttura e backup

| Componente | Configurazione documentata |
|---|---|
| Nodo Proxmox | Lenovo ThinkCentre M710q, i5-7500, 8 GB RAM, SSD NVMe 256 GB. **25 nov 2026** · console `192.168.1.202:8006` raggiunta in Chrome e accesso SSH dal Mac riuscito. [Console Proxmox](https://192.168.1.202:8006) · [Accesso SSH](docs/ssh.md) |
| VM Docker | Debian 13, VM 101, `192.168.1.201`, 2 core, 3 GB RAM e disco da 32 GB su `local-lvm`. Stack applicativi in `~/homelab/` nella home dell’utente di deploy. **25 nov 2026** · VM in esecuzione e RAM verificata da Proxmox. Il pannello Pi-hole risponde dal Mac. [Handoff](docs/HANDOFF.md) |
| Router e DNS | FRITZ!Box `192.168.1.1` gestisce DHCP e distribuisce Pi-hole come unico DNS IPv4. **25 nov 2026** · sullo stesso Mac Safari carica la pagina di accesso del router, mentre Chrome restituisce `ERR_ADDRESS_UNREACHABLE` anche in incognito. Fuori casa Tailscale instrada `192.168.1.0/24` e usa Pi-hole per `home.arpa`. [DNS LAN](services/pihole/README.md) · [Split DNS](docs/tailscale.md) |
| Backup VM e container | Snapshot Proxmox ogni notte alle **03:00, Europe/Rome**, su `/mnt/backup-usb` (circa 200 GB). Conservazione di 7 copie giornaliere e 4 settimanali. Archivio verificato integralmente il 15 ottobre, archivio delle 03:00 rilevato il 29 ottobre. [Backup](docs/backup.md) · [Riscontro del 29 ottobre](docs/tailscale.md) |
| Dati su HDD | `/mnt/data-usb` (circa 800 GB) ospita le cartelle per file personali e applicazioni. È una seconda partizione dello stesso Toshiba USB da 1 TB. I file salvati direttamente qui richiedono un backup distinto da quello delle VM. [Storage dati](docs/storage-dati.md) |

Per intervenire sul lab, consulta le [istruzioni per gli agenti](AGENTS.md), il [contesto operativo](docs/HANDOFF.md) e la [guida al deploy](docs/installare-un-servizio.md). Il [changelog](CHANGELOG.md) associa le modifiche ai tag Git. Per consultare una versione, usa `git switch --detach v1.0.0`. Per ripristinare un servizio, segui la procedura nella sua scheda.
