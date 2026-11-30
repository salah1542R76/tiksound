"""Test-mode theme purchases. Stripe Checkout is the source of payment confirmation."""
import json
import os
import time
import uuid

from flask import jsonify, request
from sqlalchemy import text

THEMES = {
    "christmas-wave": "Christmas Wave",
    "frozen-night": "Frozen Night",
    "aurora-winter": "Aurora Winter",
    "winter-cabin": "Winter Cabin",
    "cyber-frost": "Cyber Frost",
    "midnight-snow": "Midnight Snow",
}
PRICE_CENTS = 99
DDL = """CREATE TABLE IF NOT EXISTS theme_orders (
    id TEXT PRIMARY KEY, user_id TEXT NOT NULL, theme TEXT NOT NULL,
    state TEXT NOT NULL, created BIGINT NOT NULL, session_id TEXT UNIQUE,
    payment_intent TEXT UNIQUE
)"""
LIVE_ORDER_INDEX = """CREATE UNIQUE INDEX IF NOT EXISTS ux_theme_orders_live
    ON theme_orders (user_id, theme) WHERE state IN ('pending','paid')"""


def theme_access(q, user_id, active, *, admin):
    if not admin:
        return {"theme_owned": [], "theme_active": ""}
    owned = sorted(r.theme for r in q(
        "SELECT theme FROM theme_orders WHERE user_id=:u AND state='paid'", u=user_id
    ) if r.theme in THEMES)
    return {"theme_owned": owned, "theme_active": active if active in owned else ""}


def stripe_session(order, public_url, key):
    import stripe

    # The order UUID is reused even when two Gunicorn workers race to open the same Checkout.
    return stripe.checkout.Session.create(
        api_key=key,
        idempotency_key=f"tikwave-theme-{order.id}",
        mode="payment",
        payment_method_types=["card"],
        line_items=[{"quantity": 1, "price_data": {
            "currency": "eur",
            "unit_amount": PRICE_CENTS,
            "product_data": {"name": f"TIKWAVE • {THEMES[order.theme]}"},
        }}],
        client_reference_id=order.id,
        metadata={"tikwave_theme_order": order.id, "tikwave_theme": order.theme},
        payment_intent_data={"metadata": {"tikwave_theme_order": order.id,
                                          "tikwave_theme": order.theme}},
        success_url=f"{public_url}/?theme=success#boutique",
        cancel_url=f"{public_url}/?theme=cancel#boutique",
    )


