# Tailscale — installazione del 29 ottobre 2026

## Stato verificato

- VM Debian 101 (`docker`, `192.168.1.201`), accesso tramite `ssh homelab-pve`
  e `qm guest exec 101`.
- Tailscale **1.104.4** installato dal repository ufficiale Debian trixie.
- `tailscaled` attivo e abilitato all'avvio.
- Nome richiesto: `homelab-docker`.
- Autenticazione completata: VM online come `homelab-docker`,
  IPv4 `100.114.30.47`, IPv6 `fd7a:115c:a1e0::b30:1e30`.
- Policy salvata e route `192.168.1.0/24` pubblicata e approvata dopo la
  conferma dell'utente. `shields-up=false`, `accept-dns=false`,
  `accept-routes=false`: DNS e route accettate dalla VM invariati.
- Split DNS attivo: solo `home.arpa` usa Pi-hole `192.168.1.201`.
  Override DNS globale disattivato; nessun cambio ai resolver globali.
- IPv4 forwarding già attivo prima dell'installazione; nessuna modifica sysctl.
- Backup VM presente sul nodo: archivio del 29 ottobre alle 03:00 in
  `/mnt/backup-usb/dump/`. Non è stato eseguito un test di ripristino.
- Copia delle configurazioni di rete precedenti e log installazione nella VM:
  `/var/lib/homelab/tailscale-20261029/` (directory riservata a root).

## Accessi autorizzati dall'utente

Solo questi dispositivi devono poter iniziare connessioni verso l'homelab:

| Dispositivo | IPv4 Tailscale |
|---|---|
| Mac `MACNBLX036904` (anche usato per lavoro) | `100.82.106.92` |
| iPhone 15 Pro | `100.113.12.33` |

Gli altri dispositivi di lavoro della stessa tailnet devono restare esclusi.
Non usare l'utente come unica sorgente: tutti i dispositivi rilevati hanno
lo stesso proprietario. Per regole sulle destinazioni IPv6 considerare anche
gli indirizzi IPv6 dei due client.

## Configurazione applicata e verifiche

1. Login VM e accesso alla console amministrativa completati.
2. Policy corrente letta: grant allow-all, SSH check per i propri dispositivi,
   nodeAttrs Funnel per i membri; nessun autoApprover. Copia semanticamente
   equivalente (senza commenti) in `services/tailscale/policy-before.normalized.json`.
   Policy applicata in `services/tailscale/policy.json`: quattro policy test,
   sorgenti Mac/iPhone, destinazioni LAN e VM, mantenimento degli accessi
   verso gli altri quattro dispositivi attualmente presenti.
3. Allow-all sostituito da un grant verso i quattro dispositivi preesistenti
   (IPv4 e IPv6) e un grant solo da Mac/iPhone verso LAN e IP Tailscale della VM.
   Grants e ACL si sommano: non reintrodurre un allow-all generale.
4. Salvataggio policy riuscito con quattro test: Mac e iPhone consentiti;
   DESKTOP-DRUVAOJ e PCS17 negati verso DNS, applicazione, Proxmox e SSH VM.
   Verificati nella pagina Tests dopo il salvataggio. Nessun test reale da
   questi Windows è stato eseguito: la negazione è verificata dalla policy.
5. Route approvata e ricevuta dal Mac (`AllowedIPs` e `PrimaryRoutes`).
   Accesso reale dal Mac all'IP Tailscale della VM, TCP 22: riuscito.
6. Sul Mac in casa `myexpenseshub.home.arpa` risolve a `.201`, la route effettiva
   usa `en0` (LAN diretta), e HTTPS restituisce 200 con verifica TLS attiva.
   Primo test iPhone: richiesta arrivata a Caddy ma rifiutata con HTTP 403.
   Corretto il 29 ottobre: lo SNAT del subnet router fa vedere a Caddy
   il gateway Docker `172.18.0.1`; aggiunto solo questo IP alla allowlist.
   Riproduzione con sorgente gateway: prima 403, dopo 200. Policy Tailscale
   invariata, applicata prima dello SNAT. Riprova iPhone ancora da confermare.
