"""Boutique testée dans Chromium avec le serveur Flask et Stripe simulé."""
import json
import re

from playwright.sync_api import expect

from e2e_front import browser, live, mk  # pytest fixtures
from test_stripe import sign
from test_theme_shop import session, shop  # pytest fixture


def test_shop_checkout_and_account_theme_follow_to_phone(mk, shop, live):
    desktop = mk()
    phone = mk(viewport={"width": 390, "height": 760}, is_mobile=True, has_touch=True)
    desktop.signup("winter@example.com", "winteruser")

    page = desktop.open("#boutique")
    expect(page.locator(".shop-card")).to_have_count(6)
    page.get_by_role("button", name="Frozen Night").click()
    expect(page.locator(".shop-detail .shop-preview")).to_be_visible()
    desktop.ctx.route("https://checkout.stripe.com/**", lambda r: r.fulfill(body="Test Checkout"))
    page.get_by_role("button", name="Acheter en test").click()
    expect(page).to_have_url(re.compile(r"https://checkout\.stripe\.com/c/pay/"))
    order = shop[0]

    payload = json.dumps({"type": "checkout.session.completed", "livemode": False,
                          "data": {"object": session(order)}})
    paid = desktop.ctx.request.post(live.base + "/api/themes/webhook", data=payload,
                                   headers={"Stripe-Signature": sign(payload.encode(), "whsec_themes")})
    assert paid.ok

    page = desktop.open("?theme=success#boutique")
    card = page.get_by_role("button", name="Frozen Night")
    expect(card).to_contain_text("Possédé")
    card.click()
    page.get_by_role("button", name="Équiper").click()
    expect(card).to_contain_text("Équipé")
    expect(page.locator("html")).to_have_attribute("data-shop-theme", "frozen-night")
    page.wait_for_function("getComputedStyle(document.documentElement).getPropertyValue('--shop-bg').trim() === '#0b172b'")

    login = phone.ctx.request.post(live.base + "/api/auth/login",
                                   data={"email": "winter@example.com", "password": "motdepasse1"})
    assert login.ok
    mobile = phone.open("#boutique")
    expect(mobile.locator("html")).to_have_attribute("data-shop-theme", "frozen-night")
    expect(mobile.get_by_role("button", name="Frozen Night")).to_contain_text("Équipé")
    assert mobile.locator(".shop-grid").evaluate("(el) => el.scrollWidth <= el.clientWidth")
    clear = desktop.ctx.request.patch(live.base + "/api/themes/active", data={"theme": ""})
    assert clear.ok
    mobile.evaluate("document.dispatchEvent(new Event('visibilitychange'))")
    expect(mobile.locator("html")).not_to_have_attribute("data-shop-theme", "frozen-night")
    assert not desktop.logs and not phone.logs
