# Handoff home lab — contesto per il prossimo agente

Preparato il **16 ottobre 2026**, fuso **Europe/Rome**. Questo file riassume
documentazione e configurazioni presenti nel progetto; durante la preparazione
non sono stati eseguiti accessi al Lenovo né controlli live. Le ultime verifiche
infrastrutturali documentate risalgono al **15 ottobre 2026**. Non scambiare uno
stato storico o una configurazione prevista per una verifica attuale.

## 1. Da dove partire e come lavorare

- Per installare un nuovo servizio da una repo applicativa, seguire la [guida al deploy per agenti](installare-un-servizio.md).
- Progetto sul Mac: `/Users/magnonid/PersonalProjects/home-lab`.
- Leggere questo file, poi i documenti specifici prima di intervenire.
- Preferenza dell'utente: operazioni via **SSH**, browser per verifiche visive.
- L'accesso root permanente al nodo è già autorizzato e va mantenuto anche a
  fine intervento; non ripetere la vecchia procedura con chiavi temporanee.
- Non leggere o riportare password, token, file `.env` o chiavi private nei
  recap/log. Le credenziali sono state impostate privatamente dall'utente.
- Non modificare DNS e VPN del Mac aziendale. Non esporre dashboard e servizi
  personali su Internet; accesso previsto in LAN e, in futuro, VPN.
- Prima di cambiare dischi, rete o servizi di produzione, rilevare lo stato
  effettivo e predisporre backup e possibilità di ripristino.
- Seguire le istruzioni AGENTS della sessione e `/Users/magnonid/.codex/RTK.md`:
  comandi shell con prefisso `rtk`, output contenuto e ricerche mirate.
- In questa sessione `git status` restituisce «not a git repository»:
  verificare la presenza di un repository prima di assumere branch/commit/remote.

## 2. Mappa della rete e dell'hardware

| Elemento | Indirizzo / risorse | Stato documentato |
|---|---|---|
| FRITZ!Box 7590 AX | `192.168.1.1`, FRITZ!OS 8.25 | Router/gateway e DHCP |
| Lenovo / nodo `pve` | `192.168.1.202/24`, `pve.home.arpa` | Proxmox operativo |
| VM **101**, `docker` | `192.168.1.201/24`, Debian 13, 2 core, 3 GB RAM, 32 GB su `local-lvm` | Pi-hole + Unbound installati e verificati |
| VM **102**, Home Assistant OS | `http://192.168.1.37/` via DHCP, 2 vCPU, 2 GiB RAM, 32 GiB su `local-lvm` | **25 nov 2026** · ZHA sul canale 20 con SONOFF MG24, primo sensore SONOFF SNZB-02D abbinato e letture verificate. [Scheda](home-assistant.md) |
| HDD USB Toshiba | 1 TB, due partizioni ext4 | Backup e area dati configurati |

Lenovo ThinkCentre M710q (codice 10MQS0KP00), **Intel i5-7500**, 8 GB RAM,
SSD NVMe Toshiba KXG50ZNV256G da 256 GB. Non è un Intel N100.
Proxmox installato il 9 ottobre su `/dev/nvme0n1`, ext4, boot EFI.
Versioni rilevate dopo gli aggiornamenti: pve-manager **9.2.21**, kernel
**7.0.14-23-pve**; non sono una lettura live di oggi. Repository Debian trixie
e `pve-no-subscription` attivi, repository enterprise disabilitati.
BIOS: virtualizzazione e VT-d abilitati, accensione al ritorno della corrente.

**Evitare IP duplicati:** le vecchie VM di prova sul Mac con `.200`/`.201`
devono restare spente quando tali IP sono usati sul Lenovo.

## 3. Accessi

Dal Mac, nodo Proxmox:

```bash
rtk ssh homelab-pve
```

