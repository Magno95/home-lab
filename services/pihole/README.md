# Pi-hole + Unbound sul Lenovo

Installazione del 13 ottobre 2026 su Proxmox.

## VM e rete

- VM **101**, nome **docker**, Debian 13 da immagine cloud ufficiale verificata con SHA-512.
- 2 core, 2 GB di RAM, disco da 32 GB su `local-lvm`.
- IP: **192.168.1.201/24**; gateway e DNS IPv4 del sistema: **192.168.1.1**.
- Avvio automatico della VM abilitato; Docker abilitato all'avvio; container con `restart: unless-stopped`.
- Cartella nella VM: `/home/debian/homelab/pihole/`.
- Interfaccia web: **http://192.168.1.201/admin/**.
- Porte pubblicate solo sull'IP LAN della VM: DNS 53 TCP/UDP e web 80 TCP. Nessuna nuova porta del router aperta per questo servizio.
- Rete Docker `dns`, `172.30.0.0/24`: Unbound `.2`, Pi-hole `.3`.
- Unbound non pubblica porte sull'host; è l'unico upstream di Pi-hole: `172.30.0.2#53`.
- Il resolver locale di Debian resta disponibile su loopback. Pi-hole usa l'IP LAN per evitare il conflitto sulla porta 53.

La VM Debian precedente sul Mac deve rimanere spenta quando usa lo stesso IP `.201`.
Il FRITZ!Box distribuisce ora Pi-hole come DNS ai dispositivi della rete locale. La configurazione DNS e VPN del Mac aziendale non è stata modificata.

## FRITZ!Box: DNS della rete di casa

Configurazione salvata il 13 ottobre 2026 su FRITZ!Box 7590 AX, FRITZ!OS 8.25, con conferma fisica effettuata dall'utente:

- Rete locale > Rete > Impostazioni di rete > Impostazioni di rete avanzate > IPv4: **Server DNS locale 192.168.1.201**. Indirizzo router .1, sottorete e intervallo DHCP .33–.100 invariati; durata lease 10 giorni.
- IPv6 locale: annuncio DNSv6 tramite Router Advertisement disattivato; server DHCPv6 disattivato con opzione «Nella rete locale non sono disponibili altri server DHCPv6». Router Advertisement per gli indirizzi e assegnazione ULA restano attivi: indirizzi IPv6 tramite SLAAC, DNS distribuito dal DHCP IPv4.
- Internet > Dati di accesso > Server DNS: DNSv4 favorito e alternativo entrambi **192.168.1.201**; ricorso a DNS pubblici in caso di problemi disattivato. Ripetere lo stesso IP non offre ridondanza: esiste un solo Pi-hole.
- DNSv6 Internet del provider lasciato invariato. Al momento della verifica il router non mostrava un prefisso IPv6 Internet assegnato. Se la connessione IPv6 del provider viene attivata in futuro, verificare nuovamente il percorso DNS del router e della rete ospite; i client della LAN continuano a ricevere Pi-hole via DHCPv4.
- Unbound rimane l'unico upstream di Pi-hole: nessun inoltro verso il FRITZ!Box e nessun ciclo DNS.

Le nuove impostazioni DHCP arrivano ai client al rinnovo del lease. Per applicarle subito, riconnettere il dispositivo alla rete; sul telefono scegliere DNS automatico e spegnere/riaccendere il Wi-Fi. Le risposte DNS già in cache possono persistere fino alla loro scadenza. VPN, DNS manuali, DNS cifrati delle app e Relay privato possono aggirare il filtro; non sono state imposte regole firewall per bloccarli.

Verifiche dopo il salvataggio:

- `ads.google.com`: Pi-hole restituisce 0.0.0.0; interrogando il FRITZ!Box tramite IPv4 e IPv6 ULA la risposta è NOERROR senza indirizzi, quindi il dominio non viene risolto dal router.
- `example.com` via FRITZ!Box: risoluzione riuscita.
- `dnssec-failed.org` via FRITZ!Box: SERVFAIL.
- Impostazioni IPv6 e DNSv4 Internet confermate dopo il ricaricamento delle rispettive pagine. Screenshot in `docs/screenshots/`.