def register_theme_shop(app, *, engine, q, q1, x, body, admin_auth, err, verify, log):
    def stripe_config():
        key = os.environ.get("STRIPE_THEME_TEST_KEY", "").strip()
        hook = os.environ.get("STRIPE_THEME_TEST_WEBHOOK_SECRET", "").strip()
        base = os.environ.get("PUBLIC_URL", "").strip().rstrip("/")
        return key, hook, base

    def enabled():
        key, hook, base = stripe_config()
        return key.startswith(("sk_test_", "rk_test_")) and hook.startswith("whsec_") and base.startswith("https://")

    def open_order(user_id, theme):
        x("""INSERT INTO theme_orders (id,user_id,theme,state,created)
             VALUES (:i,:u,:t,'pending',:n) ON CONFLICT DO NOTHING""",
          i=uuid.uuid4().hex, u=user_id, t=theme, n=int(time.time()))
        return q1("""SELECT * FROM theme_orders WHERE user_id=:u AND theme=:t
                     AND state IN ('pending','paid')""", u=user_id, t=theme)

    @app.get("/api/themes")
    def theme_catalog():
        administrator, _ = admin_auth() if enabled() else (None, None)
        response = jsonify(checkout_enabled=administrator is not None, price_cents=PRICE_CENTS, currency="EUR")
        response.headers["Cache-Control"] = "private, no-store"
        return response

    @app.post("/api/themes/checkout")
    def theme_checkout():
        user, failure = admin_auth()
        if failure:
            return failure
        theme = body().get("theme")
        if not isinstance(theme, str) or theme not in THEMES:
            return err("Thème introuvable", 404)
        if not enabled():
            return err("Paiement de test indisponible", 503)
        order = open_order(user.id, theme)
        if not order or order.state == "paid":
            return err("Tu possèdes déjà ce thème", 409)
        # Stripe may evict an idempotency key after 24 hours. Do not open a possible duplicate.
        # Checkout expires automatically and a signed event permits a new order.
        if time.time() - order.created >= 23 * 3600:
            return err("Une commande est déjà en cours. Réessaie plus tard.", 409)
        key, _, base = stripe_config()
        try:
            session = stripe_session(order, base, key)
            sid, url = session.get("id"), session.get("url")
            if not sid or not isinstance(url, str) or not url.startswith("https://checkout.stripe.com/"):
                return err("Une commande est déjà en cours. Réessaie plus tard.", 409)
            x("""UPDATE theme_orders SET session_id=:s WHERE id=:i AND state='pending'
                 AND (session_id IS NULL OR session_id=:s)""", i=order.id, s=sid)
            return jsonify(url=url)
        except Exception:
            log.warning("Stripe test checkout failed for theme order %s", order.id)
            return err("Paiement de test indisponible", 502)

    @app.patch("/api/themes/active")
    def theme_equip():
        user, failure = admin_auth()
        if failure:
            return failure
        uid = user.id
        theme = body().get("theme")
        if not isinstance(theme, str) or (theme and theme not in THEMES):
            return err("Thème introuvable", 404)
        if theme:
            with engine.begin() as conn:
                result = conn.execute(text("""UPDATE users SET shop_theme=:t WHERE id=:u
                    AND EXISTS (SELECT 1 FROM theme_orders
                                WHERE user_id=:u AND theme=:t AND state='paid')"""),
                                      {"u": uid, "t": theme})
                if result.rowcount != 1:
                    return err("Tu dois posséder ce thème pour l’équiper", 403)
        else:
            x("UPDATE users SET shop_theme='' WHERE id=:u", u=uid)
        row = q1("SELECT shop_theme FROM users WHERE id=:u", u=uid)
        return jsonify(theme_access(q, uid, row.shop_theme if row else "", admin=True))

    @app.post("/api/themes/webhook")
    def theme_webhook():
        key, hook, _ = stripe_config()
        if not key.startswith(("sk_test_", "rk_test_")) or not hook.startswith("whsec_"):
            return err("Webhook non configuré", 503)
        raw = request.get_data()
        if not verify(raw, request.headers.get("Stripe-Signature"), hook):
            return err("Signature invalide", 400)
        try:
            event = json.loads(raw)
            event_type = event["type"]
            obj = event["data"]["object"]
            if not isinstance(obj, dict):
                raise ValueError("Stripe object")
        except (KeyError, TypeError, ValueError):
            return err("Évènement illisible", 400)
        if event.get("livemode") is not False:
            return jsonify(ok=True, ignored=True)
        sid, intent = obj.get("id"), obj.get("payment_intent")
        metadata = obj.get("metadata") or {}
        if not isinstance(metadata, dict):
            return jsonify(ok=True, ignored=True)
        order_id, theme = metadata.get("tikwave_theme_order"), metadata.get("tikwave_theme")
        if not isinstance(order_id, str) or not isinstance(theme, str) or theme not in THEMES:
            return jsonify(ok=True, ignored=True)
        order = q1("SELECT * FROM theme_orders WHERE id=:i AND theme=:t", i=order_id, t=theme)
        if not order:
            return jsonify(ok=True, ignored=True)
        if (event_type == "charge.refunded" and obj.get("refunded") is True
                and obj.get("currency") == "eur" and obj.get("amount") == PRICE_CENTS
                and isinstance(intent, str) and intent.startswith("pi_")):
            # The PaymentIntent metadata is copied to the Charge when it is created. A refund can
            # arrive first; persist it so a delayed completion cannot resurrect the purchase.
            with engine.begin() as conn:
                changed = conn.execute(text("""UPDATE theme_orders
                    SET state='refunded',payment_intent=:p WHERE id=:i AND state IN ('pending','paid')
                    AND (payment_intent IS NULL OR payment_intent=:p)"""),
                                       {"p": intent, "i": order.id})
                if changed.rowcount:
                    conn.execute(text("UPDATE users SET shop_theme='' WHERE id=:u AND shop_theme=:t"),
                                 {"u": order.user_id, "t": theme})
            return jsonify(ok=True)
        if (obj.get("mode") != "payment" or obj.get("client_reference_id") != order.id
                or not isinstance(sid, str) or not sid.startswith("cs_test_")
                or (order.session_id and sid != order.session_id)):
            return jsonify(ok=True, ignored=True)
        if event_type in ("checkout.session.expired", "checkout.session.async_payment_failed"):
            x("""UPDATE theme_orders SET state='expired',session_id=:s WHERE id=:i
                 AND state='pending' AND (session_id IS NULL OR session_id=:s)""", i=order.id, s=sid)
        elif (event_type in ("checkout.session.completed", "checkout.session.async_payment_succeeded")
              and obj.get("payment_status") == "paid" and obj.get("currency") == "eur"
              and obj.get("amount_total") == PRICE_CENTS
              and isinstance(intent, str) and intent.startswith("pi_")):
            x("""UPDATE theme_orders SET state='paid',session_id=:s,payment_intent=:p
                 WHERE id=:i AND state='pending' AND (session_id IS NULL OR session_id=:s)""",
              i=order.id, s=sid, p=intent)
        return jsonify(ok=True)
