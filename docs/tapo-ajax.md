# Connettori Tapo e Ajax

Lo stack Compose `tapo-ajax` gira sulla VM Debian 101 (`docker`, `192.168.1.201`) in `/home/debian/homelab/tapo-ajax`. La directory appartiene a `debian`. I container usano l’UID/GID `1000:1000` e la politica di riavvio `unless-stopped`. I comandi Docker richiedono un account amministrativo sulla VM.

| Servizio | Indirizzo | Uso |
|---|---|---|
| Tapo | `127.0.0.1:8080/health` | Health check dell’API locale per i profili delle telecamere |
| Ajax | `127.0.0.1:8082/v1/state` | Stato dell’allarme letto da Tapo sulla VM |
| Ajax SIA DC-09 | `192.168.1.201:12345/tcp` | Ricezione dei messaggi dall’hub Ajax in LAN |

Il Compose usa la rete host. Le due API HTTP ascoltano sul loopback della VM. Il ricevitore SIA ascolta sull’indirizzo LAN.

## Release e aggiornamento

La sorgente sul Mac è `/Users/magnonid/PersonalProjects/tapo-ajax-connector`. Il primo deploy del 20 novembre 2026 usa il pacchetto privato `tapo-ajax-deploy.tgz` con SHA-256 `b88e5a1c0e83ee361d63eb278394249111d7f6785a2809020dd9f59310178d6e`. I due container usano la stessa immagine `tapo-ajax:local`, ID `sha256:28f74743af20c8a0e475796cc28d066da859bfc281a93796ec39e159e3ded33c`.

1. Sul Mac eseguire i test con `.venv/bin/python -m pytest -m "not integration"` e preparare il pacchetto con `bash deploy/pack.sh`. Contiene le credenziali di esercizio e va trasferito tramite il canale SSH privato.
2. Per un aggiornamento conservare l’immagine precedente con un tag dedicato e salvare i file di rilascio correnti. Estrarre il pacchetto in una directory temporanea, aggiornare `src/` e `docker-compose.yml` e conservare `config/` sulla VM.
3. Eseguire dalla directory dello stack, con accesso a Docker:

```sh
docker compose -p tapo-ajax config --quiet &&
  docker compose -p tapo-ajax build ajax &&
  docker compose -p tapo-ajax up -d --no-build --wait
docker compose -p tapo-ajax ps --all
curl -fsS http://127.0.0.1:8080/health
curl -fsS http://127.0.0.1:8082/v1/state
```

I bind mount `config/tapo/` e `config/ajax/` contengono configurazioni, file `.env` e stato persistente. I file privati sono leggibili solo dall’account di deploy. Il disco `scsi0` rientra nel backup notturno Proxmox. L’ultimo backup verificato si è concluso il 20 novembre alle 03:01, prima dell’installazione. [Backup della VM](backup.md)

Per annullare la prima attivazione eseguire `docker compose -p tapo-ajax stop` dalla directory dello stack. I dati rimangono nei bind mount. Per annullare un aggiornamento ripristinare i file di rilascio precedenti, riassegnare il tag `tapo-ajax:local` all’immagine salvata e ripetere l’avvio con `--no-build --wait` e i controlli HTTP.

## Verifica del 20 novembre 2026

Alle **15:23 CET** entrambi i container erano `healthy` con zero riavvii. Dalla VM, Tapo ha risposto HTTP 200 con `status=ok` e quattro telecamere configurate. Ajax ha risposto HTTP 200 con `confidence=live` e `link.status=up`. Il suo health check indicava il ricevitore SIA in ascolto e 47 frame ricevuti.

## Verifica del 27 novembre 2026

Alle **19:06 CET** entrambi i container erano `healthy` e le API locali rispondevano HTTP 200. Ajax riceveva i messaggi periodici dall’hub. L’ultimo disinserimento registrato risaliva al 26 novembre alle 21:27 CET, quindi la sua evidenza era scaduta secondo la soglia configurata di 120 secondi. Il bridge attendeva un nuovo evento di stato e il profilo desiderato di Tapo era `home`.

| Modalità Ajax | Profilo Tapo | Soggiorno | Notifiche configurate sulle quattro telecamere |
|---|---|---|---|
| Notte | `night` | Privacy attiva | Attive |
| Disattivato | `home` | Privacy attiva | Disattivate |
| Attivo | `away` | Privacy disattivata | Attive |

