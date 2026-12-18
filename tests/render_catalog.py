"""Reconstruire les vignettes avec python -m pytest tests/render_catalog.py.
Les images sont des rendus de la maquette CSS dans Chromium, sans données personnelles.
"""
import base64
from pathlib import Path
import christmas_shop
from e2e_front import browser, live, mk


def test_render_gallery(mk, live, monkeypatch):
    monkeypatch.setattr(christmas_shop, "RELEASES", {k:"2026-11-30" for k in christmas_shop.PACKS})
    monkeypatch.setattr(christmas_shop, "is_open", lambda now=None: True)
    page = mk(viewport={"width":1280,"height":920}, device_scale_factor=2).open("#boutique")
    page.wait_for_selector(".dc-tile")
    page.evaluate("xmAssets(XM_ALL)")
    page.wait_for_function("packTrails.size===23 && !!document.querySelector('#cos-css').sheet")
    page.wait_for_timeout(800)
    page.evaluate("""() => {
        document.documentElement.dataset.packArt='off';
        const stage=document.createElement("section");
        stage.id="proof";
        stage.style="position:fixed;left:0;top:0;z-index:2147483647;width:600px;background:#1c1d22";
        document.body.append(stage);
    }""")
    page.mouse.move(1100,800)
    for pack in christmas_shop.PACKS:
        page.evaluate("""id => {
          const c=XMAS.collections.find(x=>x.packs.includes(id));
          const banner=id==="frozen-aurora" ? "bn-xm-aurora" : XM_HERO[c.id][0];
          const target=document.getElementById("proof");
          target.innerHTML='<div style="width:260px;border:0;border-radius:0" class="dc-card">'+displayBundle(XMAS.packs[id].items)+'</div><div class="banner dc-hero '+banner+'" style="background-size:cover;background-position:center;min-height:0;height:135px;margin:0;padding:0;border-radius:0"></div>';
        }""",pack)
        if pack=="midnight-mantas":
            art=(Path(__file__).resolve().parents[1]/"tools"/"midnight.svg").read_text(encoding="utf-8")
            page.locator("#proof .dc-hero").evaluate("""(el,svg)=>{
                el.className="dc-hero";el.style.background="none";el.innerHTML=svg;
                el.firstChild.style="display:block;width:100%;height:100%";
            }""",art)
        page.wait_for_timeout(150)
        for key,sel in [("vitrine",".bundle"),("panorama",".dc-hero")]:
            node=page.locator("#proof "+sel)
            if key=="panorama" and pack=="midnight-mantas":
                assert node.locator("svg").count()==1
            elif key=="panorama":
                assert node.evaluate("n=>getComputedStyle(n).backgroundImage!=='none'"),pack
            raw=base64.b64encode(node.screenshot()).decode()
            webp=page.evaluate("""async raw=>{
               const img=new Image();
               img.src="data:image/png;base64,"+raw;
               await img.decode();
               const canvas=document.createElement("canvas");
               canvas.width=img.width;canvas.height=img.height;
               canvas.getContext("2d").drawImage(img,0,0);
               return canvas.toDataURL("image/webp",.93).split(",")[1];
            }""",raw)
            path=Path(__file__).resolve().parents[1]/"packs"/pack/(key+".webp")
            path.write_bytes(base64.b64decode(webp))
