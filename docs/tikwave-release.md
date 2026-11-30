# Mise à jour TIKWAVE

La version conserve l’application Flask, la base PostgreSQL et le stockage R2. Les nouvelles migrations ajoutent les réglages de publication, les commandes de thèmes et les autorisations Spotify. Le service worker actualise le cache de l’application.

## Lecture et compatibilité

- Les nouveaux liens YouTube et SoundCloud se conservent dans la bibliothèque comme liens de lecture. Le serveur ne les convertit plus en MP3 et n’effectue plus une substitution automatique en cas de restriction.
- Les titres SoundCloud s’ajoutent à la bibliothèque et aux playlists avec les commandes habituelles. Un titre avec une source audio compatible est lu dans TIKWAVE. Pour un lien seul, le lecteur propose la page du titre et l’enchaînement automatique continue au prochain son disponible dans TIKWAVE.
- Un fichier audio autorisé peut être associé aux liens YouTube et Spotify. Il reste sur l’appareil et utilise l’égaliseur et les effets TIKWAVE.
- Les commandes système, la reprise en cas d’interruption et les effets audio s’appliquent à la lecture audio de TIKWAVE. Les lecteurs tiers gardent leurs propres commandes. Vérifier le verrouillage prolongé sur Android et iOS avant de valider la lecture en arrière-plan.
- Le bouton d’annulation interrompt le transfert du navigateur. Une préparation déjà engagée sur le serveur peut finir en arrière-plan. Le serveur limite la concurrence des conversions et nettoie les fichiers temporaires.

## Configuration Render

- Conserver la configuration existante de PostgreSQL, R2, du secret de session et de l’abonnement Premium. Sauvegarder la base avant le déploiement.
- Renseigner `PUBLIC_URL` avec l’adresse HTTPS publique de l’instance.
- `YOUTUBE_DATA_API_KEY` est facultative. Elle permet de vérifier si une vidéo peut être intégrée. Sans clé, le lien officiel reste accessible.
- Configurer `SPOTIFY_CLIENT_ID` et `SPOTIFY_CLIENT_SECRET` pour l’import. Dans Spotify, déclarer exactement l’URL de retour `${PUBLIC_URL}/api/spotify/callback`. L’accès au contenu de la playlist dépend des autorisations du compte Spotify connecté.
- Pour la boutique, suivre la [configuration Stripe de test](theme-shop.md). Le serveur réserve les achats de test aux comptes administrateurs.
- Les variables privées restent côté serveur. Éviter d’ajouter des identifiants dans les fichiers suivis par Git.

## Vérification et retour arrière

1. Après la publication sur Render, vérifier `/api/health`, l’inscription, la lecture d’un fichier stocké sur R2, puis le parcours d’ajout et la synchronisation dans deux sessions.
2. Tester l’import avec une playlist dont le compte Spotify est propriétaire ou collaborateur. Les scores de correspondance aident à la revue, sans représenter une mesure de précision en production.
3. Tester le cycle Stripe en mode test avec un compte administrateur, une reconnexion et un remboursement. Contrôler la réception des événements dans Stripe et la désactivation après remboursement.
4. En cas de régression, sélectionner le déploiement précédent dans Render ou rétablir le commit précédent par un revert Git. Garder les colonnes et tables ajoutées pour permettre un redéploiement ultérieur.
