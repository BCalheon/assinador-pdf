"""Gera a pasta docs/ (PWA instalável) a partir de assinador.html.

Uso:  python build.py
A pasta docs/ é servida pelo GitHub Pages.
"""
import hashlib, json, pathlib, re, shutil, urllib.request
from PIL import Image, ImageDraw

ROOT = pathlib.Path(__file__).parent
APP = ROOT / "docs"
LIBS = {
    "pdf.min.js": "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js",
    "pdf.worker.min.js": "https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js",
    "pdf-lib.min.js": "https://cdnjs.cloudflare.com/ajax/libs/pdf-lib/1.17.1/pdf-lib.min.js",
}
INK = (29, 47, 143)


def libs():
    (APP / "lib").mkdir(parents=True, exist_ok=True)
    cache = ROOT / ".libcache"
    cache.mkdir(exist_ok=True)
    for name, url in LIBS.items():
        f = cache / name
        if not f.exists():
            urllib.request.urlretrieve(url, f)
        shutil.copy(f, APP / "lib" / name)


def icon(size, maskable=False):
    k = 4
    S = size * k
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if maskable:
        d.rectangle([0, 0, S, S], fill=INK)
        pad = S * 0.2
    else:
        d.rounded_rectangle([0, 0, S - 1, S - 1], radius=S * 0.22, fill=INK)
        pad = S * 0.14
    box = S - 2 * pad
    # folha
    fw, fh = box * 0.62, box * 0.8
    fx, fy = pad + (box - fw) / 2, pad + (box - fh) / 2
    d.rounded_rectangle([fx, fy, fx + fw, fy + fh], radius=box * 0.05, fill=(255, 255, 255))
    for i in range(3):
        y = fy + fh * (0.18 + i * 0.12)
        d.line([fx + fw * 0.15, y, fx + fw * (0.85 if i < 2 else 0.6), y], fill=(190, 196, 215), width=int(box * 0.025))
    # linha de assinatura e rubrica
    ly = fy + fh * 0.8
    d.line([fx + fw * 0.12, ly, fx + fw * 0.88, ly], fill=(150, 156, 175), width=int(box * 0.018))
    pts = []
    import math
    for t in range(0, 101):
        u = t / 100
        x = fx + fw * (0.14 + 0.72 * u)
        y = ly - fh * (0.1 + 0.07 * math.sin(u * math.pi * 3.2) * (1 - u * 0.4))
        pts.append((x, y))
    d.line(pts, fill=INK, width=int(box * 0.045), joint="curve")
    return im.resize((size, size), Image.LANCZOS)


def build():
    if APP.exists():
        shutil.rmtree(APP)
    APP.mkdir()
    libs()
    (APP / "icons").mkdir()
    icon(192).save(APP / "icons/icon-192.png")
    icon(512).save(APP / "icons/icon-512.png")
    icon(512, True).save(APP / "icons/maskable-512.png")
    icon(180).save(APP / "icons/apple-touch-icon.png")

    body = (ROOT / "assinador.html").read_text(encoding="utf-8")
    body = re.sub(r'https://cdnjs\.cloudflare\.com/ajax/libs/pdf\.js/3\.11\.174/', "lib/", body)
    body = body.replace("https://cdnjs.cloudflare.com/ajax/libs/pdf-lib/1.17.1/", "lib/")
    body = body.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', "")
    head = (
        '<!doctype html>\n<html lang="pt-BR"><head><meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">\n'
        '<meta name="theme-color" content="#1d2f8f">\n'
        '<meta name="description" content="Insira sua assinatura em qualquer PDF, direto no celular.">\n'
        '<link rel="manifest" href="manifest.webmanifest">\n'
        '<link rel="icon" href="icons/icon-192.png">\n'
        '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">\n'
        "</head><body>\n"
    )
    tail = (
        "\n<script>if('serviceWorker' in navigator)"
        "addEventListener('load',()=>navigator.serviceWorker.register('sw.js').catch(()=>{}));</script>\n"
        "</body></html>\n"
    )
    (APP / "index.html").write_text(head + body + tail, encoding="utf-8")

    manifest = {
        "name": "Assinador de PDF",
        "short_name": "Assinador",
        "description": "Insira sua assinatura em qualquer PDF.",
        "lang": "pt-BR",
        "id": "./",
        "start_url": "./",
        "scope": "./",
        "display": "standalone",
        "orientation": "any",
        "background_color": "#eef0f4",
        "theme_color": "#1d2f8f",
        "icons": [
            {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png"},
            {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png"},
            {"src": "icons/maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
        ],
    }
    (APP / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    files = ["./", "index.html", "manifest.webmanifest"] + [
        str(p.relative_to(APP)).replace("\\", "/") for p in sorted(APP.rglob("*")) if p.is_file() and p.name not in ("index.html", "manifest.webmanifest")
    ]
    h = hashlib.sha256()
    for p in sorted(APP.rglob("*")):
        if p.is_file():
            h.update(p.read_bytes())
    version = h.hexdigest()[:10]
    sw = f"""const CACHE = "assinador-{version}";
const FILES = {json.dumps(files)};
self.addEventListener("install", e => {{ e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES)).then(() => self.skipWaiting())); }});
self.addEventListener("activate", e => {{ e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k.startsWith("assinador-") && k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())); }});
self.addEventListener("fetch", e => {{
  const req = e.request; if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin === location.origin) {{
    e.respondWith(caches.match(req, {{ignoreSearch: true}}).then(r => r || fetch(req)));
  }} else if (/fonts\\.(googleapis|gstatic)\\.com$/.test(url.hostname)) {{
    e.respondWith(caches.open(CACHE + "-fonts").then(c => c.match(req).then(r => r || fetch(req).then(res => {{ c.put(req, res.clone()); return res; }}))));
  }}
}});
"""
    (APP / "sw.js").write_text(sw, encoding="utf-8")
    (APP / ".nojekyll").write_text("")
    print("docs/ gerado, versão", version)


if __name__ == "__main__":
    build()
