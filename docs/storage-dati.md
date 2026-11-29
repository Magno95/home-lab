# Storage dati del homelab

HDD Toshiba MQ04UBF100 da 1 TB, seriale `Z7EUSCT7S`, diviso il 15 ottobre 2026 secondo la scelta dell'utente.

| Area | Capacità nominale | Mount sul nodo Proxmox | Storage Proxmox |
|---|---:|---|---|
| Backup VM/container | Circa 200 GB | `/mnt/backup-usb` | `backup-usb` |
| Dati personali e future applicazioni | Circa 800 GB | `/mnt/data-usb` | `data-usb` |

Le dimensioni esatte delle partizioni sono 199.998.046.208 e 800.205.772.288 byte. Le unità binarie e i metadati ext4 fanno mostrare a `df` circa 186 GiB per il filesystem backup e 733 GiB per quello dati: non è una divisione diversa da quella concordata.

## Area dati

- `/dev/sda2` al momento della configurazione; il nome del dispositivo può cambiare.
- Filesystem ext4, etichetta `homelab-data`.
- UUID: `53bd1b4d-e53f-4787-9d04-1c87d70d6d3f`.
- Montaggio persistente tramite UUID in `/etc/fstab`, opzioni `defaults,nofail,x-systemd.device-timeout=10s`.
- Storage Proxmox `data-usb`, contenuti consentiti `images,rootdir`, limitato al nodo `pve`; consente eventuali dischi dati di VM e container in futuro.
- Protezione `is_mountpoint 1`: il volume è considerato inattivo se non montato. Smontaggio/rimontaggio e piccola prova di scrittura/lettura verificati.

Cartelle create per i file generici:

| Cartella | Uso previsto |
|---|---|
| `/mnt/data-usb/backup-personali` | Copie dei file provenienti da altri dispositivi |
| `/mnt/data-usb/foto-video` | Foto e video |
| `/mnt/data-usb/applicazioni` | Dati delle applicazioni future |

Le cartelle sono attualmente gestite da root. Nessun dato applicativo è stato spostato e nessun disco è stato aggiunto alla VM Docker. Le autorizzazioni e il collegamento alle singole applicazioni saranno configurati al loro deploy; VM e programmi esistenti restano sull'SSD interno.

## Accesso ai file

SSH/SFTP è già disponibile nella rete locale con la chiave dedicata del Mac:

```bash
ssh homelab-pve
sftp homelab-pve
```

In una sessione SFTP, ad esempio:

```text
cd /mnt/data-usb/foto-video
```

Non sono state create condivisioni SMB/NFS, servizi web per i file o aperture di porte sul router. Un successivo accesso tramite VPN richiederà che la VPN consenta di raggiungere la rete locale. Eventuali condivisioni e applicazioni vanno mantenute in LAN/VPN, secondo la preferenza dell'utente.

Per riconnettere il volume senza riavvio, dalla shell Proxmox:

```bash
mount /mnt/data-usb
pvesm status --storage data-usb
```

Tenere l'HDD collegato quando lo usano backup o applicazioni. Prima di scollegarlo, fermare gli utilizzatori di entrambe le partizioni e smontare entrambi i mount.

## Protezione dei dati

Il backup delle VM continua alle 03:00 con 7 copie giornaliere e 4 settimanali. Le cartelle generiche dell'area dati non sono incluse automaticamente in quel lavoro.

La divisione in due partizioni separa gli spazi disponibili, ma non protegge dal guasto dell'HDD: per i file importanti serve una seconda copia sul secondo disco, ancora da collegare/configurare. Un file trasferito qui come unica copia è un dato primario, anche se la cartella si chiama backup.

Dettagli delle verifiche e copie di sicurezza prima del ridimensionamento: [backup.md](backup.md). Accesso SSH permanente: [ssh.md](ssh.md).
