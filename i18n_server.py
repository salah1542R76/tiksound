"""Français / English côté serveur.

La phrase française est la clé : T("Phrase") la renvoie telle quelle en français, ou sa traduction en anglais.
Les parties variables s'écrivent {nom} et se passent en arguments : T("Patiente {s} s ...", s=wait).
Toute nouvelle phrase passée à err() ou T() doit être ajoutée ici (tests/test_i18n.py le vérifie).
"""
from flask import has_request_context, request

LANGS = ("fr", "en")


def lang():
    """Langue de la requête : ?lang= > en-tête X-Lang (l'appli) > cookie du choix > navigateur. Sans indication : français."""
    if not has_request_context():
        return "fr"
    for v in (request.args.get("lang"), request.headers.get("X-Lang"), request.cookies.get("tk_lang")):
        if v in LANGS:
            return v
    best = next((tag for tag, q in request.accept_languages if q > 0 and tag != "*"), "")
    return "en" if best and not best.lower().startswith("fr") else "fr"


def T(fr, **kw):
    s = EN.get(fr, fr) if lang() == "en" else fr
    return s.format(**kw) if kw else s


EN = {
    "Ce livre d'or est fermé": "This guestbook is closed",
    "Cette playlist n'est pas collaborative": "This playlist isn't collaborative",
    "Cette récompense est réservée à Wave": "This reward is for Wave members",
    "La saison est terminée": "The season is over",
    "Mot introuvable": "Note not found",
    "Palier inconnu": "Unknown tier",
    "Palier pas encore atteint": "Tier not reached yet",
    "Seuls les amis de la personne peuvent ajouter des sons": "Only this person's friends can add sounds",
    "Trop d'ajouts d'un coup, patiente un peu": "Too many additions at once, wait a little",
    "Trop de mots d'un coup, patiente un peu": "Too many notes at once, wait a little",
    "Trop de sons en attente pour cette playlist, réessaie plus tard": "Too many sounds waiting for this playlist, try again later",
    "Tu ne peux pas écrire sur ce profil": "You can't write on this profile",
    "Écris un petit mot": "Write a short note",
    "Ce n'est pas ton commentaire": "This isn't your comment",
    "Ce salon est fermé": "This room is closed",
    "Ce salon est plein": "This room is full",
    "Cet événement est terminé": "This event is over",
    "Choisis un de tes sons publiés": "Pick one of your published sounds",
    "Commentaire introuvable": "Comment not found",
    "Déjà récupéré": "Already claimed",
    "Impossible de lire ce lien. Vérifie qu'il est public.": "Couldn't read this link. Check that it's public.",
    "Publication introuvable": "Post not found",
    "Réaction inconnue": "Unknown reaction",
    "Réessaie dans un instant": "Try again in a moment",
    "Seul l'hôte choisit la musique": "Only the host picks the music",
    "Trop de commentaires d'un coup, patiente un peu": "Too many comments at once, wait a little",
    "Trop de messages d'un coup, patiente un peu": "Too many messages at once, wait a little",
    "Trop de salons créés, patiente un peu": "Too many rooms created, wait a little",
    "Tu as déjà tous les objets en vente !": "You already own every item on sale!",
    "Tu ne peux pas commenter ce son": "You can't comment on this sound",
    "Tu ne peux pas réagir à ce son": "You can't react to this sound",
    "Tu ne peux pas t'écrire à toi-même": "You can't message yourself",
    "Vous devez être amis pour vous écrire": "You must be friends to message each other",
    "Écris un commentaire": "Write a comment",
    "Écris un message": "Write a message",
    "Événement introuvable": "Event not found",
    "Bibliothèque invalide": "Invalid library",
    "Cadeau déjà ouvert": "Gift already opened",
    "Cadeau introuvable": "Gift not found",
    "Cadeau invalide": "Invalid gift",
    "Cette personne l'a déjà": "This person already has it",
    "Choisis entre 50 et 2000 crédits": "Choose between 50 and 2000 credits",
    "Durée invalide": "Invalid duration",
    "Impossible d'offrir un cadeau à cette personne": "You can't send a gift to this person",
    "Trop de cadeaux envoyés, réessaie plus tard": "Too many gifts sent, try again later",
    "Tu as déjà offert beaucoup de crédits aujourd'hui": "You've already given a lot of credits today",
    "Tu ne peux pas t'offrir un cadeau à toi-même": "You can't send a gift to yourself",
    "Un cadeau Wave ne peut pas être refusé": "A Wave gift can't be declined",
    "Un cadeau identique l'attend déjà": "The same gift is already waiting for them",
    "Tu ne peux pas te suivre toi-même": "You can't follow yourself",
    "Action impossible avec ce compte": "This action isn't possible with this account",
    "Trop d'actions d'un coup, patiente un peu": "Too many actions at once, please wait a moment",
    "Tu ne peux pas t'ajouter toi-même": "You can't add yourself",
    "Cette personne n'accepte pas de demandes d'amis": "This person doesn't accept friend requests",
    "Trop de demandes d'un coup, patiente un peu": "Too many requests at once, please wait a moment",
    "Écoute 1 heure de musique": "Listen to 1 hour of music",
    "Écoute 25 sons différents": "Listen to 25 different sounds",
    "Écoute de la musique 5 jours différents": "Listen to music on 5 different days",
    "Écoute 30 minutes de musique": "Listen to 30 minutes of music",
    "Écoute 10 sons différents": "Listen to 10 different sounds",
    "Écoute de la musique 3 jours différents": "Listen to music on 3 different days",
    "Écoute 10 minutes avec un effet (Bass boost, Slowed…)": "Listen for 10 minutes with an effect (Bass boost, Slowed…)",
    "Aime 3 sons publiés dans Explorer": "Like 3 sounds published in Explore",
    "Publie un son": "Publish a sound",
    "Partage ou mets à jour une playlist publique": "Share or update a public playlist",
    "Quête introuvable": "Quest not found",
    "Récompense déjà récupérée": "Reward already claimed",
    "Cette quête n'est pas encore finie": "This quest is not finished yet",
    "La collection de Noël n'est plus en vente": "The Christmas Collection is no longer on sale",
    "Objet introuvable": "Item not found",
    "Nombre de codes invalide": "Invalid number of codes",
    "Pack introuvable": "Pack not found",
    "Choisis un lundi": "Pick a Monday",
    "Tu as déjà cet objet": "You already own this item",
    "Pas assez de crédits": "Not enough credits",
    "Utilisateur ou montant invalide": "Invalid user or amount",
    "L’import Spotify doit être configuré sur le serveur": "Spotify import needs to be configured on the server",
    "Connecte ton compte Spotify pour importer cette playlist": "Connect your Spotify account to import this playlist",
    "Spotify ne donne pas accès à ce contenu avec ce compte": "Spotify does not provide access to this content for this account",

    "Confirme que tu as le droit de modifier et publier ce son": "Confirm that you have permission to edit and publish this track",
    "Pour publier un son modifié, ajoute d’abord une source audio autorisée au stockage en ligne": "To publish an edited track, first add an authorized audio source to online storage",

    "Trop de demandes, réessaie dans un instant": "Too many requests. Try again shortly.",
    "Lien musical invalide": "Invalid music link",
    "Ce morceau est indisponible ou privé": "This track is unavailable or private",
    "La source ne répond pas pour le moment": "This source is temporarily unavailable",
    "Utilise le lecteur officiel pour ce morceau": "Use the official player for this track",

    # comptes
    "Non authentifié": "Not signed in",
    "Aucun code en attente. Demande un nouveau code.": "No pending code. Ask for a new one.",
    "Ce code a expiré. Demande un nouveau code.": "This code has expired. Ask for a new one.",
    "Trop d'essais. Demande un nouveau code.": "Too many attempts. Ask for a new code.",
    "Code incorrect ({n} essais restants)": "Incorrect code ({n} tries left)",
    "Code incorrect (1 essai restant)": "Incorrect code (1 try left)",
    "3 à 24 caractères : lettres, chiffres, _ ou -": "3 to 24 characters: letters, numbers, _ or -",
    "Ce pseudo est réservé": "This username is reserved",
    "Ce pseudo est déjà pris": "This username is already taken",
    "Adresse email invalide": "Invalid email address",
    "Mot de passe trop court (8 caractères minimum)": "Password too short (8 characters minimum)",
    "Mot de passe trop long": "Password too long",
    "Un compte existe déjà avec cet email": "An account already exists with this email",
    "Patiente {s} s avant de redemander un code": "Wait {s} s before asking for another code",
    "Trop de tentatives, réessaie plus tard": "Too many attempts, try again later",
    "L'envoi d'email n'est pas configuré sur le serveur (ajoute BREVO_API_KEY ou RESEND_API_KEY et MAIL_FROM).":
        "Email sending isn't set up on the server (add BREVO_API_KEY or RESEND_API_KEY and MAIL_FROM).",
    "Impossible d'envoyer l'email de vérification. Réessaie plus tard.": "Couldn't send the verification email. Try again later.",
    "Ce pseudo vient d'être pris. Recommence l'inscription avec un autre pseudo.":
        "This username was just taken. Sign up again with another one.",
    "Ce pseudo ou cet email vient d'être utilisé. Recommence.": "This username or email was just used. Please start over.",
    "Aucune inscription en attente pour cet email. Recommence l'inscription.": "No pending sign-up for this email. Please sign up again.",
    "Trop de demandes, réessaie plus tard": "Too many requests, try again later",
    "Impossible d'envoyer l'email. Réessaie plus tard.": "Couldn't send the email. Try again later.",
    "Trop de tentatives. Réessaie dans quelques minutes.": "Too many attempts. Try again in a few minutes.",
    "Ton compte n'est pas encore vérifié. Entre le code reçu par email.": "Your account isn't verified yet. Enter the code we emailed you.",
    "Email ou mot de passe incorrect": "Wrong email or password",
    "Compte introuvable": "Account not found",
    "Utilisateur introuvable": "User not found",
    "Couleur invalide": "Invalid color",
    "Avatar invalide": "Invalid avatar",
    "Les cosmétiques sont réservés à Wave": "Cosmetics are for Wave members only",
    "Les thèmes de la boutique sont réservés à Wave": "Theme shop themes are for Wave members only",
    "Image invalide ou trop lourde": "Invalid image, or too large",
    "Les GIF animés sont réservés à Wave": "Animated GIFs are for Wave members only",
    "Mot de passe incorrect": "Wrong password",
    "Impossible de résilier ton abonnement pour le moment : ton compte n'a pas été supprimé. Réessaie dans un instant.":
        "We couldn't cancel your subscription right now, so your account was not deleted. Try again in a moment.",
    # playlists, sons, bibliothèque
    "Nom requis": "Name required",
    "Maximum {n} playlists publiques": "Maximum {n} public playlists",
    "Playlist introuvable": "Playlist not found",
    "Interdit": "Not allowed",
    "Son invalide": "Invalid sound",
    "Trop d'actions, patiente un peu": "Too many actions, wait a moment",
    "Son invalide (lien TikTok requis)": "Invalid sound (TikTok link required)",
    "Trop de publications, réessaie plus tard": "Too many posts, try again later",
    "Maximum 1000 sons publiés": "Maximum 1000 published sounds",
    "Introuvable": "Not found",
    "Trop de synchronisations, patiente un peu": "Too many syncs, wait a moment",
    "Bibliothèque modifiée sur un autre appareil": "Library changed on another device",
    "Son TikTok": "TikTok sound",
    # abonnement et clés
    "L'abonnement n'est pas disponible pour le moment": "Subscription isn't available right now",
    "Trop d'essais, réessaie plus tard": "Too many tries, try again later",
    "Tu es administrateur : Wave est déjà actif": "You're an administrator: Wave is already active",
    "Tu as déjà un abonnement : gère-le depuis ton profil": "You already have a subscription: manage it from your profile",
    "Le paiement est momentanément indisponible, réessaie dans un instant": "Payment is temporarily unavailable, try again in a moment",
    "Aucun abonnement à gérer": "No subscription to manage",
    "Le portail est momentanément indisponible, réessaie dans un instant": "The billing portal is temporarily unavailable, try again in a moment",
    "Achat impossible pour le moment, réessaie dans un instant": "Purchase isn't possible right now, try again in a moment",
    "Serveur occupé, réessaie dans un instant": "Server busy, try again in a moment",
    "Webhook non configuré": "Webhook not configured",
    "Signature invalide": "Invalid signature",
    "Évènement illisible": "Unreadable event",
    "Thème introuvable": "Theme not found",
    "Paiement de test indisponible": "Test checkout unavailable",
    "Tu possèdes déjà ce thème": "You already own this theme",
    "Une commande est déjà en cours. Réessaie plus tard.": "An order is already in progress. Please try again later.",
    "Tu dois posséder ce thème pour l’équiper": "You must own this theme to equip it",
    "Traitement impossible": "Couldn't process the event",
    "Réservé à l'administrateur": "Administrator only",
    "Clé introuvable": "Key not found",
    "Clé invalide ou expirée": "Invalid or expired key",
    "Tu as déjà un accès Wave offert": "You already have gifted Wave access",
    "Cette clé a déjà été utilisée le nombre maximum de fois": "This key has already been used the maximum number of times",
    # signalements
    "Trop de signalements envoyés, réessaie plus tard": "Too many reports sent, try again later",
    "Indique le lien du contenu à signaler": "Enter the link to the content you're reporting",
    "Adresse e-mail invalide": "Invalid email address",
    "Statut invalide": "Invalid status",
    "l'adresse de l'éditeur n'est pas encore renseignée.": "the publisher's address hasn't been filled in yet.",
    # recherche et conversion
    "Trop d'imports d'un coup, patiente un peu": "Too many imports at once, wait a moment",
    "Lien Spotify invalide (playlist, album ou titre)": "Invalid Spotify link (playlist, album or track)",
    "Spotify a refusé la lecture de cette playlist (elle doit être publique, pas privée).":
        "Spotify refused to share this playlist (it must be public, not private).",
    "Impossible de lire ce lien Spotify. Vérifie que la playlist est publique.": "Couldn't read this Spotify link. Check that the playlist is public.",
    "Écris au moins 2 lettres": "Type at least 2 letters",
    "Trop de recherches d'un coup, patiente un peu": "Too many searches at once, wait a moment",
    "Trop de conversions d'un coup, patiente un peu": "Too many conversions at once, wait a moment",
    "Lien TikTok invalide": "Invalid TikTok link",
    "Aucune version audio trouvée pour « {titre} ».": "No audio version found for “{titre}”.",
    "Ce son est trop long (plus de 20 min) ou en direct.": "This sound is too long (over 20 min) or is a live stream.",
    "YouTube bloque le serveur en ce moment et ce son est introuvable sur SoundCloud. Essaie un résultat SoundCloud.":
        "YouTube is blocking the server right now and this sound isn't on SoundCloud. Try a SoundCloud result.",
    "Impossible de récupérer ce son pour le moment. Essaie un autre résultat.": "Couldn't get this sound right now. Try another result.",
    "Impossible de récupérer le son. Vérifie que le lien est public.": "Couldn't get the sound. Check that the link is public.",
    "Le stockage en ligne ne répond pas, réessaie dans un instant.": "Online storage isn't responding, try again in a moment.",
    # e-mails
    "{code} est ton code TIKWAVE": "{code} is your TIKWAVE code",
    "Bienvenue": "Welcome",
    "Bienvenue {pseudo}": "Welcome {pseudo}",
    "Voici ton code pour vérifier ton adresse email et activer ton compte TIKWAVE :":
        "Here is your code to verify your email address and activate your TIKWAVE account:",
    "{code} : réinitialise ton mot de passe TIKWAVE": "{code}: reset your TIKWAVE password",
    "Mot de passe oublié ?": "Forgot your password?",
    "Voici ton code pour choisir un nouveau mot de passe :": "Here is your code to choose a new password:",
    "Ce code expire dans {min} minutes. Si tu n'es pas à l'origine de cette demande, ignore simplement cet email.":
        "This code expires in {min} minutes. If you didn't ask for it, just ignore this email.",
    # aperçus de liens partagés
    "Playlist de {n} sons par @{pseudo}. Écoute-la sur TIKWAVE.": "A playlist of {n} sounds by @{pseudo}. Listen on TIKWAVE.",
    "Playlist de 1 son par @{pseudo}. Écoute-la sur TIKWAVE.": "A playlist with 1 sound by @{pseudo}. Listen on TIKWAVE.",
    "@{pseudo} sur TIKWAVE": "@{pseudo} on TIKWAVE",
    "Ses playlists de sons TikTok.": "Their TikTok sound playlists.",
    "TIKWAVE · les sons TikTok, sans la vidéo": "TIKWAVE · TikTok sounds, without the video",
    "Colle un lien TikTok, garde uniquement le son et écoute-le en playlist, écran éteint.":
        "Paste a TikTok link, keep only the sound and play it in a playlist with the screen off.",
}
