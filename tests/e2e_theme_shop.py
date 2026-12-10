"""Boutique testée dans Chromium : thèmes inclus avec Premium, le thème suit le compte sur téléphone."""
from playwright.sync_api import expect

from e2e_front import browser, live, mk  # pytest fixtures


def test_free_account_is_sent_to_premium(mk, live, monkeypatch):
    monkeypatch.setattr(live.app, "paywall_on", lambda: True)
    c = mk()
    c.signup("free@example.com", "freeuser")
    page = c.open("#boutique")
    expect(page.locator(".shop-card")).to_have_count(3)
    page.get_by_role("button", name="Frozen Night").click()
    expect(page.locator(".shop-detail")).to_contain_text("Inclus avec Wave")
    expect(page.locator(".shop-detail").get_by_role("button", name="Passer à Wave")).to_be_visible()
    assert page.locator(".shop-detail").get_by_role("button", name="Équiper").count() == 0


def test_premium_equips_and_theme_follows_to_phone(mk, live, monkeypatch):
    monkeypatch.setattr(live.app, "paywall_on", lambda: True)
    desktop = mk()
    phone = mk(viewport={"width": 390, "height": 760}, is_mobile=True, has_touch=True)
    desktop.signup("winter@example.com", "winteruser")
    live.app.x("UPDATE users SET gift_until=:g WHERE email='winter@example.com'", g=live.app.FOREVER)

    page = desktop.open("#boutique")
    card = page.get_by_role("button", name="Frozen Night")
    expect(card).to_contain_text("Équiper")
    card.click()
    page.locator(".shop-detail").get_by_role("button", name="Équiper").click()
    expect(card).to_contain_text("Équipé")
    expect(page.locator("html")).to_have_attribute("data-shop-theme", "frozen-night")

    login = phone.ctx.request.post(live.base + "/api/auth/login",
                                   data={"email": "winter@example.com", "password": "motdepasse1"})
    assert login.ok
    mobile = phone.open("#boutique")
    expect(mobile.locator("html")).to_have_attribute("data-shop-theme", "frozen-night")
    assert mobile.locator(".shop-grid").evaluate("(el) => el.scrollWidth <= el.clientWidth")
    assert not desktop.logs and not phone.logs


def test_free_account_buys_and_wears_a_christmas_pack(mk, live, monkeypatch):
    import christmas_shop
    monkeypatch.setattr(live.app, "paywall_on", lambda: True)
    monkeypatch.setattr(christmas_shop, "is_open", lambda now=None: True)
    c = mk(viewport={"width": 390, "height": 760}, is_mobile=True, has_touch=True)
    c.signup("noel@example.com", "noeluser")
    live.app.x("UPDATE users SET credits=600 WHERE email='noel@example.com'")
    page = c.open("#boutique")
    expect(page.locator(".xm-bal")).to_contain_text("600")
    expect(page.locator(".dc-item")).to_have_count(sum(len(v) for p, v in christmas_shop.PACKS.items() if p not in christmas_shop.RETIRED) + len(set(christmas_shop.ITEMS) - {i for v in christmas_shop.PACKS.values() for i in v}))   # tous les packs en vente (sauf retirés)
    page.locator(".dc-pack").filter(has_text="Christmas Magic").get_by_role("button", name="500 crédits").click()
    expect(page.locator(".xm-bal")).to_contain_text("100")
    page.locator(".dc-pack").filter(has_text="Christmas Magic").get_by_role("button", name="Équiper").click()
    expect(page.locator(".dc-pack").filter(has_text="Christmas Magic")).to_contain_text("Équipé")
    page.wait_for_timeout(700)                                   # sauvegarde regroupée (400 ms)
    assert live.app.q1("SELECT cosm FROM users WHERE email='noel@example.com'").cosm.count("xm-") == 5
    expect(page.locator("#quests .q-row")).to_have_count(10)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not c.logs


def test_owner_of_a_retired_pack_still_sees_its_names_and_drawings(mk, live, monkeypatch):
    monkeypatch.setattr(live.app, "paywall_on", lambda: True)
    c = mk(viewport={"width": 1100, "height": 900})
    c.signup("uhq@example.com", "uhqowner")
    uid = live.app.q1("SELECT id FROM users WHERE email='uhq@example.com'").id
    live.app.x("INSERT INTO user_items (user_id,item,created) VALUES (:u,'uhq','x')", u=uid)
    page = c.open("#boutique")
    card = page.locator(".dc-item").filter(has=page.locator("text=Décoration d'avatar")).filter(has_not_text="uq-casque")
    page.wait_for_selector("#col-uhq")
    page.evaluate("document.getElementById('col-uhq').scrollIntoView()")
    page.wait_for_function("XM_ASSETS.has('uhq')")                                    # le fichier du pack retiré se charge pour son propriétaire
    expect(page.locator("#col-uhq")).not_to_contain_text("uq-casque")                 # vrai nom, pas la clé brute
    expect(page.locator("#col-uhq")).not_to_contain_text("uq-micro")
    assert card.count() >= 1
