"""TIKWAVE_SHOTS désigne le répertoire des captures de contrôle locales."""
from e2e_front import browser, live, mk
from pathlib import Path
import os
import christmas_shop
import pytest


@pytest.mark.skipif(not os.getenv("TIKWAVE_SHOTS"), reason="répertoire de captures facultatif")
def test_gallery(mk, live, monkeypatch):
    folder = Path(os.environ["TIKWAVE_SHOTS"])
    folder.mkdir(exist_ok=True, parents=True)
    monkeypatch.setattr(christmas_shop,"RELEASES",{k:"2026-11-30" for k in christmas_shop.PACKS})
    monkeypatch.setattr(christmas_shop,"is_open",lambda now=None: True)
    c = mk()
    c.signup("studio@example.com","Aria")
    live.app.x("UPDATE users SET daily_last=:d",d=live.app.paris_day(__import__("time").time()))
    page = c.open("#boutique")
    page.wait_for_selector(".dc-tile")
    page.wait_for_selector(".my-card")
    def shot(name,w):
        page.wait_for_timeout(480)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(name,w)
        page.screenshot(path=str(folder/(name+str(w)+".png")))
    for w in (1280,390,857,320,720):
        page.set_viewport_size(dict(width=w,height=970))
        page.mouse.move(1,1)
        c.ev("scrollTo(0,0)")
        shot("store",w)
        page.locator(".dc-tile[data-col=chaton]").click()
        page.wait_for_selector(".dc-pack")
        page.wait_for_function("XM_ASSETS.has('kawaii-cat')")
        shot("pack",w)
        page.go_back()
        page.wait_for_selector(".dc-tile")
        if w==1280:
            page.locator(".dc-tile[data-col=mantas]").click()
            page.wait_for_selector(".dc-pack")
            page.wait_for_timeout(800)
            page.hover(".dc-pack .dc-foot b")
            shot("mantas",w)
            page.go_back()
            page.wait_for_selector(".dc-tile")
            page.locator(".dc-gal").evaluate("el=>el.querySelectorAll('img').forEach(img=>img.loading='eager')")
            page.wait_for_function("[...document.querySelectorAll('.dc-gal img')].every(i=>i.naturalWidth)")
            page.locator(".dc-gal").screenshot(path=str(folder/"collections58.png"),style="header{visibility:hidden!important}")
    page.set_viewport_size(dict(width=390,height=840))
    c.ev("ME.badges=['beta','wave',...Object.keys(BADGES).filter(k=>!['beta','wave'].includes(k)).slice(0,4)];openCustom('profil')")
    page.wait_for_function("packTrails.size===23")
    page.locator(".bord").evaluate("el=>el.scrollIntoView({block:'center',behavior:'instant'})")
    shot("badges",390)
    c.ev("S.stats.sec=45017;S.stats.byDay=Object.fromEntries(Array.from({length:14},(_,i)=>[dayKey(new Date(Date.now()-86400000*i)),[750,1230,510,210,590,0,1800][i%7]]));S.stats.hours=Array.from({length:24},(_,i)=>i<8?0:(i*97)%480);openStats()")
    shot("stats",390)
    c.ev("closeSh('gen')")
    for w in (1280,390,857,320,720):
        page.set_viewport_size(dict(width=w,height=840))
        for view in ('accueil','ajouter','bibliotheque'):
            page.evaluate("location.hash='"+view+"'")
            shot(view,w)
    assert not c.logs,c.logs
