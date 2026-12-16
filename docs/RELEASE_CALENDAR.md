# Calendrier des sorties

Le 1er décembre 2026, le propriétaire a choisi de mettre **les 15 packs en vente tout de suite** (date du 30/11/2026 dans `RELEASES`).
Pour les prochains packs : chaque pack sort automatiquement un lundi à 00:00 heure de Paris (`RELEASES` dans `christmas_shop.py`). L'admin peut
programmer, décaler (toujours un lundi) ou désactiver un pack dans Profil → « Sorties des packs ». Un pack pas encore sorti
n'est ni visible, ni achetable, ni téléchargeable (son fichier `packs/<id>.js` répond 404 avant la date).

## En ligne (terminé, vérifié à l'écran)
| Pack | Collection | Contenu | Prix |
|---|---|---|---|
| Christmas Magic | Noël (1er déc. → 7 janv.) | bonnet, guirlande lumineuse, gros flocons, bandeau forêt, pseudo sucre d'orge, curseur sapin, traînée ampoules | 500 |
| Frozen Aurora | Noël | couronne de givre, frimas, aurore boréale, bandeau aurore, pseudo givré, curseur flocon, traînée flocons | 500 |
| Jardin sakura | Sakura (toute l'année) | branche de cerisier, cerisier en fleurs, pluie de pétales, bandeau jardin, curseur fleur, traînée pétales, thème Sakura | 1100 |
| Chaton kawaii | Chaton (toute l'année) | oreilles de chaton, chat câlin, cœurs flottants, bandeau nuages, curseur patte, traînée cœurs, thème Chaton | 1100 |

| Lunar Dream | Céleste (en vente) | croissant de lune endormi, nuit étoilée (cadre), pluie d'étoiles, bandeau ciel de lune, pseudo astral | 500 |
| Miami Nights | **supprimé le 14 déc. 2026** (acheteurs remboursés) | palmiers au néon + voiture (avatar), Ocean Drive (cadre néon + ville), coucher de soleil animé en 3 temps (effet), panorama Miami au crépuscule, pseudo néon rose, curseur voiture de sport, traînée néon | 500 |
| Israël | en vente | Drapeau flottant, Fanions bleu et blanc, Feux d'artifice, Drapeau au vent, Bleu lumineux, Drapeau sur mât, Fête bleu et blanc | 500 |
| Algérie | en vente | Drapeau flottant, Fanions rouge et blanc, Feux d'artifice, Drapeau au vent, Vert éclatant, Drapeau sur mât, Fête verte et rouge | 500 |
| UHQ Setup | en vente | Casque RGB, Setup de nuit, Setup allumé, Bureau RGB, Pseudo RGB, Micro de studio, Touches RGB | 500 |
| Pole Position | en vente | Damier et monoplace, Grille de départ, Départ lancé, Grand Prix de nuit, Pole position, Monoplace, Traînée de vitesse | 500 |
| Folklore sombre | en vente | Ramures et phalène, Sous-bois hanté, Brume des feux follets, Clairière sous la lune, Feu follet, Feu follet, Lueurs de la forêt | 500 |
| Encre et acier | en vente | Kabuto, Masque oni, Éclair de lame, Soleil d'encre, Lame rouge, Katana, Pétales de cerisier | 500 |
| Magie étoilée | en vente | Ailes de fée et cœur bijou, Ruban enchanté, Étoile de la baguette, Nuit de magie étoilée, Poussière d'étoiles, Baguette étoilée, Éclats magiques | 500 |
| Nouvel An lunaire | en vente | Lanternes et koï, Guirlande de fête, Veillée des lanternes, Étang aux lotus, Or du Nouvel An, Lanterne rouge, Étincelles de fête | 500 |
| Mélodie des sirènes | en vente | Couronne de perles, Lagon scintillant, Dauphins sauteurs, Récif nacré, Perle irisée, Dauphin nacré, Bulles irisées | 500 |
| Portails et champilunes | en vente | Portail enchanté, Jardin de champilunes, Ouverture du portail, Forêt des portails, Rose féerique, Chapeau de magicien, Poussière de farfadets | 500 |
| Requin | en vente | Mâchoire de requin, Les dents du récif, Aileron en approche, Le grand bleu, Bleu abyssal, Aileron, Bulles | 500 |
| Raies mantas de minuit | en vente | Manta dorée, Marée étoilée, Étoile tombée à la mer, Océan de minuit, Or de minuit, Raie manta, Poussière d'étoiles | 500 |
| Feuillage d'automne | en vente | Chapeau renard, Sous-bois doré, Rayon d'automne, Forêt au couchant, Braise d'automne, Feuille d'érable, Feuilles qui tombent | 500 |

| Grèce antique | en vente | couronne de lauriers, temple de marbre, colère de l'Olympe, l'Acropole au couchant, or antique, trident doré, feuilles d'olivier, thème d'appli Grèce antique | 500 |

Tous ces packs (7 objets : décoration, cadre, effet en 3 temps, bandeau, pseudo, curseur, traînée) ont été regardés en image
(`tools/preview_pack.py`). Les dates se changent dans Profil → Sorties des packs.

Objets seuls en plus : bois de renne, couronne de houx, curseur sucre d'orge, couronne de fleurs, patounes, pseudos rose et bonbon.

## Packs de saison (programmés, dessinés par `tools/pack_seasons.py`, 11 déc. 2026)
Sortie automatique 3 semaines avant la fête, puis en vente toute l'année (l'admin peut décaler ou désactiver).

| Pack | Sortie | Contenu | Prix |
|---|---|---|---|
| Saint-Valentin | lundi 25/01/2027 | couronne de cœurs, guirlande de cœurs, cœur battant, ville en rose, pseudo rose tendre, flèche d'amour, pluie de cœurs | 500 |
| Printemps | lundi 22/03/2027 | bouquet de tulipes, prairie fleurie, éclosion, collines au printemps, pseudo lilas, tulipe, pétales au vent | 500 |
| Été | lundi 21/06/2027 | soleil et coquillages, bord de plage, lever de soleil, coucher sur la mer, pseudo corail, étoile de mer, reflets d'été | 500 |
| Halloween | lundi 18/10/2027 | citrouilles et chauves-souris, nuit des citrouilles, la citrouille s'allume, pleine lune, lueur de citrouille, bonbon d'Halloween, braises et chauves-souris | 500 |

## Demandés le 1er décembre (d'après les captures de la boutique Discord du propriétaire)
Créations originales seulement : pas de Toy Story, Hello Kitty, Palworld, logo Discord ni nom « GTA VI » (Miami Nights
reprend l'ambiance sous un nom original). Pack « YOU » : F1, vitesse et fumée, sans cannabis ni cocaïne (appli ouverte aux mineurs).
Israël et Algérie : drapeaux seulement (aucune personne réelle). UHQ : setup clavier / micro / casque RGB. F1 : Pole Position.
En attente : REAL DROP (captures du serveur Discord du propriétaire), CLONE (idée à préciser).
Thèmes repérés dans les captures, à produire un par semaine : folklore sombre (papillon de nuit, feux follets, fleurs de lune,
cornes), sirènes (perles, dauphins, bulles), magie étoilée (baguette, cœur, ailes de fée), automne (feuilles, chapeau renard),
encre et samouraï (kabuto, masque oni, katana), Nouvel An lunaire (lanternes, pétards, carpes koï), portails et champilunes,
requin, raies mantas de minuit, cadres (cristaux, néon chaotique, dragon, flammes, grenouilles, royaume stellaire, rétrofuturisme),
bandeaux drapeaux (pays). Un pack complet par semaine : avatar, cadre, effet en 3 temps, bandeau, pseudo, curseur, traînée.
Pas encore faits pour aucun pack : fond d'application, thème complet, visualiseur musical par pack.

## À produire (concepts, aucune ressource encore)
Ordre proposé, un pack par semaine à partir de la mise en place du calendrier automatique. Aucun de ces packs n'existe :
ne les marquer « terminés » qu'une fois dessinés, regardés à l'écran et testés.

| Semaine | Pack | Collection | Idée |
|---|---|---|---|
| 2 | Black Rose | Fantastique | roses violettes et noires, pétales sombres |
| 3 | Gingerbread | Hiver | biscuits, glaçage, sucre d'orge |
| 4 | Ocean Spirit | Nature | vagues, bulles, reflets |
| 5 | Cyber Neon | Futuriste | circuits lumineux, lignes néon |
| 6 | Golden Kingdom | Fantastique | ornements dorés, couronne |
| 7 | Cloud Paradise | Céleste | nuages pastel, étoiles douces |
| 8 | Pixel Universe | Rétro | pixel art, étoiles 8 bits |
| 9 | Crimson Flame | Fantastique | flammes stylisées rouges et orange |
| 10 | Emerald Forest | Nature | feuilles, lucioles |
| 11 | Shadow Eclipse | Céleste | éclipse, fumée violette |
| 12 | Arcade Dreams | Rétro | bornes, néons, jetons |
| 13 | Butterfly Garden | Nature | papillons, fleurs |
| 14 | Dragon Spirit | Fantastique | dragon original stylisé |
| 15 | Vaporwave | Rétro | soleil couchant, grille rose |
| 16 | Polar Night | Hiver | ours polaire, aurore |
| 17 | Autumn Leaves | Nature | feuilles rousses qui tombent |
| 18 | Holographic | Futuriste | reflets irisés |
| 19 | Star Guardian | Céleste | étoiles protectrices |
| 20 | Candy World | Rétro | bonbons, guimauve |
| 21 | Phantom Realm | Fantastique | fantômes doux, lueurs |
| 22 | Neon Tokyo | Futuriste | enseignes, pluie |
| 23 | Electric Pulse | Futuriste | ondes, éclairs |
| 24 | Snow Guardian | Hiver | gardien des neiges |
| 25 | Retro Sunset | Rétro | coucher de soleil 80s |
| 26 | Celestial Angel | Céleste | ailes, auréole |
