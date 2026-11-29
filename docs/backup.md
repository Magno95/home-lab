# Backup homelab

Configurazione del primo HDD USB completata il 14 ottobre 2026 sul nodo Proxmox `pve`.

## Primo disco: backup automatici

- Toshiba MQ04UBF100 da 1 TB, seriale `Z7EUSCT7S`; al momento della configurazione `/dev/sda`.
- Disco inizializzato il 14 ottobre con una partizione unica; diviso il **15 ottobre 2026** secondo richiesta dell'utente in **circa 200 GB per i backup e 800 GB per i dati**, entrambe ext4. I backup esistenti sono stati conservati.
- Partizione backup `/dev/sda1`: etichetta `homelab-backup`, 199.998.046.208 byte; il filesystem è mostrato da `df` come circa 186 GiB. Partizione dati `/dev/sda2`: 800.205.772.288 byte, dettagli in [storage-dati.md](storage-dati.md).
- UUID filesystem: `7162e160-d161-4f33-9ab3-d8544abf421a`.
- Mount: `/mnt/backup-usb`; storage Proxmox: `backup-usb`, contenuto solo `backup`.
- Mount persistente tramite UUID in `/etc/fstab`, con `nofail` e timeout dispositivo di 10 secondi. Copia precedente di fstab: `/etc/fstab.before-backup-usb-20261014`.
- Storage limitato al nodo `pve`, con `is_mountpoint 1`. Se il disco non è montato, Proxmox considera lo storage inattivo e non scrive backup nella directory dell'SSD interno.
- Backup ogni giorno alle **03:00**, ora locale Europe/Rome, di tutte le VM e i container del nodo, incluse eventuali aggiunte future.
- Modalità `snapshot`, compressione Zstandard, conservazione `keep-daily=7,keep-weekly=4`. Sono backup completi; la conservazione segue i periodi giornalieri e settimanali.

## Verifiche effettuate

- Identità del disco verificata prima dell'inizializzazione; SSD interno NVMe escluso dalle operazioni.
- SMART abilitato: salute `PASSED`, nessun settore riallocato, pendente o non correggibile; 82 ore di utilizzo al controllo iniziale.
- Due errori CRC di comunicazione già presenti, rimasti a 2 dopo il backup e la verifica dell'archivio.
- Test SMART breve completato senza errori.
- Smontaggio e rimontaggio di prova: storage correttamente `inactive` a disco non montato; directory sottostante vuota.
- Backup della VM **101 docker** riuscito il 14 ottobre, dalle 18:46:16 alle 18:46:39, senza spegnere la VM. Il guest agent ha effettuato freeze/thaw del filesystem.
- Archivio da 723.764.146 byte (circa 690 MiB): `/mnt/backup-usb/dump/vzdump-qemu-101-2026_10_14-18_46_16.vma.zst`.
- Integrità verificata decomprimendo l'intero archivio e usando `vma verify`, con controllo dell'esito di entrambe le operazioni.
- Piano automatico creato e abilitato dopo la verifica del primo backup.

La verifica dell'archivio non equivale a un ripristino completo con avvio della VM: quel test resta da effettuare su una VM isolata dalla rete, per evitare conflitti con il DNS in produzione.

I backup coprono i dischi inclusi e la configurazione delle VM/container; non sostituiscono una copia della configurazione dell'host Proxmox né di eventuali dati su dischi passati direttamente alle VM o mount esclusi.

## Divisione 200/800 GB del 15 ottobre

- Prima del ridimensionamento, tutti i file del disco (6 file, 1.453.888.599 byte) sono stati copiati sull'SSD interno e verificati con SHA-256. Copia conservata, accessibile solo a root: `/var/lib/homelab/repartition-20261015/files/`.
- Nella stessa cartella di lavoro sono conservati tabella GPT originale, configurazioni precedenti di fstab/storage e pianificazione, manifest dei checksum e resoconti `operation.json` / `verification.json`.
- Backup pianificati e storage sono stati temporaneamente disabilitati. Il filesystem backup è stato controllato con e2fsck, ridotto da smontato, la partizione è stata ridimensionata preservandone GUID e UUID, quindi il filesystem è stato espanso fino al nuovo limite di circa 200 GB e ricontrollato.
- Lo spazio restante è diventato la nuova partizione dati ext4; entrambi i mount sono persistenti tramite UUID e tollerano l'assenza del disco all'avvio con `nofail`.
- Tutti i file originali sull'HDD dopo il ridimensionamento corrispondono ai checksum precedenti. Gli archivi del 14 ottobre e delle 03:00 del 15 ottobre sono ancora presenti.
- Nuovo backup della VM 101 riuscito dalle **11:47:50 alle 11:48:12** del 15 ottobre: `/mnt/backup-usb/dump/vzdump-qemu-101-2026_10_15-11_47_50.vma.zst`, 726.629.803 byte (circa 693 MiB). Archivio decompresso e verificato integralmente con `vma verify`.
- La prova manuale ha usato `keep-all=1` per conservare anche i due archivi precedenti; la politica ordinaria dello storage rimane 7 giornalieri e 4 settimanali.
- Piano automatico delle 03:00 ripristinato e verificato, storage `backup-usb` / `data-usb` attivi, VM 101 in esecuzione; Pi-hole risponde via HTTP. Fstab verificato senza errori o avvisi.
- Protezione del nuovo storage dati verificata con smontaggio/rimontaggio: stato `inactive` quando manca il mount. Lettura e scrittura verificate con file temporaneo di 1 MiB, poi eliminato.

