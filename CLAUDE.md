# Exercices d'anglais (appli iPhone / iPad installable)

Appli web installable (PWA) de FD pour apprendre l'anglais, en français. Hébergée par GitHub Pages
(https://courpatas.github.io/Vocabulaire-anglais/) et déployée automatiquement à chaque push sur `main`
(`.github/workflows/pages.yml`). Elle fonctionne hors ligne grâce à `sw.js`.

## Structure
- `index.html` : toute l'appli (CSS, données, logique) dans un seul fichier, sans dépendance externe.
- `sw.js`, `manifest.webmanifest`, `icons/`, `fonts/` : PWA et polices embarquées.
- `version.json` : version en ligne, comparée à `APP_VERSION` par la pastille « ↻ v… » de l'accueil.
- `bump.mjs` : **à lancer après chaque modification** de `index.html` (`node bump.mjs`), puis commit et push. Il ajoute aussi les mp3 de `audio/` au cache hors ligne de `sw.js`.
- `models/whisper/`, `vendor/ort/` : moteur de reconnaissance vocale embarqué (voir `vendor/README.md`).
- `audio/` : voix des phrases à répéter et des références de Traduire, générées par `tools/audio.py` (voix neuronale Kokoro, `af_heart`). Fichier = hachage FNV-1a de la phrase anglaise (`oralHash()` dans `index.html`).

## Dans `index.html`
- `const DECKS = [...]` : tous les exercices. Un deck = `{id, title, desc, section, group, tag, kind, items}`.
  - `section` : `'vocab'` (onglet Vocabulaire, par défaut), `'tv'` (onglet Temps et verbes), `'oral'` (onglet Répéter) ou `'trad'` (onglet Traduire).
  - `kind` :
    - `vocab` (défaut) : items `[anglais, français, phrase, clé?]` ; modes mixte, EN→FR, FR→EN, écrire, phrases à trous.
      La clé est la forme exacte présente dans la phrase si elle diffère du mot (ex. `'dropped out'`).
    - `qcm` : items `{p, o:[options], a:index de la bonne, e:explication, tr?, t?, s?}`.
      `tr` = traduction de la phrase, `t` = traductions des options, `s` = consigne.
    - `conj` : items `[phrase à trou, indice, [réponses acceptées], explication, traduction?]` (réponses déjà normalisées : minuscules, sans ponctuation).
    - `verbs` : items `[infinitif, français, prétérit, participe passé, [phrase présent, past simple, present perfect]]`.
    - `match` : items `[anglais, français]`, joués par séries de 6 (`counts` personnalise les choix de longueur).
    - `oral` : items `[phrase anglaise, traduction]`, écrits dans `ORAL_TEXT` (`anglais | français`, `@id|titre|description|groupe?` ouvre une série ; groupe par défaut « Répéter à voix haute », ex. « Phrases des talks TEDx »).
      L'appli joue `audio/<hash>.mp3`, enregistre FD (arrêt auto après un silence), transcrit avec le moteur intégré puis compare mot à mot avec la phrase.
      Moteur intégré : Whisper tiny.en (`models/whisper/`, ONNX int8) exécuté par onnxruntime-web (`vendor/ort/`), téléchargé au premier usage puis gardé par `sw.js` dans le cache `anglais-moteur-1`.
      Ne pas revenir à la Dictée de Safari (webkitSpeechRecognition) : sur iPhone elle ne marche qu'une fois par page (bug WebKit).
      Après un ajout de phrases : `python3 -m venv /tmp/tts && /tmp/tts/bin/pip install kokoro-onnx soundfile`, puis `/tmp/tts/bin/python tools/audio.py`, puis `node bump.mjs`.
    - `trad` : items `[phrase anglaise de référence, phrase française, [variantes acceptées]]`, écrits dans `TRAD_TEXT`
      (`anglais | français | variante | variante…`, `@id|titre|description` ouvre une série). FD lit le français et le dit en anglais.
      Même moteur et même audio que `oral` (la référence a son mp3 Kokoro). Sens : `trMeaning()` compare avec la référence et les variantes
      après avoir ramené synonymes (`TR_SYN`) et tournures (`TR_PH` : going to / will, have to / must…) à une même forme ; une négation
      qui diffère fait échouer. Prononciation : mots compris comme un mot voisin (`trSoundsLike`). Pas de chiffres dans les phrases.
  - `mix: true` : deck virtuel (ex. tous les temps), exclu des statistiques pour éviter les doublons.
  - `noAll: true` : pas de choix « Tout » dans la longueur de série.
- Onglet Conversation (`state.tab === 'conv'`, `renderConv()` / `convRun()`) : `CONV_PROMPT` = prompt de FD, gardé tel quel, l'appli remplit
  `{{FOCUS}}`, `{{VOCAB_LIST}}` (10 mots des fiches, d'abord ceux à revoir) et `{{LEVEL}}`. Appel direct à l'API Anthropic depuis le navigateur
  (`claude-opus-5-5`), avec la clé API de FD gardée dans `localStorage` (`conv:key`), jamais dans le dépôt ni dans l'export des progrès.
  Seule exception à la règle « hors ligne ». Réponses dictées avec le moteur Whisper intégré, répliques lues par la synthèse vocale d'iOS.
  Bilans gardés dans `conv:hist` (20 derniers). Bouton de secours « Ouvrir dans Claude » (prompt copié et ouvert dans claude.ai).
- `GLOSS` / `EXTRA_GLOSS` : sens français des mots de liaison, utilisés pour afficher la traduction de chaque proposition.
- Progrès : stockés dans `localStorage` (`prog:v2`), exportables et importables depuis « Mes progrès ». La synchro de compte Claude n'existe que dans l'artefact claude.ai, pas ici.
- Le texte d'accueil calcule lui-même le nombre de mots, de verbes et de phrases.

## Règles de travail
- Répondre et écrire l'interface en français ; les exemples d'anglais doivent être naturels et corrects.
- Après un ajout d'exercices : ouvrir `index.html` dans un navigateur et vérifier qu'aucune erreur n'apparaît dans la console.
- Toujours terminer par `node bump.mjs`, sinon l'appli installée ne se met pas à jour.
- Ne pas ajouter de dépendance externe ni de requête réseau : l'appli doit rester utilisable hors ligne (seule exception : l'onglet Conversation).
