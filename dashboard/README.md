# Dashboard homelab

Pagina unica, in sola lettura, con lo stato dei servizi dell'homelab:

| Card | Da dove legge | Cosa mostra |
|---|---|---|
| Allarme Ajax | `ajax-connector` · `127.0.0.1:8082` | stato impianto, affidabilità, collegamento hub, ultimo evento, errori SIA |
| Telecamere Tapo | `tapo-connector` · `127.0.0.1:8080` | profilo attuale, se segue Ajax, esito per camera, camere in attesa |
| Pi-hole | API v6 · `127.0.0.1:80` | blocco attivo, query e bloccate, domini in lista, top bloccati, aggiornamenti |
| Home Assistant | REST API · `192.168.1.200:8123` | versione, stato, entità non disponibili, aggiornamenti, persone |
| VM docker | `/proc` e disco della VM | uptime, carico, RAM, disco |

Il browser parla solo con la dashboard (`/api/status`): password e token
restano sul server, e le API di Ajax e Tapo possono continuare ad ascoltare
solo su `127.0.0.1`.

## Installazione sulla VM

Sul **Mac**:

```bash
scp -r ~/PersonalProjects/home-lab/dashboard davide@192.168.1.201:~/homelab/
ssh davide@192.168.1.201
```

Sulla **VM**:

```bash
cd ~/homelab/dashboard
cp .env.example .env
chmod 600 .env
nano .env                  # PIHOLE_PASSWORD e HA_TOKEN; Ctrl+O, Invio, Ctrl+X
docker compose up -d --build
```

Poi apri **http://192.168.1.201:8090**.

- **Pi-hole:** conviene una *app password* (Impostazioni › Web interface / API ›
  modalità Expert › Configure app password) invece della password dell'interfaccia.
- **Home Assistant:** Profilo › Sicurezza › Token di accesso a lunga durata.
  Senza token la card mostra solo se HA risponde.

## Aggiornare

Dopo aver modificato i file sul Mac:

```bash
scp -r ~/PersonalProjects/home-lab/dashboard/app ~/PersonalProjects/home-lab/dashboard/Dockerfile \
    ~/PersonalProjects/home-lab/dashboard/requirements.txt ~/PersonalProjects/home-lab/dashboard/docker-compose.yml \
    davide@192.168.1.201:~/homelab/dashboard/
ssh davide@192.168.1.201 'cd ~/homelab/dashboard && docker compose up -d --build'
```

Il file `.env` sulla VM non viene toccato.

## Aggiungere un servizio

1. In `app/main.py` scrivi una funzione `probe_<nome>()` che restituisce
   `result(id, nome, status, summary, data=...)` con `status` fra
   `ok`, `warn`, `down`, `unconfigured`, e aggiungila in `Aggregator.collect`.
2. In `app/static/app.js` aggiungi `render<Nome>(data)` in `RENDERERS` e l'id in `ORDER`.

## Sicurezza

La dashboard non ha login e mostra lo stato dell'allarme: è pensata per la LAN
di casa (e più avanti per Tailscale). Non inoltrare la porta 8090 dal router.
