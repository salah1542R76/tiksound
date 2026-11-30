# Boutique de thèmes TIKWAVE

La collection d’hiver propose six thèmes à 0,99 €. Le thème équipé et les achats de test suivent le même compte sur ordinateur et sur téléphone.

## Configuration Stripe de test

- Utiliser un environnement Stripe de test.
- Renseigner `STRIPE_THEME_TEST_KEY` avec une clé de test Stripe et `PUBLIC_URL` avec l’adresse HTTPS de l’instance de test.
- Créer une destination webhook de test sur `/api/themes/webhook` au format snapshot, puis renseigner `STRIPE_THEME_TEST_WEBHOOK_SECRET`.
- Sélectionner les événements `checkout.session.completed`, `checkout.session.expired`, `checkout.session.async_payment_succeeded`, `checkout.session.async_payment_failed` et `charge.refunded`.
- Connecter le serveur à la base de test et ouvrir la boutique depuis Personnalisation → Thème. Vérifier un achat, une reconnexion au même compte et un remboursement intégral dans Stripe.

Les tables et la colonne de sélection sont créées au démarrage par les migrations additives existantes. Les abonnements utilisent leur configuration Stripe habituelle.

« Actualiser mes achats » recharge les droits du compte. Si Stripe tarde à confirmer un paiement, attendre l’événement et actualiser à nouveau. Un remboursement intégral retire le thème du compte.

Pour désactiver les achats de test, retirer `STRIPE_THEME_TEST_KEY` de l’instance. Les droits déjà enregistrés restent accessibles.
