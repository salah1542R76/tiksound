# Brief v3 : packs TikWave au niveau Discord (refonte complète)

Python = .venv/Scripts/python.exe, PYTHONUTF8=1.

## Verdict du propriétaire sur la v2
Il trouve encore ça « super méga slop », surtout l'automne (renard souriant) et les requins (tête de requin cartoon qui
avale l'avatar, rangées de petits triangles autour de la carte). Il veut « 1000 fois mieux », plus créatif, plus d'effets.

## Références
Captures de la boutique Discord fournies par le propriétaire (non versionnées) : référence de QUALITÉ et de COMPOSITION seulement, ne jamais recopier un personnage, un logo ou un dessin existant.

## Ce que la v2 faisait mal (à NE PLUS faire)
- Mascottes cartoon avec yeux / sourcils / bouche sur le motif principal (renard souriant, requin à sourcils) : ça fait clipart.
  Seul un pack explicitement « kawaii » peut avoir des visages.
- Un masque qui avale tout l'avatar (mâchoire en anneau complet) : la décoration doit ACCOMPAGNER l'avatar, pas le cacher.
- Bordure de petits motifs identiques répétés tout autour de la carte (triangles, étoiles, feuilles tamponnées) : c'est LE signe « slop ».
- Contour noir épais uniforme partout : ça aplatit.
- Fond de scène plein qui reste derrière la carte.

## Ce qui fait Discord (à faire)
1. Cadre de profil (`pframe`) : la richesse est EN HAUT. Un amas dense et varié (roses + épines + gouttes, grappe de cristaux,
   corps de dragon, feuillage + champignons…) qui couvre toute la largeur du haut sur 15–25 % de la hauteur de la carte et
   déborde un peu. Côtés : rien, ou une liane / un filet fin qui descend en s'amenuisant, de façon IRRÉGULIÈRE. Bas : un petit
   accent asymétrique (bas droite), facultatif. Le centre et le bas gauche (pseudo) restent dégagés.
   Les éléments de l'amas sont tous différents (tailles, angles, profondeur : certains devant, certains derrière, flous ou sombres).
2. Décoration d'avatar (`frame`) : un objet posé ou accroché (couronne, cornes, oreilles, ailes, fleurs, cristaux, flammes,
   orbes lumineux) sur le haut / les côtés, 30–45 % du tour au plus, visage libre (centre 50,50, rayon ~38).
   ANIMÉE : reflets qui passent, flammes / orbes qui ondulent, petites particules. Doit se reconnaître à 36 px.
3. Rendu : dégradés à 3–4 tons, ombre propre, lumière de bord (rim light), reflets, petits détails de matière (nervures,
   écailles, facettes, grain). Contour fin et teinté (couleur sombre de l'objet, 0,8–1,8 unité), variable, pas uniforme.
   Lueur douce (drop-shadow) pour ce qui brille. Profondeur : éléments arrière plus sombres / plus flous (filter blur léger ou opacité).
4. Effet de profil (`effect`) : une vraie scène en 3 temps (apparition ~0–1 s, séquence spectaculaire ~1–3,5 s, état calme).
   Couches de particules, rayons de lumière, éclats, parallaxe. À la fin (≥ 4,5 s), tout le plein disparaît : l'avatar
   (centre gauche) et le pseudo (bas gauche) sont nets ; il ne reste qu'un petit motif discret (opacité ≤ 0,3) qui peut
   bouger doucement dans un coin haut droit. Le plus gros de l'effet passe sur la partie haute et droite de la carte.
5. Bandeau (`banner`) : panorama cinématographique (lointain / moyen / proche, lumière, atmosphère), héros au centre (x 250–550),
   1 ou 2 petites animations (lueur, particules, reflets).
6. Pseudo (`name`) : couleur unie + text-shadow lumineux, éventuellement un léger scintillement animé (pas de texte en dégradé).
7. Curseur (SVG 28×28) et traînée (sprites) : même finition, lisibles.
Animations : transform / opacity uniquement, douces ; `prefers-reduced-motion` coupe tout (KF de tools/decorations.py le fait).
Poids : ≤ 110 Ko par packs/<id>.js (réutilise les `<defs>`, arrondis à 1 décimale, `<use>` pour répéter un élément).

## Règles techniques
- Garde EXACTEMENT les valeurs d'objets existantes (voir PACKS dans christmas_shop.py) : des gens les ont achetées. Libellés FR/EN libres.
- Sélecteurs CSS : `.av.fr-<v>::before{inset:-20%;…}` (avec `.av`), `.pfr.pf-<v>`, `.pfx-<v>::before`, `.banner.bn-<v>`, `.nf-<v>`.
- Fichier généré : `xmAdd({css, curs, trails, labels, packs, hero, en})` comme aujourd'hui (voir tools/pack_miami_nights.py
  et ton fichier tools/pack_<id>.py actuel). Pour un nouveau pack, même structure.
