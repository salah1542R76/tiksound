# TikWave · préparation de la version 52

Le ZIP Claude Code `tikwave-site-2026-12-13.zip` correspond aux 178 fichiers de `a7d09d079184a315181462d50dfce9bcff7d5048` aux fins de ligne près. La branche locale `codex/tikwave-release-51` part de ce commit. La production vérifiée le 13 décembre 2026 servait encore `tk-v50`, avec la réponse de santé et le paywall actifs.

## Ce qui change

- Accueil et Ajouter ont été retravaillés autour de la recherche et de l’import. La navigation, la bibliothèque, les profils et les effets audio restent ceux de l’application.
- Les liens collés dans la recherche ou reçus par partage sont reconnus avant la recherche de texte. Les liens de collection Spotify, Deezer et Apple Music ouvrent la vérification des titres. Les échecs restent accessibles pour une nouvelle tentative.
- La reconnaissance couvre notamment les liens régionaux et URI Spotify, les liens TikTok partagés et intégrés, les liens courts SoundCloud, les Shorts YouTube et les titres Apple Music partagés depuis un album. Les correspondances automatiques contrôlent le titre, la version, l’artiste et la durée quand ils sont disponibles.
- Un incident temporaire du service de métadonnées YouTube ou SoundCloud ne bloque plus à lui seul un lien public. Un refus d’accès reste un échec. Le catalogue Spotify donne des métadonnées. Le lecteur a besoin d’une source audio disponible et compatible.
- La préparation en ligne accepte les files mixtes, avec le plafond existant de 50 éléments par requête. Le serveur revérifie le cache après l’attente d’un autre traitement. Les fichiers de remplacement ont des clés de cache distinctes des originaux. Les fichiers locaux sont lus dans le répertoire où FFmpeg les a écrits.
- La page d’accueil générique bénéficie de la compression gzip et d’une validation ETag par variante. La recherche d’une copie TikWave évite les appels inutiles aux catalogues externes.
- Les 25 décorations d’avatar ont été rendues sous Blender en WebP transparent, avec la platine de l’accueil. Les 25 cartes de profil intègrent aussi une scène et chaque pack a son ornement pour les bordures, les effets de profil et les traînées compatibles. Ces 75 rendus transparents conservent le dessin et les animations de base. Le bouton « Voir le pack » affiche le détail des objets. L’interrupteur « Décorations 3D » dans Personnalisation → Interface permet de retrouver le style d’origine et suit la synchronisation du compte. Les couleurs choisies s’appliquent aussi aux boutons de la page d’accueil et de conversion. Les cadres d’origine restent visibles si le WebP manque. La boutique conserve le calendrier, les prix et les objets possédés. Les visuels futurs apparaissent dans la planche de contrôle locale uniquement avant leur sortie.
- Les effets restent derrière le pseudo et l’avatar. Quand le catalogue arrive pendant la saisie de la bio ou de l’humeur, il conserve le texte, la sélection et le clavier.
- Aucun changement de schéma, d’offre Render, de domaine, de configuration Stripe ou de droits d’abonnement.

## Vérification depuis le ZIP

Utiliser Python 3.12 et un dossier de travail vide. En PowerShell, depuis le dossier contenant `server.py` et sans variables de production dans la session, exécuter les commandes suivantes.

```powershell
py -3.12 -m venv .venv
$python = ".\.venv\Scripts\python.exe"
$env:PYTHONUTF8 = "1"
& $python -m pip install -r requirements.txt pytest pytest-xdist playwright pillow numpy opencv-python-headless imageio-ffmpeg
& $python -m playwright install chromium
& $python tools/check_release.py --smoke
& $python tools/check_release.py --jobs 3 --shots ..\apercus
```

Le lanceur choisit Chrome installé ou Chromium. On peut indiquer son chemin avec `CHROME_BIN`. Chaque suite Chrome s’exécute dans son propre processus. Pour démarrer une instance locale, utiliser `python -m flask --app server run --host 127.0.0.1` avec l’environnement virtuel actif. Le serveur local requiert FFmpeg dans le PATH pour de vraies conversions. L’image Docker existante inclut FFmpeg et Deno. Le test d’intégration peut aussi utiliser le binaire fourni par imageio-ffmpeg.

Pour reproduire les rendus, depuis la racine, lancer `blender -b -t 6 --python-exit-code 1 -P tools/blender/collection.py` puis `blender -b -t 6 --python-exit-code 1 -P tools/blender/profile_sets.py`. Blender 5.3 a servi aux rendus. Pour limiter le calcul à une édition, ajouter par exemple `-- lunar-dream`. Si une image déjà livrée est remplacée, changer également son numéro de cache dans `index.html`.

## Ce que les contrôles démontrent

La validation locale couvre le serveur et Chrome, y compris les écrans de 320, 390, 720, 857 et 1280 pixels, les 25 cartes et cadres, la personnalisation, les playlists, le lecteur, les effets cumulés, la boutique et les paiements simulés. Le test audio de bout en bout utilise un WAV de test fourni par HTTP local à la place du média externe. Il passe par yt-dlp, FFmpeg, les routes Flask, IndexedDB et Web Audio dans Chrome. Les métadonnées de liens publics TikTok, SoundCloud, YouTube, Spotify, Deezer et Apple Music ont aussi été lues en ligne sur cette machine.

Les résultats ne garantissent pas la disponibilité de chaque morceau depuis Render. Une playlist publique peut ne livrer qu’une partie de son contenu. Les comptes privés, l’OAuth réel, les paiements réels, la base Neon et le stockage R2 de production ne sont pas utilisés par les tests. La lecture en arrière-plan sur appareils physiques reste à contrôler. Les captures Chrome vérifient les dimensions, pas les contraintes matérielles d’iOS et Android.

## Mise en ligne sur le service existant

1. Vérifier la révision actuelle de `main` et du service Render `tiksound`. Si elle a changé, intégrer les modifications récentes et relancer les tests. Noter le dernier déploiement sain et vérifier la disponibilité de la sauvegarde Neon.
2. Conserver les secrets de session, Neon, R2, Stripe et les paramètres du service. L’URL publique est `https://tikwave.fr`. Pour l’accès Spotify connecté, vérifier la présence de `SPOTIFY_CLIENT_ID` et `SPOTIFY_CLIENT_SECRET` et la correspondance exacte du retour `https://tikwave.fr/api/spotify/callback`. Les valeurs restent dans le gestionnaire de secrets.
3. Quand la publication est décidée, intégrer le commit validé à `main` sur le dépôt existant et suivre le déploiement Render. Aucune nouvelle offre ni nouveau service ne sont nécessaires.
4. Vérifier `/api/health`, le cache `tk-v52` dans `/sw.js`, les imports de contenus autorisés, la lecture et les effets, une playlist mixte, les achats déjà acquis et une réouverture hors ligne. Surveiller les erreurs 4xx/5xx ainsi que la mémoire pendant une conversion.
5. En cas de régression, restaurer le dernier déploiement sain sur le même service, puis annuler le commit concerné dans Git. Conserver la base, R2 et les réglages Stripe.
