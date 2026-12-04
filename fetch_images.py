"""Télécharge les photos depuis la page source de chaque produit / couleur et les enregistre localement.
Usage : python fetch_images.py   puis consulter product_image_report.md
Seules les images déclarées par la page elle-même (données produit JSON-LD, og:image) sont utilisées."""
import json
import re
import time
import urllib.request
from html import unescape
from urllib.parse import urljoin, urlparse

from config import Config, BASE_DIR
from app.models.db import Database
from app.services.images import save_image

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/130 Safari/537.36",
      "Accept-Language": "fr-FR,fr;q=0.9"}


def get(url, limit=6_000_000):
    if urlparse(url).scheme != "https":
        raise ValueError("URL non sécurisée")
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=25) as r:
        return r.read(limit), r.geturl()


def model_code(url):
    m = re.search(r"/p/(\d{3,7})-|R-p-(\d+)|/(\d{3,7})-\d+-", url)
    return next((g for g in m.groups() if g), None) if m else None


def product_images(html, base):
    found = []

    def walk(node):
        if isinstance(node, list):
            for n in node:
                walk(n)
        elif isinstance(node, dict):
            if "Product" in str(node.get("@type")):
                img = node.get("image") or []
                for i in img if isinstance(img, list) else [img]:
                    found.append(i.get("url") or i.get("contentUrl") if isinstance(i, dict) else i)
            for v in node.values():
                if isinstance(v, (dict, list)):
                    walk(v)

    for block in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', html, re.S):
        try:
            walk(json.loads(block))
        except ValueError:
            pass
    for tag in re.findall(r"<meta[^>]+>", html):
        if "og:image" in tag:
            m = re.search(r'content=["\']([^"\']+)', tag)
            if m:
                found.append(m.group(1))
    return list(dict.fromkeys(urljoin(base, unescape(u)) for u in found if isinstance(u, str) and "logo" not in u.lower()))[:4]


def main():
    db = Database(Config.DATABASE_URL)
    problems = []
    for p in db.all("SELECT * FROM products ORDER BY id"):
        targets = db.all("SELECT id, source_url FROM product_variants WHERE product_id=? ORDER BY id", [p["id"]])
        if not targets and p["official_url"]:
            targets = [{"id": None, "source_url": p["official_url"]}]
        if not targets:
            problems.append(f"{p['name']} : aucune page source (ajoutez une photo dans l'administration).")
        for t in targets:
            if db.one("SELECT id FROM product_images WHERE product_id=? AND COALESCE(variant_id,0)=?", [p["id"], t["id"] or 0]):
                continue
            try:
                body, final = get(t["source_url"])
                code = model_code(t["source_url"])
                if code and code not in final:
                    raise ValueError("la page redirige vers un autre modèle")
                urls = product_images(body.decode("utf-8", "ignore"), final)
                saved = 0
                for u in urls:
                    try:
                        save_image(db, p, get(u)[0], t["id"], u)
                        saved += 1
                    except Exception as exc:
                        print("   image ignorée :", exc)
                db.commit()
                if not saved:
                    raise ValueError("aucune photo récupérée")
                print(f"OK  {p['name']} : {saved} photo(s)")
            except Exception as exc:
                problems.append(f"{p['name']} : {exc} ({t['source_url']})")
                print(f"--  {p['name']} : {exc}")
            time.sleep(1)
    write_report(db, problems)
    db.close()


def write_report(db, problems=()):
    cell = lambda v: str(v).replace("|", "/") if v not in (None, "") else "Information non disponible"
    rows = db.all("""SELECT p.*, b.name AS brand, d.name AS domain FROM products p JOIN brands b ON b.id=p.brand_id
                     JOIN domains d ON d.id=b.domain_id ORDER BY p.id""")
    out = ["# Rapport de contrôle des produits et des images", "",
           "| # | Produit | Marque | Domaine | Référence | Prix (TND) | Page source | Photo(s) | Statut données | Statut photo |",
           "|---|---|---|---|---|---|---|---|---|---|"]
    notes = []
    for i, p in enumerate(rows, 1):
        imgs = db.all("SELECT path FROM product_images WHERE product_id=?", [p["id"]])
        out.append("| " + " | ".join([str(i), p["name"], p["brand"], p["domain"], cell(p["reference"]), cell(p["price"]),
                   cell(p["official_url"]), "<br>".join("app/static/" + x["path"] for x in imgs) or "placeholder",
                   cell(p["status_note"]), "Téléchargée, à contrôler visuellement" if imgs else "Non récupérée"]) + " |")
        notes.append(f"{i}. **{p['name']}** — {p['source_note']}")
    out += ["", "## Provenance des données", ""] + notes
    if problems:
        out += ["", "## Problèmes lors du dernier téléchargement", ""] + [f"- {x}" for x in problems]
    (BASE_DIR / "product_image_report.md").write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