La lettura diretta da `/v1/status?refresh=true` ha confermato Soggiorno in privacy con notifiche disattivate. Camera Studio, Ingresso e Ingresso Retro erano irraggiungibili. Il servizio ritenta ogni 60 secondi per le telecamere ancora in attesa.

- **Notte.** Ajax ha riconosciuto i passaggi del 24 novembre alle 21:37 e del 25 novembre alle 23:04 CET. In entrambi i casi Tapo ha applicato il profilo solo a Soggiorno, dove la privacy impedisce i rilevamenti. Le tre C425 erano irraggiungibili durante il cambio.
- **Disattivato.** Dopo il passaggio del 26 novembre alle 21:27 CET, Soggiorno ha recepito subito `home`. I tentativi successivi hanno confermato l’applicazione a Ingresso Retro e Ingresso il 27 novembre, alle 06:48 e alle 09:08 CET rispettivamente. Camera Studio risultava ancora in attesa alle 19:06. Nei 28 cambi di profilo registrati nei log consultati, Camera Studio è risultata irraggiungibile al tentativo iniziale.
- **Attivo.** Il 26 novembre alle 07:46 CET il profilo è stato verificato su Soggiorno, Ingresso e Ingresso Retro. Camera Studio era irraggiungibile.

La verifica ha letto stato e log senza forzare cambi di modalità. Restano da confermare la raggiungibilità di Camera Studio mentre è sveglia e la consegna delle notifiche push sui telefoni.

### Correzione di Camera Studio alle 21:42 CET

Con la diretta Tapo aperta, l’indirizzo precedentemente configurato di Camera Studio non rispondeva. All’indirizzo mostrato nell’app, una lettura autenticata ha confermato la raggiungibilità e le notifiche ancora abilitate. È stato aggiornato solo l’host di Camera Studio in `config/tapo/config.toml` e riavviato il container Tapo. Il container Ajax ha continuato a funzionare. Entrambi gli health check sono tornati a rispondere HTTP 200.

Alle **21:44 CET** il riconciliatore aveva completato l’applicazione del profilo `home` e la coda era vuota. La lettura diretta ha confermato notifiche spente e privacy disattivata su Camera Studio. Una lettura delle 21:40 aveva già confermato notifiche spente su Ingresso, Ingresso Retro e Soggiorno, con Soggiorno in privacy. Ingresso e Ingresso Retro erano raggiungibili solo a tratti durante le sonde TCP. Il pannello FRITZ!Box richiedeva l’accesso, quindi la prenotazione DHCP di Camera Studio resta da verificare. Resta aperta la prova dei cambi di modalità con le C425 in standby.

Per ripristinare la configurazione precedente, usare `config/tapo/config.toml.before-studio-20261127T214200+0100` dalla directory dello stack e riavviare il solo servizio `tapo` con `docker compose -p tapo-ajax restart tapo`.

Alle **21:50 CET** lo stato Tapo indicava ancora `home` con la coda vuota e il collegamento SIA risultava attivo. Dalla VM, Soggiorno e Camera Studio accettavano connessioni TCP sulle porte di controllo (`443`) e della diretta locale (`8800`). Ingresso e Ingresso Retro non rispondevano su nessuna delle due durante la sonda. La prova non ha aperto flussi video, cambiato i profili o misurato i tempi di risveglio.

## Verifica del 28 novembre 2026

Alle **09:21 CET** gli health check rispondevano HTTP 200 e il collegamento SIA era attivo. Ajax riportava `disarmed` con evidenza `live` dopo l’evento delle 09:19:37. Tapo ha applicato il profilo `home` a tre telecamere e aveva ancora Ingresso Retro in attesa. La lettura diretta ha confermato Soggiorno in privacy con notifiche disattivate. Al passaggio a Notte delle 23:53 del giorno precedente, una sola telecamera aveva recepito il profilo al tentativo iniziale.

L’utente ha confermato la ricezione di «Test ingresso». La Smart Action di prova usa **Persona rilevata** su Ingresso e **Privacy attiva** su Soggiorno come condizione. Questa prova conferma un percorso di consegna. Per seguire tutte e tre le modalità Ajax occorre una condizione che distingua Notte da Disattivato, dato che in entrambi i casi Soggiorno è in privacy.
