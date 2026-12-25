# Showdown Registry Toolkit — Italiano

Strumento desktop gratuito e open-source per giocatori competitivi di Pokémon Showdown. Solo dati pubblici.

Lista utenti **vuota** di fabbrica: crea la tua con `src/collect_usernames.mjs` (stanze pubbliche, ospite, sola lettura) in `data/usernames.txt`. Puoi anche inserire o incollare un utente, più utenti separati da virgole o uno per riga nella scheda Giocatori / Banca e aggiungerli a `data/usernames.txt` senza duplicati. Pulsante **Verifica TUTTI gli utenti → ZIP**: controlla ogni utente uno per uno su replay.pokemonshowdown.com e scarica tutti i suoi replay pubblici in un unico ZIP, destinazione a scelta; **annullare annulla il download**, nessuno ZIP viene creato, barra di avanzamento, concorrenza limitata, deduplicazione, arresto immediato su 403/429, nessuna cancellazione automatica, tutto viene conservato finché non lo elimini tu stesso; pulsante manuale **⚠ Elimina TUTTI i replay locali…** con avviso chiaro di eliminazione irreversibile e conferma esplicita (utenti e ZIP conservati). Inoltre: profili, analisi replay locali, classifiche, uso Smogon, analisi paste, calcolatore danni, livelli di velocità. Interfaccia in 8 lingue, inglese predefinito.

Interfaccia con tema ispirato a Showdown (sfumatura blu navy, pulsanti blu/verde/rosso differenziati, schede tipo stanze), 100% originale, nessun asset protetto: strumento non ufficiale.

## Installation / Install

```bash
npm install --ignore-scripts
cp data/usernames.txt.example data/usernames.txt
python3 src/showdown_registry_app.py
```

Requirements: Python 3.10+ (Tkinter), Node.js 18+. Full documentation in English: [README.md](README.md). MIT license; third-party tools not included, see THIRD_PARTY.md. Unofficial fan-made tool.
Scelta di raccolta: **tutte le stanze pubbliche in una volta** per impostazione predefinita, oppure aggiorna l’elenco stanze in Giocatori / Banca e raccogli **una stanza precisa** (`node src/collect_usernames.mjs --list-rooms`, poi `--room lobby`); una stanza precisa resta precisa, i giocatori delle battaglie pubbliche sono campionati solo in modalità tutte le stanze.

## Server e nuovi strumenti

Selettore server: principale predefinito, server laterali registrati attivi dall'elenco ufficiale, o il tuo indirizzo personalizzato/non registrato (`https://host:porta`), solo locale. Raccolta, stanze e verifica replay seguono la tua scelta. Nuovi strumenti: Replay Finder (filtri per giocatore, avversario, formato, Pokémon, mossa, vincitore e rating), Scout (squadre rivelate e winrate dai replay pubblici), Team Vault (backup locale delle squadre) e Ladder Journal (snapshot locali delle ladder). Solo dati pubblici.

L'elenco dei server si aggiorna automaticamente: controllo all'avvio e ogni 15 minuti rispetto all'elenco pubblico ufficiale, cache locale (`data/server-list-cache.json`, mai pubblicata), server nuovi/scomparsi riflessi conservando la tua scelta.

```bash
node src/collect_usernames.mjs --list-servers
node src/collect_usernames.mjs --server dawn all
node src/collect_usernames.mjs --server https://your-server.example:8000 all
```

## Scarica TUTTI i replay in HTML

Il pulsante di download automatico verifica ogni utente della tua lista e scarica ogni replay pubblico come **un file HTML per battaglia** (`replays-html/*.html` in un unico ZIP, con `manifest.json` e `index.csv`). I duplicati sono eliminati per ID replay e contenuto identico (SHA-256). CLI: aggiungi `--file-format html` a `--verify-all`.

## Battle analyzer

`python3 src/showdown_registry_core.py analyse-combat <replay-id>` — player level estimate, better-built team, strengths, weaknesses, improvements (revealed information only).

## Real-time battle analysis

Live public battle spectator (`battle-...`, read-only) with plain-language turn-by-turn explanation. CLI: `python3 src/showdown_registry_core.py temps-reel <replay-id>`.

## Battle formats: all of them, auto-updated, filterable

The **battle-format selector** lists **every official format** directly from
Showdown (`https://play.pokemonshowdown.com/data/formats.js`). The list is
**checked at every startup and re-checked every 15 minutes**, cached locally
in `data/format-list-cache.json` (never published), with added/removed
formats reflected while your choice is preserved. **Refresh format list**
forces an immediate check. Default is **all formats**; pick one (e.g.
`gen9ou — [Gen 9] OU`) and replay downloads (log or HTML ZIP) plus the
Replay Finder only fetch that format, using Showdown's native
`search.json?format=` filter. CLI: `--format gen9ou`, and
`python3 src/showdown_registry_core.py formats` prints the current list.

## Installer in un clic, dashboard personale e torneo live

Installer in un clic per Windows/Linux/macOS nelle Releases (doppio clic, senza admin, lista vuota; servono Python 3 + Node.js). La scheda **La mia dashboard** crea la dashboard personale dai replay pubblici: record, rating per formato, avversari frequenti, Pokémon migliori ed errori ricorrenti. La scheda **Torneo live** segue più battaglie pubbliche insieme, avvisa quando un giocatore seguito entra in battaglia e riassume ogni battaglia automaticamente.
