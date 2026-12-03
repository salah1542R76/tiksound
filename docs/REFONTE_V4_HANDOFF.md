# Refonte v4 (Wave, cadeaux, cartes de profil, dessins) : état et reprise

Demande du propriétaire (2 décembre 2026) : refonte graphique premium de la boutique et des cosmétiques, Premium renommé
**Wave**, 1 000 crédits par mois aux abonnés, cadeaux entre utilisateurs. **Ne rien mettre en ligne (pas de push sur `main`)
avant sa validation finale.** Rien n'est commité.

## Serveur (tests : `tests/test_gifts.py`)
- Bandeaux tout faits retirés de la vente : chaque `banner:<v>` des packs devient `pcard:<v>` (carte de profil illustrée,
  même valeur). `christmas_shop.LEGACY_BANNERS` / `LEGACY` : ceux qui avaient le bandeau (seul ou via un pack) le gardent
  et reçoivent la carte (`_expand`). Nombre d'objets par pack inchangé. Les 4 bandeaux Wave (`COSB`) restent.
- `gifts.py` : tables `wave_grants`, `gifts`, colonne `users.wave_anchor`.
  - Crédits Wave : 1 000 par facture Stripe payée (`stripe_grant`, webhook `invoice.paid`, une fois par facture) ;
    Wave offert (clé `TKW-` ou cadeau) : 1 000 par période de 30 jours (`wave_tick`, appelé par `/api/auth/me`, `/api/wave`,
    `/api/gifts`), jamais en double (`wave_grants`).
  - Cadeaux : `POST /api/gifts/send` (objet, pack, crédits 50–2000, plafond 3000/jour, 12 envois/h), `/open`, `/refuse`
    (remboursé), `/thank`, `GET /api/gifts`. Débit conditionnel + transaction ; objet déjà possédé refusé, acheté entre-temps
    = remboursé (`void`).
  - Offrir Wave : `POST /api/gifts/wave` (1, 3, 12 mois, paiement unique Stripe, jamais récurrent) ; le webhook
    `checkout.session.completed` (mode payment, `metadata.kind=wave_gift`) crée le cadeau ; l'ouvrir prolonge `gift_until`.
  - Notifications : `gift`, `gift_thanks`, `wave_credits`.
- Badge `wave` (abonné actif, pas l'admin). Route `/packs/<id>/<image>.webp` (après la sortie, type forcé `image/…`).
- Set exclusif Wave (`wave-cos.css`, servi par `statique`, chargé par l'appli via `xmAdd`) : `fr-wave-crete`,
  `pf-wave-houle`, `pfx-wave-chill` (« Just Chill »), `nf-wave-ecume`, ajoutés à `COS_*` / `COSF/COSPF/COSE/COSN`.

## Appli
- Textes « Premium » → « Wave » (pas les identifiants), logo vague, page Wave (avantages, crédits, prochain versement).
- Bouton « Offrir » dans la boutique, fenêtre d'envoi (pseudo / amis, message, aperçu, prix), boîte cadeau animée
  (couleur selon le type), révélation, Merci, Équiper, Refuser, « Mes cadeaux ».
- `profCard` : `<div class="pcd pcd-<v>">` derrière la carte ; section « Carte de profil » dans Personnaliser.
- Effets de pack rejoués à chaque affichage (`fxEl`, `fxUrl`) ; cachés sur les cartes quand les animations sont coupées
  (`html[data-motion=off]`), car ce sont des SVG animés de l'intérieur.
- `xmAdd` remplace un libellé déjà connu (pas de doublon quand un pack de base a aussi son fichier).
- Curseur : anneau au survol des boutons et au clic.
- `tk-v40`, « Quoi de neuf » (`NEWV` 2026-12-02b) : Wave, cadeaux, cartes de profil.

## Dessins (agents, brief `side-session-notes/.../BRIEF_ART_V4.md`)
Cartes de profil des 26 packs et effets scénarisés en 3 actes, outils `tools/v4kit_[a-e].py`.
UHQ (métal brossé), Pole Position → « Grand Prix de nuit » (karting), Rétrofuturisme (CRT, bakélite), RL DROP en vraie 3D
(Blender 5.3 : `tools/blender/rl_crates.py`, `rl_strips.py`, rendus WebP dans `packs/rl-drop/`).
Packs de base avec leur propre fichier : sakura-garden, kawaii-cat, christmas-magic, frozen-aurora.

## Retouches du 3 décembre (demande du propriétaire)
- Nouveau logo de l'appli (choix « H3 » du propriétaire) : 3 barres de son qui deviennent une vague qui s'enroule, gris sur noir.
  Toutes les icônes sont générées par `tools/make_icons.py`. Le badge Wave reprend le même dessin en dégradé bleu (`WAVE_SVG`).
- Compteur rouge des notifications : n'est plus coupé (`#header-bell{overflow:visible}`).
- Anciens cosmétiques Premium retirés (bandeaux Aurore/Dégradé/Galaxie/Holographique, décorations Chat noir/Lune/Auréole,
  cadre Roses, effets Étoiles/Neige/Aurore/Paillettes, pseudos Dégradé/Brillant/Néon/Or). Seul le set Wave reste.
- Bug corrigé : un cosmétique choisi pendant un enregistrement en cours pouvait être perdu (`cosSave`, `COSV`).

## Reste / limites connues
- Encore sous 8/10 selon les agents : drapeaux Israël/Algérie (décoration, curseur), traînées de plusieurs packs
  (frog-pond, crystal-cavern, jade-dragon, neon-chaos, dark-folklore).
- Quelques textes dans les effets ne sont pas traduits (« P1 », « READY. », « LAP 7/12 »).
- Vérifié dans le navigateur : boîte cadeau (pack, crédits), page Wave, Personnaliser (Just Chill, carte sakura), fenêtre
  « Offrir » sur ordinateur et téléphone. Pas vérifié : paiement Stripe réel d'un cadeau Wave (pas de clés en local).
