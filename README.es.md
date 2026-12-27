# Pokemon Showdown Forge — Español

> **Herramienta no oficial** (antes Showdown Registry Toolkit). Sin afiliación con Pokémon, Nintendo, Game Freak, Smogon ni Pokémon Showdown. Pokémon y Pokémon Showdown son marcas de sus respectivos propietarios; no se incluye ningún logotipo ni recurso protegido.

Herramienta de escritorio gratuita y de código abierto para jugadores competitivos de Pokémon Showdown: jugadores, meta y repeticiones en una sola ventana, con **datos públicos** por defecto.

**Idiomas:** English (default) · [Français](README.fr.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [Italiano](README.it.md) · [Português](README.pt.md) · [日本語](README.ja.md) · [中文](README.zh.md)

Interfaz en 8 idiomas (inglés por defecto), selector arriba, tema inspirado en Showdown 100 % propio, sin recursos protegidos: herramienta independiente no oficial.

## Qué hace

- **Banco de usuarios vacío de fábrica**: ningún usuario en el repositorio; `data/usernames.txt.example` está vacío y tú creas el tuyo. Queda en tu máquina, ignorado por Git, nunca se sube.
- **Recopilador de usuarios**: invitado de solo lectura, sin mensajes de chat, enumera las salas públicas (principal + secundarias), muestrea combates públicos, elimina duplicados y actualiza `data/usernames.txt`. Elige **todas las salas públicas de una vez** (defecto) o **una sala precisa** tras actualizar la lista; una sala precisa se mantiene precisa.
- **Entrada manual**: un usuario, varios separados por comas o uno por línea, añadidos sin duplicados según el ID normalizado de Showdown.
- **Verificar TODOS los usuarios → un ZIP**: cada usuario se comprueba uno por uno en replay.pokemonshowdown.com y todas sus repeticiones públicas van a un solo ZIP (`replays/*.log`, `manifest.json`, `index.csv`), destino a elegir; **cancelar cancela la descarga**, no se crea ningún ZIP. Barra de progreso y deduplicación por ID.
- **Descargar TODAS las repeticiones en HTML**: un HTML por combate (`replays-html/*.html` + manifest + index), duplicados eliminados por ID y por contenido idéntico (SHA-256).
- **Perfiles, Scout y buscador de repeticiones**: formatos, rivales frecuentes, rating medio, especies/leads/movimientos/objetos revelados; filtro por jugador, rival, formato, Pokémon, movimiento, ganador y rating.
- **Análisis local, clasificaciones y uso Smogon**: especies, movimientos, leads, ganadores; top de clasificaciones públicas (Elo, GXE, victorias/derrotas); uso mensual con caché local; diario local de clasificación.
- **Equipo / Paste y bóveda de equipos**: análisis de export/paste y copia local de tus equipos.
- **Calculadora de daño y niveles de velocidad**: motor oficial `@smogon/calc` como dependencia npm, no incluido en el repo.
- **Analizador de combate**: ID/URL de repetición, log, HTML o paste; nivel estimado, equipo mejor construido (puntuación transparente), fortalezas, debilidades y mejoras concretas, solo con información revelada.
- **Análisis en tiempo real**: sigue un combate público en vivo (espectador de solo lectura, sin cuenta), resumen claro cada turno, quién lidera, probabilidad estimada, K.O., PS, hazards, boosts y momentos clave; cualquier repetición puede reproducirse turno a turno.
- **Mi panel**: récord, winrate, rating por formato, rivales frecuentes, mejores Pokémon, errores recurrentes y consejos. Conexión opcional a tu cuenta de Showdown en la aplicación: contraseña nunca guardada, sesión solo en memoria, recopila Elo por formato, equipos de la cuenta y tus repeticiones públicas **y privadas**.
- **Torneo en vivo**: varios combates públicos a la vez, alerta cuando un jugador seguido entra en combate y resumen automático al final de cada combate.
- **Herramientas independientes**: descarga herramientas libres (damage-calc, poke-env, herramientas pkmn, pokepaste…) desde sus propios repositorios, nunca se ejecutan solas, o abre su página oficial; licencias visibles.

## Reglas integradas (juego limpio)

- Datos públicos por defecto; repeticiones privadas solo las de tu propia cuenta conectada por ti. Sin atajos.
- Limitado y educado: concurrencia limitada, tope de peticiones, deduplicación, reutilización de logs locales y **parada inmediata ante HTTP 403/429**.
- Sin borrado automático: tus repeticiones y ZIP se quedan hasta que tú los borres. Botón manual **⚠ Purgar TODAS las repeticiones locales…** con advertencia irreversible muy clara y confirmación explícita (usuarios y ZIP se conservan).

## Servidores y formatos, actualizados automáticamente

Selector de servidor: **principal** por defecto, servidores laterales registrados o tu dirección personalizada/no registrada (`https://host:puerto`, solo local, nunca publicada). La lista oficial de servidores activos se **comprueba al abrir y cada 15 minutos**, caché local nunca publicada, elección preservada y botón de actualización inmediata. Igual con **todos los formatos oficiales de combate**: lista comprobada al abrir y cada 15 minutos, filtro para descargas y buscador (defecto: todos los formatos).

## Instalación

**Instaladores nativos:** Windows `Pokemon-Showdown-Forge-Setup.exe`, macOS `Pokemon-Showdown-Forge-macOS-arm64.zip`/`-x64.zip` (arrastra la .app a Aplicaciones), Linux `pokemon-showdown-forge_1.0.0_amd64.deb`, teléfono PWA (Chrome > Instalar app / Safari > Añadir a pantalla de inicio). Todo integrado, nada más que descargar.

**Edición portable (recomendada): nada que instalar.** Descarga el ZIP portable de tu sistema desde GitHub Releases, descomprímelo y haz doble clic en el lanzador. Python con Tkinter, Node.js y la dependencia de la calculadora van **integrados**. Tu lista empieza vacía.

Desde el código fuente (Python 3.10+ con Tkinter, Node.js 18+):

```bash
git clone https://github.com/LunarstrikeQC/showdown-registry-toolkit.git
cd showdown-registry-toolkit
npm install --ignore-scripts
cp data/usernames.txt.example data/usernames.txt
python3 src/showdown_registry_app.py
```

O instalador de un clic Windows/Linux/macOS desde GitHub Releases (o `python3 installers/build_installers.py`): doble clic, instalación de usuario sin admin, lanzador en Escritorio/menú y lista vacía al empezar.

## Uso por línea de comandos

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

`REGISTRE_BASE` elige dónde viven tus datos locales (defecto `./data`).

## Estructura del repositorio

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

## Licencias y afiliación

MIT para el código de este repositorio. Las herramientas de terceros no están incluidas; ver `THIRD_PARTY.md` (MIT en su mayoría, AGPL para el cliente Showdown y Showdex, fuera del repo). `@smogon/calc` es una dependencia npm.

Pokémon y Pokémon Showdown son marcas de sus respectivos propietarios. Herramienta independiente no oficial, sin afiliación con Nintendo, Game Freak, Smogon ni Pokémon Showdown.

## Android e iOS (PWA)

`mobile/` es una app telefónica instalable: Android Chrome → Instalar; iOS Safari → Compartir → Añadir a inicio. Servidores/formatos se actualizan al abrir y cada 15 minutos, lista vacía en el teléfono, replays públicos, analizador, panel público y torneo en directo, en 8 idiomas. Ver `mobile/README.md`.

## Meta / Bo3 / MultiCalc

Reimplementaciones propias de las funciones prioritarias de las principales herramientas Showdown (sin código copiado): explorador meta (tendencias, arquetipos, leads, checks), diario Bo3 (sets, parejas de leads, winrate, notas, planificador), MultiCalc (daño en masa), páginas visuales de equipo HTML, generador ponderado por uso, importación de equipos de torneos públicos y probabilidades/hax. Nueva pestaña, 8 idiomas. CLI: `meta`, `bo3`, `multicalc`, `generate`, `probabilites`.
