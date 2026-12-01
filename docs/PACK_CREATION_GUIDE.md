# Créer un nouveau pack TIKWAVE

Un pack = 5 à 7 objets d'une même collection, achetables à l'unité ou ensemble (avec remise), avec les crédits des quêtes.

## 1. Choisir les objets et leurs identifiants
Identifiant d'objet = `emplacement:valeur`. La valeur commence par le préfixe de la collection (2 lettres + tiret).

| Emplacement | Ce que c'est | Où il s'affiche | Prix habituel |
|---|---|---|---|
| `frame` | décoration d'avatar (dépasse du cercle) | partout où il y a un avatar | 250–300 |
| `pframe` | cadre de la carte de profil | profil, aperçus | 250–300 |
| `effect` | effet animé sur toute la carte de profil | profil | 200–250 |
| `banner` | bandeau du profil | profil | 150–200 |
| `name` | style du pseudo | profil | 100 |
| `cur` | curseur de souris (ordinateur) | partout | 150 |
| `trail` | traînée de souris | partout | 150 |
| `theme` | thème complet de l'appli | partout | 400 |

## Nouveau pack hebdomadaire (méthode actuelle)
- Copier `tools/pack_lunar_dream.py` en `tools/pack_<id>.py` : il importe les outils de `tools/decorations.py` (`svg`, `A`, `star`…),
  dessine les objets et écrit `packs/<id>.js` (CSS + libellés + nom du pack + bannière de collection + traductions anglaises).
  Rien n'est ajouté à `index.html` : le fichier n'est envoyé qu'à partir du lundi de sortie.
  Curseur : `curs: {id: [svg 28×28, x, y]}`. Traînée : `trails: {id: {sprites: [svg…], size, vx, vy, life}}` (voir `tools/pack_miami_nights.py`).
  Effet de profil en 3 temps (apparition, séquence, état calme) : animations CSS à `both`/`forwards` dans le SVG, état final
  à faible opacité pour garder le pseudo lisible (voir `SCENE` dans `tools/pack_miami_nights.py`).
- Déclarer dans `christmas_shop.py` : `ITEMS`, `PACKS`, `PACK_PRICES`, `RELEASES` (un lundi), et la collection dans `COLLECTIONS`.
- Regarder à l'écran : serveur local, mettre la date au lundi passé (Profil → Sorties des packs, ou une ligne dans la table
  `pack_releases` de `tiksound.db`), puis ouvrir `#boutique`. Le service worker garde l'ancien fichier : le désinscrire pour
  voir une modification (onglet Application des outils du navigateur), et augmenter `tk-vN` si le pack est déjà sorti.

## 2. Dessiner (fichier `tools/decorations.py`, packs déjà dans `index.html`)
- Le script produit tout le CSS des décorations, cadres, effets et bandeaux : chaque visuel est un **SVG animé**
  (animations CSS dans le SVG, coupées par `prefers-reduced-motion`), encodé en `data:` URL.
- Ajouter l'objet dans le bon dictionnaire : `DECOS` (frame), `PF` (pframe : bordure, couche propre, `::before`, `::after`),
  `BANNERS` (banner), `EFFECTS` (effect), et une ligne `css.append(...)` pour un style de pseudo `.nf-…`.
- Repères de dessin : l'avatar occupe le cercle centre (50,50) rayon 50 dans un `viewBox="-20 -20 140 140"` ; les éléments
  peuvent déborder jusqu'à -20 / 120. Animations disponibles dans `KF` : `tw` (scintille), `twitch`, `sway`, `bob`, `drift`,
  `flap`, `spin`, `blink`, `wag`, `glow`, `fall` (chute, durée et décalage par élément).
- Générer et remplacer le bloc dans `index.html` :
  `.venv/Scripts/python.exe tools/decorations.py > nouveau.css`, puis remplacer l'ancien bloc (il commence par `.fr-chat-noir::before`)
  par le contenu de `nouveau.css`. Vérifier que l'ancien bloc était identique à la sortie précédente avant de remplacer.
- Curseurs : `CURS` dans `index.html` (SVG 28×28 + point chaud). Traînées : `trailAdd` / `drawP` / `trailIcon`.
- Thème : entrée dans `WINTER_THEMES` (`bought:true`, couleurs `bg`, `card`, `accent`), habillage
  `[data-shop-skin="id"], html[data-shop-theme="id"]` dans `theme-shop.css`, scène de fond dans `SHOP_BG`,
  tuile animée `.thp-id` dans `index.html`, et l'id dans `theme_shop.BOUGHT`.

## 3. Déclarer dans le catalogue (`christmas_shop.py`)
- `ITEMS` : chaque objet et son prix. `PACKS` : liste des pièces. `PACK_PRICES` : prix du pack (environ -35 %).
- `COLLECTIONS` : (id, nom, limitée ?, préfixe). Pour une collection limitée, ajouter ses objets à `LIMITED`.
- Côté appli : libellés dans `XM` (par emplacement), nom et phrase du pack dans `XM_PACKS`, bannière dans `XM_HERO`.
- Traduire chaque libellé dans `lang-en.js`.

## 4. Vérifier
- Lancer le serveur local, se donner des crédits (`POST /api/admin/credits` ou Profil → Admin → Crédits), ouvrir `#boutique`.
- Regarder chaque objet : petit avatar (36 px), grand profil, aperçu boutique, téléphone (375 px). L'objet ne doit jamais cacher
  le visage, rester lisible en petit, et bouger sans à-coups.
- Tests : `tests/test_christmas_shop.py` (achat, possession) et `tests/e2e_theme_shop.py` (nombre de cartes : à mettre à jour).
- Augmenter `tk-vN` et le `?v=` de `theme-shop.css` si ce fichier change.

## 5. Ne pas faire
- Pas de personnage, logo ou nom protégé. Pas d'émoji comme décoration. Pas de simple bordure en dégradé.
- Ne jamais renommer un identifiant déjà vendu : les gens le possèdent (table `user_items`).
