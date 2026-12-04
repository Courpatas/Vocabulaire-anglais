# Exercices d'anglais (appli iPhone / iPad installable)

Appli web installable (PWA) de FD pour apprendre l'anglais, en français. Hébergée par GitHub Pages
(https://courpatas.github.io/Vocabulaire-anglais/) et déployée automatiquement à chaque push sur `main`
(`.github/workflows/pages.yml`). Elle fonctionne hors ligne grâce à `sw.js`.

## Structure
- `index.html` : toute l'appli (CSS, données, logique) dans un seul fichier, sans dépendance externe.
- `sw.js`, `manifest.webmanifest`, `icons/`, `fonts/` : PWA et polices embarquées.
- `version.json` : version en ligne, comparée à `APP_VERSION` par la pastille « ↻ v… » de l'accueil.
- `bump.mjs` : **à lancer après chaque modification** de `index.html` (`node bump.mjs`), puis commit et push.

## Dans `index.html`
- `const DECKS = [...]` : tous les exercices. Un deck = `{id, title, desc, section, group, tag, kind, items}`.
  - `section` : `'vocab'` (onglet Vocabulaire, par défaut) ou `'tv'` (onglet Temps et verbes).
  - `kind` :
    - `vocab` (défaut) : items `[anglais, français, phrase, clé?]` ; modes mixte, EN→FR, FR→EN, écrire, phrases à trous.
      La clé est la forme exacte présente dans la phrase si elle diffère du mot (ex. `'dropped out'`).
    - `qcm` : items `{p, o:[options], a:index de la bonne, e:explication, tr?, t?, s?}`.
      `tr` = traduction de la phrase, `t` = traductions des options, `s` = consigne.
    - `conj` : items `[phrase à trou, indice, [réponses acceptées], explication, traduction?]` (réponses déjà normalisées : minuscules, sans ponctuation).
    - `verbs` : items `[infinitif, français, prétérit, participe passé, [phrase présent, past simple, present perfect]]`.
    - `match` : items `[anglais, français]`, joués par séries de 6 (`counts` personnalise les choix de longueur).
  - `mix: true` : deck virtuel (ex. tous les temps), exclu des statistiques pour éviter les doublons.
  - `noAll: true` : pas de choix « Tout » dans la longueur de série.
- `GLOSS` / `EXTRA_GLOSS` : sens français des mots de liaison, utilisés pour afficher la traduction de chaque proposition.
- Progrès : stockés dans `localStorage` (`prog:v2`), exportables et importables depuis « Mes progrès ». La synchro de compte Claude n'existe que dans l'artefact claude.ai, pas ici.
- Le texte d'accueil calcule lui-même le nombre de mots, de verbes et de phrases.

## Règles de travail
- Répondre et écrire l'interface en français ; les exemples d'anglais doivent être naturels et corrects.
- Après un ajout d'exercices : ouvrir `index.html` dans un navigateur et vérifier qu'aucune erreur n'apparaît dans la console.
- Toujours terminer par `node bump.mjs`, sinon l'appli installée ne se met pas à jour.
- Ne pas ajouter de dépendance externe ni de requête réseau : l'appli doit rester utilisable hors ligne.
