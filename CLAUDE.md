# TIKWAVE (ex-Tiksound)

Site de musique (PWA) avec bibliothèque, playlists, effets audio, personnalisation et abonnement Premium. Les titres YouTube, SoundCloud et Spotify ajoutés par la recherche (+) ou par lien sont convertis en MP3 par le serveur comme un son TikTok (`extraire` → `convert_file`, YouTube et Spotify gardés en m4a d'origine sans réencodage, TikTok et SoundCloud en mp3 : le lien lui-même pour YouTube/SoundCloud, le même titre cherché sur YouTube puis SoundCloud pour Spotify) et rejoignent Mes sons avec tous les effets. Choix du propriétaire, en connaissant le risque juridique (voir Limites). L'ancien lecteur intégré (`openProvider`) n'est plus utilisé (`trackProvider` renvoie null) ; « Ajouter un fichier audio » reste en secours si YouTube bloque le serveur. Si YouTube bloque (« not a bot »), le serveur essaie d'autres clients YouTube, puis le même titre nettoyé sur SoundCloud (`clean_title` retire « paroles », « officiel », le nom de la chaîne ; comparaison sans accents ; mp3 copié sans réencodage ; jamais une reprise, une instrumentale / un beat (`other_version`) ni un autre morceau). Cookies : à exporter depuis une fenêtre privée fermée juste après, sinon YouTube les remplace (« cookies are no longer valid » dans les journaux). La vraie solution durable : déposer `cookies.txt` (compte Google secondaire) dans les « Secret Files » de Render ; le serveur le lit tout seul (`/etc/secrets/cookies.txt`, copié dans un dossier modifiable), sans variable à régler. `YTDLP_COOKIES` / `YTDLP_PROXY` restent possibles.

**Reprise par une nouvelle conversation : lire `docs/TIKWAVE_HANDOFF.md` (état, reste à faire), `docs/FEATURE_STATUS.md`, `docs/PACK_CREATION_GUIDE.md` (les dessins sont générés par `tools/decorations.py`), `docs/DESIGN_GUIDELINES.md`, `docs/RELEASE_CALENDAR.md`.**

Le propriétaire n'est pas développeur : il parle français, tutoie, et veut des explications simples sans jargon. Interface en français (au tutoiement) et en anglais.

**Nom : TikWave. Domaine : https://tikwave.fr** (acheté chez Gandi le 26/11/2026, DNS chez Gandi, branché sur Render, certificat valide). L'ancien nom était Tiksound, ancienne adresse https://tiksound-cqj3.onrender.com (toujours active, même serveur). Un premier brouillon disait « Tikwav / tikwav.fr » : ce domaine n'est enregistré par personne, ne pas l'utiliser.

## Fichiers

| Fichier | Rôle |
|---|---|
| `server.py` | Toute l'API Flask : comptes, extraction audio (yt-dlp + ffmpeg), recherche, Spotify, stockage R2, relais `/api/media`, Stripe, social, admin |
| `i18n_server.py` | Traductions anglaises du serveur (messages d'erreur, e-mails, aperçus de liens) et choix de la langue d'une requête |
| `index.html` | Toute l'appli front en un seul fichier (HTML + CSS + JS, ~380 Ko) |
| `lang-en.js` | Traductions anglaises de l'appli (chargé seulement pour les visiteurs en anglais) |
| `sw.js` | Service worker (cache `tk-vN` : augmenter N à chaque livraison d'`index.html` ou de `lang-en.js`, avec `?v=N` dans `index.html`, et mettre à jour `tests/test_icons.py`). Actuellement `tk-v41`. Le `SHELL` (page, manifest, `lang-en.js?v=N`, icônes) est gardé dès l'installation : l'appli s'ouvre hors ligne après une seule visite |
| `promo.mp4`, `promo-poster.jpg` | Vidéo de présentation de l'accueil (nouveaux visiteurs). Servie par `statique` (morceaux 206, cache long via `?v=N`), jamais gardée par le service worker. La remplacer = changer `?v=` dans `index.html` |
| `manifest.webmanifest`, icônes, favicons | PWA installable (le serveur traduit le manifest en anglais) |
| `conditions.html`, `confidentialite.html`, `signalement.html` + `*.en.html` | Pages légales en français et en anglais (à faire relire) |
| `guide-premium.html`, `PREMIUM.md` | Guide de configuration Stripe / R2 / AdSense |
| `discord/` | Statut Discord via l'extension PreMiD : module prêt, à envoyer à PreMiD (voir `discord/README.md`) |
| `MIGRATION-TIKWAVE.md` | Étapes en ligne du renommage (Render, Stripe, e-mails) et ce que vivent les utilisateurs |
| `Dockerfile`, `Procfile`, `requirements.txt` | Déploiement Render |
| `tests/` | Tests serveur (pytest) et tests de l'appli dans Chrome (Playwright) |
| `docs/superpowers/` | Spec et plan du Premium (historique) |

## Déploiement

- GitHub (`salah1542R76/tiksound`, branche `main`, dépôt PUBLIC : aucun secret dans le code) → Render redéploie automatiquement à chaque push. Base de données Neon (PostgreSQL) via `DATABASE_URL`, fichiers audio sur Cloudflare R2.
- Le `Dockerfile` installe ffmpeg et Deno (YouTube exige un moteur JavaScript pour yt-dlp depuis fin 2025). Gunicorn en 1 processus × 16 fils, délai 150 s, une seule conversion audio à la fois (`_CONVERSIONS`, attente jusqu'à 75 s), moteur JavaScript plafonné (`DENO_V8_FLAGS`) (2 processus dépassaient les 512 Mo de l'offre gratuite pendant un téléchargement YouTube : Render redémarrait la machine).
- `requirements.txt` impose `yt-dlp[default]>=2026.11.23` : YouTube casse les vieilles versions en quelques semaines.

Variables Render : voir `PREMIUM.md` (Stripe, R2, `ADMIN_EMAIL`, `PUBLIC_URL`, AdSense, `CONTACT_EMAIL`). `PUBLIC_URL` doit valoir `https://tikwave.fr` (retour après paiement, aperçus de liens). Facultatives : `SPOTIFY_CLIENT_ID` / `SPOTIFY_CLIENT_SECRET`, `YTDLP_COOKIES` / `YTDLP_PROXY`, `R2_AUTO_CORS=0`, `YT_BLOCK_S`, e-mails (`RESEND_API_KEY` ou Brevo ou SMTP, `MAIL_FROM`). Webhook Stripe : `https://tikwave.fr/api/stripe/webhook`.

Le compte Stripe est partagé avec un autre projet du propriétaire : ne jamais toucher à un webhook, un produit ou un domaine d'e-mail qui n'est pas celui de TikWave (webhook « tiksound », produit Premium), ni au nom ou à la marque du compte sans son accord. Le produit « token » du compte n'est pas utilisé par ce code.

## Tests

Lancer chaque groupe séparément (les tests Chrome dans leur propre processus) :

```
python3 -m pytest tests -q --ignore=tests/e2e_front.py --ignore=tests/e2e_v2.py   # serveur (230)
python3 -m pytest tests/e2e_front.py -q                                           # appli (53)
python3 -m pytest tests/e2e_v2.py -q                                              # appli (256)
```

Dépendances : `pip install -r requirements.txt pytest playwright pillow opencv-python-headless numpy` puis `playwright install chromium` (ou `CHROME_BIN` vers un Chrome installé). Sous Windows : `PYTHONUTF8=1`. `tests/_shims.py` simule sqlalchemy et yt_dlp s'ils manquent : aucun test ne touche Internet. Les navigateurs de test sont en `fr-FR` par défaut (`tests/e2e_front.py`). Méthode : test qui échoue d'abord, puis correction, puis les trois groupes au vert avant de livrer.

## Fonctionnement à connaître

- **Audio** : deux lecteurs `<audio>`. `au1` est simple. `au2` passe par Web Audio (égaliseur, distorsion, réverbe, compresseur). `au` désigne celui en cours, `pickEl()` choisit, et `reroute()` change de lecteur en gardant la position et la vitesse.
- **Écran éteint** (`visibilitychange`) : les effets continuent sur `au2` (le moteur reste allumé). Si le système coupe le moteur (`statechange` hors `running`, iPhone surtout), `fxCut` repasse sur `au1` au même endroit et `fxBack` remet les effets au retour.
- **Téléchargement de playlist en fond** : `dlAll` garde la file dans `S.dlq` (retirée son par son) et demande au serveur de préparer toute la file (`POST /api/prefetch`, 50 sons max, ordre inverse). Un fil du serveur (`_pf_worker`) convertit chaque son avec `extraire` et le range sur R2, même appli fermée : au retour, `/api/extract` le trouve prêt. Seulement en stockage en ligne. `dlResume` reprend la file au démarrage et au retour au premier plan ; une file arrêtée par « Arrêter » n'est pas reprise. Sur iPhone, rien ne tourne dans la page appli fermée : seul le serveur avance.
- **Effets sur les sons en ligne** : si R2 refuse la lecture directe (CORS), le son passe par `GET /api/media/<clé>`. Les gardes `REROUTEN` / `LOADN` évitent que deux changements rapides se marchent dessus.
- **Import Spotify** : `/api/spotify` lit la playlist (lien normal, `intl-xx`, lien court `spotify.link` via `resolve_short`, ou `spotify:playlist:…`). Dans la fenêtre de vérification, chaque titre déjà dans la bibliothèque est repris tel quel, les autres sont sur « Trouver automatiquement » : le lien Spotify du titre est ajouté et converti par le serveur (même titre sur YouTube puis SoundCloud), et `saveSpotifyImport` lance tout de suite `dlAll` (préparation en fond par le serveur). « Chercher des alternatives » propose aussi des liens YouTube / SoundCloud.
- **Réglages sociaux** : Profil → Réglages et données (`socialPrefsHTML`) : qui peut m'envoyer une demande d'ami (`friend_policy`), notifications coupées (`notif_off`), renvoyés seulement à la personne elle-même par `/api/auth/me`.
- **Récompenses** : `reward(icône, titre, texte)` (carte animée + confettis, coupée en mouvement réduit) pour une quête récupérée, un pack acheté, un nouveau badge.
- **Recherche** : le moteur classe les résultats par titre, artiste et version et affiche les publications TIKWAVE. L’import Spotify lit d’abord la page publique d’intégration (`read_embed`, aucune clé, playlists publiques, ~100 titres max) ; l’API officielle sert si les clés sont configurées et le compte Spotify connecté. Les correspondances sont présentées à vérifier.
- **Boutique** : les 3 thèmes d’hiver (Christmas Wave, Frozen Night, Aurora Winter, scènes SVG animées dans `SHOP_SCENES`) sont inclus avec Premium (`theme_shop.py`), plus aucun achat à l’unité.
- **Calendrier des packs** (`christmas_shop.py`) : chaque pack sort un lundi à 00:00 heure de Paris (`RELEASES`, table `pack_releases` modifiable par l'admin, `live_packs`, `hidden`). Avant, il n'est ni montré, ni achetable, ni téléchargeable. Les nouveaux packs gardent leurs dessins et libellés dans `packs/<id>.js` (généré par `tools/pack_<id>.py`, appelle `xmAdd`), servi par `/packs/<id>.js` seulement après la sortie et chargé seulement s'il sert (boutique, Personnaliser, ou un profil affiché qui porte un objet du pack : `cosOf` → `xmNeed`, préfixes `XM_PFX`). Les 22 packs hebdomadaires (dont RL DROP aux 3 caisses rares, Mare enchantée, Rétrofuturisme, Grotte de cristal, Dragon de jade, Chaos néon) sont tous en vente ; dessins v3 selon `docs/PACK_QUALITY_BRIEF.md` (amas riche en haut du cadre, rien de répétitif d'un pack à l'autre, curseurs soignés). Traînées de pack : options `orient` (l'image suit la souris : traces de pneus, sillage), `seq`, `blend`, `alpha`, `shrink` ; au clic, une gerbe de la traînée choisie part autour du curseur. Boutique : barre des collections (`.dc-nav`), cartes de pack en éventail, fond = bandeau flouté, `content-visibility:auto` sur les cartes (téléphone). Page admin : Profil → « Sorties des packs » (`/api/admin/packs`). Le service worker garde ces fichiers : après avoir modifié un pack déjà sorti, augmenter `tk-vN`.
- **Boutique à crédits** (`christmas_shop.py`, panier dans l'en-tête) : collections Noël (limitée), Sakura et Chaton kawaii (toute l'année), `COLLECTIONS`, `PACK_PRICES`, préfixes `xm-`/`sk-`/`ch-`. Thèmes `sakura` / `chaton` achetés avec des crédits (`theme_shop.BOUGHT`, `user_themes`), les 3 thèmes d'hiver restent inclus avec Premium. Affichage façon Discord (`xmShopHTML`, `xmPackCard`, `xmItemCard`, `themeMock` = maquette réelle de l'appli aux couleurs du thème). Cosmétiques Wave : seulement le set exclusif Wave (`wave-cos.css` : décoration, cadre, effet « Just Chill », style de pseudo) ; les anciens (Aurore, Dégradé, Galaxie, Chat noir, Roses, Paillettes, Néon, Or…) sont retirés le 3 déc. 2026 à la demande du propriétaire, plus aucun bandeau (ni Wave ni pack, retirés partout le 3 déc. 2026 : la carte de profil du pack les remplace) ; anciens curseurs (étoile, cœur, anneau, flèche, lune, note, diamant, éclair, croix) et traînées (étincelles, étoiles, fleurs, flammes, éclairs, cœurs, notes, bulles) gratuits, plus ceux des packs. 10 quêtes (3 longues à 150 crédits).
- **Collection de Noël** (`christmas_shop.py`) : objets achetés avec des crédits (colonne `users.credits`, journal `credit_tx`, objets `user_items`), achat tout-ou-rien dans une transaction. 2 packs à 500 crédits + 12 objets (bandeau, cadre, effet, style du pseudo, badge, valeurs `xm-…`, liste `XM` dans `index.html` + règles CSS). En vente du `XMAS_START` au `XMAS_END` (variables Render, défaut 2026-12-01 → 2027-01-07, heure de Paris), gardés pour toujours, portables sans Premium, jamais offerts par Premium. L'admin peut donner des crédits (`POST /api/admin/credits`). Décorations d'avatar (`frame`), cadres de profil (`pframe`) et bandeaux de Noël : SVG animés (animations CSS dans le SVG, coupées en mouvement réduit), CSS `.fr-*`, `.pfr.pf-*`, `.bn-xm-*`. Curseurs (`cur:xm-*`) et traînées (`trail:xm-*`) de Noël : vendus aussi, acceptés par `clean_ui` seulement s'ils sont achetés. Thème d'hiver équipé = vraie scène plein écran (`SHOP_BG`, `shopBg`) + neige de vrais flocons. Badges : chacun peut cacher les siens (`cos.hb`, gratuit, `toggleBadge`).
- **Quêtes de la semaine** (`quests.py`) : 7 quêtes × 100 crédits, remise à zéro le lundi 00:00 heure de Paris (heure d'été calculée sans tzdata). L'écoute arrive par `POST /api/quests/beat` (une minute au plus toutes les 50 s, 120 min/jour) ; j'aime, publications et playlists publiques sont lus dans la base. Réclamation unique (`quest_claims`).
- **Badges** (`user_badges` dans `server.py`, `BADGES` dans `index.html`) : calculés par le serveur, plus aucun badge émoji ; emblèmes SVG en couleur (`BADGES[k][1]` est une fonction qui reçoit le métal du palier, `BMETAL`). Bêta-testeur = compte créé avant `BETA_UNTIL` (défaut 2027-03-01, gardé pour toujours), Soutien (abonné Stripe), Noël 2026 (un objet de Noël). Badges à paliers bronze / argent / or (`TIERS`, `badge_tiers`, champ `tiers` du profil, `BTIER` dans l'appli) : Mélomane (10 / 50 / 200 h d'écoute), Créateur (1 / 10 / 50 sons publiés), Aventurier (7 / 30 / 100 quêtes), Collectionneur (5 / 15 / 30 objets). Ordre choisi par la personne (`cos.bo`, `order_badges`, flèches dans Personnaliser). Nouveau badge ou palier : animation `reward` au retour (`badgeCheck`, `localStorage` `tkbadges:<id>`). Ajouter un badge = `user_badges` + `BADGES` + traduction.
- **Explorer** : les sons publiés (`/api/posts`) sont relus à chaque visite ; `POSTS_GEN` jette les réponses arrivées après une remise à zéro ; « Voir » après une publication amène le son à l'écran (`POSTS_FOCUS`). Le flux des playlists est rafraîchi s'il a plus d'une minute.
- **Recommandations** : `POST /api/recs` reçoit les artistes / mots les plus présents de la bibliothèque (`recSeeds`) et les liens à exclure, classe les sons publiés (artiste exact +3, artiste dans le titre +2, mot du titre +1, puis j'aime) et renvoie des playlists publiques proches (page 0). Bibliothèque vide = tendances (`mode: "trend"`). Rien n'est enregistré, jamais d'e-mail (`post_json`, `pl_summary`). Explorer affiche « Suggestions pour toi » (`#recs`, cache 5 min). **Radio** (menu du lecteur, `S.player.radio`, désactivée par défaut) : à la fin de la file, `radioMore` ajoute 5 sons proches (écoutés en passant, `tmp`) et passe avant « répéter la file ».
- **Quoi de neuf ?** : liste `NEWS` dans `index.html` (seulement ce qui est vraiment en ligne, texte simple traduit). Montrée une fois aux habitués quand `NEWV` dépasse la valeur gardée (`localStorage` `tknew`), jamais par-dessus un lien direct ni à un nouveau visiteur (lui voit `welcome`), et toujours dans Profil > Réglages et données. Ajouter une nouveauté = une ligne dans `NEWS` + augmenter `NEWV` + traduction.
- **Synchro de la bibliothèque** : après un envoi, l'appli prend comme base ce que le serveur a vraiment gardé (`data` de la réponse), pas ce qu'elle a envoyé, sinon un son refusé passerait pour une suppression. Playlists limitées à 1500 sons des deux côtés (`plUrls`).
- **Paiement** : Stripe.js (`js.stripe.com`) ne se charge qu'au premier paiement lancé (`loadStripe`) ; un échec (hors ligne, bloqueur) laisse réessayer.
- **Sons d'interface** : `sfx(nom)` synthétise de petits sons (aucun fichier), un au plus toutes les 70 ms, comptés à partir du son joué (créer la carte son peut prendre ~100 ms au premier).
- **Premium visible** : les listes (Explorer, recherche, sons publiés) renvoient `premium` et la décoration d'avatar (`list_badge` dans `server.py`, jamais l'e-mail). L'appli met une lueur dorée (`.av.prem`) et le badge « Premium », seulement quand l'abonnement est actif sur le serveur (`PAYWALL`).
- **Cosmétiques Wave** (ex-Premium) : listes `COS_*` dans `server.py` et `COSB/COSF/COSE/COSN/COSG` dans `index.html` (+ règles CSS `bn-`, `fr-`, `pfx-`, `nf-`). Ajouter une décoration = les trois endroits + sa traduction.
- **Statut Discord** : `npExpose()` écrit ce qui joue sur `<html data-np-title|artist|cover|state|start|end>` ; le module PreMiD de `discord/premid/` le lit. Impossible sur téléphone.
- **Téléphones** : champs de saisie à 16 px minimum sur mobile (sinon Safari iPhone zoome), `<meta name="color-scheme" content="dark light">` (pas de mode sombre forcé Samsung / Chrome), manifest avec `id`.
- **Sélection multiple** : appui long ou bouton ☑ (`SEL`, `selStart`, `selEnd`).
- **Menus** : `openSh` / `closeSh` avec des minuteurs `SHT`.
- **Wave 2,99 €/mois** (ex-Premium, Stripe ; les identifiants du code gardent « premium ») : sans pub, hors ligne, presets, thèmes, cosmétiques.
- **Crédits Wave et cadeaux** (`gifts.py`) : 1 000 crédits par facture Stripe payée (`stripe_grant`, webhook `invoice.paid`, une fois par facture via `wave_grants`) ; Wave offert (clé ou cadeau) : 1 000 par période de 30 jours depuis `users.wave_anchor`, versés par `wave_tick` (appelé par `/api/auth/me`). Cadeaux (`gifts`) : objet, pack ou crédits (50–2000, 3000/jour, 12 envois/h) payés en crédits, débit conditionnel dans une transaction ; refus = remboursé ; objet acheté entre-temps = remboursé (`void`). Offrir Wave 1/3/12 mois = paiement Stripe unique (`stripe_create_wave_checkout`, `mode=payment`, jamais d'abonnement), le webhook `checkout.session.completed` (`metadata.kind=wave_gift`) crée le cadeau, l'ouvrir prolonge `gift_until`. Appli : bouton « Offrir » (`openGift`), boîte cadeau animée (`giftCheck`, `giftOpen`), « Mes cadeaux » (`openGiftHistory`), page Wave (`premHTML`, `/api/wave`). Notifications `gift`, `gift_thanks`, `wave_credits`.
- **Cartes de profil** (`pcard:<v>`) : remplacent les bandeaux tout faits (plus vendus). `christmas_shop.LEGACY_BANNERS` : qui avait le bandeau le garde et reçoit la carte (`_expand`). Rendu `<div class="pcd pcd-<v>">` derrière la carte (`profCard`, `.pbox.hpc`). Effets de pack rejoués à chaque affichage (`fxEl`, copie blob du SVG). Images de pack : `/packs/<id>/<nom>.webp` (servies après la sortie).

## Français / English

- Langue : choix enregistré (`localStorage` `tklang` + cookie `tk_lang`), sinon celle du téléphone ou du navigateur (français, ou anglais pour toute autre langue). Réglage dans Profil → « Langue ».
- **Appli** : la phrase française est la clé. Tout texte visible passe par la fonction `_t` (cases `{0}`, `{1}` pour les valeurs) ; sa traduction va dans `lang-en.js`. Le texte écrit directement dans la page est traduit au chargement (`translatePage`) ; un bloc avec gras ou lien porte `data-th`. `plural()` gère « son / sound ». Dates et tris suivent `LOC`.
- **Serveur** : `err("Phrase")` et `T("Phrase {x}", x=…)` traduisent selon l'en-tête `X-Lang` (envoyé par `api()`), le cookie `tk_lang` ou `Accept-Language`. Toute nouvelle phrase va dans `i18n_server.EN`.
- Les tests `test_every_server_message_has_a_translation`, `test_every_translated_app_string_is_in_the_dictionary` et `test_no_french_is_left_on_any_english_screen` attrapent un oubli.

## Ne pas renommer (sinon perte de données ou déconnexion)

- la clé `localStorage` `"tiksound"` (toute la bibliothèque) et la base `indexedDB.open("tiksound")` (sons hors ligne) ;
- l'import de sauvegarde : il accepte `"tiksound"` (ancien) et `"tikwave"` (nouveau) ;
- le fichier secret par défaut `.tiksound_secret`, la base locale `tiksound.db`, le cookie de session `tk_sess`, l'en-tête `X-Tiksound` (le service worker s'en sert pour savoir quoi garder) ;
- les clés d'accès déjà données (`TKS-…`) restent valables ; les nouvelles commencent par `TKW-` ;
- le bucket R2 `tiksound`, le dépôt GitHub, le service Render et les variables d'environnement existantes.

Les données du navigateur sont rangées par adresse : sur tikwave.fr, un visiteur repart d'une bibliothèque vide (son compte resynchronise titres et playlists, les sons hors ligne sont à retélécharger) et doit se reconnecter. Sur l'ancienne adresse, un bandeau (`#moved`, `showMoved`) explique comment exporter sa sauvegarde et l'importer sur tikwave.fr. Ne pas rediriger l'ancienne adresse tant que les gens n'ont pas eu le temps de le faire.

`MAIL_FROM` par défaut : `TikWave <no-reply@tikwave.fr>`. Pour envoyer depuis tikwave.fr, le domaine doit d'abord être vérifié chez Resend ou Brevo (lignes DNS à ajouter chez Gandi).

## Limites connues

- Le comportement réel en arrière-plan sur iPhone et Android n'a été vérifié qu'en émulation.
- YouTube peut bloquer Render (« confirm you're not a bot ») : il faut alors `YTDLP_COOKIES` ou `YTDLP_PROXY`.
- Télécharger depuis YouTube, SoundCloud, Spotify ou TikTok va contre leurs conditions et comporte un risque juridique. AdSense et PreMiD peuvent refuser le site pour cette raison. Le nom « TikWave » ressemble à « TikTok » : risque de marque à vérifier (INPI, EUIPO).
- Les traductions anglaises ont été écrites d'un coup : à faire relire.
- Fonctions évoquées mais pas faites : commentaires, messages privés, playlists collaboratives, récap annuel, suggestions d'amis.
- **Social** (`social.py`) : suivre, amis (demande / accepter / refuser / retirer), blocage, notifications (cloche `#header-bell`), filtre Explorer « Abonnements ». Tout vérifié côté serveur.
