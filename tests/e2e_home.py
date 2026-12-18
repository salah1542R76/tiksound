"""Navigation, personnalisation et entrée musicale de l'accueil."""
from playwright.sync_api import expect
from e2e_front import browser, live, mk, tracks


def test_home_layouts_persist_and_cancel(mk):
    c = mk(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    page = c.open()
    expect(page.locator("html")).to_have_attribute("data-layout", "focus")
    page.locator(".home-personal").click()
    expect(page.locator(".home-demo")).to_be_visible()
    page.locator(".mode-choice:has(.compact)").click()
    page.get_by_role("button", name="Aéré", exact=True).click()
    page.locator("#pzp [role=switch][aria-label='Coller un lien']").click()
    page.locator(".pzact .btn:not(.alt)").click()
    expect(page.locator("#u1")).to_be_visible()
    page.reload()
    expect(page.locator("html")).to_have_attribute("data-layout", "compact")
    expect(page.locator("html")).to_have_attribute("data-density", "airy")
    expect(page.locator(".home-tools [aria-label='Coller un lien']")).to_be_hidden()
    page.locator(".home-personal").click()
    page.locator(".mode-choice:has(.deck)").click()
    page.locator("#pzcancel").click()
    expect(page.locator("html")).to_have_attribute("data-layout", "compact")
    expect(page.locator(".home-tools [aria-label='Coller un lien']")).to_be_hidden()
    assert not c.logs


def test_playlist_shortcut_and_search(mk):
    c = mk()
    page = c.open()
    expect(page.locator("#deck .dk-lab")).to_be_visible()
    page.locator("#deck").click()
    expect(page.locator("#u1")).to_be_focused()
    url = "https://open.spotify.com/playlist/" + ("B" * 22)
    page.fill("#u1", url)
    page.locator(".home-tools button").first.click()
    expect(page.locator("#spurl")).to_be_focused()
    expect(page.locator("#spurl")).to_have_value(url)
    page.go_back()
    page.fill("#u1", "Satie")
    page.locator(".record-copy .paste .btn").click()
    expect(page.locator("#fq")).to_have_value("Satie")
    assert not c.logs


def test_home_modes_fit_on_phone_and_desktop(mk):
    c = mk()
    c.seed([dict(tracks(1)[0], title="L" * 120)])
    page = c.open()
    page.wait_for_selector("#hnow h2")
    for mode in ("focus", "compact", "deck"):
        c.ev(f"setUI('layout','{mode}')")
        expect(page.locator("#deck .dk-lab")).to_be_visible()
        assert page.locator("#deck .vinyl-wings.left").is_visible() == (mode == "focus")
        for width in (320, 390, 761, 1280):
            page.set_viewport_size({"width":width, "height":810})
            assert c.ev("document.documentElement.scrollWidth <= innerWidth"), (mode, width)
            assert c.ev("document.querySelector('#u1').offsetWidth>60"), (mode, width)
    c.ev("setUI('layout','focus'); setHome('hero',false); setHome('dj',false)")
    expect(page.locator("#deck")).to_be_hidden()
    expect(page.locator("#djcard")).to_be_hidden()
    expect(page.locator("#u1")).to_be_visible()
    assert not c.logs


def test_settings_on_touch_and_keyboard(mk):
    c = mk(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    page = c.open()
    page.locator(".home-personal").tap()
    switch = page.locator(".pz-peek")
    switch.tap()
    expect(page.locator("#pzv")).to_be_hidden()
    page.locator("#pz-tab-theme").tap()
    expect(switch).to_have_attribute("aria-expanded", "false")
    page.keyboard.press("ArrowRight")
    expect(page.locator("#pz-tab-fond")).to_be_focused()
    expect(page.locator("#pzp")).to_have_attribute("aria-labelledby", "pz-tab-fond")
    switch.tap()
    expect(page.locator("#pzv")).to_be_visible()
    for w in (320, 390, 844, 1280):
        page.set_viewport_size({"width": w, "height": 800})
        assert c.ev("""[...document.querySelectorAll('#pztabs button,#pzsave,#pzcancel')].every(e=>{
            const b=e.getBoundingClientRect();
            return b.left>=0 && b.right<=innerWidth+1 && b.height>=40 && e.scrollWidth<=e.clientWidth+1
        })""")
    page.locator("#pzsave").click()
    expect(page.locator("#u1")).to_be_visible()
    assert not c.logs


def test_player_actions_in_portrait_and_landscape(mk):
    c = mk(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    c.seed([dict(tracks(1)[0], title="Concert du soir " * 7)])
    page = c.open()
    page.locator("#hnow .btn").tap()
    page.wait_for_function("curT() && au.currentTime > 0")
    c.ev("au.pause();openNP()")
    expect(page.locator("#npc .np-monogram")).to_be_visible()
    page.wait_for_function("document.querySelector('#np.on')?.getBoundingClientRect().top===0")
    for w, h in ((320, 568), (390, 844), (568, 320), (844, 390), (1360, 915)):
        page.set_viewport_size({"width": w, "height": h})
        assert c.ev("""[...document.querySelectorAll('#np .np-x button,#np .np-ctl button')].every(e=>{
            const b=e.getBoundingClientRect();
            return b.left>=0 && b.right<=innerWidth+1 && b.bottom<=innerHeight+1 && b.height>=44 && b.width>=44
        })"""), (w, h)
    page.set_viewport_size({"width": 390, "height": 844})
    c.ev("toast('Lecture')")
    page.locator("#nprate").tap()
    expect(page.locator("#gen .sheet")).to_be_visible()
    assert not c.logs