7. Split DNS `home.arpa` salvato e visibile nella console.
   Nome verificato: `myexpenseshub.home.arpa`, già presente in Pi-hole.
   Caddy pubblica HTTPS su `.201:443`, usa `tls internal` e consente LAN
   e range Tailscale. Test dalla VM con SNI corretto: HTTP 200 (verifica
   certificato disattivata per questo solo probe; non dimostra trust sui client).

La correzione Caddy è presente anche nel repository locale `my-expenses-hub`,
file `deploy/Caddyfile`. Backup remoto precedente:
`/var/lib/homelab/tailscale-20261029/Caddyfile.before-vpn-fix`.
Se cambia il gateway della rete Docker dell'app, aggiornare l'IP preciso
nella allowlist; non autorizzare indiscriminatamente tutte le reti private.

Non modificare DNS o VPN del Mac per questa installazione. Gli accessi diretti
dalla LAN non sono governati dalla policy Tailscale.

Per l'app usare `https://myexpenseshub.home.arpa` sia in casa sia fuori,
con Tailscale connesso fuori casa. Il nome breve `myexpenseshub` non è stato
aggiunto ai search domain Tailscale. Il certificato Caddy è interno: i client
devono già fidarsi della CA locale per validarlo.

I dispositivi aggiunti in futuro non ricevono automaticamente accesso
all'homelab. Gli IP selezionano gli attuali nodi: una rimozione/reiscrizione
che cambia indirizzo richiede aggiornamento della policy e dei test.
Scadenza della chiave VM rilevata: 27 aprile 2027; non è stata disabilitata.

## Ripristino dell'installazione

### iPad di lavoro — 5 novembre 2026

Policy salvata dalla console con conferma `Saved tailnet policy file`.
iPad `ipad-pro-12-9-gen-3`: IPv4 `100.102.46.114`,
IPv6 `fd7a:115c:a1e0::cb30:2e73`.

- Può iniziare connessioni solo verso `iphone-15-pro`, `macnblx036904`
  e `desktop-druvaoj`, su tutte le porte.
- Nessun accesso verso `homelab-docker`, `PCS17` o la LAN `192.168.1.0/24`.
- Il grant generale usa ora `ipset:except-work-ipad`: comprende gli intervalli
  Tailscale IPv4/IPv6 e la LAN attualmente pubblicata, escludendo entrambi gli
  IP dell'iPad. Il grant dedicato all'iPad autorizza solo le tre destinazioni.
- Accessi Mac/iPhone all'homelab preservati. Nessuna nuova autorizzazione
  a iniziare connessioni verso l'iPad.
- Sei policy test accettati al salvataggio: i quattro esistenti e due nuovi,
  separati per IPv4/IPv6. I test iPad verificano porte numeriche 22 e 443;
  le regole di accesso governano tutte le porte. Non sono stati eseguiti
  collegamenti reali dall'iPad.
- Copia attiva: `services/tailscale/policy.json`; precedente:
  `services/tailscale/policy-before-ipad-20261105.json`.

Se si aggiungono altre subnet o intervalli IPv6 alla tailnet, rivalutare
l'insieme delle sorgenti del grant generale. Un cambio IP dell'iPad richiede
aggiornamento dell'esclusione, del grant dedicato e dei test.

Prima del collegamento alla tailnet, `systemctl disable --now tailscaled`
nella VM disattiva il servizio. Dopo l'attivazione delle route, revocarle dalla
console prima di rimuovere il router. Non ripristinare indiscriminatamente la
configurazione di rete o i dati dei container.

Riferimenti: [subnet router](https://tailscale.com/docs/features/subnet-routers/how-to/setup),
[grants](https://tailscale.com/docs/reference/syntax/grants).
