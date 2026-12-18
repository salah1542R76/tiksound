"""Exporte les icônes de TikWave à partir du master tools/tikwave-vinyle.png.

Lancer python tools/make_icons.py avec Playwright et Chromium (ou CHROME_BIN).
"""
import base64
import os
from pathlib import Path
import struct

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
# Chromium produit les vignettes dans les tailles natives de chaque plateforme.
EXPORT = """async src => {
  const img = new Image();
  img.src = src;
  await img.decode();
  if (img.width !== img.height || img.width < 512) throw Error("Source carrée de 512 px minimum");
  function png(size, format="round") {
    const canvas = document.createElement("canvas");
    canvas.width = canvas.height = size;
    const ctx = canvas.getContext("2d");
    ctx.imageSmoothingQuality = "high";
    if (format === "round") {
      ctx.roundRect(0, 0, size, size, size * .22);
      ctx.clip();
    }
    // Android peut rogner les bords. Réserver au motif le cercle central de 80 %.
    const inset = format === "maskable" ? Math.round(size * .12) : 0;
    const side = size - 2*inset;
    if (inset) {
      // Prolonger la couleur du fond jusqu'aux bords sans doubler le motif.
      const last = img.width - 1;
      for (const [s,x] of [[0,0],[last,size-inset]]) {
        ctx.drawImage(img,s,0,1,img.height,x,inset,inset,side);
        ctx.drawImage(img,0,s,img.width,1,inset,x,side,inset);
        for (const [t,y] of [[0,0],[last,size-inset]])
          ctx.drawImage(img,s,t,1,1,x,y,inset,inset);
      }
    }
    ctx.drawImage(img,inset,inset,side,side);
    return canvas.toDataURL("image/png").split(",")[1];
  }
  return {16:png(16), 32:png(32), 48:png(48), 128:png(128), 192:png(192), 512:png(512),
          apple:png(180,"square"), maskable:png(512,"maskable")};
}"""


def pack_ico(images):
    # Le répertoire ICO indique la taille et la position de chaque PNG.
    entries = []
    offset = 6 + 16 * len(images)
    for n, data in images.items():
        entries.append(struct.pack("<BBBBHHII", n, n, 0, 0, 1, 32, len(data), offset))
        offset += len(data)
    return struct.pack("<HHH", 0, 1, len(images)) + b"".join(entries) + b"".join(images.values())


def main():
    source = (ROOT / "tools/tikwave-vinyle.png").read_bytes()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get("CHROME_BIN") or None)
        exports = browser.new_page().evaluate(EXPORT, "data:image/png;base64," + base64.b64encode(source).decode())
        browser.close()

    for name, key in {"favicon-16": 16, "favicon-32": 32, "icon-192": 192, "icon-512": 512,
                      "apple-touch-icon": "apple", "icon-maskable-512": "maskable"}.items():
        (ROOT / (name + ".png")).write_bytes(base64.b64decode(exports[str(key)]))
    (ROOT / "favicon.ico").write_bytes(pack_ico({n: base64.b64decode(exports[str(n)]) for n in (16, 32, 48)}))
    (ROOT / "favicon.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">'
        f'<image width="128" height="128" href="data:image/png;base64,{exports["128"]}"/></svg>\n',
        encoding="utf-8")


if __name__ == "__main__":
    main()