- Alias per `root@192.168.1.202:22`, chiave `~/.ssh/homelab_pve_ed25519`.
- Host key dedicata in `~/.ssh/homelab_pve_known_hosts`, controllo rigoroso.
- Impronta Ed25519 verificata: `SHA256:21ubhWJaulupskmsWUB9X9w3gxP8HhjF92lZgzIZZnk`.
- `IdentitiesOnly yes`, `IdentityAgent none`; forwarding agent/X11/porte
  disabilitato per questa chiave. Non copiare la chiave nel progetto.
- UI Proxmox: `https://192.168.1.202:8006`.
- File dell'HDD raggiungibili anche con `sftp homelab-pve`.

**Accesso VM da chiarire:** l'installazione Pi-hole usa utente `debian` e
`/home/debian/homelab/pihole`; la guida dashboard usa
`davide@192.168.1.201` e `~/homelab`. Non assumere che siano lo stesso account
o percorso. La guida Pi-hole non conferma una chiave SSH personale nella VM.
Controllare utenti e directory effettivi prima di copiare file. La console
Proxmox è l'alternativa documentata; non reimpostare password per una normale
verifica. Dettagli: [ssh.md](ssh.md).

## 4. DNS di produzione: Pi-hole + Unbound

Compose locale: `services/pihole/docker-compose.yml`.
Percorso installato documentato: `/home/debian/homelab/pihole/` nella VM 101.

- Pi-hole: `http://192.168.1.201/admin/`; DNS TCP/UDP 53 e HTTP 80 pubblicati
  esclusivamente su `.201`.
- Rete Docker `dns`, `172.30.0.0/24`: Unbound `.2`, Pi-hole `.3`.
- Unico upstream Pi-hole: `172.30.0.2#53`. Unbound non pubblica porte host.
- Resolver Debian sul loopback mantenuto; gateway e DNS IPv4 del sistema `.1`.
- Persistenza Pi-hole: `./etc-pihole:/etc/pihole`; non cancellare questa cartella.
- Immagini fissate a digest: per aggiornare scegliere e verificare nuovi digest.
- Versioni all'installazione: Core 6.4.3, Web 6.6, FTL 6.7.1.
- Liste StevenBlack e HaGeZi Multi Normal (mirror GitLab del manutentore),
  231.335 regole al 13 ottobre; numero storico, destinato a cambiare.
- VM e Docker all'avvio; container `restart: unless-stopped`. Ripartenza dopo
  riavvio completo del Lenovo già verificata.
- `proxmox-bootstrap.yml` è una copia storica senza password, non il percorso
  corrente per gestire la VM; riferimento `cicustom` esterno già rimosso.

FRITZ!Box configurato il 13 ottobre: DNS locale DHCPv4 `.201`, DNSv4 Internet
preferito e alternativo entrambi `.201`, senza fallback pubblico. **Esiste un
solo DNS: Lenovo e VM 101 devono restare accesi per risolvere nuovi nomi.**
DHCP `.33–.100`, lease 10 giorni. DNSv6 via RA e server DHCPv6 disattivati,
SLAAC/ULA mantenuti; DNSv6 Internet del provider invariati. Ricontrollare il
percorso DNS se viene attivata connettività IPv6 Internet. Non inoltrare
Unbound/Pi-hole verso il router creando un ciclo.

Verifiche documentate: DNS UDP/TCP, DNSSEC valido, `dnssec-failed.org` rifiutato,
domini pubblicitari bloccati e filtro verificato anche attraverso il router.
VPN, DNS cifrati/manuali e Relay privato possono aggirare il filtro.

Ripristino DNS in caso di necessità: router `http://192.168.1.1`, DNS locale
IPv4 a `.1`, DNSv4 Internet del provider; riconnettere i client per rinnovare
la configurazione. Dettagli: [guida Pi-hole](../services/pihole/README.md).

## 5. Storage, backup e salute HDD

HDD **Toshiba MQ04UBF100**, seriale **Z7EUSCT7S**, normalmente da lasciare
collegato. Era `/dev/sda`: il nome può cambiare, verificare UUID e seriale.

