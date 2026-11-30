# Boutique de thèmes TIKWAVE

La collection d’hiver propose six thèmes, inclus avec Premium. Rien n’est vendu à l’unité : aucune clé Stripe ni aucun webhook propre à la boutique n’est nécessaire.

- Un compte Premium (abonnement, clé d’accès ou administrateur) peut équiper n’importe quel thème. Le thème équipé suit le compte sur ordinateur et sur téléphone (`users.shop_theme`).
- Un compte gratuit voit les thèmes et un bouton « Passer Premium ».
- Quand l’abonnement prend fin, le thème n’est plus appliqué. Il revient si l’abonnement reprend.
- Sans paywall actif (Stripe ou R2 non configurés), tout le monde y a accès, comme pour les autres options Premium.

La table `theme_orders` des anciens achats de test reste en base. Le code ne l’utilise plus.
