"""Thèmes de la boutique : inclus avec Premium, sans achat à l'unité."""
from flask import jsonify

THEMES = {
    "christmas-wave": "Christmas Wave",
    "frozen-night": "Frozen Night",
    "aurora-winter": "Aurora Winter",
    "winter-cabin": "Winter Cabin",
    "cyber-frost": "Cyber Frost",
    "midnight-snow": "Midnight Snow",
}
# Table des anciennes commandes de test : gardée pour ne rien effacer en base.
DDL = """CREATE TABLE IF NOT EXISTS theme_orders (
    id TEXT PRIMARY KEY, user_id TEXT NOT NULL, theme TEXT NOT NULL,
    state TEXT NOT NULL, created BIGINT NOT NULL, session_id TEXT UNIQUE,
    payment_intent TEXT UNIQUE
)"""
LIVE_ORDER_INDEX = """CREATE UNIQUE INDEX IF NOT EXISTS ux_theme_orders_live
    ON theme_orders (user_id, theme) WHERE state IN ('pending','paid')"""


def theme_access(active, *, premium):
    if not premium:
        return {"theme_owned": [], "theme_active": ""}
    return {"theme_owned": sorted(THEMES), "theme_active": active if active in THEMES else ""}


def register_theme_shop(app, *, x, body, premium_auth, err):
    @app.patch("/api/themes/active")
    def theme_equip():
        user, failure = premium_auth()
        if failure:
            return failure
        theme = body().get("theme")
        if not isinstance(theme, str) or (theme and theme not in THEMES):
            return err("Thème introuvable", 404)
        x("UPDATE users SET shop_theme=:t WHERE id=:u", t=theme, u=user.id)
        return jsonify(theme_access(theme, premium=True))
