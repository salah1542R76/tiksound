# Qualité attendue des packs (brief utilisé pour la refonte v2 du 2 décembre 2026)

(Windows, Bash ou PowerShell, Python = .venv/Scripts/python.exe, PYTHONUTF8=1).

## Le problème
Le propriétaire trouve les packs actuels « IA slop » : traits fins, formes plates, petits éléments éparpillés, rien de mémorable.
Il veut le niveau des décorations de la boutique Discord.

## Références visuelles
Captures de la boutique Discord envoyées par le propriétaire le 1er décembre 2026 (non gardées dans le dépôt).
Elles servent UNIQUEMENT de référence de QUALITÉ et de COMPOSITION.
Ne JAMAIS recopier un personnage, un logo ou un dessin existant (Hello Kitty, Toy Story, Palworld, logo Discord… interdits).

## Ce qui fait la qualité Discord (à appliquer)
1. Décoration d'avatar (`frame`) : UN gros motif principal (chapeau, couronne, cornes, tête d'animal qui dépasse, couronne de fleurs,
   mâchoire, ailes…) qui épouse le HAUT ou le haut et les côtés de l'avatar, sur environ 35 à 45 % du tour, et déborde franchement.
   Plus 1 ou 2 accents secondaires (petit objet en bas, 2-3 éclats). Jamais de petits points éparpillés partout, jamais un simple anneau.
   Le visage (cercle centre 50,50, rayon ~38) reste libre.
2. Rendu « illustration » : formes épaisses et arrondies, CONTOUR SOMBRE ÉPAIS (2,5 à 3,5 unités de viewBox, couleur sombre teintée,
   pas noir pur), ombrage en aplats (couleur de base + forme d'ombre plus foncée sur un côté + forme de lumière plus claire en haut à
   gauche + 1-2 reflets blancs), léger dégradé dans les grandes surfaces, lueur douce autour (drop-shadow dans le CSS).
3. Cadre de profil (`pframe`) : comme les cadres Discord (images 2 et 3) : une BORDURE ILLUSTRÉE qui fait tout le tour de la carte
   (lianes, métal ciselé, flammes, cristaux, perles… pas un trait fin), avec une pièce maîtresse riche EN HAUT (qui déborde au-dessus du
   bord si possible) et une pièce plus petite en bas à droite. Le centre de la carte et le bas gauche (pseudo) restent dégagés.
   Astuce CSS : `::before` pour la pièce du haut (top center ou top left, grande), `::after` pour la bordure + pièce du bas,
   ou `border-image` avec un SVG 9-slice.
4. Effet de profil (`effect`) : une vraie SCÈNE illustrée en trois temps (apparition, séquence spectaculaire, état calme discret),
   gros motifs lisibles, profondeur (plans lointain / moyen / proche), lumière. Le pseudo en bas à gauche doit rester lisible à la fin.
5. Bandeau (`banner`) : panorama illustré avec plans de profondeur, éclairage, un motif héros au centre (x 250–550).
6. Pseudo (`name`) : couleur unie + text-shadow lumineux (pas de texte en dégradé).
7. Curseur (`cur`, SVG 28×28) et traînée (`trail`, sprites SVG) : même style épais et ombré.
Animations : transform / opacity uniquement, lentes et douces ; `@media (prefers-reduced-motion:reduce)` coupe tout (déjà dans KF).
Poids : moins de 100 Ko par fichier packs/<id>.js (réutilise les `<defs>` de dégradés, arrondis les nombres à 1 décimale).

## Règles techniques (ne pas casser)
- Garde EXACTEMENT les mêmes valeurs d'objets (`frame:il-drapeau`, etc.) que dans le fichier actuel : des gens peuvent les avoir achetés.
  Tu peux changer les libellés français / anglais.
- Sélecteurs CSS : `.av.fr-<v>::before{inset:-20%;…}` (avec `.av`), `.pfr.pf-<v>`, `.pfx-<v>::before`, `.banner.bn-<v>`, `.nf-<v>`.
- Structure du fichier généré : `xmAdd({css, curs, trails, labels, packs, hero, en})` comme aujourd'hui (voir tools/pack_miami_nights.py).
- Outils : tools/decorations.py (svg, A, star, KF). Tu peux ajouter tes propres helpers dans ton script.
- Ne touche QU'À tes fichiers tools/pack_<id>.py et packs/<id>.js. Pas d'index.html, pas de christmas_shop.py, pas de docs. Pas de commit.

## Vérification obligatoire
Pour chaque pack : `.venv/Scripts/python.exe tools/preview_pack.py <id> <png> --at 6` puis `--at 1.5`
(PNG dans <dossier temporaire>/v2-<id>.png et v2-<id>-anim.png),
ouvre les images avec Read, compare honnêtement avec les références Discord, et recommence tant que ça fait « clipart plat ».
Regarde aussi la décoration à 36 px : le motif principal doit se reconnaître.

## Rapport final (court)
Par pack : ce qui a changé, les chemins des PNG finaux, et ce qui reste en dessous du niveau Discord (sois honnête).
