# Giorno — diario alimentare

Rilascio verificato il **17 novembre 2026** sulla VM Docker 101, 192.168.1.201. La guida di rilascio della repo dieta documenta HTTPS valido su entrambi i nomi e la lettura delle etichette verificata nel sito pubblicato.

- Indirizzo principale, verificato anche sul Mac: **https://giorno.home.arpa**.
- Alias disponibile: **https://giorno.myexpenseshub.home.arpa**; stesso database.
- Codice locale: `/Users/magnonid/PersonalProjects/dieta`; guida operativa: `deploy/README.md`.
- Stack remoto: `/home/debian/homelab/giorno`; ultima release verificata: `2026-11-17T04-53-37-786Z`.
- Container `giorno`, versione applicativa 1.3.0, rete proxy `my-expenses-hub_default`.
- Volume **giorno-data**, database **/data/giorno.sqlite**. Non eliminare il volume.
- Health check **http://127.0.0.1:8093/health**, porta esposta solo sul loopback della VM.
- Caddy con CA interna e accesso limitato a LAN/VPN, nello stesso proxy dell’app spese.
- Salvataggi con revisione e conflitti tra dispositivi; ultime 100 versioni nel database.
- Backup SQLite verificati all’avvio e ogni 24 ore; ultime 30 copie in `/data/backups`. La persistenza Docker rientra nel disco della VM e nei backup VM esistenti.

Per aggiornare dal progetto dieta: `npm run deploy:homelab`. Per importare un backup iniziale, aggiungere `-- --backup /percorso/file.json`; l’importazione automatica è ammessa solo con database vuoto.

Il Mac usa DNS aziendali. Il 16 novembre 2026 l’utente ha richiesto esplicitamente il nome diretto: è stata installata `/etc/resolver/giorno.home.arpa`, root:wheel 0644, con nameserver 192.168.1.201 e timeout 2. I resolver globali, le regole di My Expenses Hub e la VPN restano invariati. Verificati risoluzione di sistema, HTTPS e diario in Chrome. Pi-hole contiene entrambi i nomi di Giorno verso .201. Helper locale: `dieta/deploy/install-macos-resolver.sh`.

Il primo tentativo ha identificato un vecchio inode del bind mount del Caddyfile. Il proxy è stato ricreato con la stessa immagine, verificando l’app spese prima e dopo. Sono conservati i backup del Caddyfile e delle voci DNS nelle directory di rilascio; non ripristinare automaticamente database sopra scritture nuove.

Migrazione verificata alla revisione 1: 27 pasti, 108 alimenti, 3 consumi registrati. Il diario originale si trovava nel profilo Chrome personale; la copia nel profilo di lavoro era vuota. Pasti, quantità, ingredienti, alimenti e impostazioni presenti sul server coincidono con il backup originale, salvo il timestamp di importazione. Backup locale privato e rapporto di verifica sono conservati in `artifacts/migrations/` nel progetto dieta.