- Helpers : tools/decorations.py (svg, A, star, KF). tools/pack_kit_b.py et tools/v2kit_p4.py sont PARTAGÉS : ne les modifie
  pas ; copie ce qu'il te faut dans ton propre script (ou crée tools/v3kit_<ta-lettre>.py à toi).
- Ne touche QU'À tes tools/pack_<id>.py, packs/<id>.js et ton éventuel tools/v3kit_<lettre>.py. Pas d'index.html, pas de
  christmas_shop.py, pas de docs, pas de tests, pas de commit (la session qui coordonne enregistre les nouveaux packs).

## Vérification obligatoire
`.venv/Scripts/python.exe tools/preview_pack.py <id> <png> --at 6` puis `--at 1.5` (et `--at 3`)
PNG dans un dossier temporaire
Ouvre-les avec Read, mets-les à côté de 2.png / 1.webp, et sois dur : tant que ça fait « clipart » ou « motif répété », recommence.
(preview_pack.py montre le PREMIER objet de chaque type ; pour voir les autres, copie l'outil dans le scratchpad et adapte-le, sans modifier l'original.)

## Rapport final (court, < 25 lignes)
Par pack : l'idée de chaque objet, chemins des PNG finaux, poids du fichier, ce qui reste en dessous de Discord.
Pour un NOUVEAU pack : confirme les valeurs d'objets et donne les libellés FR et le nom du pack FR/EN.

## Ajout du propriétaire (après la coupure) : RIEN DE RÉPÉTITIF, plus d'innovation, « dopaminant »
- Chaque pack a des idées PROPRES à son thème, jamais le même schéma recopié d'un pack à l'autre (pas « couronne + étoiles +
  pluie de particules » partout). Exemple donné par lui : pour la F1 / les voitures, la traînée = des TRACES DE PNEUS.
  Israël et Algérie aussi : plus créatif que « drapeau + feux d'artifice ».
- Traînées : la session qui coordonne a ajouté des options dans `trails` (fichier pack) :
  `{sprites:[...], size:[a,b], vx:[a,b], vy:[a,b], life:[a,b], orient:true, seq:true, blend:"source-over", alpha:0.8, shrink:0}`
  - `orient:true` : chaque image est tournée dans le sens du mouvement de la souris (dessine le sprite orienté vers la DROITE) ;
    pas de petit décalage aléatoire. Parfait pour traces de pneus, empreintes, comètes, rubans, sillages.
  - `seq:true` : les images sont utilisées dans l'ordre (pied gauche / pied droit, rafale de couleurs…).
  - `blend:"source-over"` pour les traînées sombres (pneus, encre) ; défaut "lighter" (lumineux). `alpha` multiplie l'opacité.
    `shrink` (défaut 0.4) : 0 = ne rétrécit pas en s'effaçant.
  - Au CLIC, une gerbe de 10 sprites de la traînée part en cercle autour du curseur : conçois les sprites pour que ça soit beau aussi.
- Curseurs : un curseur CSS ne peut pas être animé, mais soigne-les (forme forte, reflet, lisible à 28 px), différents par pack.
- Badges : la session qui coordonne s'en occupe, ne les touche pas.
