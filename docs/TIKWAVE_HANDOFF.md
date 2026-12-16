# TIKWAVE — transmission pour la prochaine conversation

Lis d'abord `CLAUDE.md` à la racine : il décrit chaque fichier, le déploiement, les tests et ce qu'il ne faut jamais renommer.
Ce document résume l'état au 1er décembre 2026 (soir) et ce qui reste à faire. Statut détaillé : `docs/FEATURE_STATUS.md`.

## Le propriétaire
- Français, tutoie, n'est pas développeur : explications simples, sans jargon.
- Veut un rendu « Discord » (décorations, cadres, effets, boutique), mais **des créations originales** : jamais de personnage
  ou de logo protégé (Hello Kitty, Disney, Pixar, Palworld… refusés pour cette raison).
- Accord permanent : après les tests au vert, pousser sur `main` (Render redéploie tout seul).
- Ne jamais mettre de secret (clé, cookie, mot de passe, 2FA) dans le chat, le dépôt ou GitHub. S'il en colle un, le prévenir.

## Architecture (rappel)
- `server.py` : API Flask. Modules branchés dessus : `christmas_shop.py` (boutique à crédits), `quests.py` (quêtes),
  `social.py` (abonnements, amis, blocage, notifications), `theme_shop.py` (thèmes), `spotify_import.py`, `music_match.py`.
- `index.html` : toute l'appli (HTML + CSS + JS). `theme-shop.css` : boutique et habillages des thèmes (chargé à la demande).
- `lang-en.js` + `i18n_server.py` : anglais. Tout texte visible passe par `_t()` / `err()` / `T()`.
- Base : Neon PostgreSQL en ligne, SQLite en local. Migrations **additives seulement** (`init_db` : CREATE IF NOT EXISTS,
  ALTER TABLE ADD COLUMN). Jamais de suppression de table ou de colonne.

## Extraction audio (sensible)
- TikTok, YouTube, SoundCloud, Spotify → `extraire` → `convert_file` (yt-dlp + ffmpeg), une conversion à la fois (`_CONVERSIONS`).
- YouTube marche grâce à `cookies.txt` dans les « Secret Files » de Render (compte Google secondaire, exporté en fenêtre privée
  fermée juste après). S'ils expirent (journaux : « cookies are no longer valid »), le propriétaire refait l'export (5 min).
- Secours quand YouTube bloque : même titre sur SoundCloud (`soundcloud_twin`), jamais une instrumentale, un beat, une reprise
  ni un autre artiste (`other_version`, artiste obligatoire). yt-dlp réécrit `outtmpl` dans les options : lire le modèle avant
  (`out_tmpl`).
- Offre Render gratuite (512 Mo) : 1 processus gunicorn, moteur JS plafonné. Ne pas remonter à 2 processus.

## Crédits, quêtes, boutique
- Crédits : `users.credits`, journal `credit_tx`, objets `user_items` (un pack se développe en ses pièces). Achat tout-ou-rien.
- 10 quêtes / semaine (`quests.QUESTS`), remise à zéro lundi 00:00 Paris. Écoute comptée par `/api/quests/beat`.
- Boutique : `christmas_shop.ITEMS`, `PACKS`, `PACK_PRICES`, `COLLECTIONS` (noel limitée, sakura, chaton). Valeur d'objet =
  `emplacement:valeur` (frame, pframe, effect, banner, name, cur, trail, theme). Préfixe par collection (`xm-`, `sk-`, `ch-`).
- Visuels : générés par un script Python (voir `docs/PACK_CREATION_GUIDE.md`) en SVG animé (CSS dans le SVG), collés dans
  `index.html` (`.fr-*` décorations, `.pfr.pf-*` cadres, `.pfx-*` effets, `.bn-*` bandeaux, `.nf-*` pseudos).
- Thèmes achetables : `theme_shop.BOUGHT` + `WINTER_THEMES` (entrée `bought:true`) + habillage dans `theme-shop.css`
  + scène de fond `SHOP_BG` + tuile animée `.thp-<id>`.

## Social (phase 1 faite)
- `social.py` : tables `follows`, `friendships` (pending / friends), `blocks`, `notifications`. Colonnes `users.friend_policy`
  (everyone / nobody) et `users.notif_off` (types coupés). Routes `/api/social/...`, `/api/notifications`.
- Profil public : compteurs + boutons Suivre / Ajouter en ami / « … » (retirer, refuser, bloquer). Cloche dans l'en-tête.
  Explorer : filtre « Abonnements » (`/api/posts?following=1`).
- Pas fait : réglages visibles dans l'interface (friend_policy et notif_off existent côté serveur), suggestions d'amis,
  amis en commun, recherche d'amis dédiée, confidentialité des listes d'abonnés.

## Commandes
```
PYTHONUTF8=1 .venv/Scripts/python.exe -m pytest tests -q --ignore=tests/e2e_front.py --ignore=tests/e2e_v2.py --ignore=tests/e2e_theme_shop.py
PYTHONUTF8=1 CHROME_BIN="C:\Program Files\Google\Chrome\Application\chrome.exe" .venv/Scripts/python.exe -m pytest tests/e2e_front.py -q
… tests/e2e_v2.py -q      … tests/e2e_theme_shop.py -q      (chaque fichier Chrome dans son propre processus)
PYTHONUTF8=1 .venv/Scripts/python.exe -m flask --app server run --host 127.0.0.1 --port 5055
```
- À chaque livraison d'`index.html` / `lang-en.js` : augmenter `tk-vN` (sw.js, `?v=N` dans index.html, tests/test_icons.py, CLAUDE.md).
- `test_crossfade_starts_a_skipped_sound_silent` échoue parfois dans la série complète : il passe seul (instable, connu).

