# Accesso SSH al homelab

Accesso permanente **root** al nodo Proxmox autorizzato esplicitamente dall'utente e configurato il 14 ottobre 2026. SSH è il canale preferito per le operazioni; browser per verifiche visive dell'operatività.

Dal Mac:

```bash
ssh homelab-pve
```

- Destinazione: `root@192.168.1.202`, porta 22.
- Chiave dedicata: `~/.ssh/homelab_pve_ed25519`, permessi 600. La chiave privata resta sul Mac e non deve essere copiata nel progetto.
- Host alias aggiunto a `~/.ssh/config`, preservando gli alias esistenti; copia precedente in `~/.ssh/config.before-homelab-pve-20261014`.
- `IdentitiesOnly yes` e `IdentityAgent none`: viene usata solo questa chiave dedicata.
- Chiave pubblica aggiunta alle authorized_keys di root, preservando gli altri accessi e il collegamento al file gestito da Proxmox.
- Autenticazione senza password salvate. Shell e privilegi amministrativi completi; agent forwarding, X11 forwarding e port forwarding disabilitati per questa chiave.
- Host key conservata in `~/.ssh/homelab_pve_known_hosts`, con `StrictHostKeyChecking yes`.
- Impronta host Ed25519: `SHA256:21ubhWJaulupskmsWUB9X9w3gxP8HhjF92lZgzIZZnk`. La chiave ricevuta dalla rete è stata confrontata con `/etc/ssh/ssh_host_ed25519_key.pub` nella sessione web autenticata prima dell'abilitazione.
- Accesso verificato sia per comandi non interattivi sia con terminale interattivo: utente restituito `root`.
- Nessuna modifica a porte, firewall, password, altri account o configurazione di sshd; verifica `sshd -t` superata.

Questo accesso va mantenuto per le operazioni successive, secondo la preferenza dell'utente; non revocarlo automaticamente a fine intervento.

## Controllo del test HDD

```bash
ssh homelab-pve 'cat /var/lib/homelab/hdd-smart-test.json'
```

Lo stato è salvato sul Lenovo e resta leggibile anche dopo la chiusura della connessione SSH e la conclusione del servizio temporaneo. Dettagli in [backup.md](backup.md).
