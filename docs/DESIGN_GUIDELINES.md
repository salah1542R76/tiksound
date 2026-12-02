# Qualité attendue des décorations TIKWAVE

Référence demandée par le propriétaire : la boutique Discord (décorations d'avatar, cadres de profil, effets, packs).
On s'inspire de la **qualité** (proportions, détails, mouvement, présentation), jamais de leurs dessins : tout est original.

Brief détaillé de la refonte v2 (contours, ombrage, cadres, effets en 3 temps) : `docs/PACK_QUALITY_BRIEF.md`.

## Une bonne décoration
- Une idée claire et reconnaissable en un coup d'œil (oreilles de chat, lune et nuages, bonnet, branche de cerisier).
- Elle encadre l'avatar et déborde naturellement du cercle (en haut, sur les côtés), sans jamais couvrir le visage.
- 2 ou 3 couleurs principales, un contour net, un peu de lumière (éclat, reflet) mais pas de flou partout.
- Une animation principale lente et douce (balancement, battement, scintillement) et une ou deux animations secondaires
  (étoiles qui clignotent, pétales qui tombent). Rien de stroboscopique.
- Lisible à 36 px (listes) comme à 120 px (profil).

## Un bon cadre de profil
- Des ornements concentrés dans les coins et en haut (comme un vrai cadre), le centre de la carte reste libre.
- Une couche discrète sur toute la carte (pétales, flocons) au plus, transparente.

## Un bon effet de profil
- Il se voit tout de suite quand on ouvre le profil, puis reste discret. Particules légères, jamais d'image lourde.

## La présentation dans la boutique
- Packs : avatar décoré + carte de profil + thème posés légèrement de travers, un peu de mouvement au survol, prix et remise.
- Objets : montrer l'objet porté (avatar ou carte de profil), pas une icône abstraite.
- Thèmes : une maquette réelle de l'appli aux couleurs du thème, pas une illustration.

## À éviter
- Émojis utilisés comme décoration, bordures CSS simples, rectangles en dégradé, particules génériques sans thème,
  personnages ou logos protégés, décorations qui se ressemblent toutes, effets lourds (vidéo, GIF) qui ralentissent la musique.

## Performance
- SVG en `data:` URL dans le CSS (aucun fichier à télécharger), animations `transform` / `opacity`.
- Toujours `@media (prefers-reduced-motion: reduce)` qui coupe les animations.