| Area | Mount host | UUID | Uso |
|---|---|---|---|
| ~200 GB, ext4 `homelab-backup` | `/mnt/backup-usb` | `7162e160-d161-4f33-9ab3-d8544abf421a` | Storage `backup-usb`, solo backup |
| ~800 GB, ext4 `homelab-data` | `/mnt/data-usb` | `53bd1b4d-e53f-4787-9d04-1c87d70d6d3f` | Storage `data-usb`, `images,rootdir` |

Entrambi i mount sono in `/etc/fstab` tramite UUID, con `nofail` e timeout
10 secondi; storage limitati a `pve`, con **`is_mountpoint 1`**. Preservare
questa protezione: evita di scrivere sull'SSD quando l'HDD è assente.

Backup di tutte le VM/container **ogni giorno alle 03:00 Europe/Rome**,
modalità snapshot, Zstandard, conservazione **7 giornalieri e 4 settimanali**.
Backup automatico del 15 ottobre riuscito; archivio manuale successivo delle
11:47:50 verificato integralmente con decompressione e `vma verify`.
**Nessun ripristino completo con avvio è ancora documentato**: farlo su VM
isolata, senza conflitti di IP con il DNS in produzione.

Divisione 200/800 eseguita il 15 ottobre conservando i backup, verificati con
SHA-256. Copie preoperazione, configurazioni e resoconti sono sul nodo in
`/var/lib/homelab/repartition-20261015/`, con file in `files/`; non rimuoverli
come normale pulizia. Il backup locale iniziale del 13 ottobre era sull'SSD
in `/var/lib/vz/dump/`; non confonderlo con i backup esterni successivi.

Area dati: `backup-personali/`, `foto-video/`, `applicazioni/`, gestite da root.
Nessuna condivisione SMB/NFS o integrazione applicativa ancora documentata;
nessun disco dati aggiunto alla VM Docker. **Le cartelle generiche sull'HDD
non sono incluse automaticamente nei backup delle VM.** Le due partizioni
sono sullo stesso disco e non forniscono protezione dal guasto fisico.
Secondo HDD da 1 TB previsto per copia settimanale scollegata/altrove,
ancora da collegare, identificare e configurare.

SMART esteso: primo tentativo interrotto; secondo completato senza errori
il 15 ottobre alle 01:31:29, confermato alle 09:37. Zero settori
riallocati/pendenti/non correggibili, CRC storico invariato a 2.
Esito salvato sul nodo: `/var/lib/homelab/hdd-smart-test.json`.
Sorgente locale: `scripts/hdd-smart-test.py`; copia sul nodo in
`/var/lib/homelab/hdd-smart-test.py`. Avvia un test lungo con controllo
temporaneo: non eseguirlo per una semplice lettura dello stato.

Prima di scollegare l'HDD, verificare assenza di backup/test/utilizzatori e
smontare **entrambi** i mount. Dopo una riconnessione senza riavvio, montare
entrambi e verificare lo stato degli storage. La vecchia sezione di
scollegamento in `backup.md` mostra solo il mount backup: dopo la divisione
va considerata anche la partizione dati.

Dettagli: [backup.md](backup.md), [storage-dati.md](storage-dati.md).

## 6. Dashboard e integrazioni

Il progetto contiene `dashboard/`: FastAPI/Python 3.13, frontend statico,
Compose con rete host, utente `1000:1000`, mount `/:/host:ro`, porta **8090**.
Endpoint `/health` per la disponibilità dell'app; `/api/status` per lo stato
aggregato dei servizi. Un `/health` positivo non prova che tutti i servizi
siano raggiungibili. Timeout probe predefinito 3 s, cache 4 s.

Il README principale elenca sulla VM anche `tapo-ajax` dal progetto separato
`tapo-ajax-connector`, porte 8080, 8082 e 12345. Il suo codice/configurazione
non è qui: non dedurre protocollo o esposizione della 12345 dal solo numero.
**Il deploy effettivo di dashboard, connettori e HA va verificato live.**

