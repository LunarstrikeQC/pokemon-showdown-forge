# Pokemon Showdown Forge — intégration à un serveur permanent

## Principe

Forge peut vivre **dans** un serveur Showdown permanent, au lieu d'un serveur
temporaire de démonstration : une page statique `forge.html` servie par le
client du serveur, liée depuis la page principale du client. Aucun backend
supplémentaire, aucun compte, aucune donnée envoyée : analyse de replays,
méta locale, calculateur, journal Bo3 et registre personnel se font dans le
navigateur de chaque visiteur (fichiers locaux et `localStorage`).

## Règles de confidentialité (non négociables)

- La banque de pseudos/replays d'un opérateur, ses données personnelles et sa
  version privée ne sont **jamais** exposées par la page intégrée, ni poussées
  vers le dépôt public.
- La page intégrée ne contient que du code et des textes génériques : aucun
  pseudo, aucun chemin local, aucune adresse privée, aucun identifiant.
- Le registre de la page est local au navigateur du visiteur ; il est distinct
  de toute banque privée côté serveur.

## Synchronisation continue public → intégré

Chaque mise à jour appliquée à la version GitHub publique est ensuite appliquée
à la version intégrée de l'opérateur, dans cet ordre :

1. **Public d'abord** : la fonctionnalité est terminée, testée et synchronisée
   dans le dépôt public (parcours réels, pas seulement des tests unitaires).
2. **Porte qualité** : « tout fonctionne parfaitement » — parcours visiteur
   réel de bout en bout, captures si l'interface change, aucun pseudo ni
   donnée personnelle dans le diff public.
3. **Intégré ensuite** : la même fonctionnalité est portée dans la page
   `forge.html` de l'instance permanente (source canonique conservée dans les
   données du client, recopiée par le script de configuration du client à
   chaque build/maintenance, pour survivre aux mises à jour).
4. **Sauvegarde datée** avant déploiement, vérification que l'administrateur
   n'est pas connecté avant tout redémarrage, retour arrière prêt.
5. **Preuves visiteur après** : client et serveur publics en HTTP 200,
   connexion au protocole, grades/bot présents dans le Lobby, fonction Forge
   testée de bout en bout sur l'asset réellement servi, et contrôle qu'aucune
   donnée privée n'est accessible publiquement.
6. **Jamais l'inverse** : rien de la version privée (données, chemins,
   identifiants, banque) ne remonte vers le dépôt public. Aucune release sans
   le feu vert explicite du propriétaire.

## Maintenance

Le déploiement intégré doit être durable : le script de configuration du
client recopie `forge.html` et réinjecte le lien Forge dans la page principale
à chaque exécution, et la maintenance hebdomadaire vérifie que la page répond.
Un simple fichier déposé dans le dossier servi ne suffit pas : il serait perdu
au prochain build.
