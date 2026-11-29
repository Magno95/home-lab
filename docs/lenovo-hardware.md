# Lenovo homelab — hardware

Rilevato il 9 ottobre 2026 dalla foto della schermata Windows “Informazioni sul sistema” fornita da Davide.

- Modello dichiarato: Lenovo ThinkCentre M710q, codice 10MQS0KP00.
- Nome dispositivo Windows: LENOVO-M710Q.
- Processore: Intel Core i5-7500 CPU @ 3.40 GHz (3.41 GHz rilevati da Windows), confermato anche dal riepilogo Proxmox: 4 CPU, 1 socket. Non i5-7500T.
- RAM: 8,00 GB, 7,89 GB utilizzabili; velocità riportata 2133 MHz.
- Disco interno: SSD NVMe Toshiba KXG50ZNV256G, capacità nominale 256 GB. L'installer Proxmox mostra 238,47 GiB e dispositivo /dev/nvme0n1. Windows mostrava 238 GB, di cui 35 GB utilizzati.
- Grafica: Intel HD Graphics 630; memoria grafica riportata 128 MB.
- Sistema operativo a 64 bit, processore x64.
- Nessun input penna o tocco disponibile.
- Windows 11 Pro preinstallato, secondo il recap dell'utente; key già salvata dall'utente nel gestore password.

Il riferimento a Intel N100 nel recap iniziale è superato dalle specifiche mostrate nella foto. Gli identificativi di Windows e il seriale non sono necessari per la configurazione e non vengono archiviati qui. Nessuna product key va salvata nel progetto.

## Configurazione prevista

