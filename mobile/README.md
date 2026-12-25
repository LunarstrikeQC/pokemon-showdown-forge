# Pokémon Showdown Registry — Android & iOS (PWA)

Unofficial third-party tool. Not affiliated with Nintendo, Game Freak, Smogon
or Pokémon Showdown. No protected logos or assets are bundled.

The `mobile/` folder is an installable Progressive Web App for phones. It
uses public data only, ships with an empty username list, and keeps that list
in the phone browser's local storage.

## Run / host it

Serve this folder over HTTPS (or `localhost` for testing), then open
`index.html` on the phone:

```bash
cd mobile
python3 -m http.server 8765
# test locally: http://localhost:8765/
```

For real phones, publish the same static folder on any HTTPS static host, or
serve it from your own server. A PWA cannot be installed from a plain
`file://` page.

## Android

1. Open the HTTPS page in Chrome.
2. Tap **Install app** when offered, or Chrome menu → **Install app** /
   **Add to Home screen**.
3. Launch it from the home-screen icon: standalone, full-screen, portrait.

## iOS

1. Open the HTTPS page in Safari.
2. Tap **Share** → **Add to Home Screen**.
3. Launch it from the home-screen icon.

### Honest iOS limits

- No App Store installation without a paid Apple Developer account and a
  native wrapper; this is a Safari home-screen web app.
- Safari limits push notifications and long background work. Username
  collection and tournament watching must stay in the foreground.
- Downloads/exports go through the iOS share sheet and the Files app.
  Cancelling that step cancels the export; nothing is saved behind your back.
- Account login and private replays are intentionally desktop-only, so no
  Showdown password is ever entered or stored on the phone version.

## Mobile features

- Official server list (main + active registered side servers) and official
  battle-format list checked at startup, re-checked every 15 minutes, cached
  locally, and adjusted automatically when servers/formats appear or vanish.
- Username bank starting empty: add one name, several comma-separated names,
  or one per line; deduplicated by Showdown ID; export TXT.
- Replay Finder for public replays, filtered by the selected format.
- Bounded public-replay download for your list: one HTML bundle with one
  section per battle, duplicates removed by replay ID.
- Battle analyzer from a replay ID/URL, pasted log, or team export.
- Public dashboard: sampled public replays, average replay rating, formats,
  frequent opponents.
- Tournament live: read-only guest view of public battles on the selected
  main/side server, with followed-player filtering.
- Interface in 8 languages: EN (default), FR, ES, DE, IT, PT, JA, ZH.
- Showdown-inspired home-made theme; no protected assets.

## Français

Application web installable Android et iOS. Android : Chrome → Installer
l'application. iOS : Safari → Partager → Sur l'écran d'accueil. Limites iOS :
pas d'App Store sans compte développeur Apple payant, arrière-plan et
notifications limités par Safari, exports via le partage et Fichiers,
annulation réelle si vous annulez l'enregistrement. Connexion au compte et
replays privés restent dans la version bureau.

### Browser CORS note

Showdown's replay/server endpoints do not send CORS headers, so a static
phone web app cannot always read them directly. The PWA first tries the
official endpoint, then a public read-only CORS relay for **public data
only** (never credentials), and otherwise keeps the official links and the
paste-in analyzer available. The desktop app remains the full-power version
for bulk collection/downloads.
