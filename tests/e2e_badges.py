"""Badges 3D et styles de pseudo sur un profil de test local."""
import os
from pathlib import Path

import christmas_shop
from e2e_front import browser, live, mk


def test_badges_and_name_styles(mk, live, monkeypatch):
    monkeypatch.setattr(christmas_shop, "RELEASES", {k: "2026-11-30" for k in christmas_shop.PACKS})
    monkeypatch.setattr(christmas_shop, "is_open", lambda now=None: True)
    c = mk(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
    c.signup("pins@example.com", "Nova")
    live.app.x("UPDATE users SET gift_until=:g WHERE email='pins@example.com'", g=live.app.FOREVER)
    page = c.open("#boutique")
    page.wait_for_selector(".dc-tile")
    c.ev("ME.badges=Object.keys(BADGES); ME.tiers={ecoute:3,createur:2,quetes:1,collec:3};openCustom('profil')")
    page.wait_for_function("packTrails.size===23")
    page.wait_for_selector(".bord")
    page.wait_for_function("document.querySelectorAll('.name-grid .pznm').length===27")
    for item in christmas_shop.ITEMS:
        if item.startswith("name:"):
            assert page.locator(".name-grid .nf-"+item[5:]).count() == 1, item
    assert page.locator(".bord .ub img").count() == 13
    page.wait_for_function("[...document.querySelectorAll('.bord .ub img')].every(i=>i.naturalWidth===128)")
    assert page.locator(".bord .ub-ecoute img").get_attribute("src") == "/badges/ecoute-t3.webp?v=66"
    assert page.locator(".bord .ub-createur img").get_attribute("src") == "/badges/createur-t2.webp?v=66"
    assert page.locator(".bord .ub-quetes img").get_attribute("src") == "/badges/quetes-t1.webp?v=66"
    assert c.ev("""!badgeOf({badges:['beta','populaire'],cos:{hb:'beta'}}).includes('ub-beta')""")
    page.locator(".name-grid").scroll_into_view_if_needed()
    assert page.locator(".name-grid .pznm").first.text_content() == "@Nova"
    assert c.ev("""[...document.querySelectorAll('.name-grid .pznm[class*="nf-"]')].every(e=>
        getComputedStyle(e).getPropertyValue('--ink') && getComputedStyle(e).animationName==='none')""")
    for w in (320,390,1280):
        page.set_viewport_size({"width":w,"height":920})
        for sel in (".name-grid", ".bord", "#pzv .pname"):
            assert page.locator(sel).first.evaluate("e=>e.scrollWidth<=e.clientWidth+1"), (w,sel)
    if os.getenv("TIKWAVE_SHOTS"):
        folder = Path(os.environ["TIKWAVE_SHOTS"])
        page.locator(".name-grid").screenshot(path=folder/"pseudos59.png",style="header{visibility:hidden!important}.pzt{content-visibility:visible!important}")
    page.locator(".name-grid .nf-wave-ecume").click()
    page.wait_for_selector("#pzv .pname .nf-wave-ecume")
    page.wait_for_function("ME.cos?.name==='wave-ecume'")
    assert c.ev("""document.querySelector('.name-grid .nf-wave-ecume').closest('button').ariaPressed==='true'""")
    page.set_viewport_size({"width":320,"height":840})
    c.ev("document.querySelector('#pzv .pname .disp').textContent='@Nova_12345678901234567890'")
    assert page.locator("#pzv .pname").first.evaluate("e=>e.scrollWidth<=e.clientWidth+1")
    page.wait_for_function("COSP===null")
    page.reload()
    page.wait_for_function("ME?.cos?.name==='wave-ecume'")
    assert not c.logs, c.logs


def test_owned_name_on_free_profile(mk, live, monkeypatch):
    monkeypatch.setattr(live.app, "paywall_on", lambda: True)
    monkeypatch.setattr(christmas_shop, "RELEASES", {k: "2026-11-30" for k in christmas_shop.PACKS})
    c = mk(viewport={"width": 390, "height": 844})
    c.signup("mint@example.com", "Mint")
    live.app.x("INSERT INTO user_items (user_id,item,created) SELECT id,'name:gn-menthe',1 FROM users WHERE username='Mint'")
    page = c.open("#profil")
    page.wait_for_selector("#profil-content .pname")
    c.ev("openCustom('profil')")
    page.locator(".name-grid .nf-gn-menthe").click()
    page.wait_for_function("ME.cos?.name==='gn-menthe' && COSP===null")
    page.goto(live.base + "/#profil")
    page.reload()
    page.wait_for_selector("#profil-content .pname .nf-gn-menthe")
    assert c.ev("!premActive()")
    c.ev("document.documentElement.dataset.light='1'")
    assert c.ev("getComputedStyle(document.querySelector('#profil-content .pname .disp')).filter.includes('brightness')")
    assert not c.logs, c.logs


def test_wave_pin_visibility_survives_reload(mk, live, monkeypatch):
    monkeypatch.setattr(live.app, "paywall_on", lambda: True)
    c = mk(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    c.signup("wavepin@example.com", "WavePin")
    live.app.x("UPDATE users SET gift_until=:g WHERE email='wavepin@example.com'", g=live.app.FOREVER)
    page = c.open("#profil")
    pin = "#profil-content .pname .wvb"
    page.wait_for_selector(pin)
    c.ev("openCustom('profil')")
    page.wait_for_function("XMAS.loaded")
    toggle = page.locator(".bshow:has(.ub-wave)")
    # Capture the actual tap target, even if pack assets finish loading before the tap.
    page.evaluate("""document.addEventListener('click', event => {
        const button = event.target.closest('[data-pin="wave"]');
        if (button) window.updatedInPlace = button.isConnected && button.ariaChecked === "false";
    })""")
    toggle.tap()
    assert page.evaluate("window.updatedInPlace")
    page.wait_for_function("ME.cos?.hb?.includes('wave') && COSP===null")
    assert page.locator("#pzv .pname .wvb").count() == 0
    page.reload()
    page.wait_for_function("ME?.cos?.hb?.includes('wave')")
    c.ev("location.hash='profil'")
    page.wait_for_selector("#profil-content .pname")
    assert page.locator(pin).count() == 0
    assert page.locator("#premb.on .wvi img").count() == 1
    c.ev("openCustom('profil')")
    page.wait_for_function("XMAS.loaded")
    toggle.tap()
    page.wait_for_selector("#pzv .pname .wvb")
    page.wait_for_function("COSP===null")
    page.reload()
    c.ev("location.hash='profil'")
    page.wait_for_selector(pin)
    page.locator("#premb").tap()
    page.locator(".wave-levels summary").tap()
    page.wait_for_function("[...document.querySelectorAll('.wave-options img')].filter(i=>i.naturalWidth===128).length===6")
    current = page.locator(".wave-options [aria-current]")
    current_label = current.get_attribute("aria-label")
    original = page.locator(pin).get_attribute("src")
    sample = page.locator(".wave-sample")
    page.emulate_media(reduced_motion="no-preference")
    for tier in range(6):
        option = page.locator(".wave-options button").nth(tier)
        option.tap()
        assert option.get_attribute("aria-pressed") == "true"
        assert sample.locator("img").get_attribute("src") == f"/badges/wave-t{tier}.webp?v=67"
    assert sample.evaluate("el=>getComputedStyle(el).animationName") == "tw-turn"
    assert current.get_attribute("aria-label") == current_label
    assert page.locator(pin).get_attribute("src") == original
    page.emulate_media(reduced_motion="reduce")
    assert sample.evaluate("el=>getComputedStyle(el).animationName") == "none"
    for width in (320, 375, 390, 844):
        page.set_viewport_size({"width": width, "height": 780})
        assert page.locator(".wave-levels").evaluate("el=>el.scrollWidth<=el.clientWidth+1")
    assert not c.logs, c.logs
