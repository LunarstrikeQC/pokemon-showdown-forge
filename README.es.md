# Showdown Registry Toolkit — Español

Herramienta de escritorio gratuita y de código abierto para jugadores competitivos de Pokémon Showdown. Solo datos públicos.

Lista de usuarios **vacía** de fábrica: crea la tuya con `src/collect_usernames.mjs` (salas públicas, invitado, solo lectura) en `data/usernames.txt`. También puedes escribir o pegar un usuario, varios separados por comas o uno por línea en la pestaña Jugadores / Banco y añadirlos a `data/usernames.txt` sin duplicados. Botón **Verificar TODOS los usuarios → ZIP**: comprueba cada usuario uno por uno en replay.pokemonshowdown.com y descarga todas sus repeticiones públicas en un solo ZIP, destino a elegir; **cancelar cancela la descarga**, no se crea ningún ZIP, barra de progreso, concurrencia limitada, deduplicación, parada inmediata ante 403/429, sin borrado automático, todo se conserva hasta que lo elimines tú mismo; botón manual **⚠ Purgar TODAS las repeticiones locales…** con advertencia clara de borrado irreversible y confirmación explícita (usuarios y ZIP se conservan). Además: perfiles, análisis de repeticiones locales, clasificaciones, uso Smogon, análisis de paste, calculadora de daño, niveles de velocidad. Interfaz en 8 idiomas, inglés por defecto.

Interfaz con tema inspirado en Showdown (degradado azul marino, botones azul/verde/rojo diferenciados, pestañas tipo salas), 100 % propio, sin recursos protegidos: herramienta no oficial.

## Installation / Install

```bash
npm install --ignore-scripts
cp data/usernames.txt.example data/usernames.txt
python3 src/showdown_registry_app.py
```

Requirements: Python 3.10+ (Tkinter), Node.js 18+. Full documentation in English: [README.md](README.md). MIT license; third-party tools not included, see THIRD_PARTY.md. Unofficial fan-made tool.
Elección de recopilación: **todas las salas públicas de una vez** por defecto, o actualiza la lista de salas en Jugadores / Banco y recopila **una sala precisa** (`node src/collect_usernames.mjs --list-rooms`, luego `--room lobby`); una sala precisa sigue siendo precisa, los jugadores de batallas públicas solo se muestrean en modo todas las salas.

## Servidores y nuevas herramientas

Selector de servidor: principal por defecto, servidores laterales registrados activos desde la lista oficial, o tu dirección personalizada/no registrada (`https://host:puerto`), solo local. La recopilación, las salas y la verificación de repeticiones siguen tu elección. Nuevas herramientas: Replay Finder (filtros por jugador, rival, formato, Pokémon, movimiento, ganador y rating), Scout (equipos revelados y winrate desde repeticiones públicas), Team Vault (copia local de equipos) y Ladder Journal (fotos locales de clasificaciones). Solo datos públicos.

La lista de servidores se actualiza automáticamente: comprobación al iniciar y cada 15 minutos contra la lista pública oficial, caché local (`data/server-list-cache.json`, nunca publicado), servidores nuevos/desaparecidos reflejados conservando tu elección.

```bash
node src/collect_usernames.mjs --list-servers
node src/collect_usernames.mjs --server dawn all
node src/collect_usernames.mjs --server https://your-server.example:8000 all
```

## Descargar TODAS las repeticiones en HTML

El botón de descarga automática verifica cada usuario de tu lista y descarga cada repetición pública como **un archivo HTML por combate** (`replays-html/*.html` en un solo ZIP, con `manifest.json` e `index.csv`). Los duplicados se eliminan por ID de repetición y por contenido idéntico (SHA-256). CLI: añade `--file-format html` a `--verify-all`.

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

## Instaladores de un clic, panel personal y torneo en vivo

Instaladores de un clic para Windows/Linux/macOS en las Releases (doble clic, sin admin, lista vacía; requiere Python 3 + Node.js). La pestaña **Mi panel** crea tu panel personal desde repeticiones públicas: récord, rating por formato, rivales frecuentes, mejores Pokémon y errores recurrentes. La pestaña **Torneo en vivo** sigue varios combates públicos a la vez, avisa cuando un jugador seguido entra en combate y resume cada combate automáticamente.