## Fait le 1er décembre (soir)
- Import Spotify réparé : avant, seuls les titres déjà dans la bibliothèque étaient proposés (tout tombait sur « Ignorer »).
  Maintenant chaque titre est cherché et converti automatiquement (voir CLAUDE.md, « Import Spotify »).
- Calendrier automatique des packs + page admin « Sorties des packs » (tests : `tests/test_pack_calendar.py`, horloge simulée).
- Badges à paliers (bronze / argent / or) et ordre des badges ; réglages sociaux dans l'interface ; animations de récompense.
- Premier pack hebdomadaire dessiné : **Lunar Dream** (collection Céleste), sortie le lundi 7 décembre 2026.
- **Miami Nights** : supprimé le 14 déc. 2026 à la demande du propriétaire (`REMOVED`, acheteurs remboursés par `refund_removed`).
- Le propriétaire a demandé (1er déc.) des packs d'après ses captures Discord : liste et limites dans `docs/RELEASE_CALENDAR.md`.

## Fait le 2 décembre
- Refonte v3 (2/12/2026) : les 16 packs refaits encore, 6 nouveaux (rl-drop, frog-pond, retro-future, crystal-cavern, jade-dragon, neon-chaos), 26 curseurs redessinés, traînées orientées et gerbe au clic, badges en emblèmes couleur, boutique (barre des collections, éventail, allègement mobile). Brief : docs/PACK_QUALITY_BRIEF.md. Limite connue : la carte de profil coupe ce qui dépasse (`.pbox{overflow:hidden}`), donc les cadres ne débordent pas au-dessus comme chez Discord.
- Refonte v2 des 15 packs au niveau Discord (gros motif principal, contours épais, ombrage, cadres illustrés sur tout le tour),
  brief dans `docs/PACK_QUALITY_BRIEF.md`. Effets de profil : la scène disparaît vers 4–5 s, il reste un motif discret en haut à droite.
- Pack **Grèce antique** (`ancient-greece`, préfixe `gr-`, 8 objets dont le thème d'appli `grece` : `theme_shop.BOUGHT`,
  `WINTER_THEMES.grece`, `SHOP_BG.grece`, habillage dans `theme-shop.css`).
- Tous les packs en vente. Aides de dessin partagées : `tools/v2kit_p4.py`, `tools/pack_kit_b.py`.

## Fait le 16 décembre (`tk-v56`)

- YouTube, SoundCloud, Spotify : moins de mauvaises versions, recherche en deux temps, lecteur officiel quand la conversion échoue. YouTube bloque toujours souvent le serveur : le vrai remède reste un `cookies.txt` frais dans les « Secret Files » de Render.
- Fluidité : dessins figés hors survol dans la boutique et Personnaliser.
- DJ TikWave (`dj.py`, bloc « DJ » de `index.html`). Claude n'a été testé qu'avec un faux serveur : aucun appel réel, faute de clé.
- Interface : pochettes colorées sans image, quêtes repliées après les 3 premières, Personnaliser s'ouvre en haut, micro dans le champ d'Explorer.

## Fait le 16 décembre, deuxième livraison (`tk-v57`)

- DJ instantané (sons déjà convertis d'abord), son suivant préparé pendant l'écoute, préparation de nuit : voir CLAUDE.md.
- Écrans simplifiés (accueil, 5 onglets sur téléphone, réglages regroupés, boutique en galerie) et 3D (platine vivante, objets des écrans vides).
- Page plus légère : `cosmetics.css` sorti d'`index.html`, brotli, lignes de commentaire retirées à l'envoi.
- À vérifier en ligne : durée d'une nuit de préparation, place prise sur R2 (journaux : « sons déjà prêts (… Mo) », « Préparation de nuit : … sons »).

## Reste à faire (ordre conseillé)
1. Un pack par semaine (`docs/RELEASE_CALENDAR.md`) : copier `tools/pack_lunar_dream.py`, dessiner, déclarer dans
   `christmas_shop.py` (ITEMS, PACKS, PACK_PRICES, RELEASES, COLLECTIONS), regarder chaque objet à l'écran, puis marquer terminé.
   15 packs, tous en vente depuis le 1er décembre (choix du propriétaire). Les fichiers de dessins ne sont chargés que s'ils servent
   (boutique, personnalisation, ou profil qui porte un objet du pack : `xmNeed`, `XM_PFX`). En attente : REAL DROP (captures), CLONE.
   Aperçu d'un pack en image : `.venv/Scripts/python.exe tools/preview_pack.py <id> sortie.png --at 6`.
   Décoration d'avatar : sélecteur `.av.fr-<v>::before` (sinon `.av[class*="fr-"]::before{inset:-8%}` d'index.html l'emporte).
   Anciens curseurs (étoile, cœur, anneau, flèche, lune, note, diamant, éclair, croix) et traînées remis, gratuits.
2. Effets de profil spectaculaires (apparition progressive puis état calme).
3. Suggestions d'amis, amis en commun, recherche d'amis dédiée, confidentialité des listes d'abonnés.
4. Curseurs et traînées pour les packs hebdomadaires (aujourd'hui `CURS` / `trailIcon` sont dans `index.html`, pas dans
   `packs/<id>.js`).
