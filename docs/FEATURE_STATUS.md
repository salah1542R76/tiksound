# État des fonctionnalités (1er décembre 2026)

## Terminé et testé (tests automatiques + vérifié à l'écran)
- Extraction TikTok, YouTube (avec cookies sur Render), SoundCloud, Spotify ; secours SoundCloud fidèle (même version, même artiste).
- Recherche, ajout par +, playlists, effets audio, synchro PC / téléphone.
- Crédits, achat atomique, 10 quêtes hebdomadaires (remise à zéro lundi 00:00 Paris).
- Boutique façon Discord : 3 collections (Noël limitée, Sakura, Chaton kawaii), 4 packs, 35 objets.
- Décorations d'avatar SVG animées : 3 Premium + 8 à crédits. Cadres de profil : 1 Premium + 4 à crédits.
  Effets de profil : 4 Premium + 4 à crédits. Bandeaux : 4 Premium + 4 à crédits. Curseurs : 7. Traînées : 5.
- Thèmes : 3 d'hiver (Premium) + 2 achetables (Sakura, Chaton), avec fond plein écran animé.
- Badges : 5 (Bêta-testeur, Soutien, Noël 2026, Aventurier, Créateur), masquables.
- Social : suivre / ne plus suivre, demandes d'amis (envoyer, accepter, refuser, annuler, retirer), blocage, notifications
  (cloche, non lues, marquer comme lu), filtre Explorer « Abonnements ». Tests : `tests/test_social.py`.

## Testé seulement côté serveur
- Réglages sociaux `friend_policy` (personne ne peut me demander en ami) et `notif_off` : pas encore d'écran pour les changer.

## Planifié (rien de fait)
- Calendrier automatique des sorties hebdomadaires + page admin des packs.
- 26 packs supplémentaires (voir `docs/RELEASE_CALENDAR.md`) : concepts seulement.
- Badges de paliers (écoute, publications, quêtes, collection), ordre des badges.
- Effets de profil « spectaculaires » avec apparition progressive, animations de récompense (quête, pack, badge).
- Suggestions d'amis, amis en commun, recherche d'amis dédiée, confidentialité des listes d'abonnés.

## À améliorer
- Les dessins sont faits en code (SVG) : plus simples que des illustrations professionnelles.
- Le fichier `index.html` est très gros (beaucoup de CSS de décorations) : envisager de sortir ce CSS dans un fichier chargé
  à la demande comme `theme-shop.css`.
- Rendu sur un vrai téléphone jamais vérifié (seulement en émulation).

## Bloqué / dépend du propriétaire
- YouTube dépend des cookies du compte Google secondaire (à refaire quand ils expirent).
- Plusieurs conversions YouTube en même temps : limitées par l'offre gratuite de Render (512 Mo).