- Proxmox VE: 192.168.1.202/24, hostname pve.home.arpa.
- Gateway e DNS iniziali: 192.168.1.1.
- VM Home Assistant OS: `102 home-assistant`, IPv4 in DHCP. [Configurazione attuale](home-assistant.md).
- VM Debian per Docker/Pi-hole/Unbound: 192.168.1.201.
- Prima di riutilizzare gli IP delle VM, spegnere le corrispondenti VM sul Mac.
- BIOS: Intel Virtualization Technology e VT-d impostati su Enabled; After Power Loss impostato su Power On, secondo conferma dell'utente.
- ISO Proxmox VE 9.2-1 verificata contro SHA-256 ufficiale: 4e88fe416df9b527624a175f24c9aa07c714d3332afb1ee3dbf3879573ef2c6c.
- Chiavetta Lexar da 61,9 GB scritta dal Mac M2 Max con dd ed espulsa senza errori. Etcher dava errore requestMetadata; la ISO è stata spostata da Download alla cartella utente per permetterne la lettura dal terminale.
- Proxmox VE installato il 9 ottobre 2026 con ext4 sul disco interno /dev/nvme0n1. Riepilogo installer verificato: Italy, Europe/Rome, keymap it, interfaccia nic0, IP 192.168.1.202/24, gateway e DNS 192.168.1.1.
- Primo accesso all'interfaccia web https://192.168.1.202:8006 riuscito, confermato dall'utente.
- Repository verificati da screenshot: Debian trixie/trixie-updates e trixie-security attivi; pve-no-subscription attivo; pve-enterprise e ceph-squid enterprise disabilitati.
- Aggiornamenti completati il 9 ottobre 2026. Riavvio riuscito e nuovo accesso web confermato da screenshot: kernel attivo Linux 7.0.14-23-pve, pve-manager 9.2.21, boot EFI. RAM visibile all'host 7,64 GiB; filesystem root 67,70 GiB (non rappresenta l'intero SSD).
- HAOS installato da zero nella VM 102 il 25 novembre 2026, secondo la scelta dell’utente. Per l’avvio è stato utilizzato DHCP. La VM di prova sul Mac era associata all’IP `.200`.
- La VM Debian/Pi-hole di prova con IP `.201` deve restare spenta. Il servizio è sulla VM 101 del Lenovo.
- Priorità aggiornata il 13 ottobre 2026: installare e configurare Pi-hole + Unbound prima di HAOS. Architettura prevista: VM Debian 13 con Docker Compose, IP finale 192.168.1.201. Prima di assegnare questo IP al Lenovo, spegnere la VM Debian omonima sul Mac oppure usare temporaneamente un altro IP libero per la preparazione.
- DNS del FRITZ!Box da modificare soltanto dopo aver verificato sul Lenovo risoluzione DNS, DNSSEC, blocco pubblicità e ripartenza dei servizi dopo un riavvio. Non modificare il DNS del Mac aziendale.
- Pi-hole + Unbound installati il 13 ottobre 2026 nella VM **101 docker**, Debian 13: 2 core, 2 GB RAM, disco 32 GB, IP **192.168.1.201/24**. VM e Docker abilitati all'avvio; container con restart unless-stopped.
- Compose nella VM: `/home/debian/homelab/pihole/docker-compose.yml`; copia pubblica nel progetto: `services/pihole/docker-compose.yml`. Porte DNS e web legate solo a 192.168.1.201; resolver locale Debian mantenuto sul loopback. Unbound non pubblicato sull'host.
- Pi-hole Core 6.4.3, Web 6.6, FTL 6.7.1; immagini fissate ai digest. HaGeZi Multi Normal aggiunta dal mirror GitLab del manutentore, insieme a StevenBlack; Gravity aggiornato a 231.335 regole.
- Verifiche superate: DNS UDP/TCP, DNSSEC valido e rifiuto di dnssec-failed.org, blocco doubleclick.net e ad.doubleclick.net, web UI. Blocco verificato anche dal Mac interrogando esplicitamente .201.
- Riavvio completo del Lenovo verificato: VM avviata automaticamente da pve-guests, container ripartiti e Pi-hole sano. Un primo controllo troppo anticipato mostrava la VM ancora spenta; i log e le verifiche successive confermano l'avvio automatico riuscito.
- Bootstrap completato, riferimento cicustom esterno rimosso e successivo riavvio della VM verificato. Nessuna unità systemd fallita; filesystem root 32 GB, circa 29 GB disponibili.
- Backup finale locale riuscito dopo la configurazione privata degli accessi: `/var/lib/vz/dump/vzdump-qemu-101-2026_10_13-17_57_10.vma.zst`, circa 690 MB. Primo backup esterno aggiunto il 14 ottobre 2026; dettagli in `docs/backup.md`.
- Password Debian e Pi-hole impostate privatamente dall'utente, con completamento confermato il 13 ottobre 2026. Stato password Debian verificato senza leggerne il contenuto. Nessuna password letta o salvata nel progetto.
- Accesso SSH temporaneo a Proxmox autorizzato dall'utente e impronta host verificata. Al termine, chiave rimossa conservando gli altri accessi; nuova autenticazione rifiutata. Chiave privata e pubblica temporanee eliminate dal Mac. Pi-hole risponde correttamente anche dopo la revoca.
- FRITZ!Box configurato il 13 ottobre 2026 (FRITZ!OS 8.25): DNS locale DHCPv4 192.168.1.201; DNSv4 Internet favorito/alternativo entrambi .201, senza fallback pubblico. Conferma fisica del router effettuata dall'utente. DNSv6 tramite Router Advertisement e DHCPv6 disattivati; SLAAC/ULA mantenuti. DNSv6 Internet del provider invariato, senza prefisso Internet assegnato al momento del controllo. Blocco pubblicitario verificato interrogando il router via IPv4 e IPv6 ULA; risoluzione normale e rifiuto DNSSEC verificati via IPv4. Riconnettere i client per ricevere il DNS aggiornato; DNS/VPN del Mac aziendale non modificati. Dettagli, limiti e ripristino in services/pihole/README.md.
- Primo HDD USB Toshiba da 1 TB inizializzato il 14 ottobre 2026 come storage ext4 `backup-usb`, montato tramite UUID in `/mnt/backup-usb`. Protezione `is_mountpoint` verificata con smontaggio/rimontaggio; primo backup VM 101 e integrità archivio verificati. Backup di tutte le VM/container ogni notte alle 03:00, conservazione 7 giornalieri e 4 settimanali. Test SMART breve superato; controllo delle 22:40: test esteso interrotto (`Aborted by host`, 90% rimanente), da ripetere. Salute SMART `PASSED`, settori difettosi segnalati 0, CRC invariato a 2, storage attivo. Secondo HDD non ancora collegato/configurato. Dettagli in `docs/backup.md`.
- Accesso SSH permanente root autorizzato esplicitamente dall'utente il 14 ottobre 2026, tramite chiave dedicata sul Mac e alias `homelab-pve`. Host key verificata nella sessione web autenticata; accesso normale e interattivo verificati. Questo accesso sostituisce la procedura temporanea usata il 13 ottobre: mantenerlo per gli interventi successivi. Operazioni via SSH, browser per i controlli visivi. Dettagli in `docs/ssh.md`.
- Test SMART esteso ripetuto via SSH alle 22:54:58 del 14 ottobre e completato senza errori: esito `passed` salvato alle 01:31:29 del 15 ottobre in `/var/lib/homelab/hdd-smart-test.json`. Confermato via SSH alle 09:37: salute positiva, 0 settori riallocati/pendenti/non correggibili, CRC invariato a 2. Le letture periodiche del servizio temporaneo terminano insieme al test.
- Primo backup automatico delle 03:00 del 15 ottobre completato alle 03:00:32 con task `OK`; archivio da 730.120.393 byte presente sull'HDD esterno insieme al backup manuale del 14 ottobre. Storage attivo e VM 101 in esecuzione al controllo delle 09:37. Dettagli e limiti delle verifiche in `docs/backup.md`.
- HDD esterno diviso il 15 ottobre, su scelta dell'utente, in circa **200 GB backup** (`backup-usb`, UUID originale conservato) e **800 GB dati** (`data-usb`, `/mnt/data-usb`, UUID `53bd1b4d-e53f-4787-9d04-1c87d70d6d3f`), entrambe ext4. Tutti i backup originali copiati sull'SSD prima dell'operazione e verificati via SHA-256 dopo il ridimensionamento. Nuovo backup e integrità archivio verificati alle 11:48, pianificazione delle 03:00 ripristinata, entrambe le aree attive, VM Docker e Pi-hole operativi. Cartelle `backup-personali`, `foto-video`, `applicazioni` predisposte; accesso SSH/SFTP in LAN disponibile, condivisioni SMB/NFS e collegamenti alle app non ancora configurati. Dettagli in `docs/storage-dati.md` e `docs/backup.md`.
