# État des fonctionnalités (2 décembre 2026)

## Terminé et testé (tests automatiques + vérifié à l'écran)
- Extraction TikTok, YouTube (avec cookies sur Render), SoundCloud, Spotify ; secours SoundCloud fidèle (même version, même artiste).
- Recherche, ajout par +, playlists, effets audio, synchro PC / téléphone.
- Crédits, achat atomique, 10 quêtes hebdomadaires (remise à zéro lundi 00:00 Paris).
- Boutique façon Discord : 3 collections (Noël limitée, Sakura, Chaton kawaii), 4 packs, 35 objets.
- Décorations d'avatar SVG animées : 3 Premium + 8 à crédits. Cadres de profil : 1 Premium + 4 à crédits.
  Effets de profil : 4 Premium + 4 à crédits. Bandeaux : 4 Premium + 4 à crédits. Curseurs : 7. Traînées : 5.
- Thèmes : 3 d'hiver (Premium) + 2 achetables (Sakura, Chaton), avec fond plein écran animé.
- Badges : Bêta-testeur, Soutien, Noël 2026 + 4 badges à paliers bronze / argent / or (Mélomane, Créateur, Aventurier,
  Collectionneur), masquables et réordonnables. Animation de récompense (quête, pack, nouveau badge).
- Calendrier automatique des sorties (lundi 00:00 Paris) + page admin « Sorties des packs ». Pack Lunar Dream prêt (7 déc.).
- 22 packs hebdomadaires en vente (v3 : refaits une troisième fois, plus 6 nouveaux : RL DROP aux 3 caisses rares, Mare enchantée, Rétrofuturisme, Grotte de cristal, Dragon de jade, Chaos néon), dont Grèce antique avec son thème d'appli. Tous les curseurs redessinés, traînées orientées (traces de pneus…), gerbe au clic, badges en emblèmes couleur, boutique avec barre des collections et allégée sur téléphone.
- Import Spotify : tous les titres sont trouvés (bibliothèque, sinon conversion automatique YouTube puis SoundCloud).
- Réglages sociaux dans l'interface (demandes d'ami, notifications).
- Social : suivre / ne plus suivre, demandes d'amis (envoyer, accepter, refuser, annuler, retirer), blocage, notifications
  (cloche, non lues, marquer comme lu), filtre Explorer « Abonnements ». Tests : `tests/test_social.py`.


## Refonte v4 (2 décembre 2026, PAS ENCORE EN LIGNE : attend la validation du propriétaire)
- Premium renommé **Wave** (textes, logo, badge « Membre Wave », page avec tous les avantages). Abonnements et prix inchangés.
- 1 000 crédits par mois de Wave payé ou offert, sans double versement, historique et date du prochain versement.
- Cadeaux : objets, packs, crédits, Wave 1/3/12 mois (paiement unique). Boîte animée, message, merci, refus remboursé, historique.
- Bandeaux tout faits remplacés par des cartes de profil illustrées ; achats existants gardés.
- Curseurs : anneau au survol des boutons et au clic.
- Dessins des packs refaits (voir `docs/REFONTE_V4_HANDOFF.md`).

## Planifié (rien de fait)
- 25 packs supplémentaires (voir `docs/RELEASE_CALENDAR.md`) : concepts seulement.
- Effets de profil « spectaculaires » avec apparition progressive.
- Suggestions d'amis, amis en commun, recherche d'amis dédiée, confidentialité des listes d'abonnés.

## À améliorer
- Les dessins sont faits en code (SVG) : plus simples que des illustrations professionnelles.
- Le fichier `index.html` est très gros (beaucoup de CSS de décorations) : envisager de sortir ce CSS dans un fichier chargé
  à la demande comme `theme-shop.css`.
- Rendu sur un vrai téléphone jamais vérifié (seulement en émulation).

## Bloqué / dépend du propriétaire
- YouTube dépend des cookies du compte Google secondaire (à refaire quand ils expirent).
- Plusieurs conversions YouTube en même temps : limitées par l'offre gratuite de Render (512 Mo).
