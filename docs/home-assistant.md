# Home Assistant OS e Zigbee

## VM 102 sul Lenovo

Installata via SSH su `pve` il 25 novembre 2026. L’installazione parte da un’immagine nuova, secondo la scelta già documentata nella [scheda hardware](lenovo-hardware.md).

- Proxmox `102 home-assistant`, 2 vCPU, 2 GiB RAM, disco da 32 GiB su `local-lvm`, avvio automatico. Q35, OVMF con disco EFI e Secure Boot disattivato, VirtIO SCSI e QEMU Guest Agent.
- Immagine [Home Assistant OS 18.4 per QEMU/Proxmox](https://github.com/home-assistant/operating-system/releases/tag/18.4). Archivio `haos_ova-18.4.qcow2.xz` verificato con il digest SHA-256 pubblicato da GitHub, decompresso e importato su `scsi0`.
- Bridge `vmbr0`, IPv4 in DHCP. Il 25 novembre il QEMU Guest Agent ha riportato `192.168.1.37` su `enp6s18`. Accesso in LAN [su porta 80](http://192.168.1.37/). La porta 8123 reindirizza alla porta 80. Per ritrovare l’indirizzo dopo un cambio di lease, usa `qm guest cmd 102 network-get-interfaces` su Proxmox.
- Home Assistant Core 2026.11.3 in esecuzione. Il 25 novembre l’API di onboarding ha confermato tutti i passaggi completati e Chrome ha mostrato la dashboard autenticata.
- La VM rientra nel job Proxmox delle 03:00 su `backup-usb`, configurato per tutte le VM. Il primo archivio della 102 resta da verificare.
- Per le operazioni su Core dal Mac, usa la CLI HAOS via SSH su Proxmox, per esempio `ssh homelab-pve 'qm guest exec 102 --timeout 90 -- /usr/bin/ha core check'`. Per i registri di dispositivi ed entità e le configurazioni delle plance si usa anche l’API WebSocket autenticata. [CLI HAOS](https://www.home-assistant.io/common-tasks/os/#home-assistant-via-the-command-line) · [API WebSocket](https://developers.home-assistant.io/docs/api/websocket/)

## Coordinatore Zigbee

- SONOFF Dongle Plus MG24 collegato al Lenovo. Proxmox lo passa alla VM con `usb0: host=10c4:ea60`. Il 25 novembre il monitor QEMU e la directory `/dev/serial/by-id/` dentro HAOS hanno entrambi confermato il rilevamento del dongle.
- Il 25 novembre l’interfaccia di [ZHA](http://192.168.1.37/config/zha/dashboard) ha confermato la rete sul canale 20, radio `ezsp`, 115200 baud. Il percorso seriale persistente inizia con `/dev/serial/by-id/usb-SONOFF_SONOFF_Dongle_Plus_MG24_`.
- Primo sensore SONOFF SNZB-02D abbinato il 25 novembre tramite **Aggiungi dispositivo** in ZHA. Tieni premuto il pulsante posteriore per 5 secondi finché l’icona del segnale lampeggia lentamente. Home Assistant ha completato l’inizializzazione e mostrato letture di temperatura, umidità e batteria. [Manuale SONOFF](https://support.sonoff.tech/snzb-02d-usermanual/)
- Sensore assegnato all’[area Studio](http://192.168.1.37/config/areas/area/studio) il 25 novembre. Le sue entità di temperatura e umidità sono impostate come letture di riferimento dell’area. Entrambi i grafici hanno mostrato dati nello [storico dello Studio](http://192.168.1.37/history?entity_id=sensor.sonoff_snzb_02d_temperatura%2Csensor.sonoff_snzb_02d_umidita).
- Presa SONOFF S60ZBTPF abbinata in ZHA il 25 novembre e rinominata [Presa lavasciuga](http://192.168.1.37/config/devices/device/6c9eeacb74add2b37b983610ae6626ee) nell’area Bagno. Il coordinatore ha accettato l’apertura della rete e l’inizializzazione è riuscita dopo un secondo tentativo. Verificate in Home Assistant le entità di potenza, energia, corrente e tensione. [Manuale SONOFF](https://support.sonoff.tech/s60zbtpf-usermanual/)
- Dopo il riposizionamento in Bagno, il controllo via SSH in sola lettura del database Zigbee ha confermato un messaggio ricevuto alle 18:20:35 CET del 25 novembre, 41 secondi prima del controllo.
- [Storico della presa lavasciuga](http://192.168.1.37/history?entity_id=sensor.sonoff_s60zbtpf_sommatoria_consegnata%2Csensor.sonoff_s60zbtpf_potenza) verificato il 25 novembre sia nel database di Home Assistant sia in Chrome. Il grafico **Sommatoria consegnata** mostra il contatore di energia in kWh, mentre **Potenza** mostra l’assorbimento in W. Al primo controllo erano presenti soltanto letture iniziali a zero.
- Seconda presa SONOFF S60ZBTPF rilevata in ZHA il 25 novembre, rinominata [Presa scaldasalviette](http://192.168.1.37/config/devices/device/5cb6560554bbaf11c9a6e9916cb456a8) e assegnata a Bagno via API locale. Verificati gli stati delle entità di energia, potenza e tensione.
- [Topologia Zigbee](http://192.168.1.37/config/zha/visualization) aggiornata il 25 novembre. I descrittori Zigbee confermano entrambe le prese come instradatori. La scansione vede entrambe le prese come vicine al coordinatore e tra loro. Nella tabella della presa lavasciuga, il SONOFF SNZB-02D dello Studio risulta un dispositivo figlio. [Guida ZHA](https://www.home-assistant.io/integrations/zha/#visualization-of-the-zigbee-network-topology-and-device-links)
- Terza presa SONOFF S60ZBTPF rilevata in ZHA il 29 novembre, rinominata [Presa stufetta](http://192.168.1.37/config/devices/device/d6bf104bc69711c78f4e7e21c0075f37) e assegnata a Bagno. Con la presa spenta, Home Assistant mostrava 0 W e 0 kWh.
- Secondo SONOFF SNZB-02D abbinato in ZHA il 29 novembre e assegnato all’area Bagno con il nome **Sensore bagno**. Dopo l’inizializzazione la scheda del dispositivo ha mostrato valori per temperatura, umidità e batteria. [Sensore bagno](http://192.168.1.37/config/devices/device/554bbbc366ea8d09491a43b5872aeeed)
- Terzo SONOFF SNZB-02D rilevato in ZHA il 29 novembre, rinominato **Sensore camera da letto** e assegnato all’area Camera da letto. La scheda del dispositivo ha mostrato valori per temperatura, umidità e batteria. [Sensore camera da letto](http://192.168.1.37/config/devices/device/76de1f4d70d24a968dbd5bd6fd348216)
- Valvola SONOFF TRVZB abbinata in ZHA il 5 dicembre 2026 con il nome [Calorifero Studio](http://192.168.1.37/config/devices/device/9cfccbd88358330eb3f36f62716af0b9) e assegnata all’area Studio. Il Recorder ha registrato 22,2 °C di temperatura rilevata, obiettivo 19 °C, modalità riscaldamento con richiesta inattiva e batteria al 100%. Il termostato è `climate.studio_calorifero_studio_termostato` e la batteria è `sensor.studio_calorifero_studio_batteria`. [Manuale SONOFF](https://support.sonoff.tech/trvzb-usermanual/)

## Temperatura ambiente del Calorifero Studio

Home Assistant inoltra alla valvola SONOFF TRVZB la lettura del sensore SNZB-02D dello Studio (`sensor.sonoff_snzb_02d_temperatura`). La valvola usa tale valore per regolare il riscaldamento quando **External temperature sensor** è acceso. La temperatura desiderata si imposta dal termostato. [Calorifero Studio](http://192.168.1.37/config/devices/device/9cfccbd88358330eb3f36f62716af0b9) · [Guida SONOFF](https://sonoff.tech/blogs/news/sonoff-trv-with-an-external-temperature-sensor-home-assistant)

L’automazione invia la lettura quando cambia, all’avvio di Home Assistant, all’attivazione del sensore esterno o quando l’ingresso ZHA torna disponibile. Invia solo valori numerici tra 0 e 99,9 °C. Per ricrearla, incolla la configurazione nell’editor YAML di una nuova automazione. [Automazione attiva](http://192.168.1.37/config/automation/edit/1796484644958) · [Configurazione YAML](../services/home-assistant/calorifero-studio-temperatura-ambiente.yaml)

Il 5 dicembre 2026, alle 16:31 CET, l’accensione del sensore esterno ha avviato l’automazione. Il sensore ambiente, l’ingresso ZHA e la temperatura corrente del termostato mostravano tutti **19,3 °C**. Il termostato indicava **19 °C** come obiettivo, con riscaldamento inattivo.

Per tornare al sensore interno, disattiva l’automazione e spegni **External temperature sensor** dalla configurazione del dispositivo. [Automazione](http://192.168.1.37/config/automation/edit/1796484644958) · [Calorifero Studio](http://192.168.1.37/config/devices/device/9cfccbd88358330eb3f36f62716af0b9)

## Temperatura ambiente del Calorifero Bagno

La valvola SONOFF TRVZB **Calorifero Bagno** è abbinata in ZHA, nell’area Bagno. Usa la lettura del sensore SNZB-02D `sensor.sensore_bagno_temperatura`, che l’automazione sincronizza quando cambia, all’avvio di Home Assistant, all’attivazione del sensore esterno o quando l’ingresso ZHA torna disponibile. [Calorifero Bagno](http://192.168.1.37/config/devices/device/dc2bc8635854342957253f9e0709e93d) · [Automazione attiva](http://192.168.1.37/config/automation/edit/1796485377622) · [Configurazione YAML](../services/home-assistant/calorifero-bagno-temperatura-ambiente.yaml)

Il 5 dicembre 2026 alle 16:43 CET, sensore ambiente, ingresso ZHA e termostato indicavano tutti **19,1 °C**. Il termostato indicava **19 °C** come obiettivo, con riscaldamento inattivo e batteria al **100%**.

Per tornare al sensore interno, disattiva l’automazione del Bagno e spegni **External temperature sensor** nella pagina della valvola.

### Ripristino della sorgente esterna dopo l’aggiornamento firmware

Il 5 dicembre 2026, durante il passaggio dalla versione 1.4.4 alla 1.4.9, gli interruttori **External temperature sensor** sono passati a **Spento** sullo Studio alle 18:00 e sul Bagno alle 18:01 CET. Il 6 dicembre il sensore del Bagno riportava **17,9 °C** mentre il termostato usava **20,0 °C** e risultava inattivo.

Il 6 dicembre alle 13:49 CET sono stati riattivati entrambi gli interruttori dalla configurazione ZHA. Verificata la sincronizzazione di sensore ambiente, ingresso ZHA e termostato a **17,9 °C** nel Bagno e **19,3 °C** nello Studio. Il Bagno indicava **Riscaldamento** con obiettivo **20 °C**. Per ripetere il ripristino dopo un aggiornamento, accendi **External temperature sensor** nella pagina della valvola e controlla che la temperatura attuale del termostato coincida con quella del sensore della stanza. [Calorifero Bagno](http://192.168.1.37/config/devices/device/dc2bc8635854342957253f9e0709e93d) · [Calorifero Studio](http://192.168.1.37/config/devices/device/9cfccbd88358330eb3f36f62716af0b9)

### Stato inattivo e soglia di riapertura

Il 7 dicembre alle 08:19 CET, la valvola del Bagno era in modalità **Riscaldamento** e riportava attività **Inattivo**. Il sensore ambiente, l’ingresso ZHA e il termostato indicavano tutti **18,5 °C**. Con obiettivo **19 °C** e **Temperature control accuracy** impostata a **−1 °C**, la valvola riapre intorno a **18 °C**. Lo storico mostra che alle 07:30 l’obiettivo era sceso da 20,5 a 19 °C e la valvola era diventata inattiva dopo aver letto 19,1 °C. [Attività dei termostati](https://www.home-assistant.io/integrations/climate/) · [Soglia di riapertura del modello](https://www.zigbee2mqtt.io/devices/TRVZB.html#temperature-accuracy-numeric)

Alle 08:25 la valvola è passata alla modalità automatica interna, esposta da ZHA come `heat_cool`. Le fasce di Home Assistant sono state configurate per l’uso in modalità **Riscaldamento**. Alle 08:34 il Bagno risultava ancora in modalità automatica, con sensore esterno attivo e obiettivo della fascia corrente pari a 19 °C. La configurazione attiva dell’automazione invia solo la temperatura al cambio di fascia. [Modalità della valvola](https://support.sonoff.tech/trvzb-usermanual/)

### Ripristino della modalità Riscaldamento

L’automazione del Bagno riporta la valvola in **Riscaldamento** quando ZHA segnala la modalità **Automatica** (`heat_cool`). Il trigger di stato copre anche il ritorno online in quella modalità. L’azione scrive solo la modalità, così una regolazione manuale della temperatura può valere fino alla fascia successiva. Se vuoi usare la programmazione interna, disattiva questa automazione e seleziona **Automatica** sulla valvola. [Automazione attiva](http://192.168.1.37/config/automation/edit/1796630963442) · [YAML](../services/home-assistant/bagno-modalita-riscaldamento.yaml)

Il 7 dicembre 2026 alle 09:14 CET la prova Zigbee ha mostrato il passaggio da Automatica a Riscaldamento in circa un secondo, con l’obiettivo manuale a **18,5 °C** ancora attivo dopo il ritorno. La plancia e lo storico hanno poi confermato **Riscaldamento**, obiettivo **19 °C** della fascia corrente e sensore esterno attivo.

## Programmazione del riscaldamento

La plancia **Riscaldamento** mostra temperatura ambiente e obiettivo per Bagno e Studio. I pulsanti **Modifica fasce** aprono i rispettivi calendari `schedule.programma_bagno` e `schedule.programma_studio`, creati come aiutanti **Calendarizzazione**. Nella griglia settimanale crea una fascia, aprila e inserisci in **Dati aggiuntivi** un valore come `temperatura: 20.5` in °C, con il punto per i decimali. Salva la fascia e seleziona **Aggiorna** per salvare il calendario. [Plancia Riscaldamento](http://192.168.1.37/dashboard-riscaldamento/caloriferi) · [Calendari Home Assistant](https://www.home-assistant.io/integrations/schedule/#adding-additional-data)

All’inizio di ogni fascia l’automazione applica l’obiettivo al termostato corrispondente. Una modifica manuale da Casa, Home Assistant o dalla valvola vale fino all’inizio della fascia successiva. Per abbassare la temperatura a fine giornata, aggiungi una fascia che cominci all’ora desiderata. [Automazione attiva](http://192.168.1.37/config/automation/edit/1796487009105)

Il 5 dicembre 2026 sono stati verificati in Chrome i due termostati e l’apertura di entrambi gli editor direttamente dalla plancia. I calendari erano inizialmente vuoti. In un processo Home Assistant isolato sono stati verificati i destinatari per entrambe le stanze e il rifiuto di temperature mancanti, non numeriche o oltre i limiti del termostato.

Il 5 dicembre alle 17:33 CET sono state verificate le 31 fasce del Bagno nell’editor e tramite API. L’automazione ha applicato **19,5 °C** per la fascia attiva del sabato. I blocchi a mezzanotte con `continua: true` proseguono la fascia precedente se la temperatura programmata coincide. Una prova isolata ha verificato il mantenimento della regolazione manuale a mezzanotte e l’applicazione del successivo cambio di fascia. Per ripristinare il calendario vuoto, rimuovi le fasce di **Programma Bagno** nell’editor e salva. [Calendario del Bagno](http://192.168.1.37/config/helpers?more-info-entity-id=schedule.programma_bagno&more-info-view=settings)

Il 5 dicembre alle 17:37 CET sono state verificate le 17 fasce dello Studio e l’applicazione di **19 °C** al termostato per la fascia attiva del sabato. I blocchi notturni adiacenti con la stessa temperatura mantengono le modifiche manuali quando proseguono oltre mezzanotte. Per ripristinare il calendario vuoto, rimuovi le fasce di **Programma Studio** nell’editor e salva. [Calendario dello Studio](http://192.168.1.37/config/helpers?more-info-entity-id=schedule.programma_studio&more-info-view=settings)

Per sospendere la programmazione, disattiva l’automazione. Per rimuoverla, elimina l’automazione, gli aiutanti **Programma Bagno** e **Programma Studio** e la plancia **Riscaldamento** dalle impostazioni. Per ricrearla, crea prima i due aiutanti e poi copia le configurazioni nei rispettivi editor YAML. [Automazione YAML](../services/home-assistant/programmazione-riscaldamento.yaml) · [Plancia YAML](../services/home-assistant/plancia-riscaldamento.yaml)

## Temperature in Panoramica

La [Panoramica](http://192.168.1.37/home/overview) mostra sotto il nome della stanza la lettura del sensore di temperatura selezionato nelle impostazioni dell’area. Il 29 novembre sono state verificate in Chrome le schede di **Bagno** (17,3 °C), **Camera da letto** (19,5 °C) e **Studio** (19,7 °C). [Impostazioni delle aree](https://www.home-assistant.io/docs/organizing/areas/#editing-an-area)

| Area | Sensore di temperatura di riferimento |
|---|---|
| Bagno | `sensor.sensore_bagno_temperatura` |
| Camera da letto | `sensor.sonoff_snzb_02d_temperatura_2` |
| Studio | `sensor.sonoff_snzb_02d_temperatura` |

Per ripristinare la visualizzazione precedente, rimuovi la selezione del sensore di temperatura in **Sensori correlati** nelle impostazioni delle aree Bagno e Camera da letto.

## Plance dello storico

Le plance sono nella barra laterale di Home Assistant. I grafici di temperatura, umidità e potenza mostrano le ultime 24 ore.

- [Storico sensori](http://192.168.1.37/storico-sensori) mostra temperatura e umidità, con una vista per [Studio](http://192.168.1.37/storico-sensori/studio), [Bagno](http://192.168.1.37/storico-sensori/bagno) e [Camera da letto](http://192.168.1.37/storico-sensori/camera-da-letto). Il 29 novembre 2026 sono state verificate le letture nei quattro grafici delle due nuove viste. Per rimuovere una vista aggiunta, apri la modifica della plancia ed elimina la relativa vista.
- [Storico prese](http://192.168.1.37/storico-prese) mostra energia in kWh e potenza in W per [Totale prese](http://192.168.1.37/storico-prese/totale), [Lavasciuga](http://192.168.1.37/storico-prese/lavasciuga), [Scaldasalviette](http://192.168.1.37/storico-prese/scaldasalviette) e [Stufetta](http://192.168.1.37/storico-prese/stufetta).
- Ogni vista mostra il consumo di ciascun giorno negli ultimi 14 giorni con un grafico a barre. La vista predefinita **Totale prese** aggrega i consumi e somma la potenza istantanea delle letture disponibili. Lo storico aggregato parte dal 29 novembre 2026. [Scheda Grafico delle statistiche](https://www.home-assistant.io/dashboards/statistics-graph/)

### Temperatura del termostato e medie ambientali

Nelle viste **Bagno** e **Studio**, la scheda **Temperatura e obiettivo (24 h)** sovrappone la temperatura attuale usata dal termostato e il suo obiettivo effettivo, comprese le modifiche manuali. La temperatura attuale segue il sensore ambiente dall’attivazione della sorgente esterna. Lo storico del termostato inizia con il suo abbinamento. [Bagno](http://192.168.1.37/storico-sensori/bagno) · [Studio](http://192.168.1.37/storico-sensori/studio)

La tabella **Medie ambientali** usa i sensori SNZB-02D delle due stanze. Le medie si basano sulle ore registrate dal Recorder dal principio del giorno, dal lunedì e dal primo del mese, nel fuso orario di Home Assistant. Il calcolo si aggiorna ogni ora e a mezzanotte. Il trattino indica un periodo ancora privo di dati. Il 5 dicembre 2026 sono state verificate le due viste in Chrome e confrontate tutte e dodici le medie con le statistiche orarie del Recorder. [Statistiche del Recorder](https://www.home-assistant.io/actions/recorder.get_statistics/)

Il template è in [medie-ambientali.yaml](../services/home-assistant/medie-ambientali.yaml), incluso da `/config/configuration.yaml` con `template medie ambientali: !include medie-ambientali.yaml`. Esegui `ha core check` e `template.reload` per applicare le modifiche. I [blocchi delle due viste](../services/home-assistant/storico-sensori-termostati-medie.json) vanno inseriti all’inizio di `sections` nella rispettiva stanza.

Per ripristinare la plancia precedente, puoi rimuovere le nuove schede dall’editor o caricare `/config/lovelace.storico_sensori.before-termostati-medie-20261205.json` con `lovelace/config/save` per `storico-sensori`. Rimuovi poi la riga di inclusione di `medie-ambientali.yaml` da `configuration.yaml`, verifica e ricarica i template. La copia precedente è `/config/configuration.yaml.before-medie-ambientali-20261205`. [API WebSocket](https://developers.home-assistant.io/docs/api/websocket/)

### Stima del costo dell’energia

- La scheda **Consumi e costo stimato** mostra kWh ed euro per **Oggi** (da mezzanotte), **Settimana corrente** (da lunedì) e **Mese corrente** (dal primo giorno). Home Assistant usa il suo fuso orario locale e aggiorna le somme ogni cinque minuti con lo storico del Recorder. Il trattino nella colonna **Consumo** indica che Home Assistant è ancora in attesa di dati per il periodo. [Statistiche del Recorder](https://www.home-assistant.io/actions/recorder.get_statistics/)
- Il costo moltiplica i kWh del periodo per la tariffa di riferimento della sola quota consumi per la vendita di energia elettrica. La stima esclude tariffe regolate di rete, oneri di sistema, quote fisse e di potenza, accise e IVA.
- Per aggiornare la tariffa, apri [Aiutanti](http://192.168.1.37/config/helpers), seleziona **Tariffa energia** e immetti il nuovo prezzo unitario in €/kWh. Modifica il mese indicato nel nome e mantieni l’ID `input_number.tariffa_energia_di_riferimento`. Il nuovo prezzo si applica ai consumi mostrati in tutti e tre i periodi.
- Il 1 dicembre 2026 sono stati verificati il calcolo del Recorder sulle quattro fonti, la configurazione delle quattro viste tramite API e la resa in Chrome per **Totale prese** e **Lavasciuga**. `ha core check` è riuscito prima della ricarica dei template.
- Il sensore dei periodi è in [prese-monitorate.yaml](../services/home-assistant/prese-monitorate.yaml). La [scheda Markdown](../services/home-assistant/consumi-prese-card.yaml) usa come prima entità il contatore della vista. Per ripristinare la plancia precedente, invia il contenuto di `/config/lovelace.storico_prese.before-periodi-20261201.json` come `config` di `lovelace/config/save` con `url_path: storico-prese`. Ripristina `/config/prese-monitorate.yaml` da `/config/prese-monitorate.yaml.before-periodi-20261201`, verifica con `ha core check` e usa `template.reload`. [API WebSocket](https://developers.home-assistant.io/docs/api/websocket/)

### Totali delle prese

- Home Assistant cerca ogni 15 secondi i dispositivi con uno switch di classe `outlet` o riconoscibili come prese dal nome o modello, tra cui SONOFF S60ZB. Se un modello generico non espone la classe `outlet`, assegnargli un nome come **Presa scrivania** lo fa rientrare nella ricerca. Ogni dispositivo contribuisce con un sensore di potenza e un contatore di energia, se li espone. [Funzione device_entities](https://www.home-assistant.io/template-functions/device_entities/)
- La prima lettura di ogni contatore inizia la misurazione per quella presa. Le letture successive aggiungono al totale solo l’incremento; Home Assistant conserva l’ultima lettura quando il contatore diventa indisponibile. Il 29 novembre il Recorder ha registrato tre fonti di potenza disponibili e tre contatori di energia.
- La configurazione è in [prese-monitorate.yaml](../services/home-assistant/prese-monitorate.yaml). Su HAOS il file va in `/config/prese-monitorate.yaml` ed è caricato con `template: !include prese-monitorate.yaml` da `/config/configuration.yaml`. Dopo una modifica, esegui `ha core check` e ricarica i template con `template.reload`.
- Per rimuovere i totali, elimina l’inclusione `template:` e la vista **Totale prese**, poi verifica la configurazione e riavvia Core. Per ripristinare tutta la configurazione e la plancia precedenti all’intervento del 29 novembre, usa le copie `/config/configuration.yaml.before-prese-20261129` e `/config/lovelace.storico_prese.before-20261129.json`. Ripristina il file della plancia in `/config/.storage/lovelace.storico_prese` a Core fermo.

### Cicli della lavasciuga

- La scheda **Cicli lavasciuga** nella [vista Lavasciuga](http://192.168.1.37/storico-prese/lavasciuga) mostra lo stato rilevato e i cicli completati oggi, nella settimana corrente e nel mese corrente. Un programma combinato può aggiungere un lavaggio e un’asciugatura.
- Il sensore `sensor.lavasciuga_cicli` campiona la presa ogni 30 secondi. Riconosce il lavaggio dopo tre minuti consecutivi ad almeno 1.500 W e l’asciugatura dopo venti minuti consecutivi tra 220 e 550 W. Registra le fasi riconosciute dopo 15 minuti sotto 8 W e assegna il ciclo alla data dell’ultima attività. I lavaggi a freddo e le asciugature brevi possono sfuggire al conteggio.
- Il sensore ripristina lo stato agli avvii di Home Assistant e conserva le date dei cicli per 45 giorni. In caso di spegnimento della presa o di perdita della lettura, scarta la sessione interrotta. [Ripristino dei sensori template](https://www.home-assistant.io/integrations/template/#trigger-based-template-entities)
- Il 1 dicembre 2026 `ha core check` è riuscito. Il motore dei template ha riprodotto dal Recorder un lavaggio, un’asciugatura e un profilo con entrambe le firme. Verificati in Chrome i tre periodi e nel Recorder il salvataggio dei due cicli confermati.
- Per registrare un ciclo verificato manualmente, usa l’evento `homelab_lavasciuga_ciclo_confermato` con `modo` (`lavaggio` o `asciugatura`) e `fine` (data e ora ISO 8601 con fuso orario). Ripetere lo stesso modo e orario conta una sola volta.
- La logica è in [prese-monitorate.yaml](../services/home-assistant/prese-monitorate.yaml) e la scheda è in [cicli-lavasciuga-card.yaml](../services/home-assistant/cicli-lavasciuga-card.yaml). Per il ripristino, rimuovi la scheda **Cicli lavasciuga** dalla vista oppure carica la copia `/config/lovelace.storico_prese.before-cicli-20261201.json` via `lovelace/config/save`. Ripristina poi `/config/prese-monitorate.yaml` da `/config/prese-monitorate.yaml.before-cicli-20261201`, verifica con `ha core check` e usa `template.reload`.

## Apple Casa

Il 25 novembre 2026 è stato configurato **Prese Bagno** con l’integrazione HomeKit Bridge in `/config/configuration.yaml`. Il filtro `include_entities` pubblica le prese come accessori `outlet` e i caloriferi come accessori `thermostat`.

| Nome in Casa | Entità Home Assistant |
|---|---|
| Presa lavasciuga | `switch.sonoff_s60zbtpf` |
| Presa scaldasalviette | `switch.sonoff_s60zbtpf_2` |
| Presa stufetta | `switch.presa_stufetta` |
| Calorifero Studio | `climate.studio_calorifero_studio_termostato` |
| Calorifero Bagno | `climate.bagno_calorifero_bagno_termostato` |

- Dopo `ha core check` e il riavvio di Core, Home Assistant ha risposto via HTTP e ha registrato nuovamente lo stato di entrambe le prese. Il Mac ha rilevato `Prese Bagno` via Bonjour (`_hap._tcp`) sulla porta `21063/tcp`. L’endpoint HomeKit ha risposto HTTP 401 a una richiesta senza abbinamento.
- Per abbinare il bridge, apri **Notifiche** in Home Assistant sul Mac. Su iPhone o iPad connesso al Wi‑Fi di casa, apri **Casa → + → Aggiungi accessorio** e scansiona il QR. Puoi anche selezionare **Prese Bagno** tra gli accessori rilevati e inserire il codice a otto cifre della stessa notifica. L’abbinamento del bridge aggiunge entrambe le prese, che puoi assegnare alla stanza **Bagno**. Il 25 novembre l’utente ha confermato il collegamento e Home Assistant ha registrato l’abbinamento. [Home Assistant](http://192.168.1.37/) · [Guida HomeKit Bridge](https://www.home-assistant.io/integrations/homekit/#setup) · [Guida Apple](https://support.apple.com/it-it/guide/iphone/-iph125110541/ios)
- Casa offre accensione, spegnimento e stato delle prese. Le misure di energia e potenza sono disponibili in [Storico prese](http://192.168.1.37/storico-prese).
- Il 29 novembre 2026 la **Presa stufetta** è stata aggiunta al bridge esistente e verificata spenta nell’app Casa sul Mac, nella stanza **Predefinita**. Per rimuovere questa presa dal bridge, elimina `switch.presa_stufetta` sia da `include_entities` sia da `entity_config`, poi esegui `ha core check` e riavvia Core.
- Il 5 dicembre 2026 sono stati aggiunti i due termostati a `include_entities` e a `entity_config` con i nomi in tabella. Dopo `ha core check` e `homekit.reload`, il bridge già abbinato ha mostrato entrambi i termostati nell’app Casa sul Mac, nella stanza **Predefinita**. [Ricarica HomeKit](https://www.home-assistant.io/actions/homekit.reload/)
- Per rimuovere i termostati, elimina le due entità da `include_entities` e `entity_config`, quindi esegui `ha core check` e `homekit.reload`. La copia precedente è `/config/configuration.yaml.before-homekit-termostati-20261205`.
- Per disattivare il bridge, rimuovi **Prese Bagno** da Casa se è già abbinato, elimina il blocco `homekit:` da `configuration.yaml`, esegui `ha core check` e riavvia Core. La copia precedente alla modifica è `/config/configuration.yaml.before-homekit-20261125`. Per il ripristino su un’altra istanza conserva anche i file `.storage/homekit.*` se vuoi mantenere l’abbinamento. [Migrazione HomeKit](https://www.home-assistant.io/integrations/homekit/#move-home-assistant-install)

## Timer dello scaldasalviette

- Ogni passaggio da spento ad acceso di `switch.sonoff_s60zbtpf_2` avvia `timer.scaldasalviette` per 60 minuti. Lo spegnimento manuale annulla il timer. Alla scadenza Home Assistant spegne la presa. Il conto vale anche per le accensioni da Apple Casa e dal pulsante della presa quando Home Assistant riceve lo stato Zigbee.
- Il timer usa `restore: true` per conservare la scadenza ai riavvii di Core. All’avvio e ogni minuto l’automazione spegne la presa se è accesa e il timer è fermo. Se Home Assistant o la presa sono irraggiungibili alla scadenza, il comando può essere eseguito quando tornano disponibili. [Guida Timer](https://www.home-assistant.io/integrations/timer)
- Il 25 novembre 2026 `ha core check` è riuscito. Dopo il riavvio il timer risultava `idle`, la presa era spenta e l’automazione risultava attiva. Una prova isolata con presa simulata ha confermato l’avvio a 60 minuti, l’annullamento allo spegnimento, il nuovo conto alla riaccensione e il comando di spegnimento alla scadenza e all’avvio con timer già scaduto. [Automazione](http://192.168.1.37/config/automation/edit/scaldasalviette_spegnimento_automatico)
- Per disattivare lo spegnimento automatico, disabilita l’automazione in Home Assistant. Per rimuovere la configurazione, elimina la voce `scaldasalviette` dal blocco `timer:` in `/config/configuration.yaml` e la voce `scaldasalviette_spegnimento_automatico` in `/config/automations.yaml`, poi esegui `ha core check` e riavvia Core. Le copie dei due file precedenti alla modifica hanno suffisso `.before-scaldasalviette-20261125`.

## Arresto e ripristino

Da Proxmox, `qm shutdown 102` arresta HAOS. Per sospendere anche l’avvio automatico, usa `qm set 102 --onboot 0`. A VM spenta, `qm set 102 --delete usb0` scollega il dongle dalla VM. Per ricollegarlo, usa `qm set 102 --usb0 host=10c4:ea60` e avvia la VM. Per il ripristino da un archivio Proxmox, segui la [scheda backup](backup.md).