Per tornare ai DNS precedenti, aprire il router tramite **http://192.168.1.1**: impostare il Server DNS locale IPv4 a 192.168.1.1 e, in Internet > Dati di accesso > Server DNS, scegliere i DNSv4 del provider. Riconnettere i client. Finché viene usato un solo Pi-hole, il Lenovo e la VM 101 devono restare accesi per risolvere nuovi nomi.

## Liste e versioni

- Lista predefinita StevenBlack mantenuta.
- HaGeZi Multi Normal aggiunta dal mirror del manutentore:
  `https://gitlab.com/hagezi/mirror/-/raw/main/dns-blocklists/adblock/multi.txt`.
- Gravity aggiornato: 231.335 regole al momento dell'installazione (72.526 esatte e 158.809 in formato ABP).
- Pi-hole Core 6.4.3, Web 6.6, FTL 6.7.1.
- Le immagini in `docker-compose.yml` sono fissate ai digest verificati. Per aggiornare i container occorre scegliere e verificare nuovi digest.

## Blocco del Meta Pixel

Il 1 dicembre 2026 è stata aggiunta una regola esatta per `connect.facebook.net` alla lista di blocco di Pi-hole. Il dominio ospita lo script `fbevents.js` del Meta Pixel e l’SDK JavaScript usato da alcuni siti per «Accedi con Facebook» e per i plugin social. La regola si applica ai dispositivi che usano Pi-hole ed è salvata nel suo volume persistente. [Integrazione WooCommerce di Meta](https://github.com/meta/facebook-for-woocommerce/blob/main/facebook-commerce-pixel-event.php) · [SDK Facebook](https://developers.facebook.com/docs/javascript/quickstart/)

`www.facebook.com` continua a risolversi. Pi-hole filtra il nome del dominio, quindi la richiesta del pixel a `www.facebook.com/tr` richiede un filtro nel browser per essere bloccata singolarmente. Gli eventi inviati direttamente dai server dei negozi tramite Conversions API passano fuori dalla rete di casa. [Conversions API di Meta](https://developers.facebook.com/docs/facebook-business-extension/fbe/guides/pixel-events/)

Prima dell’intervento `connect.facebook.net` restituiva un indirizzo pubblico. Dopo l’intervento, interrogando `192.168.1.201` dal Mac, le query A e AAAA restituiscono rispettivamente `0.0.0.0` e `::`. Nello stesso controllo si risolvono `www.facebook.com` e `giorno.home.arpa` via UDP ed `example.com` via TCP.

Per rimuovere la regola dalla VM 101, eseguire il comando seguente e ripetere le query A e AAAA dal Mac per verificare il ripristino.

```bash
sudo docker exec pihole pihole deny remove connect.facebook.net
```

## Verifica dei tracker pubblicitari

Il 1 dicembre 2026 sono state interrogate dal Mac le risposte DNS di `192.168.1.201`. StevenBlack e HaGeZi Multi Normal risultano entrambe attive. Il controllo è stato eseguito in sola lettura.

- Blocco confermato per `www.googleadservices.com`, `googleads.g.doubleclick.net`, `www.google-analytics.com`, `analytics.tiktok.com`, `ct.pinterest.com`, `tr.snapchat.com`, `px.ads.linkedin.com`, `bat.bing.com`, `static.criteo.net`, `d.adroll.com` e `trc.taboola.com`.
- Nella verifica iniziale `rs.fullstory.com`, `rs.eu1.fullstory.com` ed `edge.eu1.fullstory.com` risolvevano. HaGeZi Pro include `rs.fullstory.com`. I tre endpoint sono stati bloccati come descritto di seguito.
- `www.googletagmanager.com`, `api2.amplitude.com`, `api.eu.amplitude.com` e `cdn.amplitude.com` risolvono grazie a eccezioni esatte del 22 novembre 2026. Le eccezioni servono per i test di lavoro e hanno precedenza sulle regole di Gravity. `cdn.eu.amplitude.com` risolve ed è coperto da HaGeZi Pro tramite `amplitude.com`. [Priorità delle regole Pi-hole](https://docs.pi-hole.net/database/domain-database/#priorities)

## Blocco di Fullstory

Il 1 dicembre 2026 sono state aggiunte tre regole esatte per `rs.fullstory.com`, `rs.eu1.fullstory.com` ed `edge.eu1.fullstory.com`, domini usati per registrare le sessioni. `edge.fullstory.com` era già bloccato. [Documentazione Fullstory](https://help.fullstory.com/hc/en-us/articles/360020622854-Can-I-use-Content-Security-Policy-CSP-with-Fullstory)

Dal Mac, interrogando `192.168.1.201`, i quattro domini Fullstory e `connect.facebook.net` restituiscono `0.0.0.0` su A e `::` su AAAA. Le query A per `www.googletagmanager.com`, `api2.amplitude.com`, `api.eu.amplitude.com`, `cdn.amplitude.com` e `giorno.home.arpa` restituiscono indirizzi validi.

Per rimuovere le tre regole aggiunte, eseguire il comando nella VM 101 e ripetere le query dal Mac.

```bash
sudo docker exec pihole pihole deny remove rs.fullstory.com rs.eu1.fullstory.com edge.eu1.fullstory.com
```

## Accessi privati

Password Debian e Pi-hole impostate privatamente dall'utente, con completamento confermato il 13 ottobre 2026. Nessuna password letta o inclusa nel progetto. Per cambiarle in futuro:

Nella Shell del nodo Proxmox, impostare la password dell'utente Debian:

```bash
qm guest passwd 101 debian
```

Poi aprire la Console della VM 101, accedere come `debian` e impostare la password Pi-hole:

```bash
sudo docker exec -it pihole pihole setpassword
```

Il login web Pi-hole usa questa seconda password. L'accesso SSH alla VM con una chiave personale è da configurare separatamente; la console Proxmox è disponibile dopo aver impostato la password Debian.

## Operazioni nella console Debian

```bash
cd ~/homelab/pihole
sudo docker compose ps
sudo docker exec pihole pihole -g
```

## Verifiche effettuate

- Risoluzione DNS UDP e TCP tramite Pi-hole.
- Unbound autentica un dominio firmato con DNSSEC e rifiuta `dnssec-failed.org` con `SERVFAIL`.
- Lo stesso dominio non valido viene rifiutato anche passando da Pi-hole.
- `doubleclick.net` e `ad.doubleclick.net` restituiscono `0.0.0.0`.
- Il blocco di `doubleclick.net` è stato verificato anche dal Mac con un'interrogazione esplicita a `.201`.
- Interfaccia web raggiungibile; Pi-hole sano; nessuna unità systemd fallita.
- Riavvio completo del Lenovo: VM avviata automaticamente e container ripartiti; tutti i test DNS nuovamente superati.
- Backup finale della VM completato dopo la scelta delle password personali: `/var/lib/vz/dump/vzdump-qemu-101-2026_10_13-17_57_10.vma.zst`, circa 690 MB. È salvato sul disco del Lenovo; una copia su un altro dispositivo resta da predisporre.
- Chiave SSH temporanea rimossa da Proxmox; nuovo accesso con quella chiave rifiutato. Chiave privata e pubblica temporanee eliminate dal Mac. DNS verificato dal Mac anche dopo la revoca.
- Il file di bootstrap non è più richiesto dalla configurazione corrente della VM. Una copia della configurazione iniziale, senza password, è conservata in `proxmox-bootstrap.yml`.

Per testare dal Mac senza cambiare il DNS del sistema:

```bash
nslookup example.com 192.168.1.201
nslookup doubleclick.net 192.168.1.201
nslookup dnssec-failed.org 192.168.1.201
```

Il passaggio a Pi-hole tramite FRITZ!Box è configurato; i dispositivi già connessi devono rinnovare la configurazione di rete. La verifica dal telefono dopo la riconnessione resta da effettuare dall'utente.
