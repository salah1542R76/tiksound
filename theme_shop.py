"""Thèmes de la boutique : inclus avec Premium, sans achat à l'unité."""
from flask import jsonify

THEMES = {
    "christmas-wave": "Christmas Wave",
    "frozen-night": "Frozen Night",
    "aurora-winter": "Aurora Winter",
}
# Table des anciennes commandes de test : gardée pour ne rien effacer en base.
DDL = """CREATE TABLE IF NOT EXISTS theme_orders (
    id TEXT PRIMARY KEY, user_id TEXT NOT NULL, theme TEXT NOT NULL,
    state TEXT NOT NULL, created BIGINT NOT NULL, session_id TEXT UNIQUE,
    payment_intent TEXT UNIQUE
)"""
LIVE_ORDER_INDEX = """CREATE UNIQUE INDEX IF NOT EXISTS ux_theme_orders_live
    ON theme_orders (user_id, theme) WHERE state IN ('pending','paid')"""


BOUGHT = {"sakura": "Sakura", "chaton": "Chaton kawaii", "grece": "Grèce antique"}   # achetés avec des crédits, gardés même sans Premium


def theme_access(active, *, premium, owned=()):
    mine = (sorted(THEMES) if premium else []) + [t for t in BOUGHT if t in owned]
    return {"theme_owned": mine, "theme_active": active if active in mine else ""}


def register_theme_shop(app, *, x, body, premium_auth, err, access):
    """access(user, thème) → theme_access de cette personne (Premium et thèmes achetés)."""
    @app.patch("/api/themes/active")
    def theme_equip():
        user, failure = premium_auth()
        if failure:
            return failure
        theme = body().get("theme")
        if not isinstance(theme, str) or (theme and theme not in THEMES and theme not in BOUGHT):
            return err("Thème introuvable", 404)
        if theme and theme not in access(user, theme)["theme_owned"]:
            return err("Les thèmes de la boutique sont réservés à Premium", 403)
        x("UPDATE users SET shop_theme=:t WHERE id=:u", t=theme, u=user.id)
        return jsonify(access(user, theme))
