# Pokemon Showdown Forge — Italiano

> **Strumento non ufficiale** (già Showdown Registry Toolkit). Non affiliato a Pokémon, Nintendo, Game Freak, Smogon o Pokémon Showdown. Pokémon e Pokémon Showdown sono marchi dei rispettivi proprietari; nessun logo o asset protetto incluso.

Strumento desktop gratuito e open-source per giocatori competitivi di Pokémon Showdown: giocatori, meta e replay in una sola finestra, con **dati pubblici** per impostazione predefinita.

**Lingue:** English (default) · [Français](README.fr.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [日本語](README.ja.md) · [中文](README.zh.md)

Interfaccia in 8 lingue (inglese predefinito), selettore in alto, tema ispirato a Showdown 100 % fatto in casa, nessun asset protetto: strumento indipendente non ufficiale.

## Cosa fa

- **Banca utenti vuota di fabbrica**: nessun utente nel repository, `data/usernames.txt.example` è vuoto e costruisci la tua lista. Resta sul tuo computer, ignorata da Git, mai caricata.
- **Raccoglitore di utenti**: ospite in sola lettura, nessun messaggio in chat, elenca le stanze pubbliche (principale + secondarie), campiona le battaglie pubbliche, deduplica e aggiorna `data/usernames.txt`. Scelta: **tutte le stanze pubbliche in una volta** (predefinito) o **una stanza precisa** dopo aver aggiornato l'elenco; una stanza precisa resta precisa.
- **Inserimento manuale**: un utente, più utenti separati da virgole o uno per riga, aggiunti senza duplicati secondo l'ID normalizzato Showdown.
- **Verifica TUTTI gli utenti → uno ZIP**: ogni utente controllato uno per uno su replay.pokemonshowdown.com, tutti i replay pubblici in un unico ZIP (`replays/*.log`, `manifest.json`, `index.csv`), destinazione a scelta; **annullare annulla il download**, nessuno ZIP creato. Barra di avanzamento, deduplica per ID.
- **Scarica TUTTI i replay in HTML**: un HTML per battaglia (`replays-html/*.html` + manifest + index), duplicati eliminati per ID e contenuto identico (SHA-256).
- **Profili, Scout, Replay Finder**: formati giocati, avversari frequenti, rating medio, specie/lead/mosse/oggetti rivelati; filtro per giocatore, avversario, formato, Pokémon, mossa, vincitore e rating.
- **Analisi locale, classifiche, uso Smogon**: specie, mosse, lead, vincitori; top delle classifiche pubbliche (Elo, GXE, vittorie/sconfitte); uso mensile con cache locale; diario locale delle classifiche.
- **Squadra / Paste e Cassaforte squadre**: analisi di export/paste e backup locale delle squadre.
- **Calcolatore danni e livelli di velocità**: motore ufficiale `@smogon/calc` come dipendenza npm, non incluso nel repo.
- **Analizzatore di battaglia**: ID/URL replay, log, HTML o paste; livello stimato, squadra meglio costruita (punteggio trasparente), forze, debolezze e miglioramenti concreti, solo da informazioni rivelate.
- **Analisi in tempo reale**: segue una battaglia pubblica live (spettatore in sola lettura, nessun account), riepilogo chiaro a ogni turno, chi è avanti, probabilità stimata, K.O., PS, hazards, boost e momenti chiave; ogni replay rigiocabile turno per turno.
- **La mia dashboard**: record, winrate, rating per formato, avversari frequenti, Pokémon migliori, errori ricorrenti e coaching. Connessione opzionale al tuo account Showdown nell'app: password mai salvata, sessione solo in memoria, raccoglie Elo per formato, squadre dell'account e replay pubblici **e privati**.
- **Torneo live**: più battaglie pubbliche insieme, avviso quando un giocatore seguito entra in battaglia, riepilogo automatico alla fine di ogni battaglia.
- **Strumenti indipendenti**: scarica strumenti liberi (damage-calc, poke-env, strumenti pkmn, pokepaste…) dai loro repository, mai avviati automaticamente, o apri la pagina ufficiale; licenze mostrate.

## Regole integrate (fair play)

- Dati pubblici per impostazione predefinita; replay privati solo dal tuo account collegato da te. Nessuna scorciatoia.
- Limitato ed educato: concorrenza limitata, tetto di richieste, deduplica, riuso dei log locali e **stop immediato su HTTP 403/429**.
- Nessuna eliminazione automatica: replay e ZIP restano finché non li elimini tu. Pulsante manuale **⚠ Elimina TUTTI i replay locali…** con avviso irreversibile molto chiaro e conferma esplicita (utenti e ZIP conservati).

## Server e formati, aggiornati automaticamente

Selettore server: **principale** predefinito, server laterali registrati o il tuo indirizzo personalizzato/non registrato (`https://host:porta`, solo locale, mai pubblicato). L'elenco ufficiale dei server attivi è **controllato all'avvio e ogni 15 minuti**, cache locale mai pubblicata, scelta preservata, pulsante di aggiornamento immediato. Stesso principio per **tutti i formati ufficiali di battaglia**: elenco controllato all'avvio e ogni 15 minuti, filtro per download e Replay Finder (predefinito: tutti i formati).

## Installazione

**Installer nativi:** Windows `Pokemon-Showdown-Forge-Setup.exe`, macOS `Pokemon-Showdown-Forge-macOS-arm64.zip`/`-x64.zip` (trascina la .app in Applicazioni), Linux `pokemon-showdown-forge_1.0.0_amd64.deb`, telefono PWA (Chrome > Installa app / Safari > Aggiungi a Home). Tutto integrato, nient'altro da scaricare.

**Edizione portable (consigliata): niente da installare.** Scarica lo ZIP portable per il tuo sistema dalle Release GitHub, decomprimilo e fai doppio clic sul launcher. Python con Tkinter, Node.js e la dipendenza del calcolatore sono **integrati**. La tua lista parte vuota.

Dal codice sorgente (Python 3.10+ con Tkinter, Node.js 18+):

```bash
git clone https://github.com/LunarstrikeQC/showdown-registry-toolkit.git
cd showdown-registry-toolkit
npm install --ignore-scripts
cp data/usernames.txt.example data/usernames.txt
python3 src/showdown_registry_app.py
```

Oppure installer con un clic Windows/Linux/macOS dalle Release GitHub (o `python3 installers/build_installers.py`): doppio clic, installazione utente senza admin, launcher Desktop/menu, lista vuota all'inizio.

## Riga di comando

```bash
node src/collect_usernames.mjs all
node src/collect_usernames.mjs --list-rooms
node src/collect_usernames.mjs --room lobby
node src/collect_usernames.mjs --list-servers
node src/collect_usernames.mjs --server dawn all
node src/collect_usernames.mjs --server https://your-server.example:8000 all
python3 src/ps_replay_downloader.py --verify-all --users-file data/usernames.txt --out data/replays --zip-out ~/replays.zip
python3 src/ps_replay_downloader.py --verify-all --file-format html --format gen9ou --users-file data/usernames.txt --zip-out ~/replays-html.zip
python3 src/showdown_registry_core.py profil "Some Username"
python3 src/showdown_registry_core.py ladder gen9ou
python3 src/showdown_registry_core.py usage 2026-11:gen9ou
python3 src/showdown_registry_core.py analyse-combat <replay-id>
python3 src/showdown_registry_core.py temps-reel <replay-id>
python3 src/showdown_registry_core.py dashboard <username>
python3 src/showdown_registry_core.py formats
node src/tournament_live.mjs --followed "Player1,Player2" --max-battles 6
```

`REGISTRE_BASE` sceglie dove vivono i dati locali (predefinito `./data`).

## Struttura del repository

```
src/showdown_registry_app.py    desktop interface (Tkinter)
src/showdown_registry_core.py   profiles, ladders, usage, analysis, dashboard
src/ps_replay_downloader.py     replay search/download, verify-all → ZIP
src/collect_usernames.mjs       public-room username collector
src/calc-bridge.mjs             bridge to @smogon/calc
src/translations.py             interface strings, 8 languages (EN default)
installers/                     one-click installers (Windows/Linux/macOS)
data/usernames.txt.example      empty list — build your own
THIRD_PARTY.md                  third-party projects and licenses
```

## Licenze e affiliazione

MIT per il codice di questo repository. Gli strumenti di terze parti non sono inclusi; vedi `THIRD_PARTY.md` (MIT per la maggior parte, AGPL per client Showdown e Showdex, fuori dal repo). `@smogon/calc` è una dipendenza npm.

Pokémon e Pokémon Showdown sono marchi dei rispettivi proprietari. Strumento indipendente non ufficiale, non affiliato a Nintendo, Game Freak, Smogon o Pokémon Showdown.

## Android e iOS (PWA)

`mobile/` è un’app telefonica installabile: Android Chrome → Installa; iOS Safari → Condividi → Aggiungi a Home. Server/formati aggiornati all’avvio e ogni 15 minuti, lista vuota sul telefono, replay pubblici, analizzatore, dashboard pubblica e torneo live, in 8 lingue. Vedi `mobile/README.md`.

## Meta / Bo3 / MultiCalc

Reimplementazioni proprie delle funzioni prioritarie dei principali strumenti Showdown (nessun codice copiato): meta explorer (tendenze, archetipi, lead, check), diario Bo3 (set, coppie lead, winrate, note, planner), MultiCalc (danni di massa), pagine visive squadra HTML, generatore ponderato per uso, import squadre da tornei pubblici, probabilità/hax. Nuova scheda, 8 lingue. CLI: `meta`, `bo3`, `multicalc`, `generate`, `probabilites`.
