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
    import time
    # bonus du jour déjà pris : il ne vient pas fausser le solde
    live.app.x("UPDATE users SET credits=600, daily_last=:d WHERE email='noel@example.com'", d=live.app.paris_day(time.time()))
    page = c.open("#boutique")
    expect(page.locator(".xm-bal")).to_contain_text("600")
    expect(page.locator(".dc-item")).to_have_count(0)                # la galerie ne montre que les collections
    expect(page.locator(".dc-tile")).to_have_count(len(c.ev("XMAS.collections.map(x=>x.id)")))
    page.locator(".dc-tile[data-col=noel]").click()
    expect(page.locator(".dc-item")).to_have_count(sum(i.split(":")[-1].startswith("xm-") for i in christmas_shop.ITEMS))
    page.locator(".dc-pack").filter(has_text="Christmas Magic").locator(".pack-open").click()
    page.locator(".deal").get_by_role("button", name="500 crédits").click()
    expect(page.locator(".xm-bal")).to_contain_text("100")
    page.wait_for_selector("#gen[hidden]",state="attached")
    page.locator(".dc-pack").filter(has_text="Christmas Magic").locator(".pack-open").click()
    page.locator(".deal").get_by_role("button", name="Équiper").click()
    expect(page.locator(".dc-pack").filter(has_text="Christmas Magic")).to_contain_text("Équipé")
    worn = lambda: live.app.q1("SELECT cosm FROM users WHERE email='noel@example.com'").cosm.count("xm-")
    for _ in range(50):                                          # sauvegarde regroupée (400 ms), plus lente sur une machine chargée
        if worn() == 5: break
        page.wait_for_timeout(100)
    assert worn() == 5
    page.go_back()                                                # Retour ramène à la galerie, quêtes comprises
    expect(page.locator(".dc-item")).to_have_count(0)
    expect(page.locator("#quests .q-row")).to_have_count(10)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not c.logs



def test_pack_preview_and_classic_mode(mk, live, monkeypatch):
    import christmas_shop
    import os
    from pathlib import Path
    monkeypatch.setattr(christmas_shop, "is_open", lambda now=None: True)
    monkeypatch.setattr(christmas_shop, "RELEASES", {k:"2026-11-30" for k in christmas_shop.PACKS})
    c = mk(viewport={"width": 390, "height": 760}, is_mobile=True, has_touch=True)
    page = c.open("#boutique")
    page.locator(".dc-tile").first.click()
    button = page.locator(".dc-pack .pack-open").first
    expect(button).to_be_visible(timeout=12000)
    pack = button.get_attribute("onclick").split("'")[1]
    button.click()
    expect(page.locator(".pack-demo .pcd")).to_be_visible()
    expect(page.locator(".pack-demo .pack-scene")).to_have_count(0)
    expect(page.locator("html")).to_have_attribute("data-pack-art", "off")
    if os.getenv("TIKWAVE_SHOTS"):
        page.wait_for_timeout(700)
        page.screenshot(path=str(Path(os.environ["TIKWAVE_SHOTS"])/"pack-detail.png"))
    c.ev("setUI('packArt',true)")
    expect(page.locator(".pack-pieces li")).to_have_count(len(christmas_shop.PACKS[pack]))
    for selector, image in (("clasp","spark"),("dust","spark")):
        path = page.locator(".pack-demo .pack-"+selector).first.evaluate("(el)=>getComputedStyle(el).backgroundImage")
        assert f"/packs/{pack}/{image}.webp" in path
    c.ev("closeSh('gen');openCustom('ui')")
    toggle = page.get_by_role("switch", name="Décorations 3D")
    expect(toggle).to_be_checked()
    toggle.click()
    expect(page.locator("html")).to_have_attribute("data-pack-art", "off")
    c.ev("setUI('accent','#6fe3b4')")
    page.reload()
    c.booted()
    expect(page.locator("html")).to_have_attribute("data-pack-art", "off")
    assert c.ev("getComputedStyle(document.getElementById('go')).backgroundColor")=="rgb(111, 227, 180)"
    c.ev("openCustom('ui')")
    toggle.click()
    expect(page.locator("html")).to_have_attribute("data-pack-art", "on")
    assert not c.logs, c.logs


