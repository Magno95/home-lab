# Changelog

Le versioni di questo changelog si riferiscono al repository Home-lab. Le versioni dei singoli servizi sono riportate nelle rispettive schede.

## Non rilasciato

## v1.16.0 — 2026-12-07

- Aggiunta e verificata l’automazione che riporta il Calorifero Bagno da Automatica a Riscaldamento, conservando l’obiettivo impostato.

## v1.15.3 — 2026-12-07

- Documentato l’esito del controllo sulla modalità del Calorifero Bagno e sull’azione al cambio di fascia.

## v1.15.2 — 2026-12-07

- Documentato il controllo della soglia di riapertura e della modalità del termostato del Bagno.

## v1.15.1 — 2026-12-06

- Riattivata e verificata la sorgente di temperatura esterna delle valvole di Bagno e Studio dopo l’aggiornamento firmware.

## v1.15.0 — 2026-12-05

- Aggiunti a Storico sensori i grafici di temperatura effettiva e obiettivo dei caloriferi e le medie ambientali del giorno, della settimana e del mese per Bagno e Studio.

## v1.14.0 — 2026-12-05

- Attivato il programma dello Studio con fasce feriali e del fine settimana e verificata l’applicazione della temperatura al termostato.

## v1.13.0 — 2026-12-05

- Attivato il programma del Bagno con fasce feriali e del fine settimana. La prosecuzione della stessa fascia a mezzanotte mantiene la regolazione manuale.

## v1.12.0 — 2026-12-05

- Aggiunta la plancia Riscaldamento con calendari settimanali modificabili per Bagno e Studio e applicazione della temperatura all’inizio di ogni fascia.

## v1.11.0 — 2026-12-05

- Aggiunti i termostati del Bagno e dello Studio al bridge HomeKit già abbinato e verificata la loro comparsa in Apple Casa.

## v1.10.0 — 2026-12-05

- Collegato il sensore ambiente del Bagno alla nuova valvola SONOFF e verificata la lettura sul termostato.

## v1.9.0 — 2026-12-05

- Attivata la sincronizzazione della temperatura ambiente con la valvola SONOFF dello Studio e verificato che il termostato usi la lettura del sensore della stanza.

## v1.8.0 — 2026-12-05

- Documentato l’abbinamento ZHA della valvola SONOFF TRVZB dello Studio e verificate le letture del termostato e della batteria.

## v1.7.0 — 2026-12-01

- Aggiunti alla vista Lavasciuga lo stato rilevato dalla potenza e i conteggi di lavaggi e asciugature per giorno, settimana e mese correnti.

## v1.6.0 — 2026-12-01

- Aggiunto il blocco DNS di Fullstory su Pi-hole e verificato su A e AAAA. Confermata la risoluzione di Google Tag Manager e Amplitude con le eccezioni per i test di lavoro.

## v1.5.0 — 2026-12-01

- Mostrati i consumi e i costi stimati di oggi, della settimana e del mese correnti nelle quattro viste di Storico prese. Sostituito il grafico cumulativo con il consumo per giorno.

## v1.4.1 — 2026-12-01

- Documentati i risultati della verifica dei tracker pubblicitari e le eccezioni locali rilevate su Pi-hole.

## v1.4.0 — 2026-12-01

- Aggiunto a Pi-hole il blocco esatto di `connect.facebook.net` per limitare il Meta Pixel. Verificati dal Mac il blocco IPv4 e IPv6 e la risoluzione di Facebook, di un dominio pubblico e di Giorno.

## v1.3.0 — 2026-11-30

- Aggiunta la stima della sola energia nelle quattro viste di Storico prese, con una tariffa di riferimento modificabile in Home Assistant.

## v1.2.0 — 2026-11-29

- Aggiunte e verificate le viste Bagno e Camera da letto in Storico sensori, con i grafici di temperatura e umidità delle ultime 24 ore.

## v1.1.0 — 2026-11-29

- Aggiunto il sensore SONOFF SNZB-02D al Bagno in Home Assistant e verificate le letture di temperatura, umidità e batteria.
- Assegnato il sensore SONOFF SNZB-02D alla Camera da letto e verificate le letture di temperatura, umidità e batteria.
- Impostati i sensori di temperatura di riferimento per Bagno e Camera da letto e verificate le letture sotto i nomi delle stanze in Panoramica.

## v1.0.0 — 2026-11-29

- Prima versione dell’inventario, delle guide operative e delle configurazioni già documentate per Proxmox, Pi-hole, Tailscale e Home Assistant.
- Inclusi i sorgenti della dashboard di stato e lo script di verifica SMART del disco. Lo stato operativo dei servizi e le verifiche aperte sono riportati nel [README](README.md).
- Aggiunte le regole per commit, changelog, tag e ripristino. Esclusi da Git i file di ambiente locali, le chiavi e gli artefatti temporanei.
- Registrata in `skills-lock.json` la versione della skill Home Assistant installata localmente.
