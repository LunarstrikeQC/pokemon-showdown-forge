# Roadmap / Feuille de route

> **FR d'abord.** Pokemon Showdown Forge vise à devenir l'outil de
> référence des joueurs Showdown, francophones d'abord, sans jamais
> trahir ses règles : données publiques seulement, vie privée locale
> d'abord, limites honnêtes, interface simple et sobre.
>
> **EN.** Pokemon Showdown Forge aims to become the reference toolkit
> for Showdown players, French-speaking first, without breaking its
> rules: public data only, local-first privacy, honest limits, a
> simple and sober interface.

Development is occasional and feedback-driven; this roadmap is a
direction, not a promise of dates. / Le développement est occasionnel
et guidé par les retours ; cette feuille de route est une direction,
pas une promesse de dates.

## Fait / Done

- [x] Banque de pseudos livrée vide, collecteur de salons publics,
      vérification de tous les pseudos → ZIP de replays publics
      (`.log` ou HTML, dédoublonnés, reprenables).
- [x] **Serveur temporaire en un clic** (« Ouvrir mon serveur ») :
      aucun port routeur, aucune IP maison exposée, code d'invitation,
      arrêt automatique — voir `TEMP_SERVER.md`.
- [x] Calculateur de dégâts complet (`@smogon/calc`, Guts et tous les
      facteurs) et analyse d'équipe expliquée (forces, failles,
      suggestions priorisées).
- [x] Analyseur d'équipe Pokémon Champions BSS Reg M-D (SP, formes
      Méga, objets du format, pick-3) avec détection automatique du
      format et sélecteur manuel Champions / non-Champions.
- [x] Générateur de teams tous formats du main (293/294 prouvés par le validateur officiel, extraction replay + complétion guidée, base d'équipes locale) (aléatoire ou critères : format, archétype,
      inclusions/exclusions, Méga) dans l'application et la PWA,
      team légale notée par l'analyseur, paste copiable.
- [x] Compatibilité : export/pokepaste, équipes packed, sauvegarde
      JSON du teambuilder, replays HTML/JSON/log — voir
      `COMPATIBILITY.md`.
- [x] Interface 8 langues (français soigné), PWA mobile, extension
      Chrome/Firefox, installateurs Windows/macOS/Linux, CI
      Windows/macOS/Linux, audit vie privée avant chaque sync.

## Prochaines étapes / Next

- [ ] Retours utilisateurs : gabarits d'issues (bug, idée, retour
      d'usage), réponses et correctifs en releases fréquentes.
- [ ] Démo courte (30 s) et captures à jour à chaque release majeure.
- [ ] Compatibilité élargie selon les retours : autres formats
      d'équipes/replays demandés par les joueurs, toujours avec tests.
- [ ] Documentation française complétée au fil des fonctions
      (guides pas à pas serveur temporaire, équipes, replays).
- [ ] Accessibilité et sobriété de l'interface : rien de superflu,
      tout trouvable en quelques secondes.
- [x] **Connexion rapide à un serveur enregistré** (idée du
      26 déc. 2026 ; livrée le 27 déc. 2026 dans l'onglet Tableau de
      bord, champ mot de passe maison retiré le même jour) : un coin discret de
      l'interface avec nom d'utilisateur, déroulant des serveurs
      enregistrés et bouton **Connect** qui ouvre la page du serveur
      choisi. **Sécurité d'abord, route conforme retenue** : aucun
      champ mot de passe maison dans Forge — un tel champ entraînerait
      les joueurs à taper leur mot de passe Showdown dans un outil
      tiers, exactement le réflexe que l'hameçonnage exploite, et
      Forge ne doit jamais stocker ni faire transiter un mot de
      passe. Le nom d'utilisateur est prérempli seulement ; le mot de
      passe se saisit uniquement sur la page officielle du
      serveur/client, ou via le flux d'assertion du serveur de
      connexion Showdown. / **Quick connect to a registered server**
      (idea from 26 Dec 2026, not in v1.1.0): a discreet corner with
      username, a dropdown of registered servers and a **Connect**
      button opening the chosen server's page. No home-grown password
      field in Forge — that would train players to type their
      Showdown password into a third-party tool, the exact reflex
      phishing exploits; Forge never stores or relays a password.
      Username is prefilled only; the password is entered solely on
      the official server/client page or through Showdown's login
      assertion flow.

## Hors périmètre / Out of scope

- Données privées d'autrui, contournement de limites, automatisation
  de compte sur le serveur principal, listes de pseudos fournies.
- Other people's private data, bypassing limits, account automation
  on the main server, bundled username lists.

Une idée ? Ouvrez une issue « Retour utilisateur » ou « Feature
request ». / An idea? Open a "User feedback" or "Feature request"
issue.