def test_pack_particles_respect_classic_mode_and_custom_colour(mk, live, monkeypatch):
    import christmas_shop
    monkeypatch.setattr(christmas_shop, "is_open", lambda now=None: True)
    monkeypatch.setattr(christmas_shop, "RELEASES", {k:"2026-11-30" for k in christmas_shop.PACKS})
    c = mk()
    page = c.open("#boutique")
    page.wait_for_selector(".dc-tile")
    c.ev("S.ui.packArt=true;xmAssets(XM_ALL)")
    page.wait_for_function("packTrails.size===23")
    counts = page.evaluate("""async () => {
        const canvas = document.createElement('canvas').getContext('2d');
        for (const [k,art] of packTrails) {
            trailAdd(k,1,1,1,1);
            await art.img.decode();
        }
        const sample = () => {
            let found=0;
            for (const k of packTrails.keys()) {
                TR.p.length=0;
                for (let i=0;i<4;i++) trailAdd(k,1,1,1,1);
                const spark = TR.p.slice(-4).find(p=>p.spark);
                if (spark) { drawP(canvas,spark,.3); found++; }
            }
            return found;
        };
        const n = sample();
        TRC = '#aabbcc';
        const coloured = sample();
        TRC = '';
        S.ui.packArt = false;
        const classic = sample();
        cursorRing(2,2,true);
        return [n,coloured,classic,TR.p.at(-1).k];
    }""")
    assert counts == [23, 0, 0, "ring"]
    assert not c.logs, c.logs


def test_new_catalog_navigation_and_mobile_wish(mk, live, monkeypatch):
    import christmas_shop
    monkeypatch.setattr(christmas_shop, "RELEASES", {k:"2026-11-30" for k in christmas_shop.PACKS})
    c=mk(viewport={"width":390,"height":810},is_mobile=True,has_touch=True)
    c.signup("studio@example.com","Aria")
    page=c.open("#boutique")
    expect(page.locator(".feature")).to_be_visible()
    title=page.locator(".feature strong").inner_text()
    page.locator(".feature-arrows button").last.click()
    expect(page.locator(".feature strong")).not_to_have_text(title)
    assert not page.locator("img[src*='scene.webp']").count()
    page.locator(".gallery-tools input").fill("ceLEste")
    expect(page.locator(".dc-tile:visible")).to_have_count(1)
    page.locator(".dc-tile:visible").click()
    expect(page.locator(".dc-pack .dc-act")).not_to_be_visible()
    expect(page.locator(".dc-pack .dc-foot b")).not_to_have_text("lunar-dream")
    page.locator(".dc-pack .pack-open").click()
    heart=page.locator(".deal [data-wish]")
    heart.click()
    expect(heart).to_have_attribute("aria-pressed","true")
    page.locator(".deal [aria-label=Offrir]").click()
    expect(page.locator("#gent")).to_contain_text("Offrir")
    page.keyboard.press("Escape")
    page.go_back()
    expect(page.locator(".gallery-tools input")).to_have_value("ceLEste")
    page.locator(".gallery-tools select").select_option("done")
    expect(page.locator("#no-tiles")).to_be_visible()
    page.locator(".gallery-tools select").select_option("all")
    expect(page.locator(".dc-tile:visible")).to_have_count(1)
    assert not c.logs,c.logs


def test_free_badge_order_and_stats_keyboard(mk,live,monkeypatch):
    monkeypatch.setattr(live.app,"paywall_on",lambda:True)
    c=mk()
    c.signup("studio@example.com","Aria")
    page=c.open()
    page.wait_for_function("!!ME")
    c.ev("ME.badges=['beta','fidele'];openCustom('profil')")
    assert c.ev("!premActive()")
    page.locator(".bord-head button").click()
    page.locator(".bmv").nth(1).click()
    page.wait_for_function("!COSP && ME.cos.bo==='fidele,beta'")
    assert c.ctx.request.get(live.base+"/api/auth/me").json()["cos"]["bo"]=="fidele,beta"
    page.locator(".bord-head button").click()
    page.locator(".bord .bshow").first.click()
    expect(page.locator(".bord .bshow").first).to_have_attribute("aria-checked","false")
    c.ev("S.stats.byDay={[dayKey(new Date())]:540};openStats()")
    chart=page.locator(".listen-chart").first
    expect(chart.locator("output")).to_contain_text("9 min")
    chart.locator(".active").focus()
    page.keyboard.press("ArrowLeft")
    expect(chart.locator("output")).to_contain_text("0 s")
    assert not c.logs,c.logs


def test_scrollable_shelves_without_native_bar(mk,live):
    c=mk(viewport={"width":960,"height":740})
    page=c.open()
    c.ev("""document.body.insertAdjacentHTML('beforeend','<section id="control" style="position:fixed;inset:100px 100px auto;z-index:9999;background:#222">'+rail('<div class="hs" style="height:130px">'+'<div>Album</div>'.repeat(10)+'</div>')+'</section>')""")
    row=page.locator("#control .hs")
    assert row.evaluate("el=>getComputedStyle(el).scrollbarWidth")=="none"
    right=page.locator("#control .step.next")
    expect(right).to_be_enabled()
    right.click()
    page.wait_for_function("document.querySelector('#control .hs').scrollLeft>40")
    expect(page.locator("#control .step.prev")).to_be_enabled()
    assert not c.logs,c.logs
