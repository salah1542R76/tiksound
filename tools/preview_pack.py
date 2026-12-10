"""Aperçu d'un pack hebdomadaire en image (Chrome sans fenêtre) : avatar 120 / 36 px, cartes de profil étroite et large,
curseur et traînée. Sert à regarder chaque objet avant de le marquer terminé.

    .venv/Scripts/python.exe tools/preview_pack.py <pack-id> [sortie.png] [--at SECONDES]

Exemple : tools/preview_pack.py miami-nights apercu.png --at 6   (6 s = état final de l'effet de profil ; --at 1.5 = en pleine animation)
"""
import json
import os
import sys

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = os.environ.get("CHROME_BIN", r"C:\Program Files\Google\Chrome\Application\chrome.exe")


def main():
    args = [a for i, a in enumerate(sys.argv[1:], 1) if not a.startswith("--") and sys.argv[i - 1] != "--at"]
    pack = args[0]
    out = args[1] if len(args) > 1 else os.path.join(ROOT, f"preview-{pack}.png")
    wait = float(sys.argv[sys.argv.index("--at") + 1]) if "--at" in sys.argv else 6
    js = open(os.path.join(ROOT, "packs", pack + ".js"), encoding="utf-8").read()
    data = json.loads(js[js.index("xmAdd(") + 6: js.rindex(");")])
    cos = {k: v[0][0] for k, v in data["labels"].items() if k in ("frame", "pframe", "effect", "pcard", "name")}
    cur = (data["labels"].get("cur") or [[None]])[0][0]
    trail = (data["labels"].get("trail") or [[None]])[0][0]
    html = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
    with sync_playwright() as p:
        kw = {"executable_path": CHROME} if os.path.exists(CHROME) else {}
        browser = p.chromium.launch(**kw)
        page = browser.new_page(viewport={"width": 900, "height": 640}, locale="fr-FR")

        def route(r):
            url = r.request.url
            if url.rstrip("/") == "http://tk.test" or url.startswith("http://tk.test/?"):
                return r.fulfill(body=html, content_type="text/html; charset=utf-8")
            if "/packs/" in url and not url.split("?")[0].endswith(".js"):     # images du pack (packs/<id>/<nom>.webp)
                fp = os.path.join(ROOT, "packs", *url.split("/packs/", 1)[1].split("?")[0].split("/"))
                return r.fulfill(path=fp) if os.path.isfile(fp) else r.fulfill(status=404, body="")
            if "/packs/" in url:
                return r.fulfill(body=js, content_type="text/javascript")
            if "/api/shop/christmas" in url:
                return r.fulfill(json={"assets": [pack], "items": {}, "packs": {}, "collections": [], "owned": [], "credits": 0, "open": True})
            if "/api/" in url:
                return r.fulfill(status=401, json={"error": "x"})
            return r.fulfill(status=404, body="")
        page.route("**/*", route)
        page.goto("http://tk.test/")
        page.wait_for_function("typeof xmAssets==='function'", timeout=15000)
        page.evaluate(f"xmAssets([{json.dumps(pack)}])")       # l'appli ne charge un pack que s'il sert
        page.wait_for_function(f"typeof XM_ASSETS!=='undefined' && XM_ASSETS.has({json.dumps(pack)}) && typeof CURS!=='undefined'", timeout=15000)
        page.wait_for_timeout(800)
        page.evaluate("""([cos,cur,trail])=>{
          document.querySelectorAll('.sheet,.ov').forEach(e=>e.remove());
          const me={username:"tikwave",color:3,cos};
          const d=document.createElement('div');
          d.style.cssText='position:fixed;inset:0;z-index:99999;background:#111;padding:16px;display:flex;gap:22px;align-items:flex-start;flex-wrap:wrap;overflow:hidden;color:#fff;font:14px system-ui';
          d.innerHTML=`<div style="width:280px">${profCard(me,{mini:false})}</div><div style="width:440px">${profCard(me,{mini:false})}</div>
            <div style="display:flex;gap:26px;align-items:center;padding:24px">${avatarHTML(me,120)}${avatarHTML(me,36)}
            ${cur?`<span>${curSVG(cur,"#fff",56)}</span>`:""}${trail?`<span style="width:90px;display:inline-block">${trailIcon(trail)}</span>`:""}</div>`;
          document.body.appendChild(d);
        }""", [cos, cur, trail])
        page.wait_for_timeout(int(wait * 1000))
        page.screenshot(path=out)
        browser.close()
    print(out)


if __name__ == "__main__":
    main()