I file nelle cartelle generiche della partizione dati non sono automaticamente inclusi nei backup delle VM. Per i futuri dischi dati virtuali, la copertura dipenderà dalla configurazione dei dischi e del backup. La seconda partizione resta sullo stesso HDD: per proteggere questi dati dal guasto fisico serve una copia sul secondo disco.

## Diagnostica estesa

Test SMART esteso avviato il 14 ottobre 2026 alle 18:49:31 dopo il backup. Durata stimata dal disco: 173 minuti, termine previsto alle 21:42:31 (Europe/Rome).

**Controllo del 14 ottobre 2026 alle 22:40 (Europe/Rome): test non completato.** Il registro SMART riporta `Extended offline — Aborted by host`, con il 90% ancora da eseguire, a 83 ore di vita del disco. Il test breve precedente resta `Completed without error`.

Al controllo la salute SMART risulta ancora `PASSED`, con 0 settori riallocati, 0 pendenti, 0 non correggibili, 27 °C, 86 ore di utilizzo e contatore CRC invariato a 2. Lo storage `backup-usb` è attivo. Il log kernel filtrato dalle 18:45 non mostra disconnessioni/reset USB o errori I/O; il nodo è acceso dal 13 ottobre alle 17:05:31. La causa dell'interruzione non è determinata e il test esteso va ripetuto. Nessun nuovo test avviato durante questo controllo.

**Secondo tentativo avviato via SSH il 14 ottobre alle 22:54:58**, termine inizialmente stimato **15 ottobre alle 01:47:59** (Europe/Rome). **Completato senza errori**, con esito salvato il **15 ottobre alle 01:31:29**: stato `passed`, ultimo test `Extended offline — Completed without error`. Conferma riletta dal disco via SSH alle 09:37 del 15 ottobre.

Al controllo del 15 ottobre: salute SMART positiva, 0 settori riallocati, 0 pendenti e 0 non correggibili; contatore CRC invariato a 2, 97 ore di utilizzo. Storage `backup-usb` attivo e VM 101 in esecuzione.

**Primo backup automatico notturno riuscito il 15 ottobre dalle 03:00:00 alle 03:00:32**, task Proxmox `OK`. Archivio presente sull'HDD: `/mnt/backup-usb/dump/vzdump-qemu-101-2026_10_15-03_00_00.vma.zst`, 730.120.393 byte. Sono presenti sia questo backup sia quello manuale del 14 ottobre. Il controllo conferma il buon esito del lavoro e la presenza dell'archivio; non è stata ripetuta la verifica integrale di questo nuovo archivio né effettuato un ripristino della VM.

Il controllo sul Lenovo esegue una lettura diretta di soli 4 KiB ogni 60 secondi durante il test, per mantenere attivo il collegamento USB senza modificare permanentemente il risparmio energetico. Lo standby del box resta una possibile causa dell'interruzione precedente, non una diagnosi accertata: APM rilevato a 128, controllo energetico USB del dispositivo `on`.

- Script sorgente: `scripts/hdd-smart-test.py`; copia sul nodo: `/var/lib/homelab/hdd-smart-test.py`.
- Servizio temporaneo indipendente dalla sessione SSH, limite massimo 4 ore; letture e controllo terminano alla conclusione o all'interruzione del test.
- Identità verificata tramite UUID e seriale prima dell'avvio e a ogni controllo; nessuna scrittura sul disco di backup.
- Stato ed esito conservati in `/var/lib/homelab/hdd-smart-test.json`, permessi 600. Gli stati finali previsti sono `passed`, `failed_or_interrupted` oppure `error`.
- Accesso SSH permanente configurato secondo richiesta dell'utente: [istruzioni](ssh.md).

Per leggere lo stato nella shell del nodo:

```bash
smartctl -c /dev/sda
smartctl -l selftest /dev/sda
```

Il nome `/dev/sda` può cambiare dopo aver collegato altri dischi: verificare sempre modello e seriale prima di eseguire operazioni su un dispositivo.

## Scollegamento e riconnessione

Il primo HDD va normalmente lasciato collegato. Per scollegarlo, verificare che non ci siano backup o test in corso e smontarlo prima:

```bash
umount /mnt/backup-usb
```

Al riavvio viene montato automaticamente se presente. Dopo una riconnessione senza riavvio, montarlo dalla shell:

```bash
mount /mnt/backup-usb
pvesm status --storage backup-usb
```

Il comando usa l'UUID salvato in fstab. Lo storage deve risultare `active` prima del backup successivo.

## Secondo disco

Secondo HDD da 1 TB inizializzabile secondo l'utente, ancora da collegare e identificare. Utilizzo previsto: seconda copia settimanale, normalmente scollegata e possibilmente conservata altrove. Non è ancora configurato; non è stato creato alcun lavoro automatico per questo disco.