La dashboard interroga Ajax su `127.0.0.1:8082`, Tapo su `127.0.0.1:8080`,
Pi-hole e HA; browser verso la sola dashboard, segreti sul backend.
Configurazione tramite `.env` privato; esempio in `dashboard/.env.example`.
Variabili principali: `PIHOLE_URL`, `PIHOLE_PASSWORD`, `AJAX_URL`, `TAPO_URL`,
`TAPO_TOKEN`, `HA_URL`, `HA_TOKEN`, URL pubblici. Preferire app password
Pi-hole; token HA a lunga durata per i dettagli.

**Possibile incongruenza da controllare prima del deploy:** esempio e backend
usano Pi-hole su `http://127.0.0.1:80`, ma il Compose Pi-hole pubblica HTTP
solo su `192.168.1.201:80`. Verificare l'URL dalla VM e usare `.201` se
necessario, senza allargare inutilmente l'esposizione del servizio.

Aggiornare copiando soltanto sorgenti/Compose/Dockerfile/requirements nella
directory corretta sulla VM, preservando `.env` e dati persistenti; poi
`docker compose up -d --build` dalla directory dello stack. Non copiare alla
cieca tutto il progetto sopra una cartella di produzione.
La dashboard non ha login e mostra lo stato dell'allarme: **nessun port
forwarding della 8090**. Guida: [dashboard/README.md](../dashboard/README.md).

## 7. Primo controllo del prossimo agente

Esempi in sola lettura dal Mac; non stampano configurazioni con segreti:

```bash
rtk ssh homelab-pve 'hostname; qm list; pvesm status'
rtk ssh homelab-pve 'findmnt /mnt/backup-usb; findmnt /mnt/data-usb'
rtk ssh homelab-pve 'ls -lh /mnt/backup-usb/dump/'
rtk ssh homelab-pve 'cat /var/lib/homelab/hdd-smart-test.json'
rtk nslookup example.com 192.168.1.201
rtk nslookup doubleclick.net 192.168.1.201
rtk nslookup dnssec-failed.org 192.168.1.201
```

Atteso per DNS: risoluzione normale, blocco pubblicitario, `SERVFAIL` sul
dominio DNSSEC non valido. Per il backup più recente controllare anche il
task Proxmox e il suo esito: la sola presenza di un file non prova successo.
Se l'accesso SSH non funziona dal nuovo ambiente, verificare disponibilità
della chiave sul Mac e LAN; non creare o revocare accessi automaticamente.

Poi verificare account/percorso della VM e stato dei container, senza leggere
`.env` o stampare `docker inspect`/configurazioni risolte contenenti segreti.
Non riavviare il DNS solo per conoscere lo stato.

## 8. Lavori aperti e documenti di riferimento

1. Confermare stato live di VM, backup successivi al 15 ottobre e servizi.
2. Chiarire account SSH/percorso VM e deploy di dashboard/connettori.
3. Verificare il primo backup della VM 102. [Scheda](home-assistant.md).
4. Configurare seconda copia su secondo HDD e protezione dei dati personali.
5. Eseguire un test di ripristino VM isolato; valutare copia della configurazione
   host Proxmox, non coperta dal normale backup delle VM.
6. Conferma utente del filtro sul telefono dopo rinnovo Wi-Fi ancora pendente
   nella guida Pi-hole; eventuali VPN/condivisioni dati sono lavori futuri.

Questi sono punti aperti, non un'autorizzazione a eseguirli tutti insieme.
Aggiornare il recap dopo nuove verifiche, con data, risultato e limiti.

Fonti: [README generale](../README.md), [hardware](lenovo-hardware.md),
[SSH](ssh.md), [backup](backup.md), [storage dati](storage-dati.md),
[Pi-hole](../services/pihole/README.md), [dashboard](../dashboard/README.md).
Il documento hardware include anche piani storici: leggere gli aggiornamenti
successivi; per backup esterno e storage prevalgono i dettagli del 15 ottobre.
