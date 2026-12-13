"""Optionnel. TIKWAVE_SHOTS indique le répertoire où enregistrer les aperçus."""
from e2e_front import browser, live, mk
from pathlib import Path
import os
import christmas_shop
import pytest


@pytest.mark.skipif(not os.getenv("TIKWAVE_SHOTS"), reason="répertoire de captures facultatif")
def test_gallery(mk, live, monkeypatch):
    folder = Path(os.environ["TIKWAVE_SHOTS"])
    folder.mkdir(exist_ok=True,parents=True)
    c = mk()
    page = c.open()
    for w in (1280,390,857,320,720):
        page.set_viewport_size(dict(width=w,height=840))
        for view in ('accueil','ajouter','boutique','bibliotheque'):
            page.evaluate("location.hash='"+view+"'")
            page.wait_for_timeout(480)
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(view,w)
            page.screenshot(path=str(folder/(view+str(w)+'.png')))
    assert not c.logs,c.logs
    # Page de contrôle des rendus, non publiée. Simuler les prochaines sorties uniquement sur la base de test.
    monkeypatch.setattr(christmas_shop,"RELEASES",{k:"2026-11-30" for k in christmas_shop.PACKS})
    page.set_viewport_size(dict(width=1000,height=1000))
    c.ev("location.hash='boutique'")
    c.ev("xmLoad()")
    c.ev("xmAssets(XM_ALL)")
    page.wait_for_function("""[...document.querySelectorAll("style")].filter(s=>s.textContent.includes("/enamel.webp")).length>=25""",timeout=30000)
    page.wait_for_timeout(700)
    assert 'enamel.webp' in c.ev("""getComputedStyle(document.querySelector('.dc-pack .dc-av .av'),'::before').backgroundImage""")
    page.evaluate("""() => {
      const wall=document.createElement("div");
      wall.id="test-wall";
      wall.style="position:fixed;inset:0;z-index:2147483647;display:grid;grid-template-columns:repeat(5,1fr);background:#121215;color:#f8edda";
      for(const id of XM_ALL){
        const frame=XMAS.packs[id].items.find(i=>i.startsWith('frame:')).slice(6);
        const box=document.createElement("div");
        box.style="height:200px;display:grid;justify-items:center;align-content:center;gap:24px;padding-top:20px";
        box.innerHTML=avatarHTML({username:"Wave",color:0,cos:{frame}},104)+"<small>"+id+"</small>";
        wall.appendChild(box);
      }
      document.body.appendChild(wall);
    }""")
    page.wait_for_timeout(1600)
    page.screenshot(path=str(folder/"cadres.png"))
    assert not c.logs,c.logs

    page.set_viewport_size(dict(width=1500,height=1500))
    page.evaluate("""() => {
      const wall=document.getElementById("test-wall");
      wall.replaceChildren();
      for(const id of XM_ALL){
        const cos=Object.fromEntries(XMAS.packs[id].items.map(i=>i.split(':')).filter(([k])=>!['theme','cur','trail'].includes(k)));
        const box=document.createElement('div');
        box.style="padding:12px;min-width:0;height:300px;display:grid;align-content:center;gap:12px;text-align:center";
        box.innerHTML=profCard({username:"Wave",color:0,cos},{mini:true})+"<small>"+id+"</small>";
        wall.appendChild(box);
      }
    }""")
    page.wait_for_timeout(1600)
    assert page.locator("#test-wall .pack-scene:visible").count()==25
    assert page.locator("#test-wall .pbox").evaluate_all("""cards => cards.every(box => {
        const z=selector=>Number(getComputedStyle(box.querySelector(selector)).zIndex);
        return Math.min(z(".phd"),z(".pbd")) > Math.max(z(".pfx"),z(".pfr"));
    })""")
    page.screenshot(path=str(folder/"packs.png"))
    assert not c.logs,c.logs
